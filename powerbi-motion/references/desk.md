# Designed dashboard pages

Use this for a request such as "make it look like ChartCraft". The worked example is the Connections desk edition: [tokens.json](../assets/desk/tokens.json) (every colour, size and corner), [system.py](../assets/desk/system.py) (shared parts), [frame.py](../assets/desk/frame.py) (rail, header, slicers), [desk.py](../assets/desk/desk.py) (decision page), [desk_pages.py](../assets/desk/desk_pages.py) (network, cabin and design system pages).

## What makes the page look designed

1. One hero object in the middle, about half the page wide, that carries data: an aircraft cutaway with one figure per passenger, a distance map, a seat plan. It stands on a large quiet stage with its controls and legend.
2. Panels of different sizes and forms around it. Never a strip of equal cards. Use people, dots, areas, bars against a budget, a calendar grid or a ranked list according to the question.
3. One dark panel for the decision or the densest view. Everything else stays light.
4. A header with the question, page buttons and the computed answer in one sentence.
5. One meaning per color on every page. Here amber means connecting or watch, teal seated or good, red missed or over budget.
6. A selection dims the other marks and keeps them visible, so the comparison survives the filter.
7. Controls that belong to a chart sit on its axis. The nine wait buttons are the category axis of the nine columns.

## Design system

- Change the look in `tokens.json`. Panels name roles (`teal`, `muted`, `night-line`), never hex values. A new colour is a new role in both themes.
- Seven text styles, six corner radii, spacing in steps of 4, a 16 px grid. One icon set and one typeface.
- Quiet states use their own roles (`teal-soft`, `n-red-dim`). Opacity makes colours muddy on dark panels.
- Light and dark come from the `Desk style` measure, which reads a disconnected `Theme` table. Slicer colours follow through small colour measures.
- Build panels with `panel`, `words`, `box`, `chip`, `key`, `icon` and `dots`. Extend `system.py` before drawing a one-off.
- `tests/test_desk.py` rejects a literal colour, an unknown text style or corner, low text contrast and uneven gaps.

## How it is built

- Each panel is one native image visual bound to one DAX measure that returns an SVG. Templates use `{{n: coordinate}}`, `{{i: whole number}}`, `{{t: escaped text}}` and `{{s: raw SVG}}`. Use `n` for every position: `i` adds a thousands separator and breaks geometry above 999.
- `n` adds 0 so a blank measure becomes a valid length.
- Repeated marks come from `CONCATENATEX`. Hundreds of dots are two rectangles with a pattern fill.
- Filters are native button slicers (`advancedSlicerVisual`). Their JSON follows a report saved by Power BI. Page buttons use `actionButton` with `PageNavigation`.
- The map is Natural Earth data (public domain) projected around the hub, with compressed distance and labelled rings.
- Give the hero's custom visual the `model` look. See [Flight Deck](flightdeck.md).

## Check before delivery

Judge one full page at its real size before building the next one. Then render every page with no selection, one selection and the emptiest selection. Check clipped text, marks outside their panel, labels over marks and blanks in geometry, in both themes and with the fallback font.

Not verified in Power BI Desktop: slicer and button appearance, transparency of the custom visual over the page, the embedded Archivo font inside images, and speed. The style with its fonts adds about 23,000 characters to every panel and the longest panel has about 53,000. Four panels pass 32,766 characters. Forum reports place that limit on loaded columns, not on measures, but Microsoft does not document it. If Desktop is slow or refuses an image, remove the `@font-face` rules from `style()` in `system.py`. The layout was measured with the Segoe UI fallback too.

Archivo is under the SIL Open Font License and Lucide icons under ISC. Keep both files in `assets/desk/licences`.
