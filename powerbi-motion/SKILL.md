---
name: powerbi-motion
description: Plans, builds, checks and repairs editable Microsoft Power BI projects (PBIP, PBIR, TMDL) with animated DAX SVG cards and custom visuals. Load it before planning or answering any request whose result is a Power BI report or must run inside one, even a request for the plan only - a demo report for a named company or website, a designed or ChartCraft-style dashboard, animated KPI cards and DAX functions, 3D, maps or floor plans in a report, a Power BI theme from brand or Figma tokens, what-if scenarios, write-back, Deneb, D3 or ECharts as a Power BI visual, a web prototype turned into Power BI, free icons or models for a report, a PBIP folder or ZIP to check before it goes to a client, or a project Power BI Desktop refuses to open (such as a missing definition.pbir). Not for charts or pages outside Power BI, nor general DAX questions without a project.
allowed-tools: Bash(python3 *powerbi-motion/scripts/*) Bash(python3 -B *powerbi-motion/scripts/*) Bash(node *powerbi-motion/scripts/*)
---

# Power BI Motion

Deliver the size of thing that was asked: one card, one page or a full report. In an existing project, run the gate first (see [Check](#check)) and leave unrelated measures, identifiers and pages as they are.

`scripts/` and `assets/` in this file and in every guide are folders of this skill: `${CLAUDE_SKILL_DIR}`. Run the scripts with that full path. `folder/` is the user's report.

Needs Python 3.12. Node.js, Chrome and `playwright-core` serve the browser checks, ffmpeg the video. Before promising a preview or a video, run `python3 scripts/doctor.py`: it says which program is missing and what that stops.

## Words

- **Picture**: an SVG image measure, DAX that returns an image. **Scene**: the pictures of one page drawn as one place. **Hero**: the largest picture of a page, the one that moves with the data.
- **Guide**: a file in `references/`. Read a guide whole, also when another guide links to one of its sections.
- **STOP**, **LOOK**, **HINT**: the three levels of every check. STOP must be fixed, LOOK judged by eye, HINT may wait.

## Choose the path

Read the guide of the matching row before writing anything. A request can match two rows. In a new or empty folder, read the guide before looking for files: it says which files the task needs.

For any full report or designed page, open the [gallery](references/gallery.md) and read [Concept](references/concept.md) first: analyse the trade, sketch three ideas where its object is the chart, keep one visual language on every page. `deliver.py` refuses a page whose main image never moves, a report without three sketches in `concepts/`, and one that no fresh reviewer has put beside the gallery.

| Request | Read | Start from |
| --- | --- | --- |
| Demo or concept for a named company or website | [Company reports](references/company.md), all of it | `scripts/new_report.py` |
| Designed dashboard, impact, ChartCraft style | [Designed pages](references/desk.md) | `assets/desk/` |
| Application look: side bar, key figures, photographs, dark mode, filter drawer | [Application pages](references/app.md) | `assets/desk/app.py` |
| ChartCraft itself: analysis, recreation, or 21 examples to learn from | [Product patterns](references/chartcraft.md) | Its public pages, read today |
| One animated card, or cards in an existing report | [KR functions](references/functions.md), [motion patterns](references/motion.md) | [functions.tmdl](assets/dax/functions.tmdl). Below compatibility level 1702: [progress.dax](assets/progress.dax) with [card.visual.json](assets/card.visual.json) |
| Brand theme, tokens, light and dark | [Design system](references/design.md) | `scripts/design.cjs`, `scripts/build_lab.cjs` |
| Seats, branches, racks, stores on a plan | [Shape Map](references/shape-map.md) | `scripts/make_plan.py` |
| 3D scene the reader can turn | [When 3D earns its place](references/concept.md#when-3d-earns-its-place), then [Three.js](references/three.md) | `assets/three/`, or `assets/aircraft/` for one object |
| Full-screen cinematic scene, only when asked for | [Flight Deck](references/flightdeck.md) | `assets/flightdeck/` |
| D3, ECharts, GSAP, PixiJS, Lottie, Rive, deck.gl, MapLibre, G6, X6, Babylon.js | [Studio](references/studio.md), experimental | `assets/studio/` |
| Scenario, routes, logo, write-back, Deneb, model review | [Tool list](references/tools.md) | The matching script |
| Templates, models, icons to download | [Catalog](assets/design/catalog.json), by category | Check the source and the licence of each item |
| Power BI refuses to open the project | [Packaging and diagnosis](references/delivery.md) | The exact ZIP that failed |

## Rules for every report

1. **Plan.** Write down the decision, the entity, the time grain, the default selection and the one change worth showing. Done when each page answers one question that you can quote, with an image taken from the trade of the company.
2. **Keep the truth visible.** Keep supplied data, units and locale. Label invented, computed and assumed figures on the page.
3. **Let Power BI do the interaction.** Native slicers, tables and charts hold the state and the clicks. SVG image measures draw. A custom visual is for free rotation or continuous rendering, and needs a native alternative when the tenant blocks it.
4. **Separate figures from drawings.** Business measures return numbers. Display measures return text and geometry, and read every total and threshold from a business measure.
5. **Decide the four selections**: default, empty, several, and no data. Done when each one shows a sentence or a figure that is true.
6. **Show the cost of a scenario beside its benefit**, and keep the scenario away from pages it does not concern.
7. **Finish one page at its real size before the next.**
8. **One idea, one visual language, a hero that moves.** The trade's own object is the chart, and every page is drawn by the same hand. `deliver.py` refuses a page whose largest picture does not move with the data, unless the user agreed and `report.py` says why in `NATIVE_ONLY`.
9. **Judge class, not only defects.** The checks find defects and cannot see a poor drawing: a report of gauges and boxes passes them all. Put each page beside the [gallery](references/gallery.md) and ask a reviewer who has not seen the code. Done when the reviewer says ship, and you can name what is better than the earlier version and nothing is worse.

## Check

- Package: `python3 scripts/check.py <ZIP or project folder>`. It runs every offline check. Done at 0 STOP, with each LOOK judged by eye. Then judge the captures with [class, not only defects](references/concept.md#8-judge-class-not-only-defects).
- Report with a browser preview: `node scripts/check_preview.cjs preview.html out/`. Done at 0 to review, after you have looked at the captures.
- Company report: `python3 scripts/deliver.py <folder>` does both, writes `review-sheet.png` for the independent review, then the ZIP, the preview and the video.
- Card only: test the SVG at its smallest, usual and largest value, and the measure with no data.

## Hand over

Give the files, the steps to open them, one selection to try with its expected result, and whether a custom visual is needed. Deliver a PBIP for an editable project. A PBIX only comes from saving in Power BI Desktop.

A report with `CHECKS` has a hidden acceptance page: ask the user to open it in Power BI Desktop and send a screenshot.

Say what was not tested. A checker or a browser shows structure and layout. Only Power BI Desktop shows that the project opens, refreshes, evaluates its DAX and plays its SVG motion.
