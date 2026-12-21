# A report for a named company

Follow these steps for a demo or concept on a real organisation. The deliverable is always three files: the project ZIP, the browser preview and the video.

## Contents

- Steps
- Figures and sources
- Layouts already used
- Hero drawings
- Story and analysis
- Maps
- Video
- Acceptance page
- Traps

## Steps

Copy this list into your reply and tick each line when its "done" holds:

```text
- [ ] 1 Read the company, the gallery, then Concept: five lists, three ideas sketched in concepts/, one visual language
- [ ] 2 new_report.py, the starter builds and previews
- [ ] 3 data.py: every table has a source, every total adds up
- [ ] 4 Scene of the idea drawn, page by page at real size
- [ ] 5 deliver.py --no-film: 0 STOP, 0 to review, every capture and figure read, review.md ends with Verdict: ship
- [ ] 6 Video steps written, deliver.py with the film
- [ ] 7 Hand over: opening steps, one selection to try, disagreeing figures, what was not tested
```

1. **Read the company first.** Its site for colours, corners and logo. Its annual report, results release and presentation for figures. List the questions its managers ask, one for each page. Then open the [gallery](gallery.md) and follow [Concept](concept.md): the five lists of the trade, three ideas sketched in `concepts/`, one visual language for the report.
2. **Start the report.** `python3 scripts/new_report.py folder ReportName --title "Company, concept" --locale fr-FR` writes a small report that already builds. Its hero is a wireframe to replace; rewrite its `tests/` and `tour.json` too, which use the sample sales. A native table or chart needs the colour measures `Ui ink`, `Ui surface` and `Ui muted`: keep them from the starter's `COLORS`. `python3 folder/report.py preview [font folder]` draws it.
3. **Fill `data.py`** with figures, sources and totals. The build stops when a table has no source or a total does not add up.
4. **Draw the scene of the idea** in place of the starter's wireframe: ground, hero, small cards. Take its objects from free sets first, see [Objects](concept.md#objects-free-sets-first-then-your-own-drawing). Compose each page from the idea, then compare it with the layouts below so as not to repeat one. Finish one page at its real size before the next one.
5. **Check.** `python3 scripts/deliver.py folder --no-film` builds, tests, packages and looks at every state, then writes `review-sheet.png`: your pages above the gallery. Give the sheet to a fresh reviewer and write its answer in `review.md`, see [Concept](concept.md#8-judge-class-not-only-defects). Done at 0 STOP, 0 to review and `Verdict: ship`, once you have looked at every capture and read every sentence and figure against its document.
6. **Deliver.** Write the steps of the [video](#video), then run the same command without `--no-film`. The three files are in `folder/delivery`.

   On a machine without Segoe UI, such as Linux, add `--fonts folder` with `selawk.ttf`, `selawksb.ttf` and `selawkb.ttf`. Selawik is Microsoft's open font with the same widths, at github.com/microsoft/Selawik. Without it the check reports cut texts that Power BI would show whole.
7. **Hand over** with the opening steps, one selection to try, the figures that disagree between sources, and what was not tested in Power BI Desktop.

## Figures and sources

- One figure, one document, one page. `SOURCES` holds title, page, date and the day you read it. `TABLE_SOURCES` links each table to its documents. The build writes both to `SOURCES.md` beside the project.
- When two documents disagree, keep one and say which. Prefer the audited or most recent one. Record the pair in `CONFLICTS` and put a footnote on the page.
- Copy three to eight headline figures from the documents into `CHECKS`. They fill the hidden [acceptance page](#acceptance-page).
- Add every published total to `TOTALS`, with its rounding. The flows of a picture must add up to the totals it shows, so test that too.
- Label a figure you computed as computed, with its formula. Mark what you obtained by difference.
- Keep one scope: do not mix group and company accounts, or a half-year and a year.
- Text taken from a PDF loses the order of chart labels. Look at the page image before copying a chart.
- Write the status on every page: "Concept with sample data", or "Unofficial concept, published figures". Ask who owns the logo before anyone publishes the report.
- Check off-balance commitments before stating a customer delay: discounted bills can double it.

## Layouts already used

These compositions come from earlier reports. They are a list to compare against, not a menu. Two reports with the same stage, the same title on the left and three blocks below look like one template.

| Layout | Composition | Fits |
| --- | --- | --- |
| Full stage | Coloured stage on the top two thirds, title on the left, hero on the right, open tables below | One strong image: a map, a plant, a flow |
| Side rail | White bar on the left with the logo, vertical tabs and the filter. The hero takes the rest | Many choices in the filter, a wide hero |
| White shelf | White band on top, each page in one colour of the logo, hero on white | Retail, products, documents such as a receipt |
| One object | The same object fills every page and changes form | A short story with few figures, where a custom visual is allowed |
| Dark field | Dark page, light only where data stands | Networks, energy, live traffic |

Vary the subject and the scale of the hero within a report, and keep one visual language: the site, one unit of it, its money, all drawn by the same hand. Use a flow of money at most once.

## Hero drawings

- Let one element of the logo shape the page. In the Nouvelair concept the waves of the logo close the blue stage, and the rest stays white and quiet.
- Let the product draw the data. In the Warda concept a hundred spaghetti strands are the flow chart, one for each percent of the tonnage, and each pasta shape is drawn at the size of its sales.
- Give one mark one fixed unit and say it on the page. In the SMART report a box is one million dinars and a keyboard has exactly one hundred keys. When objects of different shapes carry a value by their size, bring them to the same drawn area first, or the comparison is false.
- Let the drawing say the sign too. In the Magasin Général report a loss prints extra red bars after the hundredth dinar, and a debt tilts a scale. Keep the default choice of a scenario on a value that changes something: a first option of zero shows an empty answer.
- Add the report's own keyframes and classes with `system.add_motion(css)`. Name in `endless` the classes to hide for readers who ask for less motion.
- `kit.py` holds the shared parts: `headline`, `section`, `open_table`, `tabs_look`, `color`, `formats`. Put a part there only when three reports use it unchanged. See [what the skill gives, what you draw](concept.md#what-the-skill-gives-what-you-draw).

## Story and analysis

A page that only shows figures leaves the work to the reader. Build each page in this order: the question, the computed answer as the title, the causes, and one consequence the reader can change.

- **Write the title in DAX.** It names the largest cause, its sign and its size, and follows the selection. Test the sentence for the default choice, a cleared choice, two equal choices and a reversed period.
- **Explain a change with a bridge.** `story.bridge` draws one bar per cause, ranked, between two choices. Put the causes in a table with no relationship, with one measure for the effect and one for the rank. Test every pair of periods: the effects must add up to the published change.
- **Keep one mark for one unit through a whole story.** In the TAQA concept 86 points of 100 MW go from a ring to technologies, uses, a map and stages. Store the places as text in a table, one column per chapter, and let a numbered slicer choose the chapter. `story.travel_css` moves each mark from the previous chapter, and can play all chapters as a film in one picture.
- **Offer one lever.** A slicer of targets gives what reaching the target brings. Label it "computed" and print the assumption beside it.
- **Stay within the documents.** An addition of published figures is an analysis. A reason that no document gives is a guess, so leave it out. Show what is missing as its own group: "not published", "no published place".

### Motion inside Power BI

Power BI loads a new picture at each choice. It cannot animate from the old picture to the new one, so the new picture must hold the previous state and start from it. Moves in the order the story is read. Stop within three seconds, except for a film the reader starts. Rest on the final state, which is also what a print or a reader without animation sees.

### Performance and integration

- The preview prints a budget for each page: visuals, pictures, pictures redrawn by a choice, and characters. It writes LOOK beside a page or a picture above the goal.
- Keep the backdrop and any endless motion in a picture that no choice changes. Write places as ready text in the table instead of computing them in DAX for each mark.
- Avoid blur and shadow filters in a picture that a choice redraws.
- Keep slicers, tables and charts native, so clicks, export, keyboard and screen readers work. Clicking a native column can dim the marks of a picture: read the choice with `VALUES`.
- Fill `NOTES` in `data.py`: measure name to one sentence. The sentence appears in the Data pane, and pictures and colours go into folders.
- Frame rates measured in a browser without a graphics card vary a lot between runs. Use them to compare two versions, never as a promise for Power BI.

## Maps

1. Ask before drawing when a border is disputed. Western Sahara is one case: a Moroccan company shows one Morocco without an inner line, and its own published map is the model. State the choice in the handover.
2. Use Natural Earth, public domain, 1:10m for one country. `python3 -I scripts/make_map.py map-config.json shapes.shp map.json` selects, projects, merges and simplifies it. `merge` removes the borders between the selected shapes and leaves one outline.
3. Zoom on the capture and look for a line that should not be there, missing islands and points in the sea.
4. Add a second, larger window with `window` when places crowd together.
5. Say "approximate position" for a place whose coordinates are not published.

## Video

The video is part of the delivery, without being asked.

1. Write `tour.json`: the duration, the pointer colour, and steps as `[second, page, [choice], label of the control]`. Give each page its main change and time to read it.
2. See a few moments first: `python3 folder/report.py film`, then `node scripts/make_video.cjs folder/film.html --still 3,9,15 --out folder/stills`.
3. `deliver.py` records it, and decodes the file to its end. Look at frames taken from the file itself.
4. Deliver again after any change to the report. Call the video a browser preview.

## Acceptance page

The preview computes DAX with a simulator. The acceptance page is how someone finds out, in one look, whether the Power BI engine agrees.

- Every report with `CHECKS` gets a hidden last page, "Acceptance" or "Recette". Each row compares the engine with a published figure, or the length of one picture with the length the simulator found, without a choice and with the last choice of every slicer.
- The build stops when the simulator itself misses an expected value, so a wrong copy of a figure is caught before delivery.
- Readers never see it: it is hidden in view mode, and absent from the page tabs, the preview and the video. See it here with `preview.render(..., hidden=True)`.
- Ask for it in the handover: "Open the project in Power BI Desktop, refresh, click the page Acceptance at the bottom and send me a screenshot." A green disc means every row is OK. A still dot means that host does not play SVG motion.

## Traps

The build or a checker stops on the first group. Keep the second group in mind.

- Caught: a measure named like a column, an accented table name without quotes, a bare `&` in SVG, a coded accent in the data, a picture longer than Power BI keeps, text over text, cut cells.
- A table hides a row when all its measures are blank. The preview prints a NOTE. Return a text such as "not published" to keep the row.
- The simulator stops on a very long chain of `&`. Cut the text into `VAR` parts.
- `report.py preview | tail` hides a failed build, and the next check reads the old files. Use `set -o pipefail`.
- Keep a role named `blue` in `tokens.json`: the accent of native tables reads it.
- Slicer text has one colour for both themes, so put a dark tray behind each slicer.
- Slicer choices sort by alphabet. Number the steps: "1. Coal", "2. Gas".
- A slicer can be cleared. Read a measure at the selected year with `CALCULATE`, or it adds all the years while the title still names one.
- Never sort one column that mixes units: 12 % then 3,4 M€ then 80 seats is an order that means nothing, and the reader takes the top row as the largest.
- Place an animated `<use>` with a translated group around it, never with `x` and `y`: a scale then starts from the wrong origin and the object flies across the page. Only a film or a frame taken during the entrance shows it.
- Repeat a shape with `<use>` and `<defs>`. A hundred keys drawn in full are too long for one picture.
- Give endless motion a picture of its own. Any picture that depends on a slicer is loaded again at each choice and restarts its animation.
- The cabin visual takes its look from three settings of its `look` object. `view` is `cabin`, `flight` or `plain`. `palette` is JSON with colours for `teal`, `soft`, `amber`, `red`, `quiet`, `ink`, `plate`, `muted`, `edge` and `wire`. `livery` is JSON with `accent`, `white`, and `tail` and `side` artwork as SVG paths. Seats without letters G to K draw a single-aisle aircraft. The visual has no Format pane cards, so set these in its `visual.json`.
