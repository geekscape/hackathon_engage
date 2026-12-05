#!/usr/bin/env python3
#
# Engage: the Actor that owns the check-in between a trusted person and
# the Patient. The web page and the lights are only views of its state.
#
# Flow
# ~~~~
#   thinking_of_you(name)  Lights glow, a voice tells the Patient, then the
#                          microphone listens and the reply is transcribed
#   listen()               Listen to the Patient again
#   alice_said(text)       The Patient's reply becomes her private note
#   save_note(text)        The Patient saves her note to her private log
#   share_with(items)      The Patient chooses what the trusted person sees
#   call()                 The trusted person calls the Patient
#   reset()                Start again
#
# Shared state: from_name, note, shared, log (JSON list of saved notes,
#               newest first),
#               status (idle notified listening answered shared calling error)
#
# Shared values are JSON, then URL quoted, because a value sent on to the
# web page must be one non-empty word: "" is sent as "%22%22" and
# "Low-energy day" as "%22Low-energy%20day%22". Read with decode().
#
# Usage
# ~~~~~
#   ./src_aiko/engage.py
#
#   ENGAGE_TTS=off            Do not speak
#   ENGAGE_STT=off            Do not listen
#   ENGAGE_LISTEN_SECONDS=5   Length of the recording
#   ENGAGE_WHISPER=base       faster-whisper model name

import json
import os
import re
from urllib.parse import quote, unquote
import subprocess
import threading

import aiko_services as aiko

LISTEN_SECONDS = float(os.environ.get("ENGAGE_LISTEN_SECONDS", "5"))
STT_ENABLED = os.environ.get("ENGAGE_STT", "on") != "off"
TTS_ENABLED = os.environ.get("ENGAGE_TTS", "on") != "off"
WHISPER_MODEL = os.environ.get("ENGAGE_WHISPER", "base")


def encode(value):
    return quote(json.dumps(value), safe="")

def decode(value):
    try:
        return json.loads(unquote(str(value)))
    except ValueError:
        return value

# Remote proxies need only the method names

class IkeaLights:
    def on(self, name, device_id, hue, saturation, brightness): pass
    def off(self, name, device_id): pass

class LifxTile:
    def heart(self): pass
    def off(self): pass

def speak(text):
    if TTS_ENABLED:
        subprocess.run(["say", text], check=False)

_whisper = None
_listening = threading.Lock()   # One recording at a time

def listen(seconds):
    global _whisper
    import sounddevice
    from faster_whisper import WhisperModel
    if _whisper is None:
        _whisper = WhisperModel(WHISPER_MODEL, compute_type="int8")
    audio = sounddevice.rec(
        int(seconds * 16000), samplerate=16000, channels=1, dtype="float32")
    sounddevice.wait()
    segments, _ = _whisper.transcribe(audio.flatten(), language="en")
    return " ".join(segment.text.strip() for segment in segments)

class Engage(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)
        self.share.update({name: encode(value) for name, value in {
            "from_name": "", "status": "idle", "note": "", "shared": "",
            "log": []}.items()})
        self._ikea = None
        self._lifx = None
        aiko.do_discovery(
            IkeaLights,
            aiko.ServiceFilter("*", "ikea_lights", "*", "*", "*", "*"),
            lambda details, proxy: setattr(self, "_ikea", proxy),
            lambda details: setattr(self, "_ikea", None))
        aiko.do_discovery(
            LifxTile, aiko.ServiceFilter("*", "lifx_tile", "*", "*", "*", "*"),
            lambda details, proxy: setattr(self, "_lifx", proxy),
            lambda details: setattr(self, "_lifx", None))

    def thinking_of_you(self, name):
        """A trusted person checks in on the Patient.

        Wire form: (thinking_of_you name)
        Shared state: from_name, status, alice_message
        """
        self._update("from_name", name)
        self._update("note", "")
        self._update("shared", "")
        self._update("status", "notified")
        self._lights(True)
        threading.Thread(
            target=self._converse, args=(name,), daemon=True).start()

    def listen(self):
        """Listen to the Patient again. Wire form: (listen)"""
        threading.Thread(
            target=self._converse, args=(None,), daemon=True).start()

    def alice_said(self, text):
        """The Patient's reply, spoken or tapped. It is saved straight away
        to her private log, and stays private until she shares.

        Wire form: (alice_said text)
        Shared state: note, log, status
        """
        self.save_note(text)
        self._update("status", "answered")
        self._lights(False)
        self.logger.info(f"Alice: {text}")

    def save_note(self, text):
        """The Patient saves her note to her private log. Nobody else sees it.

        Wire form: (save_note text)
        Shared state: note, log
        """
        note = " ".join(str(text).split())
        if not note:
            return
        self._update("note", note)
        entries = list(decode(self.share.get("log")) or [])
        if entries[:1] != [note]:                    # Skip a repeated save
            entries.insert(0, note)
        self._update("log", entries)
        self.logger.info(f"Saved to private log: {note}")

    def share_with(self, items=""):
        """The Patient chooses what the trusted person sees.

        Wire form: (share_with items)
        Shared state: shared, status
        """
        self._update("shared", str(items))
        self._update("status", "shared")

    def call(self):
        """The trusted person calls the Patient. Wire form: (call)"""
        self._update("status", "calling")

    def reset(self):
        """Wire form: (reset)"""
        self._update("from_name", "")
        self._update("note", "")
        self._update("shared", "")
        self._update("status", "idle")
        self._update("log", [])
        self._lights(False)

    def _update(self, name, value):
        self.ec_producer.update(name, encode(value))

    def _set_status(self, status):
        self._update("status", status)

    def _converse(self, name):                       # Not the Actor thread
        if name:
            speak(f"{name} is thinking of you. How are you today?")
        if not STT_ENABLED:
            return
        if not _listening.acquire(blocking=False):  # Already listening
            return
        try:
            self._listen_once()
        finally:
            _listening.release()

    def _listen_once(self):                          # Not the Actor thread
        self._post_message(aiko.ActorTopic.IN, "_set_status", ["listening"])
        try:
            text = re.sub(r"[^A-Za-z0-9 ,.?!']", "", listen(LISTEN_SECONDS))
        except Exception as exception:
            self.logger.error(f"Listen failed: {exception}")
            self._post_message(aiko.ActorTopic.IN, "_set_status", ["error"])
            return
        if text.strip():
            self._post_message(aiko.ActorTopic.IN, "alice_said", [text.strip()])
        else:
            self._post_message(aiko.ActorTopic.IN, "_set_status", ["notified"])

    def _lights(self, on):
        if self._ikea:
            if on:
                self._ikea.on("nil", "nil", 0, 1.0, 80)  # Red glow
            else:
                self._ikea.off("nil", "nil")
        if self._lifx:
            self._lifx.heart() if on else self._lifx.off()

if __name__ == "__main__":
    engage = aiko.compose_instance(Engage, aiko.actor_args("engage"))
    aiko.process.run()
