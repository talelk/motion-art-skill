"""Magasin Général, version 2, en PBIP modifiable, sans visuel personnalisé. Lancer : python3 sample/mg2/report.py

Mêmes chiffres que sample/mg (data.py), redessinés en papier découpé. Un seul thème, voir vues.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mg"), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402

kit.dress(HERE, "fr-FR")  # avant les modules qui lisent les couleurs
import data  # noqa: E402
import generator  # noqa: E402
import mesures  # noqa: E402
import vues  # noqa: E402

LOCALE, NAME = "fr-FR", "MagasinGeneralV2"
USED = {**mesures.MEASURES, "Desk": {**{k: (v, None) for k, v in {**vues.CARDS, **vues.COLORS}.items()}, "Desk style": (kit.style(), None)}}
MODEL = generator.Model({t: v for t, v in data.TABLES.items() if t != "Barre"}, USED, data.RELATIONSHIPS, mesures.VISIBLE, checks=mesures.CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, vues.pages, LOCALE, data=("red", "blue", "orange", "yellow", "green", "ink"))
