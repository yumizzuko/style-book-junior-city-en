"""Scan an NDS ARM9 binary for Shift-JIS text and count its pointers.

Usage:
    python tools/scan_text.py extracted/arm9/arm9.bin > extracted_text/arm9_strings.csv

Writes one CSV row per string: file offset, virtual address, byte length,
character count, how many 32-bit pointers in the binary point at it, and the
decoded text. Text with zero pointers is still reported (the engine may address
it through a computed table), but the reference count is what tells a
translatable UI string apart from dead data.
"""

import csv
import struct
import sys

BASE_VA = 0x02000000


def is_sjis_lead(b):
    return 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC


def is_sjis_trail(b):
    return 0x40 <= b <= 0x7E or 0x80 <= b <= 0xFC


def is_single_byte_text(b):
    # printable ASCII plus halfwidth katakana
    return 0x20 <= b <= 0x7E or 0xA1 <= b <= 0xDF


def try_string(data, i):
    """Parse a Shift-JIS string at i. Returns (raw_bytes, text) or None."""
    out = bytearray()
    text = []
    j = i
    n = len(data)
    while j < n:
        b = data[j]
        if b == 0:
            break
        if is_sjis_lead(b):
            if j + 1 >= n or not is_sjis_trail(data[j + 1]):
                return None
            pair = data[j:j + 2]
            try:
                ch = pair.decode('shift_jis')
            except UnicodeDecodeError:
                return None
            out += pair
            text.append(ch)
            j += 2
        elif b in (0x0A, 0x0B, 0x0C, 0x0D):
            # in-string control code: 0x0A is the line break the dialogue
            # boxes use. Rejecting these used to hide every multi-line string.
            out.append(b)
            text.append('\n')
            j += 1
        elif is_single_byte_text(b):
            out.append(b)
            text.append(chr(b) if b < 0x80 else bytes([b]).decode('shift_jis'))
            j += 1
        else:
            return None
    else:
        return None

    if len(text) < 2:
        return None
    return bytes(out), ''.join(text)


def pointer_counts(data):
    """Map virtual address -> number of 32-bit occurrences of it in data."""
    counts = {}
    # aligned words first (fast path), then unaligned by byte search for the
    # strings we actually care about
    for off in range(0, len(data) - 3, 4):
        v = struct.unpack_from('<I', data, off)[0]
        counts[v] = counts.get(v, 0) + 1
    return counts


def count_bytes(data, needle):
    c = 0
    start = 0
    while True:
        i = data.find(needle, start)
        if i < 0:
            return c
        c += 1
        start = i + 1


def section_of(off):
    if off < 0x73DBC:
        return '.text'
    if off < 0x7C928:
        return '.rodata'
    if off < 0x94C20:
        return '.data'
    return 'past-data'


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    path = argv[1]
    data = open(path, 'rb').read()
    counts = pointer_counts(data)

    rows = []
    i = 0
    n = len(data)
    while i < n:
        b = data[i]
        if b == 0 or not (is_sjis_lead(b) or is_single_byte_text(b)):
            i += 1
            continue
        # a real string starts right after a NUL (or at the very start)
        if i > 0 and data[i - 1] != 0:
            i += 1
            continue
        got = try_string(data, i)
        if got is None:
            i += 1
            continue
        raw, text = got
        # keep only strings that actually contain Japanese
        has_jp = any(ord(c) > 0x2000 for c in text)
        if has_jp and len(text) >= 2:
            va = BASE_VA + i
            refs = count_bytes(data, struct.pack('<I', va))
            rows.append({
                'offset': i,
                'va': va,
                'section': section_of(i),
                'bytes': len(raw),
                'chars': len(text),
                'refs': refs,
                'text': text,
            })
        i += max(1, len(raw))

    w = csv.writer(sys.stdout, lineterminator='\n')
    w.writerow(['offset', 'va', 'section', 'bytes', 'chars', 'refs', 'text'])
    for r in sorted(rows, key=lambda r: r['offset']):
        w.writerow([f"0x{r['offset']:06X}", f"0x{r['va']:08X}", r['section'], r['bytes'],
                    r['chars'], r['refs'], r['text']])

    print(f'# {len(rows)} japanese strings, '
          f'{sum(1 for r in rows if r["refs"])} referenced', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv)
