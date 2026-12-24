# 🎀 Style Book - Junior City / スタイルブック ～ジュニアシティ～ — English fan translation 🎀

an English translation of **Style Book - Junior City** (スタイルブック
～ジュニアシティ～), a Japan-only DS game. it is delivered as an **xdelta patch**
that you apply to your own copy of the retail Japanese ROM ! ˚ ༘ ೀ⋆🎀｡˚

> This repository contains **no ROM data**. You need to supply the Japanese ROM
> yourself. If you do not own a cartridge, we cannot help you obtain one.

## how to patch the game 🎀

```
stylebook_junior_city_en.xdelta     xdelta3 patch (108,892 bytes)
```

this is the full walkthrough for first-time patchers. you do not need to know
anything about ROMs or the command line — just follow the steps in order. if
something goes wrong, see [PATCHING.md](PATCHING.md) for a slower guide and
more error messages.

### 1. get your Japanese ROM ready 🎀

| what | must be |
|---|---|
| file name | `Style Book - Junior City (Japan).nds` |
| size | `8,388,608` bytes (8 MB) |
| format | **decrypted** |
| sha1 | `96bd9e1e0c147a78b3bc049e48b5248841daee1d` |
| title | `STYLEBOOK-NR` |
| game code | `ABIJ` |
| maker code | `B2` |

a few things to know:

- if your ROM is inside a `.zip` or `.7z` file, **extract it first**. patch the
  `.nds` file, not the archive.
- the ROM must be the plain, decrypted Japanese release. a trimmed, bad or
  re-encrypted dump will not match the patch.
- keep the retail ROM somewhere safe. never overwrite it with the patched game.

### 2. check that the ROM is the right one 🎀

this step saves you from almost every patching error. compare the SHA-1 hash
of your file with the one in the table above.

on **Windows**, open Command Prompt in the folder that holds the ROM and run:

```bat
certutil -hashfile "Style Book - Junior City (Japan).nds" SHA1
```

in **PowerShell**:

```powershell
Get-FileHash -Algorithm SHA1 "Style Book - Junior City (Japan).nds"
```

on **macOS** or **Linux**:

```bash
sha1sum "Style Book - Junior City (Japan).nds"
```

the hash must be exactly
`96bd9e1e0c147a78b3bc049e48b5248841daee1d`. if it is different, stop here and
find a clean decrypted dump. do not try to force the patch.

### 3. apply the patch 🎀

#### the easy way: Delta Patcher (Windows, macOS, Linux)

**Delta Patcher** is a free, open-source program with xdelta3 built in. there
is nothing else to install.

1. download the latest release from
   <https://github.com/marco-calautti/DeltaPatcher/releases>.
2. unzip it and run `DeltaPatcher.exe` (or the version for your system).
   It opens in **apply** mode.
3. **Original file:** choose your Japanese
   `Style Book - Junior City (Japan).nds`.
4. **XDelta patch:** choose `stylebook_junior_city_en.xdelta`.
   Keep the `.xdelta` ending — the file picker may hide other extensions.
5. **Output file:** choose a new name, for example
   `Style Book - Junior City (English demo).nds`. do not choose the retail file.
6. click **Apply patch** and wait a few seconds.

use **Delta Patcher 3.1.5 or newer**. this patch uses LZMA compression inside
the xdelta format, and older 3.0.x builds cannot read it. leave checksum
checking switched on; if it reports a source or checksum error, the ROM is not
the right one.

#### on a phone: Android

install [UniPatcher](https://f-droid.org/en/packages/org.emunix.unipatcher/)
from F-Droid or the Play Store. choose the Japanese ROM as the original file,
`stylebook_junior_city_en.xdelta` as the patch, pick an output path, and apply.

#### on a Mac: MultiPatch

[MultiPatch](https://projects.sappharad.com/multipatch) also applies xdelta
patches. choose the Japanese ROM as the source, the `.xdelta` file as the
patch, and choose a new output file.

#### or from a terminal: xdelta3

download `xdelta3` from
<https://github.com/jmacd/xdelta-gpl/releases> and install it, or use a package
manager (`brew install xdelta`, `apt install xdelta3`, and so on). on Windows
the release has `xdelta3-3.1.0-x86_64.exe`; you can rename it to
`xdelta3.exe` and run it from the folder that holds both files.

open a terminal in the folder that holds the ROM and the patch, then run:

```bash
xdelta3 -d -s "Style Book - Junior City (Japan).nds" stylebook_junior_city_en.xdelta "Style Book - Junior City (English demo).nds"
```

`-d` means decode (apply the patch) and `-s` gives the clean ROM it patches
from. the last argument is the new output file.

### 4. check the patched file 🎀

after patching, the new file must be:

| what | must be |
|---|---|
| size | `8,388,608` bytes |
| sha1 | `97affa2146b783aec0caa1add729daba95001869` |

check it with the same `certutil`, `Get-FileHash` or `sha1sum` command from
step 2, using the output file name. if the size and hash match, the patched
game is complete and identical to the build this patch was made from.

the patched ROM keeps the same internal title as the retail game
(`STYLEBOOK-NR`); the game name is in its logo. use the output file name to
tell the two files apart in your emulator or flashcart menu.

### 5. play it 🎀

open the patched `.nds` file in **melonDS**, or copy it to a DS flashcart.
melonDS keeps its save file next to the ROM. you do not need to keep the
retail ROM next to it after patching; keep it somewhere safe for next time.

### if the patch fails 🎀

- **`xdelta3: target window checksum mismatch` / `XD3_INVALID_INPUT` /
  Delta Patcher says the input is wrong** — the ROM is not the one the patch
  was built from. check the size and SHA-1 again; it must be the full decrypted
  8,388,608-byte dump.
- **Delta Patcher says it cannot read the patch** — update to Delta Patcher
  3.1.5 or newer. the patch uses LZMA compression.
- **the patch finishes, but the game is still Japanese** — you are probably
  booting the original retail ROM. open the new output file from step 3 instead.
- **the patch produces an error about the source file** — extract the ROM from
  its `.zip` first, and do not patch a patched file. apply the patch to the
  untouched retail ROM only.
- **Flips or another IPS patcher will not open the patch** — those tools only
  handle IPS/BPS patches. use Delta Patcher, UniPatcher, MultiPatch or xdelta3.
- **the game shows a white screen** — check that the patched file has the
  correct size and SHA-1. then try the latest melonDS with the ROM untrimmed.
  an emulator or bad-dump problem is not fixed by patching again.

## what is translated 🎀

all game text and almost all of the text baked into the screens:

| Area | State |
|---|---|
| **menus, buttons and tools** — title prompts, main menu, profiles, diary pages, schedule, calendar, item shop, money book, alarm, memory check, connection screens, stamps and on-screen keyboards. | translated / repainted |
| **all ARM9 text** — 602 strings: 343 single-line, 249 multi-line dialogue and 10 fragments. item names, item descriptions, ink and colour descriptions, holiday names, save/error messages and the diary prompts. | translated |
| **friend comments** — all 2,435 messages across the 13 `commentNN.csv` banks (895 empty slots stay empty). | translated |
| **baked screen art** — 107 files repainted: labels, pills, banners, member card, calendar, diary headers, keyboards, stamps, profile tabs and memory check. | repainted |
| **help art** — the help index and 50 help pages. | not translated yet |
| and probably other stuff | _still gotta figure it out_ |

deliberately **not** translated: the game's logo stays as shipped, as does the
Japanese audio. a few internal text tokens stay Japanese because the game uses
them to insert names and page breaks. see [NOTES.md](NOTES.md) for the full
technical details.

## what isn't translated yet / known bugs (that i know of) 🎀

| Area | State |
|---|---|
| help art: `helpmenu` and `help001a`..`help025b` (51 images) | not translated yet |
| optional punctuation keyboard (`pennyu24`) | not repainted |
| emulator and hardware testing | build and ROM checks pass, but the ROM has not been playtested in an emulator or on a DS yet, so some clipped text or art may remain |

## what remains and will remain unchanged 🎀

some things are left Japanese on purpose — they are not bugs and they will not
change in later releases:

| Item | Why it stays |
|---|---|
| voice clips, music and sound effects | all audio is untouched: the Japanese voice clips, the background music and every jingle stay exactly as shipped |
| the logo of the game | the original *Style Book - Junior City* logo is kept exactly as it is, not repainted |
| small map symbols in the stamp palette (`emoji05`) | they are single pictograms (postal mark, shrine, house, torii and so on), not sentences, and they read as icons |
| internal name/page tokens (`友達ニックネーム`, `○ニックネーム○`) | the game substitutes the player's name into them; changing them would break comments and diary pages |

## help review the English ! 🎀

this translation has not been checked by a native speaker, and it is **greatly
encouraged** that a native or genuinely skilled Japanese speaker reads back
through it. if a line sounds off, choppy or just unlike something a person
would say, please open an issue or a pull request — both accuracy and the way
the English reads are fair game, and the build verifies that a replacement still
fits its box before it can be merged ! ໒꒰ྀིᵔ ᵕ ᵔ ꒱ྀི১

## where the translation comes from 🎀

the Japanese was read straight out of the game — the Shift-JIS strings in ARM9,
the `commentNN.csv` friend messages and the text baked into the screens and help
pages — and translated by the AI agent from its own knowledge of Japanese. no
machine-translation service, no pre-existing fan translation and no script dump
from elsewhere was used, and no online dictionary was queried while writing it:
the readings come from the model's trained language knowledge, with the game's
own context (who is speaking, which screen, which kana are used) settling the
ambiguous cases.

that is also why the review call above matters. afterwards **I (yumizzuko)** went over
the English: proof-reading, adjusting wording, repairing syntax and smoothing
lines that read stiffly before they went into the build 🧸ྀི

## building it yourself 🎀

everything needed is in this repository — the build is reproducible from the
retail Japanese ROM, which is *not* included.

requirements: Python 3.12, `Pillow` and `ndspy` (in `requirements.txt`),
`xdelta3`, and the `dsd` ROM tool.

```bash
python -m pip install -r requirements.txt
```

1. put `dsd-windows-x86_64.exe` one folder above this project folder, so
   `../dsd-windows-x86_64.exe` exists.
2. extract the retail ROM into this folder. the exact `dsd` commands are in
   [NOTES.md](NOTES.md#commands).
3. validate the translation tables, then build the ROM:

   ```bash
   python tools/build_demo.py --check
   python tools/build_demo.py
   ```

   the build prints `validation OK` and writes
   `Style Book - Junior City (English demo).nds` in this folder. it backs up
   the original files into `extracted_text/translations/original/` and patches
   from those backups, so repeated builds give the same result.
4. verify the ROM and its hash:

   ```bash
   python tools/check_rom.py "Style Book - Junior City (English demo).nds" --files extracted/files
   sha1sum "Style Book - Junior City (English demo).nds"
   ```

   the result must be `8,388,608` bytes with SHA-1
   `97affa2146b783aec0caa1add729daba95001869`.
5. rebuild the patch from the clean ROM and the new demo ROM:

   ```bash
   xdelta3 -9 -e -s "Style Book - Junior City (Japan).nds" "Style Book - Junior City (English demo).nds" stylebook_junior_city_en.xdelta
   ```

   the patch is `108,892` bytes with SHA-1
   `f6829e137e934b12021ade9fbb98ec683e7e8661`. keep the retail ROM untouched
   and make sure only the patch file goes into the repository.

what each tool does:

| Path | Purpose |
|---|---|
| `tools/build_demo.py` | the whole build: ARM9 strings, comment banks, art pass, checks, ROM build and CRC fix |
| `tools/art_pass.py` | repaints baked label and screen art through `tools/artlib/` |
| `tools/artlib/` | tile/sprite painters, shared painters, the 5x7 pixel font and the Cinnamoroll art import helpers |
| `tools/nitro2d.py` | NCGR / NCLR / NSCR / NCER readers and PNG export |
| `tools/check_rom.py` | checks the rebuilt ROM header, CRCs and filesystem against `extracted/files` |
| `tools/export_comments.py` | exports all 2,435 comment messages to CSV |
| `tools/check_private.py` | scans tracked files and git history for private paths, keys and game files |

`extracted/` (the unpacked ROM), `decompiled/`, `disasm/`, `dsd/` and the
retail backups in `extracted_text/translations/original/` are not in the
repository — regenerating them is a local step, and they contain retail data.
ROMs, saves and previews are ignored too.

before you push a change to GitHub, run the privacy check:
`python tools/check_private.py`. it also runs in GitHub Actions on every push
and pull request.

## credits 🎀

**yumizzuko (me)** — also known as yamizzuko, yumi, yami and yamzz — project
lead: translation decisions, review and proof-reading of the English text
(wording, syntax and a smoother read), and choosing what stays Japanese.

**Buffy, the Codebuff AI agent** — everything else: the reverse engineering, all
of the code, the English text for the 602 ARM9 strings and 2,435 friend
comments, all 107 painted art files (generated by the build's painters, not by
hand), the build, the patch and this documentation, written with free tools
available online.

the build stands on other people's work — ndspy, Pillow, xdelta3, dsd and
Python are credited with their authors and licenses in
[`CREDITS.md`](CREDITS.md), together with the game's copyright notice and the
shared art from the Style Book - Cinnamoroll translation.

- *Style Book - Junior City* (スタイルブック ～ジュニアシティ～, Nintendo DS,
  Japan, 2006) © **NARUMIYA INTERNATIONAL CO., LTD. 2006** and **BANDAI
  2006**. all rights reserved. this is a non-commercial fan translation; the
  game belongs to its rights holders.
- translation, repainted art and tooling: **yumizzuko** and contributors.
- the pixel label font is drawn by the project's own code; no external font
  files are redistributed.

## licence 🎀

Fan translation, non-commercial, no ROM included. MIT for the translation work
and the scripts — see [LICENSE](LICENSE). the game itself is not covered by it.
full attributions and the copyright notice are in [`CREDITS.md`](CREDITS.md).

⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⣅⣀⢈⣩⣷⣶⣦⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⣀⠴⣒⣤⣀⡲⣶⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⢾⣿⣯⡿⠟⠋⠈⠻⡛⠋⠹⣗⡄⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⣠⠊⢔⢉⢙⣹⡿⠳⣙⡊⣓⣉⣒⡤⡀⠀⠀⠀⠀⠀⣰⡟⣡⠟⠁⠀⠀⠀⠀⠀⠈⠑⠢⡍⡧⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠐⡇⠀⠻⣿⠟⠁⠀⠀⠀⠉⠉⠻⣟⠋⠙⠓⢤⣠⡴⣶⡿⣛⣉⣁⠒⠢⣄⣀⠀⣀⣤⡶⢺⣷⠇⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠱⡀⢾⠁⠀⠀⠀⣀⡠⠤⠶⠒⣺⠿⣟⢠⣯⣃⣳⡾⠲⠷⣮⣥⣴⣮⣤⣤⣬⣿⣟⣻⡿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠈⠢⣷⣦⣤⣾⣿⣷⣶⡂⢉⡤⢊⣥⣿⡿⠿⠿⢿⣦⣤⣀⠈⠉⠉⠉⠉⠉⠀⠀⠀⠀⠀⢀⡤⢤⣄⡀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠉⠛⠛⠛⠋⡴⣻⣿⠏⠀⠀⠀⠘⢿⢯⠀⠳⣄⠀⠀⠀⠀⠀⠀⠀⢀⠔⠁⠀⢀⢽⣿⣦⡄⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⠎⣡⢁⡏⠀⠀⠀⠀⠀⠈⠫⣳⠄⢹⡆⠀⠀⠀⠀⣠⣴⣿⣿⣿⠞⠁⠈⢿⢿⡷⠀⠀
⠀⠀⣰⣾⣏⠩⡉⠰⣄⠀⠀⠀⠀⢠⢂⡴⢛⠎⠀⠀⠀⠀⠀⠀⠀⠀⠉⠷⣾⣿⡀⠀⢠⣾⣿⣿⡿⠟⠁⠀⠀⠀⣸⣾⠃⠀⢀
⠀⣰⡇⠈⠙⠤⣽⣧⣹⣷⣤⣀⣴⣡⡤⠔⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠓⠒⠛⠛⠋⠁⠀⠀⠀⣀⣴⣾⡿⠁⠀⠀⠘
⢰⣟⣹⡄⠀⠀⠀⠉⠛⠻⠿⠛⠋⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⡀⢀⡖⠁⢸⣿⠃⠀⠀⠀⠀
⢹⡇⠂⢡⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣰⡁⠀⠠⣬⣧⣀⡜⠁⠀⠀⠀⠀⠀
⠀⠱⡄⠀⠣⠀⣠⣤⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⣿⢶⠃⠙⠋⠉⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠈⠢⢀⣙⠿⣿⡿⢿⣷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠻⡾⡄⠀⠀⠀⣀⣀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠈⠑⠊⠁⢀⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠺⢷⣿⣿⡶⠤⢕⡄⠀⠀⠀
⠀⠀⠀⣠⠔⠂⢶⣶⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡸⠁⠀⠀⠀
⠀⣠⡎⠀⣀⣠⡾⠟⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠁⠀⠀⠀⠀
⠀⣿⠋⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⡁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
