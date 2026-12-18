"""Chiffres publiés par SMART Tunisie SA. Rien n'est inventé.

Un seul périmètre : les comptes individuels de SMART Tunisie SA, en milliers de dinars. Les chiffres du groupe (498,6 MDT en 2025) n'y entrent pas.
Sources : avis trimestriels du CMF (T1 2022 à T2 2026), états financiers 2024 et 2025, prospectus d'introduction de décembre 2021.
"publié" : lu dans un avis. "calculé" : total annuel audité moins les trimestres publiés.
"""
NOTICE = "Avis CMF "
# trimestre: (ventes, coût d'achat, trésorerie fin de trimestre, effectif moyen, statut des ventes, document)
QUARTERS = {
    "2021 T1": (71565, None, None, 170, "publié", "T1 2022"), "2021 T2": (67485, None, None, 170, "publié", "T2 2022"), "2021 T3": (285430 - 71565 - 67485 - 81722, None, None, None, "calculé", "T4 2022"), "2021 T4": (81722, None, 3455, 169, "publié", "T4 2022"),
    "2022 T1": (84589, 72386, 1005, 171, "publié", "T1 2023"), "2022 T2": (71353, 132418 - 72386, -9465, 176, "publié", "T2 2023"), "2022 T3": (84119, 72952, -5697, 176, "publié", "T3 2023"), "2022 T4": (90018, 280404 - 205370, -7980, 178, "publié", "T4 2022"),
    "2023 T1": (86951, 74727, -11698, 182, "publié", "T1 2024"), "2023 T2": (71683, 61114, -4096, 184, "publié", "T2 2024"), "2023 T3": (80758, 70427, -10370, 184, "publié", "T3 2024"), "2023 T4": (92951, 286601 - 74727 - 61114 - 70427, -3687, 185, "publié", "T4 2024"),
    "2024 T1": (86815, 74394, -8527, 190, "publié", "T1 2025"), "2024 T2": (93337, 81186, -4620, 193, "publié", "T2 2024"), "2024 T3": (98252, 85668, -1879, 197, "publié", "T3 2025"), "2024 T4": (116680, 342838 - 74394 - 81186 - 85668, -7106, 198, "publié", "T4 2024"),
    "2025 T1": (83341, 70868, -5817, 210, "publié", "T1 2026"), "2025 T2": (109501, 94973, -3250, 215, "publié", "T2 2026"), "2025 T3": (113298, 97537, -2389, 214, "publié", "T3 2025"), "2025 T4": (444491 - 306140, 384288 - 263378, -1634, 215, "calculé", "Audit 2025"),
    "2026 T1": (104924, 88491, 824, 221, "publié", "T1 2026"), "2026 T2": (117339, 97938, -10036, 222, "publié", "T2 2026"),
}
SALES = {"2018": 214945, "2019": 289926, "2020": 265778, "2021": 285430, "2022": 330079, "2023": 332343, "2024": 395084, "2025": 444491}  # audité
EVENTS = {"2023 T3": "HONOR", "2023 T4": "SAMSUNG et ARISTON", "2024 T1": "premier agrandissement du dépôt", "2025 T3": "surface doublée, 4 000 m²"}

# Compte de résultat en dinars, états financiers 2024 (colonne 2023) et 2025 (colonnes 2024 retraitée et 2025)
ACCOUNTS = {
    "2023": dict(ventes=332343008, achats=286600577, appro=1678047, salaires=9160041, amort=2723813, autres=5030428, produits=531607, finance=11965159, placements=1958515, gains=299629, pertes=114687, impots=2514454, net=15345552),
    "2024": dict(ventes=395083945, achats=342837784, appro=1776853, salaires=9785785, amort=3734507, autres=6028916, produits=478701, finance=13597531, placements=2164359, gains=151129, pertes=34733, impots=3887572 + 583136, net=15611316),
    "2025": dict(ventes=444490978, achats=384288031, appro=1742926, salaires=10935310, amort=4622352, autres=6937211, produits=503172, finance=12350603, placements=2510656, gains=180143, pertes=10707, impots=5011801 + 751770, net=21034237),
}
POSTS = ["Achats de marchandises", "Salaires", "Autres charges nettes", "Amortissements et provisions", "Banque et change, nets", "Impôts", "Bénéfice net"]
SHORT = ["Achats", "Salaires", "Autres charges", "Amortissements", "Banque, change", "Impôts", "Bénéfice"]
ROLES = ["blue", "sky", "pale", "grey", "red", "amber", "lime"]


def posts(y):
    a = ACCOUNTS[y]
    return [a["achats"], a["salaires"], a["appro"] + a["autres"] - a["produits"] - a["gains"] + a["pertes"], a["amort"], a["finance"] - a["placements"], a["impots"], a["net"]]


# Prospectus d'introduction, pages 107 à 113
SEGMENTS = {"Ordinateurs et accessoires": ("laptop", [119805, 138213, 123556]), "Impression": ("printer", [33735, 45060, 32164]), "Solutions et logiciels": ("server", [44755, 53610, 42073]), "Téléphonie mobile": ("phone", [16650, 53043, 67985])}
BRANDS = {"HP": [62762, 69756, 57819], "HUAWEI": [15682, 49071, 55921], "DELL": [27381, 28485, 30178], "LENOVO": [14367, 18771, 19151], "ASUS": [16847, 18139, 13729], "MICROSOFT": [8077, 8705, 12281], "EPSON": [9859, 13527, 10223], "Autres": [31009, 30383, 28828]}
CLIENTS = {"Revendeurs": 42, "Chaînes de magasins": 23, "Intégrateurs": 20, "Opérateurs": 13, "Grandes surfaces": 2}
REGIONS = {"Tunis": 72.6, "Sahel et Sfax": 17.7, "Sud": 5.4, "Nord": 3.6, "Étranger": .7}
MIX = ["2018", "2019", "2020"]

# Bilan au 31 décembre, en milliers de dinars, et effets clients escomptés non échus (hors bilan, engagements donnés)
CYCLE = [("2024", 64697, 79462, 77254, 34, 61698, 395084, 342838, 5279), ("2025", 69838, 84186, 104409, 30, 70874, 444491, 384288, 8136)]
DAYS = [0, 5, 10, 15, 20]


def keys():
    """One hundred keys of a French keyboard: 15 units, then the arrows, then the number pad. The three keys after F12 are left out."""
    rows = [(0, ["Esc", (1, ""), *[f"F{i}" for i in range(1, 5)], (.5, ""), *[f"F{i}" for i in range(5, 9)], (.5, ""), *[f"F{i}" for i in range(9, 13)]]),
            (1.3, [""] + [""] * 12 + [("", 2)]), (2.3, [("Tab", 1.5), *"AZERTYUIOP", "", "", ("", 1.5)]), (3.3, [("Verr", 1.75), *"QSDFGHJKLM", "", ("", 2.25)]),
            (4.3, [("Maj", 1.25), "", *"WXCVBN", "", "", "", "", ("Maj", 2.75)]), (5.3, [("Ctrl", 2), ("", 1.5), ("Alt", 1.5), ("", 6), ("Alt", 2), ("Ctrl", 2)])]
    out = []
    for y, row in rows:
        x = 0
        for k in row:
            if isinstance(k, tuple) and not isinstance(k[0], str):
                x += k[0]; continue  # noqa: E702
            label, w = k if isinstance(k, tuple) else (k, 1)
            out.append((x, y, w, 1, label)); x += w  # noqa: E702
    out += [(15.4 + i, y, 1, 1, "") for y in (1.3, 2.3) for i in range(3)] + [(16.4, 4.3, 1, 1, "")] + [(15.4 + i, 5.3, 1, 1, "") for i in range(3)]
    pad = [(1.3, ["Num", "", "", ""]), (2.3, ["7", "8", "9"]), (3.3, ["4", "5", "6"]), (4.3, ["1", "2", "3"])]
    out += [(18.8 + i, y, 1, 1, k) for y, row in pad for i, k in enumerate(row)] + [(21.8, 2.3, 1, 2, ""), (21.8, 4.3, 1, 2, ""), (18.8, 5.3, 2, 1, "0"), (20.8, 5.3, 1, 1, "")]
    out.sort(key=lambda k: (round(k[0] + k[2] / 2, 2), k[1]))
    return [(i, round(x * 100), round(y * 100), round(w * 100), round(h * 100), t) for i, (x, y, w, h, t) in enumerate(out, 1)]


_q = list(QUARTERS)
TABLES = {
    "Trimestre": ([("Trimestre", "string"), ("Année", "string"), ("Rang", "int64"), ("Revenus", "int64"), ("Revenus avant", "int64"), ("Achats vendus", "int64"), ("Solde", "int64"), ("Personnes", "int64"), ("Statut", "string"), ("Document", "string"), ("Fait", "string")],
                  [(q, q[:4], i, v[0], QUARTERS[_q[i - 5]][0] if i > 4 else None, v[1], v[2], v[3], v[4], v[5] if v[5].startswith("Audit") else NOTICE + v[5], EVENTS.get(q, "")) for i, (q, v) in enumerate(QUARTERS.items(), 1)]),
    "Exercice": ([("Exercice", "string"), ("Chiffre annuel", "int64")], list(SALES.items())),
    "Choix": ([("Exercice choisi", "string")], [(y,) for y in ACCOUNTS]),
    "Compte": ([("Exercice choisi", "string"), ("Poste", "string"), ("Court", "string"), ("Ordre", "int64"), ("Couleur", "string"), ("Dinars", "int64")], [(y, p, s, i, r, v) for y in ACCOUNTS for i, (p, s, r, v) in enumerate(zip(POSTS, SHORT, ROLES, posts(y)), 1)]),
    "Touche": ([("Touche", "int64"), ("X", "int64"), ("Y", "int64"), ("L", "int64"), ("H", "int64"), ("Lettre", "string")], keys()),
    "Gamme": ([("Année gamme", "string")], [(y,) for y in MIX]),
    "Segment": ([("Année gamme", "string"), ("Segment", "string"), ("Objet", "string"), ("Place", "int64"), ("Ventes segment", "int64")], [(y, s, o, i, v[k]) for i, (s, (o, v)) in enumerate(SEGMENTS.items()) for k, y in enumerate(MIX)]),
    "Marque": ([("Année gamme", "string"), ("Marque", "string"), ("Achats marque", "int64")], [(y, b, v[k]) for b, v in BRANDS.items() for k, y in enumerate(MIX)]),
    "Client": ([("Client", "string"), ("Rang client", "int64"), ("Part client", "int64")], [(c, i, v) for i, (c, v) in enumerate(CLIENTS.items())]),
    "Region": ([("Région", "string"), ("Rang région", "int64"), ("Part région", "double")], [(r, i, v) for i, (r, v) in enumerate(REGIONS.items())]),
    "Cycle": ([("Fin", "string"), ("Stocks", "int64"), ("Clients", "int64"), ("Escompte", "int64"), ("Délai fournisseurs", "int64"), ("Banques", "int64"), ("Ventes nettes", "int64"), ("Coût vendu", "int64"), ("Intérêts escompte", "int64")], CYCLE),
    "Jours": ([("Jours", "int64")], [(d,) for d in DAYS]),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Compte", "Choix", "Exercice choisi"), ("Segment", "Gamme", "Année gamme"), ("Marque", "Gamme", "Année gamme")]

if __name__ == "__main__":
    for y in ("2021", "2022", "2023", "2024", "2025"):
        assert sum(v[0] for q, v in QUARTERS.items() if q[:4] == y) == SALES[y], y
    for y, a in ACCOUNTS.items():
        p = posts(y); print(y, "écart", a["ventes"] - sum(p), [round(100 * v / a["ventes"], 2) for v in p])
    print("touches", len(keys()), "marges", {q: round(100 - 100 * v[1] / v[0], 1) for q, v in QUARTERS.items() if v[1]})
    for c in CYCLE:
        print(c[0], "stock", c[1] * 360 / c[7], "clients", (c[2] + c[3]) * 360 / c[6] / 1.1, "bilan seul", c[2] * 360 / c[6] / 1.1)
    print("marques", {y: sum(v[k] for v in BRANDS.values()) for k, y in enumerate(MIX)}, "segments", {y: sum(v[1][k] for v in SEGMENTS.values()) for k, y in enumerate(MIX)})
