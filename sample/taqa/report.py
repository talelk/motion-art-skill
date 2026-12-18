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
import pages  # noqa: E402

LOCALE, NAME = "fr-FR", "TaqaMorocco"
mdh = lambda *columns: ("DIVIDE ( " + " + ".join(f"SUM ( Comptes[{c} kDH] )" for c in columns) + ", 1000 )", "#,0")
cost = lambda *columns: ("DIVIDE ( 0 - " + " - ".join(f"SUM ( Comptes[{c} kDH] )" for c in columns) + ", 1000 )", "#,0")
before = lambda measure: (f"VAR __a = [An] RETURN CALCULATE ( [{measure}], Comptes[Année] = __a - 1 )", "#,0")
base.MEASURES = MEASURES = {
    "Comptes": {
        "An": ("SELECTEDVALUE ( Comptes[Année], 2025 )", "0"),
        "Frais de puissance": mdh("Puissance"), "Frais énergie": mdh("Énergie"), "Autres ventes": mdh("Autres revenus"), "CA": mdh("Chiffre affaires"), "Reprises et divers": mdh("Reprises", "Autres produits"),
        "Achats et charges": mdh("Achats"), "Salaires": mdh("Personnel"), "Amortissements": mdh("Dotations"), "Impôts et taxes": mdh("Impots", "Taxes"), "Frais financiers": cost("Financier", "Non courant"),
        "Part des minoritaires": mdh("Minoritaires"), "Résultat net": mdh("Part groupe"), "EBITDA": mdh("Ebitda"), "Résultat exploitation": mdh("Exploitation"),
        "Marge exploitation": ("DIVIDE ( [Résultat exploitation], [CA] )", "0.0%"), "CA avant": before("CA"), "EBITDA avant": before("EBITDA"), "Marge avant": before("Marge exploitation")},
    "Etapes": {"Pas": ("SELECTEDVALUE ( Etapes[N], 4 )", "0")},
    "Technologies": {
        "Capacité 2030": ("SUM ( Technologies[MW 2030] )", "#,0"), "Capacité affichée": ("VAR __p = [Pas] RETURN SUMX ( FILTER ( Technologies, Technologies[Rang] <= __p ), Technologies[MW 2030] )", "#,0"),
        "Capacité actuelle": ("SUMX ( FILTER ( ALL ( Technologies ), Technologies[Rang] = 1 ), Technologies[MW 2030] )", "#,0"), "Multiple": ("DIVIDE ( [Capacité affichée], [Capacité actuelle] )", "0.0")},
    "Renouvelables": {"GW prévus": ("DIVIDE ( SUM ( Renouvelables[MW prévus] ), 1000 )", "0.00"), "Barre GW": ("[GW prévus]", "0.00"), "Part du renouvelable": ("DIVIDE ( [GW prévus], SUMX ( ALL ( Renouvelables ), [GW prévus] ) )", "0%")},
    "Metiers": {"Investissement": ("SUM ( Metiers[Md DH] )", "0.0")},
    "Projets": {"Nombre de projets": ("COUNTROWS ( Projets )", "0"), "Capacité projet": ("SUM ( Projets[Taille] )", "#,0"), "Étape atteinte": ("SUM ( Projets[Niveau] )", "0")},
    "Periodes": {
        "Disponibilité": ("SUM ( Periodes[Globale] )", "0.0"), "Disponibilité 1 à 4": ("SUM ( Periodes[Unités 1 à 4] )", "0.0"), "Disponibilité 5 et 6": ("SUM ( Periodes[Unités 5 et 6] )", "0.0"), "Production": ("SUM ( Periodes[GWh] )", "#,0"),
        "Production annuelle": ('IF ( SELECTEDVALUE ( Periodes[Période] ) = "S1 2026", BLANK (), [Production] )', "#,0"), "Jours équivalents": ("( 1 - DIVIDE ( [Disponibilité], 100 ) ) * SUM ( Periodes[Jours] )", "0"),
        "Taux utilisation": ("DIVIDE ( 1000 * [Production], 2056 * 24 * SUM ( Periodes[Jours] ) )", "0.0%")},
    "Arrets": {"Jours arrêt": ('VAR __d = SUM ( Arrets[Durée] ) RETURN IF ( ISBLANK ( COUNTROWS ( Arrets ) ), BLANK (), IF ( ISBLANK ( __d ), "non précisé", "" & __d ) )', None)},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Comptes", "Année"), ("Arrets", "Unité"), ("Unites", "Numéro"), ("Etapes", "N")}

if __name__ == "__main__":
    base.build_edition(NAME, "Light", design=pages.pages, visuals=(), culture=LOCALE, data=("blue", "teal", "sky", "warm", "subtle", "ice"))
