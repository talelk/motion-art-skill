# Designed dashboard pages

Use this for a request such as "make it look like ChartCraft". The worked example is the Connections desk edition: [desk.py](../assets/desk/desk.py) (decision page), [desk_pages.py](../assets/desk/desk_pages.py) (network and cabin pages).

## What makes the page look designed

1. One hero object in the middle, about half the page wide, that carries data: an aircraft cutaway with one figure per passenger, a distance map, a seat plan. It has no frame. The panels have one.
2. Panels of different sizes and forms around it. Never a strip of equal cards. Use people, dots, areas, bars against a budget, a calendar grid or a ranked list according to the question.
3. One dark panel for the decision or the densest view. Everything else stays light.
4. A header with the question, page buttons and the computed answer in one sentence.
5. One meaning per color on every page. Here amber means connecting or watch, teal seated or good, red missed or over budget.
6. A selection dims the other marks and keeps them visible, so the comparison survives the filter.
7. Controls that belong to a chart sit on its axis. The nine wait buttons are the category axis of the nine columns.

## How it is built

- Each panel is one native image visual bound to one DAX measure that returns an SVG. Templates use `{{n: coordinate}}`, `{{i: whole number}}`, `{{t: escaped text}}` and `{{s: raw SVG}}`. Use `n` for every position: `i` adds a thousands separator and breaks geometry above 999.
- `n` adds 0 so a blank measure becomes a valid length.
- Repeated marks come from `CONCATENATEX`. Hundreds of dots are two rectangles with a pattern fill.
- Filters are native button slicers (`advancedSlicerVisual`). Their JSON follows a report saved by Power BI. Page buttons use `actionButton` with `PageNavigation`.
- The map is Natural Earth data (public domain) projected around the hub, with compressed distance and labelled rings.
- Give the hero's custom visual the `model` look. See [Flight Deck](flightdeck.md).

## Check before delivery

Judge one full page at its real size before building the next one. Then render every page with no selection, one selection and the emptiest selection. Check clipped text, marks outside their panel, labels over marks and blanks in geometry.

Not verified in Power BI Desktop: slicer and button appearance, transparency of the custom visual over the page, and the time Desktop takes for the two largest images (about 20,000 characters each). SVG text uses Segoe UI and falls back to Arial on machines without it.
