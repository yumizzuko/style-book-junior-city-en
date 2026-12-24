"""Split an SDAT sound archive into its member files.

Usage:
    python tools/unpack_sdat.py <sound_data.sdat> <output_dir>

Files are written with the symbol names stored in the archive, one folder per
kind:

    sequence/            SSEQ   (BGM / jingles)
    sequence_archive/    SSAR
    bank/                SBNK
    wave_archive/        SWAR, plus one .swav per contained wave
    stream/              STRM   (pre-recorded audio: voices, SFX)

A raw copy of each member from the archive's FAT goes to `_raw/` as well, so
the archive can be reassembled byte for byte even if ndspy re-encodes a member.
`INDEX.txt` lists every file with its archive file ID and size.
"""

import os
import struct
import sys

import ndspy.soundArchive as soundArchive


KINDS = [
    ('sequence', 'sequences', '.sseq'),
    ('sequence_archive', 'sequenceArchives', '.ssar'),
    ('bank', 'banks', '.sbnk'),
    ('wave_archive', 'waveArchives', '.swar'),
    ('stream', 'streams', '.strm'),
]


def read_fat(data):
    """Return [(index, offset, size)] from the SDAT FAT block."""
    sym_off, sym_size, info_off, info_size, fat_off, fat_size, \
        file_off, file_size = struct.unpack_from('<8I', data, 0x10)

    magic, block_size, count = struct.unpack_from('<4sII', data, fat_off)
    if magic != b'FAT ':
        raise SystemExit(f'bad FAT magic {magic!r}')

    entries = []
    for i in range(count):
        offset, size, _reserved = struct.unpack_from('<III', data, fat_off + 12 + i * 12)
        entries.append((i, offset, size))
    return file_off, entries


def to_bytes(obj):
    """ndspy's save() returns (data, ...metadata) for most sound classes."""
    data = obj.save()
    if isinstance(data, tuple):
        data = data[0]
    return bytes(data)


def safe_name(name, fallback):
    if not name:
        return fallback
    keep = []
    for ch in name:
        keep.append(ch if (ch.isalnum() or ch in '_-') else '_')
    return ''.join(keep).strip('_') or fallback


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    sdat_path, out_dir = argv[1], argv[2]
    data = open(sdat_path, 'rb').read()
    sdat = soundArchive.SDAT(data)
    file_off, fat = read_fat(data)

    os.makedirs(os.path.join(out_dir, '_raw'), exist_ok=True)

    index = []
    written = 0

    for kind, attr, ext in KINDS:
        kind_dir = os.path.join(out_dir, kind)
        os.makedirs(kind_dir, exist_ok=True)
        for slot, (name, obj) in enumerate(getattr(sdat, attr)):
            base = safe_name(name, f'{kind}_{slot:02d}')
            path = os.path.join(kind_dir, base + ext)
            n = 1
            while os.path.exists(path):
                path = os.path.join(kind_dir, f'{base}_{n}{ext}')
                n += 1
            with open(path, 'wb') as f:
                f.write(to_bytes(obj))
            index.append((kind, os.path.relpath(path, out_dir), os.path.getsize(path), base))
            written += 1

            if kind == 'wave_archive' and hasattr(obj, 'waves'):
                wave_dir = os.path.join(kind_dir, base)
                os.makedirs(wave_dir, exist_ok=True)
                for i, wave in enumerate(obj.waves):
                    wpath = os.path.join(wave_dir, f'{i:03d}.swav')
                    with open(wpath, 'wb') as f:
                        f.write(to_bytes(wave))
                    index.append((kind, os.path.relpath(wpath, out_dir),
                                  os.path.getsize(wpath), f'{base}/{i:03d}'))

    # Raw FAT copies, named by archive file ID.
    for fid, offset, size in fat:
        raw_path = os.path.join(out_dir, '_raw', f'{fid:04X}.bin')
        with open(raw_path, 'wb') as f:
            f.write(data[file_off + offset:file_off + offset + size])
        index.append(('raw', os.path.relpath(raw_path, out_dir), size, f'fileid {fid}'))

    with open(os.path.join(out_dir, 'INDEX.txt'), 'w', encoding='utf-8') as f:
        f.write(f'source: {os.path.basename(sdat_path)}\n')
        f.write(f'archive size: {len(data)}\n')
        f.write(f'fat entries: {len(fat)}\n\n')
        f.write('kind\tpath\tbytes\tname\n')
        for row in index:
            f.write('\t'.join(str(x) for x in row) + '\n')

    counts = {}
    for kind, _path, size, _name in index:
        counts[kind] = counts.get(kind, 0) + 1
    print(f'{written} archive members decoded, {len(fat)} raw FAT copies')
    for kind in sorted(counts):
        print(f'  {counts[kind]:3d}  {kind}')


if __name__ == '__main__':
    main(sys.argv)
