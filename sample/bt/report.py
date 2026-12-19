"""Rapport de démonstration Banque de Tunisie, en PBIP modifiable. Lancer : python3 sample/bt/report.py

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

LOCALE, NAME = "fr-FR", "BanqueTunisie"
mdt = lambda column: (f"DIVIDE ( SUM ( Comptes[{column} kTND] ), 1000 )", "#,0")
before = lambda measure: (f"VAR __a = [An] RETURN CALCULATE ( [{measure}], Comptes[Année] = __a - 1 )", "#,0")
line = lambda *values: ("SWITCH ( SELECTEDVALUE ( Lignes[N] ), " + ", ".join(f"{i}, {v}" for i, v in enumerate(values, 1)) + " )", "0.0")
# Simulateur : deux hypothèses sur la base 2025. Provisions, amortissements et autres produits restent ceux de 2025, l'impôt garde le taux effectif de 2025.
BASE = lambda column: f"CALCULATE ( [{column}], Comptes[Année] = 2025 )"
base.MEASURES = MEASURES = {
    "Comptes": {
        "An": ("SELECTEDVALUE ( Comptes[Année], 2025 )", "0"),
        **{k: mdt(c) for k, c in {"PNB": "PNB", "Marge intérêts": "Marge", "Commissions nettes": "Commissions", "Portefeuille commercial": "Commercial", "Portefeuille titres": "Titres", "Personnel": "Personnel", "Amortissements": "Amortissements",
                                   "Provisions": "Provisions", "Impôts": "Impots", "Résultat net": "Resultat", "Retraits DAB": "DAB", "Paiements carte": "Cartes"}.items()},
        "Frais généraux": ("DIVIDE ( SUM ( Comptes[Personnel kTND] ) + SUM ( Comptes[Exploitation kTND] ), 1000 )", "#,0"),
        "Fonctionnement": ("DIVIDE ( SUM ( Comptes[Exploitation kTND] ) + SUM ( Comptes[Amortissements kTND] ), 1000 )", "#,0"),
        "Autres gains": ("DIVIDE ( SUM ( Comptes[Autres produits kTND] ) + MAX ( 0, SUM ( Comptes[Gains ordinaires kTND] ) ), 1000 )", "0.0"),
        "Autres pertes": ("DIVIDE ( MAX ( 0, 0 - SUM ( Comptes[Gains ordinaires kTND] ) ) + MAX ( 0, 0 - SUM ( Comptes[Extraordinaire kTND] ) ), 1000 )", "0.0"),
        "Part résultat": ("DIVIDE ( [Résultat net], [PNB] )", "0.0%"),
        "Coefficient exploitation": ("DIVIDE ( [Frais généraux] + [Amortissements], [PNB] )", "0.0%"),
        "Part carte": ("DIVIDE ( [Paiements carte], [Paiements carte] + [Retraits DAB] )", "0.0%"),
        "PNB avant": before("PNB"), "Résultat avant": before("Résultat net"), "Coefficient avant": before("Coefficient exploitation"), "Cartes avant": before("Paiements carte")},
    "Postes": {
        "Montant": ("DIVIDE ( SUM ( Postes[Montant kTND] ), 1000 )", "#,0"), "Montant 2021": ("CALCULATE ( [Montant], Postes[Année] = 2021 )", "#,0"), "Montant 2024": ("CALCULATE ( [Montant], Postes[Année] = 2024 )", "#,0"), "Montant 2025": ("CALCULATE ( [Montant], Postes[Année] = 2025 )", "#,0"),
        "Évolution 4 ans": ("DIVIDE ( [Montant 2025], [Montant 2021] ) - 1", "+0%;-0%;0%"), "Évolution 1 an": ("DIVIDE ( [Montant 2025], [Montant 2024] ) - 1", "+0.0%;-0.0%;0.0%"),
        "Part 2025": ("DIVIDE ( [Montant 2025], SUMX ( ALL ( Postes[Poste] ), [Montant 2025] ) )", "0.0%"), "Barre part": ("[Part 2025]", "0%")},
    "Agences": {
        "Points": ("COUNTROWS ( Agences )", "#,0"), "Part réseau": ("DIVIDE ( [Points], COUNTROWS ( ALL ( Agences ) ) )", "0.0%"), "Barre points": ("[Points]", "#,0"),
        "Km moyen": ("DIVIDE ( SUM ( Agences[Km du siège] ), [Points] )", "0.0")},
    "Marge": {"Choix marge": ("SELECTEDVALUE ( Marge[Variation], -5 )", "+0;-0;0"), "Choix frais": ("SELECTEDVALUE ( Frais[Variation], 6 )", "+0;-0;0")},
    "Frais": {
        "Effet marge": (f"{BASE('Marge intérêts')} * [Choix marge] / 100", "+0.0;-0.0;0.0"), "Effet frais": (f"0 - {BASE('Frais généraux')} * [Choix frais] / 100", "+0.0;-0.0;0.0"),
        "Taux impôt": (f"VAR __i = {BASE('Impôts')} RETURN DIVIDE ( __i, __i + {BASE('Résultat net')} )", "0.0%"),
        "Résultat 2025": (BASE("Résultat net"), "0.0"), "Résultat simulé": ("[Résultat 2025] + ( [Effet marge] + [Effet frais] ) * ( 1 - [Taux impôt] )", "0.0"), "Écart résultat": ("[Résultat simulé] - [Résultat 2025]", "+0.0;-0.0;0.0"),
        "Coefficient simulé": (f"DIVIDE ( {BASE('Frais généraux')} - [Effet frais] + {BASE('Amortissements')}, {BASE('PNB')} + [Effet marge] )", "0.0%"),
        "Marge équilibre": (f"DIVIDE ( 0 - 100 * [Effet frais], {BASE('Marge intérêts')} )", "0.0")},
    "Lignes": {
        "Ligne 2025": line(BASE("Marge intérêts"), BASE("PNB"), BASE("Frais généraux"), BASE("Provisions"), BASE("Impôts"), "[Résultat 2025]"),
        "Ligne écart": (line("[Effet marge]", "[Effet marge]", "0 - [Effet frais]", "0", "( [Effet marge] + [Effet frais] ) * [Taux impôt]", "[Écart résultat]")[0], "+0.0;-0.0;0.0"),
        "Ligne simulée": ("[Ligne 2025] + [Ligne écart]", "0.0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Comptes", "Année"), ("Postes", "Année"), ("Marge", "Variation"), ("Frais", "Variation"), ("Lignes", "N"), ("Agences", "Km du siège")}
base.CHECKS = [("PNB 2025, MDT", "CALCULATE ( [PNB], Comptes[Année] = 2025 )", 531.7, .05), ("Résultat net 2025, MDT", "CALCULATE ( [Résultat net], Comptes[Année] = 2025 )", 190.3, .05),
               ("Coefficient d'exploitation 2025, %", "100 * CALCULATE ( [Coefficient exploitation], Comptes[Année] = 2025 )", 33.1, .06), ("Points de présence", "[Points]", 127)]  # Chiffres du rapport annuel 2025

if __name__ == "__main__":
    base.build_edition(NAME, "Light", design=pages.pages, visuals=(), culture=LOCALE)
