# Font findings — does the renderer have half-width ASCII?

**Verdict: yes.** The game ships a 14x14, 1bpp proportional-ish font with a
complete half-width ASCII set at the front of the glyph table, and the string
draw routine explicitly treats every byte 0x20–0x7E as half-width: it maps the
byte straight to glyph `byte - 0x20` and advances the pen by **7 px** instead of
the 14 px a full-width character takes. English can be written as plain ASCII
Shift-JIS text — no font repack, no glyph injection.

## Evidence 1 — the font file, `extracted/files/1414.bin`

129,088 bytes, and it parses exactly:

```
0x00  u16  cell width   0x0E (14)
0x02  u16  cell height  0x0E (14)
0x04  u16  bpp          1
0x06  u16  pad          0
0x08  glyph 0 … glyph 4609, 28 bytes each
      (14 rows x one little-endian u16, bit 15 = leftmost pixel)
```

`(129088 - 8) / 28 = 4610` glyphs, no leftover bytes — so this is the whole
glyph array, not a partial one. Rendering the first 96 glyphs as a contact
sheet shows the order:

```
"  #  $  %  &  '  (  )  *  +  ,  -  .  /  0  1  2  3 …
4  5  6  7  8  9  :  ;  <  =  >  ?  @  A  B  C  D  E …
…

A B C D E F G H I J K L M N O P Q R S T U V W X Y Z [ ¥ ] ^ _ ` a
b c d e f g h i j k l m n o p q r s t u v w x y z { | } ~ ‾
```

so **glyph index = ASCII code - 0x20** for the whole 0x20–0x7E range. All 95
codes have ink except 0x20 (space, blank by design). `a` at 0x41, `g` at 0x47,
`?` at 0x1F, `,` at 0x0C, `.` at 0x0E, `'` at 0x07, `-` at 0x0D, `:` at 0x1A
were each checked by eye from the bitmap.

Regenerate with `python tools/inspect_font.py` (add `--glyph 0x21`,
`--string 休日` or `--sheet out.png --start 0 --count 96`).

## Evidence 2 — the draw routine at `0x02009A3C`

```asm
func_02009a3c:            ; r0 = font struct, r1 = dest, r2 = string, r3 = width limit
    ldrb r0, [r10, #0x3]  ; flags
    ...
    ldrsb r3, [r2, #0x0]          ; next character
    cmp   r3, #0x20
    blt   .not_ascii
    cmp   r3, #0x7e
    ble   .ascii                  ; <-- 0x20..0x7E is ASCII, handled below
.not_ascii:
    cmp   r3, #0xfe
    bne   .double_byte

.ascii:
    ldrb  r1, [r10, #0x1]         ; advance for a full-width glyph (14)
    and   r4, r3, #0xff
    mov   r8, r1, lsr #0x1        ; ASCII advance = 14 >> 1 = 7 px
    ...

.L_02009b24:                      ; glyph lookup for ASCII
    ldrb  r0, [r10, #0x2]         ; glyph height  = 14
    ldrsh r1, [r10, #0x4]         ; bytes / row   = 2
    and   r2, r3, #0xff
    sub   r2, r2, #0x20           ; <-- INDEX = CODE - 0x20
    mul   r1, r0, r1              ; 14 * 2 = 28 bytes per glyph
    ldr   r3, [r10, #0x10]        ; bitmap base
    mla   r4, r2, r1, r3          ; glyph address
    mov   r8, r5, lsr #0x1        ; advance again: 7
```

and the double-byte path in the same function:

```asm
.L_02009bfc:                      ; lead / trail -> index
    cmp   r3, #0x40
    blo   …
    cmp   r3, #0x7f
    sublo r0, r3, #0x40           ; trail 0x40..0x7E
    …
    cmp   r3, #0x80
    cmp   r3, #0xfd
    sublo r0, r3, #0x41           ; trail 0x80..0xFD
.L_02009c28:
    cmp   r1, #0x80
    bls   …
    cmp   r1, #0x98
    subls r1, r1, #0x81           ; row = lead - 0x81
    …
    mov   r0, #0xbc
    mla   r0, r1, r0, r3          ; row * 188 + col
    add   r0, r0, #0xe0           ; + 224
```

so `index = 0xE0 + (lead - 0x81) * 188 + col`, `col = trail - 0x40` for
0x40–0x7E and `trail - 0x41` for 0x80–0xFD. Checked against the bitmap:

| char | Shift-JIS | index | renders |
|---|---|---|---|
| 休 | 8B 78 | 0x0870 | 休 |
| 日 | 93 FA | 0x0ED1 | 日 |
| あ | 82 A0 | 0x01FB | あ |
| Ａ | 82 60 | 0x01BC | Ａ |

The same three branches appear in the measure routine `func_02009D60`
(0x02009D60) and the advance/wrap routine `func_02009DE0` (0x02009DE0), so
width calculation and drawing agree — the text box is measured with ASCII at
half width, which is exactly what you want.

## Geometry

| | |
|---|---|
| cell | 14 x 14 px, 1 bpp |
| full-width advance | 14 px |
| **ASCII advance** | **7 px** (fixed; the glyph art is right-aligned inside the cell, ink is 5–7 px wide) |
| ASCII cap height | y2 … y11 (~10 px), descenders to y13 |
| chars per 256 px line | 36 (vs 18 full-width) |

So one English line carries about twice as many characters as the Japanese
line it replaces — English will be *narrower*, not wider. Wrapping is done by
`func_02009DE0` against the struct's width field, so long strings wrap inside
the box rather than being hard-clipped at 256 px.

## Font struct fields used (for later hooks)

`r0` on entry to `0x02009A3C`:

| offset | value | meaning |
|---|---|---|
| +0x0 | 14 | cell width in px |
| +0x1 | 14 | full-width advance; ASCII uses `>> 1` = 7 |
| +0x2 | 14 | cell height (rows per glyph) |
| +0x3 | flags | 0 normally; `!= 0` shifts one row |
| +0x4 | 2 | bytes per glyph row (`width * bpp / 8`, rounded) |
| +0xA | 0/… | optional offset, non-zero takes a slow path |
| +0xC | ptr | offset table (used only when +0xA != 0) |
| +0x10 | ptr | glyph bitmap base — this is `1414.bin + 8` once loaded |

## Practical rules for the translation

1. Write English as **plain ASCII** in the existing Shift-JIS strings. Do not
   use full-width Latin (ＡＢＣ) unless you want the double-width look.
2. **Nothing above 0x7E exists in ASCII form.** No `é`, no `’`, `“ ”`, `–`,
   `…` — those either become `?` or hit the wrong full-width glyph. Use
   `'`, `"`, `-`, `...`.
3. **Limits enforced by `tools/build_demo.py`:** every ARM9 text line must be
   **256 px wide or less** (36 ASCII characters; a fullwidth symbol counts as
   14 px), and every comment note line must be **140 px wide or less**
   (20 ASCII characters, or 10 fullwidth glyphs).  The engine can wrap longer
   lines, but the build rejects them.  Keep strings close to the original for
   layout sanity, and keep each ARM9 string within its byte budget.
4. Glyph height is 14 px with ~10 px cap height, i.e. English letters sit in
   the top two thirds of the line box. That is normal for this font; nothing to
   fix, but expect a slightly "high" look compared with the kana.

## Not established / caveats

* The exact loader that fills the struct from the 8-byte header was not
  pinpointed. `/1414.bin` is opened by name at `0x02011CEC`
  (string at `0x0208ED34`, `.data`), but the parser it then calls
  (`0x02011418`) checks a `'BLYS'` magic and copies 0x124-byte records — that is
  a different structure, so the font struct is filled somewhere else. The
  field meanings above come from the draw routine itself (stride
  `[+2] * [+4] = 14 * 2 = 28`, which matches the file exactly).
* Vertical limit is untested: the wrap routine stops on the buffer end, so an
  over-long English string wraps into lines the box may not show.
  `tools/build_demo.py` enforces **5 lines maximum** for each comment note,
  but does **not** enforce a line-count limit for ARM9 strings.  Keep ARM9
  text to the number of lines the Japanese used as a layout guideline.
* The three sorted Shift-JIS tables in `.rodata` (`0x740D6` 139 entries —
  full-width ０-９, Ａ-Ｚ, ａ-ｚ …, `0x741F0` 81, `0x742B6` 12) look like
  character-validation tables for the name/input screens, not a font map. If a
  screen rejects ASCII on input, those are the tables to look at.
* `0xFD`/`0xFE` single bytes are special-cased (0xFE is an ellipsis, index 0x24;
  0xFD takes a table lookup at `0x020819C8` / `0x0207CD38`). Best avoided in
  translated text.
