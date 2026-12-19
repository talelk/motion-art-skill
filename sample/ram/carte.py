"""Fond de carte de la page Réseau, écrit dans map.json. Lancer : python3 sample/ram/carte.py dossier-natural-earth

Projection azimutale centrée sur Casablanca : la direction est juste, la distance est fidèle près du centre puis comprimée, pour que l'Europe reste lisible.
Seules les côtes sont tracées, aucune frontière. Le Maroc est une seule forme, Sahara compris, sans ligne intérieure : choix demandé pour les rapports marocains de ce dépôt.
"""
import json
import math
import sys
from pathlib import Path

import data

HERE, R, FAR, NEAR = Path(__file__).parent, 330, 12500, 2500
radius = lambda km: R * math.asinh(km / NEAR) / math.asinh(FAR / NEAR)  # fidèle près de Casablanca, comprimé au loin


def place(lat, lon):
    """Coordonnées autour de Casablanca, en pixels, y vers le bas."""
    a, b, c, d = map(math.radians, (*data.HOME, lat, lon))
    az = math.atan2(math.sin(d - b) * math.cos(c), math.cos(a) * math.sin(c) - math.sin(a) * math.cos(c) * math.cos(d - b))
    r = radius(data.distance(lat, lon))
    return r * math.sin(az), -r * math.cos(az)


def ring(points, step, least, digits=0):
    """Anneau projeté, coupé au bord du disque et allégé. Rend un tracé relatif court, ou rien."""
    out = []
    for lon, lat in points:
        x, y = place(lat, lon)
        r = math.hypot(x, y)
        x, y = (x * R / r, y * R / r) if r > R else (x, y)
        if not out or math.dist(out[-1], (x, y)) >= step:
            out.append((x, y))
    if len(out) < 4 or all(math.hypot(*q) > R - 1 for q in out):
        return ""
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, out[1:] + out[:1], strict=True))) / 2
    return "" if area < least else "M" + "L".join(f"{x:.{digits}f} {y:.{digits}f}" for x, y in out) + "z"


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1] / "powerbi-motion/scripts"))
    import make_map
    src = Path(sys.argv[1])
    land = make_map.read(src / "ne_110m_land/ne_110m_land.shp", {})
    dense = []
    for points in land:  # points intermédiaires, pour que les longues côtes suivent la projection
        more = []
        for (a, b), (c, d) in zip(points, points[1:], strict=False):
            n = max(1, int(math.hypot(c - a, d - b) / 3))
            more += [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n)]
        dense.append(more)
    home = make_map.merge(make_map.read(src / "ne_50m_admin_0_countries/ne_50m_admin_0_countries.shp", {"ADM0_A3": ["MAR", "SAH"]}))
    out = {"source": "Natural Earth, 1:110m et 1:50m, domaine public", "land": "".join(ring(p, 3.4, 9) for p in dense), "home": "".join(ring(p, .9, 3, 1) for p in home)}
    (HERE / "map.json").write_text(json.dumps(out))
    print(len(out["land"]), len(out["home"]), out["home"].count("M"))
