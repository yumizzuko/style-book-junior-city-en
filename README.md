# Style Book - Junior City — English fan translation

An English fan translation of **Style Book - Junior City** for Nintendo DS.

> This repository contains **no ROM data**. You need your own copy of the
> Japanese retail ROM (`Style Book - Junior City (Japan).nds`, 8,388,608 bytes,
> SHA-1 `96bd9e1e0c147a78b3bc049e48b5248841daee1d`). No ROM or patched game is
> committed here.

## Download the patch

```
stylebook_junior_city_en.xdelta    xdelta3 patch (108,892 bytes)
```

1. Get the Japanese retail ROM:
   - name: `Style Book - Junior City (Japan).nds`
   - size: `8,388,608` bytes
   - format: decrypted
   - SHA-1: `96bd9e1e0c147a78b3bc049e48b5248841daee1d`
   - title `STYLEBOOK-NR`, game code `ABIJ`, maker code `B2`

2. Apply the patch. The easiest way is **Delta Patcher**, a free GUI with
   xdelta3 built in (<https://github.com/marco-calautti/DeltaPatcher/releases>):
   pick the retail ROM as *Original file*, `stylebook_junior_city_en.xdelta`
   as *XDelta patch*, choose an output name, and click **Apply patch**. Android
   users can use **UniPatcher**.

   Or install `xdelta3` (<https://github.com/jmacd/xdelta-gpl/releases>) and run:

   ```bash
   xdelta3 -d -s "Style Book - Junior City (Japan).nds" stylebook_junior_city_en.xdelta "Style Book - Junior City (English demo).nds"
   ```

3. The result must be `8,388,608` bytes with SHA-1
   `97affa2146b783aec0caa1add729daba95001869`.

The patch only works on the untouched retail ROM. Decoding it with xdelta3
gives a byte-identical copy of the built English demo ROM, and `tools/check_rom.py`
passes on that output.

## Status

| Area | State |
|---|---|
| ARM9 strings: menus, items, dialogue, holidays | 602 translated (343 single-line, 249 dialogue, 10 fragments) |
| Diary / friend comments | all 2,435 messages translated (895 empty slots stay empty) |
| Core screen art, labels, stamps and keyboards | 107 files painted |
| Help art: `helpmenu` and 50 help pages (`help001a`..`help025b`) | not painted yet (51 images) |
| Audio | unchanged |

See [`NOTES.md`](NOTES.md) for the full build notes, text limits, and art details.

## Build

You need Python 3.12, the retail ROM, and the `dsd` ROM tool.

1. Install Python packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Put `dsd-windows-x86_64.exe` one folder above this project folder, so
   `../dsd-windows-x86_64.exe` exists. The build runs it with
   `extracted/config.yaml`.

3. Extract the retail ROM into this folder. Use the commands in
   [`NOTES.md`](NOTES.md#commands), starting from your own ROM file.

4. Check the translation tables, then build the ROM:

   ```bash
   python tools/build_demo.py --check
   python tools/build_demo.py
   ```

   The build writes `Style Book - Junior City (English demo).nds` in this folder.
   It backs up the original files into `extracted_text/translations/original/`
   and patches from those backups, so repeated builds give the same result.

5. Verify the ROM:

   ```bash
   python tools/check_rom.py "Style Book - Junior City (English demo).nds" --files extracted/files
   ```

On Windows with Git Bash, set `PYTHONIOENCODING=utf-8` before the commands.

## Repository layout

| Path | Contents |
|---|---|
| `stylebook_junior_city_en.xdelta` | Ready-to-apply patch for the retail ROM |
| `tools/` | Build, validation, art painting and ROM check scripts |
| `extracted_text/translations/` | ARM9 and comment translation tables |
| `extracted_text/from_cinnamoroll/` | Shared English art reused from the Cinnamoroll translation |
| `extracted_text/sections/` | Notes and target text for the help pages |
| `NOTES.md` | Pipeline notes, limits and remaining work |
| `LICENSE` | MIT licence for the translation tooling |

Ignored folders are generated from the retail ROM or are local work files:
`extracted/`, `decompiled/`, `disasm/`, `dsd/`, `images*/`, `previews/`, and
`extracted_text/translations/original/`. ROM images and saves are always
ignored.

## Credits

The shared font/2D helpers and some translated art come from the
Style Book - Cinnamoroll English translation project. The game and its
characters belong to their respective rights holders. This is fan work for a
legally owned copy of the game.
