#!/usr/bin/env python3
#
# Engage: Aiko Services "hello world" Actor
#
# Starts an Actor called "ember".
# The Actor can be discovered via the Aiko Services Registrar.
# The method "thinking_of_you(name)" can then be invoked remotely,
# see "ember_client.py".
#
# Usage
# ~~~~~
#   Terminal session 1: mosquitto and aiko_registrar must be running
#   Terminal session 2: ./src_aiko/ember.py
#   Terminal session 3: ./src_aiko/ember_client.py [Bob]

import aiko_services as aiko

class Ember(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)
        self.share.update({"source_file": __file__, "thinking_of_you": ""})
        print(f"MQTT topic: {self.topic_in}")

    def thinking_of_you(self, name):
        """Show that a trusted person is thinking of the Patient.

        name: the trusted person
        Wire form: (thinking_of_you name)
        Shared state: "thinking_of_you" is set to name
        """
        self.ec_producer.update("thinking_of_you", name)
        self.logger.info(f"{name} is thinking of you")

if __name__ == "__main__":
    init_args = aiko.actor_args("ember")
    ember = aiko.compose_instance(Ember, init_args)
    aiko.process.run()
