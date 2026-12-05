# Engage: pictures for the Ember, a chain of five 8x8 LIFX Tiles
#
# Pure functions of time, so the LIFX Tile Actor and the replica on the
# web page draw the same picture at the same moment.
#
#   frame(t, heart)  8 rows of 40 (red, green, blue) pixels, each 0 to 255
#
# Default picture: calm blobs of blue, green and orange that drift and
# merge. With "heart", a pulsing red heart covers the middle Tile.

import math

TILE_COUNT = 5
TILE_SIZE = 8
WIDTH = TILE_COUNT * TILE_SIZE
HEART_TILE = 2
PULSE_SECONDS = 1.6

HEART = [
    "........",
    ".XX..XX.",
    "XXX..XXX",
    "XXXXXXXX",
    ".XXXXXX.",
    "..XXXX..",
    "...XX...",
    "........"]
HEART_BRIGHT = (255, 25, 45)
HEART_DIM = (120, 10, 25)

# Colour, then speed and phase of the drift across and down the chain.
# A blob crosses the chain in 10 to 20 seconds.
BLOBS = [
    ((10, 60, 230),   0.155, 0.0, 0.215, 1.0),      # Deep blue
    ((0, 190, 200),   0.235, 2.1, 0.185, 3.3),      # Teal
    ((30, 200, 60),   0.195, 4.0, 0.295, 0.4),      # Green
    ((255, 110, 0),   0.135, 5.2, 0.245, 2.2),      # Orange
    ((70, 150, 255),  0.305, 1.3, 0.145, 5.0),      # Sky blue
    ((255, 170, 30),  0.175, 3.1, 0.335, 4.1)]      # Amber

def ambient(t):
    centers = [
        (color,
         (WIDTH - 1) / 2 * (1 + 1.1 * math.sin(t * fx + px)),
         (TILE_SIZE - 1) / 2 * (1 + 1.3 * math.sin(t * fy + py)),
         1 + 0.35 * math.sin(t * fx * 1.7 + py))         # Blob breathes
        for color, fx, px, fy, py in BLOBS]
    rows = []
    for y in range(TILE_SIZE):
        row = []
        for x in range(WIDTH):
            total = red = green = blue = 0.0
            for color, cx, cy, size in centers:
                weight = math.exp(
                    -((x - cx) ** 2 + 3 * (y - cy) ** 2) / (22.0 * size))
                weight = weight ** 2 + 1e-30     # The nearest blob dominates
                total += weight
                red += weight * color[0]
                green += weight * color[1]
                blue += weight * color[2]
            row.append((int(red / total), int(green / total), int(blue / total)))
        rows.append(row)
    return rows

def frame(t, heart=False):
    rows = ambient(t)
    if heart:
        color = HEART_BRIGHT if (t % PULSE_SECONDS) < PULSE_SECONDS / 2  \
            else HEART_DIM
        offset = HEART_TILE * TILE_SIZE
        for y, line in enumerate(HEART):
            for x, cell in enumerate(line):
                if cell == "X":
                    rows[y][offset + x] = color
    return rows

def tile_pixels(rows, tile):
    offset = tile * TILE_SIZE
    return [rows[y][offset + x]
            for y in range(TILE_SIZE) for x in range(TILE_SIZE)]
