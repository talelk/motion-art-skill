# A report for a named company

Follow these steps for a demo or concept on a real organisation. The deliverable is always three files: the project ZIP, the browser preview and the video.

## Steps

1. **Read the company first.** Its site for colours, corners and logo. Its annual report, results release and presentation for figures. List the questions its managers ask, one for each page.
2. **Start the report.** `python3 scripts/new_report.py folder ReportName --title "Company, concept" --locale fr-FR` writes a small report that already builds. `python3 folder/report.py preview [font folder]` draws it.
3. **Fill `data.py`** with figures, sources and totals. The build stops when a table has no source or a total does not add up.
4. **Choose a layout and a hero** for each page, from the lists below. Finish one page at its real size before the next one.
5. **Check.** Run `check_pbip.py`, `check_layout.py` and `check_preview.cjs`, then look at the captures yourself. Read every sentence and figure against its document.
6. **Record the video last**, after the review. See [Video](#video).
7. **Hand over** with the opening steps, one selection to try, the figures that disagree between sources, and what was not tested in Power BI Desktop.

## Figures and sources

- One figure, one document, one page. `SOURCES` holds title, page, date and the day you read it. `TABLE_SOURCES` links each table to its documents. The build writes both to `SOURCES.md` beside the project.
- When two documents disagree, keep one and say which. Prefer the audited or most recent one. Record the pair in `CONFLICTS` and put a footnote on the page.
- Add every published total to `TOTALS`, with its rounding. The flows of a picture must add up to the totals it shows, so test that too.
- Label a figure you computed as computed, with its formula. Mark what you obtained by difference.
- Keep one scope: do not mix group and company accounts, or a half-year and a year.
- Text taken from a PDF loses the order of chart labels. Look at the page image before copying a chart.
- Write the status on every page: "Concept with sample data", or "Unofficial concept, published figures". Ask who owns the logo before anyone publishes the report.
- Check off-balance commitments before stating a customer delay: discounted bills can double it.

## Layouts

Choose a different layout for each client. Two reports with the same stage, the same title on the left and three blocks below look like one template.

| Layout | Composition | Fits |
| --- | --- | --- |
| Full stage | Coloured stage on the top two thirds, title on the left, hero on the right, open tables below | One strong image: a map, a plant, a flow |
| Side rail | White bar on the left with the logo, vertical tabs and the filter. The hero takes the rest | Many choices in the filter, a wide hero |
| White shelf | White band on top, each page in one colour of the logo, hero on white | Retail, products, documents such as a receipt |
| One object | The same object fills every page and changes form | A short story with few figures, where a custom visual is allowed |
| Dark field | Dark page, light only where data stands | Networks, energy, live traffic |

Vary the hero within a report: a flow, a map, an object drawn to scale, a set of units. Use a flow of money at most once.

## Hero drawings

- Let one element of the logo shape the page. In the Nouvelair concept the waves of the logo close the blue stage, and the rest stays white and quiet.
- Let the product draw the data. In the Warda concept a hundred spaghetti strands are the flow chart, one for each percent of the tonnage, and each pasta shape is drawn at the size of its sales.
- Give one mark one fixed unit and say it on the page. In the SMART report a box is one million dinars and a keyboard has exactly one hundred keys. When objects of different shapes carry a value by their size, bring them to the same drawn area first, or the comparison is false.
- Let the drawing say the sign too. In the Magasin Général report a loss prints extra red bars after the hundredth dinar, and a debt tilts a scale. Keep the default choice of a scenario on a value that changes something: a first option of zero shows an empty answer.
- `kit.py` holds the shared parts: `headline`, `section`, `open_table`, `tabs_look`, `color`, `formats`. Put a part there only when several reports use it unchanged.

## Maps

1. Ask before drawing when a border is disputed. Western Sahara is one case: a Moroccan company shows one Morocco without an inner line, and its own published map is the model. State the choice in the handover.
2. Use Natural Earth, public domain, 1:10m for one country. `python3 -I scripts/make_map.py map-config.json shapes.shp map.json` selects, projects, merges and simplifies it. `merge` removes the borders between the selected shapes and leaves one outline.
3. Zoom on the capture and look for a line that should not be there, missing islands and points in the sea.
4. Add a second, larger window with `window` when places crowd together.
5. Say "approximate position" for a place whose coordinates are not published.

## Video

The video is part of the delivery, without being asked.

1. Write `tour.json`: the duration, the pointer colour, and steps as `[second, page, [choice], label of the control]`. Give each page its main change and time to read it.
2. Run `python3 folder/report.py film [font folder]`, then `node scripts/make_video.cjs film.html out.mp4`.
3. Use `--still 3,9,15 --out folder` to see a few moments before the full recording.
4. Wait for the end: the file cannot be opened while it is being written. Check its length and size with `ffprobe`, decode it once with `ffmpeg -v error -i out.mp4 -f null -`, and look at frames taken from the file itself.
5. Record again after any change to the report. Announce the video only then, and call it a browser preview.

## Traps

The build or a checker stops on the first group. Keep the second group in mind.

- Caught: a measure named like a column, an accented table name without quotes, a bare `&` in SVG, a coded accent in the data, a picture above 32,767 characters, text over text, cut cells.
- A table hides a row when all its measures are blank. The preview prints a NOTE. Return a text such as "not published" to keep the row.
- Slicer choices sort by alphabet. Number the steps: "1. Coal", "2. Gas".
- Never sort one column that mixes units.
- Place an animated `<use>` with a translated group around it, never with `x` and `y`: a scale then starts from the wrong origin and the object flies across the page. Only a film or a frame taken during the entrance shows it.
- Repeat a shape with `<use>` and `<defs>`. A hundred keys drawn in full pass the 32,767 character ceiling.
- Give endless motion a picture of its own. Any picture that depends on a slicer is loaded again at each choice and restarts its animation.
- The cabin visual takes its look from three settings of its `look` object. `view` is `cabin`, `flight` or `plain`. `palette` is JSON with colours for `teal`, `soft`, `amber`, `red`, `quiet`, `ink`, `plate`, `muted`, `edge` and `wire`. `livery` is JSON with `accent`, `white`, and `tail` and `side` artwork as SVG paths. Seats without letters G to K draw a single-aisle aircraft. The visual has no Format pane cards, so set these in its `visual.json`.
