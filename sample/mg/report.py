"""Build the Magasin Général report as an editable PBIP, in French, from published figures and without custom visuals. Run: python3 sample/mg/report.py"""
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

YEARS = list(data.NET)
base.MEASURES = MEASURES = {
    "Trimestre": {
        "Ventes": ("SUM ( Trimestre[Revenus] )", "#,0"), "Barre ventes": ("[Ventes]", "#,0"), "Sur un an": ("IF ( NOT ISBLANK ( SUM ( Trimestre[Revenus avant] ) ), DIVIDE ( [Ventes], SUM ( Trimestre[Revenus avant] ) ) - 1 )", "+0.0 %;-0.0 %"),
        "Taux de marge": ("1 - DIVIDE ( SUM ( Trimestre[Achats vendus] ), [Ventes] )", "0.0 %"), "Personnes employées": ("SUM ( Trimestre[Personnes] )", "#,0")},
    "Exercice": {"Résultat": ("SUM ( Exercice[Solde net] )", "#,0")},
    "Ligne": {f"Compte {y}": (f"SUM ( Ligne[Exercice {y}] )", "#,0") for y in YEARS},
    "Bilan": {f"Solde {y}": (f"SUM ( Bilan[Fin {y}] )", "#,0") for y in data.DEBT},
    "Mouvement": {"Nombre de mouvements": ('SUMX ( Mouvement, IF ( Mouvement[Sens] = "Fermeture", -1, 1 ) )', "+0;-0")},
    # Hypothesis on the year 2025: suppliers give a few days less. Purchases include tax at the published TTC / HT ratio of the sales.
    "Jours": {"Jours de délai perdus": ("SELECTEDVALUE ( Jours[Jours perdus], 10 )", "0"), "Achats par jour": (f"{data.COST} * 1255691 / 1161085 / 360", "#,0"),
              "Coût de la dette": (f'DIVIDE ( {data.CHARGES}, SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = "2024" || Dette[Fin] = "2025" ), Dette[Banques] ) / 2 )', "0.0 %")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Jours", "Jours perdus"), ("Ligne", "Rang ligne"), ("Bilan", "Rang bilan"), ("Mouvement", "Rang mouvement")}
NAME = "MagasinGeneral"

if __name__ == "__main__":
    base.build_edition(NAME, "Light", deck="design", design=pages.pages, visuals=(), culture="fr-FR", data=("red", "blue", "orange", "yellow", "green", "ink"))
