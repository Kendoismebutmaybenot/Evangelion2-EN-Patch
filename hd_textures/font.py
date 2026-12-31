"""The font image of the HD ISO: the characters of patch_iso.CHARS in a fixed order, and the same image with smooth letters at twice
the size."""
import struct

import cv2
import numpy as np

import names
from patch_iso import CHARS

RANGES = [(32, 128, 0), (160, 224, 3), (33088, 33984, 5), (34624, 34720, 27), (34944, 39040, 30)]    # codes -> row of 32 glyphs


def cells(hft):
    "[(x, y, 1-bit glyph)] as the game draws them into its 256x512 image"
    n = struct.unpack_from('<H', hft, 8)[0]
    w, h = hft[6], hft[7]
    size = w * h + 7 >> 3
    data = 10 + 4 * n
    extra = dict(struct.iter_unpack('<HH', hft[10:data]))
    out = []
    for slot, code in enumerate(c for a, b in CHARS for c in range(a, b + 1)):
        g = extra.get(code)
        if g is None:
            k, row = next((code - a, r) for a, b, r in RANGES if a <= code < b)
            g = row * 32 + k - (k + 0x40 >> 8) * 0x40
        bits = np.unpackbits(np.frombuffer(hft, np.uint8, size, data + g * size))[:w * h].reshape(h, w)
        out.append((slot % (256 // w) * w, slot // (256 // w) * h, bits))
    return out


def smooth(g):
    "2x glyph: round the corners at 8x (EPX, three times), soften the edge, scale down. Each cell on its own, so nothing bleeds over"
    a = np.pad(g, 2)
    for _ in range(3):
        u = np.pad(a, 1)
        up, right, left, down = u[:-2, 1:-1], u[1:-1, 2:], u[1:-1, :-2], u[2:, 1:-1]
        o = np.repeat(np.repeat(a, 2, 0), 2, 1)
        o[0::2, 0::2] = np.where((left == up) & (left != down) & (up != right), up, a)
        o[0::2, 1::2] = np.where((up == right) & (up != left) & (right != down), right, a)
        o[1::2, 0::2] = np.where((down == left) & (down != right) & (left != up), left, a)
        o[1::2, 1::2] = np.where((right == down) & (right != up) & (down != left), down, a)
        a = o
    f = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2.6)
    f = np.clip((f - .5) * 2.2 + .5, 0, 1)[16:-16, 16:-16]
    return cv2.resize(f, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)


def replacement(hft):
    "-> name, BGRA image"
    img, big = np.zeros((512, 256), np.uint8), np.zeros((1024, 512), np.float32)
    for x, y, g in cells(hft):
        h, w = g.shape
        img[y:y + h, x:x + w] = g * 15
        big[2 * y:2 * (y + h), 2 * x:2 * (x + w)] = smooth(g)
    palette = np.zeros((16, 4), np.uint8)
    palette[15] = 128
    alpha = (big * 128 + .5).astype(np.uint8)
    return '%x-%x-00002614' % (names.xxh(names.blocks(img, 4)), names.palette_hash(palette)), np.dstack([np.full_like(alpha, 128)] * 3 + [alpha])
