# Licence notice

## The short version

**Hashmi Nastaleeq is free and open source.** You may, without asking anyone:

- **use** it on your website, in an app, a book, a poster, a video or on a
  signboard — commercial work included,
- **modify** it to suit your needs,
- **share and redistribute** it,
- **bundle** it with any product you sell.

The conditions are only these:

1. keep **`OFL.txt`** (the licence) with the font — that is also how the credit
   travels,
2. you may not **sell the font on its own** (selling a product that includes it
   is fine),
3. if you share a modified version, give it a new name so people are not
   confused. No **Reserved Font Name** has been declared, so the OFL does not
   technically require this — it is a recommendation, not a condition,
4. no warranty: the font is provided as it is.

## Files and what covers them

| Path | What it is | Licence |
|---|---|---|
| `fonts/HashmiNastaleeq-Regular.ttf`, `fonts/HashmiNastaleeq-Regular.woff2` | the font itself (regular) | **SIL Open Font License 1.1** (`OFL.txt`) |
| `fonts/HashmiNastaleeqKasheeda-Regular.ttf`, `fonts/HashmiNastaleeqKasheeda-Regular.woff2` | the font itself (Kasheeda style) | **SIL Open Font License 1.1** (`OFL.txt`) |
| `fonts/HashmiQalmiArabic-Regular.ttf`, `fonts/HashmiQalmiArabic-Regular.woff2` | the font itself (Arabic / Qur’anic) | **SIL Open Font License 1.1** (`OFL.txt`) |
| `fonts/HashmiGrotesk-Regular.ttf`, `fonts/HashmiGrotesk-Regular.woff2` | the font itself (Latin neo-grotesque) | **SIL Open Font License 1.1** (`OFL.txt`) |
| `tools/` | the font-authoring pipeline (Python) | **MIT** (`LICENSE`) |
| `tester/` | the React preview app | **MIT** (`LICENSE`) |
| `analysis/` | generated proof sheets | same as the code that made them |
| `analysis/`, `REFERENCE-FONTS.md` | the measurements taken against the reference faces | same as the code that made them |

The four reference faces those measurements were taken against — *Jameel Noori
Nastaleeq*, *Jameel Noori Nastaleeq Kasheeda*, *Al Qalam Quran Majeed Web* and
the uploaded Helvetica package — **are not distributed with this repository**.
They belong to their own authors, were removed on 2026-12-20, and appear here by
name only, for identification and comparison. `REFERENCE-FONTS.md` lists them
with their sha256 and explains how to supply one locally if you want to re-run a
measurement. No outline, table or glyph name from any of them is present in the
Hashmi fonts.

The font carries the same licence inside its `name` table (IDs 13 and 14), and
`fsType` is 0 = *installable embedding*, so it may be installed and embedded in
documents and apps without restriction.

## Provenance — how the font was made

The letterforms were **re-drawn** from the design of *Jameel Noori Nastaleeq*
(that face’s own metadata says: “This Font Is Free Of Charge For Urdu Lovers”).
No outline data was carried over: the outlines here are fitted by this project’s
own engine — 8,725,863 points on its own sampling grid versus 3,358,893 in the
reference — with its own glyph names, its own tables and no hinting. The
measured match is 99.3% letter overlap and 99.4% word overlap — see
`analysis/similarity.png`.

The **Kasheeda** style (`fonts/HashmiNastaleeqKasheeda-Regular.ttf`, 19,671
glyphs, v1.003) was made by exactly the same procedure from
*Jameel Noori Nastaleeq Kasheeda*: 19,657 glyphs re-authored by the engine,
107,929 glyph references re-pointed at the new glyphs, new `glyf`/`loca`/`hmtx`
and name tables. Measured against its own reference: 100% character coverage,
100% identical advances on the sample lines, 99.3% letter and 99.4% whole-word
ink overlap — see `analysis/kasheeda_similarity.png` and
`analysis/kasheeda_diff.png`.

The **Arabic** font (`fonts/HashmiQalmiArabic-Regular.ttf`, 2,188 glyphs, 618
mapped characters, v1.000) was made the same way from *Al Qalam Quran Majeed
Web*: 1,981 glyphs re-drawn by the engine (264,938 reference points fitting
668,320 of our own), 18,939 glyph references re-pointed, new `glyf`/`loca`/
`hmtx` and name tables. Measured against its reference: 100% character
coverage, 100% identical advances, 99.1% letter and 99.6% whole-word ink
overlap — see `analysis/qalmi_similarity.png` and `analysis/qalmi_diff.png`.

The **Latin** font (`fonts/HashmiGrotesk-Regular.ttf`, 115 glyphs, 173 mapped
characters, 1000 units per em, v1.000) was made the same way from the
neo-grotesque reference supplied as `helvetica-sans-serif-font.zip`: every
outline re-drawn by the engine (4,903 reference points fitting 16,905 of our
own), new glyph names, fresh `hmtx`/`name`/`OS/2`/`head`, `kern` kept. Measured
against its reference: 100% character coverage, 100% identical advances on the
sample lines, 99.4% letter and 99.3% whole-line ink overlap, 99.42% at 300 px
per em — see `analysis/grotesk_similarity.png` and `analysis/grotesk_diff.png`.

The Latin face is **not called Helvetica**, is not affiliated with that
trademark's owner, and the commercial face's own licence is not used or relied
on: what ships here is an independent re-drawing under the OFL. The reference
file is used only to measure; it is not part of what this project distributes.

### Verified, not just stated

`tools/provenance.py` reads each pair of files (reference and ours) and prints
the numbers behind the paragraphs above:

- **0 of 345** drawn outlines byte-identical (Kasheeda **0 of 345**, Qalmi
  Arabic **0 of 475**, Grotesk **0 of 167** — the only exact matches are blank
  glyphs such as space, ZWJ and the bidi marks, which have no outline),
- **0** glyph names shared with any reference,
- the reference hinting tables (`cvt `, `fpgm`, `prep`) are absent; our files
  carry 14 tables where the references carry 17–19,
- advance widths are equal on purpose (352/352 and 618/618), which is why
  line-breaking matches,
- outline points grow from 3.36 M to 8.73 M (Nastaleeq), 3.04 M to 8.03 M
  (Kasheeda), 265 k to 668 k (Qalmi Arabic) and 4,903 to 16,905 (Grotesk).

The same numbers are published at `docs/proof.html` on the project site, with
copy-paste commands so anyone can re-run the check.

## The one honest caveat

The OFL grant above is given by the authors **of this file** — the outlines,
tables and code produced here — and it does not, and cannot, grant anybody
rights over the *earlier design* the letterforms follow.

Because this is a very close redrawing rather than an independent
interpretation, if you plan to **redistribute the font commercially at scale**
and need a contractual guarantee (indemnity) rather than a free-of-charge
licence, do one of these:

- read the reference face’s own terms yourself, or
- commission an independent Nastaleeq design (a different hand, not a trace), or
- ask a lawyer in your jurisdiction.

Font *designs* and font *files* are treated differently in most jurisdictions
(a design is generally not copyrightable; the font software is), which is why
faces such as Alvi and Jameel Noori can look alike and still coexist. Nothing
here is legal advice.

## Credits

- **Typeface design, project and direction:** **Syed Sakhir Hashmi** — the font
  is named after him, and he is the copyright holder of this font software
  (see `OFL.txt`).
- **Outlines, engine and tooling:** drawn by the Hashmi outline engine in
  `tools/` — this repository.
- **Comparison references:** *Jameel Noori Nastaleeq*, *Jameel Noori Nastaleeq
  Kasheeda*, *Al Qalam Quran Majeed* and the neo-grotesque face supplied for the
  Latin build, credited to their own authors; used here only for measurement and
  side-by-side comparison.

If you use, embed or redistribute this font, please keep the credit line
“Hashmi Nastaleeq by Syed Sakhir Hashmi” with it.

## Thanks

To the Urdu type community, and to the calligraphers whose tradition every
Nastaleeq face, including this one, stands on.
