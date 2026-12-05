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
#   alice_said(text)       The Patient's reply becomes her private note,
#                          saved straight away to her private log
#   save_note(text)        The Patient saves her edited note to her log
#   share_with(items)      The Patient chooses what the trusted person sees
#   call()                 The trusted person calls the Patient
#   reset()                Start again
#
# Shared state: from_name, note, shared, transcript, ember, voice, llm,
#               suggestions, log (list of saved notes, newest first),
#               status (idle notified listening missed answered shared
#                       calling error)
#               missed: the microphone heard nothing that sounds like speech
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
#   ENGAGE_LLM=gemma4:12b     Ollama model that suggests what to share
#                             "off": use the fixed suggestions

import json
import os
import re
import subprocess
import threading
import urllib.request
from urllib.parse import quote, unquote

import aiko_services as aiko

LISTEN_SECONDS = float(os.environ.get("ENGAGE_LISTEN_SECONDS", "5"))
STT_ENABLED = os.environ.get("ENGAGE_STT", "on") != "off"
TTS_ENABLED = os.environ.get("ENGAGE_TTS", "on") != "off"
WHISPER_MODEL = os.environ.get("ENGAGE_WHISPER", "base")
LLM_MODEL = os.environ.get("ENGAGE_LLM", "gemma4:12b")
LLM_URL = "http://localhost:11434/api/chat"
SUGGESTIONS = ["Thank you for checking in", "Call me"]   # When no LLM answers
SUGGEST_PROMPT = """Alice has a weakened immune system and is at home. \
Her brother Bob sent "thinking of you" and asked how she is today. Alice \
answered by voice. Speech recognition wrote down her answer, and it may \
contain wrong words:

"{note}"

Step 1. Work out what Alice most likely meant. Keep the parts that are \
reasonable for a person in her situation to say about her day: energy, \
mood, rest, sleep, food, company, help at home. Ignore any word or \
phrase that does not fit that situation, because it is probably a \
recognition error. Do not guess at new facts.

Step 2. Write 3 short messages that Alice could choose to send to Bob.
- Message 1 tells Bob how her day is, in general: for example \
"Good day today", "Low-energy day", "Tough day today". Match how \
good or bad Alice's answer sounds.
- Message 2 is one practical thing Bob can do that fits her answer: \
for example "Please call me tonight", "Could you bring dinner?", \
"A short visit would help", "No need to worry".
- Message 3 is a different option, so that Alice has a real choice: \
for example "I need a quiet day", "Text me, don't call".
Rules: Alice's own plain words, as she would say them to her brother. \
3 to 6 words each. Bob must understand each one with no other \
context. Never name a symptom, illness, medicine or medical detail. \
If the answer is unclear, use gentle general messages.

Reply as JSON: {{"meaning": "one short sentence", \
"suggestions": ["...", "...", "..."]}}"""

def suggest(note):
    """Ask the local LLM what the Patient could share. None: no answer."""
    if LLM_MODEL == "off" or len(note.split()) < 3:  # Too little to go on
        return None
    body = json.dumps({
        "model": LLM_MODEL, "stream": False, "format": "json",
        "think": False, "keep_alive": "60m",
        "options": {"temperature": 0.2, "num_predict": 160},
        "messages": [{
            "role": "user", "content": SUGGEST_PROMPT.format(note=note)}]})
    request = urllib.request.Request(
        LLM_URL, body.encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        content = json.loads(response.read())["message"]["content"]
    items = [
        re.sub(r"[^A-Za-z0-9 '!?-]", "", str(item)).strip()
        for item in json.loads(content)["suggestions"]]
    return [item for item in items if item][:3] or None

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
    def enable(self, flag): pass

def speak(text):
    subprocess.run(["say", text], check=False)

BEEP_SOUND = "/System/Library/Sounds/Tink.aiff"   # macOS

def beep():
    """Tell the Patient that the microphone is now listening"""
    if os.path.exists(BEEP_SOUND):
        subprocess.run(["afplay", BEEP_SOUND], check=False)

SILENCE_LEVEL = 0.01   # Peak level below this is silence, or no microphone
# Whisper writes these when it hears silence or noise, not real speech
NOT_SPEECH = {"", "you", "thank you", "thanks", "thanks for watching",
              "thank you for watching", "bye", "okay", "so"}

_whisper = None
_listening = threading.Lock()   # One recording at a time

def listen(seconds):
    """Record and transcribe. Returns (text, peak level): text is "" when
    nothing that sounds like speech was heard."""
    global _whisper
    import sounddevice
    from faster_whisper import WhisperModel
    if _whisper is None:
        _whisper = WhisperModel(WHISPER_MODEL, compute_type="int8")
    audio = sounddevice.rec(
        int(seconds * 16000), samplerate=16000, channels=1, dtype="float32")
    sounddevice.wait()
    audio = audio.flatten()
    peak = float(abs(audio).max()) if audio.size else 0.0
    if peak < SILENCE_LEVEL:
        return "", peak
    segments, _ = _whisper.transcribe(audio, language="en", vad_filter=True)
    text = " ".join(segment.text.strip() for segment in segments).strip()
    if re.sub(r"[^a-z ]", "", text.lower()).strip() in NOT_SPEECH:
        return "", peak
    return text, peak

class Engage(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)
        self.share.update({name: encode(value) for name, value in {
            "from_name": "", "status": "idle", "note": "", "shared": "",
            "suggestions": "", "ember": "on", "voice": "on", "llm": "on",
            "transcript": "", "log": []}.items()})
        self._llm = True
        threading.Thread(target=self._suggest, args=("",), daemon=True).start()
        self._ember = True
        self._voice = True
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
        self._update("transcript", "")
        self._update("status", "notified")
        self._lights(True)
        threading.Thread(
            target=self._converse, args=(name,), daemon=True).start()

    def listen(self):
        """Listen to the Patient again. Wire form: (listen)"""
        threading.Thread(
            target=self._converse, args=(None,), daemon=True).start()

    def ember_enable(self, flag):
        """Turn the Ember hardware on or off. Wire form: (ember_enable on)"""
        self._ember = str(flag) == "on"
        self._update("ember", "on" if self._ember else "off")
        if self._lifx:
            self._lifx.enable("on" if self._ember else "off")
        if not self._ember and self._ikea:
            self._ikea.off("nil", "nil")

    def voice_enable(self, flag):
        """Turn speech in and out on or off. Wire form: (voice_enable on)"""
        self._voice = str(flag) == "on"
        self._update("voice", "on" if self._voice else "off")

    def llm_enable(self, flag):
        """Turn the local LLM on or off. Wire form: (llm_enable on)

        Off: the suggestions for the trusted person are fixed.
        """
        self._llm = str(flag) == "on"
        self._update("llm", "on" if self._llm else "off")

    def heard(self, text):
        """What the microphone heard. Wire form: (heard text)"""
        self._update("transcript", str(text))
        self.alice_said(text)

    def alice_said(self, text):
        """The Patient's reply, spoken or tapped. It is saved straight away
        to her private log, and stays private until she shares.

        Wire form: (alice_said text)
        Shared state: note, log, suggestions, status
        """
        self.save_note(text)
        self._update("suggestions", "")
        self._update("status", "answered")
        threading.Thread(
            target=self._suggest, args=(str(text),), daemon=True).start()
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
        self._update("transcript", "")
        self._update("status", "idle")
        self._update("log", [])
        self._lights(False)

    def _set_suggestions(self, suggestions):
        self._update("suggestions", str(suggestions))

    def _suggest(self, note):                        # Not the Actor thread
        try:
            # Empty note: load the LLM
            items = suggest(note or "Load the model") if self._llm else None
        except Exception as exception:
            self.logger.error(f"Suggest failed: {exception}")
            items = None
        if note:
            self._post_message(aiko.ActorTopic.IN, "_set_suggestions",
                               ["|".join(items or SUGGESTIONS)])

    def _update(self, name, value):
        self.ec_producer.update(name, encode(value))

    def _set_status(self, status):
        self._update("status", status)

    def _converse(self, name):                       # Not the Actor thread
        if not self._voice:
            return
        if name and TTS_ENABLED:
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
        beep()
        self._post_message(aiko.ActorTopic.IN, "_set_status", ["listening"])
        try:
            text, peak = listen(LISTEN_SECONDS)
            self.logger.info(f"Heard {text!r}, microphone peak {peak:.3f}")
            if peak < SILENCE_LEVEL:
                self.logger.warning("Silence: check the microphone, and "
                    "its permission in System Settings > Privacy & Security")
            text = re.sub(r"[^A-Za-z0-9 ,.?!']", "", text)
        except Exception as exception:
            self.logger.error(f"Listen failed: {exception}")
            self._post_message(aiko.ActorTopic.IN, "_set_status", ["error"])
            return
        if text.strip():
            self._post_message(aiko.ActorTopic.IN, "heard", [text.strip()])
        else:
            self._post_message(aiko.ActorTopic.IN, "_set_status", ["missed"])

    def _lights(self, on):
        if not self._ember:
            return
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
