# ChartCraft patterns for independent reports

Use the public product as a reference. Verify live capabilities, account limits and licensing at the time of the task. The following workflow is an independent implementation strategy. Avoid inferring undocumented internal technologies, reproducing paid assets, or sending a client's model to an external service without authorization.

## Read the right artifact

| Surface | Evidence and interpretation | Reusable action |
| --- | --- | --- |
| [Concepts](https://chartcraft.io/concepts), [Studio](https://chartcraft.io/) | Styles, illustrated pages, visual critique and mockup generation | Extract a grid, type scale, light direction, content hierarchy and focal element. Rebuild the data elements with live measures. |
| [Materials](https://chartcraft.io/materials) | Color-coordinated backgrounds, images, decorations and compositions | Maintain an asset manifest by entity and appearance. Separate decorative layers from numbers and navigation. |
| [Forge](https://chartcraft.io/forge/try), [MCP](https://chartcraft.io/docs/mcp) | Parameterized template and model-binding workflows, plus assistant-designed page checking | Validate the visual plan before generating project files. Preserve declared dependencies, warnings and fallbacks. |
| [Library](https://chartcraft.io/library) and [Bespoke](https://chartcraft.io/bespoke) | Editable examples and custom design services | Check the actual deliverable and rights. Review model, visuals, drill, navigation and rendering individually. |
| [Aurum Jet](https://chartcraft.io/blog/aurum-jet-free-power-bi-report) | Native cards with image measures, motion, photos, a map, buttons and mode-specific navigation | Use a disconnected theme table, reusable color measures, asset lookup, geometry measures and controlled selection state. |
| [Tarvik Airport](https://chartcraft.io/live/tarvik-airport) | Live concept with orbit, object selection and hold-time scenario. Its public page describes a saved model answer. | Specify separate requirements for DAX simulation, rendering, click selection and state. Do not promise WebGL behavior from a card. |

## Plan before generating

1. List only needed model declarations locally. Identify base measure, format, direction, target, prior period, comparison grain, time keys, segment and relationships. For an existing report, inspect field-level bindings and aggregations. Maintain an explicit mapping of template slots to actual names.
2. Produce a dry run. For each slot give page, rectangle, component, query role, measure or column, filter dependencies, empty state, accessible equivalent and fallback. Flag missing dates, duplicate KPIs, incompatible types, misleading totals, unclear sort order and impact of disconnected controls. Never fabricate unavailable comparisons.
3. For a templated external workflow, consult list_forge_options, suggest_binding and forge_report with dry_run enabled first. For an original page, consult get_report_recipe, then check_page and inspect the preview before build_report. Use these names only if the corresponding tools are connected. Check authorization before sharing metadata, images or paid calls. Bound-model and sample-page payloads differ. Local work can follow the same stages with no ChartCraft account.
4. Review an unstyled wireframe first. Apply one repeatable visual hierarchy and consistent spacing. Give a KPI a comparator, direction, time context and target when the data supports them. Choose a ranked bar for comparison, a trend for sequence, a bullet chart for target and a map for location. Avoid forcing equal-sized KPI strips onto every use case.
5. Compile the model separately from the rendering layer. Rebuild only affected components when palette, data binding or layout changes. Preserve manual work. Keep a reproducible record of token version, asset version and binding plan.

## Aviation worked example

- Ask whether to hold a connecting flight. Display waiting minutes, travelers protected, other travelers delayed, passenger-minutes and lost punctuality together. Tie each number to the selected scenario and a clearly defined threshold. Treat policy choices as simulations.
- Bind a route's endpoint to elapsed time and clamp progress. Preserve its final position if the animation never runs. Frame the map from visible points with padding and handle a single-point extent. Use the same time source for both the flight label and its symbol.
- Swap hero images by aircraft identifier and appearance. For long strings split the payload before model import, sort numeric chunk indices explicitly and verify reassembly. Check final URI size and refresh time. Use separate native buttons or slicers for input. Use bookmarks that change display state only when opening a panel should preserve filters.
- For interactive 3D, justify the third dimension with a meaningful action such as selecting a gate or inspecting an engine. For a presentation-only aircraft, use licensed pre-rendered views plus a native selector. Use an SDK renderer for free rotation, or separate the spatial experience into an app if it requires complex selection state.
