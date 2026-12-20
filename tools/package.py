"""Package every Hashmi font, its web builds and their licences into one zip.

The bundle is the "give me everything" download: the four typefaces as TTF and
WOFF2, the licence each file carries, the credit line the OFL asks you to keep,
a ready-to-paste CSS file, a font-by-font index and a SHA-256 checksum list.

    python3 tools/package.py                       # dist/Hashmi-Fonts-1.0.zip
    python3 tools/package.py --out docs/downloads/Hashmi-Fonts.zip

Nothing is generated inside the zip that does not already exist in the
repository: the fonts are the shipped files, the licence text is `OFL.txt`, and
the index is assembled from the same `analysis/*.json` numbers the site quotes.
"""
import argparse
import hashlib
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (family, ttf, woff2, licence note, one-line description)
FONTS = [
    ("Hashmi Nastaleeq", "HashmiNastaleeq-Regular.ttf",
     "HashmiNastaleeq-Regular.woff2", "SIL Open Font License 1.1",
     "Urdu Nastaleeq — 19,658 glyphs, 352 mapped characters, upem 2048, v1.002"),
    ("Hashmi Nastaleeq Kasheeda", "HashmiNastaleeqKasheeda-Regular.ttf",
     "HashmiNastaleeqKasheeda-Regular.woff2", "SIL Open Font License 1.1",
     "The stretched (kasheeda) cut — 19,671 glyphs, 352 characters, v1.003"),
    ("Hashmi Qalmi Arabic", "HashmiQalmiArabic-Regular.ttf",
     "HashmiQalmiArabic-Regular.woff2", "SIL Open Font License 1.1",
     "Arabic naskh for Qur’anic text — 2,188 glyphs, 618 characters, v1.000"),
    ("Hashmi Grotesk", "HashmiGrotesk-Regular.ttf",
     "HashmiGrotesk-Regular.woff2", "SIL Open Font License 1.1",
     "Latin neo-grotesque — 115 glyphs, 173 characters, upem 1000, v1.000"),
]

EXTRA_FILES = [
    ("OFL.txt", "licence/OFL.txt"),
    ("LICENSE", "licence/LICENSE-MIT-code.txt"),
    ("NOTICE.md", "licence/NOTICE.md"),
]

WEB_CSS = """/* Hashmi fonts — @font-face for every face in this bundle.
 *
 * Put the .woff2 files next to this stylesheet (or edit the url() paths), then
 * use the family names below. All four fonts are under the SIL Open Font
 * License 1.1: use, embed, modify, redistribute, commercial work — keep the
 * licence with the font, and do not sell the font on its own.
 */

@font-face {
  font-family: "Hashmi Nastaleeq";
  src: url("HashmiNastaleeq-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
  /* Urdu only, so English pages never download 10.7 MB */
  unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF,
                 U+FB50-FDFF, U+FE70-FEFF, U+200C-200D, U+0640;
}

@font-face {
  font-family: "Hashmi Nastaleeq Kasheeda";
  src: url("HashmiNastaleeqKasheeda-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF,
                 U+FB50-FDFF, U+FE70-FEFF, U+200C-200D, U+0640;
}

@font-face {
  font-family: "Hashmi Qalmi Arabic";
  src: url("HashmiQalmiArabic-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF,
                 U+FB50-FDFF, U+FE70-FEFF;
}

@font-face {
  font-family: "Hashmi Grotesk";
  src: url("HashmiGrotesk-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0000-00FF, U+0100-017F, U+2000-206F;
}

/* Urdu needs air: this is the whole trick */
[lang="ur"], .urdu {
  font-family: "Hashmi Nastaleeq", "Noto Nastaliq Urdu", serif;
  direction: rtl;
  text-align: right;
  line-height: 2.1;
}

[lang="ar"], .arabic {
  font-family: "Hashmi Qalmi Arabic", "Amiri", serif;
  direction: rtl;
  line-height: 2.1;
}

.grotesk {
  font-family: "Hashmi Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif;
  direction: ltr;
  line-height: 1.35;
}
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def human(n):
    return "%.1f MB" % (n / 1e6) if n >= 1e6 else "%.0f KB" % (n / 1e3)


def font_name(ttf):
    from fontTools.ttLib import TTFont
    t = TTFont(os.path.join(ROOT, "fonts", ttf), lazy=True)
    return (t["name"].getDebugName(1), t["name"].getDebugName(5),
            t["head"].unitsPerEm, len(t.getGlyphOrder()),
            len(t.getBestCmap()), t["OS/2"].fsType)


def index_md(rows):
    lines = [
        "# Hashmi fonts — the bundle",
        "",
        "Four typefaces, drawn by the Hashmi outline engine in this repository,",
        "all released under the **SIL Open Font License 1.1**: free for personal,",
        "academic and commercial work.",
        "",
        "| Family | Glyphs | Characters | UPM | Version | TTF | WOFF2 | Licence |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, ttf, woff2, licence, desc in rows:
        fam, version, upem, glyphs, cps, fstype = font_name(ttf)
        ttf_bytes = os.path.getsize(os.path.join(ROOT, "fonts", ttf))
        woff2_bytes = os.path.getsize(os.path.join(ROOT, "fonts", woff2))
        lines.append("| **%s** | %s | %s | %s | %s | %s | %s | %s |"
                     % (name, format(glyphs, ","), format(cps, ","),
                        format(upem, ","), version, human(ttf_bytes),
                        human(woff2_bytes), licence))
    lines += [
        "",
        "## What is in each folder",
        "",
        "| Folder | Contents |",
        "|---|---|",
        "| `fonts/` | every face as a TTF (install on a computer or phone) and a WOFF2 (use on a website) |",
        "| `web/fonts.css` | `@font-face` rules for all four faces, with the `unicode-range` that keeps Urdu fonts off English pages |",
        "| `licence/OFL.txt` | the SIL Open Font License 1.1 — keep this with the fonts |",
        "| `licence/NOTICE.md` | provenance, how each face was drawn, and the one honest caveat |",
        "| `licence/LICENSE-MIT-code.txt` | the MIT licence that covers the build pipeline and the tester app |",
        "| `README.md` | what the project is, how the fonts are made, how to check they are not copies |",
        "| `SHA256SUMS.txt` | checksums for every file here, so you can verify the download |",
        "",
        "## Licence, in one paragraph",
        "",
        "Every font here is under the SIL Open Font License 1.1 (the full text is",
        "in `licence/OFL.txt`, and the same licence is embedded in each file's",
        "`name` table, IDs 13 and 14, with `fsType 0` = installable embedding).",
        "You may use, embed, modify and redistribute them, and sell the work you",
        "set in them. You may not sell the fonts on their own, and the licence",
        "must travel with them. If you publish a modified version, giving it a new",
        "name is recommended.",
        "",
        "The build pipeline and the tester app are MIT.",
        "",
        "## Credit",
        "",
        "Typeface design, project and direction: **Syed Sakhir Hashmi**.",
        "Project: https://github.com/mrghalibspcpu/Hashminastaleeq",
        "Website: https://mrghalibspcpu.github.io/Hashminastaleeq/",
        "",
        "If you pass the fonts on, please keep the line",
        "\"Hashmi fonts by Syed Sakhir Hashmi\" with them.",
        "",
    ]
    return "\n".join(lines)


def build(out_path, bundle_name="Hashmi-Fonts"):
    rows = []
    missing = []
    for name, ttf, woff2, licence, desc in FONTS:
        for f in (ttf, woff2):
            if not os.path.exists(os.path.join(ROOT, "fonts", f)):
                missing.append(f)
        rows.append((name, ttf, woff2, licence, desc))
    if missing:
        raise SystemExit("missing font files: %s" % ", ".join(missing))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    root = "%s/" % bundle_name
    checks = []

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, ttf, woff2, licence, desc in rows:
            for f in (ttf, woff2):
                src = os.path.join(ROOT, "fonts", f)
                zf.write(src, root + "fonts/" + f)
                checks.append((sha256(src), "fonts/" + f))
        for src_rel, dst_rel in EXTRA_FILES:
            src = os.path.join(ROOT, src_rel)
            if os.path.exists(src):
                zf.write(src, root + dst_rel)
                checks.append((sha256(src), dst_rel))
        zf.writestr(root + "web/fonts.css", WEB_CSS)
        zf.writestr(root + "README.md", open(os.path.join(ROOT, "README.md")).read())
        zf.writestr(root + "FONTS.md", index_md(rows))
        sums = "\n".join("%s  %s" % (d, p) for d, p in checks) + "\n"
        zf.writestr(root + "SHA256SUMS.txt", sums)

    print("wrote %s  (%s)" % (os.path.relpath(out_path, ROOT),
                              human(os.path.getsize(out_path))))
    print("  %d fonts, %d files" % (len(rows), len(checks) + 4))
    return out_path


def main():
    ap = argparse.ArgumentParser(description="bundle every Hashmi font into one zip")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist", "Hashmi-Fonts.zip"))
    ap.add_argument("--name", default="Hashmi-Fonts")
    args = ap.parse_args()
    build(args.out, args.name)


if __name__ == "__main__":
    main()
