#!/usr/bin/env python3
"""Write a plain-text readme.txt into every image folder.

Unlike build_image_folders.py this never copies, deletes or rewrites a PNG: it
only reads extracted_text/sections/*.md and drops a readme.txt beside the
images that are already on disk. Safe to re-run after you have started
painting.

Writes: images_to_translate/readme.txt
        images_to_translate/<family>/readme.txt
        images_for_agent/readme.txt
        images_for_agent/sprites/readme.txt
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_image_folders as B  # noqa: E402  (same-dir helper module)

FAMILY_TITLES = {f: t for f, _p, t in B.FAMILIES}
RULE = "=" * 72
THIN = "-" * 72


def lines_of(cell):
    """Markdown cell -> list of text lines ('<br>' is the row separator)."""
    return [p.strip() for p in cell.replace("<br>", "\n").split("\n") if p.strip()]


def indented(text, prefix="    "):
    return [prefix + ln for ln in text.split("\n")]


def entries_for(folder):
    """Group the survey rows for one family, keyed by image base name."""
    out = {}
    for r in B.rows:
        if B.classify(r) != "user":
            continue
        base = r["image"].split("__")[0]
        if B.family_of(base) != folder:
            continue
        d = out.setdefault(base, dict(image=base, purpose=[], jp=[], en=[],
                                      diff=r["diff"]))
        if r["purpose"] and r["purpose"] not in d["purpose"]:
            d["purpose"].append(r["purpose"])
        if r["jp"] and r["jp"] not in d["jp"]:
            d["jp"].append(r["jp"])
        if r["en"] and r["en"] not in d["en"]:
            d["en"].append(r["en"])
    return out


def entry_block(d):
    out = [THIN, d["image"] + ".png", ""]
    purpose = " ".join(d["purpose"])
    out.append("  What it is :")
    out += indented(purpose, "      ")

    jp_lines = []
    for cell in d["jp"]:
        jp_lines += lines_of(cell)
    en_lines = []
    for cell in d["en"]:
        en_lines += lines_of(cell)

    out.append("  Japanese   :")
    out += indented("\n".join(jp_lines) or "(none)", "      ")
    out.append("  Write this :")
    out += indented("\n".join(en_lines) or "(no English equivalent)", "      ")

    note = B.note_of(d["diff"])
    if note:
        out.append("  Note       : " + note)
    elif "needs code" in d["diff"]:
        out.append("  Note       : needs code work, see the warning at the top")
    out.append("")
    return out


def family_readme(folder):
    ents = entries_for(folder)
    if not ents:
        return None
    head = [RULE,
            folder + "  --  " + FAMILY_TITLES.get(folder, ""),
            RULE, "",
            f"{len(ents)} image(s) in this folder. Every one has Japanese baked into",
            "the pixels. Paint the English over it, keep the file name and the exact",
            "pixel size, then put the file back here.",
            "",
            "  * sample the colour behind the letters and fill them out first,",
            "  * use an 8-12 px pixel font with anti-aliasing OFF,",
            "  * white letters + thin dark-blue outline on artwork, dark blue on pills.",
            "",
            "Each block below gives the exact Japanese on that image and what to",
            "write instead.",
            ""]
    if folder == "10_keyboards":
        head += ["!! DO NOT START HERE. These keyboard screens are easy to repaint but",
                 "!! do nothing until the input driver is rewritten: English needs an",
                 "!! A-Z grid and a new keymap, which is code, not art. Skip this",
                 "!! folder unless the input code is already settled.",
                 ""]
    body = []
    for base in sorted(ents):
        body += entry_block(ents[base])
    return "\n".join(head + body) + "\n"


def root_readme():
    counts = {f: len(entries_for(f)) for f, _p, _t in B.FAMILIES}
    counts = {f: n for f, n in counts.items() if n}
    total = sum(counts.values())
    out = [RULE, "images_to_translate  --  every image you paint by hand", RULE, "",
           f"{total} images in {len(counts)} folders. Each folder has its own readme.txt",
           "with the Japanese on every image and the exact English to write there.",
           "", "HOW TO PAINT (applies to all folders)", "",
           "  1. Open the PNG at 100% or more. Do not resize the canvas: the game",
           "     needs the original size (most are 256x256; helpmenu.png is 256x800",
           "     and prof_05.png is 256x1136). Glyphs are 8-16 px tall.",
           "  2. Fill the Japanese out with the background colour (eyedropper a few",
           "     px away from the letters). Leave no white holes.",
           "  3. Match the original style: white fill + thin dark-blue outline on",
           "     illustrated screens, dark blue on white pills. Pixel font, 8-12 px,",
           "     anti-aliasing off.",
           "  4. Keep it short -- these are 256 px wide DS screens. Abbreviate rather",
           "     than wrap onto a second line.",
           "  5. Export PNG, same file name, same size, replace the file here.",
           "  6. No alpha channel unless the original had transparency (the game",
           "     loads these as 4bpp/8bpp indexed backgrounds).",
           "", "FOLDERS", ""]
    for fam in sorted(counts):
        out.append(f"  {fam + '/':18s} {counts[fam]:3d}  {FAMILY_TITLES.get(fam, '')}")
    out += ["",
            "Not in here: text drawn as 8 px tiles lives in ../images_for_agent/ (I edit",
            "those), and plain-text strings, menus and the 13 message banks are in",
            "../extracted_text/ (see REPORT.md).",
            ""]
    return "\n".join(out) + "\n"


def agent_readme():
    ents = {}
    for r in B.rows:
        if B.classify(r) != "agent":
            continue
        base = r["image"].split("__")[0]
        d = ents.setdefault(base, dict(image=base, purpose=[], jp=[], en=[],
                                       diff=r["diff"]))
        if r["purpose"] and r["purpose"] not in d["purpose"]:
            d["purpose"].append(r["purpose"])
        if r["jp"] and r["jp"] not in d["jp"]:
            d["jp"].append(r["jp"])
        if r["en"] and r["en"] not in d["en"]:
            d["en"].append(r["en"])

    out = [RULE, "images_for_agent  --  images I edit, not you", RULE, "",
           "These carry Japanese that cannot simply be painted over: 8-pixel kana",
           "glyphs packed into shared tile atlases, or stamp palettes whose tiles are",
           "reused by other sprites. They need glyph tiles redrawn and the NCGR/NCLR",
           "repacked, which I do with tools/nitro2d.py.",
           "",
           "The translations are listed anyway, so you can check the wording and tell",
           "me if you want different English.",
           ""]
    for base in sorted(ents):
        out += entry_block(ents[base])
    out += [THIN, "sprites/  --  raw tile atlases", ""]
    for fn, desc in B.SPRITE_SETS:
        out += ["    " + fn, "        " + desc, ""]
    out += ["  The kana inside these atlases is not transcribed per glyph yet; it is",
            "  the next pass. The sentences those glyphs spell out are already fixed",
            "  in the folder readmes under ../images_to_translate/.", ""]
    return "\n".join(out) + "\n"


def sprites_readme():
    out = [RULE, "images_for_agent/sprites  --  tile atlases", RULE, "",
           "Raw NCGR/NCLR tile atlases copied from decompiled/graphics/tiles.",
           "I edit these; the game draws their kana at 8x8 tiles, so the letters",
           "cannot be painted on a screenshot -- they have to be replaced inside the",
           "atlas, cell by cell, keeping the palette indices.",
           "",
           "Files",
           ""]
    for fn, desc in B.SPRITE_SETS:
        out.append(f"    {fn:16s} {desc}")
    out += ["", "Each atlas holds several screens' worth of text; the per-sentence",
            "translations for the screens that use it are in ../readme.txt and in",
            "the readme.txt of each ../../images_to_translate/ folder.", ""]
    return "\n".join(out) + "\n"


def write(path, text):
    with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(text)
    return path


def main():
    B.rows = B.parse_sections()
    wrote = []

    if os.path.isdir(B.USER_DIR):
        wrote.append(write(os.path.join(B.USER_DIR, "readme.txt"), root_readme()))
        for folder, _pat, _title in B.FAMILIES:
            d = os.path.join(B.USER_DIR, folder)
            if not os.path.isdir(d):
                continue
            text = family_readme(folder)
            if text:
                wrote.append(write(os.path.join(d, "readme.txt"), text))

    if os.path.isdir(B.AGENT_DIR):
        wrote.append(write(os.path.join(B.AGENT_DIR, "readme.txt"), agent_readme()))
        sd = os.path.join(B.AGENT_DIR, "sprites")
        if os.path.isdir(sd):
            wrote.append(write(os.path.join(sd, "readme.txt"), sprites_readme()))

    for p in wrote:
        n = sum(1 for _ in open(p, "rb"))
        print(f"{len(open(p, 'rb').read()):6d} bytes {n:4d} lines  "
              f"{os.path.relpath(p, B.ROOT)}")
    print(f"\n{len(wrote)} readme.txt files written")


if __name__ == "__main__":
    main()
