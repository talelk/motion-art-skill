"""Page « Le réseau ».

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
Vers où le plan ouvre-t-il, et qu'est-ce qui vole déjà ? | la rosace devient carte : Casablanca au centre, chaque ville dans sa vraie direction |
une étoile, une ville ; une tesselle, une nouvelle ligne annoncée | le continent allume ses routes, ses villes et ses lignes | tableau des villes
"""
import json
import math

from system import BLEED, N, T, role, svg, words

import carte
import data
import zellige as z
from zellige import DIAMOND, PLANE, girih, khatam, whole

BOX, C = (390, 108, 700, 700), 350
MAP = json.loads((carte.HERE / "map.json").read_text())
LOOK = {data.SERVED: "red", data.PLANNED: "gold", data.BY27: "green", data.BY37: "sea"}
CONT = [c for c, _ in data.LINES]
# Place du nom : décalage et ancrage, réglés à la main pour qu'aucun nom n'en couvre un autre
NAMES = {"Manchester": (-12, 0, "end"), "Munich": (12, -4, "start"), "Zurich": (-12, -6, "end"), "Naples": (10, 16, "start"), "Saint-Pétersbourg": (-12, -6, "end"), "N'Djamena": (2, 22, "middle"), "Abuja": (-12, 12, "end"), "Tripoli": (12, 10, "start"),
         "Oran": (10, 22, "start"), "Sal": (-12, 4, "end"), "Johannesburg": (0, 24, "middle"), "Dar es Salaam": (12, 12, "start"), "Nairobi": (12, 10, "start"), "Kigali": (-12, 14, "end"), "Addis-Abeba": (12, 2, "start"), "Khartoum": (12, -2, "start"),
         "Los Angeles": (12, 16, "start"), "São Paulo": (0, 24, "middle"), "Pékin": (-10, -8, "end"), "New Delhi": (12, 12, "start"), "Kuala Lumpur": (-12, 18, "end"), "Shanghai": (8, 20, "start"), "Tokyo": (12, -6, "start"), "Séoul": (-12, 4, "end")}
AT = {c[0]: carte.place(c[3], c[4]) for c in data.CITIES}

TABLES = {"Continents": ([("Continent", "string"), ("Lignes", "int64"), ("Rang", "int64")], [(c, n, i) for i, (c, n) in enumerate(data.LINES, 1)]),
          "Villes": ([("Ville", "string"), ("Continent", "string"), ("État", "string"), ("Distance km", "int64"), ("Ordre", "int64")], [(c, w, s, round(data.distance(la, lo), -1), list(LOOK).index(s) + 1) for c, w, s, la, lo in data.CITIES])}
PICK = "SELECTEDVALUE ( Continents[Continent] )"


def globe():
    """Côtes, cercles de distance et trafic : aucun choix ne les change."""
    r = carte.radius
    rings = "".join(f"<circle r='{r(km):.0f}' class='k' stroke-width='1' stroke-dasharray='2 5' style='stroke:{role('strap')}' opacity='.8'/>" + words(0, f"{r(km) + 12:.0f}", f"{km // 1000} 000 km", "cap hl", "muted", anchor="middle") for km in (2000, 5000, 10000))
    gem = lambda some: "".join(f"<use href='#e' transform='rotate({3 * k})'/>" for k in some)
    edge = f"<g style='fill:{role('strap')}'>{gem(range(0, 120, 15))}<g opacity='.4'>{gem(k for k in range(120) if k % 15)}</g></g>"
    fly = "".join(f"<g transform='rotate({math.degrees(math.atan2(x, -y)):.0f})'><g class='out' style='--u:-16px;--v:-{math.hypot(x, y) - 10:.0f}px;animation-delay:-{1.1 * i:.1f}s'><path d='{PLANE}' transform='scale(.42)' style='fill:{role('ink')}'/></g></g>" for i, (x, y) in enumerate(AT[c] for c in ("Los Angeles", "São Paulo", "Pékin", "Saint-Pétersbourg", "N'Djamena")))
    return svg(BOX[2], BOX[3], f"<defs><path id='e' d='{DIAMOND}' transform='translate(0-{carte.R + 12})'/></defs><g transform='translate({C} {C})'><circle r='{carte.R + 2}' style='fill:{role('plaster')}' opacity='.55'/><path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('canvas')}' stroke-width='.6'/><path d='{MAP['home']}' style='fill:{role('home')}'/>"
               f"<g class='orbit'>{girih(carte.R, 16, 5, opacity=.16)}</g>{rings}<circle r='{carte.R + 2}' class='k' stroke-width='1' style='stroke:{role('strap')}'/>{edge}{fly}</g>")


def routes():
    out = ""
    for c in CONT:
        mine = [v for v in data.CITIES if v[1] == c]
        fade = N(f'IF ( ISBLANK ( __c ) || __c = "{c}", 1, 0.14 )')
        body = ""
        for i, (name, _, state, *_) in enumerate(mine):
            (x, y), hue, on = AT[name], LOOK[state], state == data.SERVED
            dx, dy, side = NAMES[name]
            body += (f"<path class='k{' draw' if on else ' fade'}'{" pathLength='100' stroke-dasharray='100'" if on else " stroke-dasharray='3 4'"} d='M0 0L{x:.0f} {y:.0f}' stroke-width='{1.8 if on else 1.1}' style='stroke:{role(hue)}'/>"
                     f"<path class='seat' d='{khatam(7.5)}' transform='translate({x:.0f} {y:.0f})' stroke-width='1.4' style='fill:{role(hue if on else hue + '-soft')};stroke:{role(hue)};animation-delay:{.5 + .06 * i:.2f}s'/>".replace(f"transform='translate({x:.0f} {y:.0f})' ", "").replace("<path class='seat'", f"<g transform='translate({x:.0f} {y:.0f})'><path class='seat'") + "</g>"
                     + words(f"{x + dx:.0f}", f"{y + dy + 3:.0f}", name, "small hl", "ink", on, side))
        out += f"<g opacity='{fade}'>{body}</g>"
    return svg(BOX[2], BOX[3], f"<g transform='translate({C} {C})'>{out}<path d='{khatam(10)}' style='fill:{role('hub')};stroke:{role('canvas')}' stroke-width='1.6'/>" + words(-16, 5, "Casablanca", "small hl", "red", True, "end") + "</g>", f"VAR __c = {PICK}")


def title():
    of = lambda what: f'COUNTROWS ( FILTER ( Villes, ( ISBLANK ( __c ) || Villes[Continent] = __c ){what} ) )'
    l1 = f'{whole("__l")} & " lignes"'
    l2 = 'IF ( ISBLANK ( __c ), "annoncées.", IF ( __c = "Asie" || __c = "Afrique" || __c = "Europe", "vers l\'" & __c & ".", "vers les " & __c & "." ) )'
    l3 = f'{whole("__s")} & IF ( __s > 1, " villes", " ville" ) & " sur " & {whole("__v")} & " nommées"'
    head = words(0, 108, T(l3), "lead", "ink", True) + words(0, 129, T('IF ( __s > 1, "sont déjà desservies.", "est déjà desservie." )'), "lead", "muted")
    blocks, y = words(0, 172, "Nouvelles lignes annoncées en 2023", "title"), 200
    for c, n in data.LINES:
        fade, rows = N(f'IF ( ISBLANK ( __c ) || __c = "{c}", 1, 0.22 )'), math.ceil(n / 20)
        blocks += f"<g opacity='{fade}'>" + words(0, y, c, "body", "ink", True) + words(310, y, str(n), "lead", "sea", True, "end") + "".join(f"<use href='#g' transform='translate({7 + 15.7 * (k % 20):.1f} {y + 17 + 15 * (k // 20)})'/>" for k in range(n)) + "</g>"
        y += 26 + 15 * rows + 14
    keys = "".join(f"<g transform='translate({8} {y + 12 + 23 * i})'><path d='{khatam(7)}' stroke-width='1.4' style='fill:{role(h if s == data.SERVED else h + '-soft')};stroke:{role(h)}'/></g>" + words(24, y + 16 + 23 * i, t, "small", "muted") for i, (s, h, t) in enumerate(((data.SERVED, "red", "ville desservie"), (data.PLANNED, "gold", "ouverture annoncée pour avril 2026"), (data.BY27, "green", "visée pour 2027, ouverture non trouvée"), (data.BY37, "sea", "visée pour 2037"))))
    variables = f'VAR __c = {PICK} VAR __l = SUMX ( FILTER ( ALL ( Continents ), ISBLANK ( __c ) || Continents[Continent] = __c ), Continents[Lignes] ) VAR __v = {of("")} VAR __s = COALESCE ( {of(f" && Villes[État] = {chr(34)}{data.SERVED}{chr(34)}")}, 0 )'
    return z.answer(330, 640, [(l1, "ink"), (l2, "red")], f"<defs><path id='g' d='{DIAMOND}' transform='scale(1.15)' stroke-width='1' style='fill:{role('sea-soft')};stroke:{role('sea')}'/></defs>" + blocks + keys + head, variables)


CARDS = {"Card réseau carte": globe(), "Card réseau routes": routes(), "Card réseau titre": title(),
         "Card plateau continents": svg(460, 44, f"<rect width='460' height='44' rx='10' style='fill:{role('tray')}'/>"),
         "Card source réseau": svg(1352, 16, words(0, 11, "Directions justes, distances comprimées. Routes droites : le plus court chemin depuis Casablanca. 99 destinations en 2023, 143 visées en 2037, comptées autrement que les lignes. Sources : Le360, Air Journal, Wikipédia, Natural Earth.", "cap", "muted"), "", BLEED)}
MEASURES = {"Continents": {"Nouvelles lignes": ("SUM ( Continents[Lignes] )", "#,0")}, "Villes": {"Distance": ("SUM ( Villes[Distance km] )", "#,0")}}
COLORS = {"Color état": z.native.pick([(f'SELECTEDVALUE ( Villes[État] ) = "{s}"', h) for s, h in list(LOOK.items())[:3]], "sea")}
NOTES = {"Distance": "Grand cercle depuis Casablanca, en km, arrondi à la dizaine. Calculé."}
CHECKS = [("Nouvelles lignes annoncées", "[Nouvelles lignes]", 106)]


def page(b, grid):
    from frame import picture
    from native import Native
    p = z.start(b, z.TABS[2], grid)
    picture(b, p, "Card réseau carte", BOX, "Carte centrée sur Casablanca, côtes seules, Maroc en une seule forme", 0)
    picture(b, p, "Card réseau routes", BOX, "Routes vers 24 villes : pleines si la ville est desservie, pointillées si elle est visée", 0)
    picture(b, p, "Card réseau titre", (44, 120, 330, 640), "Réponse : nouvelles lignes par continent et villes déjà desservies")
    picture(b, p, "Card plateau continents", (510, 820, 460, 44), "Choisir un continent", 0)
    z.pick(b, p, "continents", (514, 824, 452, 36), "Continents", "Continent", count=4, size=10)
    n, col = Native(b, p), lambda c: b.projection("Column", "Villes", c)
    n.table("villes", (1106, 120, 290, 744), [(col("Ville"), "Ville", 128, {"left": True}), (col("État"), "État", 100, {"left": True, "color": "Color état"}), (b.measure("Distance"), "km", 58)], (b.measure("Distance"), "Ascending"), "Villes nommées : état et distance depuis Casablanca")
    z.ledger(b, p, 4)
    picture(b, p, "Card source réseau", (44, 868, 1352, 16), "Méthode et sources")
    z.finish(b, p)
    return p
