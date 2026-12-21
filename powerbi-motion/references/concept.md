# Concept: one idea, drawn from the trade

Read this before any layout. The aim is class: a reader recognises the trade with the logo hidden, and the whole report looks drawn by one hand. Motion, 3D and photographs serve that. The [gallery](gallery.md) shows the level to reach, in captures of the six best reports of this skill. [Product patterns](chartcraft.md#what-21-examples-do) shows how 21 published examples do it.

## Contents

- 1. Analyse the trade
- 2. Find the one idea
- 3. Choose one visual language
- What the skill gives, what you draw
- Objects: free sets first, then your own drawing
- Why a page has no wow, and the four layers that give it one
- 4. Compose the page
- 5. Show time and certainty
- 6. Make the choice change the scene
- When 3D earns its place
- 7. Write the contract of each page
- 8. Judge class, not only defects
- The guard

## 1. Analyse the trade

Write these five lists from the company's own documents. They are the raw material of every image.

| List | Question | Example: a power producer |
| --- | --- | --- |
| Decisions | Who opens the report, what do they decide, how often? | Which project first, when to stop a unit |
| Objects | What does the trade build, sell, carry, repair? | Boilers, chimneys, pylons, turbines, basins |
| Flows | What goes in, changes, comes out? | Coal, steam, power, water, money |
| Places | Where does it happen, at what scale? | One coast, six units, a long line |
| Rhythm | What comes back, what moves forward, what stops? | Overhauls, project stages, a programme to 2030 |

Look also for the chart the trade already owns: the time and distance graph of a railway, the match sheet of tennis, the heat log of a steelworks. Experts read it at once, and no template has it.

Done when each page has one decision, and one object, flow, place or rhythm that can carry its figures.

## 2. Find the one idea

Propose three ideas for the report, one line each, in this form: *the object is the chart, because…* Make them three kinds: a place or a map, an object, a flow or a schema. Sketch each in a few SVG shapes, a minute of work, before building any page: a weak idea shows in the sketch. Save the three in `concepts/` beside `report.py`, as SVG or PNG: `deliver.py` refuses a report without them, because an idea that was never put beside two others is usually the first one that came.

- Solar co-op: the roofs are the axis, the columns that stand on them are the energy.
- Fit-out of an office: the line between the furnished half and the wireframe half is the progress.
- Rocket launch: the plume is the altitude curve.
- Freelancer: an unpaid invoice is a paper ticket waiting for its stamp.

Keep the idea that passes all four tests. Show the three to the user when the choice is open; when they asked you to go ahead, choose, and say which two you left out and why.

1. **Swap.** The logo of a company from another trade makes it wrong.
2. **Carry.** The object holds the main figure. Remove the object and the figure is lost with it.
3. **Extend.** The same idea draws the small cards and the second page.
4. **State.** You can say what the object does when the reader chooses something.

## 3. Choose one visual language

Choose one idiom and keep it on every page. Hero, small cards, icons and labels share its line weight, light direction, corners and palette.

| Idiom | Strong for | Built with |
| --- | --- | --- |
| Isometric drawing | A site, a building, a plant, a district | SVG blocks on one grid, one light direction |
| Annotated photograph | A landscape or a place people know | `photo.py`, then a transparent SVG above it |
| Cut-out subject | One proud object: a train, a car, a turbine | A cut-out picture, pins above it, cards over its edges |
| Broadcast | Sport, live events | Slanted plates, the field in perspective |
| Poster | Industry, culture, festivals | Flat shapes, one huge condensed or wide typeface |
| Paper | Invoices, tickets, orders | Outlines, offset shadows, stamps |
| Instrument | Computing, control rooms, flight | Dark ground, dense grid, one alert colour |
| Map | Networks, routes, coverage | `make_map.py`, Shape Map, Motion Routes |
| Turning 3D | Objects that hide one another, where turning answers a question | See [below](#when-3d-earns-its-place) |

One language does not mean one form. Change the subject, the scale and the composition from page to page: the site, then one unit of it, then its money. Keep the hand.

Give the report its own typeface pairing, shapes and ground. Two reports made in a row must not look like the same template in other colours: the client sees the earlier report too, and a recoloured template says the trade was not read.

## What the skill gives, what you draw

| Layer | Holds | Rule |
| --- | --- | --- |
| Engine | `generator.py`, `rules.py`, `native.py`, `frame.py`, the preview and the checks | Shared and strict. A new mistake to catch goes in `rules.py` |
| Grammar | `system.py` and `story.py`: roles, `each`, `tone`, entrances, travel, bridge. `kit.py`: the answer as title, formats, open tables | Shared behaviour, no look. It says how a mark enters, answers and travels, never what it is |
| Scene | The ground, the hero, the small cards, the composition | Drawn for each report from its idea. Never copied from another report |

The starter's hero is a wireframe marked `data-starter`, and `check_design.py` reports it until you replace it. A part moves from a scene to `kit.py` only when three reports use it unchanged. Read earlier reports for why their idea works, then draw your own.

Earlier reports to compare against are in the [gallery](gallery.md), ranked best first by the owner of the skill: the bank, the pasta maker, the airline, the connections desk, the fibre installer, the retailer. Their captures ship with the skill in `assets/gallery/`. Their code sits in the repository beside the skill, `sample/<name>`, not in the installed copy.

`sample/hopital` is a trial on a new trade, kept to show free pictograms with their licences. Its finish is the weakest: never take it as a model of look.

## Objects: free sets first, then your own drawing

Hand-drawn objects look amateur next to a set made by illustrators. A bed drawn in thin strokes reads as a barcode at real size. Before drawing an object of the trade, look for it:

1. List the objects the scene needs: the repeated small marks (a bed, a seat, a parcel, a person) and the few large ones (a vehicle, a machine, a building).
2. Search the `Images` rows of the [catalog](../assets/design/catalog.json), then the web, for a free set that has them. Open the licence file of the set itself. CC0, MIT, ISC and OFL need no more than the notice. CC BY needs the credit on the page. A "free" gallery that needs a link or an account is not free for a report that is shared.
3. Keep the original files and the licence in the report's `art/` folder, with a short README: file, set, licence, source.
4. Use at most two families: one plain set for the small marks, recoloured by a role through `currentColor`, and one coloured set for the large objects.
5. Read each file with `system.picture(file, ink)`: it keeps the paths, rounds the coordinates and gives `currentColor` a role. Define it once in `<defs>`, then repeat it with `<use>`, or a `<pattern>` for hundreds.
6. Credit the sets on the page, in the smallest type, and in `SOURCES`. A licence that asks for its notice in every copy, such as MIT, goes in the `NOTES` of the measures that hold the paths.

Draw by hand only what no set covers: the ground, the building in section, the sky. Give it volume and light: a shaded side, a lit inside against a dark ground, a few large marks beside many small ones. A flat page of thin marks fails even with zero findings.

## Why a page has no wow, and the four layers that give it one

A page can pass every check and still look like a template. The usual causes, in the order they cost:

1. **Pictograms at hero size.** A line icon from a plain set is right for a row of thirty small marks, and generic at 120 px. Large objects come from a coloured 3D or illustrated set (Fluent Emoji 3D, MIT), lit and placed in a scene, not set on a flat card. Each object stands for a figure or a category of the page, and says which: one object per branch under its own panel, with its name. An object chosen to fill the street (a tram, a taxi, a hugging blob) reads as noise, however well drawn. Prefer the object anyone names at once: a heart for life cover, a car, a house.
2. **Motion that reacts to nothing.** A fade, a rise and a loop of rain are the same on every report. Motion must come from the object and the figure: rain that splashes on the canopy and drips off its points, one falling drop per unit of what is paid out, a figure that counts up like a meter, a lightning flash that grows with the scenario.
3. **No depth or atmosphere.** A flat night colour is not a night. A sky, a skyline, lamps with a glow, a wet street with reflections, fog and grain make the place.
4. **A template layout.** Title, cards, chart in a grid. The object must stand in its place with the figures pinned on it, and the cards in its margin.

A living page is four layers, from the back:

| Layer | Made with | Moves | Limit |
| --- | --- | --- | --- |
| Backdrop | A JPEG of the whole page, drawn as SVG and HTML for this report with 3D objects baked in, rendered with `scripts/render_backdrop.cjs`, stored in the report with `app.photo` | Never | About 200 KB in JPEG at 1.5x. Keep the left column and the foot dark enough for text |
| Ground | A transparent SVG picture that no choice redraws | Endless signs of life: rain, fog, a flash | 32,767 characters |
| Hero | A transparent SVG picture from the data, or a custom visual | Answers each choice, then its own endless life precomputed per state (splashes, drips, drops) | 32,767 characters per picture; aim for 28,000 |
| Natives | Slicers, tables, charts | Power BI's own | None |

When the hero must move continuously with the figures (physics, wind, a tween between two states), write a small custom visual for the report, as `sample/bna/visual` does: a canvas, one text measure, the same figures in a native table beside it, and a `film(t)` method so the video records it frame by frame (see [Studio](studio.md#a-custom-visual-for-one-report)).

`sample/bna` (BNA Assurances) shows the four layers: a night city under rain, the umbrella of premiums with the claims rising in its canopy, a storm page on a canvas visual, and the agencies seen from orbit.

## 4. Compose the page

- **Hero first.** It takes about half the page, in the centre or bleeding off an edge, on a quiet ground. Cards stand around it and may cover its edge. Let the subject pass under a card or out of its frame once: depth comes from that.
- **Pin the figures on the object.** A label is a small pill: name, then value in bold. A thin wire ties it to a dot on the exact part. Selected: dark pill. Others: light pills. Wires never cross, pills never cover each other or the object they name: a crossed wire ties a figure to the wrong part, and the reader trusts the wire.
- **Draw quantities to scale on the object.** Columns on roofs, level in a tank, colour in a room, people in a queue. Print the unit once: "one column, 100 MW", "one figure, one person".
- **Carry the idiom into the small cards.** In an isometric report the small bars are small blocks, and the split is a row of cubes. A card that would suit any report breaks the language: redraw it.
- **Few colours, each with one meaning.** A neutral ground, one accent for what matters, one colour for alerts. Categories get their own colours only when they keep them on every page.
- **Three sizes of text.** One huge figure in each area, its unit small beside it, then precise captions. Density is welcome when alignment is strict. Every figure has a comparison: target, plan, average, the day before.
- **Quiet header.** Mark and name, two tabs, context, date, state. The page starts with the object, not with a banner.

## 5. Show time and certainty

| State | Drawing |
| --- | --- |
| Done, exists | Solid, full colour |
| Planned, not built | Wireframe or dashed outline, same shape and scale |
| Forecast | Dashed line, hatched or hollow bars |
| Now | One vertical line with its pill, at the same date on every chart of the page |
| Alert | The alert colour, on the part itself and on its row in the list |
| Not chosen | Same drawing, paler |

Write "live" only on live data. Published or sample figures carry their date.

## 6. Make the choice change the scene

- Choosing an object, a row or a moment changes the whole page: the part lights up, the others go pale, the labels, cards and conclusion follow. Choosing again goes back.
- Choose the one interaction that the trade would recognise, then stop: replay an hour, go back to a lap, switch layers (climate, air, light, doors), day and night, test a delay.
- Two levels. Page 1 shows the whole. Page 2 opens one element with the same drawing, closer.
- A scenario shows its cost beside its gain, on the object and in figures.
- End with a sentence that concludes: "pays 4 days late on average", "send crew 3 to parcel 12". Compute it from the data.

Motion has three jobs: an entrance that builds the object in reading order, an answer to a choice, and one or two endless signs of life such as steam, a blade or a light. Anything else stays still. The best motion is tied to a figure: one falling drop per 4 MDT paid, a meter that rolls to the total, a beam that falls on the chosen region.

### In Power BI

- A picture visual is not clickable part by part. Put the choice in a native slicer, table or button whose shape follows the drawing: transparent tiles over the quarters of a site, rows of the list beside it. Published films show native selection frames in this way.
- Split the hero into layers: the ground with endless motion, which no choice redraws, then a transparent picture with the marks, the light and the labels. Each layer has its own limit of 32,767 characters.
- A choice loads a new picture, so draw the previous state first when a part must travel.

## When 3D earns its place

A fixed isometric drawing in SVG is the default for a site. It is sharp, light, native, and can be finished to the last detail.

Choose a camera that turns when all three are true: the reader has a reason to turn it, choosing an object leads to a decision, and you can finish it to the level of a scale model. That level means one light with soft shadows, a white or neutral model with one accent, rounded details, people and vehicles for scale, pills with wires that follow the camera, a top view, a reset. Grey boxes on a dark plane are a draft.

Built with [Three.js](three.md) as a custom visual, with a native alternative, or as a separate web page when the reader should drive it like an application. Say which one it is: the best-known examples of this kind are web applications, not Power BI files.

## 7. Write the contract of each page

One line for each page, kept beside the code:

`question | object | what one mark is worth | what a choice moves | native visual on the page that gives the same figures`

- Every moving quantity is a published or computed figure. Decoration may move, but never looks like data.
- Print "schematic" or "approximate positions" on an image that is not a survey.
- Rest on the final state. Readers who ask for less motion see it at once.

## 8. Judge class, not only defects

The checkers find overlaps and cut text. They cannot see a poor drawing. Do this on captures at real size, in light and dark, with no choice, one choice, and the choice that leaves the least:

1. Put the new page beside the best earlier version, and beside a published example of the same idiom. Compare the finish, not only the idea: volume and light, the size of the marks, how full the page is, objects drawn by illustrators or by you. When the earlier one is better, go back to it and improve it.
2. Cover the logo. The trade must still be clear.
3. Ask a reviewer who has not seen the code: a fresh subagent, or the user. Give only the sheet of your captures above the gallery: `deliver.py` writes it as `review-sheet.png`, or run `python3 scripts/contact_sheet.py sheet.png captures --gallery`. Ask for each page: what does it say, what is weakest, which gallery page or common template does it resemble, and is it below the gallery. A resemblance is a defect to redraw. Ask also whether two pages show the same kind of hero in the same place: no check can tell a closer view, which this guide asks for, from a repeat. Write the answers in `review.md` beside `report.py`, ending with `Verdict: ship` or `Verdict: redraw`. You wrote the pages, so you are the worst judge of them: let the reviewer decide the verdict, and redraw until it says ship.
4. Cover the hero. The small cards must still belong to this report.
5. Look for one second, then away. Write what you remember. It must be the main figure or the main object.
6. Read each wire from its pill to its dot, and each unit.
7. Change each choice and read every sentence again. A year, a name or a total written in the code stays behind when the choice moves, and no checker sees it.
8. Look at the weakest area of the page and redraw it. Repeat until the weakest area is one you would show.

Done when you can name what is better than the earlier version, and nothing is worse.

## The guard

- `check_design.py` writes LOOK "static page" when no image of a fifth of the page or more moves with the data, and `deliver.py` then refuses the report. When the reader really cannot have motion, ask the user, then write the reason in `report.py`: `NATIVE_ONLY = "print only, A4"`.
- `check_preview.cjs` writes STILL HERO when no picture of a fifth of the page or more changes with any choice: a hero that never answers is decoration. A still ground under a hero that changes is right.
- `deliver.py` refuses a report without three sketches in `concepts/`, and stops before the film until `review.md` is newer than every source file and ends with `Verdict: ship`.

The scripts count motion and check that a review took place. They cannot see beauty: the reviewer, and the gallery beside your pages, are what hold the level. `--draft` skips the sketches and the review, for a draft that no client sees.
