#!/usr/bin/env python3
"""Build the image-translation folders from the survey tables.

Reads   extracted_text/sections/*.md   (markdown tables: image | purpose |
                                       japanese | suggested english | difficulty)
Writes  images_to_translate/<family>/*.png   + images_to_translate/README.md
        images_for_agent/*.png                + images_for_agent/NOTES.md

Skip rules: difficulty "none" / "exclude" / "-", japanese "none"/"-"/"keep as is",
or the cell saying the art is already English.
"""
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECT = os.path.join(ROOT, "extracted_text", "sections")
SCREENS = os.path.join(ROOT, "decompiled", "graphics", "screens")
TILES = os.path.join(ROOT, "decompiled", "graphics", "tiles")
USER_DIR = os.path.join(ROOT, "images_to_translate")
AGENT_DIR = os.path.join(ROOT, "images_for_agent")

FAMILIES = [
    ("01_help", "help", "Tutorial / help pages (the 25-entry help index and help001-help025)"),
    ("02_profile", "prof|signe|menu_icon", "Members card, profile form, face select, signature"),
    ("03_schedule", "sche|c_day|c_week|c_month", "Schedule entry form and calendar day/week/month views"),
    ("04_diary", "diary|page0|page1", "Diary covers, spreads and recent-diary list"),
    ("05_money", "pocket", "Money book (pocket money ledger)"),
    ("06_memory", "memory", "Memory-check / data management screens"),
    ("07_shop", "shop", "Item shop"),
    ("08_stamps", "emoji|kaonyu", "Sticker and stamp palettes"),
    ("09_portal", "portal", "Portal / seasonal illustrations"),
    ("10_keyboards", "pennyu|einyu|nyu_bg", "On-screen keyboards and input screens"),
    ("11_misc", ".*", "Everything else (menus, backgrounds, logos)"),
]

# Tile atlases confirmed to contain kana drawn at 8px tile level.
SPRITE_SETS = [
    ("commu_i.png", "Friend-list / communication UI text"),
    ("shop_i.png", "Shop UI text"),
    ("diary_i2.png", "Diary UI text"),
    ("portal_i.png", "Portal UI text"),
    ("sche_i.png", "Schedule UI text"),
    ("prof_i.png", "Profile UI text"),
    ("menu_icon.png", "Menu labels and icons"),
    ("t_i_01.png", "Title / logo tiles (contains the スタイルブック wordmark)"),
]

USER_HEADER = """# Images you paint (IbisPaint-friendly)

Every PNG in this folder has Japanese **baked into the pixels**, and the art is
flat enough to repaint by hand: the letters sit on a single-colour background,
a plain pill, a bar, or a blank page. No tile editing is needed, so IbisPaint on
a tablet is enough.

## How to edit

1. Open the PNG. Do **not** resize the canvas — the game expects the original
   pixel size (most are 256x256; `helpmenu.png` is 256x800 and
   `prof_05.png` is 256x1136, so zoom in a lot, the glyphs are 8-16 px tall).
2. Fill the Japanese with the colour of the surface behind it (sample it with
   the eyedropper, a few px away from the letters). Never leave white holes.
3. Write the English in the **same style as the original**: white fill with a
   thin dark-blue outline on illustrated backgrounds, or dark-blue text on white
   pills. Use a pixel font (for example "Misaki Gothic" or "m5x7") at 8-12 px and
   turn anti-aliasing **off**, otherwise it looks blurry in-game.
4. Keep it short. These are 256 px wide NDS screens; a label that does not fit on
   one line is usually better abbreviated than wrapped.
5. Export as PNG, same file name, same size, and replace the file here (keep a
   copy of the original if you want to redo it).
6. Save with no alpha channel unless the original had transparency — the game
   loads these as 4bpp/8bpp indexed backgrounds and I convert them back.

## What is NOT here

* Text drawn as sprites / tiles (8 px kana living inside shared tilesets) is in
  `../images_for_agent/` — that needs tile-level editing, not painting.
* Text stored as plain strings (menus, dialogue, error messages, the 13
  `commentNN.csv` message banks) is not an image at all. See
  `../extracted_text/REPORT.md`.

## Files, by family

"""

AGENT_HEADER = """# Images the translator agent edits (tile-level work)

These carry Japanese that cannot be painted over in IbisPaint without breaking
the art: 8-pixel kana glyphs packed into shared tile atlases, or stamp palettes
whose tiles are reused by normal sprites. Editing them means finding the glyph
tiles, drawing replacement letter tiles at the same size, and repacking the
NCGR/NCLR — which is this folder's job, not yours.

## Contents

* `emoji0*.png` — stamp palettes with kana captions (school subjects, kanji
  numerals, unit names). Each caption is a run of 8x8 tiles inside the palette.
* `sprites/` — the raw tile atlases for the UI families that render kana
  variably (friend list, shop, diary, portal, schedule, profile, menu, title).
  Anything drawn from these at runtime has to be patched at the tile level.

## Status

Nothing in here has been edited yet. The plan is: cut the kana tiles, replace
them with English letter tiles at the same 8x8 cell, keep the palette indices,
and rebuild through `tools/nitro2d.py`'s inverse path.

"""


def split_row(line):
    # table row -> cells; strips the leading/trailing empty cell from the pipes
    parts = [c.strip() for c in line.strip().strip("|").split("|")]
    return parts if len(parts) >= 5 else None


def is_empty(cell):
    c = cell.strip().lower().strip("()")
    return c in ("", "none", "—", "-", "–") or c.startswith("none,") \
        or c.startswith("none;") or c.startswith("none ")


def note_of(diff):
    """"easy (card labels are tiny)" -> "card labels are tiny"""
    m = re.search(r"\((.*)\)", diff)
    if m:
        return m.group(1).strip()
    return ""



def parse_sections():
    rows = []
    for fn in sorted(os.listdir(SECT)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(SECT, fn)
        with open(path, encoding="utf-8") as f:
            for line in f:
                if not line.lstrip().startswith("|"):
                    continue
                cells = split_row(line)
                if not cells:
                    continue
                if cells[0].lower() == "image" or set(cells[0]) <= set("-: "):
                    continue
                img, purpose, jp, en, diff = cells[:5]
                rows.append(dict(src=fn, image=img, purpose=purpose,
                                 jp=jp, en=en, diff=diff.lower()))
    return rows


def classify(r):
    d, jp = r["diff"], r["jp"].lower()
    if d.startswith(("none", "exclude")) or d in ("—", "-"):
        return "skip"
    if is_empty(r["jp"]):
        return "skip"
    if "already english" in jp or "keep as is" in r["en"].lower():
        return "skip"
    if d.startswith("hard"):
        return "agent"
    return "user"


def family_of(name):
    for folder, pat, _title in FAMILIES:
        if re.search(pat, name):
            return folder
    return "11_misc"


def main():
    rows = parse_sections()
    buckets = {"user": {}, "agent": {}, "skip": 0}
    missing = []
    for r in rows:
        kind = classify(r)
        if kind == "skip":
            buckets["skip"] += 1
            continue
        base = r["image"].split("__")[0]
        r["base"] = base
        d = buckets[kind].setdefault(base, dict(image=base, purpose=[],
                                                jp=[], en=[], diff=r["diff"],
                                                strips=set()))
        if r["purpose"] and r["purpose"] not in d["purpose"]:
            d["purpose"].append(r["purpose"])
        if r["jp"] and r["jp"] not in d["jp"]:
            d["jp"].append(r["jp"])
        if r["en"] and r["en"] not in d["en"]:
            d["en"].append(r["en"])
        if "__" in r["image"]:
            d["strips"].add(r["image"].split("__")[1])
        if not os.path.exists(os.path.join(SCREENS, base + ".png")):
            missing.append(base)

    # copy user images, grouped by family
    if os.path.isdir(USER_DIR):
        shutil.rmtree(USER_DIR)
    os.makedirs(USER_DIR)
    if os.path.isdir(AGENT_DIR):
        shutil.rmtree(AGENT_DIR)
    os.makedirs(AGENT_DIR)
    os.makedirs(os.path.join(AGENT_DIR, "sprites"))

    fam_rows = {}
    for base, d in sorted(buckets["user"].items()):
        fam = family_of(base)
        fam_rows.setdefault(fam, []).append(d)
        dest = os.path.join(USER_DIR, fam)
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(os.path.join(SCREENS, base + ".png"), dest)

    for base in sorted(buckets["agent"]):
        shutil.copy2(os.path.join(SCREENS, base + ".png"), AGENT_DIR)

    for fn, _desc in SPRITE_SETS:
        src = os.path.join(TILES, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(AGENT_DIR, "sprites"))

    # user README
    lines = [USER_HEADER]
    titles = {f: t for f, _p, t in FAMILIES}
    for fam in sorted(fam_rows):
        lines.append(f"### {fam[3:].replace('_', ' ').title()} — `{fam}/`\n")
        lines.append(f"*{titles.get(fam, '')}*\n")
        if fam == "10_keyboards":
            lines.append(
                "> **Do not start here.** These kana keyboards are trivial to repaint "
                "but useless until the input driver is rewritten: an English "
                "release needs an A-Z grid and a different keymap, which is code "
                "work. Repaint them only after the input code is settled, or skip "
                "them and let me handle the whole keyboard with the code change.\n")
        lines.append("| file | what it is | Japanese | write this instead |")
        lines.append("|---|---|---|---|")
        for d in sorted(fam_rows[fam], key=lambda x: x["image"]):
            purpose = " ".join(d["purpose"])
            jp = " / ".join(d["jp"])
            en = " / ".join(d["en"])
            note = d["diff"]
            extra = note_of(note)
            if extra:
                purpose += f" **(note: {extra})**"
            elif "needs code" in note:
                purpose += " **(note: needs code, see warning above)**"
            if d["strips"]:
                purpose += " (tall page, text in strips " + ", ".join(sorted(d["strips"])) + ")"
            lines.append(f"| `{d['image']}.png` | {purpose} | {jp} | {en} |")
        lines.append("")
    with open(os.path.join(USER_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # agent NOTES
    alines = [AGENT_HEADER, "## Palettes\n", "| file | what it is | Japanese | target |",
              "|---|---|---|---|"]
    for base, d in sorted(buckets["agent"].items()):
        alines.append(f"| `{base}.png` | {' '.join(d['purpose'])} | {' / '.join(d['jp'])} | {' / '.join(d['en'])} |")
    alines.append("")
    alines.append("## Sprite atlases (`sprites/`)\n")
    for fn, desc in SPRITE_SETS:
        alines.append(f"* `{fn}` — {desc}")
    alines.append("")
    with open(os.path.join(AGENT_DIR, "NOTES.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(alines) + "\n")

    n_user = sum(len(v) for v in fam_rows.values())
    print(f"rows parsed      : {len(rows)}")
    print(f"user images      : {n_user} in {len(fam_rows)} families")
    for fam in sorted(fam_rows):
        print(f"   {fam:14s} {len(fam_rows[fam])}")
    print(f"agent images     : {len(buckets['agent'])} {sorted(buckets['agent'])}")
    print(f"skipped rows     : {buckets['skip']}")
    if missing:
        print("MISSING PNGs     :", sorted(set(missing)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
