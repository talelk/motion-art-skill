# KR SVG functions

[functions.tmdl](../assets/dax/functions.tmdl) holds 22 card functions, three sentence functions and seven internal helpers (`KR.Svg.*`). Each card returns a 264 x 136 SVG image URI.

## Install

- The model needs compatibility level 1702 or higher. Raising the level cannot be undone, so work on a copy. `check_pbip.py` rejects functions in a lower-level model.
- PBIP: copy the file to `<Model>.SemanticModel/definition/functions.tmdl`, or append to the one already there.
- Open report: run the generated `KR-functions.tmdl` in TMDL view. `design.cjs` and the design lab both produce it.
- Functions cannot be combined with model translations. Check this before using them in a multilingual model. Pass already localized labels instead.

## Call

Set `dataCategory: ImageUrl` on every calling measure. The category belongs to the measure, not the function. Bind it with [card.visual.json](../assets/card.visual.json) at a 264:136 ratio.

| Function | Arguments after the label | Notes |
| --- | --- | --- |
| KR.Progress | fraction, "ring" or "bar", note, theme | The mark clamps to 0-100%, the number does not |
| KR.KpiVariance | actual, reference, format, higher is better, note, theme | Shows a dash when the reference is blank or zero |
| KR.Status | actual, warn at, bad at, format, words, note, theme | Words: "good\|warning\|bad\|no data". Warn below bad means high is bad |
| KR.Sparkline | headline, axis column, point, format, note, theme | Numeric or date axis. Scaled min to max, so say so in the note |
| KR.TargetBar | actual, target, format, higher is better, note, theme | Zero baseline, nonnegative values |
| KR.AreaSpark, KR.ColumnSpark | headline, axis column, point, format, note, theme | Zero baseline, nonnegative values |
| KR.WinLoss | axis column, point, goal, note, theme | Headline counts the wins |
| KR.Bullet | actual, target, low, high, format, note, theme | Two qualitative bands |
| KR.RadialGauge, KR.SegmentMeter, KR.Pictogram | fraction, note, theme | The last two round to tenths |
| KR.Rating | score, out of, note, theme | At most ten dots |
| KR.BeforeAfter | before, after, higher is better, format, note, theme | Zero baseline |
| KR.RangeMarker | actual, low, high, format, note, theme | |
| KR.Split | first, second, note, theme | Headline is the first share |
| KR.Countdown | left, total, note, theme | |
| KR.Rank | rank, out of, note, theme | 1 is first |
| KR.Bridge | opening, gains, losses, format, note, theme | Losses as a positive number. Computes closing |
| KR.BudgetBurn | spent, budget, elapsed fraction, note, theme | Tick marks time elapsed |
| KR.Aging | current, 31-60, 61-90, over 90, note, theme | Headline is the share over 90 |
| KR.Runway | cash, monthly burn, goal in months, note, theme | |
| KR.Insight.Change | (name) actual, reference, against, locale | Sentence, not a card |
| KR.Insight.TopDriver | (name) axis column, point, locale | Sentence, not a card |
| KR.Insight.Gap | (name) actual, target, higher is better, format, locale | Sentence, not a card |

The sentences follow fixed rules. Do not present them as AI-generated analysis.

The theme is one text value: `card|ink|muted|line|accent|good|warning|bad|radius|duration ms|font|locale|direction`. `design.cjs` writes it as [UI Theme]. Duration 0 gives static cards. Direction `rtl` right-aligns text and mirrors marks, except the sparkline, where time still runs left to right. `design.cjs` sets it from an Arabic, Hebrew, Persian or Urdu `locale` in the tokens.

Numeric inputs are typed `SCALAR VARIANT`, not `DOUBLE`, so that a blank is not cast to 0. Pass numbers, not formatted text.

## Limits

Labels do not wrap. Keep them near 28 characters and notes near 38. Use a short number format for values above about 11 characters, or 9 in a ring card. Keep the same figures in a table, since an image cannot be filtered or read cell by cell.
