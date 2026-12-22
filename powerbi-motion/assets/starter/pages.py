"""Placeholder page: it proves that the engine works. Replace its layout, pictures, controls and fonts with those of the accepted style frame.

Each picture carries data-starter, and deliver.py refuses a client report that still holds one."""
import system
from frame import picture, slicer
from kit import blank, color, formats, headline, open_table, section, tabs_look
from native import Native
from system import N, T, after, box, each, role, svg, tone, words

from data import YEARS

W, M, EDGE = 1440, 40, 566
NAMES = ["Sales"]
COMPANY, STATUS = "Company name", "Concept with sample data"  # with published figures: "Unofficial concept, published figures"
dec, num, signed, pct = formats("en-US")
COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color region": color([("[Growth] < 0", "red-strong")], "ink")}


def stage():
    """Ground layer, which no choice redraws. Replace it with the place of your idea: a site, a sky, a sheet of paper."""
    grid = "".join(f"<path d='M{x} 0V{EDGE}'/>" for x in range(0, W + 1, 80)) + "".join(f"<path d='M0 {y}H{W}'/>" for y in range(0, EDGE + 1, 80))
    return svg(W, 600, f"<g data-starter='ground'/><rect width='{W}' height='{EDGE}' style='fill:{role('pale')}'/><g style='stroke:{role('line')};stroke-width:1'>{grid}</g>")


def hero():
    """A wireframe that keeps its place until you draw the scene of your idea, read in references/concept.md.

    It is plain on purpose: copying it would make every report the same. data-starter marks it, and check_design.py reports it while it is here.
    It still shows what the scene must do: one mark for each year, the chosen one lit, the figure written in the drawing."""
    x, h = "560 + 200 * ( Years[Year] - 2022 )", "DIVIDE ( 330 * [Sales], 120 )"
    marks = each("ALL ( Years )", f"<g class='rise' style='{after('0.1 * ( Years[Year] - 2022 )')}'><rect x='{N(x)}' y='{N(f'500 - {h}')}' width='120' height='{N(h)}' style='fill:none;stroke-width:2;stroke-dasharray:6 4;stroke:{tone('Years[Year] = __y', 'ink', 'subtle')}'/></g>"
                 + words(N(f"{x} + 60"), N(f"488 - {h}"), T(dec("[Sales]")), "title", "ink", anchor="middle") + words(N(f"{x} + 60"), 528, T('"" & Years[Year]'), "lead", "muted", anchor="middle"), "Years[Year]")
    title = headline(M, 190, [(f'"Sales reached " & {dec("[Sales]")}', "ink"), ('"million in " & __y', "muted")], f'IF ( ISBLANK ( [Sales before] ), "First year of the series", {signed("100 * [Growth]")} & "% in one year" )')
    sign = words(W - M, 548, "Scene to draw: replace hero() in pages.py", "small", "muted", anchor="end")
    tray = box(M - 7, 316, 334, 40, "ink", "control")  # for the default colours of the slicer, change both
    return svg(W, 600, f"<g data-starter='scene'>{sign}</g>" + tray + words(M, 36, COMPANY, "lead", "ink", True) + words(M, 54, STATUS, "small", "muted") + title + marks, "VAR __y = [Chosen year]")


CARDS = {"Card scene": stage(), "Card sales": hero(), "Card titles": svg(W, 290, "<g data-starter='titles'/>" + section(M, 22, 640, "Regions", "Million") + section(M + 720, 22, 640, "Sales by year", "Million"))}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    p, n = blank(b, "Sales", grid), None
    picture(b, p, "Card scene", (0, 0, W, 600), "Backdrop", 0)
    picture(b, p, "Card sales", (0, 0, W, 600), "Sales for each year in million, the chosen year in colour", 0)
    n = Native(b, p)
    n.tabs((1240, 20, 160, 36), len(NAMES))
    tabs_look(n, p, "ink", "surface", 14)
    year = slicer(b, p, "year", (M - 3, 320, 320, 32), "Years", "Year", YEARS[-1], count=4, radius=system.RADIUS["control"])
    picture(b, p, "Card titles", (0, 600, W, 290), "Titles of the table and the chart", 0)
    n.table("regions", (M - 8, 644, 656, 200), [(col("Sales", "Region"), "Region", 200, left), (m("Sales"), "Sales", 120), (m("Sales bar"), " ", 200, {"bar": "sky", **left}), (m("Growth"), "In one year", 120, {"color": "Color region"})], (m("Sales"), "Descending"), "Sales and growth of each region")
    open_table(b, p)
    p.interactions.append((year, n.chart("trend", (M + 712, 644, 648, 210), "columnChart", col("Years", "Year"), m("Sales"), "Color line", "Sales by year", axis="Categorical")))
    return [p]
