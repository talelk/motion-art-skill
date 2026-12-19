"""Atlas Keyrus : modèle et pages."""
import generator
import kit
import system

import atlas
import ciel
import data
import lunette
import planisphere
import pose

PLATES = [ciel, pose, planisphere, lunette]
CARDS = {"Card fond": atlas.frame()}
for m in PLATES:
    CARDS |= m.CARDS
OWN = {"Questions": ([("Question", "string"), ("N", "int64")], [(q, i) for i, q in enumerate(ciel.QUESTIONS, 1)]), "Etoiles": ciel.ETOILES, "Dessins": ciel.DESSINS, "Poses": pose.POSES, "Amas": pose.AMAS, "Rayons": lunette.RAYONS, "Etapes": lunette.ETAPES, "Etiquettes": planisphere.ETIQUETTES, "Ciels": planisphere.AMAS, "Textes": (atlas.TEXT_COLUMNS, atlas.TEXTS)}


def model():
    used = {t: data.TABLES[t] for t in ("Activite", "Flux", "Semestre", "Zone", "Operation", "Bilan", "Exercice", "Desk")}
    tables = {**used, **OWN, "Operation": pose.OPERATIONS, "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
    measures = {"Activite": {"Ventes de l'activité": ("SUM ( Activite[Montant] )", "0.0"), "Part du ciel": ("DIVIDE ( SUM ( Activite[Montant] ), SUMX ( ALL ( Activite ), Activite[Montant] ) )", "0 %")},
                "Semestre": {"Chiffre d'affaires": ('CALCULATE ( SUM ( Semestre[CA] ), Semestre[Segment] = "Groupe" )', "0.0")},
                "Operation": {"CA publié": ('IF ( ISBLANK ( SUM ( Operation[CA annuel] ) ), "n. p.", SUBSTITUTE ( FORMAT ( SUM ( Operation[CA annuel] ), "0.0", "en-US" ), ".", "," ) )', None)},
                "Zone": {"Croissance": ("SUM ( Zone[Variation] )", "+0.0;-0.0;0.0")},
                "Etapes": {k: (f"SUM ( Etapes[{c}] )", "+0.0;-0.0;0.0") for k, c in (("S1 2026 (M€)", "A"), ("S1 2025 (M€)", "B"), ("S1 2025 hors plus-value (M€)", "C"))},
                "Desk": {**{k: (v, None) for k, v in {**CARDS, **atlas.COLORS}.items()}, "Desk style": (kit.style(atlas.CSS), None)}}
    return generator.Model(tables, measures, (), {("Zone", "Rang")}, checks=[("Chiffre d'affaires S1 2026, M€", "CALCULATE ( [Chiffre d'affaires], Semestre[Semestre] = \"2026 S1\" )", 170.2, .05)])


def pages(b, grid, guids):
    return [m.page(b, grid) for m in PLATES]
