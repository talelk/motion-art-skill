# ChartCraft patterns for independent reports

Use the public product as a reference. Verify live capabilities, account limits and licensing at the time of the task. The following workflow is an independent implementation strategy. Avoid inferring undocumented internal technologies, reproducing paid assets, or sending a client's model to an external service without authorization.

## Contents

- Read the right artifact
- Plan before generating
- Aviation worked example
- What 21 examples do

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
2. Produce a dry run. For each slot give page, rectangle, component, query role, measure or column, filter dependencies, empty state, accessible equivalent and fallback. Flag missing dates, duplicate KPIs, incompatible types, misleading totals, unclear sort order and impact of disconnected controls. Never fabricate unavailable comparisons: a made-up prior year or target reads as a published figure once it sits on a card.
3. For a templated external workflow, consult list_forge_options, suggest_binding and forge_report with dry_run enabled first. For an original page, consult get_report_recipe, then check_page and inspect the preview before build_report. Use these names only if the corresponding tools are connected. Check authorization before sharing metadata, images or paid calls. Bound-model and sample-page payloads differ. Local work can follow the same stages with no ChartCraft account.
4. Review an unstyled wireframe first. Apply one repeatable visual hierarchy and consistent spacing. Give a KPI a comparator, direction, time context and target when the data supports them. Choose a ranked bar for comparison, a trend for sequence, a bullet chart for target and a map for location. Avoid forcing equal-sized KPI strips onto every use case.
5. Compile the model separately from the rendering layer. Rebuild only affected components when palette, data binding or layout changes. Preserve manual work. Keep a reproducible record of token version, asset version and binding plan.

## Aviation worked example

- Ask whether to hold a connecting flight. Display waiting minutes, travelers protected, other travelers delayed, passenger-minutes and lost punctuality together. Tie each number to the selected scenario and a clearly defined threshold. Treat policy choices as simulations.
- Bind a route's endpoint to elapsed time and clamp progress. Preserve its final position if the animation never runs. Frame the map from visible points with padding and handle a single-point extent. Use the same time source for both the flight label and its symbol.
- Swap hero images by aircraft identifier and appearance. For long strings split the payload before model import, sort numeric chunk indices explicitly and verify reassembly. Check final URI size and refresh time. Use separate native buttons or slicers for input. Use bookmarks that change display state only when opening a panel should preserve filters.
- For interactive 3D, justify the third dimension with a meaningful action such as selecting a gate or inspecting an engine. For a presentation-only aircraft, use licensed pre-rendered views plus a native selector. Use an SDK renderer for free rotation, or separate the spatial experience into an app if it requires complex selection state.

## What 21 examples do

Seen on 19 December 2026 on the public pages: screens, stills of the films, product texts. Sixteen library reports, three free reports, two live demonstrations. All companies and figures in them are fictional. Learn the reasoning. Draw your own objects, and leave their artwork, names and layouts to them.

### Two families

| | Power BI reports | Live web applications |
| --- | --- | --- |
| Which | The 16 library reports, Aurum Jet, Atelier Nord, Colis Pro | [Ondrel Works](https://chartcraft.io/live/ondrel-works), [Tarvik Airport](https://chartcraft.io/live/tarvik-airport) |
| Camera | Fixed. Depth comes from an isometric drawing, a prepared picture or a cut-out photograph | The reader turns it, sees from above, zooms, resets |
| Choice | Native controls redraw the pictures | Click on the object itself, sliders, a play button |
| Delivered as | PBIP | Application for Microsoft Fabric or Databricks |

So a camera that turns is part of their range, and belongs to the second family.

### Objects in perspective

| Example | The object is the chart | Choice and second page | Detail to remember |
| --- | --- | --- | --- |
| Solstead, energy of a district | 24 roofs in isometric view, one amber column on each for its energy | A home opens panel by panel, one column for each panel | The unit is printed. Hourly bars, the split and the month are drawn as the same cubes. Weak roofs and the shade of a tree are named |
| Opaline, residence | A flat with glass walls, then the whole building with one face for each flat | Four layers: climate, air, light, access. A flat or a room opens its card | Colour is the state of the stay. A wire goes from the room to its card |
| Tenon, office fit-out | The floor is furnished on one side and wireframe on the other: the border is the progress | A zone opens its tasks. Page 2 is the programme | Dimension lines in metres. Progress ticks in the cards use the same orange |
| Gradine, stadium | Stands cut open, colour by filling | Layers for gates, food, transport. An hour replays. Page 2 shows the queues person by person, under three repair plans | Cards of an inactive layer go pale, they do not disappear |
| Flanor, museum | Rooms tinted by crowd, arrows through the doors | An hour replays the day. Page 2 stands in front of the paintings | One silhouette for one visitor, with a scale in metres. Serif italics only for names of works |
| Tablune, brasserie | The dining room and the kitchen, lit | Lunch or dinner changes light, theme and figures. Each ticket is a line until now | Sold-out dishes are struck through. Lateness has one colour everywhere |

### A subject in the spotlight

| Example | The object is the chart | Choice and second page | Detail to remember |
| --- | --- | --- | --- |
| Verran, vineyard | The estate photographed from above fills the page, parcels are outlined on it | A parcel lights up. Page 2 ranks parcels for picking | Smoked glass cards tinted by the photograph. A button-shaped line gives the next action |
| Sillon, railway | The time and distance graph of the trade | A train turns blue, the others stay grey. Page 2 follows it along the line | A cut-out train crosses the page and passes between the cards |
| Apsis, launch | The plume of the rocket follows the altitude curve, at true scale | A flight event takes the page back in time. Page 2 is five channels on one time axis | Flown is solid, predicted is dashed, the next event is amber on the curve and in the list |
| Chicane, endurance race | The car over the circuit, then in the pit seen from above | A lap takes the page back. A stop replays second by second | The car goes under the cards at an angle. Each wheel has its wire, the slow one is red |
| Corvane, tennis | The court, with the path of each serve and its bounce | A set, a player or a zone filters. A point replays from three views | Television language: slanted plates, two player colours kept in every chart, a ticker |

### Pure graphics

| Example | The object is the chart | Choice and second page | Detail to remember |
| --- | --- | --- | --- |
| Tally, freelancer | Invoices are paper tickets, savings for tax fill a jar | A client or an invoice. Page 2 draws each invoice from sent to paid | Stamps fall on the tickets: paid, overdue. Thick outlines and offset shadows everywhere. The card ends with how late this client pays |
| Kiln, computing cluster | 512 processors are 512 squares | A job lights its squares. Page 2 opens a rack | Black, one green for load, orange kept for alerts |
| Forma, festival | Half discs whose area is the crowd | A stage fills page 2 with its colour | Primary colours and simple shapes, one very wide typeface. Dashed outline for capacity |
| Ingot, steelworks | Two furnaces as slanted bars, filled heat after heat | A furnace, then one heat minute by minute | Poster in red, black and cream. Every slant has the same angle. Metal runs during the entrance |
| Whorl, album release | A disc with one lobe for each hour, other days as other shapes | A day comes to the centre. Page 2 draws each track by where people leave | One family of rounded shapes for every chart |

### Live web applications

| Example | The object is the chart | Choice | Detail to remember |
| --- | --- | --- | --- |
| Ondrel Works, production line | A white scale model with yellow robots. In the analysis tab, columns of lost hours stand on the machines | Change the start and length of a stop, see the units lost. Play the plan | Same place in three tabs: flat plan for the review, model for the shift, model with columns for the month. The bar of the shift shows made, to make, lost |
| Tarvik Airport, hub | A ring terminal with six satellites. Arcs show transfers | Hold one flight by some minutes: connections kept against cost | One decision stays in the header of each tab. The decision card looks like a boarding pass |

### Free reports in the manner of an application

| Example | What it shows | Detail to remember |
| --- | --- | --- |
| Aurum Jet, private jets | Light and dark, filter drawer, booking dialog, photographs that follow the aircraft | 119 visuals, none is a chart visual: the drawings are SVG measures in native cards |
| Atelier Nord, architects | A planning that can be clicked, a building that rises with progress, a page for each project | Black and white only. Plans of buildings are the ground of the page |
| Colis Pro, parcels | Five pages, alerts panel, settings panel, French and English | One slicer translates every label through measures |

### Beyond these 21

Seen on 22 December 2026: the [concepts page](https://chartcraft.io/concepts) shows 50 dashboards in 39 styles, and a third live application, [Stint](https://chartcraft.io/live/stint). "Each page starts from one idea and one style, then pushes it as far as it goes." Each concept page gives its idea in one paragraph, its colours and its three typefaces. Open the images, not only the texts.

- [Spindle](https://chartcraft.io/concepts/spindle) and [Moirage](https://chartcraft.io/concepts/moirage) are plain grids of cards. Their class comes from the ink, the lines and the type, which reach every bar and button.
- [Crema](https://chartcraft.io/concepts/crema), [Sillon](https://chartcraft.io/concepts/sillon) and [Apsis](https://chartcraft.io/concepts/apsis) join one photographic object to a precise chart: the steam, the track, the plume becomes the curve.
- Dense, exact figures stand everywhere. The image is never a stage with a few labels pinned on it.

### What they share

1. What carries the figures belongs to the trade.
2. One idea and one language, kept in the smallest part.
3. An identity of its own for each report: type, shapes, ground, light.
4. Few colours, each with one meaning.
5. A choice changes the page, and the rest stays readable.
6. Each figure has its target, plan, average or day before.

### What differs, on purpose

Idiom, typeface, density, light or dark ground, place of the hero: centre for Solstead, full page for Verran, diagonal for Chicane, none but a grid for Kiln. A report that copies the composition of one of them has missed the point: each composition comes from its object.
