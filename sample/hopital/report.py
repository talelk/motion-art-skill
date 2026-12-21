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
NAME, TITLE, LOCALE = 'HopitalRegional', 'Centre hospitalier régional de la Vallée-Haute, concept', 'fr-FR'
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
    "Occupation": {
        "Occupied": ("VAR __m = [Chosen month] RETURN CALCULATE ( SUM ( Occupation[Census] ), Months[Month] = __m )", "#,0"),
        "Bed count": ("SUM ( Services[Beds] )", "#,0"),
        "Rate": ("DIVIDE ( [Occupied], [Bed count] )", "0 %"),
        "Over": ("SUMX ( Services, MAX ( 0, [Occupied] - [Bed count] ) )", "#,0"),
        "Over shown": ("VAR __o = [Over] RETURN IF ( __o > 0, __o )", "+#,0")},
    "Months": {"Chosen month": ("SELECTEDVALUE ( Months[Month], 1 )", "0"),
               "Month name": ("VAR __m = [Chosen month] RETURN CALCULATE ( SELECTEDVALUE ( Months[Nom] ), Months[Month] = __m )", None)},
    "Urgences": {
        "Board 8h": ("VAR __m = [Chosen month] RETURN CALCULATE ( SUM ( Urgences[Board8] ), Months[Month] = __m )", "#,0"),
        "Arrivals day": ("VAR __m = [Chosen month] RETURN CALCULATE ( SUM ( Urgences[Arrivals] ), Months[Month] = __m )", "#,0"),
        "Board hours": ("VAR __m = [Chosen month] RETURN CALCULATE ( SUM ( Urgences[BoardHours] ), Months[Month] = __m )", "#,0")},
    "Hours": {"Chosen hour": ("SELECTEDVALUE ( Hours[Hour], 8 )", "0"),
              **{k: ('VAR __h = [Chosen hour] RETURN CALCULATE ( {}, Hours[Hour] = __h )'.format(f"SUM ( Hours[{c}] )"), f) for k, c, f in (("At arrivals", "Arrivees", "0.0"), ("At salle", "Salle", "#,0"), ("At boxes", "Boxes", "#,0"), ("At couloir", "Couloir", "#,0"), ("At released", "Liberes", "0.0"))},
              "Hour label": ('VAR __h = [Chosen hour] RETURN CALCULATE ( {}, Hours[Hour] = __h )'.format("SELECTEDVALUE ( Hours[Heure] )"), None)},
    "Levers": {"Chosen lever": ("SELECTEDVALUE ( Levers[N], 0 )", "0"),
               **{k: ('VAR __n = [Chosen lever] RETURN CALCULATE ( {}, Levers[N] = __n )'.format(f"SUM ( Levers[{c}] )"), f) for k, c, f in (("Lever added", "Added", "#,0"), ("Lever FTE", "FTE", "0.0"), ("Lever cost", "Cost", "0.00"), ("Lever board", "Board8After", "#,0"), ("Lever hours", "HoursAfter", "#,0"), ("Lever salle", "SalleAfter", "#,0"), ("Lever target", "Target", "0"), ("Lever from", "LevelFrom", "0"), ("Lever to", "LevelTo", "0"))},
               "Lever name": ('VAR __n = [Chosen lever] RETURN CALCULATE ( {}, Levers[N] = __n )'.format("SELECTEDVALUE ( Levers[Levier] )"), None),
               "Lever detail": ('VAR __n = [Chosen lever] RETURN CALCULATE ( {}, Levers[N] = __n )'.format("SELECTEDVALUE ( Levers[Detail] )"), None),
               **{k: (f"CALCULATE ( SUM ( Levers[{c}] ), ALL ( Levers ), Levers[N] = 0 )", "#,0") for k, c in (("Base board", "Board8After"), ("Base hours", "HoursAfter"), ("Base salle", "SalleAfter"))},
               "Lever gain": ("[Base board] - [Lever board]", "#,0"),
               "Row cost": ("SUM ( Levers[Cost] )", "0.00"), "Row FTE": ("SUM ( Levers[FTE] )", "0.0"), "Row board": ("SUM ( Levers[Board8After] )", "#,0"),
               "Row hours": ("SUM ( Levers[HoursAfter] )", "#,0"), "Row salle": ("SUM ( Levers[SalleAfter] )", "#,0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (kit.style(pages.EXTRA), None)},
}
MODEL = generator.Model(data.TABLES, MEASURES, data.RELATIONSHIPS, data.VISIBLE, data.SOURCES, data.TABLE_SOURCES, data.TOTALS, data.CONFLICTS, data.NOTES, data.CHECKS)


def main(task="build", fonts=None):
    project = MODEL.build(HERE / NAME, pages.pages, LOCALE, data=("blue", "red", "amber", "sky", "subtle", "ice"))
    if task != "build":
        import preview
        preview.render(MODEL, project, HERE / f"{task}.html", TITLE, LOCALE, font_folder=fonts, tour=preview.tour(HERE / "tour.json") if task == "film" else None)


if __name__ == "__main__":
    main(*sys.argv[1:])
