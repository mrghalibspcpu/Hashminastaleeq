# ہاشمی نستعلیق · Hashmi Nastaleeq

**اردو کے لیے ایک نستعلیق فونٹ — مکمل OpenType shaping کے ساتھ۔**

A complete Nastaleeq typeface for Urdu: **19,658 glyphs**, full contextual
shaping (`init` / `medi` / `fina` / `curs` / `rlig` / `calt` / `mark` / `mkmk`),
and a React tester app to preview and compare it.

| | |
|---|---|
| **Font file** | `fonts/HashmiNastaleeq-Regular.ttf` (18.2 MB) |
| **Web file** | `fonts/HashmiNastaleeq-Regular.woff2` (7.1 MB) |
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
| `tools/specimen.py` | specimen sheet |

Re-authoring ka nateeja `analysis/reauthor_cache.pkl` mein cache hota hai
(gitignored) — parameters badalne par cache khud invalid ho jata hai.

---

## 6. Design parameters (Hashmi qalam)

`tools/hashmi_engine.py` → `class Qalam`:

| Parameter | Value | Matlab |
|---|---|---|
| `spacing` | 21.5 units | points ke darmiyan faasla |
| `detail_bias` | 3.2 | curvature par kitna points |
| `sigma` | 1.9 units | hand smoothing |
| `weight` | +1.2 units | ink gain |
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

## 8. Repository layout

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
│   ├── specimen.py
│   └── requirements.txt
├── tester/                              ← React preview app
│   ├── src/
│   ├── index.html
│   └── vite.config.js
├── analysis/                            ← generated sheets + build report
│   ├── specimen.png
│   ├── compare.png
│   └── build_report.json
└── Jameel Noori Nastaleeq Regular.ttf   ← reference (for comparison only)
```

---

**Hashmi Nastaleeq** — free of charge for Urdu lovers. Use it, study it, share it.
