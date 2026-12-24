#!/usr/bin/env python3
"""Paint English into the baked Japanese label art that Cinnamoroll did not
cover (the files whose original art differs between the two games).

Runs off the untouched retail files in extracted_text/translations/original
(falling back to extracted/files on the first run) and writes the patched
NCGR bytes into extracted/files.  tools/build_demo.py calls apply() before the
dsd build, so the result is reproducible.

    python tools/art_pass.py --preview <dir>   # write before/after PNGs only
"""
import argparse
import collections
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "artlib"))

import patch_art          # noqa: E402
import paint              # noqa: E402
import patch_bg           # noqa: E402
import hard_art           # noqa: E402

FILES = os.path.join(ROOT, "extracted", "files")
ORIG = os.path.join(ROOT, "extracted_text", "translations", "original")

SPRITE_BASES = ("i_01", "diary_i2", "prof_i2", "shop_i", "shop_i4", "time_i",
                "menu_icon", "commu_i3", "commu_i4", "sche_i", "help_i7", "help_i8",
                "i_16", "like00", "portal_i2", "signe_i2", "fuku")
KEYBOARD_BASES = tuple("pennyu%02d" % i
                       for i in list(range(2, 4)) + list(range(5, 24)))
SCREEN_BASES = (("prof_01", "diary10_2", "emoji02", "emoji10",
                 "c_day", "c_week", "sche01", "prof_02", "prof_05",
                 "pocket_01", "memory01", "shop_bg2")
                + tuple("page%02d_2" % i for i in range(1, 13))
                + KEYBOARD_BASES)
NAMES = tuple(b + ".NCGR" for b in SPRITE_BASES) + tuple(
    b + ext for b in SCREEN_BASES for ext in (".NCGR", ".NSCR"))


def pristine(name):
    """Untouched retail bytes for a file (backup first, then live copy)."""
    for d in (ORIG, FILES):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return open(p, "rb").read()
    raise SystemExit("missing asset: " + name)


def load_sprite(base):
    return patch_art.SpriteSet(pristine(base + ".NCER"), pristine(base + ".NCGR"),
                               pristine(base + ".NCLR"))


# ------------------------------------------------------------------ i_01
# round "もどる" button (cells 0/1), 24x24.  cells 2/3 are the "?" help button
# and stay as they are.
def paint_i01(sp):
    for cell in (0, 1):
        _info, msg = paint.paint_rect(sp, cell, (3, 6, 21, 17), lines=["BACK"],
                                      font="5x7", scale=1, gap=0)
        print("  i_01 cell %d: BACK %s" % (cell, msg))


# --------------------------------------------------------------- diary_i2
# drawing screen's tool pair: けす / かく as 40x32 blue pills and 40x24
# orange twins.  Same layout and palette indices as Cinnamoroll's retail copy.
DIARY = [
    (1, "ERASE", 13, 3, (4, 8, 36, 24)),
    (3, "DRAW", 13, 3, (4, 8, 36, 24)),
    (2, "ERASE", 14, 5, (5, 3, 36, 18)),
    (4, "DRAW", 14, 5, (5, 3, 36, 18)),
]


def paint_diary(sp):
    for cell, word, fill, ink, rect in DIARY:
        w, h, idx, ref = sp.canvas(cell)
        x0, y0, x1, y1 = rect
        for y in range(y0, min(y1, h)):
            for x in range(x0, min(x1, w)):
                idx[y][x] = fill
        m = paint.mask(word, "5x7", 1, 1)
        if len(m[0]) > x1 - x0:
            print("  !! diary_i2 cell %d: %r is %d px, slot %d" %
                  (cell, word, len(m[0]), x1 - x0))
        ox = x0 + (x1 - x0 - len(m[0])) // 2
        oy = y0 + (y1 - y0 - len(m)) // 2
        paint.blit(idx, m, ox, oy, ink)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  diary_i2 cell %d: %s at %d,%d (%dx%d)" %
              (cell, word, ox, oy, len(m[0]), len(m)))


# --------------------------------------------------------------- prof_i2
# FRIENDS menu pills, six 152x48 rounded buttons.  Even cells are the blue
# bordered "じぶんのプロフィール" (body tiles), odd cells the orange bordered
# "ともだちのプロフィール" (their label sits in a layer over a shared body).
PROF = [
    # blue-bordered pills: shared body = じぶんのプロフィール, layers on 2 / 4
    (0, "MY PROFILE", "body", 1),
    (2, "FRIEND PROFILE", "layer", 1),
    (4, "NEW FRIEND", "layer", 1),
    # orange-bordered pills: shared body = ともだちのプロフィール, layers on 1 / 5
    (3, "FRIEND PROFILE", "body", 11),
    (1, "MY PROFILE", "layer", 11),
    (5, "NEW FRIEND", "layer", 11),
]
PROF_BAND = (8, 13, 144, 32)
PROF_FILL = 15


def paint_prof(sp):
    for cell, word, how, ink in PROF:
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        x0, y0, x1, y1 = PROF_BAND
        x1, y1 = min(x1, w), min(y1, h)
        if how == "layer":
            own_tiles = sp.cell_tiles(cell) - sp.shared_tiles(cell)
            if not own_tiles:
                print("  !! prof_i2 cell %d: no own tiles" % cell)
                continue
            mask = [[any(t in own_tiles for (t, _, _) in rs) for rs in row]
                    for row in ref]
            stray = [[bool(rs) and not mask[y][x] and PROF_FILL != idx[y][x]
                      and x0 <= x < x1 and y0 <= y < y1
                      for x, rs in enumerate(row)]
                     for y, row in enumerate(ref)]
            tiles = own_tiles
        else:
            protected = set()
            for other in range(len(sp.ncer.cells)):
                if other != cell:
                    protected |= (sp.cell_tiles(other) - sp.shared_tiles(other))
            tiles, mask, stray = sp.cell_tiles(cell) - protected, None, None
        m = paint.mask(word, "3x7", 2, 1)
        mw = len(m[0])
        if mw > x1 - x0:
            print("  !! prof_i2 cell %d: %r is %d px, band is %d" %
                  (cell, word, mw, x1 - x0))
            continue
        for y in range(y0, y1):
            for x in range(x0, x1):
                if mask is None or mask[y][x]:
                    idx[y][x] = PROF_FILL
        ox = x0 + (x1 - x0 - mw) // 2
        oy = y0 + ((y1 - y0) - len(m)) // 2
        paint.blit(idx, m, ox, oy, ink)
        if stray is not None:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if stray[y][x]:
                        idx[y][x] = PROF_FILL
        sp.commit(idx, ref, tiles=tiles, mask=mask)
        if stray is not None:
            sp.commit(idx, ref, tiles=None, mask=stray)
        print("  prof_i2 cell %d: %s at %d,%d (%dx%d, %s)" %
              (cell, word, ox, oy, mw, len(m), how))


# --------------------------------------------------------------- shop_i / shop_i4
# 216x32 header plates: アイテムショップ / アイテムメニュー.  Cinnamoroll clears
# the artwork inside the plate to white and sets the word in the narrow 3x7
# font at 2x, red ink with a dark outline.
SHOP = (("shop_i", "ITEM SHOP"), ("shop_i4", "ITEM MENU"))


def paint_shop(sp, label):
    w, h, idx, ref = sp.canvas(0)
    # Erase only the Japanese title between the two yellow stars (the text is
    # at x29..123, y4..20; the stars end at x23 and start at x125).  Use the
    # plate's pale blue background, not a white bar, so both stars stay whole.
    for y in range(3, 21):
        for x in range(28, 125):
            idx[y][x] = 12
    m = paint.mask(label, "3x7", 2, 1)
    ox = 28 + (97 - len(m[0])) // 2
    oy = 3 + (18 - len(m)) // 2
    paint.blit(idx, m, ox, oy, 5, 1)
    sp.commit(idx, ref, tiles=sp.cell_tiles(0))
    print("  shop: %s at %d,%d (%dx%d)" % (label, ox, oy, len(m[0]), len(m)))


# --------------------------------------------------------------- time_i
# Alarm screen's sound picker.  Cells 0/1 hold the おしらせ音 pill, the sound
# field and the default chime; cells 2-15 stack their own text layer over that
# shared field; cell 16 is the セットされている時間 label.  So the pill and the
# default chime are painted once into the shared tiles, and every other chime
# is written through its own layer's tiles only.
ALARM_SOUNDS = ["BEEP", "RING RING",
                "JINGLE 1", "JINGLE 2", "JINGLE 3", "JINGLE 4",
                "JINGLE 5", "JINGLE 6"]
ALARM_LABEL = "ALARM TIME"


def paint_time_i(sp):
    all_tiles = {ci: sp.cell_tiles(ci)
                 for ci in range(len(sp.ncer.cells))}
    _info, msg = paint.paint_rect(sp, 0, rect=(5, 5, 50, 24), lines=["SOUND"],
                                  font="3x5", scale=2, gap=1, bg_i=9, text_i=15,
                                  outline=False)
    print("  time_i cell 0: SOUND %s" % msg)
    # keep the shared default chime inside the area every list cell's own
    # layer covers (canvas x 64..144 on cell 0, x 8..96 on cell 1), else the
    # old default shows past the shorter list labels
    _info, msg = paint.paint_rect(sp, 0, rect=(66, 7, 142, 25),
                                  lines=[ALARM_SOUNDS[0]], font="3x5", scale=2,
                                  gap=1, bg_i=15, text_i=2, outline=False)
    print("  time_i cell 0: %s %s" % (ALARM_SOUNDS[0], msg))
    _info, msg = paint.paint_rect(sp, 1, rect=(10, 8, 94, 24),
                                  lines=[ALARM_SOUNDS[0]], font="3x5", scale=2,
                                  gap=1, bg_i=12, text_i=1, outline=False)
    print("  time_i cell 1: %s %s" % (ALARM_SOUNDS[0], msg))

    def own_label(cell, word, bg, ink):
        """Paint one sound into the cell's own stacked text layer."""
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        others = set()
        for ci2, tiles in all_tiles.items():
            if ci2 != cell:
                others |= tiles
        owned = all_tiles[cell] - others
        if not owned:
            raise SystemExit("time_i cell %d: no tiles of its own" % cell)
        objs = sp.objects(cell)
        minx = min(o['x'] for o in objs)
        miny = min(o['y'] for o in objs)
        lyr = [o for o in objs if sp._tiles_of([o]) <= owned]
        x0 = min(o['x'] for o in lyr) - minx
        x1 = max(o['x'] + o['w'] for o in lyr) - minx
        y0 = min(o['y'] for o in lyr) - miny
        y1 = max(o['y'] + o['h'] for o in lyr) - miny
        for y in range(y0, y1):
            for x in range(x0, x1):
                if any(ti in owned and sp.tiles[ti][sy * 8 + sx]
                       for ti, sx, sy in ref[y][x]):
                    idx[y][x] = bg
        m = paint.mask(word, "3x5", 2, 1)
        if len(m[0]) > x1 - x0:
            raise SystemExit("time_i cell %d: %r is %d px, the label is %d px"
                             % (cell, word, len(m[0]), x1 - x0))
        paint.blit(idx, m, x0 + (x1 - x0 - len(m[0])) // 2,
                   y0 + (y1 - y0 - len(m)) // 2, ink)
        sp.commit(idx, ref, tiles=owned)
        return owned, (x0, y0, x1, y1)

    for k, word in enumerate(ALARM_SOUNDS[1:], start=1):
        for cell in (2 * k, 2 * k + 1):
            even = cell % 2 == 0
            owned, box = own_label(cell, word, 15 if even else 12,
                                   2 if even else 1)
            print("  time_i cell %d: %s in %s, %d tiles"
                  % (cell, word, box, len(owned)))

    _info, msg = paint.paint_rect(sp, 16, rect=(6, 8, 151, 25),
                                  lines=[ALARM_LABEL], font="3x7", scale=2,
                                  gap=1, bg_i=15, text_i=2, outline=False)
    print("  time_i cell 16: %s %s" % (ALARM_LABEL, msg))


# --------------------------------------------------------------- menu_icon
# Main menu: five tea-cup labels over the coloured cups plus the small UFO
# button (うらしん).  Each label is a palette-0 sprite (black text with a white
# outline) laid over the cup art, so the painter clears only those label tiles
# back to transparent and draws the English word with the same ink/outline.
MENU_LABELS = [
    (0, "FRIENDS",  0, 56, 20, 30),
    (1, "DIARY",    8, 40, 20, 30),
    (2, "SCHEDULE", 0, 64, 20, 30),
    (3, "TOOLS",    8, 40, 20, 30),
    (4, "SHOP",     0, 48, 20, 30),
    (5, "UFO",      0, 40, 11, 20),
]


def paint_menu_icon(sp):
    all_tiles = {ci: sp.cell_tiles(ci)
                 for ci in range(len(sp.ncer.cells))}
    for ci, word, x0, x1, y0, y1 in MENU_LABELS:
        lab = [o for o in sp.objects(ci) if o['pal'] == 0]
        tiles = sp._tiles_of(lab)
        other = set()
        for ci2, ts in all_tiles.items():
            if ci2 != ci:
                other |= ts
        if tiles & other:
            raise SystemExit("menu_icon cell %d: label tiles are shared" % ci)
        w, h, idx, ref = sp.canvas(ci, front_first=True)
        mask = [[bool(rs) and rs[-1][0] in tiles for rs in row]
                for row in ref]
        for y in range(y0, min(y1, h)):
            for x in range(x0, min(x1, w)):
                if mask[y][x]:
                    idx[y][x] = 0
        m = paint.mask(word, "5x7", 1, 1)
        mw = len(m[0])
        if mw + 2 > x1 - x0:
            raise SystemExit("menu_icon cell %d: %r is %d px, label box is %d"
                             % (ci, word, mw, x1 - x0))
        ox = x0 + (x1 - x0 - mw) // 2
        oy = y0 + ((y1 - y0) - len(m)) // 2
        paint.blit(idx, m, ox, oy, 1, 7)
        sp.commit(idx, ref, tiles=tiles, mask=mask)
        print("  menu_icon cell %d: %s at %d,%d (%dx%d)"
              % (ci, word, ox, oy, mw, len(m)))


# --------------------------------------------------------------- prof_01
# The Members Card screen: blue pills with white kana and three 年/月/日
# units.  It is a background screen whose cells use several palette banks, so
# it is painted as a picture and matched back to each cell's own bank (the same
# method the Cinnamoroll patch uses for its screens).
PILL_BLUE = (24, 189, 255)
WHITE = (255, 255, 255)


def _round_mask(w, h, box, r):
    x0, y0, x1, y1 = box
    m = [[False] * w for _ in range(h)]
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            dx = 0
            if x < x0 + r:
                dx = x - (x0 + r)
            elif x >= x1 - r:
                dx = x - (x1 - r - 1)
            dy = 0
            if y < y0 + r:
                dy = y - (y0 + r)
            elif y >= y1 - r:
                dy = y - (y1 - r - 1)
            if (x < x0 + r or x >= x1 - r) and (y < y0 + r or y >= y1 - r):
                if dx * dx + dy * dy > r * r:
                    continue
            m[y][x] = True
    return m


def _draw_text(im, mask, box, lines, font, scale, gap, ink, valign="center"):
    """Blit a text mask centred in box, clipped to `mask`; return overflow px."""
    px = im.load()
    m = paint.mask(lines, font, scale, gap)
    x0, y0, x1, y1 = box
    ox = x0 + (x1 - x0 - len(m[0])) // 2
    if valign == "center":
        oy = y0 + (y1 - y0 - len(m)) // 2
    else:
        oy = y0 + valign
    over = 0
    for y in range(len(m)):
        for x in range(len(m[0])):
            if not m[y][x]:
                continue
            X, Y = ox + x, oy + y
            if 0 <= X < im.width and 0 <= Y < im.height and mask[Y][X]:
                px[X, Y] = ink
            else:
                over += 1
    return over, ox, oy, len(m[0]), len(m)


PROF01_PILLS = [
    # (box, radius, word)
    ((48, 0, 208, 16), 8, "MEMBERS CARD"),
    ((16, 28, 117, 44), 8, "NICKNAME"),
    ((16, 96, 104, 112), 8, "SURNAME"),
    ((16, 120, 104, 136), 8, "NAME"),
    ((16, 142, 117, 158), 8, "BIRTHDAY"),
]
PROF01_UNITS = [
    ((108, 160, 130, 178), "Y"),
    ((156, 160, 178, 178), "M"),
    ((204, 160, 226, 178), "D"),
]


def paint_prof01(screen):
    im = screen.image_rgb()
    px = im.load()
    allmask = [[True] * im.width for _ in range(im.height)]
    for box, r, word in PROF01_PILLS:
        mask = _round_mask(im.width, im.height, box, r)
        for y in range(im.height):
            for x in range(im.width):
                if mask[y][x]:
                    px[x, y] = PILL_BLUE
        # white ink on a white page: drawing past the pill's corner is a no-op.
        # 3x7 at 2x keeps the tile pool inside 256 slots with no merged blocks.
        over, ox, oy, mw, mh = _draw_text(im, allmask, box, word, "3x7", 2, 1, WHITE)
        print("  prof_01 %-13s %dx%d at %d,%d" % (word, mw, mh, ox, oy))
    for box, word in PROF01_UNITS:
        x0, y0, x1, y1 = box
        for y in range(y0, y1):
            for x in range(x0, x1):
                px[x, y] = WHITE
        mask = [[x0 <= x < x1 and y0 <= y < y1 for x in range(im.width)]
                for y in range(im.height)]
        over, ox, oy, mw, mh = _draw_text(im, mask, box, word, "5x7", 2, 1, PILL_BLUE)
        print("  prof_01 unit %-4s %dx%d at %d,%d  outside: %d" %
              (word, mw, mh, ox, oy, over))
    return im


def paint_diary10(screen):
    """Recent diary list header bar: さいきんのにっき."""
    im = screen.image_rgb()
    px = im.load()
    fill = (164, 222, 255)
    ink = (0, 131, 246)
    for y in range(18, 37):
        for x in range(28, 184):
            px[x, y] = fill
    m = paint.mask("RECENT DIARY", "3x7", 2, 1)
    ox = (4 + 204) // 2 - len(m[0]) // 2
    oy = 20
    for yy in range(len(m)):
        for xx in range(len(m[0])):
            if m[yy][xx]:
                px[ox + xx, oy + yy] = ink
    print("  diary10_2 RECENT DIARY %dx%d at %d,%d"
          % (len(m[0]), len(m), ox, oy))
    return im


def _flip(block, fx, fy):
    rows = [block[i * 8:(i + 1) * 8] for i in range(8)]
    if fy:
        rows = rows[::-1]
    if fx:
        rows = [r[::-1] for r in rows]
    return tuple(v for r in rows for v in r)


def _canon(block):
    """Canonical block + the (fx, fy) flip bits that rebuild `block` from it."""
    cands = {}
    for fx in (0, 1):
        for fy in (0, 1):
            cands[(fx, fy)] = _flip(block, fx, fy)
    # block is what the cell must show; the stored tile is the canonical form
    # and the map entry flips it.  So find (fx, fy) with flip(canonical)=block.
    best = min(cands.values())
    for fx in (0, 1):
        for fy in (0, 1):
            if _flip(best, fx, fy) == block:
                return best, fx, fy
    raise AssertionError("flip closure broken")


def _screen_wanted(screen, im):
    """Per-cell wanted index blocks for the painted picture."""
    px = im.load()
    stride = screen.map.width // 8
    cols = im.width // 8
    wanted = {}
    for ty in range(im.height // 8):
        for tx in range(cols):
            i = ty * stride + tx
            e = screen.entry(tx, ty)
            if e is None or (e & 0x3FF) >= len(screen.tiles):
                continue
            pal = screen.palette((e >> 12) & 0xF)
            cur = screen.cell_indices(i)
            out = []
            for sy in range(8):
                for sx in range(8):
                    rgb = px[tx * 8 + sx, ty * 8 + sy]
                    keep = cur[len(out)]
                    if pal[keep] == rgb:
                        out.append(keep)
                        continue
                    out.append(min(range(len(pal)), key=lambda k: sum(
                        (a - b) ** 2 for a, b in zip(pal[k], rgb))))
            wanted[i] = (tuple(out), pal, e)
    return wanted


def _put_screen_tiles(screen, im):
    """Write `im` into the screen's tile pool, sharing flips like retail does.

    The pool has 256 tiles.  If the screen needs more patterns than that,
    blocks that differ in a handful of near-identical pixels may share a slot
    (the same trick as Cinnamoroll's patch_bg).
    """
    wanted = _screen_wanted(screen, im)
    cells = collections.defaultdict(list)
    for i, (block, pal, e) in wanted.items():
        c, fx, fy = _canon(block)
        cells[c].append((i, fx, fy, pal))
    reps = sorted(cells, key=lambda c: -len(cells[c]))
    max_pool = len(screen.tiles)
    for limit in (0, 2, 3, 4, 6, 8, 12, 16, 24, 32):
        members = {c: list(v) for c, v in cells.items()}
        kept = []
        slot = {}
        merged = 0
        for c in reps:
            for rep in kept:
                diff = [n for n in range(64) if rep[n] != c[n]]
                if len(diff) > limit:
                    continue
                ok = True
                for i, fx, fy, pal in members[c]:
                    # pixel difference is measured in the cell's own colours
                    p_rep = _flip(rep, fx, fy)
                    p_c = _flip(c, fx, fy)
                    for n in diff:
                        if sum((a - b) ** 2 for a, b in zip(pal[p_rep[n]], pal[p_c[n]])) > 3 * 48 * 48:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    slot[c] = slot[rep]
                    members[rep].extend(members[c])
                    merged += 1
                    break
            else:
                slot[c] = len(kept)
                kept.append(c)
        if len(kept) <= max_pool:
            break
    else:
        raise SystemExit("screen needs %d tiles, pool holds %d" % (len(kept), max_pool))
    for s, c in enumerate(kept):
        screen.tiles[s] = list(c)
    for c, entries in members.items():
        for i, fx, fy, pal in entries:
            e = wanted[i][2]
            screen.map.entries[i] = (e & 0xF000) | (fx << 10) | (fy << 11) | slot[c]
    print("  pool: %d patterns (%d merged) of %d tiles" %
          (len(kept), merged, max_pool))


def _snap_to_banks(screen, im):
    """Snap each visible pixel to a colour its own cell's palette bank has.

    The pills are flat colour everywhere else on the screen, but a cell in
    another bank may only have a near shade (e.g. (32,197,255) for
    (24,189,255)).  Snapping first makes the picture exactly achievable.
    """
    out = im.copy()
    px_out = out.load()
    px = im.load()
    stride = screen.map.width // 8
    cols = im.width // 8
    for ty in range(im.height // 8):
        for tx in range(cols):
            e = screen.entry(tx, ty)
            if e is None:
                continue
            pal = screen.palette((e >> 12) & 0xF)
            for sy in range(8):
                for sx in range(8):
                    X, Y = tx * 8 + sx, ty * 8 + sy
                    rgb = px[X, Y]
                    px_out[X, Y] = min(pal, key=lambda c: sum(
                        (a - b) ** 2 for a, b in zip(c, rgb)))
    return out


def _apply_screen(base, painter):
    """Paint a background screen and write it back into its tiles."""
    screen = patch_bg.ScreenSet(pristine(base + ".NSCR"), pristine(base + ".NCGR"),
                                pristine(base + ".NCLR"))
    im = _snap_to_banks(screen, painter(screen))
    _put_screen_tiles(screen, im)
    # prove the bytes carry the picture
    back = patch_bg.ScreenSet(screen.nscr_bytes(), screen.to_bytes(),
                              screen.nclr_bytes())
    bimg = back.image_rgb(full=im.height > back.view[1])
    diff = sum(1 for y in range(im.height) for x in range(im.width)
               if bimg.getpixel((x, y)) != im.getpixel((x, y)))
    print("  %s: %d pixels do not survive tile write" % (base, diff))
    if diff:
        raise SystemExit("%s: written tiles do not render the painted picture" % base)
    return {base + ".NCGR": screen.to_bytes(), base + ".NSCR": screen.nscr_bytes()}


# ------------------------------------------------------------------ driver
def build():
    """Return {filename: new bytes} for every painted asset."""
    out = {}
    sp = load_sprite("i_01")
    paint_i01(sp)
    out["i_01.NCGR"] = sp.to_bytes()

    sp = load_sprite("diary_i2")
    paint_diary(sp)
    out["diary_i2.NCGR"] = sp.to_bytes()

    sp = load_sprite("prof_i2")
    paint_prof(sp)
    out["prof_i2.NCGR"] = sp.to_bytes()

    for base, label in SHOP:
        sp = load_sprite(base)
        paint_shop(sp, label)
        out[base + ".NCGR"] = sp.to_bytes()

    sp = load_sprite("time_i")
    paint_time_i(sp)
    out["time_i.NCGR"] = sp.to_bytes()

    sp = load_sprite("menu_icon")
    paint_menu_icon(sp)
    out["menu_icon.NCGR"] = sp.to_bytes()

    for base, fn in hard_art.SPRITE_PAINTERS.items():
        sp = load_sprite(base)
        fn(sp)
        out[base + ".NCGR"] = sp.to_bytes()

    out.update(_apply_screen("prof_01", paint_prof01))
    out.update(_apply_screen("diary10_2", paint_diary10))
    for base, fn in hard_art.SCREEN_PAINTERS.items():
        out.update(_apply_screen(base, fn))
    for base in KEYBOARD_BASES:
        out.update(_apply_screen(base,
                                 lambda s, b=base: hard_art.paint_keyboard(b, s)))
    return out


def preview(outdir):
    os.makedirs(outdir, exist_ok=True)

    def sheet(imgs):
        gap = 4
        W = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
        H = max(i.height for i in imgs)
        s = Image.new("RGBA", (W, H), (40, 40, 40, 255))
        x = 0
        for i in imgs:
            s.paste(i, (x, 0), i)
            x += i.width + gap
        return s.resize((W * 3, H * 3), Image.NEAREST)

    def render(sp):
        # front_first=True = the order the hardware draws in (label layer on top)
        return [sp.image(sp.canvas(ci, front_first=True)[2])
                for ci in range(len(sp.ncer.cells))]

    for base in SPRITE_BASES:
        sheet(render(load_sprite(base))).save(
            os.path.join(outdir, "before_%s.png" % base))
    global pristine
    real = pristine
    new = build()

    def fake(name):
        return new[name] if name in new else real(name)
    pristine = fake
    for base in SPRITE_BASES:
        sheet(render(load_sprite(base))).save(
            os.path.join(outdir, "after_%s.png" % base))
    pristine = real
    print("previews written to", outdir)


def apply(dry=False):
    out = build()
    if dry:
        return out
    for name, data in out.items():
        with open(os.path.join(FILES, name), "wb") as f:
            f.write(data)
    print("art pass       : %d files painted in extracted/files (%s)" %
          (len(out), ", ".join(sorted(out))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", metavar="DIR")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.preview:
        preview(args.preview)
        return 0
    apply(dry=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
