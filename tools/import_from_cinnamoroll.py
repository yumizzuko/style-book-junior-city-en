#!/usr/bin/env python3
"""Import finished English art from the Style Book - Cinnamoroll patch.

The two games share the same Nitro-2D art files for many screens and buttons.
When a file's original in Junior City is byte-identical to Cinnamoroll's
original, the Cinnamoroll English version can be dropped in unchanged.

A second, narrower case: a file differs between the games only inside the
tiles (NCGR), cells (NSCR) or palette rows (NCLR) that Cinnamoroll rewrote.
Then the English version is still safe, because every unit Junior City differs
at is one that Cinnamoroll replaced as a whole.

    python tools/import_from_cinnamoroll.py            # write the reuse folder
    python tools/import_from_cinnamoroll.py --dry-run  # report only

Output: extracted_text/from_cinnamoroll/  (files + readme.txt manifest)
tools/build_demo.py copies that folder into extracted/files before the build.
"""
import argparse
import hashlib
import os
import shutil
import sys

import ndspy.rom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CINN = os.path.join(os.path.dirname(ROOT), "style book - cinnamoroll")
CINN_ROM = os.path.join(CINN, "stylebook_en_demo.nds")
CINN_FILES = os.path.join(CINN, "extracted", "files")
JC_FILES = os.path.join(ROOT, "extracted", "files")
JC_ORIG = os.path.join(ROOT, "extracted_text", "translations", "original")
OUT = os.path.join(ROOT, "extracted_text", "from_cinnamoroll")


def units(data, ext):
    """Split a Nitro-2D resource into comparable blocks."""
    if ext == ".NCGR":
        bpp = data[0x13] if len(data) > 0x13 else 4
        size = 64 if bpp == 8 else 32
        start = 0x18 if data[0x10:0x14] == b"RAHC" else 0
        return [(i, data[i:i + size]) for i in range(start, len(data), size)]
    if ext == ".NCLR":
        return [(i, data[i:i + 32]) for i in range(0, len(data), 32)]
    if ext == ".NSCR":
        return [(i, data[i:i + 2]) for i in range(0, len(data), 2)]
    return [(0, data)]


def units_changed(a, b, ext):
    ua = dict(units(a, ext))
    ub = dict(units(b, ext))
    return {k for k, v in ub.items() if ua.get(k) != v}


def jc_original(name):
    """Junior City's untouched copy of a file (backup first, then live)."""
    for d in (JC_ORIG, JC_FILES):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return open(p, "rb").read()
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rom = ndspy.rom.NintendoDSRom.fromFile(CINN_ROM)
    names = sorted(os.listdir(CINN_FILES))
    exact, inside, skipped = [], [], []
    out_bytes = {}

    for name in names:
        p = os.path.join(CINN_FILES, name)
        if not os.path.isfile(p) or name.endswith(".csv"):
            continue
        jp = open(p, "rb").read()
        try:
            en = bytes(rom.files[rom.filenames[name]])
        except Exception:
            continue
        if jp == en:
            continue  # Cinnamoroll did not touch it
        jc = jc_original(name)
        if jc is None:
            skipped.append((name, "missing in Junior City"))
            continue
        if jc == jp:
            exact.append(name)
            out_bytes[name] = en
            continue
        ext = os.path.splitext(name)[1].upper()
        if len(jc) != len(jp):
            skipped.append((name, "different size (JC %d, Cinnamoroll %d)" % (len(jc), len(jp))))
            continue
        rewritten = units_changed(jp, en, ext)
        jc_diff = units_changed(jp, jc, ext)
        outside = jc_diff - rewritten
        if not outside:
            inside.append((name, len(rewritten), len(jc_diff)))
            out_bytes[name] = en
        else:
            skipped.append((name, "%d of %d differing units sit outside the ones Cinnamoroll rewrote"
                            % (len(outside), len(jc_diff))))

    # A tilemap Cinnamoroll rewrote may need Cinnamoroll's rewritten NCGR
    # (tiles were moved or reordered).  Importing the map alone would scramble
    # the screen when Junior City keeps its own NCGR (e.g. diary10_2.NSCR).
    for name in sorted(list(out_bytes)):
        base, ext = os.path.splitext(name)
        if ext.upper() != ".NSCR":
            continue
        jp = open(os.path.join(CINN_FILES, name), "rb").read()
        if jp == out_bytes[name]:
            continue  # tilemap identical to Cinnamoroll's retail copy
        ncgr = base + ".NCGR"
        if ncgr in out_bytes or ncgr not in rom.filenames:
            continue
        cp = os.path.join(CINN_FILES, ncgr)
        if not os.path.exists(cp):
            continue
        cjp = open(cp, "rb").read()
        cen = bytes(rom.files[rom.filenames[ncgr]])
        if cjp != cen:
            del out_bytes[name]
            skipped.append((name, "needs Cinnamoroll's rewritten NCGR (not reusable)"))
            exact = [n for n in exact if n != name]
            inside = [x for x in inside if x[0] != name]

    print("reuse as-is (identical original)     : %d" % len(exact))
    print("reuse (JC difference inside rewrite) : %d" % len(inside))
    for n, r, d in inside:
        print("   %-15s JC differs at %d units, Cinnamoroll rewrote %d" % (n, d, r))
    print("not reused                           : %d" % len(skipped))
    for n, why in skipped:
        print("   %-15s %s" % (n, why))

    if args.dry_run:
        return 0

    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        if name != "readme.txt":
            os.remove(os.path.join(OUT, name))
    lines = [
        "Files copied from the Style Book - Cinnamoroll English patch.",
        "Regenerate with: python tools/import_from_cinnamoroll.py",
        "",
        "Each file below has the same original art in Junior City, so the",
        "Cinnamoroll English version is used unchanged.  tools/build_demo.py",
        "copies this folder into extracted/files before the build; the Junior",
        "City originals are kept in extracted_text/translations/original/.",
        "",
        "%-16s %8s  %s" % ("file", "bytes", "why"),
        "-" * 72,
    ]
    for name in sorted(out_bytes):
        data = out_bytes[name]
        with open(os.path.join(OUT, name), "wb") as f:
            f.write(data)
        why = "same original" if name in exact else "only differs where Cinnamoroll repainted"
        lines.append("%-16s %8d  %s" % (name, len(data), why))
    with open(os.path.join(OUT, "readme.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("\nwrote %d files -> %s" % (len(out_bytes), os.path.relpath(OUT, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
