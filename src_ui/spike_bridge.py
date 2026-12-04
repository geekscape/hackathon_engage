#!/usr/bin/env python3
#
# Engage: spike for the Streamlit to Aiko Services bridge
#
# Usage
# ~~~~~
#   ./src_aiko/ember.py
#   streamlit run src_ui/spike_bridge.py

import streamlit as st

from aiko_bridge import Bridge

@st.cache_resource
def get_bridge():
    return Bridge()

bridge = get_bridge()

st.title("Engage bridge spike")

# Everything that depends on Aiko Services state is drawn in the fragment.
# A widget outside the fragment is not drawn again when the state changes.

@st.fragment(run_every=1)
def show_state():
    if bridge.ember is None:
        st.warning("Waiting for the Ember Actor")
        return
    if st.button("Thinking of you"):
        bridge.ember.thinking_of_you("Bob")
    name = bridge.state.get("thinking_of_you", "")
    st.metric("thinking_of_you", name if name else "(nobody yet)")

show_state()
