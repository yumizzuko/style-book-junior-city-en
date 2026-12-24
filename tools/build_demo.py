#!/usr/bin/env python3
"""Apply the English translation and build the demo ROM.

    python tools/build_demo.py            # validate + patch + build + fix CRC
    python tools/build_demo.py --check    # validate only, patch nothing

Reads   extracted_text/string_slots.csv          (capacity per ARM9 string)
        extracted_text/translations/arm9_en.tsv  (offset <TAB> English)
        extracted_text/translations/messages_en.csv
Writes  extracted/arm9/arm9.bin                  (patched in place)
        extracted/files/commentNN.csv            (rewritten, Shift-JIS)
        "Style Book - Junior City (English demo).nds"

Pristine copies of everything this script overwrites are kept in
extracted_text/translations/original/ on the first run, and every run patches
from those, so re-running is idempotent and the retail-derived data is never
lost. Nothing outside those paths is modified.
"""
import argparse
import csv
import os
import shutil
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOTS = os.path.join(ROOT, "extracted_text", "arm9_strings_full.csv")
ARM9_TSVS = [os.path.join(ROOT, "extracted_text", "translations", name)
             for name in ("arm9_en.tsv", "arm9_new_a.tsv", "arm9_new_b.tsv",
                          "arm9_new_c.tsv", "arm9_extra.tsv")]
EXTRAS = os.path.join(ROOT, "extracted_text", "translations", "arm9_extra.tsv")
MSG_TSV = os.path.join(ROOT, "extracted_text", "translations", "messages_en.tsv")
ORIG = os.path.join(ROOT, "extracted_text", "translations", "original")
ARM9 = os.path.join(ROOT, "extracted", "arm9", "arm9.bin")
FILES = os.path.join(ROOT, "extracted", "files")
REUSE = os.path.join(ROOT, "extracted_text", "from_cinnamoroll")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art_pass                      # noqa: E402
OUT_ROM = os.path.join(ROOT, "Style Book - Junior City (English demo).nds")
# Item descriptions swapped between two slots (offsets in arm9): the new
# BCG Sticker 1 text needs 24 chars, 1 more than that slot holds.
POINTER_PATCHES = [
    (0x76324, 0x02092190),  # MP Sticker 1 desc -> Berry's sticker.
    (0x763FC, 0x02092208),  # BCG Sticker 1 desc -> a Chibizo sticker sheet.
]
DSD = os.path.join(os.path.dirname(ROOT), "dsd-windows-x86_64.exe")

PAGE = "片"
TOKENS = ("○ニックネーム○", "友達ニックネーム", "○アクセサリー○")
# The game draws ASCII at 7 px and fullwidth glyphs at 14 px.
ARM9_LINE_PX = 256     # text lines on the 256 px screen
MSG_LINE_PX = 140      # narrow comment note window (10 fullwidth glyphs)


def pixel_width(text):
    return sum(7 if ord(ch) < 128 else 14 for ch in text)


def load_slots():
    with open(SLOTS, encoding="utf-8") as f:
        slots = {int(r["offset"], 16): r for r in csv.DictReader(f)}
    # fragments found inside pointer blobs: offset <TAB> english <TAB> capacity
    if os.path.exists(EXTRAS):
        with open(EXTRAS, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\r\n")
                if not line or line.startswith("#"):
                    continue
                off, _text, cap = line.split("\t")
                o = int(off, 16)
                slots.setdefault(o, {})["capacity"] = cap
                slots[o].setdefault("budget", str(int(cap) + 1))
                slots[o].setdefault("text", "(fragment inside a pointer blob)")
    return slots


def load_arm9_tsv():
    rows = []
    for path in ARM9_TSVS:
        if not os.path.exists(path):
            raise SystemExit(f"missing translation table: {path}")
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                line = line.rstrip("\r\n")
                if not line or line.lstrip().startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 2:
                    raise SystemExit(f"{path}:{n}: expected 'offset<TAB>text'")
                # \n in the table is a real line break for the text renderer
                rows.append((int(parts[0], 16),
                             parts[1].replace("\\n", "\n"), n))
    return rows


def check_arm9(slots, rows, verbose=True):
    problems = []
    seen = set()
    orig_path = os.path.join(ORIG, "arm9.bin")
    orig = open(orig_path, "rb").read() if os.path.exists(orig_path) else None
    for off, text, line in rows:
        if off in seen:
            problems.append(f"0x{off:06X}: duplicate row (tsv line {line})")
        seen.add(off)
        if off not in slots:
            problems.append(f"0x{off:06X}: not a known string (tsv line {line})")
            continue
        cap = int(slots[off]["capacity"])
        try:
            enc = text.encode("shift_jis")
        except UnicodeEncodeError as e:
            problems.append(f"0x{off:06X}: not Shift-JIS encodable ({e})")
            continue
        if any(b > 0x7E or (b < 0x20 and b != 0x0A) for b in enc):
            problems.append(f"0x{off:06X}: not plain ASCII")
        for ln in text.split("\n"):
            px = pixel_width(ln)
            if px > ARM9_LINE_PX:
                problems.append(f"0x{off:06X}: line {px} px > {ARM9_LINE_PX} px: {ln!r}")
        if len(enc) > cap:
            problems.append(f"0x{off:06X}: {len(enc)} bytes > capacity {cap}: "
                            f"{text!r} ({slots[off]['text']})")
            continue
        if orig is not None:
            # The scanner's budget only counts other text slots.  Other
            # objects (file names, format fragments, pointer tables) can sit
            # right after the original NUL, so also keep clear of the next
            # non-zero byte that follows the original string.
            nul = orig.index(b"\0", off)
            nxt = nul + 1
            while nxt < len(orig) and orig[nxt] == 0:
                nxt += 1
            room = nxt - off - 1
            if len(enc) > room:
                problems.append(f"0x{off:06X}: {len(enc)} bytes > {room} bytes "
                                f"before the next object at 0x{nxt:06X}: "
                                f"{text!r} ({slots[off]['text']})")
    missing = [o for o in slots if o not in seen]
    if verbose:
        print(f"arm9 strings   : {len(rows)} translated, "
              f"{len(missing)} left in Japanese")
        for o in sorted(missing):
            print(f"                 left as-is 0x{o:06X}  {slots[o]['text']}")
    return problems


def check_messages():
    """Return {file: [texts in flat CSV order]} and a list of problems."""
    rows = {}
    problems = []
    with open(MSG_TSV, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 3:
                problems.append(f"messages_en.tsv:{n}: expected 3 tab-separated fields")
                continue
            name, idx_s, text = parts
            try:
                idx = int(idx_s)
            except ValueError:
                problems.append(f"messages_en.tsv:{n}: bad index {idx_s!r}")
                continue
            bank = rows.setdefault(name, {})
            if idx in bank:
                problems.append(f"messages_en.tsv:{n}: duplicate {name}[{idx}]")
                continue
            if idx < 0:
                problems.append(f"messages_en.tsv:{n}: negative index {idx}")
                continue
            bank[idx] = text

    # all rows of the pristine original banks, in flat CSV field order
    orig = {}
    for n in range(13):
        name = f"comment{n:02d}.csv"
        src = os.path.join(ORIG, name)
        if not os.path.exists(src):
            src = os.path.join(FILES, name)
        with open(src, encoding="shift_jis", newline="") as f:
            o = []
            for record in csv.reader(f):
                for field in record:
                    o.append(field.replace("\r\n", "\n").strip())
        orig[name] = o

    for name in sorted(set(orig) | set(rows)):
        if name not in rows:
            problems.append(f"{name}: missing from messages_en.tsv")
            continue
        if name not in orig:
            problems.append(f"{name}: unknown comment bank")
            continue
        bank = rows[name]
        o = orig[name]
        if len(bank) != len(o) or set(bank) != set(range(len(o))):
            problems.append(f"{name}: {len(bank)} messages, original has {len(o)}"
                            f" (missing {sorted(set(range(len(o))) - set(bank))[:5]},"
                            f" extra {sorted(set(bank) - set(range(len(o))))[:5]})")
        for i, otext in enumerate(o):
            if i not in bank:
                continue
            text = bank[i]
            if bool(text) != bool(otext):
                problems.append(f"{name}[{i}]: empty/non-empty mismatch with original")
            lines = text.split("\\n")
            if len(lines) > 5:
                problems.append(f"{name}[{i}]: {len(lines)} lines (max 5)")
            for ln in lines:
                px = pixel_width(ln)
                if px > MSG_LINE_PX:
                    problems.append(f"{name}[{i}]: line {px} px > {MSG_LINE_PX} px: {ln!r}")
            for tok in TOKENS:
                if text.count(tok) != otext.count(tok):
                    problems.append(f"{name}[{i}]: token {tok} count changed")
            if text.count(PAGE) != otext.count(PAGE):
                problems.append(f"{name}[{i}]: {PAGE} marker count changed")
            if '"' in text:
                problems.append(f"{name}[{i}]: double quote would break the CSV")
            try:
                text.encode("shift_jis")
            except UnicodeEncodeError:
                problems.append(f"{name}[{i}]: not Shift-JIS encodable")

    ordered = {name: [rows[name][i] for i in range(len(orig[name]))]
               for name in orig if name in rows and
               set(rows[name]) == set(range(len(orig[name])))}
    print(f"messages       : {sum(len(v) for v in rows.values())} in {len(rows)} banks")
    return ordered, problems


def backup_originals():
    os.makedirs(ORIG, exist_ok=True)
    dst = os.path.join(ORIG, "arm9.bin")
    if not os.path.exists(dst):
        shutil.copy2(ARM9, dst)
        print(f"pristine arm9  : saved -> {os.path.relpath(dst, ROOT)}")
    for n in range(13):
        name = f"comment{n:02d}.csv"
        d = os.path.join(ORIG, name)
        if not os.path.exists(d):
            shutil.copy2(os.path.join(FILES, name), d)
    if os.path.isdir(REUSE):
        for name in sorted(os.listdir(REUSE)):
            if name == "readme.txt" or name.endswith(".txt"):
                continue
            d = os.path.join(ORIG, name)
            if not os.path.exists(d):
                shutil.copy2(os.path.join(FILES, name), d)
    for name in art_pass.NAMES:
        d = os.path.join(ORIG, name)
        if not os.path.exists(d) and os.path.exists(os.path.join(FILES, name)):
            shutil.copy2(os.path.join(FILES, name), d)


def apply_reuse():
    """Copy the art reused from the Cinnamoroll patch into extracted/files."""
    if not os.path.isdir(REUSE):
        return
    n = 0
    for name in sorted(os.listdir(REUSE)):
        if name.endswith(".txt"):
            continue
        shutil.copy2(os.path.join(REUSE, name), os.path.join(FILES, name))
        n += 1
    print(f"art reuse      : {n} files from {os.path.relpath(REUSE, ROOT)}")


def patch_arm9(rows):
    # ASCII stays half width (7 px): the engine is left exactly as retail, so
    # the patch base is the pristine arm9.  A full-cell variant was tried and
    # dropped, see NOTES.md.
    with open(os.path.join(ORIG, "arm9.bin"), "rb") as f:
        data = bytearray(f.read())
    for off, text, _line in rows:
        enc = text.encode("shift_jis")
        old = bytes(data[off:off + len(enc) + 1])
        data[off:off + len(enc)] = enc
        data[off + len(enc)] = 0
        if old != enc + b"\0":
            print(f"  0x{off:06X}  {len(enc):2d}B  {text}")
    for poff, target in POINTER_PATCHES:
        struct.pack_into("<I", data, poff, target)
    with open(ARM9, "wb") as f:
        f.write(data)
    print(f"arm9           : patched {len(rows)} strings in "
          f"{os.path.relpath(ARM9, ROOT)}")


def _row0_end(data):
    """Byte offset of the CRLF that ends the first CSV row (quote aware)."""
    inq = False
    for i, c in enumerate(data):
        if c == 0x22:
            inq = not inq
        elif not inq and data[i:i + 2] == b"\r\n":
            return i
    return -1


def write_comments(msgs):
    """Rewrite every row and field of each comment bank in English.

    The retail commentNN.csv files hold dozens of rows of fixed-format
    comments (5 quoted fields per row, 2,435 messages over 13 banks).  Every
    field is replaced from messages_en.tsv; empty original slots stay empty.
    Each field keeps its original line-ending style (CRLF, LF or single line),
    and rows keep the retail CRLF terminator.
    """
    for n in range(13):
        name = f"comment{n:02d}.csv"
        if name not in msgs:
            raise SystemExit(f"{name}: no translations loaded")
        with open(os.path.join(ORIG, name), encoding="shift_jis", newline="") as f:
            orig_rows = [list(r) for r in csv.reader(f)]
        bank_sep = "\r\n" if any("\r\n" in field for row in orig_rows
                                   for field in row) else "\n"
        texts = msgs[name]
        k = 0
        out_rows = []
        for row in orig_rows:
            out_fields = []
            for raw_field in row:
                text = texts[k]
                k += 1
                if "\r\n" in raw_field:
                    sep = "\r\n"
                elif "\n" in raw_field:
                    sep = "\n"
                else:
                    sep = bank_sep
                body = text.replace("\\n", sep)
                out_fields.append('"' + body + '"')
            out_rows.append(",".join(out_fields))
        if k != len(texts):
            raise SystemExit(f"{name}: {len(texts)} texts for {k} fields")
        data = ("\r\n".join(out_rows) + "\r\n").encode("shift_jis")
        with open(os.path.join(FILES, name), "wb") as f:
            f.write(data)
        print(f"  {name}: {len(texts)} messages in {len(orig_rows)} rows, {len(data)} B")


def restore(names):
    """Put the pristine copies of these files back into extracted/files."""
    for name in names:
        src = os.path.join(ORIG, name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(FILES, name))


def build(out_rom=OUT_ROM):
    print(f"dsd            : {DSD}")
    r = subprocess.run([DSD, "rom", "build", "-c",
                        os.path.join("extracted", "config.yaml"),
                        "-o", os.path.basename(out_rom)],
                       cwd=ROOT, capture_output=True, text=True)
    print((r.stdout or "").strip()[-2000:])
    if r.returncode != 0:
        print((r.stderr or "").strip()[-3000:], file=sys.stderr)
        raise SystemExit(f"dsd rom build failed (exit {r.returncode})")
    r2 = subprocess.run([sys.executable, os.path.join("tools", "fix_crc.py"),
                         os.path.basename(out_rom)], cwd=ROOT,
                        capture_output=True, text=True)
    print((r2.stdout or "").strip())
    if r2.returncode != 0:
        print((r2.stderr or "").strip(), file=sys.stderr)
        raise SystemExit("fix_crc failed")

    size = os.path.getsize(out_rom)
    print(f"demo rom       : {os.path.basename(out_rom)}  {size:,} bytes")
    if size != 8_388_608:
        print("WARNING: demo ROM is not 8 MB; check the header", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--no-reuse", action="store_true",
                    help="diagnostic build without the Cinnamoroll art reuse")
    ap.add_argument("--no-art", action="store_true",
                    help="diagnostic build without the painted art (art_pass)")
    ap.add_argument("--out", default=OUT_ROM,
                    help="output ROM path (default: the demo ROM)")
    args = ap.parse_args()
    out_rom = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)

    slots = load_slots()
    rows = load_arm9_tsv()
    problems = check_arm9(slots, rows, verbose=not args.check)
    msgs, mproblems = check_messages()
    problems += mproblems

    if problems:
        print(f"\n{len(problems)} problem(s):", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1
    if args.check:
        print("\nvalidation OK")
        return 0

    print()
    backup_originals()
    patch_arm9(rows)
    write_comments(msgs)
    reuse_names = []
    if os.path.isdir(REUSE):
        reuse_names = [n for n in sorted(os.listdir(REUSE)) if not n.endswith(".txt")]
    # start from pristine art so a diagnostic build (or a re-run after one)
    # always reflects the flags of this invocation
    restore(list(set(reuse_names) | set(art_pass.NAMES)))
    if args.no_reuse:
        print("art reuse      : skipped (--no-reuse)")
    else:
        apply_reuse()
    if args.no_art:
        print("art pass       : skipped (--no-art)")
    else:
        art_pass.apply()
    build(out_rom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
