"""Warda, version 2 : la table. PBIP modifiable, en français, sans visuel personnalisé. Lancer : python3 sample/warda2/report.py

Les chiffres et les mesures sont ceux de sample/warda, lus par import : rien n'est recopié. Les données sont fictives, sauf quatre repères publiés.
Un seul thème : la nappe rouge, la farine et la lumière sont l'image elle-même. Une version sombre serait une autre table.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "warda"
sys.path[:0] = [str(HERE.parent), str(V1)]
sys.path.append(str(HERE))
import build as base  # noqa: E402

_spec = importlib.util.spec_from_file_location("warda_v1", V1 / "report.py")
v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v1)  # donne les tables, les mesures, les contrôles et les nombres visibles
import kit  # noqa: E402
import system  # noqa: E402

kit.dress(HERE, "en-US")  # avant les modules qui lisent les couleurs
system.WRAP["i"] = 'SUBSTITUTE ( FORMAT ( 0 + ( {} ), "#,0", "en-US" ), ",", "\u00a0" )'
import cuisine  # noqa: E402
import ecrans  # noqa: E402
import generator  # noqa: E402

LOCALE, NAME = "fr-FR", "WardaDeskV2"
TABLES = {**v1.TABLES, **ecrans.TABLES}
MEASURES = {**{t: v1.MEASURES[t] for t in ("Ventes", "Rayon")}, "Plan": {**v1.MEASURES["Plan"], **ecrans.ramadan.SEPT}, "Desk": {**{k: (v, None) for k, v in {**ecrans.CARDS, **ecrans.COLORS}.items()}, "Desk style": (kit.style(cuisine.CSS), None)}}
MODEL = generator.Model(TABLES, MEASURES, v1.RELATIONSHIPS, base.VISIBLE_NUMBERS, checks=base.CHECKS)
RELATIONSHIPS = MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, ecrans.pages, LOCALE, data=("red", "gold", "old-gold", "green", "amber", "durum"))
