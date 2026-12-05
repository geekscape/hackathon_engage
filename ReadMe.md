# Engage

A wellbeing check-in that comes to the person, for the SafeTrase
wellbeing challenge. A trusted person sends "thinking of you". The
Patient answers by voice or one button. The Patient chooses what to
share.

Hack-a-thon prototype. All people and data are fictional. Engage does
not diagnose, does not recommend treatment and is not emergency support.

## Layout

| Path | Content |
|---|---|
| `src_ui/` | Streamlit web page, mobile first |
| `src_aiko/` | Aiko Services Actors |
| `documentation/` | Pitch script, judges' questions, design |

## Set up (macOS)

```bash
python3.12 -m venv venv
venv/bin/pip install -r requirements.txt
```

Aiko Services needs `mosquitto` and `aiko_registrar` running.

## Run

Each command in its own terminal, with `mosquitto` and `aiko_registrar`
running:

```bash
venv/bin/python src_aiko/lifx_tile.py   # Optional: LIFX Tile heart
venv/bin/python src_aiko/engage.py      # Check-in, voice, microphone
venv/bin/streamlit run src_ui/app.py    # Web page
```

The page shows Bob's phone and Alice's phone side by side. "Next" under
the phones moves the demonstration on if the microphone does not hear
Alice.

The Ikea light is the `ikea_lights` Actor from the home-automation
repository. Engage finds it when it is running.

## Design

![High-level design](documentation/high_level_design.svg)

How the web page connects to Aiko Services:
[documentation/design_ui_to_aiko_services.md](documentation/design_ui_to_aiko_services.md)
