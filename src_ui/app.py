#!/usr/bin/env python3
#
# Engage: Streamlit "hello world"
#
# Mobile first: one centered column, large touch targets, plain language.
#
# Usage
# ~~~~~
#   streamlit run src_ui/app.py
#   Open the "Network URL" on a mobile phone that is on the same network
#   On a laptop the page is drawn inside a phone frame, "?frame=off" hides it

import streamlit as st

st.set_page_config(
    page_title="Engage", page_icon="🧡", layout="centered",
    initial_sidebar_state="collapsed")

# Hide Streamlit's own chrome, so the page reads as an app, not a website
st.markdown("""
<style>
  header[data-testid="stHeader"], div[data-testid="stToolbar"],
  div[data-testid="stDecoration"], div[data-testid="stStatusWidget"],
  #MainMenu, footer { display: none !important; }
  .block-container { max-width: 480px; padding-top: 2rem; }
  div[data-testid="stElementContainer"]:has(div.stButton),
  div.stButton { width: 100%; }
  div.stButton button {
    width: 100%; min-height: 4rem; font-size: 1.25rem; border-radius: 1rem; }
  div.stButton button p { font-size: 1.25rem; }
</style>
""", unsafe_allow_html=True)

# Phone frame for the projected demonstration. Shown only on wide screens,
# so a real phone gets the plain page. Turn off with "?frame=off".
if st.query_params.get("frame") != "off":
    st.markdown("""
<style>
  @media (min-width: 600px) {
    .stApp { background: radial-gradient(circle at 50% 30%, #3a3a44, #121216); }
    .block-container {
      position: relative; box-sizing: border-box;
      width: 390px; max-width: 390px; height: 844px; max-height: 92vh;
      margin: 4vh auto; padding: 3.5rem 1.5rem 2rem 1.5rem;
      overflow-y: auto; scrollbar-width: none;
      background: #ffffff; border: 12px solid #0d0d0f; border-radius: 52px;
      box-shadow: 0 0 0 2px #2c2c30, 0 30px 80px rgba(0, 0, 0, 0.6); }
    .block-container::-webkit-scrollbar { display: none; }
    .block-container::before {           /* Status bar: time and battery */
      content: "9:41"; position: absolute; top: 14px; left: 34px;
      font: 600 15px -apple-system, "Helvetica Neue", sans-serif;
      color: #111; }
    .block-container::after {            /* Camera notch */
      content: ""; position: absolute; top: 10px; left: 50%;
      transform: translateX(-50%); width: 110px; height: 30px;
      background: #0d0d0f; border-radius: 20px; }
    section[data-testid="stMain"] { overflow: hidden; }
  }
</style>
""", unsafe_allow_html=True)

CHECK_INS = ["Good day", "Low-energy day", "Tough day"]

st.title("Engage")
st.subheader("How are you today?")

for check_in in CHECK_INS:
    if st.button(check_in):
        st.session_state["check_in"] = check_in

if "check_in" in st.session_state:
    st.success(f"Check-in saved: {st.session_state['check_in']}")
    st.caption("Private. Only you can see this.")
