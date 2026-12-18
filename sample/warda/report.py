"""Build the Warda concept report as an editable PBIP, in French and without custom visuals. Run: python3 sample/warda/report.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import build as base  # noqa: E402
import system  # noqa: E402

tokens = json.loads((HERE / "tokens.json").read_text())
system.TOKENS["type"], system.TOKENS["Light"], system.TOKENS["Dark"] = tokens["type"], tokens["colors"], tokens["colors"]
system.RADIUS.clear(); system.RADIUS.update(tokens["radius"])  # noqa: E702
system.WRAP["i"] = 'SUBSTITUTE ( FORMAT ( 0 + ( {} ), "#,0", "en-US" ), ",", "\u00a0" )'
import native  # noqa: E402

native.FIXED = tokens["colors"]
import data  # noqa: E402
import pages  # noqa: E402

PICKED = "VAR __r = [Choix] RETURN CALCULATE ( SUM ( Plan[{}] ), Plan[Renfort] = __r )"  # one option at a time, 0 when none is chosen
base.MEASURES = MEASURES = {
    "Ventes": {
        "Tonnes": ("SUM ( Ventes[Tonnage] )", "#,0"), "Tonnes an dernier": ("SUM ( Ventes[Tonnage an dernier] )", "#,0"), "Barre tonnes": ("[Tonnes]", "#,0"),
        "Croissance": ("DIVIDE ( [Tonnes], [Tonnes an dernier] ) - 1", "+0.0 %;-0.0 %"), "Marge par tonne": ("DIVIDE ( 1000 * SUM ( Ventes[Marge kTND] ), [Tonnes] )", "#,0"),
        "Part export": ('DIVIDE ( CALCULATE ( [Tonnes], Debouche[Marché] = "Export" ), [Tonnes] )', "0 %")},
    "Rayon": {
        "Rayons relevés": ("SUM ( Rayon[Visites] )", "#,0"), "Rayons servis": ("SUM ( Rayon[Visites avec produit] )", "#,0"), "Rayons vides": ("[Rayons relevés] - [Rayons servis]", "#,0"),
        "Présence": ("DIVIDE ( [Rayons servis], [Rayons relevés] )", "0.0 %"), "Barre présence": ("[Présence]", "0%")},
    # Costs in thousands of TND. The three rates are assumptions of the concept.
    "Plan": {
        "Choix": ("SELECTEDVALUE ( Renfort[Renfort], 0 )", "0"), **{k: (PICKED.format(c), "#,0") for k, c in (("Demande", "Besoin"), ("Production", "Fabrication"), ("Stock", "Reste"), ("Manque", "Rupture"), ("Renfort produit", "Renfort tonnes"))},
        "Coût ventes perdues": (f"[Manque] * {data.LOST} / 1000", "#,0"), "Coût heures": (f"[Renfort produit] * {data.OVERTIME} / 1000", "#,0"),
        "Coût stockage": (f"[Stock] * {data.STORAGE} / 1000", "#,0"), "Coût total": ("[Coût ventes perdues] + [Coût heures] + [Coût stockage]", "#,0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Renfort", "Renfort")}
NAME = "WardaDesk"

if __name__ == "__main__":
    base.build_edition(NAME, "Light", deck="design", design=pages.pages, visuals=(), culture="fr-FR", data=("red", "gold", "old-gold", "green", "brown", "durum"))
