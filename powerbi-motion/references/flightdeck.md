# Flight Deck: the cinematic decision scene

Use it when the user wants a striking hero page and the tenant allows uncertified custom visuals. Copy its method for other subjects before reusing its aircraft.

## Method

1. Pick one decision and one physical metaphor in which position, count or height carries a number. Here one figure is one passenger, distance from the door is minutes short, and the next flight's passengers change color when the delay reaches them.
2. Keep the decision arithmetic in [decision.ts](../assets/flightdeck/src/decision.ts), free of graphics, and test it against the DAX.
3. Render one 1920 x 1080 frame and judge it before adding controls. Check light, scale cues, ground contact and surroundings. An object on an empty floor looks like a toy.
4. Add detail through one merged mesh ([kit.ts](../assets/flightdeck/src/kit.ts)) and instancing, not through imported models with unclear rights.
5. State the finding in the headline. Show the cost of the choice as clearly as its benefit.

## Parts

| File | Role |
| --- | --- |
| [visual.ts](../assets/flightdeck/src/visual.ts) | Power BI adapter, headline, cost scale, slider, table fallback, `film()` for recordings |
| [model.ts](../assets/flightdeck/src/model.ts) | Reads the bound table. Role names are in [capabilities.json](../assets/flightdeck/capabilities.json) |
| [scene.ts](../assets/flightdeck/src/scene.ts) | Lights, sky, ground, passengers, seats, camera |
| [airport.ts](../assets/flightdeck/src/airport.ts) | Terminal, lounge, vehicles, painted stand |
| [aircraft.ts](../assets/flightdeck/src/aircraft.ts) | Aircraft geometry and skin |

Bind one row per connecting flight. The seat plan is one text measure, such as `12K:87 12J:60`, where the number is the percentage of days sold.

## Two looks

Set `objects.look[0].properties.style` in the visual's JSON. `'scene'` is the full-screen night apron. `'model'` draws the same data as a bright cutaway on a transparent floor, without its own headline or controls, for the middle of a [designed page](desk.md). Bind `Dark` to a measure that returns 1 for the dark theme. There is no Format pane entry yet.

## Cabin

[assets/cabin](../assets/cabin/src/visual.ts) is a second visual built from the same aircraft: the open cabin with one data point per seat. Bind `Seat`, `Share`, `Revenue` and `Everything` (all seats as text, so filtered seats stay visible in grey). A click on a seat filters the page. [stage.ts](../assets/stage/stage.ts) holds the shared canvas, labels, drag and selection for any further 3D object. Keep `Everything` on one row: repeating it on 302 rows sends about 750 KB per update.

## Limits

- Not certified. Verified in Chrome with a simulated host, not yet in Power BI Desktop or the service.
- The cabin is a schematic 302-seat plan for every departure. Holds run from 0 to 40 minutes in steps of 5.
- It needs WebGL2. Without it the headline, slider and a table remain. Use one such visual per page.
- The slider explores inside the visual. It does not filter other visuals. Bind the Hold role to follow a slicer.
- The B612 typeface is under the SIL Open Font License. Keep [OFL.txt](../assets/flightdeck/OFL.txt).
