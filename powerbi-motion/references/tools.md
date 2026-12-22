# Generators and checkers

Run from the skill directory. Every generator refuses to overwrite existing output. `--help` gives the options.

Findings have three levels. STOP: Power BI refuses it or shows something false. LOOK: a person must judge. HINT: it works and could be better. The rules are in `assets/desk/rules.py`, which the generator also applies before it writes a file. Add a new rule there, once.

| Need | Command | Notes |
| --- | --- | --- |
| Company report | `python3 scripts/new_report.py folder Name --title "Company, concept" --locale fr-FR` | Builds at once. Then `report.py preview` or `report.py film`. See [company reports](company.md) |
| Deliver a company report | `python3 scripts/deliver.py folder [--fonts folder] [--no-film]` | Build, tests, ZIP, checks, every state, video. Writes `folder/delivery` only when all of it passed |
| Every offline check | `python3 scripts/check.py project-or-zip [--hints]` | Links, known mistakes, layout, design, text fit and model hints |
| Links and known mistakes | `python3 scripts/check_pbip.py project-or-zip` | Reads files only, runs no report code |
| Rectangles | `python3 scripts/check_layout.py Name.Report` | Outside the page, controls over controls, missing alternative text. Counts a control over a picture without listing it |
| Design | `python3 scripts/check_design.py project/ [--against folder ...]` | Static pages, missing colour roles, contrast, grid, icons, repeated pictures, layouts that look alike. See [application pages](app.md) |
| Sheet for a reviewer | `python3 scripts/contact_sheet.py sheet.png captures other/captures [--states 0,dark]` | One row of captures for each report, for a reviewer who has not seen the code. Needs Pillow |
| Backdrop of a page | `node scripts/render_backdrop.cjs scene.svg out.png --width 1440 --height 900 --scale 1.5` | Renders an SVG or HTML scene, filters and embedded pictures included, to PNG in Chrome. Convert to JPEG with Pillow, then store it with `app.photo` and `resources={file: ("Image", bytes)}`. An `feTurbulence` filter paints its whole filter region, a pale rectangle around the shape: end it with `<feComposite operator='in' in2='SourceGraphic'/>`. Needs `PLAYWRIGHT_FROM` |
| Photograph for a card | `python3 scripts/photo.py source.jpg out.png WIDTH HEIGHT [--focus x y] [--duo dark light]` | Cut, sized and with round corners, in two brand colours if asked. Needs Pillow |
| Look at every state | `node scripts/check_preview.cjs preview.html out/ --states 12` | Text over text, clipped text, cut cells, page errors, one capture per state. Adds the dark theme and the open drawer. With 3D visuals, if the page times out, set `CHROME_ARGS='--use-angle=vulkan --enable-gpu --ignore-gpu-blocklist'`. `PLAYWRIGHT_FROM` is the folder that has `playwright-core` in its `node_modules`. Add `--flat` to leave 3D visuals out. A strip of digits that rolls behind a clip, as in a meter, is measured by its window when its group carries `data-window='x y w h'` |
| Country or region outline | `python3 -I scripts/make_map.py config.json shapes.shp out.json` | Shapefile to short SVG paths, with `merge` for one outline |
| Logo shapes | `python3 -I scripts/extract_logo.py logo.svg out.json --source "address, owner"` | Vector shapes only. Reports what it ignored |
| What-if scenario | `python3 scripts/make_scenario.py assets/scenarios/price.json out/` | Needs a benefit and a cost. Templates: price, staffing, discount, capacity |
| Floor plan or twin | `python3 scripts/make_plan.py assets/plans/branch.json out/` | TopoJSON plus key table. Templates: branch, datacenter, store, terminal, hospital |
| Routes with coordinates | `python3 scripts/make_routes.py places.csv routes.csv out.csv` | Adds great-circle distance |
| Tokens from a brand file | `python3 scripts/extract_theme.py brand.css tokens.json --name "Client"` | CSS, SVG, HTML or an image. A proposal to confirm |
| Model review | `python3 scripts/profile_model.py project/ --trace export.json` | Static candidates. The trace comes from Performance Analyzer |
| Text fit | `python3 scripts/check_text.py project/` | Estimated widths for literal text |
| Asset rights | `python3 scripts/check_assets.py folder/ --init` | Records source, author, licence and redistribution |
| Video | `node scripts/make_video.cjs page.html out.mp4` | Records a page with `window.tour`. Label it as a browser preview |
| Declarative charts | `assets/deneb/*.json` | Ten templates to import in Deneb 2 |
| Write-back | `assets/actions/record_decision.py` and `.sql` | Fabric function starter. Tested with a stand-in, never deployed |

## Programs from others

Neither is needed, and neither is part of the skill. Ask before installing one for the user.

- [fab-inspector](https://github.com/NatVanG/fab-inspector) (MIT) reads a report against rules, in Docker. Run it without network on a copy, with the folder mounted read-only. It asks for a `.platform` file beside the report. On our reports it warns about colours outside the theme and tables with many objects: both come from the design and can stay.
- Microsoft's modeling MCP server, `@microsoft/powerbi-modeling-mcp`, can validate and run DAX against a real model. It starts on Linux. It asks the user to accept Microsoft's licence: that decision is theirs. Point it at a copy of the project.

The write-back starter records a request for approval. Do not extend it to command an operational system without the client's control owner.
