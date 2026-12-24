#!/usr/bin/env python3
"""Render a JC asset to a PNG for inspection / before-after checks.

    python tools/art_view.py cells i_01 [out.png] [--scale 3]
    python tools/art_view.py screen prof_01 [out.png]
    python tools/art_view.py tiles shop_i [out.png]

Reads extracted/files (or extracted_text/translations/original when the live
copy was already patched - pass --orig).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "artlib"))

import nitro2d            # noqa: E402
import patch_art          # noqa: E402
import patch_bg           # noqa: E402

FILES = os.path.join(ROOT, "extracted", "files")
ORIG = os.path.join(ROOT, "extracted_text", "translations", "original")


def rd(name, use_orig=False):
    for d in ((ORIG, FILES) if use_orig else (FILES, ORIG)):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return open(p, "rb").read()
    raise SystemExit("missing file: " + name)


def render_cells(base, scale=3, use_orig=False, only=None):
    sp = patch_art.SpriteSet(rd(base + ".NCER", use_orig), rd(base + ".NCGR", use_orig),
                             rd(base + ".NCLR", use_orig))
    imgs = []
    for ci in range(len(sp.ncer.cells)):
        if only is not None and ci != only:
            continue
        w, h, idx, ref = sp.canvas(ci)
        im = sp.image(idx)
        imgs.append((ci, im))
    gap = 4
    W = sum(im.width for _, im in imgs) + gap * (len(imgs) - 1)
    H = max(im.height for _, im in imgs)
    sheet = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    x = 0
    for ci, im in imgs:
        sheet.paste(im, (x, 0), im)
        print("  cell %d: %dx%d at x=%d" % (ci, im.width, im.height, x))
        x += im.width + gap
    sheet = sheet.resize((W * scale, H * scale), Image.NEAREST)
    return sheet


def render_screen(base, scale=3, use_orig=False):
    s = patch_bg.ScreenSet(rd(base + ".NSCR", use_orig), rd(base + ".NCGR", use_orig),
                           rd(base + ".NCLR", use_orig))
    im = s.image_rgb()
    print("  screen %dx%d, tiles=%d, banks=%d" %
          (im.width, im.height, len(s.tiles), len(s.nclr.colors) // 16))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def main():
    args = sys.argv[1:]
    use_orig = "--orig" in args
    args = [a for a in args if a != "--orig"]
    scale = 3
    only = None
    if "--scale" in args:
        i = args.index("--scale")
        scale = int(args[i + 1])
        del args[i:i + 2]
    if "--cell" in args:
        i = args.index("--cell")
        only = int(args[i + 1])
        del args[i:i + 2]
    if len(args) < 2:
        raise SystemExit(__doc__)
    kind, base = args[0], args[1]
    out = args[2] if len(args) > 2 else os.path.join(
        os.environ.get("TEMP", "/tmp"), "jc_art_%s_%s%s.png" % (
            kind, base, "_c%d" % only if only is not None else ""))
    if kind == "cells":
        im = render_cells(base, scale, use_orig, only)
    elif kind == "screen":
        im = render_screen(base, scale, use_orig)
    else:
        ncgr = nitro2d.NCGR(rd(base + ".NCGR", use_orig))
        nclr = nitro2d.NCLR(rd(base + ".NCLR", use_orig))
        im = nitro2d.tileset_png(ncgr.tiles, nclr.palette(0, ncgr.bpp), ncgr.bpp)
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    main()
