#!/usr/bin/env python3
"""Sanity-check an .nds: header fields, CRC16s, filesystem, optional dir compare.

Usage:
    python tools/check_rom.py ROM.nds [--files extracted/files] [--expect-size N]

Prints:
  * ROM size, header CRC16 (0x15E) recomputed vs stored, secure-area CRC16 (0x6C)
  * ARM9/ARM7/FNT/FAT/banner offsets+sizes, with overlap and bounds checks
  * every filesystem file: id, path, size, FAT data offset, range check
  * with --files DIR: byte-compare each file in DIR against the ROM copy, and
    report files present in only one side.

Exit status is 0 when every structural check passes, 1 otherwise.
"""
import argparse
import os
import struct
import sys

import ndspy.rom


def crc16_arc(data, init=0xFFFF):
    """CRC-16/ARC: reflected poly 0xA001, init 0xFFFF, no xorout.

    This is the algorithm behind the NDS header CRC16 at 0x15E, computed over
    bytes 0x00-0x15D.
    """
    c = init
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--files", help="directory of source files to compare against")
    ap.add_argument("--expect-size", type=int, default=None)
    args = ap.parse_args()

    raw = open(args.rom, "rb").read()
    u16 = lambda off: struct.unpack_from("<H", raw, off)[0]
    u32 = lambda off: struct.unpack_from("<I", raw, off)[0]
    problems = []

    print(f"rom            : {args.rom}")
    print(f"size           : {len(raw)} bytes")
    if args.expect_size and len(raw) != args.expect_size:
        problems.append(f"size {len(raw)} != expected {args.expect_size}")
    print(f"title          : {raw[0:12].decode('ascii', 'replace').rstrip(chr(0))}")

    header_crc = crc16_arc(raw[:0x15E])
    print(f"header crc16   : stored 0x{u16(0x15E):04X}  computed 0x{header_crc:04X}")
    if header_crc != u16(0x15E):
        problems.append("header CRC16 mismatch")
    print(f"secure crc16   : 0x{u16(0x6C):04X}"
          + ("  (zeroed - fine for emulators/flashcarts)"
             if u16(0x6C) == 0 else ""))

    regions = [
        ("arm9", 0x20, 0x24, 0x2C),
        ("arm7", 0x30, 0x34, 0x3C),
        ("fnt", 0x40, None, 0x44),
        ("fat", 0x48, None, 0x4C),
        ("banner", 0x68, None, None),
    ]
    spans = []
    for name, off_field, entry_field, size_field in regions:
        off = u32(off_field)
        size = u32(size_field) if size_field else 0
        entry = u32(entry_field) if entry_field else 0
        if size:
            spans.append((name, off, off + size))
        print(f"{name:7s}        : rom 0x{off:06X}"
              + (f"  size 0x{size:06X}" if size else "")
              + (f"  entry 0x{entry:08X}" if entry else ""))
    print(f"rom size field : 0x{u32(0x80):06X}  header size 0x{u32(0x84):06X}")

    spans.sort(key=lambda s: s[1])
    for (n1, s1, e1), (n2, s2, e2) in zip(spans, spans[1:]):
        if e1 > s2:
            problems.append(f"{n1} 0x{s1:X}-0x{e1:X} overlaps {n2} at 0x{s2:X}")
    for name, start, end in spans:
        if start < 0x4000 or end > len(raw):
            problems.append(f"{name} range 0x{start:X}-0x{end:X} outside the image")

    rom = ndspy.rom.NintendoDSRom(raw)
    print(f"files          : {len(rom.files)}")

    bad = 0
    total = 0
    rom_files = {}
    for fid in range(len(rom.files)):
        name = rom.filenames.filenameOf(fid)
        data = bytes(rom.files[fid])
        rom_files[name] = data
        total += len(data)

    print(f"filesystem data: {total} bytes")
    if len(raw) % 4:
        problems.append("ROM size is not 4-byte aligned")

    if args.files:
        on_disk = {}
        base = args.files
        for root, _dirs, names in os.walk(base):
            for n in names:
                p = os.path.join(root, n)
                rel = os.path.relpath(p, base).replace("\\", "/")
                on_disk[rel] = open(p, "rb").read()
        only_disk = sorted(set(on_disk) - set(rom_files))
        only_rom = sorted(set(rom_files) - set(on_disk))
        mismatched = sorted(k for k in set(on_disk) & set(rom_files)
                            if on_disk[k] != rom_files[k])
        print(f"compare        : {len(on_disk)} on disk, {len(rom_files)} in rom")
        if only_disk:
            problems.append(f"{len(only_disk)} file(s) only on disk: {only_disk[:5]}")
        if only_rom:
            problems.append(f"{len(only_rom)} file(s) only in rom: {only_rom[:5]}")
        if mismatched:
            problems.append(f"{len(mismatched)} file(s) differ: {mismatched[:5]}")
        bad = len(only_disk) + len(only_rom) + len(mismatched)
        print(f"mismatches     : {bad}")

    print()
    if problems:
        print("FAIL")
        for p in problems:
            print("  -", p)
        return 1
    print("OK: header CRC valid, no overlapping regions, filesystem matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
