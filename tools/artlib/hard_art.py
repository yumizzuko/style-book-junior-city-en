"""Painters for the hard baked-in labels: shared-tile sprites, emoji stamps
and the on-screen kana keyboards."""
import collections

import paint


def _fill_rect(idx, x0, y0, x1, y1, val):
    H, W = len(idx), len(idx[0])
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            idx[y][x] = val


def _place(idx, box, mask, ink, outline=None):
    x0, y0, x1, y1 = box
    ox = x0 + (x1 - x0 - len(mask[0])) // 2
    oy = y0 + (y1 - y0 - len(mask)) // 2
    paint.blit(idx, mask, ox, oy, ink, outline)
    return ox, oy


def _draw_lines(idx, lines, font, scale, gap, line_gap, box, ink, outline=None):
    x0, y0, x1, y1 = box
    masks = [paint.mask(ln, font, scale, gap) for ln in lines]
    heights = [len(m) for m in masks]
    total = sum(heights) + line_gap * (len(masks) - 1)
    maxw = max(len(m[0]) for m in masks)
    ox = x0 + (x1 - x0 - maxw) // 2
    oy = y0 + (y1 - y0 - total) // 2
    for m in masks:
        paint.blit(idx, m, ox + (maxw - len(m[0])) // 2, oy, ink, outline)
        oy += len(m) + line_gap
    return maxw, total


# --------------------------------------------------------------- help_i7 / i8
HELP_I7 = [(0, "MONEY BOOK"), (1, "MONEY BOOK"), (2, "ALARM"),
           (3, "ALARM"), (4, "MEM CHECK"), (5, "MEM CHECK")]


def _clear_help_slot(idx, w, h, cell):
    fill = 15 if cell % 2 == 0 else 12
    for y in range(2, min(h, 28)):
        for x in range(2, min(w, 90)):
            if idx[y][x] not in (0, 1, 3, 5, 6):
                idx[y][x] = fill


def paint_help_i7(sp):
    for cell, word in HELP_I7:
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        _clear_help_slot(idx, w, h, cell)
        ox, oy = _place(idx, (5, 5, 88, 26),
                        paint.mask(word, "3x7", 2, 1), 2)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  help_i7 cell %d: %s at %d,%d" % (cell, word, ox, oy))


HELP_I8 = [(0, ["PROFILE", "SWAP"]), (1, ["PROFILE", "SWAP"]),
           (2, ["SHARE", "DIARY"]), (3, ["SHARE", "DIARY"]),
           (4, ["FIND", "FRIENDS"]), (5, ["FIND", "FRIENDS"])]


def paint_help_i8(sp):
    for cell, lines in HELP_I8:
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        _clear_help_slot(idx, w, h, cell)
        mw, mh = _draw_lines(idx, lines, "3x5", 2, 1, 1, (5, 5, 88, 26), 2)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  help_i8 cell %d: %s (%dx%d)" % (cell, "/".join(lines), mw, mh))


# ------------------------------------------------------------------ commu_i4
def paint_commu_i4(sp):
    w, h, idx, ref = sp.canvas(0, front_first=True)
    box = (4, 0, 212, 20)
    _fill_rect(idx, *box, 8)
    m = paint.mask("PROFILE SWAP LIST", "3x7", 2, 1)
    ox, oy = _place(idx, box, m, 15, 2)
    sp.commit(idx, ref, tiles=sp.cell_tiles(0))
    print("  commu_i4: PROFILE SWAP LIST at %d,%d" % (ox, oy))


# ---------------------------------------------------------------------- i_16
def paint_i_16(sp):
    for cell in (0, 1):
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        box = (4, 21, 60, 33)
        _fill_rect(idx, *box, 12)
        m = paint.mask("WHEN SET", "5x7", 1, 1)
        ox, oy = _place(idx, box, m, 1)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  i_16 cell %d: WHEN SET at %d,%d" % (cell, ox, oy))


# -------------------------------------------------------------------- like00
def paint_like00(sp):
    w, h, idx, ref = sp.canvas(13, front_first=True)
    box = (6, 13, 50, 22)
    _fill_rect(idx, *box, 15)
    m = paint.mask("THANKS", "5x7", 1, 1)
    ox, oy = _place(idx, box, m, 1)
    sp.commit(idx, ref, tiles=sp.cell_tiles(13))
    print("  like00 cell 13: THANKS at %d,%d" % (ox, oy))


# ------------------------------------------------------------------ portal_i2
def paint_portal_i2(sp):
    # tiles 0..12 are the shared small tsuki (month) glyph; blanking them
    # leaves the big blue numbers 1..12 that every cell already carries
    for t in range(13):
        sp.tiles[t] = [0] * 64
    print("  portal_i2: cleared shared month tiles 0..12")


# ------------------------------------------------------------------ signe_i2
def paint_signe_i2(sp):
    specs = [(0, "WRONG", (30, 66, 142, 89)),
             (1, "CORRECT", (36, 66, 126, 89))]
    for cell, word, box in specs:
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        _fill_rect(idx, *box, 0)
        m = paint.mask(word, "5x7", 2, 1)
        ox, oy = _place(idx, box, m, 3, 15)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  signe_i2 cell %d: %s at %d,%d" % (cell, word, ox, oy))


# -------------------------------------------------------------------- sche_i
SCHE_TEXT = {0: "DWM", 1: "D", 2: "D", 3: "W", 4: "W", 5: "W", 6: "M",
             7: "M", 8: "DWM", 9: "WM", 10: "WM", 11: "W", 12: "W"}


def paint_sche_i(sp):
    for ci, txt in SCHE_TEXT.items():
        w, h, idx, ref = sp.canvas(ci, front_first=True)
        bands = []
        for y in range(h):
            mode = collections.Counter(idx[y]).most_common(1)[0][0]
            xs = [x for x in range(4, min(16, w)) if idx[y][x] != mode]
            if not xs:
                continue
            if bands and y == bands[-1][1] + 1:
                bands[-1][1] = y
                bands[-1][2].update(xs)
            else:
                bands.append([y, y, set(xs)])
        bands = [b for b in bands if b[1] - b[0] + 1 >= 10]
        if len(bands) != len(txt):
            print("  !! sche_i cell %d: found %d bands for %r"
                  % (ci, len(bands), txt))
        for (y0, y1, xs), ch in zip(bands, txt):
            x0, x1 = min(xs), max(xs)
            for y in range(y0, y1 + 1):
                mode = collections.Counter(idx[y]).most_common(1)[0][0]
                for x in range(x0, x1 + 1):
                    idx[y][x] = mode
            m = paint.mask(ch, "3x5", 2, 1)
            _place(idx, (x0, y0, x1 + 1, y1 + 1), m, 1)
        sp.commit(idx, ref, tiles=sp.cell_tiles(ci))
        print("  sche_i cell %d: %s (%d bands)" % (ci, txt, len(bands)))


# ------------------------------------------------------------------ commu_i3
def paint_commu_i3(sp):
    # The banner tiles are shared by the connection stages (cells 0 and 2..9),
    # so writing through cell 0 gives every stage the English label.
    w, h, idx, ref = sp.canvas(0, front_first=True)
    box = (44, 241, 161, 256)
    _fill_rect(idx, *box, 15)
    m = paint.mask("CONNECTING", "3x5", 2, 1)
    ox, oy = _place(idx, box, m, 5)
    sp.commit(idx, ref, tiles=sp.cell_tiles(0))
    print("  commu_i3: CONNECTING at %d,%d" % (ox, oy))


# ---------------------------------------------------------------------- fuku
def paint_fuku(sp):
    specs = [(0, (27, 25, 60, 83), (27, 26, 60, 82)),
             (1, (38, 29, 72, 88), (38, 31, 72, 87))]
    for cell, wipe, box in specs:
        w, h, idx, ref = sp.canvas(cell, front_first=True)
        _fill_rect(idx, wipe[0], wipe[1], wipe[2], wipe[3], 2)
        mw, mh = _draw_lines(idx, ["LUCKY", "BAG"], "5x7", 1, 1, 3, box, 15)
        sp.commit(idx, ref, tiles=sp.cell_tiles(cell))
        print("  fuku cell %d: LUCKY/BAG (%dx%d)" % (cell, mw, mh))


SPRITE_PAINTERS = {
    "help_i7": paint_help_i7, "help_i8": paint_help_i8,
    "commu_i4": paint_commu_i4, "commu_i3": paint_commu_i3,
    "i_16": paint_i_16, "like00": paint_like00,
    "portal_i2": paint_portal_i2, "signe_i2": paint_signe_i2,
    "sche_i": paint_sche_i, "fuku": paint_fuku,
}


# ------------------------------------------------------------- emoji stamps
EMOJI_BLUE = (24, 115, 246)
EMOJI_WHITE = (255, 255, 255)


def _emoji_clear(px, x, y):
    for Y in range(y, y + 30):
        for X in range(x, x + 30):
            px[X, Y] = EMOJI_WHITE


def _rgb_blit(px, ox, oy, m, ink):
    for yy, row in enumerate(m):
        for xx, v in enumerate(row):
            if v:
                px[ox + xx, oy + yy] = ink


def _rgb_mask(px, x, y, w, h, m, ink):
    _rgb_blit(px, x + (w - len(m[0])) // 2, y + (h - len(m)) // 2, m, ink)


def _rgb_lines(px, x, y, w, h, lines, font, scale, gap, line_gap, ink):
    masks = [paint.mask(ln, font, scale, gap) for ln in lines]
    heights = [len(m) for m in masks]
    total = sum(heights) + line_gap * (len(masks) - 1)
    maxw = max(len(m[0]) for m in masks)
    ox = x + (w - maxw) // 2
    oy = y + (h - total) // 2
    for m in masks:
        _rgb_blit(px, ox + (maxw - len(m[0])) // 2, oy, m, ink)
        oy += len(m) + line_gap


def paint_emoji02(screen):
    im = screen.image_rgb()
    px = im.load()
    for r in range(4):
        for c in range(3):
            x, y = 145 + 32 * c, 17 + 32 * r
            _emoji_clear(px, x, y)
            k = r * 3 + c
            if k < 9:
                m = paint.mask(str(k + 1), "5x7", 3, 1)
                _rgb_mask(px, x, y, 30, 30, m, EMOJI_BLUE)
            elif k == 9:
                _rgb_lines(px, x, y, 30, 30, ["NB)"], "3x5", 2, 1, 1,
                           EMOJI_BLUE)
            else:
                # curly quotation marks: 66 = opening, 99 = closing
                m = paint.mask("66" if k == 10 else "99", "3x5", 3, 1)
                _rgb_mask(px, x, y, 30, 30, m, EMOJI_BLUE)
    print("  emoji02: 1-9, NB), quotes")
    return im


EMOJI10 = {(2, 0): ["KILO"], (2, 1): ["CEN", "TI"], (2, 2): ["GRAM"],
           (3, 0): ["TON"], (3, 1): ["MIL", "LI"], (3, 2): ["CAL", "ORIE"]}


def paint_emoji10(screen):
    im = screen.image_rgb()
    px = im.load()
    for (r, c), lines in EMOJI10.items():
        x, y = 145 + 32 * c, 17 + 32 * r
        _emoji_clear(px, x, y)
        _rgb_lines(px, x, y, 30, 30, lines, "3x5", 2, 1, 1, EMOJI_BLUE)
    print("  emoji10: KILO CENTI GRAM TON MILLI CALORIE")
    return im


# --------------------------------------------------------- on-screen keyboards
KB_BIG = [(137, 8, 30, 32), (169, 8, 30, 32), (201, 8, 30, 32),
          (137, 44, 30, 32), (169, 44, 30, 32)]
KB_SMALL = [(137 + 22 * c, 80, 20, 24) for c in range(5)]
KB_INK = (24, 115, 246)
KB_WHITE = (255, 255, 255)
KB_GREY = (156, 156, 156)
KB_YELLOW = (255, 246, 57)

KB_EMPTY = ("", "", "", "", "")
KB_BASE = (
    (("A", "I", "U", "E", "O"), ("A", "I", "U", "E", "O")),
    (("KA", "KI", "KU", "KE", "KO"), KB_EMPTY),
    (("SA", "SI", "SU", "SE", "SO"), KB_EMPTY),
    (("TA", "TI", "TU", "TE", "TO"), ("TSU",) + KB_EMPTY[1:]),
    (("NA", "NI", "NU", "NE", "NO"), KB_EMPTY),
    (("HA", "HI", "HU", "HE", "HO"), KB_EMPTY),
    (("MA", "MI", "MU", "ME", "MO"), KB_EMPTY),
    (("YA", "YU", "YO", "", ""), ("YA", "YU", "YO", "", "")),
    (("RA", "RI", "RU", "RE", "RO"), KB_EMPTY),
    (("WA", "WO", "N", "", ""), KB_EMPTY),
)
# pennyu14..23 repeat the same rows as pennyu03,05..13; pennyu04 is already English.
KB_FILES = (3, 5, 6, 7, 8, 9, 10, 11, 12, 13,
            14, 15, 16, 17, 18, 19, 20, 21, 22, 23)
KB_LAYOUTS = {"pennyu%02d" % n: KB_BASE[i % len(KB_BASE)]
              for i, n in enumerate(KB_FILES)}
KB_ROWS02 = [["A", "KA", "SA", "TA", "NA"],
             ["HA", "MA", "YA", "RA", "WA"],
             ["A", "KA", "SA", "TA", "NA"],
             ["HA", "MA", "YA", "RA", "WA"]]
KB_BOTTOM02 = ['"', "'", ".", ",", "!?"]


def _kb_mask(label, maxw, maxh):
    for font, scale, gap in (("5x7", 2, 1), ("3x5", 2, 1), ("3x5", 2, 0),
                             ("5x7", 1, 1), ("3x5", 1, 1)):
        try:
            m = paint.mask(label, font, scale, gap)
        except ValueError:
            continue
        if len(m[0]) <= maxw and len(m) <= maxh:
            return m
    return paint.mask(label, "3x5", 1, 1)


def _paint_key(px, x, y, w, h, label, fill=None):
    if fill is None:
        white = grey = yellow = 0
        for Y in range(y, y + h):
            for X in range(x, x + w):
                v = px[X, Y]
                if v == KB_WHITE:
                    white += 1
                elif v == KB_GREY:
                    grey += 1
                elif v == KB_YELLOW:
                    yellow += 1
        if yellow > 50:
            fill = KB_YELLOW
        else:
            fill = KB_WHITE if white >= grey else KB_GREY
    for Y in range(y, y + h):
        for X in range(x, x + w):
            px[X, Y] = fill
    if label:
        m = _kb_mask(label, w, h)
        ox = x + (w - len(m[0])) // 2
        oy = y + (h - len(m)) // 2
        for yy in range(len(m)):
            for xx in range(len(m[0])):
                if m[yy][xx]:
                    px[ox + xx, oy + yy] = KB_INK


def paint_keyboard(base, screen):
    im = screen.image_rgb()
    px = im.load()
    if base == "pennyu02":
        for r, row in enumerate(KB_ROWS02):
            y = [8, 33, 64, 89][r]
            for c, label in enumerate(row):
                _paint_key(px, 138 + 22 * c, y, 20, 23, label, fill=KB_YELLOW)
        for c, label in enumerate(KB_BOTTOM02):
            fill = KB_YELLOW if c == 4 else KB_WHITE
            _paint_key(px, 138 + 22 * c, 120, 20, 23, label, fill=fill)
    else:
        big, small = KB_LAYOUTS[base]
        for (x, y, w, h), label in zip(KB_BIG, big):
            _paint_key(px, x, y, w, h, label)
        for (x, y, w, h), label in zip(KB_SMALL, small):
            _paint_key(px, x, y, w, h, label)
    print("  %s: keyboard repainted" % base)
    return im


# --------------------------------------------------- screen RGB helpers
def _fill_rgb(im, box, color):
    px = im.load()
    W, H = im.size
    x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px[x, y] = color


def _blit_rgb(im, m, ox, oy, ink, outline=None):
    px = im.load()
    W, H = im.size
    h, w = len(m), len(m[0])
    if outline is not None:
        for y in range(h):
            for x in range(w):
                if not m[y][x]:
                    continue
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and m[yy][xx]:
                        continue
                    X, Y = ox + xx, oy + yy
                    if 0 <= X < W and 0 <= Y < H:
                        px[X, Y] = outline
    for y in range(h):
        for x in range(w):
            if m[y][x]:
                X, Y = ox + x, oy + y
                if 0 <= X < W and 0 <= Y < H:
                    px[X, Y] = ink


def _text_rgb(im, box, text, font, scale, gap, ink, outline=None,
              align="center", valign="center"):
    m = paint.mask(text, font, scale, gap)
    x0, y0, x1, y1 = box
    if align == "center":
        ox = x0 + (x1 - x0 - len(m[0])) // 2
    elif align == "right":
        ox = x1 - len(m[0])
    else:
        ox = x0
    if valign == "center":
        oy = y0 + (y1 - y0 - len(m)) // 2
    else:
        oy = y0
    _blit_rgb(im, m, ox, oy, ink, outline)
    return m


def _fit_text_rgb(im, box, text, ink, outline=None):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    for font, scale, gap in (("3x7", 2, 1), ("3x5", 2, 1),
                             ("5x7", 1, 1), ("3x7", 1, 1), ("3x5", 1, 1)):
        m = paint.mask(text, font, scale, gap)
        if len(m[0]) <= bw and len(m) <= bh:
            _text_rgb(im, box, text, font, scale, gap, ink, outline)
            return font, scale
    raise SystemExit("no font fits %r in %s" % (text, box))


def _restore_rows(im, box, src_x):
    """Fill `box` with the colour row `src_x` has, keeping row stripes."""
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        color = px[src_x, y]
        for x in range(x0, x1):
            px[x, y] = color


# ------------------------------------------------------------- c_day
def paint_c_day(screen):
    im = screen.image_rgb()
    white = (255, 255, 255)
    _fill_rgb(im, (10, 19, 94, 32), (65, 164, 246))
    _text_rgb(im, (10, 19, 94, 32), "TIME", "5x7", 1, 1, white)
    _fill_rgb(im, (98, 19, 228, 32), (0, 189, 246))
    _text_rgb(im, (98, 19, 228, 32), "DETAILS", "5x7", 1, 1, white)
    _fill_rgb(im, (10, 107, 228, 120), (246, 139, 139))
    _text_rgb(im, (10, 106, 228, 121), "TODAY'S EVENTS", "5x7", 1, 1, white)
    pink = (255, 197, 222)
    yellow = (255, 246, 156)
    ink = (0, 131, 246)
    _fill_rgb(im, (11, 123, 84, 136), pink)
    _text_rgb(im, (13, 122, 92, 136), "Calendar", "5x7", 1, 1, ink,
              align="left")
    _fill_rgb(im, (11, 139, 84, 152), pink)
    _text_rgb(im, (13, 138, 94, 152), "Birthday", "5x7", 1, 1, ink,
              align="left")
    _fill_rgb(im, (11, 163, 48, 176), yellow)
    _text_rgb(im, (13, 162, 92, 176), "Diary", "5x7", 1, 1, ink,
              align="left")
    _fill_rgb(im, (228, 75, 254, 91), white)
    _text_rgb(im, (228, 66, 254, 99), "DAY", "3x7", 1, 1, (0, 115, 189))
    _fill_rgb(im, (228, 105, 254, 121), (131, 213, 246))
    _text_rgb(im, (228, 101, 255, 125), "WEEK", "3x7", 1, 1, (0, 148, 213))
    _fill_rgb(im, (228, 136, 254, 152), (131, 213, 246))
    _text_rgb(im, (228, 127, 255, 160), "MONTH", "3x7", 1, 1, (0, 148, 213))
    print("  c_day: TIME DETAILS TODAY'S EVENTS Calendar Birthday Diary DAY WEEK MONTH")
    return im


# ------------------------------------------------------------ c_week
CWEEK_ROWS = [(18, 40), (41, 64), (65, 88), (89, 112), (113, 136),
              (137, 160), (161, 184)]
CWEEK_BG = [(255, 246, 156)] * 5 + [(180, 205, 255), (255, 172, 172)]
CWEEK_NAMES = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def paint_c_week(screen):
    im = screen.image_rgb()
    # rows share one 8 px tile phase so the letter tiles repeat (pool is 64)
    for i, ((y0, y1), bg, word) in enumerate(zip(CWEEK_ROWS, CWEEK_BG,
                                                 CWEEK_NAMES)):
        _fill_rgb(im, (8, y0, 39, y1), bg)
        m = paint.mask(word, "3x7", 2, 1)
        oy = 20 if i == 0 else y0 + 3
        _blit_rgb(im, m, 8 + (31 - len(m[0])) // 2, oy, (0, 115, 189))
    print("  c_week: MON TUE WED THU FRI SAT SUN")
    return im


# ------------------------------------------------------------ sche01
SCHE_PILLS = [(16, 32, "TITLE"), (56, 72, "START"),
              (88, 104, "END"), (128, 144, "DETAILS")]


def paint_sche01(screen):
    im = screen.image_rgb()
    white = (255, 255, 255)
    for y0, y1, word in SCHE_PILLS:
        fill = (255, 123, 123) if word == "DETAILS" else (90, 148, 255)
        _fill_rgb(im, (12, y0 + 2, 68, y1 - 2), fill)
        _text_rgb(im, (8, y0, 72, y1), word, "3x5", 2, 1, white)
    unit_ink = (106, 164, 255)
    for x0, y0, x1, y1, letter in [(160, 64, 177, 81, "H"),
                                   (207, 64, 229, 81, "M"),
                                   (160, 96, 177, 113, "H"),
                                   (207, 96, 229, 113, "M")]:
        _fill_rgb(im, (x0, y0, x1, y1), (255, 255, 230))
        _text_rgb(im, (x0, y0, x1, y1), letter, "5x7", 2, 1, unit_ink)
    print("  sche01: TITLE START END DETAILS H M")
    return im


# ------------------------------------------------------- pocket_01
def paint_pocket01(screen):
    im = screen.image_rgb()
    _fill_rgb(im, (183, 76, 213, 102), (164, 222, 255))
    _text_rgb(im, (179, 72, 216, 104), "DAY", "3x7", 2, 1, (0, 131, 246))
    print("  pocket_01: DAY")
    return im


# --------------------------------------------------------- shop_bg2
def paint_shop_bg2(screen):
    im = screen.image_rgb()
    _fill_rgb(im, (22, 1, 126, 21), (189, 238, 255))
    _text_rgb(im, (22, 1, 126, 21), "ITEM SHOP", "3x7", 2, 1,
              (255, 0, 0), (255, 255, 255))
    print("  shop_bg2: ITEM SHOP")
    return im


# --------------------------------------------------------- prof_02
def paint_prof02(screen):
    im = screen.image_rgb()
    _restore_rows(im, (32, 104, 126, 143), 122)
    _restore_rows(im, (32, 145, 122, 184), 122)
    ink = (0, 139, 197)
    _blit_rgb(im, paint.mask("REGISTER", "3x7", 2, 1), 36, 107, ink)
    _blit_rgb(im, paint.mask("FINISH", "3x7", 2, 1), 36, 126, ink)
    _blit_rgb(im, paint.mask("EDIT", "3x7", 2, 1), 36, 158, ink)
    print("  prof_02: REGISTER FINISH EDIT")
    return im


# ------------------------------------------------------- diary pages
PAGE_GLYPHS = [(179, "YEAR"), (209, "MONTH"), (241, "DAY")]
PAGE_CLEAR = [(169, 18, 190, 31), (198, 18, 221, 31), (232, 18, 250, 31)]


def paint_page(screen):
    im = screen.image_rgb()
    px = im.load()
    cols = collections.Counter(px[x, y] for y in range(16, 32)
                               for x in range(165, 252))
    bg = cols.most_common(1)[0][0]

    def dist(c):
        return sum(abs(a - b) for a, b in zip(c, bg))
    cand = [(dist(c), n, c) for c, n in cols.items()
            if dist(c) > 60 and n >= 10]
    ink = max(cand)[2] if cand else (24, 115, 246)
    for box, (cx, word) in zip(PAGE_CLEAR, PAGE_GLYPHS):
        _fill_rgb(im, box, bg)
        m = paint.mask(word, "3x7", 1, 1)
        _blit_rgb(im, m, cx - len(m[0]) // 2, 17, ink)
    return im


# --------------------------------------------------------- prof_05
PROF05_PILLS = [
    (10, 52, 143, "NICKNAME"), (66, 52, 118, "FACE"),
    (130, 52, 118, "SURNAME"), (186, 52, 118, "NAME"),
    (242, 52, 142, "BIRTHDAY"), (298, 52, 106, "ZODIAC"),
    (354, 52, 142, "BLOOD TYPE"), (410, 52, 130, "HEIGHT"),
    (466, 53, 167, "CHARM POINT"), (522, 52, 106, "TALENT"),
    (578, 52, 106, "HOBBY"), (634, 52, 214, "FAVOURITE"),
    (690, 52, 214, "FAVOURITE"), (746, 52, 214, "FAVOURITE"),
    (810, 52, 190, "FUTURE DREAM"), (866, 52, 170, "ABOUT ME"),
    (954, 52, 170, "CHARACTER"), (1074, 52, 170, "SIGNATURE"),
]


def paint_prof05(screen):
    im = screen.image_rgb(full=True)
    white = (255, 255, 255)
    cyan = (32, 189, 255)
    for y0, x0, x1, word in PROF05_PILLS:
        _fill_rgb(im, (x0 + 3, y0 + 2, x1 - 2, y0 + 16), cyan)
        _fit_text_rgb(im, (x0 + 6, y0 + 2, x1 - 4, y0 + 16), word, white)
    # birthday units 年 / 月 / 日 -> Y / M / D
    for cx, letter in [(118, "Y"), (159, "M"), (199, "D")]:
        _fill_rgb(im, (cx - 9, 262, cx + 9, 280), white)
        m = paint.mask(letter, "5x7", 2, 1)
        _blit_rgb(im, m, cx - len(m[0]) // 2, 264, cyan, (0, 90, 238))
    # zodiac / blood-type units
    _fill_rgb(im, (108, 318, 144, 337), white)
    _text_rgb(im, (108, 318, 144, 337), "SIGN", "3x7", 2, 1,
              cyan, (0, 90, 238))
    _fill_rgb(im, (110, 374, 144, 393), white)
    _text_rgb(im, (110, 374, 144, 393), "TYPE", "3x7", 2, 1,
              cyan, (0, 90, 238))
    print("  prof_05: 18 labels + Y/M/D SIGN TYPE")
    return im


# ------------------------------------------------------- memory01
MEM_ROW_BANDS = [(4, 40), (40, 72), (72, 104), (104, 136)]
MEM_LABEL_TOPS = [9, 41, 74, 106]
MEM_TOP_Y = [16, 48, 80, 112]
MEM_BOTTOM_Y = [27, 60, 94, 127]
MEM_LABELS = ["FRIEND LIST", "SCHEDULE", "DIARY", "MONEY BOOK"]


def paint_memory01(screen):
    im = screen.image_rgb()
    px = im.load()
    ink = (16, 139, 230)
    for i, ((rt, rb), label) in enumerate(zip(MEM_ROW_BANDS, MEM_LABELS)):
        bg = px[130, rt + 1]
        top = MEM_LABEL_TOPS[i]
        _fill_rgb(im, (6, top, 156, top + 14), bg)
        _blit_rgb(im, paint.mask(label, "3x7", 2, 1), 17, top, ink)
        _fill_rgb(im, (156, rt + 2, 250, rb), bg)
        # keep the gap where the game draws the number; every drawn pixel
        # stays in a bank-0 cell so the ink colour survives snapping
        top_y, bottom_y = MEM_TOP_Y[i], MEM_BOTTOM_Y[i]
        _text_rgb(im, (150, top_y, 200 if i == 0 else 184, top_y + 7),
                  "LEFT", "5x7", 1, 1, ink, align="right")
        if i == 0:
            _text_rgb(im, (236, top_y, 248, top_y + 7), "PPL", "3x7", 1, 1,
                      ink, align="right")
        else:
            _text_rgb(im, (224, top_y, 248, top_y + 7), "DAYS", "5x7", 1, 1,
                      ink, align="right")
        _text_rgb(im, (200, bottom_y, 248, bottom_y + 7), "% USED",
                  "5x7", 1, 1, ink, align="right")
    print("  memory01: FRIEND LIST SCHEDULE DIARY MONEY BOOK LEFT PPL DAYS % USED")
    return im


SCREEN_PAINTERS = {
    "emoji02": paint_emoji02,
    "emoji10": paint_emoji10,
    "c_day": paint_c_day,
    "c_week": paint_c_week,
    "sche01": paint_sche01,
    "pocket_01": paint_pocket01,
    "shop_bg2": paint_shop_bg2,
    "prof_02": paint_prof02,
    "prof_05": paint_prof05,
    "memory01": paint_memory01,
}
for _i in range(1, 13):
    SCREEN_PAINTERS["page%02d_2" % _i] = paint_page
