# Application pages

A report that reads like a web application: floating side bar, rounded cards with icons, key figures with their trend, a photograph, light and dark, a filter drawer. The frame is native. Use it when the user asks for the look of an application, and only then: the kit alone gives a clean page that looks like any other. Its colours, corners, icons and proportions are placeholders to replace with the language chosen in [Concept](concept.md). The kit is [app.py](../assets/desk/app.py), and it needs the files of a [company report](company.md).

## Which card system

| Wanted | Use |
| --- | --- |
| Animated cards inside an existing report, or written by hand in Power BI | The KR functions, see [functions](functions.md) |
| One large scene that carries the data | `system.py` and `frame.py`, see [designed pages](desk.md) |
| Several topics a person returns to every week | `app.py`, this guide |

Keep one system per report. `app.py` uses the colours, text styles and icons of `system.py`, so a drawing made for one works in the other.

## Build a page

1. `kit.dress(folder, locale)` first, then import `app`. Add `app.CSS` to `kit.style(...)`, and one photograph per entity to `MODEL.build(..., resources=...)`.
   The side bar takes 200 px from the hero. For a wide drawing, put the mark, the tabs and the theme switch in a top header instead, as native visuals placed by the page itself.
2. `app.page(...)` writes the background, the side bar, the native tabs, the theme switch and the title. The title is the answer, computed by a measure.
3. Put the cards on four columns with `app.at(column, span, y, height)`. Let the content decide their sizes.
4. `app.figures([...])` draws the row of key figures in one picture, so it costs one query. Each figure has an icon, its unit, its change and its line. The colour of the change follows its meaning: a falling cost is good.
5. `app.choices(...)` places a button slicer on a tray. The tray is part of the page picture: list it in `trays` of `app.frame`, with a label when a page has two of them.

Done when the first page answers its question without a click, and each other page has its own composition.

## Dark theme

Write two sets in `tokens.json`: `colors` and `dark`, with the same names. The reader switches with a native slicer on the `Theme` table, so it works in Power BI and not only in the preview. The page background is a full picture for that reason: a page colour cannot follow a measure. Slicers and tabs accept no measure either, so they stand on a tray that is dark in both themes.

## Drawer

`app.drawer(b, page, title, (place, label), fill)` hides its visuals at first and writes two bookmarks, one to open and one to close. They move only the visuals of the drawer and keep every choice of the reader. `fill(close)` adds the content and at least one closing button. Show the active filter on the opening button: a closed drawer must not hide the reason for a figure.

The bookmark format follows a Microsoft sample. In the browser preview the drawer plays. In Power BI Desktop, on the first delivery, open it, choose, close it, and check that the choice stays.

## Photographs

- One per entity, where it helps the reader recognise it. A card of figures needs none.
- `python3 scripts/photo.py source.jpg out.png WIDTH HEIGHT --focus 0.4 0.5` cuts the picture, and rounds its corners so it fits both themes. `--duo 061431 4FB3E3` gives it the colours of the brand, which keeps marks readable above it.
- `app.photo_frame` adds the veil that keeps the words readable.
- Write the author and the licence on the picture, and « Photo d'illustration » when it does not show the place itself.
- Record the rights with `scripts/check_assets.py folder --init`. Done at 0 issues.

## Icons

`icon(name, x, y, size, role)` draws one of the 144 Lucide icons of [icons.json](../assets/desk/icons.json). Use one sign per idea in the whole report.

## Judge the design

`python3 scripts/check_design.py project --against other-reports/` finds colours missing from a theme, weak contrast, repeated pictures and layouts that look alike, inside the report or against others. `check.py` runs it too. It cannot judge beauty. Look at the captures of `check_preview.cjs`: it adds one dark state per page and one state per open drawer.
