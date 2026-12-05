# Engage

A wellbeing check-in that comes to the person, for the SafeTrase
wellbeing challenge. A trusted person sends "thinking of you" with one
tap. In the Patient's home, an ambient device (the "Ember") shows a
pulsing heart and asks how they are. The Patient answers by voice or
one button, and then chooses what to share.

Hack-a-thon prototype (MLAI, 2026-12-05). All people and data are
fictional. Engage does not diagnose, does not recommend treatment and
is not emergency support.

## What it does

The demonstration has three fictional people: Alice (the Patient), Bob
(her brother) and Diana (her doctor).

1. Bob taps "Thinking of you" on his phone.
2. Alice's Ember shows a pulsing heart, a light glows, and a voice says
   "Bob is thinking of you. How are you today?"
3. Alice answers aloud. Her words become a private note that only she
   can see and that she can edit.
4. A local LLM reads the note and offers three short messages for Bob.
   None names a symptom. Alice ticks the ones she wants to send.
5. Bob sees only those messages, and calls his sister.

Three rules shape the design:

- **It comes to the Patient.** The trusted person starts the check-in.
  The Patient does not have to pick up, unlock or open anything.
- **The Patient's words stay theirs.** Nothing is shared without an
  explicit choice, one item at a time.
- **Hardware is optional.** The web page does everything. The Ember is
  an off-the-shelf light or display, intended as a gift from family.

## What runs today

| Part | State |
|---|---|
| Two-phone web page (Bob and Alice) | Working |
| Check-in flow, owned by one Aiko Services Actor | Working |
| Speech out (macOS `say`) and speech in (faster-whisper) | Working, on the laptop that runs `engage.py` |
| Suggestions from a local LLM (Ollama) | Working |
| Ember: chain of five LIFX Tiles | Working |
| Ember replica on the web page | Working |
| Ikea light | Working, through the `ikea_lights` Actor of another repository |
| Doctor (Diana) view, quiet hours, accounts, storage | Not built |

Speech, transcription and the LLM all run on the local machine. Nothing
that Alice says leaves it.

## Layout

| Path | Content |
|---|---|
| `src_ui/app.py` | Streamlit web page: both phones, Ember replica, switches |
| `src_ui/aiko_bridge.py` | Runs Aiko Services inside the Streamlit server |
| `src_aiko/engage.py` | Engage Actor: check-in flow, speech, LLM suggestions |
| `src_aiko/lifx_tile.py` | LIFX Tile Actor: the Ember hardware |
| `src_aiko/ember_frames.py` | Ember pictures, shared by the Actor and the replica |
| `documentation/` | Pitch script, judges' questions, design, background |

## Set up (macOS)

```bash
python3.12 -m venv venv
venv/bin/pip install -r requirements.txt
```

Also needed:

- `mosquitto` and `aiko_registrar` running, for Aiko Services.
- [Ollama](https://ollama.com) running, with the model pulled:
  `ollama pull gemma4:12b`. Without it, Engage offers fixed
  suggestions.
- Microphone permission for the terminal that runs `engage.py`.

## Run

Each command in its own terminal:

```bash
venv/bin/python src_aiko/lifx_tile.py   # Optional: the Ember hardware
venv/bin/python src_aiko/engage.py      # Check-in, speech, suggestions
venv/bin/streamlit run src_ui/app.py    # Web page
```

Start `engage.py` at least 20 seconds before a demonstration. It loads
the LLM when it starts, and the first load is slow.

The page shows Bob's phone (pale blue) and Alice's phone (pale green).

| Control | Effect |
|---|---|
| Enable Ember hardware replica | Turns the Ember on or off: the replica, the LIFX Tiles and the Ikea light |
| Voice enabled | Turns speech out and the microphone on or off |
| Local LLM enabled | Off: Alice's choices for Bob are two fixed messages |
| Live voice transcription | What the microphone heard |
| Next ▸ | Moves the demonstration on if the microphone does not hear Alice |
| ↺ Start again | Returns to the start |

### Options

Environment variables for `engage.py`:

| Variable | Default | Meaning |
|---|---|---|
| `ENGAGE_TTS` | `on` | `off`: do not speak |
| `ENGAGE_STT` | `on` | `off`: do not listen |
| `ENGAGE_LISTEN_SECONDS` | `5` | Length of the recording |
| `ENGAGE_WHISPER` | `base` | faster-whisper model name |
| `ENGAGE_LLM` | `gemma4:12b` | Ollama model. `off`: fixed suggestions |

`gemma4:12b` answers in about 2 seconds. `gemma4:e2b` answers in under
half a second, with less varied messages.

### Hardware

- **LIFX Tiles:** `lifx_tile.py` finds Tile chains on the local network
  and expects five Tiles. The default picture is slow blobs of blue,
  green and orange. The heart is drawn on the middle Tile.
- **Ikea light:** the `ikea_lights` Actor from the
  [home-automation](https://github.com/deannaspinks/home-automation)
  repository. Engage finds it when it is running.
- **No hardware:** the page and the replica work without either.

## Design

![High-level design](documentation/high_level_design.svg)

The Engage Actor owns the check-in. The web page and the lights are
views of its shared state, and they send it remote function calls. The
Streamlit server is itself an Aiko Services process, so the page finds
the Actor through the Registrar and redraws once a second.

- How the web page connects to Aiko Services:
  [documentation/design_ui_to_aiko_services.md](documentation/design_ui_to_aiko_services.md)
- Pitch script: [documentation/pitch_script.md](documentation/pitch_script.md)
- Judges' questions: [documentation/judges_questions.md](documentation/judges_questions.md)
- Background: [documentation/immunocompromised_background.md](documentation/immunocompromised_background.md)

Engage is built on [Aiko Services](https://github.com/geekscape/aiko_services),
an open-source framework for distributed Actors and Pipelines.
