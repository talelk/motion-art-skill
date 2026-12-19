"""TAQA Morocco, édition application, en PBIP modifiable. Lancer : python3 sample/cockpit/report.py

Mêmes chiffres et mêmes mesures que sample/taqa, dessinés avec le kit « application » (assets/desk/app.py).
Aucun visuel personnalisé : tout fonctionne dans un espace qui les bloque.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "taqa"), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402

kit.dress(HERE, "fr-FR")  # before the modules that read the colours
import accueil  # noqa: E402
import app  # noqa: E402
import blocs  # noqa: E402
import data  # noqa: E402
import figures  # noqa: E402
import generator  # noqa: E402
import projets  # noqa: E402
import screens  # noqa: E402
import system  # noqa: E402

LOCALE, NAME = "fr-FR", "TaqaCockpit"
OWN = {"Colonnes": accueil.COLONNES, "Etages": accueil.ETAGES, "Quartiers": accueil.QUARTIERS, "Reperes": accueil.REPERES, "Metiers": projets.METIERS, "Fiches": projets.FICHES}  # ce que les images de ce rapport lisent
TABLES = {**{t: v for t, v in data.TABLES.items() if t not in ("Recit", "Points", "Renouvelables", "Metiers", "Unites")}, **OWN, "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
system.add_motion("@keyframes slide{from{transform:translateX(380px)}}.slide{animation:slide .45s cubic-bezier(.2,.8,.2,1) both}@keyframes lift{from{transform:translateY(14px)}}.lift{animation:lift .7s cubic-bezier(.2,.9,.25,1) both}")
USED = {**{t: ms for t, ms in figures.MEASURES.items() if t in TABLES}, "Desk": {**{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (kit.style(blocs.CSS + app.CSS), None)}}
NOTES = {k: v for k, v in figures.NOTES.items() if any(k in ms for ms in USED.values())}
MODEL = generator.Model(TABLES, USED, [*data.RELATIONSHIPS, ("Fiches", "Metiers", "Métier")], figures.VISIBLE_NUMBERS, notes=NOTES, checks=figures.CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS


if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE, data=("gas", "green", "coal", "work", "water", "accent"))
