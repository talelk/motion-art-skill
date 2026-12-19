"""Published figures on fibre in Bahrain. Nothing is invented.

Subscriptions: Telecommunications Regulatory Authority (TRA), quarterly market indicators, raw data annex. Q2 2024 to Q1 2025 come from the Q2 2025 report, Q2 2025 to Q2 2026 from the Q2 2026 report.
These are retail subscriptions sold by the operators, not customers of BNET. The "others" rows stay the same from Q4 2024 on: the regulator carries them forward.
In Q2 2025 the four business rows add up to 12,415 but the regulator prints 12,226, in both reports. This report keeps the rows, so that quarter stands 189 above the printed total of 182,074.
Traffic: Q2 2026 report, page 14, one series for all nine quarters. Households: 244,976, the 2025 count used by the Q2 2026 report. Older reports divide by 285,024, so their penetration cannot be compared.
Speeds and yearly use: annual market indicators, December 2025, pages 22 and 24. The speed shares are rounded by the regulator and add up to 99 or 100.
Installations: BNET press release, January to October. READ ONLY THROUGH SEARCH EXCERPTS, because the site refuses automated reading. Excerpts say 2026 (release of 20 November 2026), but one files the same release under 2025, so the page states no year. Check the text before publishing.
"""
import math

HOUSEHOLDS = 244976
QUARTERS = ["2024 Q2", "2024 Q3", "2024 Q4", "2025 Q1", "2025 Q2", "2025 Q3", "2025 Q4", "2026 Q1", "2026 Q2"]
OPERATORS = ["بتلكو", "زين", "إس تي سي", "مشغلون آخرون"]
HOMES = [[125740, 125853, 125681, 125647, 125534, 124740, 123940, 123677, 123023], [17362, 18243, 19345, 19972, 20717, 21469, 22067, 22553, 22902],
         [13649, 13237, 12886, 12661, 13147, 14397, 15163, 15293, 15876], [10120, 10368, 10450, 10450, 10450, 10450, 10450, 10450, 10450]]
BUSINESS = [[1085, 1045, 986, 971, 960, 894, 847, 823, 799], [2148, 2437, 2540, 2807, 3372, 3795, 4379, 4585, 4862],
            [3007, 4052, 3550, 3697, 3907, 4212, 4466, 4623, 4719], [4265, 4313, 4176, 4176, 4176, 4176, 4176, 4176, 4176]]
HOME_TOTALS = [166871, 167701, 168362, 168730, 169848, 171056, 171620, 171973, 172251]  # published, used as a check
BUSINESS_TOTALS = [10505, 11847, 11252, 11651, 12226, 13077, 13868, 14207, 14556]
TRAFFIC = [290, 301, 307, 313, 342, 346, 358, 387, 405]  # petabytes in the quarter

# Each name starts and ends with an Arabic word: a table cell that reads from left to right then still shows it in the right order.
TIERS = ["جيجابت واحد فأكثر", "من 500 ميجابت إلى أقل من جيجابت", "من 300 إلى أقل من 500 ميجابت", "من 100 إلى أقل من 300 ميجابت", "أقل من 100 ميجابت"]
SPEEDS = {2018: (0, 0, 0, 2, 97), 2019: (0, 0, 0, 5, 94), 2020: (0, 0, 0, 5, 95), 2021: (0, 4, 0, 16, 80), 2022: (1, 4, 0, 17, 78), 2023: (1, 4, 2, 60, 32), 2024: (1, 4, 2, 78, 14)}
USE = [(2019, 203, 15), (2020, 279, 22), (2021, 381, 25), (2022, 389, 27), (2023, 458, 28), (2024, 490, 30)]  # GB a month: fixed wired, mobile

INSTALLS, DAYS = 27161, 304  # January to October, not a leap year
RATES = [("95%", .95), ("96%", .96), ("97%", .97), ("98%", .98), ("98.2%", .982)]

# Page 2: a head of light. Strand n ends at radius R * sqrt(n / 81), so its area follows the traffic. One strand is 5 petabytes.
CX, CY, R, STRANDS, PB = 470, 316, 212, 81, 5


def strands():
    rows = []
    for n in range(1, STRANDS + 1):
        a, r = n * math.pi * (3 - math.sqrt(5)), R * math.sqrt(n / STRANDS)
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        rows.append((n, round(x, 1), round(y, 1), f"M{CX} 575Q{CX + (x - CX) * .12:.0f} {(y + 575) / 2 - 10:.0f} {x:.0f} {y:.0f}"))
    return rows


TABLES = {
    "Quarters": ([("Quarter", "string"), ("N", "int64"), ("Petabytes", "int64")], [(q, i, TRAFFIC[i - 1]) for i, q in enumerate(QUARTERS, 1)]),
    "Subscriptions": ([("Quarter", "string"), ("Operator", "string"), ("Period", "int64"), ("Home lines", "int64"), ("Business lines", "int64")],
                      [(q, o, i + 1, HOMES[k][i], BUSINESS[k][i]) for k, o in enumerate(OPERATORS) for i, q in enumerate(QUARTERS)]),
    "Houses": ([("House", "int64"), ("Street", "int64"), ("Place", "int64")], [(n + 1, n // 20, n % 20) for n in range(100)]),
    "Strands": ([("Strand", "int64"), ("Tip x", "double"), ("Tip y", "double"), ("Route", "string")], strands()),
    "Speeds": ([("Year", "int64"), ("Tier", "string"), ("Rank", "int64"), ("Percent", "int64")], [(y, TIERS[i], i + 1, v) for y, row in SPEEDS.items() for i, v in enumerate(row)]),
    "Cores": ([("Core", "int64")], [(n,) for n in range(1, 101)]),
    "Use": ([("Use year", "int64"), ("Fixed GB", "int64"), ("Mobile GB", "int64")], USE),
    "Rates": ([("Rate", "string"), ("Success", "double")], RATES),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Subscriptions", "Quarters", "Quarter")]
