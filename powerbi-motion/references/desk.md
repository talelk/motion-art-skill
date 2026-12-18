# Designed dashboard pages

Use this for a request such as "make it look like ChartCraft". The worked example is the Connections desk edition: [tokens.json](../assets/desk/tokens.json) (every colour, size and corner), [system.py](../assets/desk/system.py) (shared parts), [frame.py](../assets/desk/frame.py) (app bar, title, slicers), [native.py](../assets/desk/native.py) (native tables, charts and page tabs), [desk.py](../assets/desk/desk.py) (decision page), [desk_pages.py](../assets/desk/desk_pages.py) (network, cabin and design system pages).

## What makes the page look designed

1. One hero object in the middle, about half the page wide, that carries data: an aircraft cutaway with one figure per passenger, a live route map, an open cabin. Mix the techniques: SVG for maps and pictograms, native visuals for tables, charts and controls, 3D only where the object itself is the data. It stands on a large quiet stage with its controls and legend.
2. Panels of different sizes and forms around it. Never a strip of equal cards. Use people, dots, seats filled to a level, or a native table with picture cells according to the question.
3. One dark panel for the decision or the densest view. Everything else stays light.
4. A dark app bar with native page tabs, then the question and the computed answer in one sentence.
5. One meaning per color on every page. Here amber means connecting or watch, teal seated or good, red missed or over budget.
6. A selection dims the other marks and keeps them visible, so the comparison survives the filter.
7. Controls that belong to a chart sit on its axis. The nine wait buttons are the category axis of the nine columns.

## Design system

- Change the look in `tokens.json`. Panels name roles (`teal`, `muted`, `night-line`), never hex values. A new colour is a new role in both themes.
- Seven text styles, six corner radii, spacing in steps of 4, a 16 px grid. One icon set and one typeface.
- Quiet states use their own roles (`teal-soft`, `n-red-dim`). Opacity makes colours muddy on dark panels.
- Light and dark come from the `Desk style` measure, which reads a disconnected `Theme` table. Native cells, marks and axis labels follow through small colour measures.
- Build panels with `panel`, `words`, `box`, `chip`, `key`, `icon` and `dots`. Extend `system.py` before drawing a one-off.
- `tests/test_desk.py` rejects a literal colour, an unknown text style or corner, low text contrast and uneven gaps.

## How it is built

- Each panel is one native image visual bound to one DAX measure that returns an SVG. Templates use `{{n: coordinate}}`, `{{i: whole number}}`, `{{t: escaped text}}` and `{{s: raw SVG}}`. Use `n` for every position: `i` adds a thousands separator and breaks geometry above 999.
- `n` adds 0 so a blank measure becomes a valid length.
- Repeated marks come from `CONCATENATEX`. Hundreds of dots are two rectangles with a pattern fill.
- The map is two pictures: the world, which no filter changes, and a transparent layer with routes, aircraft and labels. It uses Natural Earth data (public domain, 1:50m) in an equal-area projection. Positions in the model come from `land.json`.
- Give the hero's custom visual the `model` look. See [Flight Deck](flightdeck.md).

## Native visuals

- Draw nothing that Power BI already has: page tabs are a `pageNavigator`, filters `advancedSlicerVisual`, lists `tableEx`, trends `lineChart` and `columnChart`. Table cells can hold SVG measures, data bars and measure colours.
- Put an SVG plate with the title behind each native visual and switch off its own title, background and border. The plate follows the theme.
- Bind measures only to cell text, cell fill, marks, lines and axis labels. Data bars are solid: show the number in one column and the bar in the next. Table headers, totals, page tabs and slicers use one dark band that reads well on both themes.
- Set `NoFilter` from a slicer to the table that compares its values, so the comparison stays.
- `tests/native_names.json` lists the properties in Microsoft's report theme schema. The tests reject any other name.

## Motion

- Use `rise` for columns, `wide` for bars, `draw` for lines, `pop` for people and places, `up` for labels, `ping` for one mark that needs a look and `flow` for live traffic. Delay marks with `after`.
- Every keyframe ends at rest, so a host without animation shows the finished panel. Motion stops when the reader asks for less.
- A CSS transform animation replaces the `transform` attribute. Put the class on an inner group. Lines need `pathLength='100'`.
- Animate only what was picked. Marks that stay quiet appear at once.
- `python3 demo/desk/build.py page.html [fonts] film` steps every animation for a recording.

## Check before delivery

Judge one full page at its real size before building the next one. Then render every page with no selection, one selection and the emptiest selection. Check clipped text, marks outside their panel, labels over marks and blanks in geometry, in both themes and with the fallback font.

Not verified in Power BI Desktop: the look of native tables, charts, tabs and slicers, SVG motion inside image visuals and table cells, transparency of custom visuals over the page, and speed. The preview draws native visuals as stand-ins from the same JSON. The longest measure has about 31,000 characters.

Text is Segoe UI, as in the native visuals. Lucide icons are under ISC; keep the file in `assets/desk/licences`.

## Dress a report for a real company

- Start from the company's own site: read its colours, corner sizes and logo paths. Put them in a token file of their own and keep the role names the generator already uses.
- Let one element of the logo shape the page. In the Nouvelair concept the waves of the logo close the blue stage, and the rest stays white and quiet.
- Let the product draw the data. In the Warda concept a hundred spaghetti strands are the flow chart, one for each percent of the tonnage, and each pasta shape is drawn at the size of its sales.
- Give one mark one fixed unit and say it on the page. In the SMART report a box is one million dinars and a keyboard has exactly one hundred keys. When objects of different shapes carry a value by their size, bring them to the same drawn area first, or the comparison is false.
- Let the drawing say the sign too. In the Magasin Général report a loss prints extra red bars after the hundredth dinar, and a debt tilts a scale. Keep the default choice of a scenario on a value that changes something: a first option of zero shows an empty answer.
- Place an animated `<use>` with a translated group around it, never with `x` and `y`: a scale then starts from the wrong origin and the object flies across the page. Only a film or a frame taken during the entrance shows it.
- Repeat a shape with `<use>` and `<defs>`. A hundred keys drawn in full pass the 32,767 character ceiling.
- With published figures, keep one scope, name the document of each figure, and mark the ones computed by difference. Check off-balance commitments before stating a customer delay: discounted bills can double it.
- Never name a measure like a column of the same table. Power BI refuses it and a preview does not show it.
- Give endless motion a picture of its own. Any picture that depends on a slicer is loaded again at each choice and restarts its animation.
- The cabin visual takes its look from three settings of its `look` object. `view` is `cabin`, `flight` or `plain`. `palette` is JSON with colours for `teal`, `soft`, `amber`, `red`, `quiet`, `ink`, `plate`, `muted`, `edge` and `wire`. `livery` is JSON with `accent`, `white`, and `tail` and `side` artwork as SVG paths. Seats without letters G to K draw a single-aisle aircraft. The visual has no Format pane cards, so set these in its `visual.json`.
- Write "Concept with sample data" on every page until the figures come from the company. Ask who owns the logo before anyone publishes the report.
