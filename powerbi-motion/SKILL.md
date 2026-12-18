---
name: powerbi-motion
description: Build or repair editable Microsoft Power BI projects with high-quality animated SVG KPI cards, DAX, interactive Three.js and WebGL2 custom visuals, reusable DAX user-defined functions (UDF) for SVG cards, slicer-driven maps and native fallbacks. Use for Power BI motion demos, ChartCraft-style visual requests, converting a web prototype into a PBIP, packaging a PBIR/TMDL project, or diagnosing missing definition.pbir errors. Also use for Power BI design systems, Figma token mapping, branded theme JSON, light/dark mode, ChartCraft analysis, offline design previews, sourcing editable report templates, 3D models, images, icons and chart concepts for Power BI across industries.
---

# Power BI Motion

Build the requested Power BI artifact. Keep a card-only request small. For an existing project, check the package before editing and preserve unrelated measures, identifiers and pages.

## Choose the design workflow

- For a dashboard about a named company or website, follow [company reports](references/company.md) from start to finish. It covers sources, layouts, story and analysis, maps, checks and the video that goes with every delivery.
- For ChartCraft analysis or recreation, read [product patterns](references/chartcraft.md). Distinguish visual concepts, editable PBIP deliverables, native animated SVG and live applications. Verify current public claims before describing the product.
- For branding, apply [the design system](references/design.md). Use [brand profiles](assets/design/brands.json) as starting points. Generate themes, DAX and grid coordinates with [the compiler](scripts/design.cjs). Generate an editable offline preview with [the lab builder](scripts/build_lab.cjs) and [its template](assets/design/lab.html). Write outputs to the user's project workspace, keeping the installed examples intact.
- For inspiration and downloads, search [the curated catalog](assets/design/catalog.json) by category, then check the source and license. Distinguish models of data from 3D assets. Recommend specific resources based on the intended runtime, commercial rights and skill level.

## Choose the interaction

1. Identify the decision, entity, time grain, denominators, default selection and one change worth demonstrating. Preserve supplied data, units, locale and brand. Label any invented data and assumptions. Use the RAM-specific assets only where appropriate.
2. Translate web interactions into a report plan. Use native slicers and DAX for state, image measures for animated SVG, and an SDK visual for free rotation or continuous rendering. Distinguish a one-shot SVG transition from a running clock. Use fixed rendered angles if the environment requires native visuals.
3. For a full demo, build one polished page first. Place a compact selector strip above aligned KPI cards, then one primary visual and its supporting detail. Add pages for decisions the first page cannot answer. Check for overlap, long labels and accessible alternatives.
4. For SVG KPI cards prefer [the KR function library](assets/dax/functions.tmdl) and read [its contract](references/functions.md). Use the standalone [progress.dax](assets/progress.dax) only when the model is below compatibility level 1702.
5. Read [motion patterns](references/motion.md) for card, path, occupancy and 3D implementation. Adapt [progress.dax](assets/progress.dax) and [card.visual.json](assets/card.visual.json) together. For a 3D starter use [the SDK adapter](assets/aircraft/src/visual.ts), [mesh and renderer](assets/aircraft/src/aircraft.ts), [styles](assets/aircraft/style/visual.less) and [capabilities](assets/aircraft/capabilities.json).

## Add Three.js

For a Three.js request or orbitable multi-object scene, use [the renderer guide](references/three.md), [scene](assets/three/src/scene.ts), [Power BI adapter](assets/three/src/visual.ts), [styles](assets/three/style/visual.less) and [data contract](assets/three/capabilities.json). Adapt the schematic site example to the domain. Compile the actual .pbiviz when requested. Distinguish a WebGL fallback inside a custom visual from a separate native-only report. Deliver a browser preview only as an explicitly labeled companion when useful.

## Add a floor plan or cabin

For seats, branches, racks or store layouts use the native Shape Map and read [the plan guide](references/shape-map.md).

## Use the wider toolkit

- For a designed dashboard in the manner of the ChartCraft library, read [the designed page guide](references/desk.md) first. It is the default for a request about impact, polish or ChartCraft.
- For a full-screen cinematic scene, and only when the user asks for one, read [Flight Deck](references/flightdeck.md).
- For scenarios, floor plans, routes, brand extraction, model review, text fit, asset rights, write-back, Deneb templates or a demo video, read [the tool list](references/tools.md).
- For D3, ECharts, GSAP, PixiJS, Lottie, Rive, deck.gl, MapLibre, G6, X6 or Babylon.js, read [the studio guide](references/studio.md) first. Those visuals are experimental.

## Build the report

- Start from a compatible exported project or Microsoft authoring tools. Use version-matched schemas. Keep business measures numeric. Compute text and geometry in separate display measures. Avoid duplicating totals, thresholds or dynamic timestamps inside artwork.
- Model actual entity relationships. Keep scenario controls independent where intentional. Decide how empty, multiple and conflicting selections behave. Show a meaningful empty state. For synthetic demos prefer reproducible embedded data, with no machine-specific paths or secrets.
- Wire filters into every relevant component. Verify that selecting a different entity changes geometry and labels together. Show a scenario's benefit and its cost. For instance, holding flights protects connections and delays other passengers. Avoid applying that scenario to unrelated pages accidentally.
- Preserve the requested deliverable. Use PBIP for an editable source project. Create a PBIX only through a supported export or save path. Describe a standalone browser or video preview as a component preview. Do not substitute a renamed ZIP or web dashboard for a Power BI file.

## Validate and deliver

Read [packaging and troubleshooting](references/delivery.md) when building a project or investigating an opening error. Run `python3 scripts/check_pbip.py <project-root-or-zip>` from the skill directory on both the final archive and a clean extraction. Resolve missing links before handoff. Run `python3 scripts/check_layout.py <path-to-.Report>` on each extracted PBIR report. Investigate off-page rectangles, review intentional layered controls and manually inspect text clipping. The script checks rectangles only. For a report with a browser preview run `node scripts/check_preview.cjs preview.html out/`: it finds overlapping and cut text in every state and saves captures to look at. Run the available schema, model, query and rendering checks separately. For a card-only task test the SVG and measure contract without demanding a project.

Deliver the minimal usable files and exact opening steps. Explain which version needs a custom visual. Give one suggested interaction and its expected result. Name any unverified host behavior, especially refresh, DAX evaluation, SVG motion and custom visual policy. Never infer Desktop success from a structural pass or a browser screenshot.
