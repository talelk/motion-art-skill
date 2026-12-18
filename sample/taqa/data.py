"""Chiffres publiés par TAQA Morocco. Rien n'est inventé.

Comptes : comptes consolidés 2023, 2024 et 2025, compte de produits et charges et note sur le chiffre d'affaires, en milliers de dirhams.
EBITDA, disponibilité et production : présentations des résultats 2023, 2024, 2025 et du 30 juin 2026. La production 2022 est l'électricité vendue du rapport ESG 2024, série égale à la production publiée en 2023 et 2024.
Projets, capacités et avancement : présentation du 17 septembre 2026, pages 12 et 13, sauf mention contraire. Investissements : présentation du 1er avril 2026, page 5.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
MAP = json.loads((HERE / "map.json").read_text())
YEARS = [2022, 2023, 2024, 2025]
ACCOUNTS = {
    "Puissance": [4305345, 4251741, 4253642, 4004855], "Énergie": [8989049, 8579307, 6210959, 6240372], "Autres revenus": [309167, 359623, 413477, 392414], "Chiffre affaires": [13603562, 13190671, 10878079, 10637640],
    "Autres produits": [3037, 132, 7709, 11], "Reprises": [23903, 6711, 9144, 61066],
    "Achats": [9552546, 9315550, 7118616, 7125379], "Taxes": [24061, 24548, 23828, 24204], "Personnel": [300565, 295334, 285956, 293653], "Dotations": [840487, 854496, 833918, 812770],
    "Exploitation": [2912844, 2707587, 2632614, 2442711], "Financier": [-380910, -583606, -404313, -371286], "Non courant": [-85003, -98029, -131140, -86771], "Impots": [770293, 676729, 720085, 709819],
    "Consolidé": [1676638, 1349223, 1377076, 1274835], "Minoritaires": [373919, 311896, 324252, 294114], "Part groupe": [1302719, 1037327, 1052824, 980722], "Ebitda": [3730000, 3559000, 3454000, 3199000],
}

STEPS = ["1. Charbon", "2. Gaz", "3. Renouvelable", "4. Eau et réseau"]
# Étape d'affichage et capacité en MW, à 100 % des projets. Le charbon est la centrale en service.
TECHNOLOGIES = [("Charbon", 1, 2000), ("Gaz", 2, 1800), ("Renouvelable", 3, 4840)]
GREEN = [("Hydrogène vert", 2000), ("Ligne HVDC", 1200), ("Dessalement et transfert d'eau", 800), ("Projets loi 13-09", 840)]
BUSINESS = [("Dessalement", 24.8, "Mm³ par an"), ("Gaz", 15.5, "MW"), ("Hydrogène", None, "MW"), ("Renouvelable", 23.7, "MW"), ("Réseau", 43.5, "MW"), ("Transfert d'eau", 35.6, "Mm³ par an")]
# Métier, projet, capacité, étape atteinte sur cinq, avancement publié, latitude, longitude. Positions indicatives. Étapes : accord ou foncier, études, offres, contrats, chantier.
PROJECTS = [
    ("Dessalement", "Station de l'Oriental", 300, 3, "Offres de construction reçues", 35.12, -3.02), ("Dessalement", "Station de Tanger", 150, 3, "Offres de construction reçues", 35.77, -5.94),
    ("Dessalement", "Station de Souss-Massa", 350, 2, "Études finalisées", 29.72, -9.95), ("Dessalement", "Station de Guelmim", 50, 2, "Études finalisées", 29.10, -10.35), ("Dessalement", "Station de Tan-Tan", 50, 2, "Études finalisées", 28.48, -11.33),
    ("Gaz", "Tahaddart 1, reprise", 400, 1, "Acquisition à finaliser", 35.59, -5.98), ("Gaz", "Tahaddart 2 et 3", 1400, 3, "Offres de construction reçues", 35.50, -5.99),
    ("Hydrogène", "La Copa, renouvelable dédié", 2000, 1, "Foncier réservé", None, None),
    ("Renouvelable", "Parc éolien de Boujmil, phase 1", 96, 5, "En construction", 35.66, -5.52), ("Renouvelable", "Éolien lié à la ligne HVDC", 1200, 0, "Accord en finalisation (avril 2026)", 24.9, -15.1), ("Renouvelable", "Lié au dessalement, phase 1", 300, 3, "Premières offres reçues", None, None),
    ("Réseau", "Ligne HVDC Sud-Centre, 1 400 km", 3000, 2, "Études finalisées", 30.4, -9.0), ("Transfert d'eau", "Du Sebou à l'Oum Er-Rbia", 800, 3, "Offres préliminaires reçues", 33.4, -6.9),
]
# Disponibilité en % : globale, unités 1 à 4, unités 5 et 6. Puis jours de la période et production en GWh.
PERIODS = [("2022", 93.9, 92.3, 97.0, 365, 15182), ("2023", 93.7, 94.2, 92.6, 365, 14828), ("2024", 93.0, 91.4, 96.1, 366, 14601), ("2025", 92.1, 93.0, 90.5, 365, 14487), ("S1 2026", 86.6, 86.0, 87.6, 181, 6684)]
UNITS = [(u, 1 if u < 5 else 2) for u in range(1, 7)]
# Période, unité, nature, jours quand ils sont publiés. Présentations de résultats, sauf les 5 jours de l'unité 5 en 2025 : rapport financier annuel 2025, qui donne 21 jours et non 25 pour la révision de l'unité 6.
STOPS = [("2023", 1, "Révision mineure", 25), ("2023", 5, "Révision mineure", 25), ("2024", 2, "Révision mineure", 25), ("2024", 3, "Inspection", 11), ("2025", 6, "Révision mineure", 25),
         *(("2025", u, "Inspection", 5 if u == 5 else None) for u in (1, 3, 4, 5)), ("S1 2026", 3, "Révision mineure", 25), ("S1 2026", 1, "Inspection", 10), ("S1 2026", 2, "Inspection", 6), ("S1 2026", 5, "Inspection", 10), ("S1 2026", 6, "Inspection", 12)]

_mx, _my, _w, _n, _k, _c = MAP["map"]
_lx, _ly, _lo, _la, _lk, _lc = MAP["lens"]
LENS = (_lx, _ly, 176)
at = lambda lat, lon: (round(_mx + (lon - _w) * _c * _k, 1), round(_my + (_n - lat) * _k, 1))
zoom = lambda lat, lon: (round(_lx + (lon - _lo) * _lc * _lk, 1), round(_ly - (lat - _la) * _lk, 1))


def projects():
    rows = []
    for i, (business, name, size, step, state, lat, lon) in enumerate(PROJECTS, 1):
        big = zoom(lat, lon) if lat else (None, None)
        near = lat and math.hypot(big[0] - _lx, big[1] - _ly) < LENS[2] - 12
        rows.append((business, name, size, step, state, *(at(lat, lon) if lat else (None, None)), *(big if near else (None, None)), i))
    return rows



# Le récit : un point pour 100 MW -------------------------------------------------
CHAPTERS = ["0. Lire le film", "1. Aujourd'hui", "2. La cible", "3. Les usages", "4. Le territoire", "5. L'avancement"]
STAGES = ["1. Service", "2. Chantier", "3. Offres", "4. Accord", "5. Non publié"]  # courts : ils servent d'axe au graphique natif
# Technologie, usage, étape publiée, points, latitude, longitude. Les 5 derniers points de l'eau et les 7 derniers de la loi 13-09 n'ont pas d'avancement publié.
BLOCKS = [("Charbon", "Centrale de Jorf Lasfar", 0, 20, 33.11, -8.63), ("Gaz", "Tahaddart 2 et 3", 2, 14, 35.50, -5.99), ("Gaz", "Tahaddart 1, reprise", 3, 4, 35.50, -5.99),
          ("Renouvelable", "Hydrogène vert", 3, 20, None, None), ("Renouvelable", "Ligne HVDC", 3, 12, 24.9, -15.1), ("Renouvelable", "Dessalement et eau", 2, 3, None, None),
          ("Renouvelable", "Dessalement et eau", 4, 5, None, None), ("Renouvelable", "Projets loi 13-09", 1, 1, 35.66, -5.52), ("Renouvelable", "Projets loi 13-09", 4, 7, None, None)]
STORY_MAP = (470, 100, .93)  # coin et échelle de la carte dans le récit
CLUSTERS = {"Charbon": (615, 300), "Gaz": (860, 300), "Renouvelable": (1190, 290)}
TOWERS = {"Centrale de Jorf Lasfar": 540, "Tahaddart": 690, "Hydrogène vert": 840, "Ligne HVDC": 990, "Dessalement et eau": 1140, "Projets loi 13-09": 1290}
LANES = (150, 222, 280, 356, 466)  # une ligne par étape


def seeds(x, y, n, pitch):
    """Disposition des graines de tournesol : un disque plein sans trous."""
    return [(x + pitch * math.sqrt(i + .5) * math.cos(i * 2.39996), y + pitch * math.sqrt(i + .5) * math.sin(i * 2.39996)) for i in range(n)]


def points():
    """Cinq positions pour chaque point, une par chapitre. Écrites en texte : la mesure les recopie sans calcul."""
    rings = [(985 + r * math.cos(2 * math.pi * k / n - math.pi / 2), 322 + r * math.sin(2 * math.pi * k / n - math.pi / 2)) for r, n in ((100, 20), (152, 30), (204, 36)) for k in range(n)]
    disc = {t: iter(seeds(*CLUSTERS[t], sum(b[3] for b in BLOCKS if b[0] == t), 18.5)) for t in CLUSTERS}
    tower, lane, spots, rows = {}, {}, {}, []
    total = {}
    for _, _, _, n, la, lo in BLOCKS:
        total[(la, lo)] = total.get((la, lo), 0) + n
    parked = 0
    for tech, use, stage_, n, la, lo in BLOCKS:
        for _ in range(n):
            i = len(rows)
            key = "Tahaddart" if tech == "Gaz" else use
            k = tower[key] = tower.get(key, -1) + 1
            j = lane[stage_] = lane.get(stage_, -1) + 1
            if la:
                x, y = at(la, lo)
                x, y = STORY_MAP[0] + (x - 560) * STORY_MAP[2], STORY_MAP[1] + (y - 72) * STORY_MAP[2]
                q = spots[(la, lo)] = spots.get((la, lo), -1) + 1
                place = seeds(x, y, q + 1, 7.4)[-1] if total[(la, lo)] > 1 else (x + 26, y + 2)
            else:
                place = (1140 + 26 * (parked % 7), 300 + 26 * (parked // 7))
                parked += 1
            where = [rings[i], next(disc[tech]), (TOWERS[key] + 32 * (k % 3), 462 - 32 * (k // 3)), place, (760 + 25 * (j % 18), LANES[stage_] + 25 * (j // 18))]
            rows.append((i + 1, tech, use, STAGES[stage_], 100, *(f"{x:.0f}px,{y:.0f}px" for x, y in where)))
    return rows


# Les causes : chaque effet est la variation d'un poste du compte de résultat, au signe de son effet sur le résultat d'exploitation.
CAUSES = [("Énergie, nette des achats", "l'énergie", "Énergie nette", "des achats", 1), ("Frais de puissance", "la puissance", "Frais de", "puissance", 2), ("Autres revenus et reprises", "les autres produits", "Autres revenus", "et reprises", 3),
          ("Amortissements et provisions", "les amortissements", "Amortissements", "et provisions", 4), ("Personnel", "le personnel", "Personnel", "", 5), ("Impôts et taxes d'exploitation", "les taxes", "Impôts", "et taxes", 6)]
GOALS = [94, 95, 96, 97]

TABLES = {
    "Comptes": ([("Année", "int64"), *((f"{k} kDH", "int64") for k in ACCOUNTS)], [(y, *(v[i] for v in ACCOUNTS.values())) for i, y in enumerate(YEARS)]),
    "Etapes": ([("Étape", "string"), ("N", "int64")], [(s, i) for i, s in enumerate(STEPS, 1)]),
    "Technologies": ([("Technologie", "string"), ("Rang", "int64"), ("MW 2030", "int64")], TECHNOLOGIES),
    "Renouvelables": ([("Usage", "string"), ("MW prévus", "int64")], GREEN),
    "Metiers": ([("Métier", "string"), ("Md DH", "double"), ("Unité", "string")], BUSINESS),
    "Projets": ([("Métier", "string"), ("Projet", "string"), ("Taille", "int64"), ("Niveau", "int64"), ("Avancement", "string"), *((c, "double") for c in ("Carte x", "Carte y", "Loupe x", "Loupe y")), ("Ordre", "int64")], projects()),
    "Periodes": ([("Période", "string"), ("Globale", "double"), ("Unités 1 à 4", "double"), ("Unités 5 et 6", "double"), ("Jours", "int64"), ("GWh", "int64"), ("Rang", "int64")], [(*p, i) for i, p in enumerate(PERIODS)]),
    "Arrets": ([("Période", "string"), ("Unité", "int64"), ("Nature", "string"), ("Durée", "int64")], STOPS),
    "Unites": ([("Numéro", "int64"), ("Groupe", "int64")], UNITS),
    "Recit": ([("Chapitre", "string"), ("Numero", "int64")], [(c, i) for i, c in enumerate(CHAPTERS)]),
    "Points": ([("Point", "int64"), ("Techno", "string"), ("Destination", "string"), ("Stade", "string"), ("MW", "int64"), *((f"P{k}", "string") for k in range(1, 6))], points()),
    "Causes": ([("Cause", "string"), ("Sujet", "string"), ("Ligne 1", "string"), ("Ligne 2", "string"), ("Numéro cause", "int64")], CAUSES),
    "Depart": ([("Depuis", "int64")], [(y,) for y in YEARS[:-1]]),
    "Objectifs": ([("Objectif", "int64")], [(g,) for g in GOALS]),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Projets", "Metiers", "Métier"), ("Arrets", "Periodes", "Période")]
