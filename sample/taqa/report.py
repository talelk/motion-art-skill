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
        "Achats et charges": mdh("Achats"), "Salaires": mdh("Personnel"), "Amortissements": mdh("Dotations"), "Taxes d'exploitation": mdh("Taxes"), "Frais financiers": cost("Financier", "Non courant"),
        "Part des minoritaires": mdh("Minoritaires"), "Résultat net": mdh("Part groupe"), "EBITDA": mdh("Ebitda"), "Résultat exploitation": mdh("Exploitation"),
        "Marge exploitation": ("DIVIDE ( [Résultat exploitation], [CA] )", "0.0%"), "CA avant": before("CA"), "EBITDA avant": before("EBITDA"), "Marge avant": before("Marge exploitation")},
    "Recit": {"Chapitre choisi": ("SELECTEDVALUE ( Recit[Numero], 0 )", "0")},
    "Points": {"GW du bloc": ("DIVIDE ( SUM ( Points[MW] ), 1000 )", "0.0"), "Barre du bloc": ("[GW du bloc]", "0.0")},
    "Depart": {"Année de départ": (f"SELECTEDVALUE ( Depart[Depuis], {data.YEARS[0]} )", "0"), **{name: (f"VAR __a = [Année de départ] RETURN CALCULATE ( [{what}], Comptes[Année] = __a )", fmt) for name, what, fmt in (("Résultat de départ", "Résultat exploitation", "#,0"), ("Marge de départ", "Marge exploitation", "0.0%"))}},
    # L'arrivée garde une seule année, même quand le choix est effacé.
    # Le signe suit l'effet sur le résultat : une charge compte en négatif. Les six postes redonnent le résultat d'exploitation publié.
    "Causes": {
        "Niveau": ("SWITCH ( SELECTEDVALUE ( Causes[Numéro cause] ), 1, [Frais énergie] - [Achats et charges], 2, [Frais de puissance], 3, [Autres ventes] + [Reprises et divers], 4, 0 - [Amortissements], 5, 0 - [Salaires], 6, 0 - [Taxes d'exploitation] )", "#,0"),
        "Niveau de départ": ("VAR __a = [Année de départ] RETURN CALCULATE ( [Niveau], Comptes[Année] = __a )", "#,0"), "Niveau d'arrivée": ("VAR __b = [An] RETURN CALCULATE ( [Niveau], Comptes[Année] = __b )", "#,0"),
        **{name: (f"VAR __b = [An] RETURN CALCULATE ( [{what}], Comptes[Année] = __b )", fmt) for name, what, fmt in (("Résultat d'arrivée", "Résultat exploitation", "#,0"), ("Marge d'arrivée", "Marge exploitation", "0.0%"), ("EBITDA choisi", "EBITDA", "#,0"))},
        "Effet": ("[Niveau d'arrivée] - [Niveau de départ]", "+#,0;-#,0;0"), "Effet arrondi": ("ROUND ( [Effet], 0 )", "+#,0;-#,0;0"), "Ampleur": ("ABS ( [Effet] )", "#,0"),
        "Rang de la cause": ("VAR __e = [Effet] VAR __k = SELECTEDVALUE ( Causes[Numéro cause] ) RETURN 1 + COUNTROWS ( FILTER ( ALL ( Causes ), [Effet] < __e || [Effet] = __e && Causes[Numéro cause] < __k ) )", "0")},
    "Objectifs": {
        "Objectif choisi": (f"SELECTEDVALUE ( Objectifs[Objectif], {data.GOALS[1]} )", "0"), "Écart à l'objectif": ("[Objectif choisi] - [Disponibilité]", "0.0"),
        "GWh gagnés": ("DIVIDE ( [Production], [Disponibilité] ) * [Écart à l'objectif]", "#,0"), "Jours gagnés": ("DIVIDE ( [Écart à l'objectif], 100 ) * SUM ( Periodes[Jours] )", "0.0")},
    "Etapes": {"Pas": ("SELECTEDVALUE ( Etapes[N], 4 )", "0")},
    "Technologies": {
        "Capacité 2030": ("SUM ( Technologies[MW 2030] )", "#,0"), "Capacité affichée": ("VAR __p = [Pas] RETURN SUMX ( FILTER ( Technologies, Technologies[Rang] <= __p ), Technologies[MW 2030] )", "#,0"),
        "Capacité actuelle": ("SUMX ( FILTER ( ALL ( Technologies ), Technologies[Rang] = 1 ), Technologies[MW 2030] )", "#,0"), "Multiple": ("DIVIDE ( [Capacité affichée], [Capacité actuelle] )", "0.0")},
    "Renouvelables": {"GW prévus": ("DIVIDE ( SUM ( Renouvelables[MW prévus] ), 1000 )", "0.00"), "Barre GW": ("[GW prévus]", "0.00"), "Part du renouvelable": ("DIVIDE ( [GW prévus], SUMX ( ALL ( Renouvelables ), [GW prévus] ) )", "0%")},
    "Metiers": {"Investissement": ("SUM ( Metiers[Md DH] )", "0.0")},
    "Projets": {"Nombre de projets": ("COUNTROWS ( Projets )", "0"), "Capacité projet": ("SUM ( Projets[Taille] )", "#,0"), "Étape atteinte": ("SUM ( Projets[Niveau] )", "0")},
    "Periodes": {
        "Période choisie": ("SELECTEDVALUE ( Periodes[Période], \"2025\" )", None),
        "Disponibilité": ("SUM ( Periodes[Globale] )", "0.0"), "Disponibilité 1 à 4": ("SUM ( Periodes[Unités 1 à 4] )", "0.0"), "Disponibilité 5 et 6": ("SUM ( Periodes[Unités 5 et 6] )", "0.0"), "Production": ("SUM ( Periodes[GWh] )", "#,0"),
        "Production annuelle": ('IF ( SELECTEDVALUE ( Periodes[Période] ) = "S1 2026", BLANK (), [Production] )', "#,0"), "Jours équivalents": ("( 1 - DIVIDE ( [Disponibilité], 100 ) ) * SUM ( Periodes[Jours] )", "0"),
        "Taux utilisation": ("DIVIDE ( 1000 * [Production], 2056 * 24 * SUM ( Periodes[Jours] ) )", "0.0%")},
    "Arrets": {"Jours arrêt": ('VAR __d = SUM ( Arrets[Durée] ) RETURN IF ( ISBLANK ( COUNTROWS ( Arrets ) ), BLANK (), IF ( ISBLANK ( __d ), "non précisé", "" & __d ) )', None)},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Comptes", "Année"), ("Arrets", "Unité"), ("Unites", "Numéro"), ("Etapes", "N"), ("Recit", "Numero"), ("Depart", "Depuis"), ("Objectifs", "Objectif"), ("Causes", "Numéro cause")}

base.NOTES = {
    "Effet": "Variation du poste entre l'année de départ et l'année choisie, au signe de son effet sur le résultat d'exploitation. La somme des six postes redonne la variation publiée, à l'arrondi près.",
    "Niveau": "Contribution du poste au résultat d'exploitation : positive pour un revenu, négative pour une charge.",
    "GWh gagnés": "Calcul : production de la période divisée par sa disponibilité, multipliée par les points à gagner. Suppose la même production par point.",
    "Jours gagnés": "Calcul : points de disponibilité à gagner, en jours de marche par unité.",
    "Jours équivalents": "Calcul : (1 - disponibilité) x jours de la période. Moyenne par unité.",
    "Taux utilisation": "Calcul : production divisée par 2 056 MW x 24 h x jours.",
    "GW du bloc": "Capacité arrondie à 100 MW, un point par tranche.",
    "Card recit": "Image SVG. Quatre-vingt-six points, positions lues dans la table Points. Un choix de chapitre les fait partir du chapitre précédent.",
    "Card resultats": "Image SVG. Cascade entre les deux années choisies, phrases comprises.",
}

if __name__ == "__main__":
    base.build_edition(NAME, "Light", design=pages.pages, visuals=(), culture=LOCALE, data=("blue", "teal", "sky", "warm", "subtle", "ice"))
