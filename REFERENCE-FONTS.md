# Reference faces — where they are, and why they are not here

The Hashmi fonts were measured against other people's typefaces, side by side,
to see how close the drawing is. Those reference faces are **not part of this
repository**. They belong to their own authors, they are not ours to
redistribute, and no part of any of them is contained in the fonts we ship.

They were removed from the repository on 2026-12-20. What stays is the
*evidence*: every number that was measured against them is committed.

## What was used, and its fingerprint

| File | Used to measure | Bytes | sha256 (recorded in `analysis/provenance.json`) |
|---|---|---|---|
| `Jameel Noori Nastaleeq Regular.ttf` | Hashmi Nastaleeq | 10,784,980 | `39c54f1646a6a4f68408f3a26400e457…` |
| `Jameel-Noori-Nastaleeq-Kasheeda.ttf` | Hashmi Nastaleeq Kasheeda | 10,109,628 | `401bd13f3c5f9278fe54fa22e3177a20…` |
| `Al Qalam Quran Majeed Web.ttf` | Hashmi Qalmi Arabic | 878,824 | `25197d7254eae3c449d637f5d162c205…` |
| `Helvetica-BF6a1d3eb74f83d.ttf` (inside the uploaded `helvetica-sans-serif-font.zip`) | Hashmi Grotesk | 26,008 | `21dbdee73e6c2a3960369b8812b02793…` |

The full sha256 of each file is in `analysis/provenance.json`, next to the byte
count, glyph count and table list that were read from it.

## What is committed instead

| Where | What it holds |
|---|---|
| `analysis/provenance.json` | per face: our file vs the reference — sizes, glyphs, mapped characters, points, contours, tables, how many outlines are byte-identical (zero), shared glyph names, equal advances |
| `analysis/similarity.json`, `kasheeda_similarity.json`, `qalmi_similarity.json`, `grotesk_similarity.json` | the same measurements the README quotes |
| `analysis/compare*.png`, `zoom*.png`, `diff*.png` | the comparison sheets themselves — reference above, Hashmi below |
| `docs/proof.html`, README §5, §10–12b | the published numbers, with the method that produced them |

## Re-running a measurement

The reference names above are still the defaults in the tools, so a local copy
at the repository root is all that is needed:

```bash
# put the file back under its original name at the repository root, then
python3 tools/provenance.py                 # identical-outline audit
python3 tools/similarity.py                 # coverage / advances / ink overlap
python3 tools/verify.py                     # parity + comparison sheet
```

Every tool also takes an explicit path, which is what you want if the file
lives somewhere else:

```bash
python3 tools/build.py --reference "/path/to/Jameel Noori Nastaleeq Regular.ttf"
python3 tools/similarity.py --ref "/path/to/Jameel Noori Nastaleeq Regular.ttf"
python3 tools/evidence.py --ref "/path/to/Jameel Noori Nastaleeq Regular.ttf"
python3 tools/tune.py probe
```

`tools/refs.py` holds the one error message you will see when a reference file
is missing. Nothing is downloaded automatically, and none of these files are
ever written into a font, a ZIP or the website.

The `tester/` app copies the references into `tester/dist/fonts/` when they are
present and simply shows a note in the comparison column when they are not.

## Licence

Reference faces keep their own terms. Their names appear here for
identification and comparison only; no trademark right or font licence is
claimed, and none of their outlines, tables or glyph names were copied into the
Hashmi fonts (see `NOTICE.md` and §7 of the README).
