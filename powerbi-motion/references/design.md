# From brand system to Power BI

## Choose the scope

- For an existing brand, inspect approved Figma variables, exported design tokens, theme files, examples, type licenses and logo variants before inventing colors. For a quick concept, use one of the original [starter profiles](../assets/design/brands.json) and label sample data.
- For a small team, keep one versioned JSON profile per brand. Treat it as the source for report defaults, runtime colors, geometry and motion. For multi-product systems, define primitive → semantic → component aliases with [Figma modes](https://help.figma.com/hc/en-us/articles/15343816063383-Modes-for-variables/), [DTCG](https://www.designtokens.org/tr/2025.10/format/) and optionally [Style Dictionary](https://styledictionary.com/). Resolve aliases and convert into the lab's simple JSON shape first. The lab accepts its own flat format only.
- For an audit, score layout, legibility, hierarchy, spacing, typography, contrast, chart fit, and interaction on a 0–2 scale. Define 0 as blocking, 1 as needs work, 2 as passes. Record a specific defect, proposed fix and recheck for each weakness. This is an internal checklist. Never present it as a measured vendor score.

## Compile or preview

Run from the installed skill directory with Node.js 20+ and use absolute, new output paths in the project workspace. No package install or external API required.

- Generate an offline lab with `node scripts/build_lab.cjs /path/to/Design_Lab.html`. The builder combines [the preview template](../assets/design/lab.html), [the design compiler](../scripts/design.cjs), profiles and catalog. Deliver only the generated HTML to a person who wants a local editor. Open it in a browser. The HTML template alone lacks the injected data.
- Generate a starter pack with `node scripts/design.cjs assets/design/brands.json /path/to/new-folder 0`. Choose 0 for aviation, 1 for banking or 2 for telecom. Run the same command with a single exported tokens.json instead of the array and omit the index for a new client brand.
- Change name, font, grid, duration and both palettes in a project copy. Editing a preset should never overwrite an installed profile, because other reports read that profile and would change without anyone deciding it. Keep the output directory new. The compiler checks hex colors, bounds, and a small-text contrast threshold of 4.5 against the card. Recheck canvas, charts, hover, focus, photos, high contrast and exports separately. Provide redundant symbols and text.
- To build an alternate edition, change the page plan and assets as well as the palette. The demo offers three distinct visual questions. Exporting or importing a token profile changes style, leaving that question and data unchanged.

## Define the contract

| Source | Output | How to use |
| --- | --- | --- |
| Canvas, Card, Ink, Muted, Line | page, surface, primary and secondary labels, dividers | Set theme defaults. Bind [UI …] to supported conditional formatting properties and reference them within SVG. |
| Accent, Secondary | highlighted entity and comparator | Separate the primary selection from success, warning and failure. Preserve stable category mappings across pages. |
| Good, Warning, Bad | status logic | Derive status from numeric measures and business direction. A drop in delay is favorable. Provide a label and a missing state. |
| Font and grid | title type, body type, page size, margins and columns | Use supported fonts and inspect substitutions. Grid.json is input for layout code. Generate individual visual positions from it. |
| Radius and duration | SVG card shape and transition | Choose 0 for a static variant. Apply grid padding and radius in each supported visual or container. |
| Asset identity and Mode | alternate imagery | Define one key per entity, view, mode and resolution. Keep crop, scale and placement stable across variants. |

## Apply each output to the right layer

1. Validate Light.theme.json and Dark.theme.json against the [Microsoft theme schema](https://github.com/microsoft/powerbi-desktop-samples/tree/main/Report%20Theme%20JSON%20Schema) closest to the installed version. In a copy of the report use View → Themes → Browse for themes. Apply one default theme and review overrides. See [Microsoft theme settings](https://learn.microsoft.com/en-us/power-bi/create-reports/report-themes-create-custom).
2. Treat UI.dax as separate formula snippets. Create the disconnected Design table and individual measures, then put Mode in a single-selection slicer. Sync across pages if needed. Set the fallback to match the default theme. Apply KR-functions.tmdl in TMDL view first (see [the function contract](functions.md)). Supply a numeric [Completion] measure, categorize [UI Progress] as Image URL and bind it to an image visual. Replace literal colors in any reused SVG with the matching UI measures.
3. Apply color measures to supported field-value formatting properties. A slicer cannot replace the entire JSON theme. For native objects lacking dynamic properties, use consistent neutral defaults or explicit alternate pages. If entire editions differ, generate separate reports from one shared specification and test both.
4. For SDK visuals, extend the data binding explicitly or pass settings via the formatting model. Validate all values before rendering. The bundled aircraft starter accepts its existing flight key. Extending it for client palettes or GLB models requires implementation.
5. For each PBIR visual use the first column's x and the last column's right edge to calculate a span. Round edges once. Verify page width, overflow and accidental overlap. Duplicate card components with unique IDs. Preserve the reading order in tab order.
6. Test in both modes, with a long localized label, negative variance, missing target and zero rows. Check the highest and lowest values, repeated slicer changes, exported static frame, reduced motion and direct report opening. Report actual evidence.

## Source components and 3D assets

Use the [catalog of free sources](../assets/design/catalog.json) by category. Open current primary pages and verify rights when recommending a specific asset. Record URL, author, downloaded version, permissions for changes and client redistribution, required notices, local filename, modifications and intended fallback. A gallery is inspiration unless its license covers reuse.

- **Models**. Distinguish sample data, semantic models, editable reports and geometry. Start with a PBIP or a sanctioned export for data binding. Preserve measure meaning and grain. For source data with no model, map calendar, fact, entity, comparison and target before styling.
- **SVG**. Study a chart's encoding. Use SVG measures for small read-only graphics and native or Deneb charts for data-point selection. Vega-Lite and D3 are design references or separate runtimes. A PNG export carries no marks that can filter the report. Remove script, event attributes and external references from imported SVG. Keep sensitive diagrams out of online editors.
- **Images**. Prefer approved brand files, local imagery or original isolated illustrations. Reserve empty space for actual data. For AI imagery request the physical object, viewpoint, light, crop, blank region and background. Keep all text, logos, numbers and geometry out of generated imagery. Retain the source and export compressed light and dark variants.
- **3D**. Get GLB or glTF where possible. Inspect units, pivot, mesh, material count, texture sizes and dependencies. Remove competing branding with authorization. Optimize a copy in Blender or glTF Transform. Compare load time, GPU use and legibility on target hardware. Check decoders and fonts offline. For native-only delivery render four fixed angles with consistent framing. For live rotation integrate a loader and renderer inside an approved custom visual or use a separate app. Test camera reset, keyboard, pause, resize, filtered model swaps and teardown. Use a procedural low-detail model if data orientation matters more than photorealism.
