"""Royal Air Maroc, plan 2037, en PBIP modifiable. Lancer : python3 sample/ram/report.py

L'idée : la flotte est un zellige. Une pièce vaut un avion, et la rosace se complète autour de Casablanca jusqu'à 200.
Aucun visuel personnalisé. Aucun chiffre inventé, voir data.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402

kit.dress(HERE, "fr-FR")  # avant les modules qui lisent les couleurs
import system  # noqa: E402

system.THEMES[:] = ["Jour", "Nuit"]
import zellige  # noqa: E402

system.add_motion(zellige.MOTION, ".out")
import screens  # noqa: E402

LOCALE, NAME = "fr-FR", "RoyalAirMaroc2037"
MODEL = screens.model()
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE, data=("red", "gold", "green", "sea", "muted", "line"))
