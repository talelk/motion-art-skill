# Power BI lab

- `powerbi-motion/` the skill. It works alone: the report generator, the browser preview, the DAX simulator and the shared page parts are in `assets/desk/`, a report to start from in `assets/starter/`. Start a company report with `python3 powerbi-motion/scripts/new_report.py folder ReportName` and read `references/company.md`. `powerbi-motion.zip` is the original import, kept for reference.
- `sample/` synthetic three-page report in light and dark editions. `python3 sample/build.py` regenerates both, overwriting edits made there.
- `visuals/` builds the 3D custom visuals: `npm install`, then `npm run build`. `node harness.cjs [visual ...] [--out folder]` is the bench: it runs every type of every packaged visual in Chrome with a mock host, and writes a capture of each to `build/bench`. It needs a graphics card. The Power BI tool also creates a test certificate in `~/pbiviz-certs`.
- `tests/` `python3 -m unittest discover -s tests`. Cards are run by a small DAX simulator, not the Power BI engine. `test_toolkit.py` copies the skill to an empty folder, builds a report there and breaks it to prove each check.
- `sample/FlightDeck` report with the cinematic custom visual embedded. Build: `cd visuals && node build.cjs flightdeck cabin`, then `python3 sample/build.py --deck`.
- `sample/nouvelair/` a concept report for the airline Nouvelair: `data.py` (invented figures on 24 published routes), `tokens.json`, `pages.py` and `report.py`, which writes `sample/NouvelairDesk`. The logo belongs to Nouvelair. Figures are sample data and the seat row numbers are an assumption. Preview: `python3 demo/desk/build.py build/nouvelair.html nouvelair`. On a machine without Segoe UI, put a folder with the Selawik fonts before the word `nouvelair`.
- `sample/warda/` a concept report in French for the pasta brand Warda (Rose Blanche Group), without any custom visual. Same four files, plus `map.json` and `logo.json`. It writes `sample/WardaDesk`. The logo belongs to the brand. Only the four figures under "Warda en vrai" are published by the brand, the rest is invented. The outlines of the governorates come from geoBoundaries and OpenStreetMap contributors, Open Database License 1.0, simplified. Preview: `python3 demo/desk/build.py build/warda.html warda`.
- `sample/smart/` an unofficial report in French on the IT wholesaler SMART Tunisie, without any custom visual. It writes `sample/SmartDesk`. Every figure is published: quarterly notices of the CMF (2022 to mid 2026), audited individual accounts 2023 to 2025 and the 2021 prospectus. `data.py` names the document of each quarter and marks the ones computed by difference. Only the scenario on the Trésorerie page is an assumption. The logo belongs to the company. Preview: `python3 demo/desk/build.py build/smart.html smart`.
- `sample/mg/` an unofficial report in French on the Tunisian supermarkets Magasin Général, without any custom visual. It writes `sample/MagasinGeneral`. Every figure is published by the listed company, individual accounts only: CMF notices (2021 to September 2026), audited accounts 2022 to 2024, balance sheet and net result 2025 from the general meeting. The fourth quarter of 2025 and the last line of the 2025 receipt are computed by difference. Only the supplier scenario on the Dettes page is an assumption. The logo is traced from mg.tn and belongs to the company. Preview: `python3 demo/desk/build.py build/mg.html mg`.
- `sample/bt/` a concept report in French for Banque de Tunisie, without any custom visual. Figures are published: annual report 2025 (accounts 2021 to 2025) and the branch map of bt.com.tn, with five governorates corrected. Only the simulator computes new ones, and its page states the formula. The logo belongs to the bank. It writes `sample/BanqueTunisie`. Preview: `python3 demo/desk/build.py build/banque-tunisie.html bt`.
- `sample/taqa/` a concept report in French for TAQA Morocco, without any custom visual. Figures are published: consolidated accounts 2022 to 2025, results presentations up to 30 June 2026, the 2030 programme and its project status. The outline of Morocco follows the map in the company's own presentation, project positions are indicative. Days of outage and the share of maximum output are computed, and the page states both formulas. The logo belongs to TAQA Morocco. It writes `sample/TaqaMorocco`. Preview: `python3 demo/desk/build.py build/taqa-morocco.html taqa`.
- `sample/cockpit/` the same published figures of TAQA Morocco as a living application, in one drawn language: one floor of a block is always a printed quantity, solid when it exists, orange under works, wireframe when planned. The site in four quarters, a power line of projects, the six units with their days of outage on the roofs, the money of the year crossing a gate. Light and dark, a filter drawer, no custom visual. The measures are shared with `sample/taqa`, in `sample/taqa/figures.py`. It writes `sample/TaqaCockpit`.
- `sample/keyrus/` an unofficial report in French on Keyrus, from its published accounts up to 30 June 2026 and its deals up to 9 November 2026. One cloud of 170,200 points, one per thousand euros of half-year revenue, takes the shape of a brain, a stream, a globe and a signal. The custom visual is in `sample/keyrus/visual` and receives one text measure computed in the model. Build: `cd visuals && node build.cjs keyrus`, then `python3 sample/keyrus/report.py`, which writes `sample/KeyrusDesk`. Calculated figures are marked. Placing EPM inside Grands Comptes is our assumption. The logo belongs to Keyrus. Preview: `python3 demo/desk/build.py build/keyrus.html keyrus`. The preview shares one scene between pages. In Power BI each page has its own copy, which receives the text of the page before and starts from that form.
- `sample/bnet/` an unofficial report in Arabic, right to left, on BNET and fibre in Bahrain, without any custom visual. It writes `sample/BnetFibre`. Subscriptions, traffic and speeds are published by the regulator (TRA): they are retail lines of the operators, not customers of BNET. The installation figures come from a BNET press release read only through search excerpts, and its year is not confirmed, so check them before publishing. Monthly use per line and extra visits are calculated. There is no logo and the colours are ours, because bnet.bh refuses automated reading: change them in `tokens.json`. Pages are stored in reverse so that the first tab stands on the right. Preview: `python3 demo/desk/build.py build/bnet.html bnet`.
- Version 2 of ten reports, without any custom visual. Each reuses the figures of its first version, which stays as it was, and has one visual language of its own. Sources, assumptions and logo notes are those of the first version. Folder, report, idea:
  - `sample/bt2/` `BanqueTunisieV2`: an engraved banknote, under a UV lamp in dark.
  - `sample/smart2/` `SmartDeskV2`: the exploded view of a technical manual, a blueprint in dark.
  - `sample/mg2/` `MagasinGeneralV2`: a shop in cut paper.
  - `sample/warda2/` `WardaDeskV2`: a culinary poster, where the pasta is the chart.
  - `sample/bnet2/` `BnetFibreV2`: light inside glass, in Arabic.
  - `sample/keyrus2/` `KeyrusDeskV2`: an old star atlas, one star for one million euros. `terres.json` holds the Natural Earth coastline.
  - `sample/nouvelair2/` `NouvelairDeskV2`: one aircraft in a travel poster.
  - `sample/connections2/` `ConnectionsDeskV2`: a printed airport chart, where distance is time.
  - `sample/ops2/` `OpsSampleV2`: a split-flap departure board.
  - `sample/flightdeck2/` `FlightDeckV2`: the cockpit at night, seen from the captain's seat.

  `python3 sample/bt2/report.py` writes a report, `python3 demo/desk/build.py build/v2/BanqueTunisieV2.html bt2` its preview. `edition.json` in the folder names the report, its title and its language, so `demo/desk/build.py` needs no change for a new one. `demo/desk/bt2.json` holds the steps of its film.
- `demo/film/` directs the film: `python3 demo/film/build.py build/flightdeck-film.html film`, then record it with `make_video.cjs`.
- `demo/` interactive browser preview. `python3 demo/build.py` rebuilds it. Record it with `PLAYWRIGHT_FROM=visuals node powerbi-motion/scripts/make_video.cjs demo/index.html new.mp4`.
- `./package.sh` writes every deliverable to `build/`.
- `python3 powerbi-motion/scripts/check.py build/Name.zip` runs every offline check on one archive. `deliver.py` in the same folder builds, checks and records a report started with `new_report.py`.
- `evol.md` the original roadmap.

## Check in Power BI Desktop (June 2026 or later)

Extract `build/OpsSample.zip` to a short local Windows path, open `OpsSample.pbip` and select Refresh.

First look at one accented word in a table, such as Métier: a code like `\u00e9` means the project was built before 18 December 2026 and must be rebuilt.

1. **Operations.** With no filter the cards read 81.2%, 86,601, 83.7% (Watch), 846 and 2,550,000. Select CMN-CDG: 80.2%, 25,998, 74.4% (Action needed), 415 and 1,073,000. Narrow the dates to one day: the sparkline becomes a single dot.
2. **Hold decision.** Pick JFK 17:45.

   | Hold | Protected | Missed | Delayed | Cost (MAD) | Above best |
   | --- | --- | --- | --- | --- | --- |
   | 0 | 0.0% | 38 | 0 | 159,600 | 102,200 |
   | 10 | 36.8% | 24 | 266 | 115,120 | 57,720 |
   | 25 | 89.5% | 4 | 506 | 57,400 | 0 |
   | 40 | 100.0% | 0 | 506 | 69,280 | 11,880 |

   The cost chart must keep all nine holds visible. The table title changes with the hold.
3. **Cabin.** The map shows 302 separate seats, nose on the left. Cards read 77.7%, 45,502,202, 6,465, 77.7% and 20. Click a seat: cards and table follow. If the map is blank, open Format > Map settings > View map type key and compare the keys with `1A`.
4. Note whether cards animate, then export to PDF and PowerPoint and check the bars are at their final length.
5. Open `OpsSampleDark.pbip` and check that slicers, tables and axes stay readable.
6. **3D visuals.** In Operations use Import a visual from a file. For `motionSites3D.pbiviz` bind Route[Route] and [Passengers]. For `motionAircraft3D.pbiviz` add a measure `Viewer = "787-9|AT200|RAM-01"` and bind it. Your tenant must allow uncertified visuals.

7. **Nouvelair concept.** Extract `build/NouvelairDesk.zip` and refresh. Overview: 86%, Paris, 990 flights, and the aircraft must show the blue sky and the sun behind it, not a white box. Network with Djerba: Marseille, 77%. Rotations: 45 minutes makes 15 of 28 flights late, 90 minutes makes 26. Cabin with Middle: 65%, TND 87,997 under target. The waves should drift without stopping.
8. **Warda concept.** Extract `build/WardaDesk.zip` and refresh. No custom visual should be asked for. Ventes: 137 097 tonnes and 42 %, with Export 56 939. Gamme with Pâtes à soupe: Mhammas, +3,7 %. Régions: Tataouine, 5 governorates under 70 %, with Intégrales 14. Ramadan: 0 gives 2 400 t missing, 10 gives 80 t and is the cheapest. Check that the tables and axes show French dates and numbers.
9. **Banque de Tunisie concept.** Extract `build/BanqueTunisie.zip` and refresh. No custom visual should be asked for. Synthèse: 2025 gives 531,7 and 190,3 (36 of 100), 2021 gives 377,6 and 161,4 (43 of 100). Réseau: 127 points, 43 % in Grand Tunis; Nord-Ouest gives 10. Croissance: deposits +50 %, loans +34 %, payments +76 %. Simulateur: -5 and 6 give 174,8 MDT and 36,0 %.
10. **TAQA Morocco concept.** Extract `build/TaqaMorocco.zip` and refresh. No custom visual should be asked for. Récit: the film plays five chapters in 30 seconds and rests on 66 points to add, one under construction; chapter 4 starts from the places of chapter 3. Click a column of the chart: its points stay lit. Centrale: target 95 % from 92,1 % in 2025 gives +456 GWh. Résultats: 2022 to 2025 gives -470 MDH, energy first with -322; 2024 to 2025 gives -190. Transformation: step 4 gives 8,6 GW and 23 % coal. Projets: 13 projects and 143,1 Md DH.
10. **SMART Tunisie report.** Extract `build/SmartDesk.zip` and refresh. No custom visual should be asked for. The logo is a PNG inside an SVG: if the side bar shows none, Desktop refuses nested pictures. Ventes: 444,5 and 12,5 %, with 2026 222,3 and 15,3 %. Marge: 4,73 for 2025, 3,95 for 2024. Gamme with 2018: phones 7,7 %. Trésorerie: 0 gives day 204, 20 frees 27,2 million.
11. **Magasin Général report.** Extract `build/MagasinGeneral.zip` and refresh. No custom visual should be asked for. Ventes: 1 161,1 and 11,5 %, with 2026 945,3 and 8,8 %. Ticket: 2024 loses 0,36, 2023 loses 3,45 with three red bars, 2025 keeps 0,45. Magasins: 104 stores and 30 587 dinars a day. Dettes: the beam must tilt to the right for 2025 and slightly to the left for 2022; 20 days give 58,6 and 7,2 million.
12. **Keyrus report.** Extract `build/KeyrusDesk.zip` and refresh. The tenant must allow uncertified visuals; without it the left column, cards, tables and charts still show the main figures, but not the steps between operating and net result. Intelligence: 170,2, Pilotage EPM 19,1. Transformation: Ce qui sort −9,0, Ce qui entre +8,8. Monde: Amérique du Nord −17,7 % and the globe turns. Changing page must turn the form of the page before into the new one. Résultat: Publié 0,4, Hors plus-value −5,2. Check that the scene stays smooth on a laptop without a graphics card.
13. **BNET fibre report.** Extract `build/BnetFibre.zip` and refresh. No custom visual should be asked for. The report must open on المشتركون, the tab on the right. Check that Arabic letters join, in pictures, tables and buttons. المشتركون: 70 houses of 100, with 2024 Q2 68. الاستخدام: 405 petabytes, 40% above 2024 Q2, 723 GB a line. السرعات: 86% for 2024, 3% for 2018. التركيب: 98.2% gives 489 extra visits, 95% gives 1,358. Data bars must grow from the right. A click on a table row or a bar must leave the headline as it was.
14. **TAQA application edition.** Extract `build/TaqaCockpit.zip` and refresh. Vue d'ensemble: 2025 gives 10 638, 3 199, 981 and 14 487. Choose "2. Gaz": its quarter rises and lights up, the three others go pale, the title reads "78 % du gaz a reçu des offres" and the left panel 1,8 GW. Click it again: the whole site comes back. Sombre must darken the background, the cards and the tables. Projets: open the button top right, choose Gaz, close: two projects stay bright on the line, the list has two rows and the button says Gaz. Centrale: S1 2026 puts the 25 days column on unit 3, and 2022 says that no outage is published. Finances: 2023 to 2024 reads "l'exploitation perd 75 MDH", and the same year twice asks for two different years. The hidden page Recette must show every line as right.

### Check the functions in DAX query view
15. **Version 2 reports.** Extract `build/<Name>V2.zip` and refresh. No custom visual should be asked for. Show the hidden acceptance page (Recette or Acceptance): every line must be right. Then check what the preview cannot show: drawings move, letters fit, and a choice made on one page holds on the next. FlightDeckV2 with JFK 17:45 and 25: 34 of 38 board, 57,400 MAD, next flight 10 min late.

Run this against the open sample. Every row should return TRUE. It proves the functions compile and that blanks stay blank, which no slicer choice in the sample can show.

```dax
EVALUATE
UNION (
    ROW ( "Check", "Progress", "OK", CONTAINSSTRING ( KR.Progress ( "x", 0.5, "bar", "", [UI Theme] ), "width='116.00'" ) ),
    ROW ( "Check", "Progress blank", "OK", CONTAINSSTRING ( KR.Progress ( "x", BLANK (), "bar", "", [UI Theme] ), "—" ) ),
    ROW ( "Check", "Variance", "OK", CONTAINSSTRING ( KR.KpiVariance ( "x", 110, 100, "#,0", TRUE (), "", [UI Theme] ), "▲ +10.0" ) ),
    ROW ( "Check", "Status blank", "OK", CONTAINSSTRING ( KR.Status ( "x", BLANK (), 5, 10, "0.0", "A|B|C|No data", "", [UI Theme] ), "No data" ) ),
    ROW ( "Check", "Target tick", "OK", CONTAINSSTRING ( KR.TargetBar ( "x", 80, 100, "#,0", FALSE (), "", [UI Theme] ), "height='22'" ) ),
    ROW ( "Check", "Target blank", "OK", NOT CONTAINSSTRING ( KR.TargetBar ( "x", 80, BLANK (), "#,0", FALSE (), "", [UI Theme] ), "height='22'" ) ),
    ROW ( "Check", "Sparkline", "OK", CONTAINSSTRING ( [Card missed connections], "<polyline" ) )
)
```
