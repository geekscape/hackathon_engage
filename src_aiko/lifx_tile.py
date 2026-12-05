#!/usr/bin/env python3
#
# Engage: the Ember, a chain of five LIFX Tiles, as an Aiko Services Actor
#
# Default picture: calm blobs of blue, green and orange that drift and
# merge. (heart) puts a pulsing red heart on the middle Tile, over them.
#
# Usage
# ~~~~~
#   ./src_aiko/lifx_tile.py
#
# Remote function calls: (heart) (off) (enable on) (enable off)

import colorsys
import time

import aiko_services as aiko
from aiko_services.main import event

from ember_frames import (
    HEART_BRIGHT, HEART_DIM, TILE_COUNT, frame, tile_pixels)

BRIGHTNESS = 0.45        # Ambient pictures stay gentle
FRAME_SECONDS = 0.8

def hsbk(rgb, heart):
    hue, saturation, value = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    if not heart:
        value *= BRIGHTNESS
    return (int(hue * 65535), int(saturation * 65535), int(value * 65535), 3500)

class LifxTile(aiko.Actor):
    def __init__(self, context):
        context.call_init(self, "Actor", context)
        from lifxlan import LifxLAN
        self._chains = LifxLAN().get_tilechain_lights()
        self._heart = False
        self._enabled = True
        self.share.update(
            {"chains": len(self._chains), "showing": "ambient"})
        self.logger.info(f"LIFX Tile chains found: {len(self._chains)}")
        for chain in self._chains:
            chain.set_power("on")
        event.add_timer_handler(self._draw, FRAME_SECONDS)

    def heart(self):
        """Show a pulsing red heart on the middle Tile. Wire form: (heart)"""
        self._heart = True
        self.ec_producer.update("showing", "heart")

    def off(self):
        """Remove the heart. Wire form: (off)"""
        self._heart = False
        self.ec_producer.update("showing", "ambient")

    def enable(self, flag):
        """Turn the Ember on or off. Wire form: (enable on) or (enable off)"""
        self._enabled = str(flag) == "on"
        self.ec_producer.update(
            "showing", "ambient" if self._enabled else "disabled")
        if not self._enabled:
            self._heart = False
            self._send([[(0, 0, 0)] * 40] * 8)

    def _draw(self):
        if self._enabled:
            self._send(frame(time.time(), self._heart))

    def _send(self, rows):
        for chain in self._chains:
            for tile in range(TILE_COUNT):
                colors = [
                    hsbk(rgb, rgb in (HEART_BRIGHT, HEART_DIM))
                    for rgb in tile_pixels(rows, tile)]
                try:
                    chain.set_tile_colors(
                        tile, colors, int(FRAME_SECONDS * 1000), rapid=True)
                except Exception as exception:
                    self.logger.error(f"LIFX Tile: {exception}")

if __name__ == "__main__":
    lifx_tile = aiko.compose_instance(LifxTile, aiko.actor_args("lifx_tile"))
    aiko.process.run()
