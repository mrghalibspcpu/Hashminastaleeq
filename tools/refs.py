"""Where the reference faces live.

The faces this project is measured against — Jameel Noori Nastaleeq, Jameel
Noori Nastaleeq Kasheeda, Al Qalam Quran Majeed Web and the uploaded Helvetica
zip — are **not** part of this repository.  They belong to their own authors,
their licences do not allow us to redistribute them, and they were only ever
used locally, side by side, to measure how far our own drawing is from them.

The measurements themselves are committed: `analysis/provenance.json`,
`analysis/similarity.json`, `analysis/kasheeda_similarity.json`,
`analysis/qalmi_similarity.json` and the sheets under `analysis/`.

To re-run a measurement, put the reference file back at the repository root
under its original name, or pass `--reference` / `--ref`.  `REFERENCE-FONTS.md`
lists the names and the sha256 of each one, so a fresh download can be checked
against the numbers that were actually measured.

Every tool calls `need()` before it opens a reference, so a missing file gives
one clear sentence instead of a traceback.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MESSAGE = (
    "reference font not found: {path}\n"
    "  Reference faces are not distributed with this repository "
    "(see REFERENCE-FONTS.md).\n"
    "  Put the file at that path, or pass the tool a --reference / --ref option."
)


def need(path):
    """Exit with a clear message when a reference font is absent."""
    if not os.path.exists(path):
        raise SystemExit(MESSAGE.format(path=path))
    return path
