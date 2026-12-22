# Concept: one idea, one graphic language

Read this before any layout. The aim is class: a reader recognises the trade with the logo hidden, and the whole report looks made by one hand. This guide asks questions. It gives no layout, no style and no list of objects, because a report built from a recipe looks like the last one.

## Contents

- 1. Read the trade
- 2. Find the idea
- 3. Choose the language and push it
- 4. Finish style frames before building
- 5. Compose from the idea
- Objects and pictures
- What the skill gives, what you draw
- 6. Choice, motion and time
- When 3D earns its place
- 7. Write the contract of each page
- 8. Judge class, not only defects
- The guard

## 1. Read the trade

Write these from the company's own documents. They are the raw material of every image.

| List | Question |
| --- | --- |
| Decisions | Who opens the report, what do they decide, how often? |
| Objects | What does the trade build, sell, carry, repair? |
| Flows | What goes in, changes, comes out? |
| Places | Where does it happen, at what scale? |
| Rhythm | What comes back, what moves forward, what stops? |
| Its own style | How does the company look and speak today: pictures, shapes, colours, type, tone? Save captures of its site and campaigns, and look at them |
| **Its own charts and papers** | What does an expert of this trade already read? The time and distance graph of a railway, the pressure curve of an espresso, the heat log of a steelworks, a policy, a claim form, a score, a pattern |

Start with the last row: it often gives the strongest idea, and no template has it.

Done when each page has one decision, and something of the trade that can carry its figures.

## 2. Find the idea

One line: *the … is the chart, because …* Then make it earn its place:

1. **Swap.** The logo of a company from another trade makes it wrong.
2. **Carry.** Remove the image and the main figure is lost with it.
3. **Extend.** The same idea draws the small parts and the second page.
4. **State.** You can say what it does when the reader chooses something.
5. **Belong.** Put it beside the company's own site, campaigns and annual report: it could come from the same house. A local or folk motif that the company never uses is a costume, even when it is well drawn.

Write at least three ideas that carry the figure in **different ways**. A quantity can be a length, an area, a cut, a density, an overprint, a thickness, a trajectory, a level, a wear, a light, a position in time, or a count of things.

A count of things (one door, one sack, one coin per million) is the first idea that comes and the one that most often ends as a grid of pictograms. Use it for at most one of the three, and only when people of the trade really count those things: seats, beds, trains.

Published examples, to learn the reasoning and never the look:

- Vinyl plant: the plan is printed in yellow, the production in pink. Where the two inks overlap, the run went as planned.
- Opticians: 132 lines cross the day and crowd where the shops are busy.
- Coffee bar: the steam of the machine becomes the pressure curve of the shot.
- Railway: the train leaves its own line on the time and distance graph.

## 3. Choose the language and push it

One idea, one style, pushed as far as it goes. A language is a set of decisions, written in a few lines before drawing:

- **How marks are made**: ink and overprint, engraving, line only, cut paper, flat shapes, photograph, blueprint, light on black, type alone…
- **Ground and colours**: few, each with one meaning.
- **Typefaces**: one for display, one for text, one for figures and codes when it helps. Type gives half of the identity.
- **How a bar, a line, a table row and a button look in this language.** If they would suit any report, the language stops at the hero.
- **What this language refuses.**

Any style is open: risograph, op art, newsprint, Swiss, Bauhaus, broadcast, blueprint, fashion editorial, pixel, paper cut, glass, isometric, photograph, or one that comes from the trade itself. ChartCraft publishes [50 concepts in 39 styles](https://chartcraft.io/concepts), each with its idea, colours and fonts: open several **as images** before choosing, and note why each one works. Take neither their artwork nor their composition.

Choose the style because of the idea. Then ask what the last reports of the same author looked like, and go elsewhere.

Fonts: write them in `fonts` of `tokens.json` (`display`, `text`, `data`), each as a CSS list with a fallback. A picture can load no web font, so name fonts that Windows has: Georgia, Palatino Linotype, Cambria, Constantia, Bahnschrift, Franklin Gothic Medium, Impact, Trebuchet MS, Candara, Corbel, Consolas, Courier New, Segoe UI. A rare display face can be drawn as paths: a few fixed words, or the ten digits and the comma, defined once and placed by DAX with the advance of each digit, so a live figure keeps its face on every computer. A preview on Linux shows the fallback: say so, and check the type on Windows.

## 4. Finish style frames before building

An idea cannot be judged from a rough sketch. Before any DAX, page code or data table:

1. Draw three style frames, 1440 px wide, each a different idea **and** a different language. A frame shows the hero with real figures, the real typefaces, material and light, and one small part in the same language. Write it as plain SVG or HTML, or compose it from pictures, then render it with `scripts/render_backdrop.cjs`. Save the PNG in `concepts/`.
2. Look at each at full size. Redraw or drop one that you would not show.
3. **Show the frames to the user and let them choose.** Their eye decides, not yours and not a reviewer's. When they asked you to go ahead alone, choose, and show the two others in the handover.
4. When all three are refused, ask what fails (the idea, the style, the drawing or the composition) and draw new ones. Do not decorate a refused idea.

Done when one frame is accepted. It is the reference for every page that follows.

## 5. Compose from the idea

No layout is expected and none is forbidden. A strict grid of cards can be superb when its language is strong; an illustrated place that fills the page can be poor. The composition follows from what the idea needs: a full-page image, a wide chart, columns of a newspaper, a poster, a grid, a diagonal, a long strip.

Ask of the finished page:

- What does the eye meet first, second, third? The first must be the answer or the object that carries it.
- Would this composition exist without this idea? Mark at the top left, tabs in a pill, large figure on the left, picture on the right, two cards at the bottom: that is the habit of this skill, not a decision. Keep a part of it only for a reason.
- Is the density right for the reader? A control room wants forty figures, a board wants five.
- Does each figure have what it is compared with?
- Do labels tie to the right part, without crossing or covering?

## Objects and pictures

An object must stand for a figure or a category of the page, and say which. One that only fills the scene reads as noise, however well drawn.

Choose the source that the language asks for: a cut-out photograph, an engraving, a technical drawing, an illustrated set, an icon, a shape. Do not mix sources: glossy 3D emoji on an engraved page, or clip art in a photograph, breaks the language at once.

- Look for existing artwork before drawing an object by hand: the [catalog](../assets/design/catalog.json), then the web, museums and public archives, photographs with a free licence. Generated imagery is possible when the user has a tool for it and agrees: no text, logo or figure in it.
- Open the licence of the set itself. CC0, MIT, ISC and OFL need no more than the notice. CC BY needs the credit on the page. Keep the original files, the licence and a short README in `art/`, and credit them in `SOURCES`.
- `system.picture(file, ink)` reads an SVG file and gives `currentColor` a role.
- Geometry that comes from data (curves, bands, cuts, patterns, guilloches) is drawn by code, and this is where code is better than an illustrator. When no good artwork exists for an object, choose an idea that needs geometry instead of a poor drawing.

## What the skill gives, what you draw

| Layer | Holds | Rule |
| --- | --- | --- |
| Engine | `generator.py`, `rules.py`, `native.py`, `frame.py`, the preview and the checks | Shared and strict: it keeps the project opening and the figures true |
| Grammar | `system.py`, `story.py`, `kit.py` | Tools for entrances, travel, formats and tables. Their default look (colours, corners, dark trays, fonts) is a placeholder: replace all of it |
| Scene | Ground, hero, small parts, buttons, composition | Drawn for each report from its idea |

The starter proves that the engine works. Its pictures are marked `data-starter`, and `deliver.py` refuses a client report that still holds one.

## 6. Choice, motion and time

- A choice changes the page: the part lights up, the rest goes quiet, figures and conclusion follow. Choose the interaction that the trade would recognise, then stop.
- Motion comes from the idea: ink that prints, a line that is traced, a cut that opens, a level that rises. A fade and a rise are the same on every report. Each motion has a job: build the image in reading order, answer a choice, or give one or two signs of life.
- Every moving quantity is a published or computed figure. Rest on the final state.
- Say what is done, planned, forecast and now, in the marks of your language, and keep each sign on every page. Solid then dashed or hollow is the common reading.
- Write "live" only on live data. A scenario shows its cost beside its gain.
- End with a sentence that concludes, computed from the data.

### In Power BI

- A picture visual is not clickable part by part. Put the choice in a native slicer, table or button, shaped and coloured like the page: `frame.slicer` takes `colors`, and `kit.tabs_look` the colours of the tabs.
- A picture holds 32,767 characters. Split what no choice changes (a rendered JPEG through `app.photo`, or a still SVG) from what the data redraws. Aim for 28,000.
- A choice loads a new picture, so draw the previous state first when a part must travel.
- Continuous movement between states needs a small custom visual, see [Studio](studio.md#a-custom-visual-for-one-report), with the same figures in a native visual beside it.

## When 3D earns its place

Choose a camera that turns when all three are true: the reader has a reason to turn it, choosing an object leads to a decision, and you can finish it to the level of a scale model: soft shadows, one light, rounded details, labels that follow the camera, a reset. Grey boxes on a dark plane are a draft. Otherwise a fixed view is sharper, lighter and native.

Built with [Three.js](three.md) as a custom visual, with a native alternative, or as a separate web page. Say which one it is.

## 7. Write the contract of each page

One line for each page, kept beside the code:

`question | what carries the figure | what one unit of it is worth | what a choice moves | native visual that gives the same figures`

Print "schematic" or "approximate positions" on an image that is not a survey.

## 8. Judge class, not only defects

The checkers find overlaps and cut text. They cannot see a poor drawing. Work on captures at full size, one page at a time, never on a contact sheet alone.

1. Put the page beside the accepted style frame. What was lost on the way?
2. Cover the logo, then the hero. The trade, then the language, must still be there.
3. Look for one second, then away. Write what you remember.
4. Change each choice and read every sentence, unit and label again. Look at a few moments of the entrance too: `report.py film`, then `make_video.cjs --still`.
5. Redraw the weakest area, until the weakest area is one you would show.
6. Ask a fresh reviewer who has not seen the code. Give the full-size captures of every page and the first pages of the top three of the [gallery](gallery.md) at full size, mixed, without saying which are new. Ask to rank them by finish and to say what is weakest in each, and which common template each one resembles. Add the pages of `assets/refused/`: a reviewer who ranks those beside the top three does not see what the user sees, so its verdict does not count.
7. Write the answers in `review.md` beside `report.py`, ending with `Verdict: ship` or `Verdict: redraw`.

**The user has the last word.** A reviewer finds weak areas and cannot approve taste. When the user says a page is ugly, no verdict stands against it: ask what fails, go back to section 4, and do not turn the refusal into a new rule that describes the next picture.

## The guard

`deliver.py` stops a client report without three rendered style frames in `concepts/`, with a page where nothing large moves with the data (or say why in `report.py`: `NATIVE_ONLY = "print only, A4"`), with a picture of the starter left, or without a `review.md` newer than the sources that ends with `Verdict: ship`. `--draft` skips the frames, the starter and the review. It cannot see beauty: that is section 4 and the user.
