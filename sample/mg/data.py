"""Chiffres publiés par la Société Magasin Général (SMG). Rien n'est inventé.

Un seul périmètre : les comptes individuels de SMG SA, hors taxes, en milliers de dinars. Les chiffres du groupe (1 201,5 MDT en 2025) n'y entrent pas.
Chaque avis trimestriel corrige l'année précédente : chaque trimestre vient donc de l'avis de l'année suivante, et les quatrièmes trimestres retombent sur le total annuel.
"publié" : lu dans un avis. "calculé" : total annuel moins les trois premiers trimestres.
L'effectif moyen des avis est compté depuis le 1er janvier de l'année, pas sur le seul trimestre.
"""
# trimestre: (ventes HT, achats de marchandises vendues, effectif moyen, statut, avis)
QUARTERS = {
    "2021 T1": (218556, 182603, 3338, "publié", "T1 2022"), "2021 T2": (232344, 195821, 3358, "publié", "T2 2022"), "2021 T3": (248603, 207090, 3341, "publié", "T3 2022"), "2021 T4": (228830, 195010, 3340, "publié", "T4 2022"),
    "2022 T1": (208277, 175580, 3340, "publié", "T1 2023"), "2022 T2": (216395, 181721, 3350, "publié", "T2 2023"), "2022 T3": (254583, 211970, 3343, "publié", "T3 2023"), "2022 T4": (237724, 199484, 3340, "publié", "T4 2023"),
    "2023 T1": (228680, 192834, 3357, "publié", "T1 2024"), "2023 T2": (228863, 191455, 3357, "publié", "T2 2024"), "2023 T3": (269112, 224864, 3371, "publié", "T3 2024"), "2023 T4": (257900, 216855, 3373, "publié", "T4 2024"),
    "2024 T1": (245356, 208015, 3362, "publié", "T1 2025"), "2024 T2": (243215, 207341, 3397, "publié", "T2 2025"), "2024 T3": (281913, 234386, 3406, "publié", "T3 2025"), "2024 T4": (270989, 229765, 3398, "publié", "T4 2025"),
    "2025 T1": (264919, 223804, 3390, "publié", "T1 2026"), "2025 T2": (285772, 242188, 3712, "publié", "T2 2026"), "2025 T3": (318393, 267015, 3818, "publié", "T3 2026"), "2025 T4": (1161085 - 264919 - 285772 - 318393, 975114 - 223804 - 242188 - 267015, 3827, "calculé", "T3 2026"),
    "2026 T1": (280440, 236272, 3838, "publié", "T1 2026"), "2026 T2": (310430, 262806, 3880, "publié", "T2 2026"), "2026 T3": (354443, 296423, 3862, "publié", "T3 2026"),
}
# Ventes annuelles auditées jusqu'en 2024, avis du T3 2026 pour 2025. Résultat net : états financiers et procès-verbal de l'assemblée du 19 juin 2026
SALES = {"2020": 935452, "2021": 928332, "2022": 916979, "2023": 984555, "2024": 1041473, "2025": 1161085}
NET = {"2022": 4177, "2023": -34009, "2024": -3743, "2025": 5270}
NINE = {"2025": 869085, "2026": 945318}  # cumuls publiés à fin septembre

# États financiers individuels 2023 (colonne 2022) et 2024 (colonnes 2023 et 2024), en dinars. 2025 : avis T3 2026 et résultat approuvé
ACCOUNTS = {
    "2022": dict(ventes=916978952, produits=36092610, achats=768754622, personnel=72720261, amort=37578236, autres=74985567, finance=30090684, placements=7228738, gains=39016817, pertes=8925979, impot=2084844, net=4176923),
    "2023": dict(ventes=984555078, produits=37849376, achats=827388581, personnel=77628230, amort=53514389, autres=77394819, finance=28254490, placements=9274418, gains=1505837, pertes=809100, impot=2204423, net=-34009323),
    "2024": dict(ventes=1041473010, produits=38005729, achats=880821195, personnel=84216363, amort=24889355, autres=79388168, finance=14438010, placements=3057636, gains=1096547, pertes=1371390, impot=2251149, net=-3742708),
}
NOTICE_2025 = dict(ventes=1161085000, achats=975114000, personnel=93917000, finance=18562000, placements=13717000, net=5269657)
POSTS = ["Marchandises", "Personnel", "Banque, nette", "Tout le reste, net"]
ROLES = ["ink", "blue", "orange", "stone"]


def posts(y):
    """Four uses of the sales. The last one gathers depreciation, rent, energy and tax, net of other income: sales minus everything named."""
    a = ACCOUNTS.get(y, NOTICE_2025)
    named = [a["achats"], a["personnel"], a["finance"] - a["placements"]]
    return [*named, a["ventes"] - sum(named) - a["net"]]


def rest(y):
    a = ACCOUNTS[y]
    return a["amort"] + a["autres"] + a["pertes"] + a["impot"] - a["produits"] - a["gains"]


LINES = [("Ventes hors taxes", "ventes", 1), ("Autres produits d'exploitation", "produits", 1), ("Achats de marchandises vendues", "achats", -1), ("Personnel", "personnel", -1), ("Amortissements et provisions", "amort", -1), ("Autres charges d'exploitation", "autres", -1),
         ("Banque, nette des placements", None, 0), ("Autres gains et pertes", None, 1), ("Impôt", "impot", -1), ("Résultat net", "net", 1)]


def amount(y, name, key, sign):
    a = ACCOUNTS.get(y, NOTICE_2025)
    v = (a["placements"] - a["finance"]) if sign == 0 else (a["gains"] - a["pertes"] if "gains" in a else None) if key is None else (sign * a[key] if key in a else None)
    return None if v is None else round(v / 1000)


# Parc à la fin de la période, effectif moyen, charges de personnel, jours de la période : avis du T4 de chaque année et du T3 2026
PARK = [("2021", 102, 3340, 71493, 365, 928332), ("2022", 102, 3340, 72720, 365, 916979), ("2023", 103, 3373, 77628, 365, 984555), ("2024", 103, 3398, 84216, 366, 1041473), ("2025", 104, 3827, 93917, 365, 1161085), ("2026", 104, 3862, 77354, 273, 945318)]
MOVES = [("2021", "Fermeture", "MG Maxi Kairouan", "Avis CMF T4 2021"), ("2021", "Fermeture", "MG Proxi Nabeul", "Avis CMF T4 2021"), ("2022", "Ouverture", "MG Proxi Ariana Essoughra", "Avis CMF T2 2022"), ("2022", "Fermeture", "MG City Douar Hicher", "Avis CMF T2 2022"), ("2023", "Ouverture", "Batam Ain Zaghouan", "Avis CMF T4 2023"), ("2025", "Ouverture", "MG Mourouj 3", "Avis CMF T3 2025")]

# Bilans individuels au 31 décembre. Banques : emprunts à plus d'un an et concours bancaires, échéances à moins d'un an comprises
DEBT = {"2022": dict(stocks=115014, fournisseurs=285110, emprunts=133657, concours=170167, capitaux=76959), "2023": dict(stocks=98739, fournisseurs=309402, emprunts=82752, concours=144103, capitaux=85981),
        "2024": dict(stocks=109501, fournisseurs=372011, emprunts=46174, concours=128651, capitaux=82272), "2025": dict(stocks=124092, fournisseurs=423271, emprunts=26206, concours=101529, capitaux=87982)}
SHEET = [("Dette fournisseurs", "fournisseurs"), ("Concours bancaires", "concours"), ("Emprunts à plus d'un an", "emprunts"), ("Stocks, bruts", "stocks"), ("Capitaux propres", "capitaux")]
TTC, COST, CHARGES = 1255691 / 1161085, 975114, 18562  # 2025 : rapport TTC / HT, achats vendus, charges financières
LOST = [5, 10, 15, 20]

_q = list(QUARTERS)
_a = lambda y: [amount(y, *l) for l in LINES]
TABLES = {
    "Trimestre": ([("Trimestre", "string"), ("Année", "string"), ("Rang", "int64"), ("Casier", "int64"), ("Revenus", "int64"), ("Revenus avant", "int64"), ("Achats vendus", "int64"), ("Personnes", "int64"), ("Statut", "string"), ("Document", "string")],
                  [(q, q[:4], i, int(q[-1]), v[0], QUARTERS[_q[i - 5]][0] if i > 4 else None, v[1], v[2], v[3], "Avis CMF " + v[4]) for i, (q, v) in enumerate(QUARTERS.items(), 1)]),
    "Exercice": ([("Exercice", "string"), ("Chiffre annuel", "int64"), ("Solde net", "int64")], [(y, v, NET.get(y)) for y, v in SALES.items()]),
    "Choix": ([("Exercice ticket", "string")], [(y,) for y in NET]),
    "Poste": ([("Exercice ticket", "string"), ("Poste", "string"), ("Ordre", "int64"), ("Couleur", "string"), ("Dinars", "int64")], [(y, p, i, r, v) for y in NET for i, (p, r, v) in enumerate(zip(POSTS, ROLES, posts(y)), 1)]),
    "Barre": ([("Barre", "int64"), ("Bord", "double"), ("Trait", "double")], []),
    "Ligne": ([("Ligne", "string"), ("Rang ligne", "int64"), *[(f"Exercice {y}", "int64") for y in NET]], [(l[0], i, *[_a(y)[i - 1] for y in NET]) for i, l in enumerate(LINES, 1)]),
    "Parc": ([("Année parc", "string"), ("Magasins", "int64"), ("Effectif", "int64"), ("Salaires", "int64"), ("Jours ouverts", "int64"), ("Ventes parc", "int64"), ("Rang parc", "int64")], [(*p, i) for i, p in enumerate(PARK, 1)]),
    "Mouvement": ([("Rang mouvement", "int64"), ("Année mouvement", "string"), ("Sens", "string"), ("Magasin", "string"), ("Source", "string")], [(i, *m) for i, m in enumerate(MOVES, 1)]),
    "Dette": ([("Fin", "string"), ("Banques", "int64"), ("Fournisseurs", "int64")], [(y, v["emprunts"] + v["concours"], v["fournisseurs"]) for y, v in DEBT.items()]),
    "Bilan": ([("Bilan", "string"), ("Rang bilan", "int64"), *[(f"Fin {y}", "int64") for y in DEBT]], [(n, i, *[v[k] for v in DEBT.values()]) for i, (n, k) in enumerate(SHEET, 1)]),
    "Jours": ([("Jours perdus", "int64")], [(d,) for d in LOST]),
    "Desk": ([("Id", "int64")], [(1,)]),
}
# One hundred bars of a barcode, and six more for the loss years. Every bar is one dinar; only the look of the widths varies
_x = 0
for _i in range(1, 107):
    _w = (3.4, 5.6, 4.2, 6.4, 3.0, 5.0, 4.6)[_i * 5 % 7]
    TABLES["Barre"][1].append((_i, round(_x, 1), _w)); _x += _w + 3.9  # noqa: E702
RELATIONSHIPS = [("Poste", "Choix", "Exercice ticket")]

if __name__ == "__main__":
    for y in ("2021", "2022", "2023", "2024", "2025"):
        r = [v for q, v in QUARTERS.items() if q[:4] == y]; print(y, sum(v[0] for v in r) - SALES[y], sum(v[1] for v in r))
    for y, a in ACCOUNTS.items(): print(y, "reste", posts(y)[3] - rest(y))
    for y in NET: a = ACCOUNTS.get(y, NOTICE_2025); print(y, [round(100 * p / a["ventes"], 2) for p in posts(y)], round(100 * a["net"] / a["ventes"], 2))
    print("cumul 2026", 280440 + 310430 + 354443 - NINE["2026"], "par jour", [(p[0], round(p[5] * 1000 / p[1] / p[4]), round(p[2] / p[1], 1), round(100 * p[3] / p[5], 2)) for p in PARK])
    print("jour fournisseurs", COST * TTC / 360, "delai", DEBT["2025"]["fournisseurs"] / (COST * TTC / 360), "stock", 124092 * 360 / COST, "taux", CHARGES / ((174825 + 127735) / 2), "largeur", TABLES["Barre"][1][99], TABLES["Barre"][1][-1])
