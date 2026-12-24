# Credits

## Project

**yumizzuko** — project lead (also known as yamizzuko, yumi, yami and yamzz).

* **Project direction and translation decisions**: choosing how names, places,
  menu labels and in-game terms should read in English.
* **Review and proof-reading**: going over the English, adjusting wording,
  fixing syntax and smoothing lines that read stiffly before they went into the
  build.
* **Scope and releases**: deciding what stays Japanese (the logo, the audio,
  map symbols) and what gets translated, and publishing the patch.

**Buffy (the Codebuff AI agent)** — everything else.

* Reverse engineering the ROM: the ARM9 string slots, the 13 comment banks, the
  Nitro-2D tile/sprite formats, the font limits and the menu screens.
* All of the code: the build and checks (`tools/build_demo.py`), the art pass
  and painters (`tools/art_pass.py`, `tools/artlib/`), the comment exporter,
  the ROM checker and the patch packaging.
* Writing the English text: the 602 ARM9 strings and the 2,435 friend-comment
  messages, translated from the model's own Japanese knowledge with no machine
  translation service, no existing fan translation and no online dictionary,
  and fitted into the game's fixed byte and pixel limits.
* Painting all 107 English art files with the build's own RGB painters and the
  project's pixel font, with no hand-painted pages in this project.
* Building, validating and packaging the translation, and writing this
  documentation.

This was done with free software freely available online — ndspy, Pillow,
xdelta3, dsd and Python; they are credited below. The shared Nitro-2D helpers,
the pixel font and some translated art come from the Style Book - Cinnamoroll
English translation project.

## Tools and libraries

This translation was produced with, and would not exist without, the following
software. Each entry is credited to its author(s) and license.

| Tool | Author / project | License | Used for |
|---|---|---|---|
| [ndspy](https://github.com/RoadrunnerWMC/ndspy) 4.2.0 | RoadrunnerWMC and contributors | MIT | Reading the ROM and rebuilding its filesystem (file table, FAT, arm9/arm7, banner) |
| [Pillow](https://python-pillow.org) 13.0.0 (PIL) | Jeffrey A. Clark, Alex Clark and the Pillow contributors | HPND | Loading and saving painted images, indexed-colour and palette handling |
| [xdelta3](https://github.com/jmacd/xdelta-gpl) 3.2.2 | Joshua MacDonald | GPL-2.0 | The released patch format (`stylebook_junior_city_en.xdelta`); the binary is not distributed |
| [dsd](https://github.com/AetiasHax/dsd) | Aetias and contributors | MIT | Unpacking the clean ROM (`extracted/`) and rebuilding it after patching |
| [Python](https://www.python.org) 3.12 | Python Software Foundation | PSF-2.0 | Runtime for the build and all helper scripts |

The code in `tools/` was written for this project. The low-level format readers
(`tools/nitro2d.py`), the tile/sprite painters (`tools/artlib/patch_art.py`,
`tools/artlib/paint.py`) and the 5x7 pixel font (`tools/artlib/pixelfont.py`)
are original work released under the MIT license in [`LICENSE`](LICENSE).

## Shared art from the Cinnamoroll translation

37 files whose retail art is byte-identical in both Style Book games are reused
from the **Style Book - Cinnamoroll English translation** project, together
with one title-prompt graphic whose differences are only in tiles that project
repainted. They are stored in `extracted_text/from_cinnamoroll/` with a
manifest (`readme.txt`). The Junior City palettes are kept, so each game keeps
its own shading. The remaining Cinnamoroll art is not reused because the
original files differ.

## Game and trademarks

*Style Book - Junior City* (スタイルブック ～ジュニアシティ～, Nintendo DS,
Japan, 2006) and all of its characters, artwork, music and text are
© **NARUMIYA INTERNATIONAL CO., LTD. 2006** and **© BANDAI 2006**. All rights
reserved. Bandai is now Bandai Namco Games.

The character names, Narumiya International, Bandai and the related marks are
trademarks of their respective owners. Nintendo DS is a trademark of Nintendo.

This is a non-commercial fan translation. It contains no game data and no ROM:
the repository ships only original tooling, original English text, artwork
repainted for this project, and a patch that must be applied to a copy of the
game you legally own.

## Thanks

* RoadrunnerWMC, for ndspy and for documenting the DS ROM format so clearly.
* Aetias, for dsd, which made the ARM9 analysis and ROM rebuild tractable.
* Joshua MacDonald, for xdelta3 and the xdelta patch format.
* The Style Book - Cinnamoroll translation project, for the shared Nitro-2D
  helpers, pixel font and reusable translated art.
