"""Build the SMART Tunisie report as an editable PBIP, in French, from published figures and without custom visuals. Run: python3 sample/smart/report.py"""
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
system.WRAP["i"] = 'SUBSTITUTE ( FORMAT ( 0 + ( {} ), "#,0", "en-US" ), ",", "\u00a0" )'
import native  # noqa: E402

native.FIXED = tokens["colors"]
import data  # noqa: E402
import pages  # noqa: E402

year = lambda y: f'CALCULATE ( SUM ( Compte[Dinars] ), ALL ( Choix ), Compte[Exercice choisi] = "{y}" ) / 1000'
brand = lambda y: f'CALCULATE ( SUM ( Marque[Achats marque] ), ALL ( Gamme ), Marque[Année gamme] = "{y}" )'
base.MEASURES = MEASURES = {
    "Trimestre": {
        "Ventes": ("SUM ( Trimestre[Revenus] )", "#,0"), "Barre ventes": ("[Ventes]", "#,0"), "Sur un an": ("IF ( NOT ISBLANK ( SUM ( Trimestre[Revenus avant] ) ), DIVIDE ( [Ventes], SUM ( Trimestre[Revenus avant] ) ) - 1 )", "+0.0 %;-0.0 %"),
        "Marge brute": ("IF ( NOT ISBLANK ( SUM ( Trimestre[Achats vendus] ) ), 1 - DIVIDE ( SUM ( Trimestre[Achats vendus] ), [Ventes] ) )", "0.0 %"),
        "Effectif": ("SUM ( Trimestre[Personnes] )", "#,0"), "Trésorerie nette": ("SUM ( Trimestre[Solde] )", "#,0")},
    "Compte": {**{f"Montant {y}": (year(y), "#,0") for y in data.ACCOUNTS}, "Evolution 2025": ("DIVIDE ( [Montant 2025], [Montant 2024] ) - 1", "+0.0 %;-0.0 %")},
    "Marque": {**{f"Marque {y}": (brand(y), "#,0") for y in data.MIX}, "Barre marque": ("SUM ( Marque[Achats marque] )", "#,0")},
    "Client": {"Part des clients": ("SUM ( Client[Part client] )", "0"), "Barre clients": ("[Part des clients]", "0")},
    # Hypothesis: the customers of 2025 pay a few days sooner. 1.1 is the tax factor of the prospectus formula.
    "Jours": {"Jours gagnés": ("SELECTEDVALUE ( Jours[Jours], 0 )", "0"), "Argent libéré": ('VAR __j = [Jours gagnés] RETURN CALCULATE ( SUM ( Cycle[Ventes nettes] ), Cycle[Fin] = "2025" ) * 1.1 / 360 * __j', "#,0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Jours", "Jours"), ("Compte", "Ordre")}
NAME = "SmartDesk"

if __name__ == "__main__":
    base.build_edition(NAME, "Light", deck="design", design=pages.pages, visuals=(), culture="fr-FR", data=("blue", "sky", "navy", "lime", "red", "amber"))
