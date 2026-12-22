# Power BI Motion: user guide

A skill for a coding agent. You describe a report, the agent builds an editable Power BI project with animated pictures written in DAX, checks it, and hands over the files.

This guide is for people. The agent reads [SKILL.md](SKILL.md), which sends it to the right file in `references/`.

- [What you get](#what-you-get)
- [Install](#install)
- [Ask for a report](#ask-for-a-report)
- [Build one by hand](#build-one-by-hand)
- [Open it in Power BI](#open-it-in-power-bi)
- [How it works](#how-it-works)
- [When something stops](#when-something-stops)
- [Change the skill](#change-the-skill)
- [Limits](#limits)

## What you get

For a report on a company, three files:

| File | Use |
| --- | --- |
| `Name.zip` | The Power BI project (PBIP). Every page, measure and table can be edited |
| `Name.html` | A preview that opens in a browser, with working filters. Good for a first review |
| `Name.mp4` | A guided tour of the report |

The project also holds `SOURCES.md`, which says where each table comes from and which figure was kept when two documents disagree.

The skill can also make one animated card, a brand theme, a floor plan, a what-if scenario or a 3D visual, and it can diagnose a project that Power BI refuses to open.

## Install

Copy the `powerbi-motion` folder to `~/.claude/skills/powerbi-motion` for Claude Code, without the compiled Python files:

```sh
rsync -a --delete --exclude __pycache__ --exclude evals/results powerbi-motion/ ~/.claude/skills/powerbi-motion/
```

Another agent that reads `SKILL.md` files needs it in its own skills folder. `python3 powerbi-motion/scripts/doctor.py` says which programs below are missing and what each one stops.

| Program | Needed for |
| --- | --- |
| Python 3.12 or later | Everything |
| Node.js, Chrome, `playwright-core` | Looking at every state of the preview, and the video |
| ffmpeg | The video |
| Pillow | Photographs, and colours taken from an image |
| Power BI Desktop, on Windows | Opening the result |

Set `PLAYWRIGHT_FROM` to a folder whose `node_modules` holds `playwright-core`:

```sh
mkdir ~/playwright && cd ~/playwright && npm install playwright-core
export PLAYWRIGHT_FROM=~/playwright
```

Without Segoe UI, as on Linux, download [Selawik](https://github.com/microsoft/Selawik), Microsoft's open font with the same widths. Put `selawk.ttf`, `selawksb.ttf` and `selawkb.ttf` in one folder and give it to the commands below.

## Ask for a report

Name the subject, the reader and the decision. In Claude Code:

```text
/powerbi-motion Create a report in French on the 2030 plan of <company>.
It is for the management committee, who must decide <decision>.
Figures: <site, annual report or file>.
```

Useful to say at the start:

- **Figures.** Published, your own file, or invented for a demo. The report labels invented and computed figures.
- **Language**, and whether a custom visual is allowed. Some organisations block them. Most reports need none.
- **What you dislike.** "Less text", "no 3D" or "more like the first version" is enough to redirect the work.

The agent looks for one idea taken from the trade, where an object of that trade becomes the chart. In the Royal Air Maroc sample, one zellige piece is one aircraft.

At the end, expect the files, the steps to open them, one selection to try with its expected result, and what was not tested.

## Build one by hand

Run these from the folder that contains `powerbi-motion`.

```sh
python3 powerbi-motion/scripts/new_report.py my-report MyReport --title "My company, concept" --locale fr-FR
python3 my-report/report.py preview
```

Open `my-report/preview.html`. The example already works, with one page and sample figures. It only proves that the engine works: replace its layout, pictures, controls and fonts with those of your chosen style frame. `deliver.py` refuses a client report that still holds a picture of the starter. Rewrite `tests/` and `tour.json` too: they still test and show the sample sales. Its texts are in English whatever the locale, which sets numbers and dates: translate them in `pages.py`.

| File | What you change there |
| --- | --- |
| `data.py` | Tables, sources, totals to verify, known answers |
| `pages.py` | The pictures and the place of each visual |
| `report.py` | Business measures, report name |
| `tokens.json` | Colours, text sizes, corners, dark theme |
| `tour.json` | Steps of the video |
| `tests/` | Your own tests |

`MyReport/` is the generated Power BI project. Each build writes it again, so make lasting changes in the files above and not in that folder.

In `data.py`, these lists protect the figures:

| List | Effect |
| --- | --- |
| `SOURCES`, `TABLE_SOURCES` | The build stops when a table has no source |
| `TOTALS` | The build stops when the parts do not add up to the published total |
| `CHECKS` | Known answers, for the hidden acceptance page |
| `CONFLICTS` | Figures that disagree between documents, and the one kept |
| `NOTES` | One sentence per measure, shown in the Data pane of Power BI |

Try it: change `55.5` to `60.0` in `data.py` and build again. The build answers `Sales 2025: the parts give 121.5, the published total is 117`.

Then deliver:

```sh
python3 powerbi-motion/scripts/deliver.py my-report --no-film              # while the report still changes
python3 powerbi-motion/scripts/deliver.py my-report --fonts fonts-folder   # final, with the video
```

The files arrive in `my-report/delivery`, only when every step passed. Look at the pictures in `my-report/captures`: a check finds cut or overlapping text, but cannot say whether a page is good.

## Open it in Power BI

1. Extract the whole ZIP to a short local folder, such as `C:\reports`. Opening it inside the ZIP fails.
2. Open `Name.pbip` in Power BI Desktop, June 2026 or later.
3. Select Refresh. The figures are inside the project, so no connection is asked for.
4. If the report has `CHECKS`, open the hidden last page, "Acceptance" or "Recette". Every row must say OK. This is where the real engine confirms the answers.
5. Save as PBIX if you need a single file to share.

To use your own data, replace the `#table` source of a table in Power Query and keep the same column names and types.

## How it works

```text
data.py + pages.py + report.py + tokens.json
        |
        v
   generator.py  -- stops on a wrong total, a missing source, a DAX mistake
        |
        v
   Power BI project (PBIP) -----> ZIP -----> check.py
        |
        v
   preview.py + daxsim.py  -- computes the DAX without Power BI
        |
        v
   HTML preview --> check_preview.cjs (every state) --> make_video.cjs
```

- **Pictures are DAX measures** that return SVG. A choice in a slicer changes the result, so Power BI draws the picture again.
- **Clicks stay native.** Slicers, tables, charts and page tabs are normal Power BI visuals, so export and keyboard work as usual.
- **Colours come from one measure**, `[Desk style]`, filled from `tokens.json`. It also holds the light and dark themes.
- **The preview is a simulation.** `daxsim.py` covers the DAX used here and is not the Power BI engine. The acceptance page exists for that reason.

| Folder or file | Content |
| --- | --- |
| `SKILL.md` | Entry page for the agent: which guide for which request |
| `references/` | Guides for the agent: concept, company reports, design, delivery and the rest |
| `scripts/` | Commands. [All of them in one table](references/tools.md) |
| `assets/starter/` | The report that `new_report.py` copies |
| `assets/desk/` | Generator, preview, DAX simulator, rules and page parts |
| `assets/dax/` | [KR functions](references/functions.md): cards and sentences to use in any model |
| `assets/three/`, `assets/aircraft/`, `assets/cabin/`, `assets/flightdeck/`, `assets/stage/`, `assets/studio/` | Sources of custom visuals |
| `assets/deneb/`, `assets/plans/`, `assets/scenarios/`, `assets/actions/` | Templates: charts, floor plans, what-if, write-back |
| `assets/design/` | Design lab, example brands, catalogue of free resources |

## When something stops

Checks use three levels. **STOP**: Power BI would refuse it or show something false. **LOOK**: a person must judge. **HINT**: it works and could be better.

```sh
python3 powerbi-motion/scripts/check.py Name.zip --hints
```

| What you see | Cause and answer |
| --- | --- |
| `still a picture of the starter` | Draw the scene of your idea in `hero()`, in `pages.py` |
| `the parts give …, the published total is …` | A copied figure is wrong, or a line is missing. Read the document again before touching the total |
| `no entry in TABLE_SOURCES` | Name the source of the table, or write `sample`, `computed` or `layout` |
| `two visuals use the key` | Two visuals of one page got the same key in `pages.py`: Power BI would show only one |
| `holds measures and is not in TABLES` | The measures would be lost in Power BI. Add the table, even with one row |
| `longest picture … LOOK` | Power BI keeps at most 32,767 characters of a measure. Simplify outlines, or split the picture in two |
| `FAIL \| static pages` | No large picture moves. Give the page a living image, or write the reason in `report.py`: `NATIVE_ONLY = "print only, A4"` |
| `no Selawik font embedded` | Add the fonts folder. Without it, the check reports cut texts that Power BI shows whole |
| The preview checker or the video does not start | Check `PLAYWRIGHT_FROM`, and set `CHROME` to the browser file if Chrome is elsewhere |
| Power BI reports a missing `definition.pbir` | The ZIP was not fully extracted, or the path is too long. [Diagnosis](references/delivery.md) |
| Codes such as `\u00e9` instead of accents | The project was built with an old version. Build it again |
| `FAIL \| pictures of the starter` | The example page is a placeholder. Draw your own pages, or use `--draft` |
| `FAIL \| … style frames` | Finish three stills of 1200 px or more in `concepts/`, and choose one before building |
| A picture is empty in Power BI but not in the preview | Send a screenshot of the acceptance page: it shows which measure differs |
| A custom visual is blocked | The administrator must allow uncertified visuals |

## Change the skill

- **A new mistake to catch:** `assets/desk/rules.py`, once. The generator and the checks both read it.
- **A new KR function:** `assets/dax/functions.tmdl`, then its line in `references/functions.md`.
- **A new page part:** `assets/desk/kit.py`, only when three reports need it unchanged. The skill has three layers: the engine (strict, shared), the grammar of motion (shared, without a look) and the scene, drawn for each report. [Details](references/concept.md#what-the-skill-gives-what-you-draw).
- **A new guide:** `references/`, with a link from `SKILL.md`. Without the link the agent never finds it, and a test fails.

- **Behaviour of the agent:** `evals/` holds cases that check when Claude loads the skill and which guide it follows. Run `claude plugin eval powerbi-motion --runs 1 --model haiku`, then with `sonnet` and `opus`, and compare with the baseline without the skill. Add a case for each new row of the table in `SKILL.md`, and one prompt that must not load the skill.

The tests and sample reports are in the repository around the skill, not in this folder. From its root, run `python3 -m unittest discover -s tests`, then rebuild the samples and compare them with the saved ones. After a change, copy the folder again to your skills folder.

## Limits

- Nothing here opens Power BI Desktop. Only Desktop shows that a project opens, refreshes and plays its motion.
- The motion restarts when a choice redraws a picture. It cannot continue from the old picture to the new one.
- A PDF or PowerPoint export is still: check that the pictures are complete there.
- A picture cannot be read cell by cell or clicked. Keep its figures in a table beside it.
- Logos belong to their companies. Ask before you publish a report that shows one.
- Check the licence of each photograph, icon or model. `scripts/check_assets.py` keeps the record.
