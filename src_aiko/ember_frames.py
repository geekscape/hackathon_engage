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

# Colour, then speed and phase of the drift across and down the chain
BLOBS = [
    ((30, 90, 200),   0.050, 0.0, 0.071, 1.0),
    ((20, 160, 170),  0.083, 2.1, 0.059, 3.3),
    ((60, 170, 90),   0.067, 4.0, 0.097, 0.4),
    ((240, 140, 40),  0.043, 5.2, 0.081, 2.2),
    ((90, 150, 230),  0.101, 1.3, 0.047, 5.0),
    ((250, 175, 90),  0.059, 3.1, 0.113, 4.1)]

def ambient(t):
    centers = [
        (color,
         (WIDTH - 1) / 2 * (1 + math.sin(t * fx + px)),
         (TILE_SIZE - 1) / 2 * (1 + math.sin(t * fy + py)))
        for color, fx, px, fy, py in BLOBS]
    rows = []
    for y in range(TILE_SIZE):
        row = []
        for x in range(WIDTH):
            total = red = green = blue = 0.0
            for color, cx, cy in centers:
                weight = math.exp(
                    -((x - cx) ** 2) / 60.0 - ((y - cy) ** 2) / 14.0) + 1e-6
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
