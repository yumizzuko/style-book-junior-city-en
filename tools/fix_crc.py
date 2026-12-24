#!/usr/bin/env python3
"""Restore the secure-area CRC16 and recompute the NDS header CRC16.

dsd zeroes the secure-area CRC (header 0x6C) and recomputes only the header CRC
(0x15E). Since a text patch never touches the secure area (ROM 0x4000-0x7FFF),
copying the retail value back makes a build byte-identical to retail outside the
edited text.

    python tools/fix_crc.py OUT.nds [--retail "Style Book - Junior City (Japan).nds"]

Header CRC16 = CRC-16/ARC over bytes 0x00-0x15D (init 0xFFFF, poly 0xA001).
"""
import argparse
import os
import struct
import sys

DEFAULT_RETAIL = "Style Book - Junior City (Japan).nds"


def crc16_arc(data, init=0xFFFF):
    c = init
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--retail", default=DEFAULT_RETAIL)
    args = ap.parse_args()

    if not os.path.exists(args.retail):
        print(f"retail ROM not found: {args.retail}", file=sys.stderr)
        return 1

    data = bytearray(open(args.rom, "rb").read())
    retail = open(args.retail, "rb").read()

    before = struct.unpack_from("<H", data, 0x6C)[0]
    struct.pack_into("<H", data, 0x6C, struct.unpack_from("<H", retail, 0x6C)[0])
    after = struct.unpack_from("<H", data, 0x6C)[0]

    stored = struct.unpack_from("<H", data, 0x15E)[0]
    fresh = crc16_arc(bytes(data[:0x15E]))
    struct.pack_into("<H", data, 0x15E, fresh)

    open(args.rom, "wb").write(data)
    print(f"{args.rom}: secure CRC16 0x{before:04X} -> 0x{after:04X}, "
          f"header CRC16 0x{stored:04X} -> 0x{fresh:04X}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
