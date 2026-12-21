# Gallery: the level to reach

Open the captures in `assets/gallery/` before choosing an idea, and again when you judge your pages. The folders are ranked, best first, by the owner of the skill. Each one is a report of this skill seen in its browser preview. Their code is in the repository beside the skill, `sample/<name>`, and is not in an installed copy. You do not need the code: the captures show the finish to reach.

## Contents

- What the six share
- The six reports
- What a weak report looks like
- How to use the gallery

## What the six share

- **The trade's object is the chart.** A banknote cut into the shares of the income, a sheaf of spaghetti whose strands are the tonnage, an aircraft whose windows are the seats sold, an airport map where the walking time is the radius. Remove the object and the main figure is lost.
- **One mark, one unit, printed on the page.** "1 spaghetti = 1 % of the tonnage", "one window = a row of six seats", "an article is worth 25 million dinars". The reader can count.
- **The hero takes half the page or more,** and the figures are pinned on it with pills and wires. The cards stand in its margin. Nothing looks like a grid of equal tiles.
- **A finished hand.** Volume and light, many small marks beside a few large ones, a textured ground (guilloche, cloth, paper, a sky). No flat card on a white page.
- **The small cards speak the same language.** The bank's bar chart is hatched like a banknote, the airline's days are fuselage windows, the store's quarters are shelves.
- **A sentence that concludes,** computed from the data, as the title.

## The six reports

| Rank | Folder | Trade | The idea | Look at |
| --- | --- | --- | --- | --- |
| 1 | `1-bt2` | Bank | 100 dinars of income as a banknote cut into the slices that leave it: salaries, taxes, costs. What stays is the note left in the hand | Guilloche, engraved door, the cut edges, the UV lamp switch |
| 2 | `2-warda2` | Pasta maker | A sheaf of spaghetti fanning out to the six markets, one strand per percent | Photo-real material drawn in SVG, a deep red ground, a giant serif figure |
| 3 | `3-nouvelair2` | Airline | The aircraft is the month: yellow windows are the seats sold, clouds the late flights | A flat illustrated sky and sea, a huge figure pair, the days as fuselage windows |
| 4 | `4-connections2` | Hub airport | The terminal map: one circle is the time a connection can wait, the passengers are dots on the way to the gate | A schematic plan with depth, a ruler slicer, a cost profile that names the cheapest wait |
| 5 | `5-bnet2` | Fibre installer | A fibre cabinet where each spliced strand is ten visits: red strands are the visits to redo | Instrument idiom on a dark ground, right to left in Arabic |
| 6 | `6-mg2` | Retail | A shop shelf per quarter, filled with the fruit of the season, one article per 25 million | A shopping bag whose height is the sales, the awning and price tags |

Each folder holds every page at state 0. Look at all of them: the second page of a good report opens one part of the first, closer, in the same hand.

## What a weak report looks like

These passed every check of the skill of that time, at 0 STOP and 0 LOOK, and a reviewer refused them by eye:

- **Product photos above generic gauges.** Five packs, each under a half-circle meter. The pack does not hold the figure, and the gauge would suit any trade.
- **A truck as a box of bars.** A flat vehicle outline around a horizontal bar chart, on a plain ground. The truck carries no quantity that the eye reads as a load.
- **Cups as a bar chart.** Four cups of different heights in a row, then a table and a column chart. It is a bar chart wearing a costume.
- **A chain of boxes.** Five equal rounded boxes joined by arrows, a drop of red between them for the loss. No place, no volume, and the last box runs off the page.

The fix is never a better gauge. Go back to [Concept](concept.md#2-find-the-one-idea): what does the trade build, carry or fill, and how can its own form hold the figure? A dairy might show a cut-away plant whose tanks are the volumes, a refrigerated aisle whose empty slots are the stock-outs, or a map of chilled trucks whose loads are the deliveries.

## How to use the gallery

1. Before sketching, look at the six first pages. Write in one line what your report will do as well as the one nearest to your trade.
2. Sketch three ideas, see [Concept](concept.md#2-find-the-one-idea), and keep them in `concepts/` beside `report.py`.
3. After the preview, build the sheet: `python3 scripts/contact_sheet.py sheet.png captures --gallery`. It adds one row from each gallery report under your own.
4. Give the sheet to a reviewer who has not seen the code, and write the answer in `review.md`. See [Concept](concept.md#8-judge-class-not-only-defects). `deliver.py` reads that file.
