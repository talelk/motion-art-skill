"""The pages of the report and everything they need from the model."""
import apron
import cost
import native
import runway

PAGES = [apron, cost, runway]
CARDS = {k: v for p in PAGES for k, v in p.CARDS.items()}
MEASURES = {k: v for p in PAGES for k, v in getattr(p, "MEASURES", {}).items()}
COLORS = {"Ui surface": native.pick([], "surface"), "Ui ink": native.pick([], "ink"), "Ui muted": native.pick([], "muted"), **{k: v for p in PAGES for k, v in getattr(p, "COLORS", {}).items()}}
TABLES = lambda v1: {t: v for p in PAGES for t, v in getattr(p, "TABLES", lambda _: {})(v1).items()}


def pages(b, grid, _guids):
    return [p.page(b, grid) for p in PAGES]
