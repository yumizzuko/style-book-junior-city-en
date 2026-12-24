# Patching the ROM (step by step)

You need two things: the Japanese retail ROM you own, and a patcher — Delta
Patcher (the easy, graphical way) or `xdelta3` (the command line). You do
**not** need to rebuild anything or install Python to play the translation.

## 1. Check your ROM

| property | must be |
|---|---|
| file name | `Style Book - Junior City (Japan).nds` |
| size | `8,388,608` bytes |
| format | **decrypted** |
| sha1 | `96bd9e1e0c147a78b3bc049e48b5248841daee1d` |
| internal title | `STYLEBOOK-NR` |
| game code | `ABIJ` |
| maker code | `B2` |

First, extract the `.nds` file from any `.zip` or `.7z` archive. The patch
only works on the plain `.nds` file.

Check the SHA-1 hash:

- Windows Command Prompt:
  ```bat
  certutil -hashfile "Style Book - Junior City (Japan).nds" SHA1
  ```
- Windows PowerShell:
  ```powershell
  Get-FileHash -Algorithm SHA1 "Style Book - Junior City (Japan).nds"
  ```
- macOS or Linux:
  ```bash
  sha1sum "Style Book - Junior City (Japan).nds"
  ```

The hash must be `96bd9e1e0c147a78b3bc049e48b5248841daee1d`. Any other hash
means a trimmed, bad, re-encrypted or different dump, and the patch will
refuse to apply. Do not patch a ROM that fails this check.

Keep the retail ROM somewhere safe. The patch writes a **new** file and never
needs to change the original.

## 2. Apply it without the command line (recommended)

**Delta Patcher** is a free, open-source GUI with xdelta3 built in. It runs on
Windows, macOS and Linux.

1. Download it from
   <https://github.com/marco-calautti/DeltaPatcher/releases> and unzip it.
2. Run `DeltaPatcher.exe`. It opens in **apply** mode.
3. **Original file:** your Japanese
   `Style Book - Junior City (Japan).nds`.
4. **XDelta patch:** `stylebook_junior_city_en.xdelta`.
5. **Output file:** choose a new name such as
   `Style Book - Junior City (English demo).nds`.
6. Click **Apply patch** and wait a few seconds.

Use **Delta Patcher 3.1.5 or newer**. This patch is LZMA-compressed inside the
xdelta format, and older 3.0.x builds cannot read it. Leave checksum checking
on (the default). If you see a checksum or "source file" error, the ROM is not
the one listed above.

Two things that trip people up: extract the ROM from its archive first, and
keep the patch's `.xdelta` extension because Delta Patcher's file picker only
offers `.xdelta` files.

On **Android**, [UniPatcher](https://f-droid.org/en/packages/org.emunix.unipatcher/)
applies xdelta patches on the phone. On **macOS**,
[MultiPatch](https://projects.sappharad.com/multipatch) also works.

## 3. Or use the command line

Download xdelta3 for your OS from
<https://github.com/jmacd/xdelta-gpl/releases> and put the executable somewhere
on your PATH. On Windows the file is `xdelta3-3.1.0-x86_64.exe`; you can rename
it to `xdelta3.exe`.

From the folder that holds both files:

```bash
xdelta3 -d -s "Style Book - Junior City (Japan).nds" stylebook_junior_city_en.xdelta "Style Book - Junior City (English demo).nds"
```

`-d` means decode (apply the patch), `-s` gives the clean ROM it patches from,
and the last argument is the new output file.

## 4. Check the result

The patched file must be:

| property | must be |
|---|---|
| size | `8,388,608` bytes |
| sha1 | `97affa2146b783aec0caa1add729daba95001869` |

Run the same hash command from step 1 on the new output file. If both the size
and hash match, the patch applied cleanly and the file is complete.

The patched ROM keeps the same internal title as the retail game
(`STYLEBOOK-NR`); the English title is in the logo and file name. Use a clear
output name so you pick the right file in your emulator or flashcart menu.

## 5. Play it

Open the patched `.nds` in melonDS (or another DS emulator), or copy it to a
DS flashcart. melonDS writes its save file next to the ROM.

## If it fails

- **`xdelta3: target window checksum mismatch: XD3_INVALID_INPUT`** or
  **Delta Patcher says the source is wrong** — the ROM you supplied is not the
  one the patch was built from. Re-check the size and SHA-1 above. Do not try
  to force it.
- **Delta Patcher cannot read the patch** — update to Delta Patcher 3.1.5 or
  newer. This patch uses LZMA compression.
- **The patch applies, but the game is still Japanese** — you are probably
  booting the original Japanese ROM. Boot the new output file instead.
- **The patch runs but gives an error about the source file** — make sure you
  extracted the ROM from its `.zip` first, and that you are patching the
  untouched retail ROM, not an already patched file.
- **Flips cannot open the patch** — Flips only handles IPS and BPS patches.
  Use Delta Patcher, UniPatcher, MultiPatch or xdelta3.
- **White screen or the game does not start** — check the output size and
  SHA-1 again, use the latest melonDS, and make sure the ROM is untrimmed.
  Patching again will not fix a bad source dump or an emulator problem.

## What the translation changes

The patch applies all of the text and art changes in one go: 602 ARM9 strings,
2,435 friend-comment messages, and 107 repainted art files. The help index and
50 help pages are still Japanese in this release. The full status is in
[README.md](README.md) and the technical notes are in [NOTES.md](NOTES.md).
