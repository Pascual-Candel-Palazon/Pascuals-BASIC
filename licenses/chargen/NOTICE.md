# Character generator (`bin/chargen.bin`)

`bin/chargen.bin` is **not** covered by this repository's MIT license, and
this project grants no license over it. It is the one file in the
repository that is not written from scratch: it is derived on purpose from
the original Commodore 64 character ROM, so that programs keep their exact
look (PETSCII graphics, line drawing, cards, etc.).

## What it is

- 4096 bytes: two sets of 256 characters, 2048 bytes each, in screen code
  order, 8 bytes per character, bit 7 = leftmost pixel.
- Source: the Commodore 64 character ROM, part 901225-01 (1982),
  sha256 `fd0d53b8480e86163ac98998976c72cc58d5dd8eb824ed7b829774e74213b420`.
- Changes made in this project:
  - Redrawn: uppercase A E F G J K Q R S W, digits 1 to 7 and 9,
    lowercase b d l.
  - The redrawn uppercase letters and digits are also used in set 2, so
    both modes show the same shapes (as in the original ROM, where they
    are shared).
  - Reverse halves (codes 128 to 255 of each set) regenerated as the
    bitwise NOT of codes 0 to 127. This also drops a quirk of the
    original ROM at code 128.
  - 3902 of 4096 bytes (95.3%) remain identical to 901225-01.
- Resulting file: sha256
  `9ba95bacc31b839f763b8c4085c75a2f83ce65caef177c0d83ce8a9c6d3f2390`
  (checked by `tests/test_chargen.py`).

## Basis for including it

- **United States.** 37 CFR 202.1(e) lists "typeface as typeface" among
  the material not subject to copyright. What the Copyright Office does
  register is font *software* with original authorship (outline font
  programs). This file is a table of 8x8 bitmaps, not a program.
- **Spain and the EU.** A typeface can be protected as an industrial
  design (Ley 20/2003, de 7 de julio, de Protección Jurídica del Diseño
  Industrial; Community design). That protection lasts at most 25 years
  from filing (3 years for an unregistered Community design). For a 1982
  design, any such right has expired.
- **Open point.** Whether a typeface can also be protected as a work
  under Spanish copyright law (Real Decreto Legislativo 1/1996, Ley de
  Propiedad Intelectual) is debated, and this note does not settle it. An
  8x8 grid leaves little room for original expression, above all for the
  graphic characters, whose shapes are set by their function (lines at a
  given row or column, blocks, fill patterns).
- No trademark is used: the ROMs do not show any Commodore name or logo.

This note explains why the file is included. It is not legal advice. If
you hold rights over this material and object to its inclusion, please
open an issue.

## History

Until December 2026 this file was the PXL font by Retrofan from MEGA65
Open ROMs, under LGPL-3.0-or-later. It was replaced because its letters
and some graphics differ from the original, and that changed how
programs look.
