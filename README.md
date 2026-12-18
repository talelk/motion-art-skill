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

### Check the functions in DAX query view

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
