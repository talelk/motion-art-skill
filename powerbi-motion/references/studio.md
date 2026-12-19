# Studio custom visuals

**Status: these eleven visuals draw, resize, filter and finish on a bench that plays the host of Power BI in Chrome. None has run in Power BI. Treat them as experimental, and test a visual before showing it to a client.**

In the lab repository, `node visuals/harness.cjs [visual ...] --out folder` runs the packaged file of each type in a sandboxed frame: no data, data, a click, a filter, a new size. It reports LOOK for an error, a network request, an empty panel or an update that never ends, and it needs a graphics card. It does not judge beauty, so look at the captures.

Use at most one of these visuals on a page, as its hero, and keep a native table or chart beside it that gives the same figures. [Concept](concept.md) says when a library chart is the right technique. Known limits: the `radial` topology lets names touch the next node on a graph of fewer than ten nodes, so prefer `layered` or `force`. Race gives each item its own colour because bars change places: keep it under eight items. Rive shows only a message until it has a .riv file.

| Visual | Library | Data roles | Types |
| --- | --- | --- | --- |
| Motion Race | GSAP (GSAP Standard License) | Label, Value, Reference | bars, lollipop |
| Motion Chord | D3 (ISC) | Source, Target, Value | chord, arc |
| Motion Charts | Apache ECharts (Apache-2.0) | Group, Label, Value, Extra | sunburst, treemap, sankey, radar, funnel, rose, heatmap, calendar, candlestick, waterfall |
| Motion Particles | PixiJS (MIT) | Source, Target, Value | flow |
| Motion Signals | Lottie (MIT) | Label, Value, Reference | higherIsBetter, lowerIsBetter |
| Motion Rive | Rive (MIT) | Value | contain, cover |
| Motion Routes | deck.gl (MIT) | From, To, FromLat, FromLon, ToLat, ToLon, Value | trips, arcs, columns, globe |
| Motion Places | MapLibre GL (BSD-3-Clause) | Place, Lat, Lon, Value | bubbles, pulse, heat, towers |
| Motion Topology | AntV G6 (MIT) | Source, Target, Value | layered, radial, circular, force |
| Motion Process | AntV X6 (MIT) | Source, Target, Value | horizontal, vertical |
| Motion Twin | Babylon.js (Apache-2.0) | Object, Group, Value | racks, towers, tanks, floor |

- [base.ts](../assets/studio/base.ts) handles data, selection, tooltips, rendering events, the text equivalent and the table fallback. A renderer only implements `draw()` and `clear()`. [manifest.json](../assets/studio/manifest.json) is the source for GUIDs, roles and types. Never change a GUID after release.
- Build in a workspace with esbuild and powerbi-visuals-tools. Bundle to one file first. Then package with `--no-minify`: a second minify pass produced invalid JavaScript from deck.gl. Parse the packaged script before delivery.
- Unverified in the Power BI sandbox: web workers from blob URLs (Motion Places), WebAssembly (Motion Rive), and several WebGL visuals on one page. Forum reports say the sandbox may block workers. Motion Places then falls back to its table.
- Certification forbids `fetch` and `XMLHttpRequest`. The packager's audit finds such references in the Particles, Signals, Rive, Places, Topology, Process and Twin libraries, so those packages would not pass as they are.
- GSAP is not open source. Its Standard License allows this use, but not a no-code animation builder that competes with Webflow. Keep its copyright notice.
- Motion Rive ships without artwork. Use a .riv file you have the right to redistribute.
