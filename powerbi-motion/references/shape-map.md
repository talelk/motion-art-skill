# Shape Map plans

Use the native Shape Map for cabins, branches, stores or racks where each shape is one business entity.

- Draw one polygon per entity as TopoJSON. Put the business key in `properties`, with the same text as the Location column. Keep keys unique and below 1,500 shapes.
- Scale the plan into a few degrees around longitude 0, latitude 0 and use Mercator. Wind exterior rings clockwise with latitude pointing up, otherwise d3 fills the whole map except the shape.
- Package the file in `StaticResources/RegisteredResources` and list it in report.json as `{"name": f, "path": f, "type": "ShapeMap"}`.
- In the visual, `objects.shape` holds `datasourceType` 'file_upload', `map.geoJson` (type 'packaged', name, content) and `projectionEnum` beside `map`, not inside it. Roles are Category (location), Value (color) and Tooltips. The gradient is `dataPoint.fillRule.linearGradient2`.
- The structure follows reports found in public repositories, not Microsoft documentation. Open in Desktop and check **View map type key** before delivery. Label a schematic plan as schematic.
