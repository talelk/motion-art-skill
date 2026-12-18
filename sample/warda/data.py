"""Synthetic year for a Warda concept report. Product families come from warda.tn. Every figure is invented."""
import datetime as dt
import json
import random
from pathlib import Path

MAP = json.loads((Path(__file__).parent / "map.json").read_text())
MONTHS = [dt.date(2025 + (m > 12), (m - 1) % 12 + 1, 1) for m in range(12, 24)]  # December 2025 to November 2026
FAMILIES = ["Pâtes longues", "Intégrales", "Pâtes courtes", "Spéciales", "Couscous", "Traditionnelles", "Pâtes à soupe"]  # small ones between large ones, so labels never touch
# product: family, shape, tonnes a year, growth on last year, margin in TND a tonne
PRODUCTS = {"Spaghetti": ("Pâtes longues", "spaghetti", 31000, .031, 318), "Vermicelles": ("Pâtes longues", "vermicelle", 4200, -.058, 301), "Fell": ("Pâtes courtes", "fell", 17500, .042, 327), "Coudes": ("Pâtes courtes", "coude", 14200, .018, 322),
            "Coquillettes": ("Pâtes courtes", "coquillette", 9600, .064, 331), "Plumes": ("Pâtes courtes", "plume", 12800, .083, 336), "Ressorts": ("Pâtes courtes", "ressort", 8400, .142, 341), "Langue d'oiseau": ("Pâtes à soupe", "langue", 5200, .022, 352),
            "Cheveux d'ange": ("Pâtes à soupe", "cheveux", 4600, -.027, 347), "Mhammas": ("Pâtes à soupe", "mhammas", 3900, .037, 358), "Lasagnes": ("Spéciales", "lasagne", 1500, .118, 642), "Tagliatelles": ("Spéciales", "tagliatelle", 2100, .094, 618),
            "Hlalem": ("Traditionnelles", "hlalem", 2600, .051, 471), "Naousser": ("Traditionnelles", "naousser", 2300, .046, 466), "Spaghetti intégraux": ("Intégrales", "integral", 2700, .127, 552), "Couscous moyen": ("Couscous", "couscous", 14500, .035, 296)}
SEASON = {"Pâtes à soupe": {2: 1.75, 3: 1.95, 1: 1.1, 7: .7, 8: .65}, "Traditionnelles": {2: 1.6, 3: 1.75, 1: 1.1, 7: .75, 8: .7}, "Couscous": {6: 1.1, 7: 1.3, 8: 1.4, 9: 1.1}}
USUAL = {2: 1.16, 3: 1.2, 7: .92, 8: .9}
MARKETS = {"Épiceries": ("Tunisie", .25), "Grossistes": ("Tunisie", .20), "Grandes surfaces": ("Tunisie", .14), "Libye": ("Export", .19), "Algérie": ("Export", .10), "Autres pays": ("Export", .12)}
TASTE = {("Spéciales", "Grandes surfaces"): 3.2, ("Intégrales", "Grandes surfaces"): 3, ("Traditionnelles", "Libye"): .35, ("Traditionnelles", "Algérie"): .5, ("Traditionnelles", "Autres pays"): 1.7, ("Couscous", "Autres pays"): 2.3, ("Couscous", "Algérie"): .5, ("Pâtes longues", "Libye"): 1.35, ("Pâtes à soupe", "Épiceries"): 1.4}
# governorate: region, shops visited, usual share of shops with the product on the shelf
PLACES = {"Tunis": ("Nord", 210, .93), "Ariana": ("Nord", 120, .92), "Ben Arous": ("Nord", 130, .91), "Manouba": ("Nord", 80, .88), "Nabeul": ("Nord", 150, .91), "Zaghouan": ("Nord", 40, .84), "Bizerte": ("Nord", 110, .88), "Béja": ("Nord", 60, .81), "Jendouba": ("Nord", 70, .74), "El Kef": ("Nord", 50, .76), "Siliana": ("Nord", 45, .77),
          "Sousse": ("Centre", 160, .97), "Monastir": ("Centre", 130, .96), "Mahdia": ("Centre", 90, .93), "Kairouan": ("Centre", 100, .87), "Kasserine": ("Centre", 80, .69), "Sidi Bouzid": ("Centre", 70, .75), "Sfax": ("Centre", 190, .94),
          "Gafsa": ("Sud", 70, .79), "Tozeur": ("Sud", 35, .78), "Kébili": ("Sud", 35, .73), "Gabès": ("Sud", 85, .84), "Médenine": ("Sud", 95, .82), "Tataouine": ("Sud", 35, .62)}
EASE = {"Pâtes longues": .03, "Pâtes courtes": .03, "Couscous": .01, "Pâtes à soupe": -.01, "Traditionnelles": -.09, "Intégrales": -.24, "Spéciales": -.17}


def sales():
    rng, rows = random.Random(1997), []
    for product, (family, _, year, growth, margin) in PRODUCTS.items():
        season = [(USUAL | SEASON.get(family, {})).get(m.month, 1) * rng.uniform(.97, 1.03) for m in MONTHS]
        mix = [share * TASTE.get((family, market), 1) for market, (_, share) in MARKETS.items()]
        for m, s in zip(MONTHS, season):
            for market, x in zip(MARKETS, mix):
                t = year * s / sum(season) * x / sum(mix)
                rows.append((m, product, market, f"{family} {market}", round(t, 1), round(t / (1 + growth + rng.uniform(-.02, .02)), 1), round(t * margin * (.82 if MARKETS[market][0] == "Export" else 1.12) / 1000, 1)))
    return rows


def shelves():
    rng = random.Random(84)
    return [(place, family, n, min(n, max(0, round(n * min(.99, p + EASE[family] * (1.6 - p) + rng.uniform(-.015, .015)))))) for place, (_, n, p) in PLACES.items() for family in FAMILIES]


# Ramadan plan. Ramadan 2027 is expected from about 8 February to 9 March. Weeks start on Monday.
WEEKS = [dt.date(2026, 12, 21) + dt.timedelta(7 * i) for i in range(13)]
DEMAND = [2700, 2600, 2650, 2700, 2800, 2950, 3450, 4300, 4150, 3900, 3650, 3150, 2600]
BASE, OPENING, EXTRA_WEEKS, OPTIONS = 2900, 1800, range(2, 10), range(0, 30, 5)  # extra output from 4 January to the week of 22 February
LOST, OVERTIME, STORAGE = 900, 180, 14  # TND: margin lost a missing tonne, extra cost of an overtime tonne, cost to keep a tonne for a week


def plan():
    rows = []
    for option in OPTIONS:
        stock = OPENING
        for i, (week, need) in enumerate(zip(WEEKS, DEMAND)):
            made = round(BASE * (1 + option / 100)) if i in EXTRA_WEEKS else BASE
            left = stock + made - need
            stock, missing = max(0, left), max(0, -left)
            rows.append((option, week, need, made, made - BASE, stock, missing))
    return rows


n = len(FAMILIES)
TABLES = {
    "Ventes": ([("Mois", "dateTime"), ("Produit", "string"), ("Débouché", "string"), ("Flux", "string"), ("Tonnage", "double"), ("Tonnage an dernier", "double"), ("Marge kTND", "double")], sales()),
    "Mois": ([("Mois", "dateTime"), ("Ramadan", "int64")], [(m, int(m.month in (2, 3))) for m in MONTHS]),
    "Produit": ([("Produit", "string"), ("Famille", "string"), ("Forme", "string"), ("Place", "int64")], [(p, v[0], v[1], i) for i, (p, v) in enumerate(sorted(PRODUCTS.items(), key=lambda x: -x[1][2]))]),
    "Debouche": ([("Débouché", "string"), ("Marché", "string"), ("Rang", "int64")], [(m, v[0], i) for i, (m, v) in enumerate(MARKETS.items(), 1)]),
    "Famille": ([("Nom", "string"), ("Ordre", "int64")], [(f, i) for i, f in enumerate(FAMILIES, 1)]),  # order of the labels, not related
    "Flux": ([("Flux", "string"), ("Sortie", "string"), ("Ordre", "int64"), ("Rang famille", "int64"), ("Rang débouché", "int64"), ("Ordre droite", "int64")],
             [(f"{f} {m}", MARKETS[m][0], i * 6 + j + 1, i + 1, j + 1, j * n + i + 1) for i, f in enumerate(FAMILIES) for j, m in enumerate(MARKETS)]),
    "Brin": ([("Brin", "int64")], [(i,) for i in range(1, 101)]),
    "Gouvernorat": ([("Gouvernorat", "string"), ("Région", "string"), ("Shape", "string"), ("X", "int64"), ("Y", "int64")], [(g, v[0], MAP["shapes"][g], *MAP["at"][g]) for g, v in PLACES.items()]),
    "Rayon": ([("Gouvernorat", "string"), ("Famille", "string"), ("Visites", "int64"), ("Visites avec produit", "int64")], shelves()),
    "Renfort": ([("Renfort", "int64")], [(o,) for o in OPTIONS]),
    "Semaine": ([("Semaine", "dateTime"), ("Rang", "int64"), ("Ramadan", "int64"), ("Libellé", "string")], [(w, i, int(7 <= i <= 11), f"{w.day} {['', 'janv.', 'févr.', 'mars'][w.month] if w.month < 4 else 'déc.'}") for i, w in enumerate(WEEKS)]),
    "Plan": ([("Renfort", "int64"), ("Semaine", "dateTime"), ("Besoin", "int64"), ("Fabrication", "int64"), ("Renfort tonnes", "int64"), ("Reste", "int64"), ("Rupture", "int64")], plan()),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Ventes", "Mois", "Mois"), ("Ventes", "Produit", "Produit"), ("Ventes", "Debouche", "Débouché"), ("Ventes", "Flux", "Flux"), ("Rayon", "Gouvernorat", "Gouvernorat"), ("Plan", "Renfort", "Renfort"), ("Plan", "Semaine", "Semaine")]

if __name__ == "__main__":
    S = TABLES["Ventes"][1]; T = sum(r[4] for r in S)
    print(round(T), "growth", T / sum(r[5] for r in S) - 1, "export", sum(r[4] for r in S if MARKETS[r[2]][0] == "Export") / T, "months", [round(sum(r[4] for r in S if r[0] == m)) for m in MONTHS])
    R = TABLES["Rayon"][1]; print("shelf", sum(r[3] for r in R) / sum(r[2] for r in R)); print(sorted((round(sum(r[3] for r in R if r[0] == g) / sum(r[2] for r in R if r[0] == g), 2), g) for g in PLACES)[:5])
    for o in OPTIONS:
        p = [r for r in plan() if r[0] == o]; a, b, c = sum(r[6] for r in p) * LOST, sum(r[4] for r in p) * OVERTIME, sum(r[5] for r in p) * STORAGE
        print(o, "missing", sum(r[6] for r in p), "end", p[-1][5], "kTND", a // 1000, b // 1000, c // 1000, (a + b + c) // 1000)
