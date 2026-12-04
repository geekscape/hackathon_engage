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

import streamlit as st

st.set_page_config(
    page_title="Engage", page_icon="🧡", layout="centered",
    initial_sidebar_state="collapsed")

st.markdown("""
<style>
  .block-container { max-width: 480px; padding-top: 2rem; }
  div.stButton > button {
    width: 100%; min-height: 4rem; font-size: 1.25rem; border-radius: 1rem; }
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
