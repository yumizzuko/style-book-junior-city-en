# Can we produce a valid modified ROM? (rebuild findings)

Tested 2026-12-06 on a copy of `extracted/` in the system temp dir. The retail
ROM and the real `extracted/` tree were not modified. Scratch dir removed after
testing.

## 1. Baseline build reproduces the ROM

```bash
DSD="../dsd-windows-x86_64.exe"
"$DSD" rom build -c extracted/config.yaml -o baseline.nds
```

Output: 8,388,608 bytes, identical to retail apart from **4 bytes**:

* `0x6C-0x6D` — secure-area CRC16, retail `0x67FE`, dsd writes **`0x0000`**
* `0x15E-0x15F` — header CRC16, retail `0xB8AE`, dsd recomputes `0xC564`
  (it differs from retail only because `0x6C` was in the covered range and got
  zeroed)

`tools/check_rom.py baseline.nds --files extracted/files` → OK, 1134 files in
the ROM byte-identical to `extracted/files/`.

**Header CRC16 algorithm** (verified: reproduces retail `0xB8AE` exactly):
CRC-16/ARC — init `0xFFFF`, reflected poly `0xA001`, no xorout — over bytes
`0x00-0x15D`.

The secure-area CRC16 (`0x6C`) is **not** a CRC-16/ARC of the plaintext secure
area; none of the obvious slices/algorithms reproduce `0x67FE`. dsd always
writes zero there. Since we never touch the secure area (`0x4000-0x7FFF`), the
correct and byte-exact fix is to copy the retail value back and then recompute
the header CRC:

```python
struct.pack_into('<H', rom, 0x6C, struct.unpack_from('<H', retail, 0x6C)[0])
struct.pack_into('<H', rom, 0x15E, crc16_arc(bytes(rom[:0x15E])))
```

With that, a build whose only change is one 4-byte ARM9 string differs from
retail in **exactly those 4 text bytes** — CRCs equal retail, nothing else
moved.

## 2. Changing a file's size is safe

`comment00.csv` grown from 10,962 to 10,970 bytes (+8), then rebuilt.

* Build succeeds, no warnings.
* FAT/FNT are rebuilt; ROM still 8,388,608 bytes.
* All 1134 files parse and byte-match the source dir; filesystem total grows by
  exactly 8 bytes.
* Header CRC valid, no overlapping regions.

So the 13 `commentNN.csv` can be any length. Don't rely on the `rom size` field
at `0x80` for validation — dsd keeps it at the used-data size (it only moved
when ARM9 grew).

## 3. Growing ARM9 works structurally, but not as free space

Padded `arm9.bin` with 4,096 `0x00` bytes (609,312 → 613,408) and rebuilt.

* Header updates itself: `arm9_size 0x94F78 → 0x95F78`, ARM7 moves
  `0x99000 → 0x9A000` (512-byte alignment), FNT `0xC0800 → 0xC1800`, FAT
  `0xC4400 → 0xC5400`, banner `0xC6800 → 0xC7800`, rom-size field
  `0x6E2828 → 0x6E3828`.
* Filesystem parses, all 1134 files byte-identical, ROM still 8 MB, CRCs valid.

**Caveat — this space is not usable for strings.** ARM9's file size is exactly
`bss_start`: `609,312 = 0x94C20`, `0x02000000 + 0x94C20 = 0x02094C20`. Anything
appended to `arm9.bin` lands inside `.bss`, which the SDK zeroes at boot, so
data placed there disappears at runtime. Using appended space would require
moving `bss_start` forward (and the code-settings/bss-clear path that reads it)
— not worth it. **Keep every ARM9 string edit in place, inside its existing
slot**, or relocate into genuinely unused bytes between existing `.data`
objects (sibling analysis).

## 4. Recommended build + verify pipeline

```bash
# 1. build
"$DSD" rom build -c extracted/config.yaml -o "Style Book - Junior City (English demo).nds"

# 2. restore secure-area CRC16 from retail, recompute header CRC16 (tools/fix_crc.py)
python tools/fix_crc.py "Style Book - Junior City (English demo).nds"

# 3. structural + filesystem check
python tools/check_rom.py "Style Book - Junior City (English demo).nds" --files extracted/files
```

`tools/check_rom.py` prints ROM size, both CRC16s, ARM9/ARM7/FNT/FAT/banner
ranges with overlap and bounds checks, the file count, and (with `--files`) a
byte comparison of every file against the extraction dir.

## Caveats

* Output is always padded to 8,388,608 bytes (the retail image size); that is
  normal and required, do not trim it.
* Do **not** re-save the ROM with `ndspy`: `NintendoDSRom.save()` re-emits a
  packed 7,219,400-byte image. Only dsd (or a raw byte patch) should write the
  final file.
* The build does not verify that the game runs. Nothing here proves the patched
  text renders correctly — that needs an emulator or hardware.
* `extracted/` must stay in sync with what is patched: the build always
  regenerates the ROM from `extracted/`, so string edits belong in
  `extracted/arm9/arm9.bin` (or a patch script applied to it), not only in the
  output ROM.
