"""Planche III, Monde. Où le groupe gagne-t-il, où perd-il du terrain ?

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
Dans quelles zones les ventes montent-elles ? | un planisphère tournant, centré sur la France | une étoile, un point de croissance sur un an, pleine quand la zone monte, vide quand elle recule |
la zone choisie fait tourner le disque jusqu'à la règle de lecture, comme on règle une carte du ciel | tableau des neuf zones

Le communiqué ne donne aucun montant par zone : les étoiles en millions d'euros des autres planches ne sont donc jamais réparties ici.
Projection azimutale : direction exacte depuis la France, distance écrite sur les cercles, resserrée au loin pour ouvrir l'Europe. Contours Natural Earth, domaine public.
"""
import functools
import itertools
import json
import math
from pathlib import Path

import system
from system import N, S, role, svg, words

import atlas
import ciel
import data
from atlas import NB, MINUS, cluster, fr, limb, path, polar, ring
from ciel import line

BOX, CX, CY, R = (40, 92, 872, 768), 396, 386, 344
HOME, REACH, BEND = data.ZONES["France"][2:4], 12500, .62
WORLD = Path(__file__).resolve().parents[2] / "visuals/node_modules/world-atlas"
CACHE = Path(__file__).with_name("terres.json")
NAMES = sorted(data.ZONES, key=lambda z: -data.ZONES[z][0])


def plate(lat, lon):
    """(x, y) sur le disque, nord en haut."""
    a, b, c, d = *map(math.radians, HOME), *map(math.radians, (lat, lon))
    far = math.acos(max(-1, min(1, math.sin(a) * math.sin(c) + math.cos(a) * math.cos(c) * math.cos(d - b))))
    way = math.atan2(math.sin(d - b) * math.cos(c), math.cos(a) * math.sin(c) - math.sin(a) * math.cos(c) * math.cos(d - b))
    r = radius(far * 6371)
    return r * math.sin(way), -r * math.cos(way)


radius = lambda km: R * (km / REACH) ** BEND


def globe(x, y):
    """L'inverse : latitude et longitude d'un point du disque."""
    far, way = REACH * (math.hypot(x, y) / R) ** (1 / BEND) / 6371, math.atan2(x, -y)
    a, b = map(math.radians, HOME)
    lat = math.asin(math.sin(a) * math.cos(far) + math.cos(a) * math.sin(far) * math.cos(way))
    return math.degrees(lat), math.degrees(b + math.atan2(math.sin(way) * math.sin(far) * math.cos(a), math.cos(far) - math.sin(a) * math.sin(lat)))


def lands(name):
    """Anneaux (lon, lat) des terres, lus dans le TopoJSON de world-atlas."""
    topo = json.loads((WORLD / name).read_text())
    (kx, ky), (tx, ty), arcs = *topo["transform"].values(), []
    for arc in topo["arcs"]:
        x = y = 0
        out = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            out.append((x * kx + tx, y * ky + ty))
        arcs.append(out)
    side = lambda i: arcs[i] if i >= 0 else arcs[~i][::-1]
    return [[q for i in r for q in side(i)[1:]] for g in topo["objects"]["land"]["geometries"] for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]) for r in poly]


def simplify(pts, eps):
    """Douglas et Peucker."""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    k = math.hypot(x2 - x1, y2 - y1) or 1e-9
    far = [abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / k if k > 1e-6 else math.hypot(x - x1, y - y1) for x, y in pts]
    i = max(range(len(pts)), key=far.__getitem__)
    return simplify(pts[:i + 1], eps)[:-1] + simplify(pts[i:], eps) if far[i] > eps else [pts[0], pts[-1]]


def stipple(pitch=5):
    """Terres en pointillé de graveur : une ligne par suite de points, le tiret fait les points."""
    rings = [(r, min(x for x, _ in r), max(x for x, _ in r), min(y for _, y in r), max(y for _, y in r)) for r in lands("land-50m.json")]

    def ground(x, y):
        lat, lon = globe(x, y)
        lon, ok = (lon + 180) % 360 - 180, False
        for r, x0, x1, y0, y1 in rings:
            if x0 <= lon <= x1 and y0 <= lat <= y1:
                for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1], strict=True):
                    if (ay > lat) != (by > lat) and lon < (bx - ax) * (lat - ay) / (by - ay) + ax:
                        ok = not ok
        return ok
    rows = ""
    for j in range(-int(R / pitch), int(R / pitch) + 1):
        y, shift, run = j * pitch, pitch / 2 * (j % 2), []
        wide = int((math.sqrt(max(0, (R - 4) ** 2 - y * y)) - shift) / pitch)
        for i in range(-wide, wide + 2):
            if i <= wide and ground(i * pitch + shift, y):
                run.append(i * pitch + shift)
            elif run:
                rows += f"M{run[0]:g} {y}h{run[-1] - run[0] + .1:g}"
                run = []
    return rows


def coast():
    """Trait de côte, sans les îles trop petites pour l'échelle."""
    out = ""
    for r in lands("land-110m.json"):
        xy = [plate(lat, lon) for lon, lat in r]
        for inside, part in itertools.groupby([*xy, xy[0]], lambda q: math.hypot(*q) < R + 12):
            s = simplify(list(part), 1.2) if inside else []
            if len(s) > 2 and max(math.dist(s[0], k) for k in s) > 9:
                out += path(s)
    return out


@functools.cache
def terres():
    """Les terres sont gardées dans terres.json : le rapport se construit sans world-atlas."""
    if not CACHE.exists():
        CACHE.write_text(json.dumps(dict(zip(("source", "points", "cote"), ("Natural Earth, domaine public, par world-atlas (ISC)", stipple(), coast()), strict=True)), ensure_ascii=False))
    return json.loads(CACHE.read_text())


SPOT = {z: plate(*v[2:4]) for z, v in data.ZONES.items()}
SPOT["France"] = (0.0, 0.0)
SIZE = {z: max(1, round(abs(v[0]))) for z, v in data.ZONES.items()}
WIDE = {z: 4.6 * math.sqrt(n + .4) + 3 for z, n in SIZE.items()}
turn_of = lambda z: 0 if z == "France" else -math.degrees(math.atan2(SPOT[z][1], SPOT[z][0]))


def rotate(q, deg):
    a = math.radians(deg)
    return q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a)


def stars_of(z):
    v = data.ZONES[z][0]
    up = v > 0
    marks = "".join(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{2 if up else 1.7}'/>" for x, y in cluster(SIZE[z], 4.6))
    return f"<g style='{'fill:' + role('gold') if up else 'fill:' + role('rim') + ';stroke:' + role('lost')}' stroke-width='1.2'>{marks}</g>"


def labels(chosen):
    """Étiquettes droites à leur place finale. Chaque étiquette cherche autour de son amas la première place libre."""
    deg = turn_of(chosen) if chosen else 0
    at = {z: rotate(SPOT[z], deg) for z in NAMES}
    taken = [(x - WIDE[z], y - WIDE[z], x + WIDE[z], y + WIDE[z]) for z, (x, y) in at.items()]
    if chosen:
        taken.append((-12, -9, R + 100, 9))  # la règle de lecture
    out, hit = "", lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for z in sorted(NAMES, key=lambda z: math.hypot(*SPOT[z])):
        if z == chosen:
            continue
        (x, y), w, best = at[z], 7.1 * len(z) + 8, None
        for far in (8, 18, 30, 44, 60, 78, 98):
            for a in sorted(range(0, 360, 15), key=lambda a: abs((a - math.degrees(math.atan2(y, x)) + 180) % 360 - 180)):
                dx, dy = polar(WIDE[z] + far, a)
                right = dx >= 0
                box = (x + dx - (0 if right else w), y + dy - 16, x + dx + (w if right else 0), y + dy + 18)
                if max(map(abs, (box[0], box[2]))) < 388 and box[1] > -360 and box[3] < 366 and not any(hit(box, t) for t in taken):
                    best = (x + dx, y + dy, right, box)
                    break
            if best:
                break
        assert best, (chosen, z)
        lx, ly, right, box = best
        taken.append(box)
        hue = "gold" if data.ZONES[z][0] > 0 else "lost"
        a = math.atan2(ly - y, lx - x)
        tie = f"<path d='M{x + (WIDE[z] - 1) * math.cos(a):.0f} {y + (WIDE[z] - 1) * math.sin(a):.0f}L{lx:.0f} {ly:.0f}' style='stroke:{role('ink')};stroke-width:.8'/>"
        tx, anchor = lx + (4 if right else -4), "start" if right else "end"
        out += tie + words(f"{tx:.0f}", f"{ly - 1:.0f}", z, "body s", "ink", anchor=anchor) + words(f"{tx:.0f}", f"{ly + 13:.0f}", fr(data.ZONES[z][0], True) + NB + "%", "small", hue, True, anchor)
    return out


ETIQUETTES = ([("Clé", "string"), ("Angle", "string"), ("Rayon", "string"), ("Dessin", "string")],
              [(z or "tout", f"{turn_of(z) if z else 0:.1f}deg", f"{math.hypot(*SPOT[z]) if z else 0:.0f}", labels(z)) for z in (None, *NAMES)])
AMAS = ([("Nom", "string"), ("Lieu", "string"), ("Rayon", "string"), ("Dessin", "string")], [(z, f"{SPOT[z][0]:.0f} {SPOT[z][1]:.0f}", f"{WIDE[z] + 2:.0f}", stars_of(z)) for z in NAMES])
CHOICE = 'VAR __z = SELECTEDVALUE ( Zone[Zone], "" ) VAR __c = IF ( __z = "", "tout", __z ) '
_find = lambda col: f"MAXX ( FILTER ( ALL ( Etiquettes ), Etiquettes[Clé] = __c ), Etiquettes[{col}] )"


def base():
    """Fond fixe : le disque, le limbe qui tourne lentement, les cercles de distance et leur échelle."""
    return svg(*BOX[2:], f"<defs><radialGradient id='g' cx='.42' cy='.36' r='.75'><stop offset='0' style='stop-color:{role('plate')}'/><stop offset='1' style='stop-color:{role('rim')}'/></radialGradient></defs><g transform='translate({CX} {CY})'><g class='grow'><circle r='{R + 22}' style='fill:{role('rim')}'/><circle r='{R}' fill='url(#g)'/>"
               + line("".join(path([polar(30, 30 * k), polar(R, 30 * k)]) for k in range(12)), "line", .5) + f"</g><g class='orbit'>{limb(R)}</g></g>")


def disc():
    """Ce qui tourne : terres, côtes, amas. Le départ est toujours la planche au repos, nord en haut."""
    q = "'"
    seen = f"<g transform={q}translate(" + S("Ciels[Lieu]") + f"){q} opacity={q}" + N('IF ( __z = "" || Ciels[Nom] = __z, 1, 0.45 )') + f"{q}><circle r={q}" + S("Ciels[Rayon]") + f"{q} style={q}fill:{role('plate')}{q} opacity={q}.88{q}/>" + S("Ciels[Dessin]") + "</g>"
    land = terres()
    return svg(*BOX[2:], f"<defs><clipPath id='k'><circle r='{R}'/></clipPath></defs><g transform='translate({CX} {CY})'><g class='dial' style='--r:{S(_find('Angle'))}'><g clip-path='url(#k)'><path class='r' d='{land['points']}' stroke-width='2.1' stroke-dasharray='0 5' style='fill:none;stroke:{role('engrave')}' opacity='.5'/><path d='{land['cote']}' stroke-width='.8' stroke-linejoin='round' style='fill:none;stroke:{role('engrave')}'/></g>"
               f"<path d='M0 {-R + 2}l-5 12h10z' style='fill:{role('ink')}'/><path d='M0 {-R + 14}V{-R + 34}' style='stroke:{role('ink')}'/>" + S(f"CONCATENATEX ( ALL ( Ciels ), {system.text(seen)}, \"\" )") + "</g></g>", CHOICE)


def names():
    """Calque droit : étiquettes, cercles de distance, règle de lecture avec son curseur sur la zone choisie."""
    km = (1000, 2500, 5000, 10000)
    rings = "".join(ring(f"{radius(k):.0f}", "ink", .6, "1 4") for k in km)
    scale = "".join(f"<text x='0' y='{radius(k) - 4:.0f}' class='cap s' text-anchor='middle' style='fill:{role('muted')}'>{f'{k:,}'.replace(',', NB)}</text>" for k in (5000, 10000))
    rule = f"<path d='M0 -4H{R + 92}M0 4H{R + 92}' stroke-width='.9' style='stroke:{role('ink')}'/><path d='M{R + 92} -9v18l14 -9z' style='fill:{role('ink')}'/>" + "".join(f"<path d='M{radius(k):.0f} -4v8' style='stroke:{role('ink')}'/>" for k in km)
    arm = "<g class='fade' style='animation-delay:1.5s'>" + rule + "<g transform='translate(" + S(_find("Rayon")) + f" 0)'><circle r='27' stroke-width='1.6' style='fill:none;stroke:{role('ink')}'/><circle r='31' stroke-width='.6' style='fill:none;stroke:{role('ink')}'/><circle class='ping' r='29' stroke-width='.5' style='fill:none;stroke:{role('ink')}'/></g></g>"
    return svg(*BOX[2:], f"<g transform='translate({CX} {CY})'>{rings}{system.when(f'__z <> {chr(34)}{chr(34)}', '@ARM@')}<g class='fade' style='animation-delay:1.6s;paint-order:stroke;stroke:{role('rim')};stroke-width:3.5;stroke-linejoin:round'>{S(_find('Dessin'))}{scale}</g></g>".replace('"@ARM@"', system.text(arm)), CHOICE)


def say(z, l1, l2, *rest):
    atlas.TEXTS.append((f"III|{z}", l1, l2, *rest))


_top, _second, _last = NAMES[0], NAMES[1], NAMES[-1]
UP = sum(data.ZONES[z][0] > 0 for z in NAMES)
COUNT = {4: "Quatre", 5: "cinq"}
of = lambda z: data.ZONES[z][0]
say("", f"{COUNT[UP]} zones montent,", f"{COUNT[9 - UP]} descendent", "Grands Comptes au 1er semestre 2026, en organique, calculé.", f"Israël gagne {fr(of('Israël'))}{NB}% et la France {fr(of('France'))}{NB}%.", f"L'Amérique du Nord perd {fr(abs(of('Amérique du Nord')))}{NB}%.")
assert (_top, _second, _last) == ("Israël", "France", "Amérique du Nord")
for i, z in enumerate(NAMES, 1):
    v, based, *_, note = data.ZONES[z]
    short = "Afrique, Moyen-Orient" if z.startswith("Afrique") else z
    two = atlas.halves(note)
    say(z, short, f"{'monte' if v > 0 else 'recule'}, {i}{'re' if i == 1 else 'e'} zone sur neuf", f"Ventes des Grands Comptes en un an, base {based}.", two[0], two[1])

VALUE = "MAXX ( FILTER ( ALL ( Zone ), Zone[Zone] = __z ), Zone[Variation] )"
BIG = f'IF ( __z = "", "{fr(data.GROWTH["Grands Comptes"][1], True)}", IF ( {VALUE} < 0, "{MINUS}", "+" ) & {ciel.ONE.format(VALUE)} )'
HUE = S(f'IF ( __z = "", "{role("ink")}", IF ( {VALUE} < 0, "{role("lost")}", "{role("gold")}" ) )')
KEY = (f"<g style='fill:{role('gold')}'><circle cx='9' cy='738' r='3'/></g>" + words(20, 742, "un point de croissance", "cap", "muted") + f"<circle cx='157' cy='738' r='2.8' stroke-width='1.2' style='fill:none;stroke:{role('lost')}'/>" + words(167, 742, "un point de recul", "cap", "muted") + words(468, 742, "Montant par zone : non publié.", "cap", "muted", anchor="end"))
SOURCE = svg(1352, 24, words(0, 14, "Source : communiqué du 30/09/2026. Contours : Natural Earth. Centré sur la France, positions indicatives, cercles en kilomètres, échelle resserrée au loin.", "cap", "muted"))
CARDS = {"Card disque": base(), "Card terres": disc(), "Card zones": names(), "Card lecture monde": atlas.reading(480, 756, 4, 16, "PLANCHE III. OÙ LE GROUPE GAGNE DU TERRAIN", '"III|" & __z', BIG, '"%"', HUE, atlas.tray(4, 354, 464, 124, "Tourner le planisphère vers une zone, ou revenir au nord") + KEY, CHOICE), "Card source monde": SOURCE}


def page(b, grid):
    q, n = atlas.start(b, atlas.TABS[2], grid)
    show = lambda name, at_, alt: atlas.picture(b, q, name, at_, alt, 0)
    show("Card disque", BOX, "Disque du planisphère et son limbe gradué")
    show("Card terres", BOX, "Terres et neuf amas d'étoiles : le disque tourne vers la zone choisie")
    show("Card zones", BOX, "Nom et variation de chaque zone, règle de lecture")
    show("Card lecture monde", (920, 92, 480, 756), "La réponse, le chiffre et le choix de la zone")
    show("Card source monde", (44, 852, 1352, 24), "Source et conventions")
    col = lambda c: b.projection("Column", "Zone", c)
    zone = atlas.pick(b, q, "zone", (928, 450, 456, 116), "Zone", "Zone", count=3, rows=3, size=9)
    n.table("zones", (924, 588, 464, 220), [(col("Rang"), "Rang", 52, {"left": True}), (col("Zone"), "Zone", 196, {"left": True}), (b.measure("Croissance"), "% sur un an", 96, {"color": "Color zone"}), (col("Base"), "Base", 112, {"left": True})], (col("Rang"), "Ascending"), "Croissance et base de calcul des neuf zones")
    atlas.ledger(b, q, 0)
    q.interactions.append((zone, q.visuals[-1]["name"]))
    atlas.finish(b, q, n)
    return q
