# Power BI lab

- `powerbi-motion/` the skill. `powerbi-motion.zip` is the original import, kept for reference.
- `sample/` synthetic operations report. `python3 sample/build.py` regenerates `sample/OpsSample`, overwriting edits made there.
- `tests/` `python3 -m unittest discover -s tests`. Cards are run by a small DAX simulator, not the Power BI engine.
- `evol.md` the original roadmap.

## Check in Power BI Desktop (June 2026 or later)

Copy `sample/OpsSample` to a short local Windows path, open `OpsSample.pbip` and select Refresh.

1. No error on open, and five cards, a line chart and a table appear.
2. With no filter the cards read 81.2%, 86,601, 83.7% (Watch), 846 and 2,550,000.
3. Select CMN-CDG. Cards read 80.2%, 25,998, 74.4% (Action needed), 415 and 1,073,000. The cost bar passes its tick.
4. Narrow the dates to one day. The sparkline becomes a single dot.
5. Note whether cards animate, then export to PDF and PowerPoint and check the bars are at their final length.
