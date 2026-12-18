# Package and diagnose an editable project

## Portable layout

- Package each edition in its own ZIP by default. Place the .pbip file at the archive root beside the report and semantic model folders. Include every required resource, schema entry point and .platform file present in the generated project. Exclude local .pbi state, caches, certificates, credentials and development dependencies. Keep reusable visual source separate from runtime resources.
- In a local project called Demo, set artifacts[0].report.path to Demo.Report. Put definition.pbir in Demo.Report, beside the definition directory. Set datasetReference.byPath.path to ../Demo.SemanticModel using forward slashes and correct case. Include Demo.SemanticModel/definition.pbism and its complete TMDL tree or model.bim. A byConnection report depends on external access. Never describe it as self-contained.
- Check that the ZIP preserves directories, with no case-insensitive name collisions. Keep Windows paths short. A .pbip file is a pointer. Copying it alone loses the report and model.
- Run the bundled checker on the ZIP and then its extracted common root. It reads local references, page order, selected visual metadata and custom visual manifest links. It also stops on coded accents such as `\u00e9` in Power Query data, accented table names without quotes and a bare `&` in SVG text: Power BI shows these only after opening, and a preview does not. It does not execute embedded code, validate all schemas, test network access, inspect every dependency or certify archive safety. For deliberately external models or other supported layouts, check the target format manually. Treat unfamiliar structures as a reason to inspect.

## Test distinct layers

1. Validate the source with a version-compatible Power BI report authoring CLI when available. Parse TMDL with the Microsoft Tabular Object Model and M with the Power Query parser. Distinguish parse success from successful refresh.
2. Calculate independent expected results from fixtures. Test normal, empty and extreme selections, local number formatting, time boundaries, and at least one scenario with a cost. Provide short DAX queries for reproduction. Use the actual DAX engine when available. State explicitly when using a simulation.
3. Decode sample image URIs, parse XML and render at presentation size. Check the start, middle and final frame, including the static appearance when animations are disabled. Verify that chart markers land on their paths. Check for clipping, lost labels and stale selections.
4. Extract a fresh copy away from the build folder. In Power BI Desktop open the project, refresh, exercise filters, test navigation, switch visual variants and check the native edition independently when possible. Check the requested publishing environment separately if authorized.

## When Desktop reports a missing definition.pbir

1. Inspect the exact delivered ZIP and trace the failing .pbip pointer. Compare the expected and actual relative paths. If absent, restore the original report definition and its referenced content from a known source. Avoid inventing a blank file or moving only the entry point.
2. If present, distinguish a bad pointer from an incomplete extraction. Extract all files to a new short local folder, close the archive, and open the report folder's definition.pbir directly in Desktop. Keep the model beside the report. Refresh once for a cache-free import model. Report only the cause established by evidence.
3. If direct opening works, inspect the original pointer and extraction location. If it fails, use the exact Desktop error path, version, and the extracted folder listing to distinguish an inaccessible file, incompatible report format, missing model or visual restriction. Request only missing information. A blocked custom visual is a separate issue.
4. Repackage one report and its dependencies with a short opening note if that removes ambiguity. Check the delivered ZIP again. Do not claim the user's local issue is resolved without a successful open.

Use [Microsoft's report folder reference](https://learn.microsoft.com/power-bi/developer/projects/projects-report) and [project overview](https://learn.microsoft.com/power-bi/developer/projects/projects-overview) to confirm current format behavior.
