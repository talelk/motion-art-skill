"""Rapport Keyrus en PBIP modifiable, en français, d'après les chiffres publiés. Un visuel personnalisé dessine le nuage de lumière.

Empaqueter le visuel d'abord : cd visuals && node build.cjs keyrus. Puis : python3 sample/keyrus/report.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import build as base  # noqa: E402
import system  # noqa: E402

tokens = json.loads((HERE / "tokens.json").read_text())
system.TOKENS["type"], system.TOKENS["Light"], system.TOKENS["Dark"] = tokens["type"], tokens["colors"], tokens["colors"]
system.RADIUS.clear(); system.RADIUS.update(tokens["radius"])  # noqa: E702
import native  # noqa: E402

native.FIXED = tokens["colors"]
import data  # noqa: E402
import pages  # noqa: E402

base.MEASURES = MEASURES = {
    "Operation": {"CA publié": (f'IF ( ISBLANK ( SUM ( Operation[CA annuel] ) ), "n. p.", {pages.one("SUM ( Operation[CA annuel] )")} )', None)},
    "Semestre": {"Chiffre d'affaires": ('CALCULATE ( SUM ( Semestre[CA] ), Semestre[Segment] = "Groupe" )', "0.0")},
    "Zone": {"Croissance": ("SUM ( Zone[Variation] )", "+0.0;-0.0;0.0")},
    "Exercice": {"Marge courante": ("DIVIDE ( SUM ( Exercice[ROC annuel] ), SUM ( Exercice[CA annuel] ) )", "0.0 %")},
    "Desk": {**{k: (v, None) for k, v in {**pages.SCENES, **pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Zone", "Rang")}
NAME = "KeyrusDesk"
base.CHECKS = [("Chiffre d'affaires S1 2026, M€", "CALCULATE ( [Chiffre d'affaires], Semestre[Semestre] = \"2026 S1\" )", 170.2, .05)]  # Communiqués publiés

if __name__ == "__main__":
    base.build_edition(NAME, "Light", deck="design", design=pages.pages, visuals=("keyrus",), culture="fr-FR", data=("sky", "violet", "orange", "red", "muted", "line"))
