#!/usr/bin/env python3
"""Full .data text inventory, including multi-line strings.

Writes extracted_text/arm9_strings_full.csv:
    offset, va, bytes, chars, lines, budget, capacity, flags, text

`budget` is the number of bytes from the string start up to the next string
(or through the run of zero padding that follows it), i.e. everything a
replacement may occupy including its NUL. `capacity` = budget - 1 usable
characters of ASCII.

flags: "old"  = already present in arm9_strings.csv (translated in arm9_en.tsv)
       "new"  = multi-line string missed by the old scanner
       "ctrl" = contains a control byte other than 0x0A (listed, not translated)
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "extracted_text", "translations", "original", "arm9.bin")
OLD = os.path.join(ROOT, "extracted_text", "arm9_strings.csv")
OUT = os.path.join(ROOT, "extracted_text", "arm9_strings_full.csv")
DATA_START, DATA_END = 0x7C940, 0x94C20
BASE_VA = 0x02000000


def blobs(buf, start, end):
    p = start
    while p < end:
        q = buf.find(b"\0", p, end)
        if q < 0:
            return
        yield p, buf[p:q]
        p = q + 1


def main():
    buf = open(SRC, "rb").read()
    old = {int(r["offset"], 16) for r in csv.DictReader(open(OLD, encoding="utf-8"))
           if r["section"] == ".data"}

    found = []
    for off, raw in blobs(buf, DATA_START, DATA_END):
        if len(raw) < 4:
            continue
        try:
            text = raw.decode("shift_jis")
        except UnicodeDecodeError:
            continue
        if not any(ord(c) > 0x2000 for c in text):
            continue
        if re.search(r"[\x00-\x09\x0b-\x1f]", text):
            flag = "ctrl"
        else:
            flag = "old" if off in old else "new"
        found.append((off, raw, text, flag))

    found.sort()
    starts = [f[0] for f in found]
    rows = []
    for i, (off, raw, text, flag) in enumerate(found):
        nxt = starts[i + 1] if i + 1 < len(starts) else None
        if nxt is None:
            # last string: extend through trailing zero padding
            p = off + len(raw) + 1
            while p < DATA_END and buf[p] == 0:
                p += 1
            nxt = p
        budget = nxt - off
        rows.append(dict(offset=f"0x{off:06X}", va=f"0x{BASE_VA + off:08X}",
                         bytes=len(raw), chars=len(text),
                         lines=text.count("\n") + 1,
                         budget=budget, capacity=max(0, budget - 1),
                         flags=flag, text=text))

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["offset", "va", "bytes", "chars", "lines",
                                          "budget", "capacity", "flags", "text"])
        w.writeheader()
        w.writerows(rows)

    import collections
    c = collections.Counter(r["flags"] for r in rows)
    print(f"strings        : {len(rows)}  {dict(c)}")
    new = [r for r in rows if r["flags"] == "new"]
    print(f"new chars      : {sum(r['chars'] for r in new)}")
    print(f"new lines      : {sum(r['lines'] for r in new)}")
    tight = [r for r in new if r["capacity"] < 2 * r["chars"] - 2]
    print(f"new strings where the budget is tighter than 2 chars per kana: {len(tight)}")
    for r in tight[:15]:
        print(f"  {r['offset']} cap={r['capacity']:3d} jp={r['chars']} {r['text']!r}")
    worst = sorted(new, key=lambda r: r["capacity"] / max(1, r["chars"]))[:10]
    print("tightest ratios (capacity / jp chars):")
    for r in worst:
        print(f"  {r['offset']} cap={r['capacity']:3d} jp={r['chars']:2d} {r['text'][:40]!r}")
    print(f"written: {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
