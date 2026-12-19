"""Chiffres publiés par Keyrus. Rien n'est inventé. Comptes consolidés, en millions d'euros.

Sources, communiqués de Keyrus diffusés par Actusnews et lus sur Boursorama :
résultats semestriels 2025 (29/09/2025) et 2026 (30/09/2026), résultats annuels 2018 à 2025 (dernier : 23/04/2026), et un communiqué par opération.
Un pourcentage publié est une donnée : il n'est pas recalculé à partir de montants arrondis. "calculé" : total annuel moins premier semestre, ou somme d'arrondis.
"""
# Semestre : segment -> (chiffre d'affaires, résultat opérationnel courant, résultat opérationnel)
PUBLISHED = {
    "2024 S1": {"Grands Comptes": (130.6, 1.5, .1), "Mid-Market": (47.5, 3.0, 2.8), "Groupe": (178.1, 4.5, 3.0)},
    "2025 S1": {"Grands Comptes": (118.6, -.9, 12.3), "Mid-Market": (51.7, 3.5, 2.4), "Groupe": (170.2, 2.6, 14.7)},
    "2026 S1": {"Grands Comptes": (112.7, 1.6, -.5), "Mid-Market": (57.5, 3.1, 3.1), "Groupe": (170.2, 4.7, 2.6)},
}
YEARS = {"2024": {"Grands Comptes": (259.6, 9.0, 2.8), "Mid-Market": (95.0, 5.9, 5.2), "Groupe": (354.6, 15.0, 8.0)},
         "2025": {"Grands Comptes": (228.0, 3.3, 10.9), "Mid-Market": (103.7, 7.5, 4.6), "Groupe": (331.7, 10.8, 15.5)}}
SEGMENTS = ["Grands Comptes", "Mid-Market", "Groupe"]
HALVES = {**PUBLISHED, **{f"{y} S2": {s: tuple(round(a - b, 1) for a, b in zip(YEARS[y][s], PUBLISHED[f"{y} S1"][s])) for s in SEGMENTS} for y in YEARS}}

# Premier semestre 2026. (variation publiée, variation organique, statut de la variation organique)
# Grands Comptes : base 118,6 - 9,0 + 0,2 = 109,8, l'effet de change lui revient puisque le Mid-Market a la même croissance publiée et organique.
SCOPE, FX, BASE = -9.0, .2, 161.4
GROWTH = {"Groupe": (-.1, 5.4, "publié"), "Grands Comptes": (-5.0, 2.6, "calculé"), "Mid-Market": (11.2, 11.2, "publié")}
NET = {"2025 S1": 11.0, "2026 S1": .4}
GAIN = 16.2  # plus-value de cession des activités Life Sciences CRO, premier semestre 2025

# Dette nette et trésorerie nette n'ont pas la même définition : la seconde est la trésorerie moins les découverts bancaires.
CASH = [("déc. 2024", 34.3, 46.3), ("juin 2025", None, 48.4), ("déc. 2025", 38.5, 46.4), ("juin 2026", 47.2, 35.2)]

# Chiffres annuels tels que publiés la première fois, sans retraitement
HISTORY = {"2018": (273.2, 14.8), "2019": (286.7, 5.6), "2020": (260.9, 9.1), "2021": (289.1, 10.2), "2022": (351.9, 16.1), "2023": (370.3, 17.7), "2024": (354.6, 15.0), "2025": (331.7, 10.8)}

# Opérations : société, sens, date, ordre, contrepartie, pays, métier, chiffre d'affaires annuel publié, précision
DEALS = [
    ("Life Sciences CRO", "Cessions", "juin 2025", 202506, "Astek", "International", "Études cliniques", 22.2, "consolidé 2024"),
    ("Agence Digitale", "Cessions", "nov. 2025", 202511, "Datasolution", "France", "UX et e-commerce", 3.5, "environ"),
    ("Vuealta", "Acquisitions", "janv. 2026", 202601, "", "Singapour, R.-Uni", "Planification Anaplan", 4.0, "annuel"),
    ("NetPartners", "Acquisitions", "mai 2026", 202605, "", "Brésil", "Planification IBM", None, ""),
    ("inlumi", "Acquisitions", "juil. 2026", 202607, "", "Pays-Bas", "Consolidation OneStream", 28.0, "environ"),
    ("Vision.bi", "Cessions", "août 2026", 202608, "Deloitte Israel", "Israël", "Data et analytics", None, ""),
    ("Xiomega Consulting", "Cessions", "sept. 2026", 202609, "oXya", "France", "Conseil SAP", None, ""),
    ("Profit&", "Acquisitions", "nov. 2026", 202611, "", "Royaume-Uni", "Planification Anaplan", None, ""),
]

# Croissance du chiffre d'affaires au premier semestre 2026, par zone du segment Grands Comptes
# zone : (variation, base indiquée par le communiqué, latitude, longitude, décalage de l'étiquette en pixels, commentaire)
ZONES = {
    "France": (9.6, "organique", 46.8, 2.4, (64, 4), "Les taux d'occupation ont retrouvé le niveau du marché au 2e trimestre."),
    "Royaume-Uni": (-9.5, "non précisée", 54, -2, (-58, -8), "Pression sur les prix et cycles de vente plus longs."),
    "Ibérique": (-7.7, "non précisée", 40, -4, (-54, 18), "Pression sur les prix et cycles de vente plus longs."),
    "Benelux": (3.2, "non précisée", 51.8, 5, (48, -38), "En progrès dans une Europe pénalisée hors de France."),
    "Israël": (11.5, "non précisée", 31.5, 34.9, (16, -30), "La filiale israélienne Vision.bi a été cédée le 31 août 2026."),
    "Amérique du Nord": (-17.7, "constante", 41, -98, (0, -30), "Le chiffre d'affaires recule, mais la rentabilité s'améliore."),
    "Amérique latine": (-3.8, "non précisée", -12, -55, (-8, 30), "Le recul a lieu malgré une bonne dynamique commerciale au Brésil."),
    "Afrique et Moyen-Orient": (.9, "non précisée", 5, 20, (0, 34), "Une zone quasi stable au premier semestre."),
    "Asie": (-3.1, "non précisée", 25, 104, (40, -16), "Vuealta, présent à Singapour, a rejoint le groupe en janvier 2026."),
}

# Les trois activités du nuage. Le communiqué donne l'EPM à part : on le retire des Grands Comptes pour ne rien compter deux fois.
EPM = (19.1, 32.3, 5.5)
ACTIVITIES = [("Grands Comptes hors EPM", "sky", round(112.7 - EPM[0], 1), "calculé"), ("Mid-Market", "violet", 57.5, "+11,2 % publié et organique"), ("Pilotage EPM", "orange", EPM[0], "+32,3 % publié, +5,5 % organique")]
FLOWS = [("Ce qui sort", "out", SCOPE), ("Ce qui entre", "in", round(170.2 - BASE, 1)), ("Ce qui reste", "base", BASE)]


def steps(half, gain):
    """Marches du résultat opérationnel courant au résultat net : (ordre, ligne 1, ligne 2, valeur, début, fin publié, début, fin hors plus-value)."""
    _, current, operating = PUBLISHED[half]["Groupe"]
    net, r = NET[half], lambda v: round(v, 1)
    other, below = r(operating - gain - current), r(net - operating)
    rows, a, b = [(1, "Opérationnel", "courant", current, 0, current, 0, current)], current, current
    if gain:
        rows.append((2, "Plus-value", "Life Sciences", gain, a, r(a + gain), b, b)); a = r(a + gain)  # noqa: E702
    for n, one, two, v in ((3, "Autres éléments", "opérationnels", other), (4, "Financier,", "impôts et divers", below)):
        rows.append((n, one, two, v, a, r(a + v), b, r(b + v))); a, b = r(a + v), r(b + v)  # noqa: E702
    return [(half, *x) for x in [*rows, (5, "Résultat", "net", net, 0, a, 0, b)]]


STEPS = steps("2025 S1", GAIN) + steps("2026 S1", 0)
TABLES = {
    "Operation": ([("Société", "string"), ("Sens", "string"), ("Date", "string"), ("Ordre", "int64"), ("Mois", "string"), ("Contrepartie", "string"), ("Pays", "string"), ("Métier", "string"), ("CA annuel", "double"), ("Précision", "string")], [(*d[:4], f"{d[3] // 100}-{d[3] % 100:02}", *d[4:]) for d in DEALS]),
    "Activite": ([("Activité", "string"), ("Teinte", "string"), ("Montant", "double"), ("Précision", "string"), ("Ordre", "int64")], [(*a, i) for i, a in enumerate(ACTIVITIES, 1)]),
    "Flux": ([("Flux", "string"), ("Sens", "string"), ("Montant", "double"), ("Ordre", "int64")], [(*f, i) for i, f in enumerate(FLOWS, 1)]),
    "Semestre": ([("Semestre", "string"), ("Rang", "int64"), ("Segment", "string"), ("CA", "double"), ("ROC", "double"), ("RO", "double"), ("Statut", "string")],
                 [(h, i, s, *HALVES[h][s], "publié" if h in PUBLISHED else "calculé") for i, h in enumerate(sorted(HALVES)) for s in SEGMENTS]),
    "Zone": ([("Zone", "string"), ("Variation", "double"), ("Base", "string"), ("Latitude", "double"), ("Longitude", "double"), ("Dx", "int64"), ("Dy", "int64"), ("Commentaire", "string"), ("Rang", "int64")],
             [(z, v, b, la, lo, *d, note, sorted(ZONES, key=lambda k: -ZONES[k][0]).index(z) + 1) for z, (v, b, la, lo, d, note) in ZONES.items()]),
    "Lecture": ([("Lecture", "string")], [("Hors plus-value",), ("Publié",)]),
    "Marche": ([("Semestre", "string"), ("N", "int64"), ("L1", "string"), ("L2", "string"), ("Valeur", "double"), ("A", "double"), ("B", "double"), ("C", "double"), ("D", "double")], STEPS),
    "Bilan": ([("Fin", "string"), ("Rang", "int64"), ("Dette", "double"), ("Trésorerie", "double")], [(d, i, *v) for i, (d, *v) in enumerate(CASH)]),
    "Exercice": ([("Année", "string"), ("CA annuel", "double"), ("ROC annuel", "double")], [(y, *v) for y, v in HISTORY.items()]),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = []


if __name__ == "__main__":
    near = lambda a, b, t=.11: abs(a - b) <= t
    for h, s in HALVES.items():
        assert all(near(a + b, c, .21 if h.endswith("S2") else .11) for a, b, c in zip(*(s[k] for k in SEGMENTS))), (h, s)
    assert near(170.2 + SCOPE + FX, BASE, .01) and near(100 * (112.7 / (118.6 + SCOPE + FX) - 1), 2.6, .06)
    assert near(100 * (170.2 / BASE - 1), 5.4) and near(100 * (112.7 / 118.6 - 1), -5) and near(100 * (57.5 / 51.7 - 1), 11.2)
    assert near(sum(a[2] for a in ACTIVITIES), 170.2, .01) and near(BASE - SCOPE, 170.4) and near(109.8 + 51.6, BASE, .01)
    ends = {s[0]: (s[6], s[8]) for s in STEPS if s[1] == 5}
    assert ends == {"2025 S1": (11.0, -5.2), "2026 S1": (.4, .4)}, ends  # -5,2 figure dans le communiqué
    print("Comptes cohérents.", {h: HALVES[h]["Groupe"] for h in sorted(HALVES)}, *STEPS, sep="\n")
