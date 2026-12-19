"""Rapport de démonstration TAQA Morocco, en PBIP modifiable. Lancer : python3 sample/taqa/report.py

Reprend le générateur commun avec ses propres tables, mesures, couleurs et pages. Aucun visuel personnalisé : tout est natif ou SVG calculé en DAX.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import build as base  # noqa: E402
import kit  # noqa: E402

kit.dress(HERE, "fr-FR")  # before data and pages, which read the colours
import data  # noqa: E402
import figures  # noqa: E402
import pages  # noqa: E402

LOCALE, NAME = "fr-FR", "TaqaMorocco"
base.MEASURES = MEASURES = {
    **figures.MEASURES,
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = figures.VISIBLE_NUMBERS

base.NOTES, base.CHECKS = figures.NOTES, figures.CHECKS

if __name__ == "__main__":
    base.build_edition(NAME, "Light", design=pages.pages, visuals=(), culture=LOCALE, data=("blue", "teal", "sky", "warm", "subtle", "ice"))
