#!/usr/bin/env python3
#
# Engage: demonstration with Bob's and Alice's phones side by side
#
# Both phones share one Streamlit session, so a tap on one phone updates
# the other at once. Taps on the phones move the story along. The
# presenter controls under the phones step forward or start again.
#
# Story (from documentation/pitch_script.md)
# ~~~~~
#   0  Bob taps "Thinking of you"
#   1  Alice sees the pulsing heart and answers by voice or one button
#   2  Alice's words become a private note; she saves it to her private
#      log and chooses what Bob sees
#   3  Bob sees her signal, not her symptoms, and calls her
#   4  Bob is calling Alice
#
# Usage
# ~~~~~
#   streamlit run src_ui/app.py
#   Open in a wide browser window, full screen (Ctrl+Cmd+F) for the projector
#
# All people and data are fictional. The voice answer is scripted text.

from html import escape

import streamlit as st

st.set_page_config(
    page_title="Engage", page_icon="🧡", layout="wide",
    initial_sidebar_state="collapsed")

PHONE_CSS = """
<style>
  /* Hide Streamlit's own chrome, so the page reads as an app */
  header[data-testid="stHeader"], div[data-testid="stToolbar"],
  div[data-testid="stDecoration"], div[data-testid="stStatusWidget"],
  #MainMenu, footer { display: none !important; }

  .stApp { background: radial-gradient(circle at 50% 30%, #3a3a44, #121216); }
  .block-container { max-width: 940px; padding-top: 1.5rem; }

  /* Name above each phone */
  .phone-label { text-align: center; color: #d8d8de; font-size: 1.1rem;
    margin-bottom: 0.25rem; }

  /* Phone frame */
  .st-key-phone_bob, .st-key-phone_alice {
    position: relative; box-sizing: border-box;
    width: 390px !important; max-width: 100%; height: 780px; max-height: 82vh;
    min-height: min(780px, 82vh); flex: none;
    margin: 0 auto; padding: 3.5rem 1.5rem 2rem 1.5rem;
    overflow-y: auto; scrollbar-width: none;
    background: #ffffff; color: #222;
    border: 12px solid #0d0d0f; border-radius: 52px;
    box-shadow: 0 0 0 2px #2c2c30, 0 30px 80px rgba(0, 0, 0, 0.6); }
  .st-key-phone_bob::-webkit-scrollbar,
  .st-key-phone_alice::-webkit-scrollbar { display: none; }
  .st-key-phone_bob::before, .st-key-phone_alice::before {   /* Status bar */
    content: "9:41"; position: absolute; top: 14px; left: 34px;
    font: 600 15px -apple-system, "Helvetica Neue", sans-serif; color: #111; }
  .st-key-phone_bob::after, .st-key-phone_alice::after {     /* Camera */
    content: ""; position: absolute; top: 10px; left: 50%;
    transform: translateX(-50%); width: 110px; height: 30px;
    background: #0d0d0f; border-radius: 20px; }
  .st-key-phone_bob > div, .st-key-phone_alice > div { gap: 0.9rem; }

  /* Large touch targets inside the phones */
  .st-key-phone_bob div.stButton, .st-key-phone_alice div.stButton,
  .st-key-phone_bob div.stButton button,
  .st-key-phone_alice div.stButton button {
    width: 100%; min-height: 3.5rem; border-radius: 1rem; }
  .st-key-phone_bob div.stButton button p,
  .st-key-phone_alice div.stButton button p { font-size: 1.15rem; }
  div[data-testid="stElementContainer"]:has(div.stButton) { width: 100%; }

  .app-name { font-size: 1.6rem; font-weight: 700; color: #E2572B; }
  .card { background: #faf6f3; border-radius: 1rem; padding: 1rem 1.1rem;
    font-size: 1.1rem; line-height: 1.45; }
  .private { color: #777; font-size: 0.9rem; }
  .log-entry { border-left: 3px solid #E2572B; padding: 0.35rem 0.75rem;
    margin-bottom: 0.5rem; font-size: 0.95rem; line-height: 1.4; }

  /* Pulsing heart, as Alice's Ember would show it */
  .heart { text-align: center; font-size: 5rem; line-height: 1.2;
    animation: pulse 1.4s ease-in-out infinite; }
  @keyframes pulse { 0%, 100% { transform: scale(1); }
                     50% { transform: scale(1.18); } }

  /* Presenter controls, small and out of the way */
  .st-key-presenter { max-width: 300px; margin: 0.75rem auto 0 auto; }
  .st-key-presenter button { background: transparent; color: #9a9aa4;
    border-color: #4a4a52; }
</style>
"""
st.markdown(PHONE_CSS, unsafe_allow_html=True)

VOICE_ANSWER = "I'm tired today, and I've had a sore throat since last night."
LAST_STEP = 4

from aiko_bridge import Bridge
from engage import decode

@st.cache_resource
def get_bridge():
    return Bridge()

bridge = get_bridge()

# The Engage Actor owns the check-in. This page draws its shared state
# and sends it remote function calls. Nothing here changes the step.

STEP_OF_STATUS = {
    "idle": 0, "notified": 1, "listening": 1, "error": 1,
    "answered": 2, "shared": 3, "calling": 4}

state = st.session_state
state.setdefault("step", 0)
state.setdefault("note", "")
state.setdefault("shared", [])
state.setdefault("actor_note", "")
state.setdefault("log", [])


def sync():
    engage_state = {name: decode(value)         # Engage Actor encodes values
                    for name, value in list(bridge.state.items())}
    state.step = STEP_OF_STATUS.get(engage_state.get("status", "idle"), 0)
    note = str(engage_state.get("note", ""))
    if note != state.actor_note:        # Do not overwrite Alice's own edits
        state.actor_note = note
        state.note = note
    shared = str(engage_state.get("shared", ""))
    state.shared = shared.split(", ") if shared else []
    state.log = list(engage_state.get("log") or [])


def go_to(step):
    if step == 1:
        bridge.engage.thinking_of_you("Bob")
    elif step == 4:
        bridge.engage.call()


def reset():
    bridge.engage.reset()


def answer(note):
    bridge.engage.alice_said(note)


def listen():
    bridge.engage.listen()


def save_note():
    bridge.engage.save_note(state.note)


def share():
    save_note()                         # Sharing never loses the note
    bridge.engage.share_with(", ".join(item for item, wanted in (
        ("Low-energy day", state.get("share_status", True)),
        ("Call me", state.get("share_call", True))) if wanted))


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def bob_phone():
    html('<div class="app-name">Engage</div>')
    if state.step == 0:
        html('<div class="card">👩 <b>Alice</b><br>'
             '<span class="private">Your sister</span></div>')
        st.button("🧡 Thinking of you", key="bob_send", type="primary",
                  on_click=go_to, args=(1,))
    elif state.step in (1, 2):
        html('<div class="card">👩 <b>Alice</b><br>'
             'You sent "thinking of you" 🧡</div>')
        st.caption("Alice can answer when she is ready.")
    elif state.step == 3:
        shared = " · ".join(state.shared) or "Doing okay"
        html(f'<div class="card">👩 <b>Alice</b><br>{shared}</div>')
        st.button("📞 Call Alice", key="bob_call", type="primary",
                  on_click=go_to, args=(4,))
    else:
        html('<div class="heart">📞</div>')
        html('<div class="card" style="text-align:center">'
             'Calling Alice…</div>')


def private_log():
    if state.log:
        st.markdown("**My private log**")
        for entry in state.log:
            html(f'<div class="log-entry">{escape(entry)}</div>')
        html('<div class="private">🔒 Only you can see your log.</div>')


def alice_phone():
    html('<div class="app-name">Engage</div>')
    if state.step == 0:
        st.caption("Nothing new. Have a gentle day.")
        private_log()
    elif state.step == 1:
        html('<div class="heart">🧡</div>')
        html('<div class="card" style="text-align:center">'
             '<b>Bob is thinking of you.</b><br>How are you today?</div>')
        if decode(bridge.state.get("status")) == "listening":
            html('<div class="card" style="text-align:center">'
                 '🎙️ Listening … just say how you are</div>')
        st.button("🎙️ Answer by voice", key="alice_voice", type="primary",
                  on_click=listen)
        for check_in in ["Good day", "Low-energy day", "Tough day"]:
            st.button(check_in, key=f"alice_{check_in}",
                      on_click=answer, args=(check_in,))
    elif state.step == 2:
        st.markdown("**Your note**")
        st.text_area("Your note", key="note", label_visibility="collapsed")
        html('<div class="private">🔒 Private. Only you can see this.</div>')
        saved = state.log[:1] == [state.note.strip()]
        st.button("✓ Saved to my log" if saved else "Save to my private log",
                  key="alice_save", on_click=save_note, disabled=saved)
        st.markdown("**Choose what Bob sees**")
        st.checkbox("Low-energy day", value=True, key="share_status")
        st.checkbox("Call me", value=True, key="share_call")
        st.button("Share with Bob", key="alice_share", type="primary",
                  on_click=share)
    else:
        shared = " · ".join(state.shared) or "nothing"
        html(f'<div class="card">Bob sees: <b>{shared}</b></div>')
        html('<div class="private">🔒 Your note stays private.</div>')
        if state.step == 4:
            html('<div class="card" style="text-align:center">'
                 '📞 Bob is calling…</div>')
        private_log()


# Everything that depends on Aiko Services state is drawn in the fragment

@st.fragment(run_every=1)
def demo():
    if bridge.engage is None:
        st.warning("Waiting for the Engage Actor: ./src_aiko/engage.py")
        return
    sync()
    left, right = st.columns(2)
    with left:
        html('<div class="phone-label">Bob</div>')
        with st.container(key="phone_bob"):
            bob_phone()
    with right:
        html('<div class="phone-label">Alice</div>')
        with st.container(key="phone_alice"):
            alice_phone()

    with st.container(key="presenter"):
        back, forward = st.columns(2)
        back.button("↺ Start again", on_click=reset, use_container_width=True)
        forward.button("Next ▸", disabled=state.step >= LAST_STEP,
                       on_click=lambda: answer(VOICE_ANSWER) if state.step == 1
                       else share() if state.step == 2 else go_to(state.step + 1),
                       use_container_width=True)


demo()
