# Three.js in Power BI

## Pick a renderer

Use the [Three.js starter](../assets/three/) when the user wants an orbitable model or direct object picking in a Power BI SDK visual. The included example creates a stylized network of buildings. Its positions are schematic. Distinguish this from an actual projection of latitude and longitude. Keep the procedural 2D canvas aircraft renderer as an alternative with a depth buffer. For tenants that disallow third-party visuals, generate a separate native report with fixed viewpoints and an accessible table.

## Build a copy

1. Create a fresh Power BI visual project with pbiviz new. Use a unique GUID and update metadata and icon. Keep credentials and signing material outside the deliverable. Copy src/scene.ts, src/visual.ts, style/visual.less and capabilities.json from assets/three into matching paths. Retain the Three.js license notice in the visual when distributing it.
2. Reference configuration uses Node.js 24, powerbi-visuals-tools 7.2.2, Power BI visuals API 5.11.x, TypeScript 5.8.3, ES2022, DOM, node module resolution and skipLibCheck. Install matching versions of three and @types/three (reference versions 0.187.0) as local dependencies. Bundle with the visuals toolchain and run pbiviz package. Use the output .pbiviz from dist. No external scripts or network privileges are needed by this example.
3. Import into Desktop if the environment permits uncertified visuals. Bind a category to Site and a nonnegative numeric measure to Metric. Put units in the measure name. The sample formats values as numbers, independent of the model's format string. Extend with a format-aware formatter before using currencies or percentages. Show up to twelve ranked sites from the received categories. A Top N report filter can enforce a global ranking where input data may be reduced.
4. Use the list or a building to select one category, Clear to release, Orbit to toggle movement, Top or Reset to change the camera. Drag to rotate and scroll to zoom. The list and canvas operate on the same identities. Verify cross-filtering with a second visual in Desktop. The compact list is used at widths under 530px, heights under 300px, on WebGL failure or when the list-only formatting switch is enabled. A blocked custom visual cannot display even this fallback.
5. Test with no data, zero, negative and blank rows, a reordered dataset, duplicate labels, reduced viewport, ignored interactions, disabled graphics and context loss. Test resource cleanup after filter changes and dispose. A mock host only verifies the packaged runtime under the simulated API. Check target Power BI Desktop, Service, mobile and export separately.

## Adapt the scene

- Use a perspective camera for immersive walkthroughs and orthographic for comparisons. Avoid relying on perspective for quantitative interpretation. Retain comparable bars and labeled values. Idle the animation loop when still. Limit pixel ratio, reuse geometries, skip work when hidden and clean up GPU resources.
- Bind stable business IDs to meshes. Rebuild selection IDs from each Power BI update before sorting. Map a raycast hit to the owning business object. Separate a drag from a click and preserve the camera on selection. For exact numeric comparisons use the adjacent list.
- For imported models add GLTFLoader and parse trusted self-contained GLB bytes. The supplied example draws meshes procedurally and has no GLB loader. Check external file references, licenses, texture budgets and decoder dependencies. Keep assets local. Guard asynchronous loads against stale updates and dispose superseded materials, textures, geometry and animations.
- For a banking network, adjust the building geometry for the client. For RAM, replace the mesh factory with approved aircraft geometry and use a parts hierarchy for engine selection. For telecom, use rack and antenna geometry. Never imply that an orbitable 3D scene is native SVG or that every tenant will enable WebGL2.

[Renderer](https://threejs.org/docs/pages/WebGLRenderer.html) · [OrbitControls](https://threejs.org/docs/pages/OrbitControls.html) · [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) · [Power BI selection API](https://learn.microsoft.com/en-us/power-bi/developer/visuals/selection-api)
