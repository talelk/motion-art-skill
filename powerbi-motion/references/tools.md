# Generators and checkers

Run from the skill directory. Every generator refuses to overwrite existing output.

| Need | Command | Notes |
| --- | --- | --- |
| Company report | `python3 scripts/new_report.py folder Name --title "Company, concept" --locale fr-FR` | Builds at once. Then `report.py preview` or `report.py film`. See [company reports](company.md) |
| Look at every state | `node scripts/check_preview.cjs preview.html out/ --states 12` | Text over text, clipped text, cut cells, page errors, one capture per state. Set `PLAYWRIGHT_FROM`. Add `--flat` to leave 3D visuals out |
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

The write-back starter records a request for approval. Do not extend it to command an operational system without the client's control owner.
