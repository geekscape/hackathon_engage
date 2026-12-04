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

```bash
venv/bin/streamlit run src_ui/app.py   # Web page
venv/bin/python src_aiko/ember.py      # Ember Actor
venv/bin/python src_aiko/ember_client.py Bob  # Remote call to the Actor
```

To use a mobile phone, open the "Network URL" that Streamlit prints.

## Design

![High-level design](documentation/high_level_design.svg)

How the web page connects to Aiko Services:
[documentation/design_ui_to_aiko_services.md](documentation/design_ui_to_aiko_services.md)
