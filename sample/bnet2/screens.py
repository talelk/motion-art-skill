"""The pages, and the idea behind them: light inside glass is the chart, because a fibre network sells light that arrives in a home.

Cover the name and it stays the report of a fibre company: a lit window, a glass strand, a core or a splice carries every figure.

Page | question | object | one mark | what a choice moves | native visual with the same figures
Subscribers | how many homes are connected, and by which operator | a town at night over one glass tube | a house is one household in a hundred, the thickness of a colour is a share of all lines | an operator lights its own houses, a quarter moves the edge of the light | table of the operators
Use | how much data passes | a lamp of glass strands | a strand is five petabytes | a quarter adds amber strands above the first one | slicer of the quarters, table fixed and mobile
Speeds | which speeds people take | a stripped cable, seen on its cut | a core is one percent of subscribers | a year spreads the light from the middle to the rim | table of the speeds
Installation | how many visits a better first visit saves | an installer's splice tray | a sleeve is ten visits, a dot is one installation in a thousand | a rate mends or breaks sleeves | table of the rates

Two ideas left out: rays that cross the sea towards the island, which would suggest a route nobody published, and a telephone exchange, which shows equipment and not homes.
One strand crosses the four pages under the tabs. Light goes from the right to the left, as the reader does.
"""
import cablecut
import fountain
import splice
import street
from glass import COLORS as BASE

FROM_V1 = ("Quarters", "Subscriptions", "Speeds", "Use", "Rates", "Desk")
CARDS = {**street.CARDS, **fountain.CARDS, **cablecut.CARDS, **splice.CARDS}
COLORS = {**BASE, **street.CHANGE}
TABLES = {**street.TABLES, **fountain.TABLES, **cablecut.TABLES, **splice.TABLES}
CSS = fountain.CSS


def quiet(p):
    """The slicers are the only drivers. A click on a table row must not filter the pictures: their sentences are written for one quarter, year or rate."""
    kinds = {v["name"]: v["visual"]["visualType"] for v in p.visuals}
    p.interactions += [(a, z) for a, k in kinds.items() if k == "tableEx" for z, to in kinds.items() if z != a and to != "pageNavigator"]


def pages(b, grid, guids):
    out = [x.page(b, grid) for x in (street, fountain, cablecut, splice)]
    for p in out:
        quiet(p)
    return out
