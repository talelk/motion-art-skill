---
name: powerbi-motion
description: Build, design, check or repair editable Microsoft Power BI projects (PBIP, PBIR, TMDL) with animated SVG cards in DAX and custom visuals. Use for a demo report about a company or website, a designed or ChartCraft-style dashboard, animated KPI cards and DAX functions, 3D or WebGL visuals, maps and floor plans, a brand theme or Figma design tokens, what-if scenarios, write-back and Deneb, charts with D3, ECharts or another web library, finding templates, icons and 3D models, turning a web prototype into Power BI, or a project that Power BI Desktop refuses to open, such as a missing definition.pbir.
---

# Power BI Motion

Deliver the size of thing that was asked: one card, one page or a full report. In an existing project, run the gate first (see [Check](#check)) and leave unrelated measures, identifiers and pages as they are.

Needs Python 3.12. Node.js, Chrome and `playwright-core` serve the browser checks, ffmpeg the video.

## Choose the path

Read the guide of the matching row before writing anything. A request can match two rows.

For any full report or designed page, read [Concept](references/concept.md) first: analyse the trade, find the one idea where its object is the chart, keep one visual language on every page. A page whose main image never moves is refused by `deliver.py`.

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

## Check

- Package: `python3 scripts/check.py <ZIP or project folder>`. It runs every offline check. Done at 0 STOP, with each LOOK judged by eye. Then judge the captures with [class, not only defects](references/concept.md#8-judge-class-not-only-defects).
- Report with a browser preview: `node scripts/check_preview.cjs preview.html out/`. Done at 0 to review, after you have looked at the captures.
- Company report: `python3 scripts/deliver.py <folder>` does both, and writes the ZIP, the preview and the video.
- Card only: test the SVG at its smallest, usual and largest value, and the measure with no data.

## Hand over

Give the files, the steps to open them, one selection to try with its expected result, and whether a custom visual is needed. Deliver a PBIP for an editable project. A PBIX only comes from saving in Power BI Desktop.

A report with `CHECKS` has a hidden acceptance page: ask the user to open it in Power BI Desktop and send a screenshot.

Say what was not tested. A checker or a browser shows structure and layout. Only Power BI Desktop shows that the project opens, refreshes, evaluates its DAX and plays its SVG motion.
