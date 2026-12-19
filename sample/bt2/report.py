"""Banque de Tunisie, version 2, en PBIP modifiable. Lancer : python3 sample/bt2/report.py

Mêmes chiffres et mêmes mesures que sample/bt, redessinés en taille-douce. Aucun visuel personnalisé. Aucun billet réel n'est imité.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "bt"
sys.path[:0] = [str(HERE), str(V1), str(HERE.parent), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import generator  # noqa: E402
import kit  # noqa: E402
import system  # noqa: E402

_spec = importlib.util.spec_from_file_location("bt_v1", V1 / "report.py")  # le rapport v1 s'appelle aussi « report »
v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v1)
kit.dress(HERE, "fr-FR")  # après la v1, qui met ses propres couleurs
system.THEMES[:] = ["Jour", "Lampe UV"]
import billet  # noqa: E402
import data  # noqa: E402
import epreuve  # noqa: E402
import liasses  # noqa: E402
import planche  # noqa: E402
import rosace  # noqa: E402
import taille  # noqa: E402

LOCALE, NAME = "fr-FR", "BanqueTunisieV2"
OWN = {"Coupes": billet.COUPES, "Rosace": rosace.LOBES, "Piles": liasses.PILES, "Depart": liasses.DEPART}
TABLES = {**data.TABLES, **OWN, "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
amount = "SWITCH ( SELECTEDVALUE ( Coupes[N] ), " + ", ".join(f"{i}, [{c[0]}]" for i, c in enumerate(billet.CUTS, 1)) + " )"
MEASURES = {**{t: {**ms, **epreuve.MEASURES.get(t, {})} for t, ms in v1.MEASURES.items() if t != "Desk"},
            "Coupes": {"Coupe montant": (f"VAR __v = {amount} RETURN IF ( __v > 0, __v )", "#,0.0"), "Coupe part": ("100 * DIVIDE ( [Coupe montant], [PNB] )", "0.0"),
                       "Coupe part avant": ("VAR __a = [An] RETURN IF ( NOT ISBLANK ( [Coupe montant] ), CALCULATE ( [Coupe part], Comptes[Année] = __a - 1 ) )", "0.0")},
            **liasses.MEASURES,
            "Desk": {**{k: (v, None) for k, v in {**planche.CARDS, **planche.COLORS}.items()}, "Desk style": (kit.style(taille.CSS), None)}}
VISIBLE = {*v1.base.VISIBLE_NUMBERS, ("Coupes", "N"), ("Depart", "Depuis")}
MODEL = generator.Model(TABLES, MEASURES, data.RELATIONSHIPS, VISIBLE, checks=v1.base.CHECKS)
RELATIONSHIPS = MODEL.RELATIONSHIPS


if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, planche.pages, LOCALE, data=("blue", "gold", "mid", "red", "subtle", "pale"))
