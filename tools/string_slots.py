#!/usr/bin/env python3
"""Measure the insertion budget of every real Shift-JIS string in ARM9 .data.

For each string (from extracted_text/arm9_strings.csv, section == .data) this
computes:

  payload_bytes  bytes of Shift-JIS text, without the NUL
  slot_bytes     bytes from the string start to the next string start, but only
                 as far as the region is actually free (all 0x00). A NUL run
                 that is shared with a following table would still be counted
                 as free, so treat slot_bytes as an upper bound.
  budget_bytes   usable bytes for a replacement INCLUDING its NUL
  slack          budget_bytes - payload_bytes - 1
  refs / ref_vas how many 4-byte little-endian words in arm9.bin hold this VA,
                 and where those pointers live (VA = file offset + 0x02000000)
  pinned         refs == 0: reached through an index table, so it cannot be
                 relocated by patching a pointer

Also scans the whole ARM9 image for free runs (0x00 or 0xFF) of at least 64
bytes, and detects fixed-slot grids (evenly spaced table entries).

Writes extracted_text/string_slots.csv and prints summary statistics.
"""
import csv
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARM9 = os.path.join(ROOT, "extracted", "arm9", "arm9.bin")
CSV_IN = os.path.join(ROOT, "extracted_text", "arm9_strings.csv")
CSV_OUT = os.path.join(ROOT, "extracted_text", "string_slots.csv")

BASE = 0x02000000
DATA_START = 0x7C940
DATA_END = 0x94C20  # == len(arm9.bin): .bss follows, nothing to reclaim past it
RODATA = (0x73DE4, 0x7C910)
TEXT = (0x0, 0x73DBC)
MIN_FREE_RUN = 64


def va(off):
    return off + BASE


def section_of(off):
    if off < TEXT[1]:
        return ".text"
    if off < RODATA[1]:
        return ".rodata"
    if off < 0x7C940:
        return ".ctor/.pad"
    if off < DATA_END:
        return ".data"
    return "?"


def load_strings():
    with open(CSV_IN, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["section"] == ".data"]
    for r in rows:
        r["off"] = int(r["offset"], 16)
        r["payload"] = int(r["bytes"])
        r["nrefs"] = int(r["refs"])
    rows.sort(key=lambda r: r["off"])
    return rows


def pointer_hits(data, v):
    needle = struct.pack("<I", v)
    hits, start = [], 0
    while True:
        i = data.find(needle, start)
        if i < 0:
            return hits
        hits.append(i)
        start = i + 1


def measure(data, rows):
    for i, r in enumerate(rows):
        off, payload = r["off"], r["payload"]
        nxt = rows[i + 1]["off"] if i + 1 < len(rows) else DATA_END
        r["next"] = nxt
        r["term_ok"] = data[off + payload] == 0
        # free run from the string start: every byte up to the first non-zero
        run = off
        while run < nxt and data[run] == 0:
            run += 1
        # strings are non-zero at the start, so scan from the terminator on
        free_end = off + payload
        while free_end < nxt and data[free_end] == 0:
            free_end += 1
        r["free_end"] = free_end
        r["budget"] = free_end - off
        r["slack"] = r["budget"] - payload - 1
        hits = pointer_hits(data, va(off))
        r["ref_vas"] = [va(h) for h in hits]
        r["hits"] = hits
        r["pinned"] = len(hits) == 0


def find_grids(rows):
    """Evenly spaced runs of >=3 strings with the same payload length."""
    grids = []
    i = 0
    while i < len(rows) - 1:
        stride = rows[i + 1]["off"] - rows[i]["off"]
        payload = rows[i]["payload"]
        j = i + 1
        while (j < len(rows) - 1
               and rows[j + 1]["off"] - rows[j]["off"] == stride
               and rows[j]["payload"] == payload):
            j += 1
        count = j - i + 1
        if count >= 3 and 4 <= stride <= 64:
            grids.append(dict(base=rows[i]["off"], va=va(rows[i]["off"]),
                              stride=stride, payload=payload, count=count,
                              first=rows[i]["text"], last=rows[j]["text"]))
            i = j
        else:
            i += 1
    return grids


def free_runs(data, byte):
    out, i, n = [], 0, len(data)
    while i < n:
        if data[i] == byte:
            j = i
            while j < n and data[j] == byte:
                j += 1
            if j - i >= MIN_FREE_RUN:
                out.append((i, j - i))
            i = j
        else:
            i += 1
    return out


def main():
    data = open(ARM9, "rb").read()
    rows = load_strings()
    measure(data, rows)
    grids = find_grids(rows)

    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["offset", "va", "text", "payload_bytes", "slot_bytes",
                    "budget_bytes", "slack", "refs", "ref_vas", "pinned",
                    "jp_chars", "ascii_capacity"])
        for r in rows:
            w.writerow([r["offset"], r["va"], r["text"], r["payload"],
                        r["next"] - r["off"], r["budget"], r["slack"],
                        len(r["hits"]),
                        " ".join(hex(h) for h in r["hits"]),
                        int(r["pinned"]), len(r["text"]), r["budget"] - 1])

    total_payload = sum(r["payload"] for r in rows)
    total_budget = sum(r["budget"] for r in rows)
    slack_hist = {}
    for r in rows:
        slack_hist[r["slack"]] = slack_hist.get(r["slack"], 0) + 1

    print(f"strings                : {len(rows)}")
    print(f"payload bytes          : {total_payload}")
    print(f"usable budget bytes    : {total_budget} "
          f"(includes one NUL per string)")
    print(f"slack bytes            : {total_budget - total_payload - len(rows)}")
    print(f"terminator missing     : "
          f"{sum(1 for r in rows if not r['term_ok'])}")
    print(f"pointer-referenced     : {sum(1 for r in rows if not r['pinned'])}"
          f"  (total pointer words: {sum(len(r['hits']) for r in rows)})")
    print(f"pinned (refs == 0)     : {sum(1 for r in rows if r['pinned'])}")
    print()
    print("slack histogram (slack bytes -> count)")
    for k in sorted(slack_hist):
        print(f"   {k:3d} : {slack_hist[k]:3d}")
    print()
    no_slack = [r for r in rows if r["slack"] == 0]
    print(f"strings with NO slack (budget == payload + 1): {len(no_slack)}")
    print("   any replacement longer than the original forces a relocation")
    print()
    # how many strings can hold N ASCII characters in place
    for n in (4, 6, 8, 10, 12, 16, 20, 24, 32, 40):
        fit = sum(1 for r in rows if r["budget"] >= n + 1)
        print(f"   budget >= {n+1:3d} bytes (fits {n:2d} ASCII + NUL) : {fit:3d} strings")
    print()

    print(f"fixed-slot grids (>=3 evenly spaced entries, stride 4..64)")
    for g in sorted(grids, key=lambda g: -g["count"]):
        print(f"   va {g['va']:#010x} stride {g['stride']:#x} payload "
              f"{g['payload']:2d} count {g['count']:2d}  "
              f"{g['first']}{'...' + g['last'] if g['count'] > 1 else ''}")
    print()

    zr = free_runs(data, 0x00)
    fr = free_runs(data, 0xFF)
    print(f"free runs >= {MIN_FREE_RUN} bytes: {len(zr)} zero runs, "
          f"{len(fr)} 0xFF runs")
    print(f"   zero  total {sum(n for _o, n in zr):6d} bytes")
    print(f"   0xFF  total {sum(n for _o, n in fr):6d} bytes")
    print()
    print("largest free runs")
    for off, n in sorted(zr + fr, key=lambda t: -t[1])[:20]:
        print(f"   {off:#08x} va {va(off):#010x} {n:6d} bytes  "
              f"{section_of(off)}  fill {data[off]:#04x}")
    print()
    # free space strictly inside .data
    in_data = [(o, n) for o, n in zr if DATA_START <= o < DATA_END]
    print(f"zero runs inside .data: {len(in_data)}, "
          f"{sum(n for _o, n in in_data)} bytes total")
    print()
    print(f"largest zero runs inside .data are padding between tables; see report")
    print()
    print("headroom for half-width ASCII (capacity = budget_bytes - 1):")
    over = [r for r in rows if r["budget"] - 1 < len(r["text"]) * 2 - 2]
    print(f"   capacity >= 2 * jp_chars - 2 for {len(rows) - len(over)} of {len(rows)}")
    print(f"   tighter than that: {len(over)}")
    for r in over:
        print(f"      {r['offset']} cap={r['budget']-1:3d} jp={len(r['text']):3d} | {r['text']}")
    print()
    print("longest strings and what they can hold:")
    for r in sorted(rows, key=lambda r: -r["payload"])[:8]:
        print(f"   {r['offset']} payload={r['payload']:3d} cap={r['budget']-1:3d} "
              f"refs={len(r['hits'])} | {r['text']}")


if __name__ == "__main__":
    sys.exit(main())
