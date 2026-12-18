"""Pages of the report: one stage with the answer as its title, then the detail on white. Change the hero drawing first: it makes the report the company's own."""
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
    """Backdrop. No filter changes it, so its motion never restarts."""
    rings = "".join(f"<circle r='{r}' pathLength='100' stroke-dasharray='{d}' stroke-width='{w}'/>" for r, d, w in ((420, "30 3.333", 20), (360, "1 1", 1.5), (300, "12 8", 10)))
    return svg(W, 600, f"<defs><linearGradient id='sky' x1='0' y1='0' x2='1' y2='.5'><stop offset='0' style='stop-color:{role('deep')}'/><stop offset='1' style='stop-color:{role('blue')}'/></linearGradient><clipPath id='in'><path d='M0 0H{W}V{EDGE}H0Z'/></clipPath></defs>"
               f"<rect width='{W}' height='{EDGE}' fill='url(#sky)'/><g clip-path='url(#in)'><g transform='translate(1010 320)' style='fill:none;stroke:{role('sky')}' opacity='.25'><g class='turn' style='animation-duration:180s'>{rings}</g></g></g>")


def hero():
    """One column for each year from zero, the chosen one in colour."""
    x, h = "560 + 200 * ( Years[Year] - 2022 )", "DIVIDE ( 330 * [Sales], 120 )"
    bars = each("ALL ( Years )", f"<g class='rise' style='{after('0.1 * ( Years[Year] - 2022 )')}'>{box(N(x), N(f'500 - {h}'), 120, N(h), tone('Years[Year] = __y', 'yellow', 'sky'), 'tile')}</g>"
                + words(N(f"{x} + 60"), N(f"488 - {h}"), T(dec("[Sales]")), "title", "white", anchor="middle") + words(N(f"{x} + 60"), 528, T('"" & Years[Year]'), "lead", "on-blue", anchor="middle"), "Years[Year]")
    title = headline(M, 190, [(f'"Sales reached " & {dec("[Sales]")}', "white"), ('"million in " & __y', "yellow")], f'IF ( ISBLANK ( [Sales before] ), "First year of the series", {signed("100 * [Growth]")} & "% in one year" )', note_color="on-blue")
    return svg(W, 600, words(M, 36, COMPANY, "lead", "white", True) + words(M, 54, STATUS, "small", "on-blue") + title + bars, "VAR __y = [Chosen year]")


CARDS = {"Card scene": stage(), "Card sales": hero(), "Card titles": svg(W, 290, section(M, 22, 640, "Regions", "Million") + section(M + 720, 22, 640, "Sales by year", "Million"))}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    p, n = blank(b, "Sales", grid), None
    picture(b, p, "Card scene", (0, 0, W, 600), "Backdrop", 0)
    picture(b, p, "Card sales", (0, 0, W, 600), "Sales for each year in million, the chosen year in colour", 0)
    n = Native(b, p)
    n.tabs((1240, 20, 160, 36), len(NAMES))
    tabs_look(n, p, "white", "blue", 14)
    year = slicer(b, p, "year", (M - 3, 320, 320, 32), "Years", "Year", YEARS[-1], count=4, radius=system.RADIUS["control"])
    picture(b, p, "Card titles", (0, 600, W, 290), "Titles of the table and the chart", 0)
    n.table("regions", (M - 8, 644, 656, 200), [(col("Sales", "Region"), "Region", 200, left), (m("Sales"), "Sales", 120), (m("Sales bar"), " ", 200, {"bar": "sky", **left}), (m("Growth"), "In one year", 120, {"color": "Color region"})], (m("Sales"), "Descending"), "Sales and growth of each region")
    open_table(b, p)
    p.interactions.append((year, n.chart("trend", (M + 712, 644, 648, 210), "columnChart", col("Years", "Year"), m("Sales"), "Color line", "Sales by year", axis="Categorical")))
    return [p]
