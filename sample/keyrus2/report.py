"""Atlas Keyrus, version 2 en PBIP modifiable. Lancer : python3 sample/keyrus2/report.py

L'idée : le chiffre d'affaires est un ciel, une étoile vaut un million d'euros, et on le lit avec les instruments de l'atlas, car Keyrus se dit « Architecte de l'Intelligence ».
Mêmes chiffres que sample/keyrus. Aucun visuel personnalisé : le rapport s'ouvre dans un espace qui les bloque.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "keyrus"), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402

kit.dress(HERE, "fr-FR")  # avant les modules qui lisent les couleurs
import system  # noqa: E402

system.THEMES[:] = ["Nuit", "Papier"]
import atlas  # noqa: E402

system.add_motion(atlas.MOTION)
import planches  # noqa: E402

LOCALE, NAME = "fr-FR", "KeyrusDeskV2"
MODEL = planches.model()
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, planches.pages, LOCALE, data=("gc", "mm", "epm", "lost", "muted", "line"))
