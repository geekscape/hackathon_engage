#!/usr/bin/env python3
#
# Engage: remote function call to the "ember" Actor, see "ember.py"
#
# Usage
# ~~~~~
#   ./src_aiko/ember_client.py [Bob]

import click

import aiko_services as aiko
from ember import Ember

@click.command("main")
@click.argument("name", default="Bob", required=False)

def main(name):
    """Send "thinking of you" to the Ember Actor"""

    aiko.do_command(
        Ember,
        aiko.ServiceFilter("*", "ember", "*", "*", "*", "*"),
        lambda ember: ember.thinking_of_you(name),
        terminate=True)

    aiko.process.run()

if __name__ == "__main__":
    main()
