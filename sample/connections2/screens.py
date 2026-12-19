"""The pages of the report and everything they need from the model."""
import approach
import enroute
import native
import ramp

TABLES, MEASURES = {**enroute.TABLES, **ramp.TABLES}, {**enroute.MEASURES, **ramp.MEASURES}
CARDS = {**approach.CARDS, **enroute.CARDS, **ramp.CARDS}
COLORS = {"Ui surface": native.pick([], "surface"), "Ui ink": native.pick([], "ink"), "Ui muted": native.pick([], "muted"), **enroute.COLORS, **ramp.COLORS}


def pages(b, grid, _guids):
    return [m.page(b, grid) for m in (approach, enroute, ramp)]
