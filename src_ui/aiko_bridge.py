# Engage: bridge between the Streamlit process and Aiko Services
#
# Makes the Streamlit server process an Aiko Services process.
# - Page to Actor: remote function calls on the discovered "ember" proxy
# - Actor to page: the Actor's shared state, mirrored into "state"
#
# Usage
# ~~~~~
#   import streamlit as st
#   from aiko_bridge import Bridge
#
#   @st.cache_resource
#   def get_bridge():
#       return Bridge()

import os
import sys
import threading

import aiko_services as aiko

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src_aiko"))
from ember import Ember

class EngageUI(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)

class Bridge:
    def __init__(self):
        self.ember = None       # Remote proxy, None until discovered
        self.state = {}         # Mirror of the Ember Actor's shared state
        self._consumer = None

        self._actor = aiko.compose_instance(
            EngageUI, aiko.actor_args("engage_ui"))
        aiko.do_discovery(
            Ember, aiko.ServiceFilter("*", "ember", "*", "*", "*", "*"),
            self._ember_add_handler, self._ember_remove_handler)
        threading.Thread(target=aiko.process.run, daemon=True).start()

    def _ember_add_handler(self, service_details, ember):
        topic_path = service_details[0]
        self._consumer = aiko.ECConsumer(
            self._actor, 0, self.state, f"{topic_path}/control")
        self.ember = ember

    def _ember_remove_handler(self, service_details):
        self.ember = None
        if self._consumer:
            self._consumer.terminate()
            self._consumer = None
