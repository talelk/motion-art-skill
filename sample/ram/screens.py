"""Modèle et pages du rapport Royal Air Maroc 2037."""
import importlib.util

import generator
import kit
import system

import data
import zellige

PLATES = [__import__(m) for m in ("rosace", "montee", "reseau", "recettes") if importlib.util.find_spec(m)]
CARDS = {"Card fond": zellige.frame()}
TABLES = {"Jalons": ([("Année", "int64"), ("Avions", "int64"), ("Étape", "string")], data.JALONS), "Desk": ([("Id", "int64")], [(1,)]), "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
MEASURES = {}
for m in PLATES:
    CARDS |= m.CARDS
    TABLES |= getattr(m, "TABLES", {})
    for t, ms in m.MEASURES.items():
        MEASURES[t] = MEASURES.get(t, {}) | ms
COLORS = zellige.COLORS | {k: v for m in PLATES for k, v in getattr(m, "COLORS", {}).items()}
NOTES = {k: v for m in PLATES for k, v in getattr(m, "NOTES", {}).items()}
CHECKS = [c for m in PLATES for c in getattr(m, "CHECKS", [])]


def model():
    desk = {**{k: (v, None) for k, v in {**CARDS, **COLORS}.items()}, "Desk style": (kit.style(zellige.CSS), None)}
    return generator.Model(TABLES, {**MEASURES, "Desk": desk}, [("Villes", "Continents", "Continent")], {("Jalons", "Année")}, data.SOURCES, {t: s for t, s in data.TABLE_SOURCES.items() if t in TABLES}, data.TOTALS, data.CONFLICTS, NOTES, CHECKS)


def pages(b, grid, guids):
    return [m.page(b, grid) for m in PLATES]
