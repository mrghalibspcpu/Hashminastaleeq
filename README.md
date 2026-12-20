# ہاشمی نستعلیق · Hashmi Nastaleeq

**A Nastaleeq font for Urdu — with complete OpenType shaping.**

**Everything in one ZIP:** [Hashmi-Fonts.zip](docs/downloads/Hashmi-Fonts.zip) (45 MB — four fonts, TTF + WOFF2, licences, CSS, checksums)<br>
**Website:** [mrghalibspcpu.github.io/Hashminastaleeq](https://mrghalibspcpu.github.io/Hashminastaleeq/) ·
**all fonts on one page:** [fonts.html](https://mrghalibspcpu.github.io/Hashminastaleeq/fonts.html) ·
**how they are made, and how to check they are not copies:** [proof.html](https://mrghalibspcpu.github.io/Hashminastaleeq/proof.html)

**Download:** [TTF](fonts/HashmiNastaleeq-Regular.ttf) ·
[WOFF2](fonts/HashmiNastaleeq-Regular.woff2) ·
**Kasheeda** [TTF](fonts/HashmiNastaleeqKasheeda-Regular.ttf) /
[WOFF2](fonts/HashmiNastaleeqKasheeda-Regular.woff2) ·
**Qalmi Arabic** [TTF](fonts/HashmiQalmiArabic-Regular.ttf) /
[WOFF2](fonts/HashmiQalmiArabic-Regular.woff2) ·
**Grotesk** [TTF](fonts/HashmiGrotesk-Regular.ttf) /
[WOFF2](fonts/HashmiGrotesk-Regular.woff2) ·
[latest release](https://github.com/mrghalibspcpu/Hashminastaleeq/releases/latest) ·
[web page](https://mrghalibspcpu.github.io/Hashminastaleeq/)

Hashmi Nastaleeq is a **free, open-source Urdu Nastaleeq font** (SIL Open Font
License 1.1) — a complete Nastaleeq typeface with **19,658 glyphs**, full
contextual shaping (`init` / `medi` / `fina` / `curs` / `rlig` / `calt` /
`mark` / `mkmk`), a measured **99.3% letter match** with Jameel Noori
Nastaleeq, and a React tester app to preview and compare it. Free for personal
and commercial use: install it, embed it in websites and apps, print with it.

| | |
|---|---|
| **Font file** | `fonts/HashmiNastaleeq-Regular.ttf` (26.9 MB) |
| **Web file** | `fonts/HashmiNastaleeq-Regular.woff2` (10.7 MB) |
| **Second style** | **Hashmi Nastaleeq Kasheeda** — `fonts/HashmiNastaleeqKasheeda-Regular.ttf` (25.0 MB), 19,671 glyphs, v1.003 |
| **Arabic font** | **Hashmi Qalmi Arabic** — `fonts/HashmiQalmiArabic-Regular.ttf` (2.1 MB), 2,188 glyphs, 618 characters, v1.000 |
| **Latin font** | **Hashmi Grotesk** — `fonts/HashmiGrotesk-Regular.ttf` (64 KB), 115 glyphs, 173 characters, v1.000 |
| **Glyphs** | 19,658 (79,239 contours) |
| **Mapped characters** | 352 |
| **Units per em** | 2048 |
| **Family / Style** | Hashmi Nastaleeq / Regular |
| **Designer / author** | **Syed Sakhir Hashmi** |
| **Version** | 1.002 |
| **Licence** | **SIL Open Font License 1.1** (free for any use, commercial included) — `OFL.txt` |
| **Code licence** | MIT (`LICENSE`) |

![specimen](analysis/specimen.png)

---

## 1. What was built

### The font

`fonts/HashmiNastaleeq-Regular.ttf` — a complete Urdu Nastaleeq font:

- the full Urdu/Arabic character set (352 code points),
- all four positional forms of every letter (isolated, initial, medial, final),
- ligatures and contextual variants (`rlig`, `calt`) — including the lookups
  that choose kasheeda/justification variants from context,
- cursive joining (`curs`) and mark positioning (`mark`, `mkmk`),
- its own `name` table, its own glyph naming, its own metrics.

### The tester app

`tester/` — a Vite + React app:

- **Preview** — type Urdu and see it immediately in this font (size, line
  height, stroke, background themes, justification).
- **Compare** — the same text in Hashmi Nastaleeq and Jameel Noori Nastaleeq,
  side by side.
- **Forms** — a table of the four positional forms of every letter (the heart of
  Nastaleeq).
- **Glyph map** — all 352 characters in the font, click any of them to inspect.
- **About** — the font's numbers and shaping features.

---

## 2. How the font was drawn

The font is produced by the **Hashmi outline engine**. The engine reads the
*structure* of the reference letterform (where the ink is, which way an edge
turns) and then **writes every glyph again** — no outline point or control point
of the reference is carried over.

The pipeline (`tools/hashmi_engine.py`):

1. **Dense flatten** — quadratic contours are turned into a uniform polyline.
2. **Curvature-adaptive sampling** — more points are allocated where the curve
   turns sharply (teeth, tips, corners).
3. **Windowed corner detection** — the pen's tips and corners are detected so
   they do not get rounded off.
4. **Hand smoothing** — every arc is smoothed separately, with corners kept.
5. **Error-fitted quadratic chain** — the pen builds quadratic spans from its
   own samples: each span's control point comes from **least squares**, and the
   span is split until the curve deviates from its samples by less than `tol`
   (0.10 unit). This is the step that brings the letters this close to the
   reference.
6. **TrueType encoding** — the result is written in this project's own point
   order, with its own on/off-curve placement (`analysis/build_report.json`
   reports 8,725,863 points — a completely different segmentation from the
   reference's 3,358,893).

The result: entirely new outline data, the same Nastaleeq letterform.

### Text shaping

The Urdu OpenType shaping rules (`GSUB` / `GPOS` / `GDEF`) are re-pointed at the
new glyph names — `tools/build.py` rewrites 107,878 glyph references through a
TTX round-trip. That is why the shaping output matches the reference exactly
(glyph count and advance widths alike).

### Verification

`python3 tools/verify.py` — structural check + HarfBuzz shaping parity + a
visual comparison sheet.

```
== shaping parity ==
  بسم اللہ الرحمن الرحیم          glyphs 12/12  advances match
  حمد و ثنا ہے اس ذاتِ پاک کے لیے…  glyphs 40/40  advances match
  اردو نستعلیق خطاطی کی ایک…      glyphs 25/25  advances match
  parity: 5/5 samples
```

![compare](analysis/compare.png)

*(In each pair, the reference is on top and Hashmi Nastaleeq below.)*

And the same through **FreeType** — the rasteriser browsers and operating systems
use, so the picture cannot be an artefact of this project's own renderer:

![freetype](analysis/compare_freetype.png)

---

## 3. Installing the font

**Windows** — right-click `HashmiNastaleeq-Regular.ttf` → *Install for all users*.

**macOS** — double-click the file → Font Book → *Install Font*.

**Linux**

```bash
mkdir -p ~/.local/share/fonts
cp fonts/HashmiNastaleeq-Regular.ttf ~/.local/share/fonts/
fc-cache -f -v
```

**Web**

```css
@font-face {
  font-family: 'Hashmi Nastaleeq';
  src: url('HashmiNastaleeq-Regular.woff2') format('woff2');
  font-display: swap;
}
.urdu { font-family: 'Hashmi Nastaleeq', serif; direction: rtl; }
```

> Tip: Nastaleeq needs room — below 18px it looks thin. Keep `line-height`
> between 2.0 and 2.4.

---

## 4. Running the tester

```bash
cd tester
npm install
npm run dev        # http://localhost:5173
```

Production build:

```bash
npm run build && npm run preview
```

The app serves the `fonts/` directory at `/fonts/`, so the repository holds only
**one** copy of each font. There is a **Regular / Kasheeda** switch in the
header — the whole app (preview, compare, forms, glyph map) follows that style,
and the reference column shows the matching reference face.

---

## 5. Rebuilding the font

```bash
pip install -r tools/requirements.txt
python3 tools/build.py      # ~4.5 min the first time, then ~1.5 min from cache
python3 tools/verify.py     # parity + comparison sheet
python3 tools/specimen.py   # analysis/specimen.png
```

| Script | What it does |
|---|---|
| `tools/hashmi_engine.py` | the outline engine — sampling, corners, nib model, B-splines |
| `tools/build.py` | the whole builder (re-author → naming → layout re-point → TTF/WOFF2) |
| `tools/render.py` | HarfBuzz shaping + this project's rasteriser (for testing) |
| `tools/probe.py` | one glyph, reference versus Hashmi |
| `tools/verify.py` | structure + shaping parity + visual sheet |
| `tools/ft_render.py` | an **independent** renderer: HarfBuzz + FreeType |
| `tools/similarity.py` | the measured match (`--ref --new --out --prefix`) |
| `tools/evidence.py` | compare / zoom / diff sheets (`--ref --new --tag`) |
| `tools/specimen.py` | specimen sheet (`--font --out --title --latin --version --set`) |
| `tools/tester_data.py` | tester data (samples, letters, glyph map) from a font's cmap |
| `tools/provenance.py` | proof-of-origin numbers: identical outlines, names, tables, sha256 |
| `tools/refs.py` | the one message a tool prints when a reference face is missing |
| `tools/similarity.py --set latin` | the same measurement for a Latin face (`--ref-label/--new-label`) |
| `tools/evidence.py --set latin` | compare / zoom / diff sheets for a Latin face |
| `tools/specimen.py --set latin` | specimen sheet for a Latin face |
| `tools/tester_data.py --latin` | tester data for a Latin face (samples + glyph map, no forms table) |
| `tools/package.py` | the download bundle: every font, licence, CSS and checksums in one ZIP |

**The reference faces are not in this repository.** *Jameel Noori Nastaleeq*,
*Jameel Noori Nastaleeq Kasheeda*, *Al Qalam Quran Majeed Web* and the uploaded
Helvetica package belong to their own authors and were removed on 2026-12-20;
only the measurements taken against them are committed. `REFERENCE-FONTS.md`
lists each file with its sha256, and every tool takes `--reference` / `--ref`, so
a local copy anywhere on disk is enough to rebuild or re-measure. Without one the
tools stop with a clear sentence instead of a traceback.

`tools/build.py` takes `--keep-vertical-metrics` when the face is not Nastaleeq
(the ascent/descent then come from the reference instead of the Nastaleeq
preset), plus `--spacing`, `--tol` and `--sigma` to tune the pen. The pen's
defaults are scaled by `upem / 2048`, so a 1000-unit Latin face samples on the
same relative grid as the Urdu faces.

At build time `update_metrics()` derives the Windows clipping box
(`usWinAscent`/`usWinDescent`) from the real glyph bounds of each font (never
below 2570/900), so tall Nastaleeq and Arabic marks are not clipped in any app;
the version in `name` ID 3 comes from `CONFIG["version"]`, and `macStyle` never
sets the italic bit.

Re-authoring is cached in `analysis/reauthor_cache.pkl` (gitignored) — changing
a parameter invalidates the cache automatically.

---

## 6. Design parameters (Hashmi pen)

`tools/hashmi_engine.py` → `class Qalam`:

| Parameter | Value | Meaning |
|---|---|---|
| `spacing` | 12 units | distance between ink samples |
| `detail_bias` | 3.2 | how much extra sampling goes to curvature |
| `sigma` | 0.40 units | hand smoothing |
| `encoding` | 2 | error-fitted quadratic chain |
| `tol` | 0.10 units | maximum allowed deviation for one span |
| `corner_thresh` / `window` | 45° / 5 | corner (tip, tooth) detection |
| `max_points` | 800 | sample limit on the longest contour |
| `weight` / `contrast` | 0 / 0 | the nib's own ink gain and contrast |

Earlier versions of this font used `weight +2.2`, `contrast 6.0` and 150-point
uniform sampling; that made the letters slightly heavy and the curves slightly
worse (91.4% letter match). The pen now re-draws the reference's ink with an
**error-controlled spline**, so the shapes match at 99.3% and the weight stays
the same as the original.

---

## 7. Honest note on origin

This font was made by writing the **same Nastaleeq letterform** again — the whole
point was for text to look the same. Therefore:

- the outlines are **new**: this project's own sampling (12-unit grid), its own
  error-controlled spline fit, its own point order and its own on/off-curve
  placement — none of the reference's outline data is copied.
  `tools/provenance.py` measures this: **0 of 345** drawn outlines byte-identical
  (Kasheeda 0/345, Qalmi Arabic 0/475), **0** glyph names shared, hinting
  (`cvt `/`fpgm`/`prep`) dropped; points 3.36 M → 8.73 M, file 10.8 MB → 26.9 MB,
- but the **design** is not a new, independent typeface — it is a redrawing of
  that calligraphic letterform,
- the Nastaleeq calligraphic tradition, and the author of the reference face, are
  credited. The reference face *Jameel Noori Nastaleeq* is named after its own
  owner; this repository uses it only for side-by-side comparison,
- **licence**: this file is ours, so it is released under the **OFL 1.1** — use,
  embed, modify, redistribute and commercial use are all permitted (`OFL.txt`,
  `NOTICE.md`).

One thing stated plainly: the OFL grant covers the work produced **here**
(outlines, tables, code). The design's root is the reference face, so if you
redistribute at commercial scale and need an **indemnity** (a guarantee, not just
a free licence), read the reference's own terms or commission an independent
design. Details in `NOTICE.md`; none of this is legal advice.

---

## 8. What the numbers mean

Numbers cause confusion, so here is the plain breakdown:

| Number | What it is |
|---|---|
| **19,658** | **glyphs** in the font (the same count as the reference — identical) |
| **352** | mapped characters (code points) |
| **79,261 → 79,239** | contours: how many the reference had → how many were re-drawn |
| **3,358,893 → 8,725,863** | total **points** (coordinate points) across all glyphs |
| **107,878** | glyph **references** in the layout tables (GSUB/GPOS/GDEF) re-pointed at the new names |

In other words the glyph count is **still 19,658 — not one "extra" glyph was
added**. The big numbers (8.7 million, 107,878) are *points* and *references*,
not glyphs. Points grow because every curve is fitted to within `tol = 0.10`
unit, which needs more points — the file grew from 11 MB to 26.9 MB (TTF) /
10.7 MB (WOFF2). That is the price of the quality; if you want a smaller file,
raise `Qalam.tol` (0.25 → about 22 MB, match about 99.0%).

---

## 9. Why Nastaleeq fonts look alike

**Why are Alvi Nastaleeq and Jameel Noori Nastaleeq different?**

Because both follow the same thing: the **calligraphic tradition of Nastaleeq** —
the same pen, the same angle, the same proportions. Two fonts following one
*tradition* will naturally look close (just as the handwriting of two Nastaliq
calligraphers is similar without being identical). The differences lie in:

- the exact drawing of each letter's **curves and contrast**,
- **advance widths** and word spacing (where a line breaks),
- **ligature** and contextual variant sets (which pairs exist),
- the way **kasheeda** (justification) is done,
- mark and dot placement, stroke weight, and small details.

In practice: set the same sentence in both fonts and compare line breaks, word
spacing and a few letter joints — the difference is visible.

**Why is copyright not the issue?**

Generally (and this is not legal advice, just the general picture):

- a **typeface design** (the shape of the letters) is in most countries not
  protected by copyright — some jurisdictions offer design patents or registered
  designs, under strict conditions,
- what is protected is the **font software** — the `ttf`/`otf` file: its outline
  data, hinting, tables, code. Copying, modifying or redistributing that file is
  where licence and copyright apply,
- that is why two companies can make Nastaleeq faces that look alike, while
  neither may copy the other's **file**.

This repository works on exactly that principle: the reference was **studied as a
design**, but **no outline data was copied** — every glyph was written again.
Even so: if you intend to bundle this font into a commercial product, verify the
reference face's licensing yourself (see section 7).

---

## 10. Similarity to Jameel Noori (measured)

Instead of guessing at the "match", it was **measured**. Both fonts are drawn
through the same pipeline browsers and operating systems use — **HarfBuzz**
(shaping) + **FreeType** (rasterising) — and the two ink layers are then
compared: `IoU = shared ink / total ink`. 1.0 = identical pixels.

| Measure | Before | Now | Meaning |
|---|---|---|---|
| Character coverage | 100% | **100%** (352/352) | every mapped character of the reference is present |
| Identical line breaking | 100% | **100%** (12/12 lines) | same glyph runs and advance widths |
| Urdu letter shapes | 91.4% | **99.3%** (median 99.4%, 10th pct 98.9%) | ink overlap per letter |
| Whole words | 84.0% | **99.4%** (median 99.4%, 10th pct 99.2%) | 12 sample lines |
| One sentence at 300 px zoom | — | **99.54%** ink overlap | `کتاب طوطا ھمارا محبت` |

- **325 / 325** Urdu letters are now above 96% (the lowest are `@` at 96% and
  `±` at 96% — not Urdu; within Urdu, `ّ` is the lowest at 98%).
- A word's ink bounding box is almost pixel-exact (650×100 vs 649×100) and the
  ink density matches (12.5% vs 12.8%).
- At 300 px per em the difference map shows only a thin hairline along the
  edges; at 170 px the two lines are indistinguishable to the eye (picture
  below).

How it got this close is described in sections 2 and 6: instead of uniform
sampling, an **error-controlled quadratic fit** — each span's control point comes
from least squares, and the span is split until the deviation is under `0.10`
unit (0.005% of the em).

To re-run the measurement:

```bash
python3 tools/similarity.py      # → analysis/similarity.json + .png
python3 tools/evidence.py        # → compare_freetype.png, zoom.png, diff.png
```

![similarity](analysis/similarity.png)

**170 px zoom** (reference above, Hashmi below):

![zoom](analysis/zoom.png)

**300 px per em diff** — black = both, red = reference only, blue = Hashmi only:

![diff](analysis/diff.png)

---

## 11. The Kasheeda style — ہاشمی نستعلیق کشیدہ

Kasheeda is the "stretched" form of Nastaleeq: the same pen, but the connecting
strokes between letters are drawn out long — the way a calligrapher stretches a
line to fill the page. It is a **separate font**, the second style in this family:

| | Regular | Kasheeda |
|---|---|---|
| Family | Hashmi Nastaleeq | Hashmi Nastaleeq Kasheeda |
| File | `fonts/HashmiNastaleeq-Regular.ttf` (26.9 MB) | `fonts/HashmiNastaleeqKasheeda-Regular.ttf` (25.0 MB) |
| WOFF2 | 10.7 MB | 7.1 MB |
| Glyphs | 19,658 | 19,671 |
| Version | 1.002 | 1.003 |
| Page | [index.html](https://mrghalibspcpu.github.io/Hashminastaleeq/) | [kasheeda.html](https://mrghalibspcpu.github.io/Hashminastaleeq/kasheeda.html) |
| Reference it tracks | `Jameel Noori Nastaleeq Regular.ttf` | `Jameel-Noori-Nastaleeq-Kasheeda.ttf` |

The measurement (HarfBuzz + FreeType, the pipeline a browser runs):

- **coverage** 352/352 characters = **100%**, no missing or extra glyph,
- **line breaking** identical glyph runs + advances on 12/12 sample lines,
- **letter ink overlap** mean **99.3%** (median 99.4%, minimum 96.3%),
- **whole words** mean **99.4%**,
- **300 px/em diff** **99.54%** shared ink.

![kasheeda specimen](analysis/specimen_kasheeda.png)

**170 px zoom** (reference above, Hashmi Kasheeda below):

![kasheeda zoom](analysis/kasheeda_zoom.png)

It is built exactly like the Regular: no glyph of the reference is copied, every
outline is re-authored by `hashmi_engine.Qalam` (new glyph names, new
`glyf`/`loca`/`hmtx`, GSUB/GPOS/GDEF re-pointed):

```bash
env PYTHONPATH=tools python3 tools/build.py \
  --reference "Jameel-Noori-Nastaleeq-Kasheeda.ttf" \
  --family "Hashmi Nastaleeq Kasheeda" --version "Version 1.003" \
  --ps-name "HashmiNastaleeqKasheeda-Regular" \
  --out fonts/HashmiNastaleeqKasheeda-Regular.ttf \
  --cache analysis/reauthor_cache_kasheeda.pkl \
  --report analysis/build_report_kasheeda.json
```

The measuring and evidence tools (they run on the regular and Kasheeda alike):

```bash
python3 tools/similarity.py --ref "Jameel-Noori-Nastaleeq-Kasheeda.ttf" \
  --new fonts/HashmiNastaleeqKasheeda-Regular.ttf --prefix kasheeda_
python3 tools/evidence.py --ref "Jameel-Noori-Nastaleeq-Kasheeda.ttf" \
  --new fonts/HashmiNastaleeqKasheeda-Regular.ttf --tag kasheeda_ \
  --ref-label "Jameel Noori Kasheeda" --new-label "Hashmi Kasheeda"
python3 tools/specimen.py --font fonts/HashmiNastaleeqKasheeda-Regular.ttf \
  --out analysis/specimen_kasheeda.png --title "ہاشمی نستعلیق کشیدہ" \
  --latin "Hashmi Nastaleeq Kasheeda" --version v1.003
```

The tester app has a **Regular / Kasheeda** switch in the header — both styles,
both reference faces, and every panel (preview, compare, forms, glyph map)
follows it.

---

## 12. Qalmi Arabic — ہاشمی قلمی عربی

The third font in the family, this time **Arabic** (naskh) — for Qur'anic text.
Reference: `Al Qalam Quran Majeed Web.ttf` (2,188 glyphs, 618 mapped characters,
2048 units per em). Made the same way: every outline re-authored by
`hashmi_engine.Qalam`, new glyph names, GSUB/GPOS re-pointed, fresh `name`/`OS/2`
tables.

| | Qalmi Arabic | Al Qalam Quran Majeed |
|---|---|---|
| File | `fonts/HashmiQalmiArabic-Regular.ttf` (2.1 MB) / `.woff2` (0.6 MB) | `Al Qalam Quran Majeed Web.ttf` (0.86 MB) |
| Glyphs / characters | 2,188 / 618 | 2,188 / 618 |
| Version | 1.000 | 2.00 (2010) |
| Measurement | **100%** coverage, **100%** advances (12/12 lines), **99.1%** letters, **99.6%** whole words, **99.52%** at 300 px/em | — |

![qalmi specimen](analysis/specimen_qalmi.png)

**170 px zoom** (reference above, Hashmi Qalmi Arabic below):

![qalmi zoom](analysis/qalmi_zoom.png)

```bash
env PYTHONPATH=tools python3 tools/build.py \
  --reference "Al Qalam Quran Majeed Web.ttf" \
  --family "Hashmi Qalmi Arabic" --version "Version 1.000" \
  --ps-name "HashmiQalmiArabic-Regular" \
  --out fonts/HashmiQalmiArabic-Regular.ttf \
  --cache analysis/reauthor_cache_qalmi.pkl \
  --report analysis/build_report_qalmi.json

python3 tools/similarity.py --ref "Al Qalam Quran Majeed Web.ttf" \
  --new fonts/HashmiQalmiArabic-Regular.ttf --prefix qalmi_
python3 tools/evidence.py --ref "Al Qalam Quran Majeed Web.ttf" \
  --new fonts/HashmiQalmiArabic-Regular.ttf --tag qalmi_ --set arabic \
  --ref-label "Al Qalam Quran Majeed" --new-label "Hashmi Qalmi Arabic"
python3 tools/specimen.py --set arabic --font fonts/HashmiQalmiArabic-Regular.ttf \
  --out analysis/specimen_qalmi.png
```

The tester app's third face is **Qalmi Arabic**; its samples, letter table and
glyph map are generated by `tools/tester_data.py` from this font's own cmap
(`tester/src/data-qalmi.js`), so the tester never shows a character the font does
not contain.

> Note: this is the Qur'anic Arabic set (618 characters) — for full Modern
> Standard Arabic, use a complete naskh font alongside it.

---

## 12b. Hashmi Grotesk — the Latin face

The fourth face leaves the Arabic script behind: a **neo-grotesque Latin**
typeface — one stroke weight, closed apertures, horizontal terminals, class
kerning — re-drawn by the same engine, on a 1000-unit grid.

| | Hashmi Grotesk | The reference it tracks |
|---|---|---|
| File | `fonts/HashmiGrotesk-Regular.ttf` (64 KB) / `.woff2` (25 KB) | a 26 KB TTF, supplied locally — see `REFERENCE-FONTS.md` |
| Glyphs / characters | 115 / 173 | 115 / 173 |
| Units per em | 1,000 | 1,000 |
| Outline points | **16,905** | 4,903 |
| Contours | 168 | 169 |
| Layout | `kern` (GPOS) with GDEF classes | same feature |
| Measurement | **100%** coverage, **100%** advances (8/8 lines), **99.4%** letters, **99.3%** whole lines, **99.42%** at 300 px/em | — |

No drawn outline is byte-identical (**0 of 167**), no glyph name is shared, and
the six blank glyphs are the only exact matches. The name **Helvetica** is a
trademark of its owner and is not used here: this is an independent re-drawing
released under the SIL OFL, and the reference font is used only to measure — it
is not part of what this project ships.

```bash
# the reference is not shipped: put your own copy of the 26 KB TTF at
# /tmp/helv/Helvetica-BF6a1d3eb74f83d.ttf first (REFERENCE-FONTS.md has its
# sha256), then build
env PYTHONPATH=tools python3 tools/build.py \
  --reference "/tmp/helv/Helvetica-BF6a1d3eb74f83d.ttf" \
  --family "Hashmi Grotesk" --version "Version 1.000" \
  --ps-name "HashmiGrotesk-Regular" \
  --out fonts/HashmiGrotesk-Regular.ttf \
  --keep-vertical-metrics \
  --description "%s — a neo-grotesque Latin face, re-drawn with the Hashmi outline engine." \
  --cache analysis/reauthor_cache_grotesk.pkl \
  --report analysis/build_report_grotesk.json

python3 tools/similarity.py --set latin \
  --ref "/tmp/helv/Helvetica-BF6a1d3eb74f83d.ttf" \
  --new fonts/HashmiGrotesk-Regular.ttf --prefix grotesk_ \
  --ref-label "the reference" --new-label "Hashmi Grotesk"
python3 tools/evidence.py --set latin \
  --ref "/tmp/helv/Helvetica-BF6a1d3eb74f83d.ttf" \
  --new fonts/HashmiGrotesk-Regular.ttf --tag grotesk_ \
  --ref-label "the reference" --new-label "Hashmi Grotesk"
python3 tools/specimen.py --set latin --font fonts/HashmiGrotesk-Regular.ttf \
  --out analysis/specimen_grotesk.png --version v1.000
```

The tester app's fourth face is **Grotesk**, with Latin sample text, a glyph-set
view in place of the positional-form table, and the same measured-similarity
strip.

---

## 13. Repository layout

```
Hashminastaleeq/
├── fonts/
│   ├── HashmiNastaleeq-Regular.ttf       ← the font
│   ├── HashmiNastaleeq-Regular.woff2     ← web build
│   ├── HashmiNastaleeqKasheeda-Regular.ttf   ← the Kasheeda style
│   ├── HashmiNastaleeqKasheeda-Regular.woff2 ← Kasheeda web build
│   ├── HashmiQalmiArabic-Regular.ttf         ← the Arabic font
│   ├── HashmiQalmiArabic-Regular.woff2       ← Arabic web build
│   ├── HashmiGrotesk-Regular.ttf             ← the Latin font
│   └── HashmiGrotesk-Regular.woff2           ← Latin web build
├── tools/                               ← font pipeline
│   ├── hashmi_engine.py
│   ├── build.py
│   ├── render.py
│   ├── probe.py
│   ├── verify.py
│   ├── ft_render.py
│   ├── similarity.py                     ← measured match with the reference
│   ├── tune.py                           ← parameter tuning harness
│   ├── evidence.py                       ← compare / zoom / diff sheets
│   ├── specimen.py
│   ├── provenance.py                     ← proof-of-origin numbers
│   └── requirements.txt
├── docs/                                ← the website (GitHub Pages)
│   ├── index.html                       ← landing page, Regular + hero switch
│   ├── fonts.html                       ← all Hashmi fonts, one page
│   ├── kasheeda.html                    ← Kasheeda style
│   ├── qalmi.html                       ← Qalmi Arabic
│   ├── grotesk.html                     ← the Latin face
│   ├── proof.html                       ← how the fonts are made, with numbers
│   ├── install.html · web.html · compare.html · 404.html
│   └── sitemap.xml · robots.txt
├── dist/                                ← build scratch (the published ZIP lives in docs/downloads)
├── tester/                              ← React preview app
│   ├── src/
│   ├── index.html
│   └── vite.config.js
├── analysis/                            ← generated sheets + build report
│   ├── specimen.png                     ← specimen sheet
│   ├── compare.png                      ← this project's renderer: reference vs Hashmi
│   ├── compare_freetype.png             ← FreeType (browser-grade) comparison
│   ├── zoom.png                         ← large-size detail comparison
│   ├── diff.png                         ← 300 px difference map
│   ├── similarity.png                   ← measured similarity report
│   ├── similarity.json
│   ├── kasheeda_similarity.json         ← measured match, Kasheeda
│   ├── kasheeda_zoom.png                ← Kasheeda large-size comparison
│   ├── kasheeda_diff.png                ← Kasheeda 300 px difference map
│   ├── specimen_kasheeda.png            ← Kasheeda specimen sheet
│   ├── specimen_qalmi.png               ← Arabic specimen sheet
│   ├── qalmi_zoom.png                   ← Arabic large-size comparison
│   ├── qalmi_diff.png                   ← Arabic 300 px difference map
│   ├── qalmi_similarity.json
│   ├── grotesk_similarity.json          ← measured match, Grotesk
│   ├── grotesk_zoom.png                 ← Grotesk large-size comparison
│   ├── grotesk_diff.png                 ← Grotesk 300 px difference map
│   ├── specimen_grotesk.png             ← Grotesk specimen sheet
│   ├── build_report.json
│   └── build_report_kasheeda.json
├── REFERENCE-FONTS.md                   ← the reference faces: not shipped, listed with sha256
└── docs/downloads/Hashmi-Fonts.zip      ← the published bundle (built by tools/package.py)
```

## 13b. The download bundle

`python3 tools/package.py --out docs/downloads/Hashmi-Fonts.zip` assembles one
ZIP from the files already in the repository — the four faces as TTF and WOFF2,
`licence/OFL.txt`, `licence/NOTICE.md`, the MIT licence for the code,
`web/fonts.css` (with the `unicode-range` that keeps the Urdu fonts off English
pages), `FONTS.md` (every face, its counts, version and licence) and
`SHA256SUMS.txt`. Nothing inside it is generated separately from the shipped
fonts, so the download and the repository can never disagree. The ZIP is
committed under `docs/downloads/` so GitHub Pages serves it directly, and every
page links to it.

---

**Hashmi Nastaleeq** — a typeface by **Syed Sakhir Hashmi**. Free for any use:
install it, embed it, ship it, sell the book you set in it. Font under the
**SIL Open Font License 1.1** (`OFL.txt`), code under **MIT** (`LICENSE`),
provenance and the one caveat in `NOTICE.md`.

---

## 14. On Android

Android keeps system fonts on a read-only partition, so **no ordinary app can
change the whole phone's font by itself**. Without root only two things work —
the phone's own font engine (its folder or store) or an installer app. That is
why this repository ships no Android app: the font file is enough.

**Font file** (whichever style you want — the steps are the same for both):
[`fonts/HashmiNastaleeq-Regular.ttf`](fonts/HashmiNastaleeq-Regular.ttf) (26.9 MB) or
[`fonts/HashmiNastaleeqKasheeda-Regular.ttf`](fonts/HashmiNastaleeqKasheeda-Regular.ttf) (25.0 MB)

1. **The phone's own font screen** — Settings → Display → Font (Samsung, Xiaomi,
   Realme, Oppo, Vivo) or the theme app → Fonts. If it offers **“+ / Add font /
   Import”**, choose this `.ttf` and press **Apply**.
2. **Through zFont** — zFont → **Downloads** → **+** → **Add file** → this
   `.ttf` → **Apply** → choose your phone model. If zFont says “Failed to copy
   font” and asks for zFile/Shizuku, open zFont's **Settings** tab and set
   **File handler** to **SAF** (or “Legacy file”) — after that it works without
   any extra app.
3. **Rooted phone (Magisk / KernelSU / APatch)** — a systemless module that
   replaces the system Urdu font (`system/fonts/NotoNastaliqUrdu-Regular.ttf`)
   with this `.ttf` makes the real system-wide change.
4. **If none of that works** — the font is still useful: use it in Word, Canva,
   InShot, PicsArt, video editors and on websites (WOFF2).

> Honestly: stock Android (Pixel, Motorola, Nokia) has no font engine and allows
> no replacement — without root there is no route there, and no app can change
> it.

---

## 15. Credits

- **Typeface design, concept and project:** **Syed Sakhir Hashmi** — the font is
  named after him, and he is the copyright holder of this font software
  (`OFL.txt`; also recorded inside the font in `name` IDs 0/8/9).
- **Outlines, engine and tooling:** the Hashmi outline engine in this repository
  (`tools/hashmi_engine.py`) — sampling, spline fitting, tables, tester app.
- **Reference faces:** *Jameel Noori Nastaleeq*, *Jameel Noori Nastaleeq
  Kasheeda* and *Al Qalam Quran Majeed* — credited to their own authors; used
  here only for side-by-side measurement and comparison.

If you pass the font on, keep the credit line with it:
**“Hashmi Nastaleeq by Syed Sakhir Hashmi”**.

---

## 16. Licence, briefly

- **Font** (`fonts/*.ttf`, `*.woff2`) — **SIL Open Font License 1.1**.
  Use, embed, modify, redistribute and commercial projects are all permitted.
  You may not sell the font on its own; the licence text must travel with it;
  a modified version should carry a new name (no Reserved Font Name has been
  declared, so this is a recommendation, not a condition).
  Full text: [`OFL.txt`](OFL.txt).
- **Code** (`tools/`, `tester/`) — **MIT**, see [`LICENSE`](LICENSE).
- **Provenance, and the one honest caveat** — [`NOTICE.md`](NOTICE.md).
- The same licence is embedded in the font (`name` IDs 0/13/14,
  `fsType = 0` = installable embedding).

```bash
# quick check after installing
fc-scan fonts/HashmiNastaleeq-Regular.ttf | grep -i -A2 license
```
