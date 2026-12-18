"""Chiffres publiés par la Banque de Tunisie. Rien n'est inventé.

Comptes et postes : rapport annuel 2025, pages 14 et 24 à 36, en milliers de dinars.
Agences : carte des agences de bt.com.tn. Les hypothèses du simulateur sont dans report.py.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
MAP = json.loads((HERE / "map.json").read_text())
YEARS = [2021, 2022, 2023, 2024, 2025]
# Une ligne par rubrique, une colonne par année.
ACCOUNTS = {
    "Marge": [218533, 230481, 274954, 306060, 293553], "Commissions": [66177, 69245, 76603, 77452, 83997], "Commercial": [21581, 31252, 24181, 22521, 33009], "Titres": [71330, 92880, 102211, 103952, 121127],
    "PNB": [377621, 423857, 477950, 509985, 531686], "Personnel": [92671, 99437, 102455, 110758, 118011], "Exploitation": [33030, 37430, 42816, 45219, 48356], "Amortissements": [8395, 8098, 7960, 8808, 9876],
    "Autres produits": [1147, 1204, 1476, 1526, 1677], "Provisions": [17205, 49173, 69826, 39842, 56069], "Gains ordinaires": [-5230, 193, 1833, -38, 2867], "Impots": [60874, 64799, 79748, 108613, 113653],
    "Extraordinaire": [0, 0, -8127, -9818, 0],  # solde négatif, déduit du résultat des activités ordinaires et du bénéfice net publiés
    "Resultat": [161362, 166317, 170327, 188415, 190265], "DAB": [887027, 979480, 1030167, 1092496, 1185407], "Cartes": [264587, 386868, 521665, 654857, 839235],
}
DEPOSITS = {"Épargne": [1644478, 1756102, 2051656, 2297059, 2449216], "Dépôts à vue": [1606205, 1777706, 1981243, 2208933, 2094265], "Dépôts à terme": [917523, 1204737, 1200627, 1267559, 1484827],
            "Certificats de dépôts": [431500, 511000, 504000, 850500, 854500], "Dettes rattachées": [34660, 56133, 66046, 71377, 74846]}
_special, _accrued = [262946, 234974, 205069, 156904, 117597], [67028, 78249, 76614, 49755, 41032]
LOANS = {"Court terme": [2546900, 2928750, 3470504, 3867476, 4398762], "Moyen et long terme": [2146167, 2159388, 2211903, 2186829, 2089636], "Contentieux": [242009, 275347, 296331, 250329, 381177],
         "Autres crédits": [a + b for a, b in zip(_special, _accrued)], "Leasing": [102532, 108123, 116314, 124152, 143137]}  # autres : ressources spéciales et créances rattachées
PAYMENTS = {"Retraits aux DAB": ACCOUNTS["DAB"], "TPE et e-commerce": ACCOUNTS["Cartes"]}
TOTALS = {"Dépôts": [4634365, 5305679, 5803572, 6695428, 6957654], "Crédits": [5367581, 5784831, 6376736, 6635445, 7171342]}

REGIONS = {"Grand Tunis": ["Tunis", "Ariana", "Ben Arous", "Manouba"], "Nord-Est": ["Nabeul", "Zaghouan", "Bizerte"], "Nord-Ouest": ["Béja", "Jendouba", "Le Kef", "Siliana"],
           "Centre-Est": ["Sousse", "Monastir", "Mahdia", "Sfax"], "Centre-Ouest": ["Kairouan", "Kasserine", "Sidi Bouzid"], "Sud": ["Gabès", "Médenine", "Tozeur", "Gafsa"]}
REGION = {g: r for r, gs in REGIONS.items() for g in gs}
SEAT = (36.799644, 10.186685)  # siège, rue de Turquie
SQUEEZE, RADAR, KM = math.cos(math.radians(35.2)), (1170, 306), 9.0  # centre du radar et pixels par kilomètre


def branches():
    rows = []
    for name, town, lat, lon in json.loads((HERE / "agences.json").read_text())["agences"]:
        east, north = (lon - SEAT[1]) * 111.32 * math.cos(math.radians(SEAT[0])), (lat - SEAT[0]) * 110.95
        rows.append((name, town, REGION[town], round(530 + (lon - 7.5) * SQUEEZE * MAP["k"], 1), round(88 + (37.4 - lat) * MAP["k"], 1),
                     round(RADAR[0] + KM * east, 1), round(RADAR[1] - KM * north, 1), round(math.hypot(east, north), 1)))
    return [(*r, i) for i, r in enumerate(sorted(rows, key=lambda r: r[7]), 1)]


LINES = ["Marge d'intérêts", "Produit net bancaire", "Frais généraux", "Provisions", "Impôts", "Résultat net"]
TABLES = {
    "Comptes": ([("Année", "int64"), *((f"{k} kTND", "int64") for k in ACCOUNTS)], [(y, *(v[i] for v in ACCOUNTS.values())) for i, y in enumerate(YEARS)]),
    "Postes": ([("Vue", "string"), ("Poste", "string"), ("Ordre", "int64"), ("Année", "int64"), ("Montant kTND", "int64")],
               [(view, k, j, y, v[i]) for view, group in (("Dépôts", DEPOSITS), ("Crédits", LOANS), ("Paiements", PAYMENTS)) for j, (k, v) in enumerate(group.items()) for i, y in enumerate(YEARS)]),
    "Agences": ([("Agence", "string"), ("Gouvernorat", "string"), ("Région", "string"), *((c, "double") for c in ("Carte x", "Carte y", "Radar x", "Radar y", "Km du siège")), ("Rang", "int64")], branches()),
    "Marge": ([("Variation", "int64")], [(v,) for v in (-10, -5, 0, 5, 10)]),
    "Frais": ([("Variation", "int64")], [(v,) for v in (0, 3, 6, 9, 12)]),
    "Lignes": ([("N", "int64"), ("Ligne", "string")], list(enumerate(LINES, 1))),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Postes", "Comptes", "Année")]
