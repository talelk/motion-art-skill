"""Tables of the report, and where every figure comes from. The build stops when a table has no source or a total does not add up."""
YEARS = [2022, 2023, 2024, 2025]
SALES = {"North": [42.0, 45.5, 49.0, 55.5], "Centre": [30.0, 31.5, 30.5, 33.0], "South": [18.0, 20.0, 24.5, 28.5]}

TABLES = {
    "Years": ([("Year", "int64")], [(y,) for y in YEARS]),
    "Sales": ([("Year", "int64"), ("Region", "string"), ("Amount", "double")], [(y, r, v[i]) for r, v in SALES.items() for i, y in enumerate(YEARS)]),
    "Desk": ([("Id", "int64")], [(1,)]),  # holds the picture and colour measures
}
RELATIONSHIPS = [("Sales", "Years", "Year")]
VISIBLE = {("Years", "Year"), ("Sales", "Year")}

# One entry for each document: title, page, dated, read (the day you read it) and url.
SOURCES = {}
# Every table: a key of SOURCES, a list of keys, or "sample" (invented), "computed" (from other tables), "layout" (positions, no business figure).
TABLE_SOURCES = {"Years": "layout", "Sales": "sample", "Desk": "layout"}
# (name, parts, published total, rounding allowed)
TOTALS = [("Sales 2025", [v[-1] for v in SALES.values()], 117.0, .05)]
# Figures copied from the documents: (label, DAX, expected[, slack]). They fill the hidden "Acceptance" page, where the Power BI engine checks itself.
CHECKS = [("Sales 2025", "CALCULATE ( [Sales], Years[Year] = 2025 )", 117.0), ("Growth 2025, %", "CALCULATE ( 100 * [Growth], Years[Year] = 2025 )", 12.5, .05)]
# (figure, value kept, document, value set aside, document, reason)
CONFLICTS = []
# {measure: one sentence for the Data pane of Power BI: what it counts, and its formula when you computed it}
NOTES = {"Growth": "Change of sales on the year before. Computed: (sales - sales before) / sales before."}
