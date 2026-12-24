#!/usr/bin/env python3
"""Render sample lines with the game font to compare spacing/look.

Same 1414.bin is shipped by Style Book - Cinnamoroll and Style Book - Junior
City (identical MD5), so the glyph art is byte-for-byte the same file.  What
differs between the two patches is the *tracking* the engine uses:

    Cinnamoroll patch  English written as full-width Shift-JIS Latin
                       (chr(0xFEE0) mapping), so every char takes a 14 px cell
    Junior City        plain ASCII, drawn at half width (7 px advance)

This script draws the same sentence in both styles plus a 14 px ASCII variant
so the three looks can be compared side by side.
"""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "extracted", "files", "1414.bin")

BASE, STRIDE, ROWS = 0x08, 28, 14
FULLW = [chr(ord(c) + 0xFEE0) for c in
         "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"]
FULLW_MAP = dict(zip(
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", FULLW))
FULLW_MAP.update({" ": "\u3000", "!": "\uff01", "?": "\uff1f",
                  ".": "\uff0e", ",": "\uff0c", "-": "\uff0d", ":": "\uff1a"})


def glyph_bits(data, index):
    off = BASE + index * STRIDE
    return [[(int.from_bytes(data[off + r * 2:off + r * 2 + 2], "little")
              >> (15 - x)) & 1 for x in range(16)] for r in range(ROWS)]


def index_of(ch, data):
    """Unicode char -> glyph index (same rules as tools/inspect_font.py)."""
    b = ch.encode("cp932")
    if len(b) == 1:
        return b[0] - 0x20 if 0x20 <= b[0] <= 0x7E else None
    lead, low = b[0], b[1]
    if not (0x81 <= lead <= 0x9F or 0xE0 <= lead <= 0xFD):
        return None
    col = low - 0x40 if 0x40 <= low <= 0x7E else low - 0x41
    if not 0x00 <= col < 0xC0:
        return None
    return 0xE0 + (lead - 0x81) * 0xBC + col


def draw_line(data, text, advance, scale=3, pad=8):
    bits = [glyph_bits(data, index_of(ch, data)) for ch in text]
    width = pad * 2 - 2 + advance * len(text) + 14
    height = pad * 2 + ROWS
    img = Image.new("L", (width * scale, height * scale), 255)
    x = pad
    for g in bits:
        for y, row in enumerate(g):
            for gx, v in enumerate(row):
                if v:
                    px, py = (x + gx) * scale, (pad + y) * scale
                    for dy in range(scale):
                        for dx in range(scale):
                            img.putpixel((px + dx, py + dy), 0)
        x += advance
    return img


def main():
    data = open(FONT, "rb").read()
    lines = [
        ("half-width ASCII, 7 px advance (Junior City now)",
         "Hi! I am", 7),
        ("same glyphs, 14 px advance",
         "Hi! I am", 14),
        ("full-width Latin, 14 px advance (Cinnamoroll patch)",
         "".join(FULLW_MAP[c] for c in "Hi! I am"), 14),
    ]
    imgs = [draw_line(data, t, a) for _, t, a in lines]
    width = max(i.width for i in imgs)
    height = sum(i.height for i in imgs)
    out = Image.new("L", (width, height), 255)
    y = 0
    for im in imgs:
        out.paste(im, (0, y))
        y += im.height
    path = os.path.join(ROOT, "_font_specimen.png")
    out.save(path)
    print(path, out.size)
    for label, _, _ in lines:
        print("  line:", label)


if __name__ == "__main__":
    sys.exit(main())
