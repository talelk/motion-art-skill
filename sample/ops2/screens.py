"""The pages of the report and everything they need from the model.

The idea: the split-flap board is the chart, because one flap is one thing counted: a flight, a seat in a hundred, ten thousand dirhams.
Left out: the runway as a time axis (it belongs to the chart of the Connections desk), and a wall of boarding passes (no figure per passenger in the data).
The hold and the cabin of sample/build.py are not here: the Connections desk answers them. This report answers the month.

Page | question | object | one mark | what a choice moves | same figures in native
Month | was it on time and full, and which route hurts? | departure board and station clock | a yellow flap is a late flight, a seat flap is one seat in a hundred | days: every figure turns from the month to those days; route: its row turns yellow, the clock and the sentences follow | table of Cost (on time)
Days | on which days? | wall of 630 flaps | one flap is one flight | day: a light on its column, the big flaps turn to it; route: its band stays lit, the worst four days move | chart of missed connections
Cost | did delay cost more than planned? | counter and six lengths of flaps | one flap is 10,000 MAD, red past the budget | route: the counter turns; goal: the flaps it saves become hollow | table of cost, budget and gap
"""
import cost
import days
import month
import native

PAGES = [month, days, cost]
CARDS = {k: v for p in PAGES for k, v in p.CARDS.items()}
COLORS = {"Ui surface": native.pick([], "surface"), "Ui ink": native.pick([], "ink"), "Ui muted": native.pick([], "muted"), **days.COLORS, **cost.COLORS}


def pages(b, grid, _guids):
    return [p.page(b, grid) for p in PAGES]
