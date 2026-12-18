# ہاشمی نستعلیق · Hashmi Nastaleeq

**اردو کے لیے ایک نستعلیق فونٹ — مکمل OpenType shaping کے ساتھ۔**

A complete Nastaleeq typeface for Urdu: **19,658 glyphs**, full contextual
shaping (`init` / `medi` / `fina` / `curs` / `rlig` / `calt` / `mark` / `mkmk`),
and a React tester app to preview and compare it.

| | |
|---|---|
| **Font file** | `fonts/HashmiNastaleeq-Regular.ttf` (21.5 MB) |
| **Web file** | `fonts/HashmiNastaleeq-Regular.woff2` (8.0 MB) |
| **Glyphs** | 19,658 (79,256 contours) |
| **Mapped characters** | 352 |
| **Units per em** | 2048 |
| **Family / Style** | Hashmi Nastaleeq / Regular |
| **Version** | 1.000 |
| **Licence** | Free of charge for Urdu lovers |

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
5. **Flat-nib contrast model** — Hashmi qalam ka apna nib angle (66°), apna
   weight aur apna directional contrast.
6. **Quadratic B-spline encoding** — nateeja apne point order mein, apni
   on/off-curve placement ke sath TrueType mein likha jata hai.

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
**ek** copy repository mein rehti hai.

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
| `tools/specimen.py` | specimen sheet |

Re-authoring ka nateeja `analysis/reauthor_cache.pkl` mein cache hota hai
(gitignored) — parameters badalne par cache khud invalid ho jata hai.

---

## 6. Design parameters (Hashmi qalam)

`tools/hashmi_engine.py` → `class Qalam`:

| Parameter | Value | Matlab |
|---|---|---|
| `spacing` | 18.5 units | points ke darmiyan faasla |
| `detail_bias` | 3.2 | curvature par kitna points |
| `sigma` | 1.70 units | hand smoothing |
| `weight` | +2.2 units | ink gain |
| `contrast` | 6.0 units | nib ka directional contrast |
| `nib_angle` | 66° | qalam ka zawiya |
| `corner_thresh` | 50° | corner detection |
| `tip_pull` | 0.30 | nok ko kitna sharp rakhein |

---

## 7. Imaandaari ki baat (Honest note on origin)

Yeh font reference ke **usi Nastaleeq letterform** ko dobara likh kar banaya gaya
hai — maksad hi yahi tha ke text bilkul waisa hi dikhe. Is liye:

- outlines **naye** hain (apni sampling, apni smoothing, apna nib model, apni
  spline encoding) — reference ki koi outline data copy nahi hui,
- lekin **design** kisi nayi, mustaqil typeface ki tarah bilkul naya nahi —
  yeh usi calligraphic letterform ka redraw hai,
- Nastaleeq ki calligraphic tradition aur reference face ke musannif ka ehsaan
  maana gaya hai. Reference face *Jameel Noori Nastaleeq* ka naam us ke
  asal maalik ka hai; yeh repo usay sirf side-by-side comparison ke liye use
  karta hai.

Agar aap isay kisi commercial product mein bundle karna chahte hain to pehle
reference face ki licensing khud check kar lein.

---

## 8. Numbers ka matlab (What the numbers mean)

Kai baar numbers dekh kar confusion hoti hai — yahan saaf tafseel hai:

| Number | Kya hai |
|---|---|
| **19,658** | font mein **glyphs** (yahi reference font mein bhi hain — barabar) |
| **352** | mapped characters (code points) |
| **79,260 → 79,256** | contours: reference mein kitne the → Hashmi mein kitne re-draw hue |
| **3,556,636 → 5,699,174** | total **points** (coordinate points) saare glyphs mein |
| **107,878** | layout tables (GSUB/GPOS/GDEF) mein glyph **references** jo naye naamon par re-point hue |

Yani glyph count **19,658 hi hai — ek bhi glyph "extra" add nahi hua**.
Jo bare numbers hain (5.7 million, 1,07,878) wo *points* aur *references* hain,
glyphs nahi. Points barhne ki wajah: Hashmi apni sampling par har curve ko
denser points se likhta hai (smoother curves), is liye file 11 MB se 21.5 MB
ho gayi.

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

| Measure | Result | Matlab |
|---|---|---|
| Character coverage | **100%** (352/352) | reference ka har mapped character Hashmi mein bhi maujood hai |
| Identical word breaking | **100%** (12/12 lines) | shaped glyph run aur advance widths bilkul same — line wahi tootegi |
| Urdu letter shapes | **91.4%** mean, 92.0% median, 86.8% 10th percentile | har harf ki shakl ka ink overlap |
| Whole words | **84.0%** mean, 82.4% median | poore jumlon ka ink overlap (12 sample lines) |

Hisse ke hisab se (345 naape gaye characters):

- **243 / 345** characters 90% se ooper
- **52** characters 95% se ooper, **191** characters 90–95%
- sab se kam: `@` 61%, `M` 76%, `#` 77% — ye Latin/symbols hain, Urdu nahi;
  Urdu harfon mein sab se neeche `ق` 86%, `ا` 88%, `ر` 88% hain
- sab se zyada: `ے` 96%, `ب` 96%, `ھ` 95%, `ت` 95%, `ں` 95%
- harf ki bulbulein (counters), dots aur joints dono fonts mein saaf khuli hain

Word-level number (84%) kam is liye lagta hai kyunki IoU sakht naap hai: patli
stroke mein 1 pixel ka farq hi overlap gira deta hai. Badee ka nateeja:

- **layout 100% same** — jumla wahi jagah se tootta hai, word-spacing same
  (word ki ink bounding box taqreeban pixel-perfect: 650×100 vs 649×100),
  ink density bhi same (12.5% vs 12.8%),
- **shakl qareeb magar identical nahi** — curves, contrast aur stroke ka
  thora sa farq baqi hai. Yehi wajah hai ke 100% "same" dawa nahi karta.

Yeh naap dobara chalane ke liye:

```bash
python3 tools/similarity.py      # → analysis/similarity.json + analysis/similarity.png
```

![similarity](analysis/similarity.png)

---

## 11. Repository layout

```
Hashminastaleeq/
├── fonts/
│   ├── HashmiNastaleeq-Regular.ttf      ← the font
│   └── HashmiNastaleeq-Regular.woff2    ← web build
├── tools/                               ← font pipeline
│   ├── hashmi_engine.py
│   ├── build.py
│   ├── render.py
│   ├── probe.py
│   ├── verify.py
│   ├── ft_render.py
│   ├── specimen.py
│   └── requirements.txt
├── tester/                              ← React preview app
│   ├── src/
│   ├── index.html
│   └── vite.config.js
├── analysis/                            ← generated sheets + build report
│   ├── specimen.png                     ← specimen sheet
│   ├── compare.png                      ← our renderer: reference vs Hashmi
│   ├── compare_freetype.png             ← FreeType (browser-grade) comparison
│   ├── zoom.png                         ← large-size detail comparison
│   └── build_report.json
└── Jameel Noori Nastaleeq Regular.ttf   ← reference (for comparison only)
```

---

**Hashmi Nastaleeq** — free of charge for Urdu lovers. Use it, study it, share it.
