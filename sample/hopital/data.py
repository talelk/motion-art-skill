"""Tables of the report, and where every figure comes from. The build stops when a table has no source or a total does not add up.

Every figure here is INVENTED for a demonstration, with realistic orders of magnitude for a regional hospital of 400 beds.
No real institution. The waiting figures come from a small queue model below, run on invented arrivals and discharges.
"""

# ---- The building: 12 services on 6 levels, two wings per level, 400 beds -----------------------------------------
# (id, name, level, wing 0 west 1 east, beds, base occupancy in summer, extra occupancy in the winter peak)
SERVICES = [
    (1, "Réanimation", 1, 0, 22, .78, .16), (2, "UHCD", 1, 1, 12, .70, .35),
    (3, "Maternité", 2, 0, 34, .68, .02), (4, "Pédiatrie", 2, 1, 24, .55, .40),
    (5, "Gériatrie", 3, 0, 50, .90, .17), (6, "Soins de suite", 3, 1, 34, .88, .08),
    (7, "Médecine interne", 4, 0, 48, .86, .22), (8, "Pneumologie", 4, 1, 36, .78, .30),
    (9, "Cardiologie", 5, 0, 36, .82, .12), (10, "Neurologie", 5, 1, 32, .84, .10),
    (11, "Orthopédie", 6, 0, 38, .74, .12), (12, "Chirurgie viscérale", 6, 1, 34, .72, .10),
]
BEDS = sum(s[4] for s in SERVICES)

# ---- The year 2025, month by month. WINTER is the weight of the epidemics (flu, bronchiolitis), 1 in January ---------
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
FULL = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
WINTER = [1.0, .85, .55, .35, .25, .2, .15, .05, .25, .45, .7, .95]
SUMMER_DIP = {11: .10, 12: .10, 9: .04, 10: .04}  # planned surgery slows down in August

# ---- The emergency department, one weekday, hour by hour -----------------------------------------------------------
ARRIVAL_SHAPE = [2.2, 1.8, 1.5, 1.3, 1.2, 1.3, 2.0, 3.2, 5.0, 6.4, 6.9, 6.8, 6.3, 6.1, 6.2, 6.0, 5.8, 5.6, 5.4, 5.0, 4.3, 3.6, 3.0, 2.6]
RELEASE_SHAPE = [0, 0, 0, 0, 0, 0, 0, .3, .6, 1.0, 1.6, 2.4, 3.2, 4.0, 4.8, 5.2, 5.0, 4.2, 3.0, 1.9, 1.0, .5, .2, .1]  # beds freed for the ED
DOCTORS = [4, 4, 3, 3, 3, 3, 4, 6, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 7, 6]  # patients first seen per hour
BOX_HOURS = 3.0  # average time in a box before the decision


def ed_day(winter, day_doctor=0, earlier=0, stock=0.0):
    """One weekday in steady state. Returns hourly rows and the totals.

    winter: 0 to 1. day_doctor: patients more seen per hour from 11 h to 20 h. earlier: ward discharges moved earlier, in hours.
    stock: beds held free for the ED at midnight, more than today. Admissions need a bed; the beds freed in the wards serve them in order.
    """
    arrivals = [a * (128 + 34 * winter) / sum(ARRIVAL_SHAPE) for a in ARRIVAL_SHAPE]
    admit = .20 + .05 * winter
    need = admit * sum(arrivals)
    shape = RELEASE_SHAPE[earlier:] + RELEASE_SHAPE[:earlier]
    release = [r * need / sum(shape) for r in shape]
    seen_cap = [d + (day_doctor if 11 <= h <= 20 else 0) for h, d in enumerate(DOCTORS)]
    wait, box, board, free = 0.0, 0.0, 0.0, 0.0
    net = 9 - 24 * winter + stock  # beds free minus patients waiting, at midnight: stays the same each day, because what comes in goes out
    board, free = max(0.0, -net), max(0.0, net)
    rows = []
    for day in range(8):
        for h in range(24):
            wait += arrivals[h]
            seen = min(wait, seen_cap[h])
            wait -= seen
            done = box / BOX_HOURS
            box += seen - done
            board += admit * done
            free += release[h]
            m = min(board, free)
            board, free = board - m, free - m
            if day == 7:
                rows.append((h, arrivals[h], wait, box, board, release[h]))
    return rows


def rounded(rows):
    """Whole patients for the drawing, one decimal for the arrivals."""
    return [(h, round(a, 1), round(w), round(x), round(b), round(r, 1)) for h, a, w, x, b, r in rows]


JANUARY = rounded(ed_day(1.0))
HOURS = [(h, f"{h:02d} h", *rest) for h, *rest in JANUARY]


def month_ed(m):
    rows = ed_day(WINTER[m])
    return (round(sum(r[1] for r in rows)), round(rows[8][4]), round(sum(r[4] for r in rows)))


ED = [(m + 1, *month_ed(m)) for m in range(12)]  # arrivals a day, stretchers waiting for a bed at 8 h, stretcher-hours a day

OCCUPATION = []
for m in range(12):
    for sid, _name, _level, _wing, beds, base, peak in SERVICES:
        occ = base + peak * WINTER[m] - (SUMMER_DIP.get(sid, 0) if m in (6, 7) else 0)
        OCCUPATION.append((m + 1, sid, round(beds * occ)))

# ---- Levers the committee can pull, each with its cost beside its gain ---------------------------------------------
# (n, label, service where beds open or 0, beds added, posts in FTE, cost in million euros a year, levels it touches, what it is, how the model changes). 0 is today, without a lever
LEVERS = [
    (0, "0. Sans levier", 0, 0, 0.0, 0.0, -1, -1, "Situation d'un jour de janvier, sans rien changer", {}),
    (1, "1. 16 lits de médecine", 7, 16, 21.0, 2.10, 4, 4, "16 lits ouverts en médecine interne, niveau 4", {"stock": 9}),
    (2, "2. Sorties avant 11 h", 0, 0, 3.0, .18, 1, 6, "Sorties avant 11 h dans les 12 services", {"earlier": 3}),
    (3, "3. UHCD : 8 lits de plus", 2, 8, 11.5, 1.05, 1, 1, "8 lits de plus à l'UHCD, niveau 1", {"stock": 6}),
    (4, "4. Un médecin, 11-21 h", 0, 0, 2.2, .42, 0, 0, "Un médecin de plus aux urgences, de 11 h à 21 h", {"day_doctor": 2}),
]


def lever_effect(change):
    rows = ed_day(1.0, **change)
    return round(rows[8][4]), round(sum(r[4] for r in rows)), round(sum(r[2] for r in rows))


BASE_EFFECT = lever_effect({})
LEVER_ROWS = [(n, label, sid, beds, fte, cost, *lever_effect(change), lo, hi, detail) for n, label, sid, beds, fte, cost, lo, hi, detail, change in LEVERS]

TABLES = {
    "Months": ([("Month", "int64"), ("Mois", "string"), ("Nom", "string")], [(i + 1, f"{i + 1:02d} {m}", FULL[i]) for i, m in enumerate(MONTHS)]),
    "Services": ([("Id", "int64"), ("Service", "string"), ("Level", "int64"), ("Wing", "int64"), ("Beds", "int64")], [s[:5] for s in SERVICES]),
    "Occupation": ([("Month", "int64"), ("Id", "int64"), ("Census", "int64")], OCCUPATION),
    "Urgences": ([("Month", "int64"), ("Arrivals", "int64"), ("Board8", "int64"), ("BoardHours", "int64")], ED),
    "Hours": ([("Hour", "int64"), ("Heure", "string"), ("Arrivees", "double"), ("Salle", "int64"), ("Boxes", "int64"), ("Couloir", "int64"), ("Liberes", "double")], HOURS),
    "Slots": ([("Slot", "int64")], [(i,) for i in range(1, 61)]),
    "Levers": ([("N", "int64"), ("Levier", "string"), ("Target", "int64"), ("Added", "int64"), ("FTE", "double"), ("Cost", "double"), ("Board8After", "int64"), ("HoursAfter", "int64"), ("SalleAfter", "int64"), ("LevelFrom", "int64"), ("LevelTo", "int64"), ("Detail", "string")], LEVER_ROWS),
    "Desk": ([("Id", "int64")], [(1,)]),  # holds the picture and colour measures
}
RELATIONSHIPS = [("Occupation", "Services", "Id"), ("Occupation", "Months", "Month"), ("Urgences", "Months", "Month")]
VISIBLE = {("Services", "Beds")}

SOURCES = {
    "sample": {"title": "Données inventées pour une démonstration : aucun établissement réel. Ordres de grandeur d'un hôpital régional de 400 lits", "page": "-", "dated": "2025 (fictif)", "read": "2026-12-21", "url": ""},
    "art": {"title": "Pictogrammes : Health Icons, CC0 1.0. Ambulance et soignants : Microsoft Fluent Emoji, licence MIT, Copyright (c) Microsoft Corporation, notice complète dans la description des mesures Card ground 1, 2, 3 et Card levers. Icône de lit vide : Lucide, ISC", "page": "-", "dated": "2026-12-21", "read": "2026-12-21", "url": "https://github.com/resolvetosavelives/healthicons ; https://github.com/microsoft/fluentui-emoji"},
    "model": {"title": "Calcul : modèle simple de file d'attente des urgences (data.py, ed_day), sur arrivées et sorties inventées", "page": "-", "dated": "2026-12-21", "read": "2026-12-21", "url": ""},
}
TABLE_SOURCES = {"Months": "sample", "Services": "sample", "Occupation": "sample", "Urgences": ["sample", "model"], "Hours": ["sample", "model"],
                 "Slots": "layout", "Levers": ["sample", "model"], "Desk": ["layout", "art"]}
TOTALS = [("Lits", [s[4] for s in SERVICES], 400, 0), ("Arrivées un jour de janvier", [h[2] for h in HOURS], ED[0][1], 1.5)]
CHECKS = [("Lits installés", "SUM ( Services[Beds] )", 400),
          ("Brancards à 8 h, janvier", "CALCULATE ( SUM ( Urgences[Board8] ), Months[Month] = 1 )", ED[0][2]),
          ("Arrivées par jour, janvier", "CALCULATE ( SUM ( Urgences[Arrivals] ), Months[Month] = 1 )", ED[0][1]),
          ("Brancards à 8 h, 16 lits de médecine", "CALCULATE ( SUM ( Levers[Board8After] ), Levers[N] = 1 )", LEVER_ROWS[1][6]),
          ("Lits occupés, janvier", "CALCULATE ( SUM ( Occupation[Census] ), Months[Month] = 1 )", sum(o[2] for o in OCCUPATION if o[0] == 1))]
CONFLICTS = []
# The Fluent Emoji paths are copied into these pictures: the MIT notice travels with them, in the Data pane
FLUENT = ("Contient des dessins de Microsoft Fluent Emoji. MIT License. Copyright (c) Microsoft Corporation. "
          "Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction, "
          "including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, "
          "subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. "
          "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. "
          "IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.")
NOTES = {
    **{card: FLUENT for card in ("Card ground 1", "Card ground 2", "Card ground 3", "Card levers")},
    "Occupied": "Lits occupés à minuit, moyenne du mois. Données inventées.",
    "Rate": "Taux d'occupation. Calcul : lits occupés / lits installés.",
    "Over": "Lits dressés au-delà de la capacité. Calcul : somme par service de max(0, occupés - lits).",
    "Board 8h": "Patients sur un brancard qui attendent un lit à 8 h. Calcul : modèle de file d'attente sur données inventées.",
    "Lever gain": "Brancards de moins à 8 h avec le levier choisi. Calcul : modèle de file d'attente.",
    "Lever cost": "Coût annuel du levier choisi, en millions d'euros. Hypothèse inventée.",
}

if __name__ == "__main__":
    print("beds", BEDS)
    print("ED by month (arrivals/day, stretchers 8 h, stretcher-hours/day)", ED)
    print("January hours", HOURS)
    print("levers", BASE_EFFECT, LEVER_ROWS)
    for m in (0, 6):
        occ = [o for o in OCCUPATION if o[0] == m + 1]
        print(MONTHS[m], sum(o[2] for o in occ), [(SERVICES[o[1] - 1][1], o[2], SERVICES[o[1] - 1][4]) for o in occ])
