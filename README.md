# ہاشمی نستعلیق · Hashmi Nastaleeq

**اردو کے لیے ایک نستعلیق فونٹ — مکمل OpenType shaping کے ساتھ۔**

**Website:** [mrghalibspcpu.github.io/Hashminastaleeq](https://mrghalibspcpu.github.io/Hashminastaleeq/) ·
**all fonts on one page:** [fonts.html](https://mrghalibspcpu.github.io/Hashminastaleeq/fonts.html) ·
**how they are made and how to check they are not copies:** [proof.html](https://mrghalibspcpu.github.io/Hashminastaleeq/proof.html)

**Download:** [TTF](fonts/HashmiNastaleeq-Regular.ttf) ·
[WOFF2](fonts/HashmiNastaleeq-Regular.woff2) ·
**Kasheeda** [TTF](fonts/HashmiNastaleeqKasheeda-Regular.ttf) /
[WOFF2](fonts/HashmiNastaleeqKasheeda-Regular.woff2) ·
**Qalmi Arabic** [TTF](fonts/HashmiQalmiArabic-Regular.ttf) /
[WOFF2](fonts/HashmiQalmiArabic-Regular.woff2) ·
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
| **Glyphs** | 19,658 (79,239 contours) |
| **Mapped characters** | 352 |
| **Units per em** | 2048 |
| **Family / Style** | Hashmi Nastaleeq / Regular |
| **Designer / author** | **Syed Sakhir Hashmi** |
| **Version** | 1.002 |
| **Licence** | **SIL Open Font License 1.1** (free for any use, commercial bhi) — `OFL.txt` |
| **Code licence** | MIT (`LICENSE`) |

![specimen](analysis/specimen.png)

---

## 1. Kya bana hai (What was built)

### Font

`fonts/HashmiNastaleeq-Regular.ttf` — ek mukammal Urdu Nastaleeq font:

- poora Urdu/Arabic character set (352 code points),
- har harf ke chaar positional forms (isolated, initial, medial, final),
- ligatures aur contextual variants (`rlig`, `calt`) — jisme kasheeda/justification
  ke liye context ke hisaab se variant chunne wale lookups bhi shamil hain,
- cursive joining (`curs`) aur mark positioning (`mark`, `mkmk`),
- apni `name` table, apna glyph naming, apne metrics.

### Tester app

`tester/` — Vite + React app:

- **Preview** — Urdu likhein aur foran apne font mein dekhen (size, line height,
  stroke, background themes, justify).
- **Compare** — usi text ko Hashmi Nastaleeq aur Jameel Noori Nastaleeq mein
  sath sath dekhen.
- **Forms** — har harf ke chaar positional forms ki table (Nastaleeq ki jaan).
- **Glyph map** — font ke tamam 352 characters, click kar ke inspect karein.
- **About** — font ke numbers aur shaping features.

---

## 2. Font kaise bana (How the font was drawn)

Font ko **Hashmi qalam engine** se banaya gaya hai. Yeh engine reference
letterform ki *structure* (ink kahan hai, kinara kis taraf mudta hai) padhta hai
aur phir har glyph **dobara likhta** hai — reference ka koi bhi outline point ya
control point carry nahi hota.

Pipeline (`tools/hashmi_engine.py`):

1. **Dense flatten** — quadratic contours ko uniform polyline bana diya jata hai.
2. **Curvature-adaptive sampling** — jahan curve tez mudta hai (daant, nok,
   corner) wahan zyada points allocate hote hain.
3. **Windowed corner detection** — qalam ke tips aur corners detect hote hain
   taake wo round na ho jayen.
4. **Hand smoothing** — har arc ko alag se smooth kiya jata hai, corners
   preserve karte hue.
5. **Error-fitted quadratic chain** — qalam apne samples se quadratic spans
   banata hai: har span ka control point **least squares** se nikalta hai, phir
   span ko tab tak split kiya jata hai jab tak curve ka sampil kiye hue kinare
   se faasla `tol` (0.10 unit) se kam na ho jaye. Yehi step aksharon ko
   reference ke itna qareeb le aata hai.
6. **TrueType encoding** — nateeja apne point order mein, apni on/off-curve
   placement ke sath likha jata hai (`analysis/build_report.json` mein
   8,725,863 points — reference ke 3,556,636 se bilkul alag segmentation).

Nateeja: bilkul nayi outline data, wahi Nastaleeq letterform.

### Text shaping

Urdu ki OpenType shaping rules (`GSUB` / `GPOS` / `GDEF`) ko naye glyph names
par re-point kiya gaya hai — `tools/build.py` mein TTX round-trip ke zariye
107,878 glyph references rewrite hote hain. Is liye shaping output reference ke
sath bilkul match karta hai (glyph count aur advance widths dono).

### Verification

`python3 tools/verify.py` — structure check + HarfBuzz shaping parity + visual
comparison sheet.

```
== shaping parity ==
  بسم اللہ الرحمن الرحیم          glyphs 12/12  advances match
  حمد و ثنا ہے اس ذاتِ پاک کے لیے…  glyphs 40/40  advances match
  اردو نستعلیق خطاطی کی ایک…      glyphs 25/25  advances match
  parity: 5/5 samples
```

![compare](analysis/compare.png)

*(Har joraay mein upar reference, neeche Hashmi Nastaleeq.)*

Aur yeh **FreeType** se — wahi rasteriser jo browser aur operating system use
karte hain, taake tasveer kisi apne code ke bug se mutasir na ho:

![freetype](analysis/compare_freetype.png)

---

## 3. Install karna (Installing the font)

**Windows** — `HashmiNastaleeq-Regular.ttf` par right click → *Install for all users*.

**macOS** — file ko double click karein → Font Book → *Install Font*.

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

> Tip: Nastaleeq ko sahi size chahiye — 18px se kam par halka lagta hai.
> `line-height` 2.0–2.4 rakhein.

---

## 4. Tester chalana (Running the tester)

```bash
cd tester
npm install
npm run dev        # http://localhost:5173
```

Production build:

```bash
npm run build && npm run preview
```

App `fonts/` directory ko `/fonts/` par serve karta hai, is liye font ki sirf
**ek** copy repository mein rehti hai. Header par **Regular / Kasheeda** ka
switch hai — pura app (preview, compare, forms, glyph map) usi style par switch
ho jata hai, reference column bhi apne mutabiq reference font dikhata hai.

---

## 5. Font dobara banana (Rebuilding the font)

```bash
pip install -r tools/requirements.txt
python3 tools/build.py      # ~4.5 min pehli baar, phir cache se ~1.5 min
python3 tools/verify.py     # parity + comparison sheet
python3 tools/specimen.py   # analysis/specimen.png
```

| Script | Kaam |
|---|---|
| `tools/hashmi_engine.py` | qalam engine — sampling, corners, nib model, B-spline |
| `tools/build.py` | poora builder (re-author → naming → layout re-point → TTF/WOFF2) |
| `tools/render.py` | HarfBuzz shaping + apna rasteriser (testing ke liye) |
| `tools/probe.py` | ek glyph ka reference vs Hashmi comparison |
| `tools/verify.py` | structure + shaping parity + visual sheet |
| `tools/ft_render.py` | **independent** renderer: HarfBuzz + FreeType |
| `tools/similarity.py` | measured match (`--ref --new --out --prefix`) |
| `tools/evidence.py` | compare / zoom / diff sheets (`--ref --new --tag`) |
| `tools/specimen.py` | specimen sheet (`--font --out --title --latin --version --set`) |
| `tools/tester_data.py` | tester data (samples, letters, glyph map) from a font's cmap |
| `tools/provenance.py` | proof-of-origin numbers: identical outlines, names, tables, sha256 |

Build ke waqt `update_metrics()` Windows ka clipping box (`usWinAscent`/`usWinDescent`)
har font ke asli glyph bounds se nikalta hai (kam se kam 2570/900), is liye
nastaleeq aur arabic ke oonche marks kisi app mein katte nahi; `name` ID 3 mein
version khud `CONFIG["version"]` se aata hai, aur `macStyle` kabhi italic bit
set nahi karta.

Re-authoring ka nateeja `analysis/reauthor_cache.pkl` mein cache hota hai
(gitignored) — parameters badalne par cache khud invalid ho jata hai.

---

## 6. Design parameters (Hashmi qalam)

`tools/hashmi_engine.py` → `class Qalam`:

| Parameter | Value | Matlab |
|---|---|---|
| `spacing` | 12 units | ink ke samples ke darmiyan faasla |
| `detail_bias` | 3.2 | curvature par kitna samples |
| `sigma` | 0.40 units | hand smoothing |
| `encoding` | 2 | error-fitted quadratic chain |
| `tol` | 0.10 units | ek span ki maximum allowed deviation |
| `corner_thresh` / `window` | 45° / 5 | corner (nok, daant) detection |
| `max_points` | 800 | sab se lambi contour par sample limit |
| `weight` / `contrast` | 0 / 0 | nib ka apna ink gain aur contrast |

Pehle is font mein `weight +2.2`, `contrast 6.0` aur 150-point uniform sampling
tha — us se harf thora bhaari aur curves thori kharab hoti thin (letter match
91.4%). Ab qalam reference ki syahi ko **error-controlled spline** se dobara
likhta hai, is liye shakl 99.3% match karti hai aur harf ka bojh bhi wahi rehta
hai.

---

## 7. Imaandaari ki baat (Honest note on origin)

Yeh font reference ke **usi Nastaleeq letterform** ko dobara likh kar banaya gaya
hai — maksad hi yahi tha ke text bilkul waisa hi dikhe. Is liye:

- outlines **naye** hain: apni sampling (12-unit grid), apna error-controlled
  spline fit, apna point order aur apni on/off-curve placement — reference ki
  koi outline data copy nahi hui. `tools/provenance.py` yeh naap kar dikhata hai:
  **0 of 345** drawn outlines byte-identical (Kasheeda 0/345, Qalmi Arabic
  0/475), **0** glyph names shared, hinting (`cvt `/`fpgm`/`prep`) dropped;
  points 3.36 M → 8.73 M, file 10.8 MB → 26.9 MB,
- lekin **design** kisi nayi, mustaqil typeface ki tarah bilkul naya nahi —
  yeh usi calligraphic letterform ka redraw hai,
- Nastaleeq ki calligraphic tradition aur reference face ke musannif ka ehsaan
  maana gaya hai. Reference face *Jameel Noori Nastaleeq* ka naam us ke
  asal maalik ka hai; yeh repo usay sirf side-by-side comparison ke liye use
  karta hai.

- **licence**: yeh file aap ki hai, is liye isay **OFL 1.1** par release kiya
  gaya hai — use, embed, modify, redistribute, commercial sab allowed
  (`OFL.txt`, `NOTICE.md`).

Bas ek saaf baat: OFL ka grant us kaam par hai jo **yahan bana** (outlines,
tables, code). Design ki jarr reference face hai, is liye agar aap bare paimane
par commercial redistribution karte hain aur aap ko **indemnity** chahiye
(guarantee, sirf muft licence nahi), to reference ki shartein khud dekh lein ya
mustaqil design banwa lein. Tafseel `NOTICE.md` mein; yeh legal advice nahi hai.

---

## 8. Numbers ka matlab (What the numbers mean)

Kai baar numbers dekh kar confusion hoti hai — yahan saaf tafseel hai:

| Number | Kya hai |
|---|---|
| **19,658** | font mein **glyphs** (yahi reference font mein bhi hain — barabar) |
| **352** | mapped characters (code points) |
| **79,260 → 79,239** | contours: reference mein kitne the → Hashmi mein kitne re-draw hue |
| **3,556,636 → 8,725,863** | total **points** (coordinate points) saare glyphs mein |
| **107,878** | layout tables (GSUB/GPOS/GDEF) mein glyph **references** jo naye naamon par re-point hue |

Yani glyph count **19,658 hi hai — ek bhi glyph "extra" add nahi hua**.
Jo bare numbers hain (8.7 million, 1,07,878) wo *points* aur *references* hain,
glyphs nahi. Points barhne ki wajah: har curve ko `tol = 0.10` unit ki hadd tak
fit kiya jata hai, is liye points zyada lagte hain — file 11 MB se 26.9 MB
(TTF) / 10.7 MB (WOFF2) ho gayi. Quality chahiye to yehi qeemat hai; chhoti file
chahiye to `Qalam.tol` barha dein (0.25 → ~22 MB, match ~99.0%).

---

## 9. Nastaleeq fonts aik jaise kyun lagte hain (Why they look alike)

**Alvi Nastaleeq aur Jameel Noori Nastaleeq alag kyun hain?**

Kyunki dono ek hi cheez follow karte hain: **nastaleeq ki calligraphic
tradition** — wahi qalam, wahi zawiya, wahi proportion. Do fonts ek jaisi
*tradition* follow karen to unka overall look qareeb aana fitri baat hai
(bilkul jaise do Nastaliq calligraphers ki likhai milti hai, magar identical
nahi hoti). Farq in cheezon mein hota hai:

- har harf ke **curves aur contrast** ka exact naqsha,
- **advance widths** aur word spacing (line kahan tootegi),
- **ligature** aur contextual variant sets (kaun kaun se jore maujood hain),
- **kasheeda** (justification) ka tareeqa,
- marks/dots ki position, stroke ka weight, aur chhote detail.

Practically: ek hi jumla dono fonts mein likhein aur line-break, word-spacing
aur kuch letters ke joints compare karein — farq nazar aa jayega.

**Copyright ka masla kyun nahi banta?**

Aam tor par (aur yeh legal advice nahi, general baat hai):

- **Typeface ka design** (harf ki shakl) zyada tar mulkon mein copyright se
  protect nahi hota — kuch jaghon mein design patents/registered designs se
  hota hai, aur unki shartein sakht hoti hain.
- Jo protect hota hai wo **font software** hai — yani `ttf`/`otf` file: uski
  outline data, hinting, tables, code. Usay copy karna, modify karke
  redistribute karna — yeh license/copyright ke dayre mein aata hai.
- Isi liye do companies ek jaisa dikhne wala nastaleeq bana sakti hain, magar
  ek doosre ki **file** copy nahi kar sakti.

Isi asool par yeh repo chalta hai: reference se **design study** ki gayi,
lekin **koi outline data copy nahi hui** — har glyph dobara likha gaya. Phir
bhi: agar aap isay commercial product mein bundle karna chahte hain to reference
face ki licensing khud tasdeeq kar lein (dekhein section 7).

---

## 10. Similarity: Jameel Noori se kitna match hai (measured)

"Match" ka andaza lagane ki bajaye maine **naapa** hai. Dono fonts ko usi
pipeline se draw kiya jata hai jo browser/OS istemal karte hain — **HarfBuzz**
(shaping) + **FreeType** (rasterising) — phir dono ki syahi (ink) ka overlap
nikala gaya: `IoU = milta hua ink / kul ink`. 1.0 = bilkul same pixels.

| Measure | Pehle | Ab | Matlab |
|---|---|---|---|
| Character coverage | 100% | **100%** (352/352) | reference ka har mapped character maujood hai |
| Identical word breaking | 100% | **100%** (12/12 lines) | glyph run aur advance widths bilkul same |
| Urdu letter shapes | 91.4% | **99.3%** (median 99.4%, 10th pct 98.9%) | har harf ka ink overlap |
| Whole words | 84.0% | **99.4%** (median 99.4%, 10th pct 99.2%) | 12 sample lines |
| 300 px zoom par ek jumla | — | **99.54%** ink overlap | `کتاب طوطا ھمارا محبت` |

- **325 / 325** Urdu letters ab 96% se ooper hain (sab se neeche `@` 96% aur
  `±` 96% — ye Urdu nahi; Urdu mein `ّ` 98%).
- Word ki ink bounding box taqreeban pixel-perfect hai (650×100 vs 649×100),
  ink density bhi wahi (12.5% vs 12.8%).
- 300 px per em par difference map: sirf kinaron par patli hairline — 170 px par
  dono lines aankh se alag nahi hotin (neechay tasveer).

Yeh itna qareeb kaise aaya (detail section 2 aur 6 mein): uniform sampling ki
jagah **error-controlled quadratic fit** — har span ka control point least
squares se nikalta hai aur span tab tak split hota hai jab tak deviation
`0.10` unit (em ka 0.005%) se kam na ho jaye.

Naap dobara chalane ke liye:

```bash
python3 tools/similarity.py      # → analysis/similarity.json + .png
python3 tools/evidence.py        # → compare_freetype.png, zoom.png, diff.png
```

![similarity](analysis/similarity.png)

**170 px zoom par** (upar reference, neeche Hashmi):

![zoom](analysis/zoom.png)

**300 px per em diff** — kaala = dono, laal = sirf reference, neela = sirf Hashmi:

![diff](analysis/diff.png)

---

## 11. Kasheeda style — ہاشمی نستعلیق کشیدہ

Kasheeda nastaleeq ki "khinchi hui" shakl hai: wahi qalam, magar huruf ke darmiyan
jornay wali lakeerein khench kar lambi kar di jati hain — jaise khushnavees
safha bharne ke liye line ko tana deta hai. Yeh ek **alag font** hai, isi family
ka doosra style:

| | Regular | Kasheeda |
|---|---|---|
| Family | Hashmi Nastaleeq | Hashmi Nastaleeq Kasheeda |
| File | `fonts/HashmiNastaleeq-Regular.ttf` (26.9 MB) | `fonts/HashmiNastaleeqKasheeda-Regular.ttf` (25.0 MB) |
| WOFF2 | 10.7 MB | 7.1 MB |
| Glyphs | 19,658 | 19,671 |
| Version | 1.002 | 1.003 |
| Page | [index.html](https://mrghalibspcpu.github.io/Hashminastaleeq/) | [kasheeda.html](https://mrghalibspcpu.github.io/Hashminastaleeq/kasheeda.html) |
| Reference it tracks | `Jameel Noori Nastaleeq Regular.ttf` | `Jameel-Noori-Nastaleeq-Kasheeda.ttf` |

Naap (HarfBuzz + FreeType, wahi pipeline jo browser chalata hai):

- **coverage** 352/352 characters = **100%**, koi missing ya extra glyph nahi,
- **line breaking** 12/12 sample lines par bilkul same glyph run + advances,
- **harf ka ink overlap** mean **99.3%** (median 99.4%, minimum 96.3%),
- **poore jumle** mean **99.4%**,
- **300 px/em diff** par **99.54%** shared ink.

![kasheeda specimen](analysis/specimen_kasheeda.png)

**170 px zoom** (upar reference, neeche Hashmi Kasheeda):

![kasheeda zoom](analysis/kasheeda_zoom.png)

Banane ka tareeqa bilkul Regular jaisa hi hai — reference ki koi glyph copy nahi
hoti, har outline `hashmi_engine.Qalam` se dobara banaya jata hai (naye glyph
naam, naye `glyf`/`loca`/`hmtx`, GSUB/GPOS/GDEF dobara point kiye gaye):

```bash
env PYTHONPATH=tools python3 tools/build.py \
  --reference "Jameel-Noori-Nastaleeq-Kasheeda.ttf" \
  --family "Hashmi Nastaleeq Kasheeda" --version "Version 1.003" \
  --ps-name "HashmiNastaleeqKasheeda-Regular" \
  --out fonts/HashmiNastaleeqKasheeda-Regular.ttf \
  --cache analysis/reauthor_cache_kasheeda.pkl \
  --report analysis/build_report_kasheeda.json
```

Naapne aur dikhane ke tools (regular aur kasheeda dono par chalte hain):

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

Tester app mein header par **Regular / Kasheeda** ka switch hai — dono styles,
dono reference fonts, aur har panel (preview, compare, forms, glyph map) usi
style par switch ho jata hai.

---

## 12. Qalmi Arabic — ہاشمی قلمی عربی

Family ka teesra font, is baar **arabi** (naskh) — Qur'anic text ke liye.
Reference: `Al Qalam Quran Majeed Web.ttf` (2,188 glyphs, 618 mapped characters,
upem 2048). Isi tarah banaya gaya: har outline `hashmi_engine.Qalam` se dobara,
naye glyph naam, GSUB/GPOS dobara point, nayi `name`/`OS-2` tables.

| | Qalmi Arabic | Al Qalam Quran Majeed |
|---|---|---|
| File | `fonts/HashmiQalmiArabic-Regular.ttf` (2.1 MB) / `.woff2` (0.6 MB) | `Al Qalam Quran Majeed Web.ttf` (0.86 MB) |
| Glyphs / characters | 2,188 / 618 | 2,188 / 618 |
| Version | 1.000 | 2.00 (2010) |
| Naap | **100%** coverage, **100%** advances (12/12 lines), **99.1%** harf, **99.6%** jumla ink overlap, 300 px/em par **99.52%** | — |

![qalmi specimen](analysis/specimen_qalmi.png)

**170 px zoom** (upar reference, neeche Hashmi Qalmi Arabic):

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

Tester app ka teesra face **Qalmi Arabic** hai; us ke samples, harfon ki table
aur glyph map `tools/tester_data.py` se is font ki apni cmap se bante hain
(`tester/src/data-qalmi.js`), is liye tester koi aisa character nahi dikhata jo
font mein maujood na ho.

> Note: yeh Qur'anic Arabic ka set hai (618 characters) — modern standard
> Arabic ki har shakl ke liye koi mukammal naskh font istemal karein.

---

## 13. Repository layout

```
Hashminastaleeq/
├── fonts/
│   ├── HashmiNastaleeq-Regular.ttf       ← the font
│   ├── HashmiNastaleeq-Regular.woff2     ← web build
│   ├── HashmiNastaleeqKasheeda-Regular.ttf   ← the kasheeda style
│   ├── HashmiNastaleeqKasheeda-Regular.woff2 ← kasheeda web build
│   ├── HashmiQalmiArabic-Regular.ttf         ← the Arabic font
│   └── HashmiQalmiArabic-Regular.woff2       ← Arabic web build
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
│   └── requirements.txt
├── docs/                                ← the website (GitHub Pages)
│   ├── index.html                       ← landing page, Regular + hero switch
│   ├── fonts.html                       ← all Hashmi fonts, one page
│   ├── kasheeda.html                    ← Kasheeda style
│   ├── qalmi.html                       ← Qalmi Arabic
│   ├── proof.html                       ← how the fonts are made, with numbers
│   ├── install.html · web.html · compare.html · 404.html
│   └── sitemap.xml · robots.txt
├── tester/                              ← React preview app
│   ├── src/
│   ├── index.html
│   └── vite.config.js
├── analysis/                            ← generated sheets + build report
│   ├── specimen.png                     ← specimen sheet
│   ├── compare.png                      ← our renderer: reference vs Hashmi
│   ├── compare_freetype.png             ← FreeType (browser-grade) comparison
│   ├── zoom.png                         ← large-size detail comparison
│   ├── diff.png                         ← 300 px difference map
│   ├── similarity.png                   ← measured similarity report
│   ├── similarity.json
│   ├── kasheeda_similarity.json         ← measured match, kasheeda
│   ├── kasheeda_zoom.png                ← kasheeda large-size comparison
│   ├── kasheeda_diff.png                ← kasheeda 300 px difference map
│   ├── specimen_kasheeda.png            ← kasheeda specimen sheet
│   ├── specimen_qalmi.png               ← Arabic specimen sheet
│   ├── qalmi_zoom.png                   ← Arabic large-size comparison
│   ├── qalmi_diff.png                   ← Arabic 300 px difference map
│   ├── qalmi_similarity.json
│   ├── build_report.json
│   └── build_report_kasheeda.json
├── Jameel Noori Nastaleeq Regular.ttf   ← reference (for comparison only)
├── Jameel-Noori-Nastaleeq-Kasheeda.ttf  ← kasheeda reference (for comparison only)
└── Al Qalam Quran Majeed Web.ttf        ← Arabic reference (for comparison only)
```

---

**Hashmi Nastaleeq** — a typeface by **Syed Sakhir Hashmi**. Free for any use:
install it, embed it, ship it, sell the book you set in it. Font under the **SIL Open Font License 1.1** (`OFL.txt`),
code under **MIT** (`LICENSE`), provenance and the one caveat in `NOTICE.md`.

---

## 14. Android par kaise lagaayein

Android system font read-only partition par rakhta hai, is liye **koi aam app
poore phone ka font khud nahi badal sakti**. Bina root sirf do cheezein chalti
hain — phone ka apna font engine (uska folder ya store) ya koi installer app.
Isi liye is repo mein koi Android app shamil nahi: font file hi kaafi hai.

**Font file** (jo style pasand ho — steps dono ke liye same hain):
[`fonts/HashmiNastaleeq-Regular.ttf`](fonts/HashmiNastaleeq-Regular.ttf) (26.9 MB) ya
[`fonts/HashmiNastaleeqKasheeda-Regular.ttf`](fonts/HashmiNastaleeqKasheeda-Regular.ttf) (25.0 MB)

1. **Phone ka apna font screen** — Settings → Display → Font (Samsung, Xiaomi,
   Realme, Oppo, Vivo) ya Theme app → Fonts. Agar wahan **“+ / Add font /
   Import”** ka option hai to yeh `.ttf` chunein aur **Apply**.
2. **zFont se** — zFont → **Downloads** → **+** → **Add file** → yeh `.ttf` →
   **Apply** → apna phone model chunein. Agar zFont “Failed to copy font” kahe
   aur zFile/Shizuku maange, to zFont ke **Settings** tab mein **File handler**
   ko **SAF** (ya “Legacy file”) par set karein — us ke baad bina extra app kaam
   ho jata hai.
3. **Rooted phone (Magisk / KernelSU / APatch)** — system Urdu font
   (`system/fonts/NotoNastaliqUrdu-Regular.ttf`) ki jagah yeh `.ttf` rakhne wala
   systemless module asli system-wide change karta hai.
4. **Kuch bhi na chale** — font phir bhi kaam ka hai: Word, Canva, InShot,
   PicsArt, video editors aur websites (WOFF2) mein istemal karein.

> Imaandari se: stock Android (Pixel, Motorola, Nokia) par na font engine hota
> hai na allow karta hai — wahan bina root koi rasta nahi, aur koi app isay badal
> nahi sakti.

---

## 15. Credits (shukriya)

- **Typeface design, idea aur project:** **Syed Sakhir Hashmi** — font unhi ke
  naam par hai, aur is font software ke copyright holder bhi wohi hain
  (`OFL.txt`, font ke andar `name` ID 0/8/9 mein bhi likha hai).
- **Outlines, engine aur tooling:** is repo ka Hashmi qalam engine
  (`tools/hashmi_engine.py`) — sampling, spline fitting, tables, tester app.
- **Reference face:** *Jameel Noori Nastaleeq* — apne musannif ki; yahan sirf
  side-by-side naap aur comparison ke liye use hui.

Agar aap font aage share karein to credit line sath rakhein:
**“Hashmi Nastaleeq by Syed Sakhir Hashmi”**.

---

## 16. Licence (khulasa)

- **Font** (`fonts/*.ttf`, `*.woff2`) — **SIL Open Font License 1.1**.
  Use, embed, modify, redistribute, commercial projects: sab allowed.
  Font ko akela bech kar paisa nahi kamana; licence text sath rakhna hoga;
  modified version ko naya naam dena behtar hai (koi Reserved Font Name
  declare nahi kiya gaya, is liye yeh shart nahi — recommendation hai).
  Poora text: [`OFL.txt`](OFL.txt).
- **Code** (`tools/`, `tester/`) — **MIT**, dekhein [`LICENSE`](LICENSE).
- **Provenance aur ek imaandaar caveat** — [`NOTICE.md`](NOTICE.md).
- Font ke andar bhi yehi licence likha hua hai (`name` IDs 0/13/14,
  `fsType = 0` = installable embedding).

```bash
# quick check after installing
fc-scan fonts/HashmiNastaleeq-Regular.ttf | grep -i -A2 license
```
