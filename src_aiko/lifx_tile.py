#!/usr/bin/env python3
#
# Engage: LIFX Tile as an Aiko Services Actor. Shows a pulsing heart.
#
# Usage
# ~~~~~
#   ./src_aiko/lifx_tile.py
#
# Remote function calls: (heart) and (off)

import aiko_services as aiko
from aiko_services.main import event

HEART = [
    ".XX..XX.",
    "XXXXXXXX",
    "XXXXXXXX",
    "XXXXXXXX",
    ".XXXXXX.",
    "..XXXX..",
    "...XX...",
    "........"]
OFF = (0, 0, 0, 3500)
PULSE_SECONDS = 0.8

def heart_colors(brightness):
    red = (0, 65535, brightness, 3500)
    return [red if cell == "X" else OFF for row in HEART for cell in row]

class LifxTile(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)
        from lifxlan import LifxLAN
        self._tiles = LifxLAN().get_tilechain_lights()
        self._bright = True
        self._pulsing = False
        self.share.update({"tiles": len(self._tiles), "showing": "off"})
        self.logger.info(f"LIFX Tile chains found: {len(self._tiles)}")

    def heart(self):
        """Show a pulsing red heart. Wire form: (heart)"""
        if not self._pulsing:
            self._pulsing = True
            event.add_timer_handler(self._pulse, PULSE_SECONDS)
        self.ec_producer.update("showing", "heart")
        self._pulse()

    def off(self):
        """Stop the heart and clear the Tile. Wire form: (off)"""
        if self._pulsing:
            self._pulsing = False
            event.remove_timer_handler(self._pulse)
        self.ec_producer.update("showing", "off")
        self._draw([OFF] * 64)

    def _pulse(self):
        self._bright = not self._bright
        self._draw(heart_colors(50000 if self._bright else 12000))

    def _draw(self, colors):
        for tile in self._tiles:
            try:
                tile.set_power("on")
                tile.set_tile_colors(0, colors, int(PULSE_SECONDS * 500))
            except Exception as exception:
                self.logger.error(f"LIFX Tile: {exception}")

if __name__ == "__main__":
    lifx_tile = aiko.compose_instance(LifxTile, aiko.actor_args("lifx_tile"))
    aiko.process.run()
