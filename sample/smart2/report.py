"""SMART Tunisie, version 2, en PBIP modifiable. Lancer : python3 sample/smart2/report.py

Mêmes chiffres et mêmes mesures que sample/smart, redessinés en planches techniques. Aucun visuel personnalisé.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "smart"
sys.path[:0] = [str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402
import system  # noqa: E402

still = system.MOTION
spec = importlib.util.spec_from_file_location("smart_v1", V1 / "report.py")  # la v1 s'appelle aussi « report »
v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v1)
system.MOTION = still  # sans les mouvements de la v1
system.WRAP["i"] = 'FORMAT ( 0 + ( {} ), "#,0", "fr-FR" )'
sys.path.insert(0, str(HERE))
kit.dress(HERE, "fr-FR")  # avant les modules qui lisent les couleurs
system.THEMES[:] = ["Papier", "Bleu"]  # la feuille et son tirage bleu
import data  # noqa: E402
import eclate  # noqa: E402
import gamme  # noqa: E402
import generator  # noqa: E402
import planches  # noqa: E402
import trait  # noqa: E402

LOCALE, NAME = "fr-FR", "SmartDeskV2"
system.add_motion(trait.MOTION)
TABLES = {**{t: v for t, v in data.TABLES.items() if t != "Touche"}, "Pieces": eclate.PIECES_TABLE, "Appareils": gamme.APPAREILS, "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
MEASURES = {**{t: ms for t, ms in v1.MEASURES.items() if t != "Desk"}, "Desk": {**{k: (v, None) for k, v in {**planches.CARDS, **planches.COLORS}.items()}, "Desk style": (kit.style(trait.CSS), None)}}
MODEL = generator.Model(TABLES, MEASURES, [*data.RELATIONSHIPS, ("Compte", "Pieces", "Ordre")], {*v1.base.VISIBLE_NUMBERS, ("Pieces", "Pièce")}, checks=v1.base.CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, planches.pages, LOCALE, data=("blue", "sky", "navy", "lime", "red", "copper"))
