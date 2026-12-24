# Notes: how this ROM was decompiled

Written after the initial decompile, so a later session does not have to
rediscover the pipeline. Everything was produced from the untouched retail ROM
in this folder.

```
Style Book - Junior City (Japan).nds
size    8,388,608 bytes
sha1    96bd9e1e0c147a78b3bc049e48b5248841daee1d
title   STYLEBOOK-NR      gamecode ABIJ      makercode B2
```

Tool: `dsd-windows-x86_64.exe`, which lives one level up, next to this
project folder. All commands below are run from this folder.

## Commands

```bash
DSD="../dsd-windows-x86_64.exe"

"$DSD" rom extract -r "Style Book - Junior City (Japan).nds" -o extracted
"$DSD" init   -r extracted/config.yaml -o dsd -b dsd/build
"$DSD" dis    -c dsd/arm9/config.yaml -a disasm
"$DSD" delink -c dsd/arm9/config.yaml
"$DSD" lcf    -c dsd/arm9/config.yaml

python tools/unpack_sdat.py extracted/files/sound_data.sdat decompiled/sound
```

Two things that cost time, do not repeat them:

* `dsd init -o <path>` appends the module directory to `<path>`, so `-o dsd/arm9`
  produces `dsd/arm9/arm9/config.yaml` with broken relative paths. Use `-o dsd`
  to get `dsd/arm9/config.yaml`.
* `delink` on a freshly `init`ed project emits one object per section-kind, named
  `_dsd_gap@main_5.o` / `_dsd_gap@itcm_0.o` / `_dsd_gap@dtcm_0.o`. That is
  expected: the generated `delinks.txt` has one entry per section, not per
  function. The objects are still complete relocatable ELFs.

## Address ranges

ARM9 (`extracted/arm9/arm9.bin`, 609,312 bytes, base `0x02000000`):

| | |
|---|---|
| entry | `0x02000800` |
| autoload callback | `0x02000A58` |
| SDK version | `0x02027534` |
| `.text` | `0x02000000` – `0x02073DBC` |
| `.exceptix` | empty (`0x02073DBC`) |
| `.init` | `0x02073DBC` – `0x02073DE4` |
| `.rodata` | `0x02073DE4` – `0x0207C910` |
| `.ctor` | `0x0207C910` – `0x0207C928` |
| `.data` | `0x0207C940` – `0x02094C20` |
| `.bss` | `0x02094C20` – `0x022917A0` |

ITCM `0x01FF8000`, 736 bytes. DTCM `0x027C0000`, 96 bytes.

No ARM9 overlays, no ARM7 overlays, no compressed files (LZ77/Huffman/RLE all
zero), no NARC archives. ARM7 is 161,760 bytes and is the stock Nintendo
firmware blob, so there is no game code there to disassemble; `dsd` only
disassembles ARM9 modules.

## Folder layout

| Path | Contents |
|---|---|
| `extracted/` | ROM layer: `header.yaml`, `header_logo.png`, `arm9/` (arm9.bin + itcm + dtcm + yamls), `arm7/`, `banner/`, `files/` = whole filesystem, `config.yaml`, `path_order.txt` |
| `disasm/` | full ARM9 disassembly, 146,567 lines, one `.s` per module (`_dsd_gap@main_5.s` is the game code) |
| `dsd/arm9/` | decomp project: `symbols.txt` (4,143 symbols), `relocs.txt`, `delinks.txt`, `itcm/`, `dtcm/` |
| `dsd/build/` | delinked ELFs (`main_5.o` = 27,081 symbols), `arm9.lcf`, `objects.txt` |
| `decompiled/sound/` | SDAT split: `sequence/` (7 SSEQ), `sequence_archive/`, `bank/` (2 SBNK), `wave_archive/` (2 SWAR + 47 SWAV), `stream/` (10 STRM), `_raw/` FAT copies, `INDEX.txt` |
| `tools/` | `unpack_sdat.py` |

`extracted/files/` holds 1,134 files: 326 NCLR, 325 NCGR, 182 NSCR, 143 NCER,
143 NANR, 13 `commentNN.csv`, `sound_data.sdat`, and `1414.bin` (129,088 bytes,
header `0e00 0e00`, still unidentified).

## Verification done

Free space is not the only judge -- a rebuild round-trips:

```bash
"$DSD" rom build -c extracted/config.yaml -o rebuilt.nds
```

The output is 8,388,608 bytes and differs from the retail ROM in exactly
**4 bytes**: the secure-area CRC16 at `0x6C` and the header CRC16 at `0x15E`,
both recomputed by dsd. Every other byte matches, so the extraction is complete.

Note: `du` without `--apparent-size` reports inflated totals on this drive
(cluster accounting); `du -sh --apparent-size extracted` gives 6.5M.

## Tools

Shared binaries live in `tools/bin/` one level up, next to this project
folder -- one copy for every project. None of them are on PATH; call them by
full path.

| Tool | Version | Use |
|---|---|---|
| `xdelta3.exe` | 3.2.2 | patch builds against the retail ROM |
| `vgmstream-cli.exe` (+ `*.dll`) | r2168 | decode SSEQ / STRM / SWAV / SBNK to wav, e.g. `-o out.wav in.swav`; keep the DLLs beside the exe |
| `ffmpeg\ffmpeg.exe`, `ffprobe.exe` | 9.1 | re-encode wavs, inspect duration and sample rate |
| `armips.exe` | 0.11.0 | assembler for code hooks; picks the platform with `.nds` / `.gba`, **not** `.arm` |
| `7zr.exe`, `7za.exe` | 26.04 / 9.20 | archives; `7za` also opens zip and cab |

Python (system 3.12, via pip): `ndspy` 4.2.0, `Pillow` 13.0.0, `numpy` 2.5.5.

`tools/nitro2d.py` is the shared Nitro-2D decoder, copied from the Cinnamoroll
project: `python tools/nitro2d.py <files_dir> <out_dir>` writes `tiles/`,
`screens/`, `palettes/` PNGs plus `index.csv`. Verified on this ROM's v1.1
headers (`help025b` 256x1152, `mgs_logo` and `portal_01` 256x256).

armips is a 32-bit build and needs the x86 Visual C++ runtime, installed with
`winget install --id Microsoft.VCRedist.2015+.x86 -e`. Without it Windows fails
the exe with `0xC000007B` -- it looks like a corrupt download but is not.

## Text inventory

The ROM has been fully scoured; see `extracted_text/REPORT.md` for the numbers
and the per-class breakdown.

* `extracted_text/arm9_strings.csv` -- every Shift-JIS string in ARM9 (346 real
  `.data` strings, 294 pointer-referenced). Rows with `section = .text` are
  mis-decoded code, ignore them.
* `extracted_text/comments/` -- the 13 `commentNN.csv` banks decoded to
  `messages.csv` (2,435 messages) plus the format rules (`片` page marker,
  `○ニックネーム○` / `友達ニックネーム` / `○アクセサリー○` tokens).
* `images_to_translate/` -- 105 backgrounds whose text is flat enough to paint
  in IbisPaint, grouped by family. Every folder (and the root) has a
  `readme.txt` in plain text pairing each image with the exact Japanese on it
  and the exact English to write there; `README.md` is the same table in
  Markdown.
* `images_for_agent/` -- 4 stamp palettes and 8 UI tile atlases whose kana lives
  at the 8x8 tile level; `NOTES.md` has the plan. These are mine to edit.
* `extracted_text/sections/*.md` -- the raw survey tables the two folders were
  generated from (232 rows).

Regenerate the folders with `python tools/build_image_folders.py`, the per-folder
`readme.txt` files with `python tools/write_folder_readmes.py` (this one only
writes text, it never touches the PNGs, so it is safe after painting starts),
the message table with `python tools/export_comments.py`.

## English text patch

The non-image text is translated and a demo ROM is built:
`Style Book - Junior City (English demo).nds` (8,388,608 bytes, header CRC
valid, 1,134 files verified).

| piece | where |
|---|---|
| ARM9 strings, single-line (343) | `extracted_text/translations/arm9_en.tsv` |
| ARM9 strings, multi-line dialogue (249) | `arm9_new_a/b/c.tsv` |
| 10 text fragments inside pointer blobs | `extracted_text/translations/arm9_extra.tsv` |
| message banks, all 13 banks (2,435 notes) | `extracted_text/translations/messages_en.tsv` |
| capacity budget per string | `extracted_text/arm9_strings_full.csv` |
| pristine originals | `extracted_text/translations/original/` |
| build pipeline | `python tools/build_demo.py` (`--check` validates only) |

**Text limits enforced by `tools/build_demo.py` (`--check`):**

* **ARM9 strings:** every explicit line must be **256 px wide or less**
  (ASCII = 7 px, fullwidth/non-ASCII symbols = 14 px, so 36 ASCII characters
  maximum).  Text must be Shift-JIS and plain ASCII, fit the string's byte
  capacity, and stay clear of the next object.  There is no enforced line-count
  limit for ARM9 strings; keep the original Japanese line count as a layout
  guideline.
* **Comment notes (`messages_en.tsv`):** each message must have **5 lines or
  fewer**, and every line must be **140 px wide or less** (20 ASCII characters,
  or 10 fullwidth glyphs).  Message count must match the original bank, tokens
  (`○ニックネーム○`, `友達ニックネーム`) and `片` markers must match, double
  quotes are rejected, and the text must be Shift-JIS encodable.

**The first demo was still Japanese in the intro because the scanner was wrong.**
`tools/scan_text.py` rejected any byte below 0x20 inside a string, so every
string containing the 0x0A line break was skipped — 249 multi-line dialogue
strings (4,651 characters), including the whole opening sequence. Fixed: 0x0A
is now accepted, and `tools/scan_text_full.py` inventories all 605 `.data` blobs
(346 single-line + 249 multi-line + 10 that are pointer/binary data, not text).

602 strings are translated: 343 single-line strings, 249 multi-line dialogue
strings and 10 fragments in `arm9_extra.tsv`. `0x0903EC` ("かわいいかおだね！",
the intro face speech bubble) was missed by the scanner because it sits right
after a pointer table; it is now in `arm9_extra.tsv` as "What a cute face!".
13 ARM9 slots stay Japanese on purpose: `友達ニックネーム` and `○ニックネーム○`
(0x0940A4, 0x0940B8) are match tokens the message banks are substituted
against, 0x0940E0 is a full-width blank spacer, and the other 10 are
pointer/binary data, not text. Anything still untranslated on screen is painted
art (`画面にタッチしてね！` is in a background image), not a ROM string.

Key facts that make this work (details in `extracted_text/font_findings.md`,
`string_slots.csv`, `rebuild_findings.md`):

* The font is `extracted/files/1414.bin`, 4,610 glyphs of 14x14 1bpp, and glyph
  index = ASCII - 0x20, so **plain ASCII renders at 7 px**, half the width of a
  kana. English is therefore narrower than the Japanese it replaces.
* Every string has a fixed in-place budget (its NUL and the padding to the next
  slot). English was fitted into those bytes, so no pointer was patched and no
  relocation was needed. `arm9.bin` cannot grow: it ends exactly at `bss_start`
  (0x02094C20), and appended bytes would be zeroed at boot.
* The 13 `commentNN.csv` files are ordinary files, so their sizes may change;
  dsd rebuilds the FAT/FNT. That shift is why ~5.5 MB of the image differs from
  retail even though the files all match.
* `tools/fix_crc.py` restores the secure-area CRC16 from retail and recomputes
  the header CRC16, so unrelated bytes stay identical.

**ARM9 overflow into the next object (white screen after the surname step).**
The string scanner sized each slot by the gap to the next *text* slot, so it
missed other objects that sit right after a string: file names (`prof_06`,
`sche_bg`, `c_day`, `pocket_05`, `commu_bg`, `helpmenu`), the `%d` format
fragment, a tiny `予` fragment, and two pointer tables. 13 English strings were
longer than the Japanese and their NUL overwrote those neighbours -- e.g.
`0x0906A0` ("Does the portrait look right?") wiped the start of `prof_06`,
the portrait-confirm screen art. `check_arm9` now also stops every string
before the first non-zero byte after the original NUL, and those 13 strings
were shortened (`%d pcs` -> `x%d` in the two item prompts). `NOTES.md` text in
the tables above mentions the old wording for those 13 lines only.

**Comment bank fix (found during the same investigation).** Each
`commentNN.csv` is not a single row: it holds ~38 rows of 5 quoted fields
(about 2,435 messages over the 13 banks), and the old writer replaced the whole
file with the 5 translated messages of row 1, deleting the rest. The game then
white-screened on the next profile step that reads a comment slot.
`write_comments` now rewrites every row and field from the retail backup.
`messages_en.tsv` covers all 2,435 messages (2,370 in rows 2-38 plus the 65
first-row notes); empty slots stay empty. Each field keeps its original line
ending (LF or CRLF), so the bank layout stays the same while every message is
English.

## Font and letter spacing

`extracted/files/1414.bin` is byte-identical in Style Book - Cinnamoroll (Japan
and its English demo) and this game (same MD5 `b0e05b12...`, 129,088 bytes), and
neither patch replaces it. The visible difference between the two translations
is **tracking**: the Cinnamoroll patch writes English as full-width characters
(`chr(0xFEE0)` mapping), so each letter takes a 14 px cell, while this game
draws plain ASCII at half width (7 px) and packs two letters into one cell.
The demo keeps the retail half-width look: about 36 characters per line.

A full-cell variant (14 px per letter) was built and tested, then dropped.
It patched four ARM words -- `0x02009A9C` and `0x02009B48` (draw),
`0x02009D84` (measure), `0x02009E1C` (advance/wrap) -- and re-flowed all text
to 17 characters per line (10 in the narrow comment banks). Its assembler
script, re-wrap tools, rewrapped text and preview renders were deleted after
the revert; the description here is enough to rebuild them if needed.
`tools/font_specimen.py` still draws the two trackings side by side, and
`tools/inspect_font.py` decodes the glyph table.

## Art reused from the Cinnamoroll patch

Both Style Book games use the same Nitro-2D art for many screens and buttons.
When Junior City's retail copy of a file is byte-identical to Cinnamoroll's
retail copy, the finished Cinnamoroll English file can be dropped in unchanged.
`tools/import_from_cinnamoroll.py` finds those files, writes them to
`extracted_text/from_cinnamoroll/` (with a manifest `readme.txt`), and
`tools/build_demo.py` copies them over `extracted/files` before the dsd build.
The Junior City originals are backed up in
`extracted_text/translations/original/` on first build.

38 files are reused: 37 whose original is byte-identical (`i_09` YES/NO,
`i_10` LEFT/RIGHT, `nyu_01`/`nyu_02`/`nyu_03`/`pennyu04` keyboard buttons and
counter, `prof_06` face select header, `prof_07` birthday units, `signe_i` and
`signe_i3` signature menus, `commu_i`/`commu_i2` communication buttons,
`portal_i` pills, `prof_10` favourites table, `ad_i`, `apr_01`, `diary_i3`,
`diary_i4`, `memory_i`/`memory02`/`memory03`,
`pocket_02`..`05`, `emoji01`), plus `t_i_02.NCGR` (title prompt), whose
Junior City copy differs from Cinnamoroll's only inside tiles Cinnamoroll
repainted. The palettes (`.NCLR`) were not copied, so each game keeps its own
shading; Cinnamoroll's repaint only uses palette indices the original art used.

`diary10_2.NSCR` is now also excluded: Cinnamoroll rewrote the tilemap together
with its own `diary10_2.NCGR`, but Junior City's NCGR differs, so importing the
map alone scrambled the Recent Diary list screen.  The import tool now rejects
an NSCR that needs Cinnamoroll's rewritten NCGR, and `art_pass.py` paints the
JC screen itself.

Not reusable, so these still need their own translation: `i_01.NCGR` (BACK
button), `prof_01` (member card), `prof_05`, `prof_i2` (profile buttons),
`commu_i3` (connecting panel), `shop_i`/`shop_i4`, `diary_i2`, `memory01`,
`time_i`, the `help*` pages, `helpmenu`, and the main-menu icons (Cinnamoroll
`tmicon01`; Junior City names this file `menu_icon`).

## Art pass (files Cinnamoroll could not cover)

`tools/art_pass.py` paints English into the baked labels of files whose
original art differs between the two games.  It uses the painter library copied
from Cinnamoroll (`tools/artlib/patch_art.py`, `paint.py`, `pixelfont.py`,
`patch_bg.py`) and works from the untouched retail copies in
`extracted_text/translations/original/`, so the build is reproducible.
`tools/art_view.py` renders any cell bank or bg screen to a PNG for checks
(`cells i_01`, `screen prof_01`, `--orig` for the retail state).

Done so far (107 files, 58 assets):

| file | cells / screen | English |
|---|---|---|
| `i_01` | 0, 1 (24x24) | BACK |
| `diary_i2` | 1-4 (40x32 / 40x24 pills) | ERASE / DRAW |
| `prof_i2` | all 6 (152x48 pills, body + layer tiles) | MY PROFILE / FRIEND PROFILE / NEW FRIEND |
| `shop_i`, `shop_i4` | cell 0 (216x32 plate) | ITEM SHOP / ITEM MENU |
| `prof_01` | 256x192 bg screen | MEMBERS CARD, NICKNAME, SURNAME, NAME, BIRTHDAY, Y/M/D |
| `time_i` | cells 0-15 sound picker, cell 16 label | SOUND, BEEP, RING RING, JINGLE 1-6, ALARM TIME |
| `menu_icon` | cells 0-4 cup labels, cell 5 UFO button (pal-0 label tiles) | FRIENDS, DIARY, SCHEDULE, TOOLS, SHOP, UFO |
| `diary10_2` | 256x192 Recent Diary list (NCGR + NSCR) | RECENT DIARY |
| `c_day`, `c_week`, `sche01`, `prof_02`, `pocket_01`, `shop_bg2` | 256x192 screens | TIME, DETAILS, TODAY'S EVENTS, calendar/birthday/diary, DAY/WEEK/MONTH, MON-SUN, schedule labels, REGISTER/FINISH/EDIT, DAY tab, ITEM SHOP |
| `page01_2`..`page12_2` | 256x192 diary pages (NCGR + NSCR) | YEAR / MONTH / DAY headers |
| `prof_05` | 256x1136 profile scroll | 18 tab labels + Y/M/D, SIGN, TYPE |
| `memory01` | 256x192 memory-check screen | FRIEND LIST, SCHEDULE, DIARY, MONEY BOOK, LEFT, PPL/DAYS, % USED |
| `commu_i3` | cell 0 banner tiles (shared by the connection stages) | CONNECTING |
| `commu_i4` | cell 0 (216x20 header plate) | PROFILE SWAP LIST |
| `sche_i` | all 12 cells (calendar D/W/M markers) | DWM, D, W, M |
| `help_i7` | cells 0-5 (88x24 labels) | MONEY BOOK, ALARM, MEM CHECK |
| `help_i8` | cells 0-5 (88x24 labels) | PROFILE SWAP, SHARE DIARY, FIND FRIENDS |
| `i_16` | cells 0, 1 | WHEN SET |
| `like00` | cell 13 | THANKS |
| `portal_i2` | shared month glyph tiles 0-12 | cleared; blue numbers 1-12 stay |
| `signe_i2` | cells 0, 1 | WRONG / CORRECT |
| `fuku` | cells 0, 1 (lucky bag labels) | LUCKY BAG |
| `emoji02`, `emoji10` | stamp palettes with kana labels | English stamp labels and unit words |
| `pennyu02`-`pennyu23` | 22 on-screen keyboard screens (NCGR + NSCR) | English keyboard labels |

Notes for the painter: `prof_i2` shares tile bodies in two groups (blue cells
0/2/4, orange cells 1/3/5) and stacks label layers on 1/2/4/5, so body tiles are
written before layer tiles.  `prof_01` is a background whose cells use several
palette banks; it is painted as a picture, snapped to each cell's own bank and
written through the tile pool with flips reused (208 patterns, no merged blocks).
`tools/build_demo.py` backs up these files to `extracted_text/translations/original/`
and calls `art_pass.apply()` before the dsd build.

Still to paint (art differs, not reusable, not done): `helpmenu` (the help
index) and `help001a`..`help025b` (50 help pages), 51 help images in total.
These are the only remaining art files with Japanese text. `commu_i3` is now
painted (see the table above).

## Hidden ARM9 strings and menu art (found from screenshots)

Seven more plain strings were missed by the scanner because they sit right
after pointer tables (the same reason as the `0x0903EC` intro bubble):
`0x08886C`, `0x08EF48`, `0x08FAE4`, `0x0911AC`, `0x092DD4`, `0x093280` and
`0x093460` ("Turn on DS / Wireless Comm.", the DS wireless prompt). They are
now in `arm9_extra.tsv` (602 strings in total). `0x08FAE4` was later reworded
to "It's your / diary corner!" (the slot holds 23 bytes, so the longer "This
is your diary corner!" cannot fit).

The main-menu cup labels and the `うらしん` UFO button are **baked art** in
`menu_icon.NCGR` (palette-0 label tiles over the cups), not strings. They are
now painted by `art_pass.py`: フレンドリスト=FRIENDS, にっき=DIARY,
スケジュール=SCHEDULE, ツール=TOOLS, ショップ=SHOP, うらしん=UFO (the
button is a little flying saucer). The alarm screen's `おしらせ音`,
`セットされている時間` and the chime names were also baked in `time_i.NCGR`
(cells/layers; `time_bg` is only the sun pattern) and are now painted by
`art_pass.py`: chimes are BEEP, RING RING, JINGLE 1-6.

## Next

Run the demo on hardware/an emulator to see the text and the painted assets
(nothing here has been booted yet). Then: re-wrap anything that looks clipped in
the 14-key fields, `%d0K` / `%d00M` money suffixes want a check against the
money book display, and paint the remaining help art in the "Still to paint"
list above (`helpmenu` and `help001a`..`help025b`).
The 20 core screen images were repainted and the ROM rebuilt (check_rom OK).
