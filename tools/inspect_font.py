#!/usr/bin/env python3
"""Decode and verify the game font (extracted/files/1414.bin).

Format, as established by rendering glyphs and by the draw code at
0x02009A3C:

    offset 0x00  u16  cell width          14
    offset 0x02  u16  cell height         14
    offset 0x04  u16  bits per pixel      1
    offset 0x06  u16  padding             0
    offset 0x08  glyph 0 .. glyph 4609, 28 bytes each:
                 14 rows, one u16 per row, bit 15 = leftmost pixel,
                 ink is right-aligned inside the 14 px cell.

Glyph index rules (identical in the draw, advance and measure routines):
    single byte 0x20..0x7E   index = byte - 0x20          (half width)
    single byte 0xFE         index = 0x24 (ellipsis)
    double byte lead 0x81..0x9F / 0xE0..0xFD
        index = 0xE0 + (lead - 0x81) * 0xBC + col
        col   = low - 0x40   for 0x40..0x7E
        col   = low - 0x41   for 0x80..0xFD

Usage:
    python tools/inspect_font.py                 # checks + ASCII report
    python tools/inspect_font.py --glyph 0x21    # ASCII art of one glyph
    python tools/inspect_font.py --string 休日   # glyphs of a string
    python tools/inspect_font.py --sheet out.png --start 0 --count 512
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "extracted", "files", "1414.bin")

BASE = 0x08
STRIDE = 28          # 14 rows x 2 bytes
GLYPH_COUNT = 4610   # (len(file) - 8) / 28


def load(path=FONT):
    return open(path, "rb").read()


def header(data):
    return struct.unpack("<4H", data[:8])


def rows(data, index):
    off = BASE + index * STRIDE
    return [struct.unpack("<H", data[off + r * 2:off + r * 2 + 2])[0]
            for r in range(14)]


def art(data, index):
    out = []
    for v in rows(data, index):
        line = "".join("#" if (v >> (15 - i)) & 1 else "." for i in range(16))
        out.append(line)
    return "\n".join(out)


def index_of_code(code):
    """Unicode char -> glyph index, or None if the font cannot show it."""
    b = code.encode("shift_jis", "strict")
    if len(b) == 1:
        if 0x20 <= b[0] <= 0x7E:
            return b[0] - 0x20
        if b[0] == 0xFE:
            return 0x24
        return None
    lead, low = b[0], b[1]
    if not (0x81 <= lead <= 0x9F or 0xE0 <= lead <= 0xFD):
        return None
    if 0x40 <= low <= 0x7E:
        col = low - 0x40
    elif 0x80 <= low <= 0xFD:
        col = low - 0x41
    else:
        return None
    return 0xE0 + (lead - 0x81) * 0xBC + col


def sheet(data, start, count, path, cols=32, scale=1):
    from PIL import Image, ImageDraw
    cell = 16
    rows_n = (count + cols - 1) // cols
    img = Image.new("L", (cols * cell, rows_n * cell), 255)
    dr = ImageDraw.Draw(img)
    for k in range(count):
        idx = start + k
        if idx >= GLYPH_COUNT:
            break
        cx, cy = (k % cols) * cell, (k // cols) * cell
        dr.rectangle([cx, cy, cx + cell - 1, cy + cell - 1], outline=200)
        for y, v in enumerate(rows(data, idx)):
            for x in range(16):
                if (v >> (15 - x)) & 1:
                    img.putpixel((cx + x, cy + y), 0)
    if scale != 1:
        img = img.resize((img.width * scale, img.height * scale),
                         Image.NEAREST)
    img.save(path)
    return path


def check(data):
    print("font:", FONT)
    print("size:", len(data), "header (w,h,bpp,pad):", header(data))
    print("glyphs:", GLYPH_COUNT, "bytes/glyph:", STRIDE)
    print()
    print("ASCII 0x20-0x7E -> glyph 0x00-0x5E")
    blanks = []
    for c in range(0x20, 0x7F):
        if not any(rows(data, c - 0x20)):
            blanks.append(c)
    print("  blank glyphs:", "none (0x20 space is blank by design)"
          if blanks in ([], [0x20]) else [hex(b) for b in blanks])
    for ch in "Aa0?!,.'-: ":
        idx = index_of_code(ch)
        r = rows(data, idx)
        xs = [x for v in r for x in range(16) if (v >> (15 - x)) & 1]
        ys = [y for y, v in enumerate(r) if v]
        span = f"ink x{xs[0]}..{xs[-1]} y{ys[0]}..{ys[-1]}" if xs else "blank"
        print(f"  {ch!r:6s} idx 0x{idx:02x}  {span}")
    print()
    print("double-byte spot checks")
    for s in "休日あＡ":
        idx = index_of_code(s)
        ok = any(rows(data, idx))
        print(f"  {s} -> idx 0x{idx:04x} ink={'yes' if ok else 'NO'}")
    print()
    print("advance: 14 px cell, ASCII advance = 14 >> 1 = 7 px")
    print("  -> 256 px / 7 px = 36 ASCII chars per screen line")


def main(argv):
    data = load()
    if "--glyph" in argv:
        g = int(argv[argv.index("--glyph") + 1], 0)
        print(art(data, g))
        return 0
    if "--string" in argv:
        for ch in argv[argv.index("--string") + 1]:
            idx = index_of_code(ch)
            print(f"--- {ch} idx 0x{idx:04x}")
            print(art(data, idx))
        return 0
    if "--sheet" in argv:
        i = argv.index("--sheet")
        path = argv[i + 1]
        start = int(argv[argv.index("--start") + 1], 0) if "--start" in argv else 0
        count = int(argv[argv.index("--count") + 1], 0) if "--count" in argv else 512
        print(sheet(data, start, count, path))
        return 0
    check(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
