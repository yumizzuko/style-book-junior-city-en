# Text inventory — what has to be translated

Survey of the whole ROM: every ARM9 string, every screen image, every stamp
palette, and the 13 message banks. Produced by `tools/scan_text.py`,
`tools/nitro2d.py` and `tools/prep_view.py`; the per-family transcriptions live
in `sections/`.

## Summary

| where the text lives | how much | status | file |
|---|---|---|---|
| ARM9 `.data` strings (menus, messages, formats, item names) | **346 strings / 2,536 chars**, 294 pointer-referenced | transcribed, ready to translate | `arm9_strings.csv` |
| Friend / diary canned messages | **65 messages** in 13 CSVs, 2,109 chars | transcribed | `comments/messages.csv` |
| Text painted into background screens | **105 images** | transcribed with English suggestions | `../images_to_translate/README.md` |
| Text baked into stamp palettes and sprite tilesets | **4 palettes + 8 tile atlases** | listed | `../images_for_agent/NOTES.md` |
| Already English (logos, brand art, Latin keyboards, kaomoji) | — | nothing to do | — |

## 1. ARM9 strings — `arm9_strings.csv`

One row per Shift-JIS string found by scanning ARM9 for valid SJIS runs that end
in a terminator: `offset`, `va`, `section`, `bytes`, `chars`, `refs` (how many
references the ARM9 code makes to it), `text`.

* **346 strings live in `.data`** (`0x0207C940`–`0x02094C20`, file offsets
  `0x7C940`–`0x94C20`) and they are the real text: 2,536 characters.
* 294 of them are pointer-referenced; the other 52 are names and fixed-slot
  values reached through tables, plus `−−−−−−−−` placeholders that must be
  filled in when the translation is inserted.
* The other ~2,600 hits in the CSV are `.text` (code) decoded as Shift-JIS. They
  are noise — ignore any row whose `section` is `.text`.

What is in there: every menu label, the error and anti-piracy messages, date
format strings (`%4d年%2d月%2d日(%s)` → `%4d/%2d/%2d (%s)`), item and clothing
descriptions (`ジェイムミントをデザインしたジャケットです`), and fixed profile
slots such as `いつもゲンキにあそぶこととバナナがダイスキ！`.

These are **variable-width strings**, so the English may be any length that fits
the message window; no repacking of the font is needed for this class. Strings
are Shift-JIS, so anything outside ASCII (accents, curly quotes) has to be
avoided or mapped into the game's font.

## 2. Comment banks — `comments/`

See `comments/README.md` for the format, the `片` page marker and the
`○ニックネーム○` tokens.

## 3. Painted screens — `../images_to_translate/`

105 PNGs at native resolution, grouped into 8 families, each with its purpose
and a suggested English line. All are flat art: white letters with a dark-blue
outline on an illustrated background, or dark-blue labels on blue/white pills.
Start with `01_help/` (51 images) — the tutorial pages carry the densest text.

`10_keyboards/` is a special case: trivial to repaint, useless until the kana
input driver is replaced with an A-Z one. It is code-blocked, not art-blocked.

## 4. Tile-level text — `../images_for_agent/`

* `emoji01/02/05/10` — stamp palettes whose captions are 8x8 kana tiles
  (school subjects, kanji numerals, unit names).
* `sprites/` — 8 tile atlases (`commu_i`, `shop_i`, `diary_i2`, `portal_i`,
  `sche_i`, `prof_i`, `menu_icon`, `t_i_01`) that draw UI text and the
  スタイルブック wordmark from tiles.

## Method and coverage

* 182 screens exported (23 of them are 256x256 backgrounds reused with
  different palettes; `help025b` is 256x1152, `helpmenu` 256x800, `prof_05`
  256x1136).
* 325 tile atlases and 326 palettes exported; 143 animation sequences.
* Every screen was inspected at 3x, in full, and transcribed into
  `sections/*.md` (232 table rows, 73 of which are "no Japanese here" so the
  coverage is provable).
* Spot-check of the transcription against a rendered screen: `help015a`
  (にっきって何？ / 今日あった / できごとや / 思ったことを / 書きとめて /
  おこう) matches the export pixel for pixel.

## What is not covered / open questions

* Numerals inside date and counter labels are drawn at runtime, so only the
  unit characters (年 月 日 時 分) are baked into the art.
* `help002a`'s card labels are 8 px glyphs; one of them may read ポップレベル
  rather than ボップレベル. Verify against the raw NCGR before painting.
* `prof_02` reads as three actions (とうろく / しゅうりょう / へんこう); it may
  be one two-line button. Confirm on hardware.
* Names of the twelve monthly diary spreads are file-table order, not printed
  month names.
