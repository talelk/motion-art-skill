# Designed dashboard pages

For a named company, start with [company reports](company.md) and come back here for the parts.

Use this for a request such as "make it look like ChartCraft". The worked example is the Connections desk edition: [tokens.json](../assets/desk/tokens.json) (every colour, size and corner), [system.py](../assets/desk/system.py) (shared parts), [frame.py](../assets/desk/frame.py) (app bar, title, slicers), [native.py](../assets/desk/native.py) (native tables, charts and page tabs), [desk.py](../assets/desk/desk.py) (decision page), [desk_pages.py](../assets/desk/desk_pages.py) (network, cabin and design system pages).

## What to take from the example

The Connections desk is one answer to one question. Take its method, not its dark bar, its panels or its colours. The idea and the language come from [Concept](concept.md).

1. The largest object carries the data, and native visuals hold tables, charts and controls.
2. Panels have the size and the form that their question asks for.
3. One meaning per colour on every page.
4. A selection dims the other marks and keeps them visible, so the comparison survives the filter.
5. A control that belongs to a chart sits on its axis: the nine wait buttons are the category axis of the nine columns.

## Design system

- Change the look in `tokens.json`. Panels name roles (`teal`, `muted`, `night-line`), never hex values, so the dark theme and a new brand change every panel at once instead of leaving one hex behind. A new colour is a new role in both themes.
- Decide a short scale of text sizes, corners and spacing for the report, and its [typefaces](concept.md#3-choose-the-language-and-push-it). The values of the example are not defaults to keep.
- Quiet states use their own roles (`teal-soft`, `n-red-dim`). Opacity makes colours muddy on dark panels.
- Light and dark come from the `Desk style` measure, which reads a disconnected `Theme` table. Native cells, marks and axis labels follow through small colour measures.
- Build panels with `panel`, `words`, `box`, `chip`, `key`, `icon` and `dots`. Extend `system.py` before drawing a one-off.
- Test a new page for literal colours, unknown text styles or corners, low text contrast and uneven gaps.

## How it is built

- Each panel is one native image visual bound to one DAX measure that returns an SVG. Templates use `{{n: coordinate}}`, `{{i: whole number}}`, `{{t: escaped text}}` and `{{s: raw SVG}}`. Use `n` for every position: `i` adds a thousands separator and breaks geometry above 999.
- `n` adds 0 so a blank measure becomes a valid length.
- Repeated marks come from `CONCATENATEX`. Hundreds of dots are two rectangles with a pattern fill.
- The map is two pictures: the world, which no filter changes, and a transparent layer with routes, aircraft and labels. It uses Natural Earth data (public domain, 1:50m) in an equal-area projection. Positions in the model come from `land.json`.
- Give the hero's custom visual the `model` look. See [Flight Deck](flightdeck.md).

## Native visuals

- Draw nothing that Power BI already has: page tabs are a `pageNavigator`, filters `advancedSlicerVisual`, lists `tableEx`, trends `lineChart` and `columnChart`. Table cells can hold SVG measures, data bars and measure colours.
- Put an SVG plate with the title behind each native visual and switch off its own title, background and border. The plate follows the theme.
- Bind measures only to cell text, cell fill, marks, lines and axis labels. Data bars are solid: show the number in one column and the bar in the next. Table headers, page tabs and slicers cannot follow a theme measure: with two themes, choose colours that read on both.
- Set `NoFilter` from a slicer to the table that compares its values, so the comparison stays.
- Use only object and property names found in Microsoft's report theme schema, or in a report saved by Power BI.

## Motion

- Use `rise` for columns, `wide` for bars, `draw` for lines, `pop` for people and places, `up` for labels, `ping` for one mark that needs a look and `flow` for live traffic. Delay marks with `after`.
- Every keyframe ends at rest, so a host without animation shows the finished panel. Motion stops when the reader asks for less.
- A CSS transform animation replaces the `transform` attribute. Put the class on an inner group. Lines need `pathLength='100'`.
- Animate only what was picked. Marks that stay quiet appear at once.
- A preview built with `film` steps every animation for a recording. See [company reports](company.md).

## Check before delivery

Judge one full page at its real size before building the next one. Then render every page with no selection, one selection and the emptiest selection. Check clipped text, marks outside their panel, labels over marks and blanks in geometry, in both themes and with the fallback font.

Not verified in Power BI Desktop: the look of native tables, charts, tabs and slicers, SVG motion inside image visuals and table cells, transparency of custom visuals over the page, and speed. The preview draws native visuals as stand-ins from the same JSON. The longest measure has about 31,000 characters.

Lucide icons are under ISC; keep the file in `assets/desk/licences`.
