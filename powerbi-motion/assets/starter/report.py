"""Build:    python3 report.py
Preview:  python3 report.py preview [font folder]        then look at every state with scripts/check_preview.cjs
Film:     python3 report.py film [font folder]           then record it with scripts/make_video.cjs
Deliver:  python3 <skill>/scripts/deliver.py <this folder>        all of it, checked and packaged
"""
import os
import sys
from pathlib import Path

if sys.version_info < (3, 12):  # noqa: UP036  says why, where Python would show a syntax error
    raise SystemExit("The powerbi-motion skill needs Python 3.12 or later")

HERE = Path(__file__).resolve().parent
NAME, TITLE, LOCALE = "StarterReport", "Company name, concept", "en-US"
own = os.environ.get("POWERBI_MOTION")  # deliver.py names its own folder, so one version builds and checks
skill = next((p for p in (*([Path(own)] if own else []), *(f / "powerbi-motion" for f in HERE.parents), Path.home() / ".claude/skills/powerbi-motion") if (p / "SKILL.md").exists()), None)
if not skill:
    raise SystemExit("Install the powerbi-motion skill, or copy its folder beside this one")
sys.path[:0] = [str(HERE), str(skill / "assets/desk")]
import kit  # noqa: E402

kit.dress(HERE, LOCALE)  # before pages, which read the colours
import data  # noqa: E402
import generator  # noqa: E402
import pages  # noqa: E402

MEASURES = {
    "Sales": {
        "Sales": ("SUM ( Sales[Amount] )", "0.0"), "Sales bar": ("[Sales]", "0.0"),
        "Sales before": ("VAR __y = [Chosen year] RETURN CALCULATE ( [Sales], ALL ( Years ), Years[Year] = __y - 1 )", "0.0"),
        "Growth": ("DIVIDE ( [Sales] - [Sales before], [Sales before] )", "+0.0%;-0.0%;0.0%")},
    "Years": {"Chosen year": ("SELECTEDVALUE ( Years[Year], 2025 )", "0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(), None)},
}
MODEL = generator.Model(data.TABLES, MEASURES, data.RELATIONSHIPS, data.VISIBLE, data.SOURCES, data.TABLE_SOURCES, data.TOTALS, data.CONFLICTS, data.NOTES, data.CHECKS)


def main(task="build", fonts=None):
    project = MODEL.build(HERE / NAME, pages.pages, LOCALE, data=("blue", "sky", "amber", "red", "subtle", "ice"))
    if task != "build":
        import preview
        preview.render(MODEL, project, HERE / f"{task}.html", TITLE, LOCALE, font_folder=fonts, tour=preview.tour(HERE / "tour.json") if task == "film" else None)


if __name__ == "__main__":
    main(*sys.argv[1:])
