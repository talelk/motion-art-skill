"""Rapport TAQA Morocco : quatre pages. Chacune pose une scène avec la réponse en titre, puis le détail sur fond blanc.

Le motif est le Q du logo : un anneau et sa barre. Il tourne dans le fond, devient la loupe de la carte et le rotor des turbines.
À importer après que report.py a mis les couleurs de TAQA Morocco à la place de celles du générateur.
"""
import json
from pathlib import Path

import system
from frame import picture, slicer
from kit import color, headline, open_table, section as titled
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import LENS, MAP, STEPS, YEARS, at

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, M, GAP, EDGE = 1440, 40, 40, 566
NAMES = ["Transformation", "Projets", "Centrale", "Résultats"]
Q = chr(34)
dec = lambda e: f'FORMAT ( {e}, "0.0", "fr-FR" )'
num = lambda e: f'FORMAT ( {e}, "#,0", "fr-FR" )'
signed = lambda e: f'FORMAT ( {e}, "+0.0;-0.0;0.0", "fr-FR" )'
pct = lambda e: f'FORMAT ( 100 * {e}, "0", "fr-FR" ) & " %"'

# Le courant : des points espacés de 5 qui suivent un tracé. La vapeur monte et s'efface.
system.MOTION = system.MOTION.replace("@media(", "@keyframes puff{from{transform:translate(0,0) scale(.5);opacity:.5}to{transform:translate(26px,-46px) scale(1.9);opacity:0}}.volt{animation:flow 14s linear infinite}.puff{transform-box:fill-box;transform-origin:50% 50%;animation:puff 5s linear infinite}@media(", 1).replace(".fly,.flow,.ping{", ".fly,.flow,.ping,.volt,.puff{")


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color nature": color([('SELECTEDVALUE ( Arrets[Nature] ) = "Révision mineure"', "warm-strong")], "ink"), "Color métier": color([], "sky"),
          "Color production": color([("SELECTEDVALUE ( Periodes[Période] ) = \"2025\"", "teal")], "subtle")}


# Éléments communs -------------------------------------------------------------
def volt(path, seconds=14, width=2.6, hue="volt", delay=0.0):
    return f"<path class='volt' d='{path}' pathLength='100' stroke-dasharray='.01 4.99' stroke-linecap='round' style='fill:none;stroke:{role(hue)};animation-duration:{seconds}s;animation-delay:-{delay}s' stroke-width='{width}'/>"


def ring(r, width, dash, seconds, reverse=False, opacity=1.0):
    return f"<g class='turn' style='animation-duration:{seconds}s{';animation-direction:reverse' if reverse else ''}'><circle r='{r}' pathLength='100' stroke-dasharray='{dash}' stroke-width='{width}' opacity='{opacity}'/></g>"


def stage():
    """Fond commun : le Q du logo en grand, qui tourne lentement, et la ligne électrique au pied. Aucun filtre ne le change, il ne redémarre donc jamais."""
    foot = f"M0 {EDGE}H{W}"
    return svg(W, 600, f"""<defs><linearGradient id='sky' x1='0' y1='0' x2='1' y2='.42'><stop offset='.1' style='stop-color:{role('deep')}'/><stop offset='.62' style='stop-color:{role('blue')}'/><stop offset='1' style='stop-color:{role('lagoon')}'/></linearGradient>
<radialGradient id='halo'><stop offset='0' style='stop-color:{role('sky')};stop-opacity:.4'/><stop offset='1' style='stop-color:{role('sky')};stop-opacity:0'/></radialGradient>
<linearGradient id='wire' gradientUnits='userSpaceOnUse' x1='0' y1='0' x2='{W}' y2='0'><stop offset='0' style='stop-color:{role('sky')}'/><stop offset='1' style='stop-color:{role('volt')}'/></linearGradient><clipPath id='in'><path d='M0 0H{W}V{EDGE}H0Z'/></clipPath></defs>
<rect width='{W}' height='{EDGE}' fill='url(#sky)'/><g clip-path='url(#in)'><circle cx='985' cy='320' r='460' fill='url(#halo)'/>
<g transform='translate(985 320)' style='fill:none;stroke:{role('coast')}' opacity='.2'>{ring(430, 26, '46 4 46 4', 160)}{ring(380, 1.5, '1 1', 220, True)}{ring(340, 12, '22 3 22 3 47 3', 120, True)}<path d='M256 256L470 470' stroke-width='26'/></g></g>
<path d='{foot}' stroke='url(#wire)' stroke-width='6'/>{volt(foot, 22, 4, 'white')}""")


def mark():
    """Le logo, depuis les tracés vectoriels du site."""
    x, y, w, h = LOGO["rect"]
    return f"<g transform='translate({M} 20) scale(.98)' style='fill:{role('white')}'>" + "".join(f"<path d='{d}'/>" for d in LOGO["paths"]) + "".join(f"<polygon points='{p}'/>" for p in LOGO["polygons"]) + f"<rect x='{x}' y='{y}' width='{w}' height='{h}'/></g>"


def chrome(note):
    return mark() + words(116, 36, "TAQA Morocco", "lead", "white", True) + words(116, 54, "Maquette non officielle", "small", "on-blue") + words(W - M, 43, note, "small", "on-blue", anchor="end")


def title(y, one, two, three):
    """La réponse en deux lignes, puis une précision. Tout est calculé."""
    return headline(M, y, [(one, "white"), (two, "volt")], three, 32, "on-blue")


def scene(body, note, variables="", defs=""):
    return svg(W, 600, f"<defs>{defs}</defs>{chrome(note)}{body}", variables)


section = lambda x, y, w, text, note=None: titled(x, y, w, text, note, rule="teal")


def foot(source):
    return words(M, 284, source, "cap", "muted")


def stat(x, y, value, unit, label):
    return f"<text x='{x - 2}' y='{y}' class='hero' style='fill:{role('white')};font-size:50px'>{value}<tspan class='num' dx='7'>{unit}</tspan></text>" + words(x, y + 24, label, "body", "on-blue")


# Transformation : le plateau ----------------------------------------------------
U, V, X0, Y0 = 38, 19, 985, 172  # demi-largeur et demi-hauteur d'une case, coin du fond


def at_iso(i, j, h=0):
    return X0 + U * (i - j), Y0 + V * (i + j) - h


def poly(points, fill, extra=""):
    return f"<path d='M{'L'.join(f'{x:.0f} {y:.0f}' for x, y in points)}Z' style='fill:{role(fill) if fill in TOKENS['Light'] else fill}'{extra}/>"


def block(i, j, w, d, h, hue, z=0):
    """Volume en perspective : deux faces et un toit, ombrés par-dessus une seule couleur."""
    a, b, c, e = (i, j), (i + w, j), (i + w, j + d), (i, j + d)
    face = lambda p, q: [at_iso(*p, z), at_iso(*q, z), at_iso(*q, z + h), at_iso(*p, z + h)]
    top = [at_iso(*p, z + h) for p in (a, b, c, e)]
    return poly(face(e, c), hue) + poly(face(c, b), hue) + poly(face(c, b), "deep", " opacity='.42'") + poly(top, hue) + poly(top, "white", " opacity='.3'")


def tank(i, j, r, h, hue, cap="white"):
    """Cylindre : cuve ou cheminée."""
    (x, y), rx = at_iso(i, j), r * U * 1.25
    ry = rx / 2
    return (f"<path d='M{x - rx:.1f} {y - h:.1f}V{y:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {x + rx:.1f} {y:.1f}V{y - h:.1f}Z' style='fill:{role(hue)}'/><path d='M{x:.1f} {y - h:.1f}V{y + ry:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {x + rx:.1f} {y:.1f}V{y - h:.1f}Z' style='fill:{role('deep')}' opacity='.26'/>"
            f"<ellipse cx='{x:.1f}' cy='{y - h:.1f}' rx='{rx:.1f}' ry='{ry:.1f}' style='fill:{role(cap)}'/>")


def steam(i, j, h, n=3, size=7):
    x, y = at_iso(i, j, h + 4)
    return "".join(f"<circle class='puff' cx='{x:.0f}' cy='{y:.0f}' r='{size}' style='fill:{role('white')};animation-delay:-{k * 5 / n:.1f}s'/>" for k in range(n))


def mill(i, j, h=78, seconds=5.0, blade=30):
    (x, y), (_, top) = at_iso(i, j), at_iso(i, j, h)
    blades = "".join(f"<path d='M-1.6 0L-.6 {-blade}L.8 {-blade}L2.6 -5Z' transform='rotate({a})'/>" for a in (0, 120, 240))
    return f"<path d='M{x - 2:.0f} {y:.0f}L{x - 1:.0f} {top:.0f}H{x + 1:.0f}L{x + 2:.0f} {y:.0f}Z' style='fill:{role('ice')}'/><g transform='translate({x:.0f} {top:.0f})' style='fill:{role('white')}'><g class='turn' style='animation-duration:{seconds}s'>{blades}</g><circle r='3'/></g>"


def panel(i, j):
    low, high = 3, 15
    q = [at_iso(i, j, high), at_iso(i + 1.15, j, high), at_iso(i + 1.15, j + .62, low), at_iso(i, j + .62, low)]
    mid = [tuple((a + b) / 2 for a, b in zip(q[k], q[(k + 1) % 4])) for k in range(4)]
    return poly(q, "blue", f" stroke='{TOKENS['Light']['ice']}' stroke-width='1'") + "".join(f"<path d='M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}' style='stroke:{role('ice')}' stroke-width='.7'/>" for a, b in ((mid[0], mid[2]), (mid[1], mid[3])))


def pylon(i, j, h=66):
    x, y = at_iso(i, j)
    return f"<path d='M{x - 8:.0f} {y:.0f}L{x - 2:.0f} {y - h + 14:.0f}V{y - h:.0f}H{x + 2:.0f}V{y - h + 14:.0f}L{x + 8:.0f} {y:.0f}M{x - 6:.0f} {y - 14:.0f}L{x + 4:.0f} {y - 34:.0f}M{x + 6:.0f} {y - 14:.0f}L{x - 4:.0f} {y - 34:.0f}M{x - 14:.0f} {y - h + 14:.0f}H{x + 14:.0f}M{x - 9:.0f} {y - h + 4:.0f}H{x + 9:.0f}' style='fill:none;stroke:{role('white')}' stroke-width='1.6' stroke-linejoin='round'/>"


def wire(points, h=52):
    ps = [at_iso(*p, h) for p in points]
    return f"M{ps[0][0]:.0f} {ps[0][1]:.0f}" + "".join(f"Q{(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2 + 14:.0f} {b[0]:.0f} {b[1]:.0f}" for a, b in zip(ps, ps[1:]))


def ground(*points):
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in (at_iso(*p) for p in points))


def ghost(i, j, label):
    """Terrain réservé, tant que la famille n'est pas affichée."""
    q, (x, y) = [at_iso(a, b) for a, b in ((i + .35, j + .35), (i + 3.65, j + .35), (i + 3.65, j + 3.65), (i + .35, j + 3.65))], at_iso(i + 2, j + 2)
    return poly(q, "none", f" stroke='{TOKENS['Light']['coast']}' stroke-dasharray='5 5' opacity='.75'") + words(f"{x:.0f}", f"{y + 4:.0f}", label, "small", "on-blue", anchor="middle")


COAL = ("".join(tank(i, .55, .13, h, "ice") + steam(i, .55, h) for i, h in ((.9, 92), (2.2, 100), (3.5, 92))) + "".join(block(.3 + .62 * k, 1.15, .5, 1.1, 44 if k < 4 else 52, "coal") for k in range(6))
        + block(.3, 2.5, 3.6, .7, 18, "subtle") + "".join(f"<path d='M{at_iso(.5 + .56 * k, 3.2, 5)[0]:.0f} {at_iso(.5 + .56 * k, 3.2, 5)[1]:.0f}l12 6v7l-12 -6z' style='fill:{role('volt')}' opacity='.9'/>" for k in range(6)))
GAS = "".join(tank(i + .9, .7, .1, 66, "ice") + steam(i + .9, .7, 66, 2, 5) + block(i, 1.0, 1.2, 1.3, 32, "sky") + block(i + .15, 2.3, .9, .5, 14, "ice") for i in (5.4, 7.2)) + "".join(tank(i, 3.6, .36, 20, "ice") for i in (5.9, 7.0, 8.1))
GREEN = "".join(mill(i, j, h, s) for i, j, h, s in ((.8, 5.2, 84, 5.2), (2.4, 5.3, 80, 4.3), (3.7, 5.9, 74, 4.8), (.7, 6.9, 78, 4.6))) + "".join(panel(i, j) for j in (6.9, 7.8) for i in (1.5, 2.8)) + panel(.2, 7.8) + mill(2.1, 8.75, 64, 5.6, 25)
_sea = [at_iso(*p) for p in ((5, 7.3), (9, 7.3), (9, 9), (5, 9))]
WATER = (poly(_sea, "sky") + "".join(volt(ground((5.1, j), (8.9, j)), 30, 2, "white", k * 3) for k, j in enumerate((7.7, 8.2, 8.7))) + block(7.7, 5.3, 1.0, 1.3, 22, "ice") + tank(5.7, 5.7, .42, 24, "white", "sky") + tank(6.8, 5.7, .42, 24, "white", "sky") + tank(6.2, 6.7, .42, 20, "white", "sky")
         + f"<path d='{ground((8.2, 8.1), (8.2, 6.7))}' style='fill:none;stroke:{role('white')}' stroke-width='4' stroke-linecap='round'/>" + "".join(pylon(4.5, j) for j in (5.3, 7.0, 8.7)) + f"<path d='{wire(((4.5, 5.3), (4.5, 7.0), (4.5, 8.7)))}' style='fill:none;stroke:{role('white')}' stroke-width='1'/>" + volt(wire(((4.5, 5.3), (4.5, 7.0), (4.5, 8.7))), 9))
HUB = block(4.15, 4.15, .7, .7, 12, "volt")
_slab = [at_iso(*p) for p in ((0, 0), (9, 0), (9, 9), (0, 9))]
PLATE = (poly([_slab[3], _slab[2], (_slab[2][0], _slab[2][1] + 14), (_slab[3][0], _slab[3][1] + 14)], "coast") + poly([_slab[2], _slab[1], (_slab[1][0], _slab[1][1] + 14), (_slab[2][0], _slab[2][1] + 14)], "lagoon") + poly(_slab, "ground", f" stroke='{TOKENS['Light']['coast']}' stroke-width='1.5'")
         + f"<path d='{ground((4.5, 0), (4.5, 9))}{ground((0, 4.5), (9, 4.5))}' style='fill:none;stroke:{role('blue')}' stroke-width='15'/>")
CABLES = [(1, ((2.1, 3.2), (2.1, 4.5), (4.5, 4.5))), (2, ((6.8, 2.9), (6.8, 4.5), (4.5, 4.5))), (3, ((2.2, 7.0), (2.2, 4.8), (4.5, 4.8)))]
_tag = lambda x, y, name, value, anchor="start": words(x, y, name, "small", "on-blue", anchor=anchor) + words(x, y + 22, value, "lead", "white", True, anchor)
LABELS = {1: _tag(900, 100, "Charbon, en service", "2,0 GW", "end"), 2: _tag(1262, 206, "Gaz, Tahaddart", "environ 1,8 GW"), 3: _tag(672, 430, "Éolien et solaire", "environ 4,8 GW", "end"), 4: _tag(1190, 486, "Dessalement et ligne HVDC", "900 Mm³ par an, 3 GW")}


def built(k, art, spot=None):
    live = f"<g class='up' style='animation-delay:{.15 * k:.2f}s'>{art}</g><g class='fade' style='animation-delay:{.5 + .15 * k:.2f}s'>{LABELS[k]}</g>"
    return when(f"__p >= {k}", live, ghost(*spot) if spot else "")


_rank = lambda r: f"IF ( __p >= {r}, SUMX ( FILTER ( Technologies, Technologies[Rang] = {r} ), Technologies[MW 2030] ), 0 )"
_mix = lambda r: f"372 * DIVIDE ( __t{r}, __gw )"
ISLAND = scene(f"""{PLATE}{built(1, COAL)}{built(2, GAS, (5, 0, "Gaz"))}{"".join(when(f"__p >= {k}", f"<path d='{ground(*c)}' style='fill:none;stroke:{role('volt')}' stroke-opacity='.35' stroke-width='3'/>" + volt(ground(*c), 10, 3.4)) for k, c in CABLES)}{HUB}{built(3, GREEN, (0, 5, "Éolien et solaire"))}{built(4, WATER, (5, 5, "Eau et réseau"))}
{title(130, '__line1', '__line2', '__line3')}{words(M, 252, "Ajouter une famille de projets", "small", "on-blue")}{box(M, 262, 372, 78, "tray", "tile")}
<g class='up' style='animation-delay:.34s'>{stat(M, 412, T(dec('DIVIDE ( __gw, 1000 )')), "GW", "de capacité électrique")}{stat(M + 206, 412, T(pct('DIVIDE ( __t1, __gw )').replace(' & " %"', '')), "%", "de charbon dans ce total")}</g>
<g class='wide' style='animation-delay:.5s'>{box(M, 468, N(_mix(1)), 14, "coal", 0)}{box(N(f"{M} + {_mix(1)}"), 468, N(_mix(2)), 14, "sky", 0)}{box(N(f"{M} + {_mix(1)} + {_mix(2)}"), 468, N(_mix(3)), 14, "volt", 0)}</g>
{"".join(f"<circle cx='{x + 5}' cy='500' r='5' style='fill:{role(c)}'/>" + words(x + 16, 504, f"{t} " + T(pct(f"DIVIDE ( __t{r}, __gw )")), "small", "on-blue") for r, x, c, t in ((1, M, "coal", "Charbon"), (2, M + 124, "sky", "Gaz"), (3, M + 224, "volt", "Renouvelable")))}""",
               "Cible 2030, projets à 100 %",
               f'VAR __p = [Pas] VAR __t1 = {_rank(1)} VAR __t2 = {_rank(2)} VAR __t3 = {_rank(3)} VAR __gw = [Capacité affichée] VAR __x = {dec("[Multiple]")} '
               f'VAR __line1 = SWITCH ( __p, 1, "Aujourd\'hui, 2,0 GW,", 2, "Avec le gaz, " & {dec("DIVIDE ( __gw, 1000 )")} & " GW,", 3, "Avec le renouvelable, " & {dec("DIVIDE ( __gw, 1000 )")} & " GW,", "En 2030, " & {dec("DIVIDE ( __gw, 1000 )")} & " GW," ) '
               'VAR __line2 = SWITCH ( __p, 1, "tout au charbon.", 4, "plus l\'eau et le réseau.", __x & " fois la capacité actuelle." ) '
               'VAR __line3 = SWITCH ( __p, 1, "Six unités à Jorf Lasfar.", 2, "Tahaddart : 400 MW repris, environ 1 400 MW à construire.", 3, "Le charbon passe sous le quart de la capacité.", __x & " fois la capacité actuelle, au terme du programme." ) ')
_tw = lambda r: f"SUMX ( FILTER ( ALL ( Technologies ), Technologies[Rang] = {r} ), Technologies[MW 2030] )"
_bar = lambda y, parts, delay: "".join(f"<g class='wide' style='animation-delay:{delay + .12 * k:.2f}s'>" + box(N(f"{M} + {' + '.join(f'0.0475 * {_tw(q)}' for q in parts[:k]) or '0'}"), y, N(f"0.0475 * {_tw(r)} - 2"), 30, {1: "coal", 2: "sky", 3: "teal"}[r], "bar") + "</g>" for k, r in enumerate(parts))
CAPACITY = svg(W, 290, section(M, 22, 420, "La capacité multipliée par 4", "GW") + words(M, 62, "Aujourd'hui", "small", "muted") + _bar(72, (1,), 0) + words(M + 104, 93, T(dec(f"DIVIDE ( {_tw(1)}, 1000 )")), "title", "ink", True)
               + words(M, 138, "Cible 2030", "small", "muted") + _bar(148, (1, 2, 3), .2) + "".join(f"<circle cx='{x + 5}' cy='204' r='5' style='fill:{role(c)}'/>" + words(x + 16, 208, t + " " + T(dec(f"DIVIDE ( {_tw(r)}, 1000 )")), "body") for r, x, c, t in ((1, M, "coal", "Charbon"), (2, M + 116, "sky", "Gaz"), (3, M + 206, "teal", "Renouvelable")))
               + words(M, 240, T(f'"Total " & {dec("DIVIDE ( SUMX ( ALL ( Technologies ), Technologies[MW 2030] ), 1000 )")} & " GW, dont " & {pct("DIVIDE ( " + _tw(3) + ", SUMX ( ALL ( Technologies ), Technologies[MW 2030] ) )")} & " de renouvelable."'), "body", "muted")
               + section(M + 480, 22, 400, "À quoi sert le renouvelable", "GW prévus") + section(M + 940, 22, 420, "143 milliards de dirhams", "par métier, Md DH") + line(M + 460, 12, M + 460, 262) + line(M + 920, 12, M + 920, 262)
               + foot("Sources : présentations du 1er avril (page 5) et du 17 septembre 2026 (page 12). Capacités arrondies, à 100 % des projets ; TAQA Morocco détient 42,5 % des sociétés de projet en consortium. Ordre d'affichage, pas un calendrier."))

# Projets : la carte et la loupe ---------------------------------------------------
LX, LY, LR = LENS
ON = "CONTAINSSTRING ( __jobs, Projets[Métier] )"
_south, _north = at(27.15, -13.2), at(33.45, -7.75)
HVDC = f"M{_south[0]} {_south[1]}C{_south[0] + 92} {_south[1] - 34} {_north[0] - 34} {_north[1] + 118} {_north[0]} {_north[1]}"
_s1, _s2 = at(34.35, -6.45), at(32.7, -7.1)
SEBOU = f"M{_s1[0]} {_s1[1]}Q{_s1[0] + 26} {(_s1[1] + _s2[1]) / 2} {_s2[0]} {_s2[1]}"
_focus = at(35.6, -5.78)
_farm = [at(la, lo) for la, lo in ((25.9, -14.2), (25.3, -14.55), (24.7, -14.75), (24.1, -15.3))]
GROUND = svg(W, 600, f"""<defs><clipPath id='eye'><circle cx='{LX}' cy='{LY}' r='{LR}'/></clipPath><radialGradient id='sea'><stop offset='0' style='stop-color:{role('blue')}'/><stop offset='1' style='stop-color:{role('deep')}'/></radialGradient></defs>
<path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='6' opacity='.3' stroke-linejoin='round'/><path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='1' stroke-linejoin='round'/>
<circle cx='{_focus[0]}' cy='{_focus[1]}' r='20' style='fill:none;stroke:{role('white')}' stroke-width='2'/><path d='M{_focus[0] + 5} {_focus[1] - 19}L{LX - 46} {LY - LR + 4}M{_focus[0] + 5} {_focus[1] + 19}L{LX - 130} {LY + LR - 46}' style='fill:none;stroke:{role('white')}' stroke-dasharray='3 5' opacity='.6'/>
<g clip-path='url(#eye)'><circle cx='{LX}' cy='{LY}' r='{LR}' fill='url(#sea)'/><path d='{MAP['north']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='1.5' stroke-linejoin='round'/></g>
<path d='M{LX + 139} {LY + 139}L{LX + 190} {LY + 190}' style='stroke:{role('white')}' stroke-width='20'/><circle cx='{LX}' cy='{LY}' r='{LR + 6}' style='fill:none;stroke:{role('white')}' stroke-width='12'/><g transform='translate({LX} {LY})' style='fill:none;stroke:{role('volt')}'>{ring(LR + 6, 3, '8 42 8 42', 18)}</g>""")
_dim = lambda job: S(f'IF ( CONTAINSSTRING ( __jobs, "{job}" ), "1", ".16" )')
_seen = S(f'IF ( {ON}, "1", ".2" )')
_hue = S('SWITCH ( Projets[Métier], ' + ", ".join(f'"{k}", "{role(v)}"' for k, v in (("Dessalement", "volt"), ("Gaz", "sky"), ("Renouvelable", "white"))) + f', "{role("ice")}" )')
_name = lambda x, y, job, a, b, anchor="end": f"<g opacity='{_dim(job)}'>{words(x, y, a, 'small', 'white', True, anchor)}{words(x, y + 15, b, 'small', 'on-blue', anchor=anchor)}</g>"
_one = lambda x, y, a, b: f"<g opacity='{_dim('Dessalement')}'><text x='{x:.0f}' y='{y:.0f}' text-anchor='end' class='small b' style='fill:{role('white')}'>{a}<tspan dx='6' style='font-weight:400;fill:{role('on-blue')}'>{b}</tspan></text></g>"
_p = lambda la, lo: at(la, lo)
_mill = lambda x, y, s: f"<g transform='translate({x} {y})' style='fill:{role('white')}'><path d='M-1 0L-.6 24H.6L1 0Z'/><g class='turn' style='animation-duration:{s}s'>" + "".join(f"<path d='M-.8 0L0 -12L1 0Z' transform='rotate({a})'/>" for a in (0, 120, 240)) + "</g></g>"
PLACES = scene(f"""<g opacity='{_dim("Réseau")}'><path class='draw' d='{HVDC}' pathLength='100' stroke-dasharray='100' style='fill:none;stroke:{role('volt')}' stroke-width='3' stroke-opacity='.55'/>{volt(HVDC, 12, 4.4, "white")}<circle cx='{_south[0]}' cy='{_south[1]}' r='5' style='fill:{role('white')}'/><circle cx='{_north[0]}' cy='{_north[1]}' r='5' style='fill:{role('white')}'/></g>
<g opacity='{_dim("Transfert")}'><path d='{SEBOU}' style='fill:none;stroke:{role('sky')}' stroke-width='6' stroke-linecap='round'/>{volt(SEBOU, 24, 2.6, "white")}</g><g opacity='{_dim("Renouvelable")}'>{"".join(_mill(x, y - 18, 4 + .5 * k) for k, (x, y) in enumerate(_farm))}</g>
{each('FILTER ( ALL ( Projets ), NOT ISBLANK ( Projets[Carte x] ) && ISBLANK ( Projets[Loupe x] ) && Projets[Métier] = "Dessalement" )', f"<circle class='pop' cx='{N('Projets[Carte x]')}' cy='{N('Projets[Carte y]')}' r='{N('4 + 0.026 * Projets[Taille]')}' opacity='{_seen}' style='fill:{role('volt')};stroke:{role('deep')};{after('0.2 + 0.1 * Projets[Ordre]')}' stroke-width='1.5'/>")}
{each('FILTER ( ALL ( Projets ), NOT ISBLANK ( Projets[Loupe x] ) )', f"<g opacity='{_seen}'><circle class='pop' cx='{N('Projets[Loupe x]')}' cy='{N('Projets[Loupe y]')}' r='10' style='fill:{_hue};stroke:{role('deep')};{after('0.3 + 0.1 * Projets[Ordre]')}' stroke-width='2'/>" + words(N("Projets[Loupe x] + 17"), N("Projets[Loupe y] - 1"), T('SWITCH ( Projets[Projet], "Parc éolien de Boujmil, phase 1", "Boujmil", "Tahaddart 1, reprise", "Tahaddart 1", Projets[Projet] )'), "small", "white", True) + words(N("Projets[Loupe x] + 17"), N("Projets[Loupe y] + 13"), T(f'{num("Projets[Taille]")} & IF ( Projets[Métier] = "Dessalement", " Mm³/an", " MW" )'), "small", "on-blue") + "</g>")}
{words(LX + 12, LY - 78, "Tanger", "small", "on-blue")}{words(LX, LY + LR + 34, "Le Nord à la loupe, positions indicatives", "small", "on-blue", anchor="middle")}
<circle class='ping' cx='{_p(33.1, -8.63)[0]}' cy='{_p(33.1, -8.63)[1]}' r='9' style='fill:none;stroke:{role('white')}' stroke-width='1.5'/><circle cx='{_p(33.1, -8.63)[0]}' cy='{_p(33.1, -8.63)[1]}' r='5' style='fill:{role('white')};stroke:{role('coal')}' stroke-width='2.5'/>{words(_p(33.1, -8.63)[0] - 26, _p(33.1, -8.63)[1] - 2, "Jorf Lasfar", "small", "white", True, "end")}{words(_p(33.1, -8.63)[0] - 26, _p(33.1, -8.63)[1] + 13, "2 056 MW en service", "small", "on-blue", anchor="end")}
{_name(_p(29.72, -9.95)[0] - 18, _p(29.72, -9.95)[1] - 14, "Dessalement", "Souss-Massa", "350 Mm³/an")}{_one(_p(29.1, -10.35)[0] - 13, _p(29.1, -10.35)[1] + 2, "Guelmim", "50 Mm³/an")}{_one(_p(28.48, -11.33)[0] - 13, _p(28.48, -11.33)[1] + 6, "Tan-Tan", "50 Mm³/an")}{_name(_p(35.12, -3.02)[0] - 2, _p(35.12, -3.02)[1] + 26, "Dessalement", "Oriental", "300 Mm³/an", "middle")}
{_name(_south[0] + 12, _south[1] + 8, "Réseau", "Ligne HVDC", "3 000 MW, 1 400 km", "start")}{_name(_farm[1][0] + 26, _farm[2][1] - 16, "Renouvelable", "Éolien du Sud", "1 200 MW", "start")}{_name(_s1[0] + 22, _s2[1] + 2, "Transfert", "Sebou, Oum Er-Rbia", "800 Mm³/an", "start")}
{title(130, '__line1', '__line2', '__line3')}{words(M, 252, "Métier", "small", "on-blue")}{box(M, 262, 408, 78, "tray", "tile")}<g class='up' style='animation-delay:.34s'>{stat(M, 412, I("__n"), "", T('IF ( __n = 1, "projet suivi", "projets suivis" )'))}{when("NOT ISBLANK ( __md )", stat(M + 150, 412, T(dec("__md")), "Md DH", "d'investissements associés"))}</g>""",
               "Avancement publié le 17 septembre 2026",
               'VAR __job = SELECTEDVALUE ( Metiers[Métier], "" ) VAR __jobs = IF ( __job = "", CONCATENATEX ( ALL ( Metiers ), Metiers[Métier], "|" ), __job ) VAR __n = [Nombre de projets] VAR __md = [Investissement] VAR __unit = SELECTEDVALUE ( Metiers[Unité], "" ) VAR __live = COUNTROWS ( FILTER ( Projets, Projets[Niveau] = 5 ) ) VAR __offers = 0 + COUNTROWS ( FILTER ( Projets, Projets[Niveau] = 3 ) ) '
               f'VAR __line1 = SWITCH ( __job, "", __n & " projets, du Nord au Sud,", "Dessalement", "Cinq stations d\'eau de mer,", "Gaz", "Tahaddart, au gaz naturel,", "Hydrogène", "Hydrogène vert, au Sud,", "Renouvelable", "Trois projets éoliens et solaires,", "Réseau", "Une ligne du Sud au Centre,", "Du Sebou à l\'Oum Er-Rbia," ) '
               f'VAR __line2 = IF ( __job = "", IF ( __live = 1, "un en construction.", __live & " en construction." ), {num("[Capacité projet]")} & " " & __unit & "." ) '
               'VAR __line3 = IF ( __job = "", __offers & " autres ont déjà reçu des offres.", IF ( NOT ISBLANK ( __live ), "Boujmil doit produire dès le second semestre 2027.", IF ( __offers = 0, "Aucune offre de construction annoncée à ce stade.", IF ( __offers = 1, "Un projet a reçu des offres.", __offers & " projets ont reçu des offres." ) ) ) ) ')
WORKS = svg(W, 290, section(M, 22, 900, "Où en est chaque projet", "taille en MW ou en millions de m³ par an") + section(M + 960, 22, 400, "Investissements associés", "milliards de dirhams") + line(M + 940, 12, M + 940, 262)
            + foot("Sources : présentations du 17 septembre (p. 12 et 13) et du 1er avril 2026 (p. 5 et 7), communiqué du 3 novembre. Étapes : accord, études, offres, contrats, chantier. Investissements du programme à 100 %. Transfert d'eau : 800 Mm³ page 13, 1 200 page 12."))
PW, PH = 110, 18
PIPS = svg(PW, PH, "".join(f"<g class='pop' style='animation-delay:{.08 * k:.2f}s'>" + box(22 * k + 1, 5, 18, 8, tone(f"[Étape atteinte] > {k}", "teal", "line"), 4) + "</g>" for k in range(5)), test="NOT ISBLANK ( [Capacité projet] )")

# Centrale : six rotors ------------------------------------------------------------
_vane = "".join(f"<path d='M-2 -19L-5 -46Q0 -50 6 -46L2 -19Z' transform='rotate({a})'/>" for a in range(0, 360, 20))
_ux = {1: 586, 2: 742, 3: 586, 4: 742, 5: 1085, 6: 1245}
_uy = {1: 224, 2: 224, 3: 388, 4: 388, 5: 306, 6: 306}


def rotor(u):
    """Le Q du logo devient un rotor. Une révision mineure se voit en orange, au ralenti. Une inspection garde la couleur de l'unité."""
    x, y, r = _ux[u], _uy[u], 58
    stop = f'MINX ( FILTER ( Arrets, Arrets[Unité] = {u} ), Arrets[Nature] )'
    days = f"SUMX ( FILTER ( Arrets, Arrets[Unité] = {u} ), Arrets[Durée] )"
    hue = lambda a, b: S(f'IF ( __s{u} = "Révision mineure", "{role(a)}", "{role(b)}" )')
    return (f"VAR __s{u} = {stop} VAR __d{u} = {days} ",
            f"<g transform='translate({x} {y})'><circle r='{r + 5}' style='fill:{role('deep')};stroke:{hue('warm', 'sky')}' stroke-width='6'/><path d='M{r * .75:.0f} {r * .75:.0f}L{r * 1.12:.0f} {r * 1.12:.0f}' style='stroke:{hue('warm', 'sky')}' stroke-width='9'/>"
            f"<g class='turn' style='fill:{hue('warm', 'ice')};animation-duration:{S(f'IF ( __s{u} = {Q}Révision mineure{Q}, {Q}26{Q}, {Q}{3 + .2 * u:.1f}{Q} )')}s'><use href='#vane'/></g><circle r='17' style='fill:{role('white')}'/><text y='6' text-anchor='middle' class='title'>{u}</text></g>"
            + when(f"NOT ISBLANK ( __s{u} )", words(x, y + 82, T(f'IF ( __s{u} = "Révision mineure", "Révision", "Inspection" ) & IF ( ISBLANK ( __d{u} ), "", " " & __d{u} & " j" )'), "small", S(f'IF ( __s{u} = "Révision mineure", "{role("warm")}", "{role("white")}" )'), True, "middle")))


_rot = [rotor(u) for u in range(1, 7)]


def hall(x, w, name, size, measure, y=142, h=356):
    """Un groupe d'unités : son taux publié, en grand, et la jauge du temps disponible."""
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{RADIUS['panel']}' style='fill:{role('deep')};stroke:{role('coast')}' fill-opacity='.42' stroke-opacity='.5'/>" + words(x + 18, y - 34, name, "title", "white") + words(x + 18, y - 14, size, "small", "on-blue")
            + f"<text x='{x + w - 16}' y='{y - 14}' text-anchor='end' class='num' style='fill:{role('volt')}'>{T(dec(measure))} %</text>" + box(x + 18, y + h - 20, w - 36, 6, "tray", 3) + "<g class='wide' style='animation-delay:.4s'>" + box(x + 18, y + h - 20, N(f"{w - 36} * DIVIDE ( {measure}, 100 )"), 6, "volt", 3) + "</g>")


HALL = scene(f"""{hall(502, 324, "Unités 1 à 4", "1 356 MW", "[Disponibilité 1 à 4]")}{hall(1000, 330, "Unités 5 et 6", "700 MW", "[Disponibilité 5 et 6]")}
<path d='M826 320H1000' style='stroke:{role('volt')}' stroke-opacity='.35' stroke-width='3'/>{volt("M826 320H1000", 16, 3.6)}{volt("M1330 320H1440", 24, 3.6)}{volt("M0 540H1440", 30, 2)}{"".join(b for _, b in _rot)}
<g class='up' style='animation-delay:.5s'><rect x='849' y='284' width='128' height='72' rx='{RADIUS['tile']}' style='fill:{role('tray')};stroke:{role('volt')}'/><text x='913' y='316' text-anchor='middle' class='lead b' style='fill:{role('white')}'>{I("[Production]")} GWh</text>{words(913, 338, "produits", "small", "on-blue", anchor="middle")}</g>
{title(130, '__line1', '__line2', '__line3')}{words(M, 252, "Période", "small", "on-blue")}{box(M, 262, 408, 44, "tray", "tile")}<g class='up' style='animation-delay:.34s'>{stat(M, 384, T(dec("[Disponibilité]")), "%", "de disponibilité globale")}{stat(M + 220, 384, T(dec("100 * [Taux utilisation]")), "%", "de la production maximale")}</g>
{words(M, 452, T("__note1"), "body", "white")}{words(M, 472, T("__note2"), "body", "on-blue")}""", "Jorf Lasfar, 2 056 MW",
             "".join(v for v, _ in _rot) + 'VAR __when = SELECTEDVALUE ( Periodes[Période], "2025" ) VAR __j = [Jours équivalents] '
             f'VAR __line1 = "Disponible à " & {dec("[Disponibilité]")} & " %," VAR __line2 = "soit " & {num("__j")} & " jours d\'arrêt." VAR __line3 = "Moyenne par unité, en équivalent, " & IF ( __when = "S1 2026", "au premier semestre 2026.", "sur l\'année " & __when & "." ) '
             'VAR __rev = CONCATENATEX ( FILTER ( Arrets, Arrets[Nature] = "Révision mineure" ), "" & Arrets[Unité], " et ", Arrets[Unité], ASC ) VAR __ins = COUNTROWS ( FILTER ( Arrets, Arrets[Nature] = "Inspection" ) ) '
             'VAR __note1 = IF ( __rev = "", "Programme des arrêts absent des documents utilisés.", "Révision mineure de 25 jours : unité " & __rev & "." ) VAR __note2 = IF ( ISBLANK ( __ins ), "", IF ( __ins = 1, "Une inspection programmée.", __ins & " inspections programmées." ) ) ',
             f"<g id='vane'>{_vane}</g>")
PER = 'FILTER ( ALL ( Periodes ), Periodes[Période] <> "S1 2026" )'
_ax, _ay = "( 70 + 116 * Periodes[Rang] )", lambda c: f"( 236 - 18 * ( Periodes[{c}] - 89 ) )"


def curve(column, hue, wide):
    pts = each(PER, S('IF ( Periodes[Période] = "2022", "M", "L" )') + N(_ax) + " " + N(_ay(column)), "Periodes[Période]")
    return f"<path class='draw' d='{pts}' pathLength='100' stroke-dasharray='100' style='fill:none;stroke:{role(hue)}' stroke-width='{wide}' stroke-linejoin='round'/>" + each(PER, f"<circle class='pop' cx='{N(_ax)}' cy='{N(_ay(column))}' r='4' style='fill:{role(hue)}'/>")


RATES = svg(W, 290, section(M, 22, 440, "Disponibilité par an", "en %, échelle de 89 à 98") + "".join(line(70, 236 - 18 * k, 418, 236 - 18 * k) for k in (1, 4, 7)) + "".join(words(M + 18, 240 - 18 * k, str(89 + k), "cap", "muted", anchor="end") for k in (1, 4, 7))
            + curve("Unités 1 à 4", "sky", 2) + curve("Unités 5 et 6", "subtle", 2) + curve("Globale", "blue", 3.5) + each(PER, words(N(_ax), 258, T("Periodes[Période]"), "cap", "muted", anchor="middle"))
            + each('FILTER ( ALL ( Periodes ), Periodes[Période] = "2025" )', "".join(words(430, N(_ay(c) + f" + {dy}"), T(f'{Q}{t} : {Q} & {dec(f"Periodes[{c}]")}'), "small", h, True) for c, t, h, dy in (("Unités 1 à 4", "1 à 4", "blue", 0), ("Globale", "globale", "ink", 6), ("Unités 5 et 6", "5 et 6", "muted", 8))))
            + section(M + 520, 22, 380, "Les arrêts de la période") + section(M + 960, 22, 400, "Production annuelle", "GWh") + line(M + 490, 12, M + 490, 262) + line(M + 930, 12, M + 930, 262)
            + foot("Sources : présentations des résultats 2023 à 2025 et du 30 juin 2026, rapport ESG 2024 (production 2022). Jours d'arrêt = (1 - disponibilité) × jours. Maximum = 2 056 MW × 24 h × jours. Unité 6 en 2025 : 25 jours, ou 21 selon le rapport annuel."))

# Résultats : du chiffre d'affaires au résultat net ----------------------------------
PX = 0.019  # pixels par million de dirhams
IN = [("Frais énergie", "Frais d'énergie", "sky"), ("Frais de puissance", "Frais de puissance", "ice"), ("Autres ventes", "Autres revenus", "sky")]
OUT = [("Résultat net", "Résultat net", "volt"), ("Part des minoritaires", "Intérêts minoritaires", "coast"), ("Impôts et taxes", "Impôts et taxes", "coast"), ("Frais financiers", "Résultats financier et non courant", "coast"), ("Amortissements", "Amortissements et provisions", "coast"), ("Salaires", "Charges de personnel", "coast"), ("Achats et charges", "Achats et charges externes", "coal")]
LEFT, MID, RIGHT, TOP_IN, TOP_OUT, TOP_MID, GAP_IN, GAP_OUT = 262, 668, 1120, 272, 92, 226, 14, 29


def river():
    v, left, right = "", "", ""
    for k, group in (("i", IN), ("o", OUT)):
        v += "".join(f"VAR __{k}{i} = {PX} * [{m}] " for i, (m, _, _) in enumerate(group))
    total = lambda k, n: " + ".join(f"__{k}{j}" for j in range(n)) or "0"
    lanes = lambda path, w, delay: "".join(f"<g transform='translate(0 {N(f'{o} * {w}')})' opacity='.8'>{volt(path, 14, 2.4, 'white', round(delay + k * 1.7, 1))}</g>" for k, o in enumerate((-.3, 0, .3)))

    def ribbon(path, w, hue, wait, rich):
        return f"<path class='draw' d='{path}' pathLength='100' stroke-dasharray='100' style='stroke:{role(hue)};animation-delay:{wait:.2f}s' stroke-width='{N(w)}' opacity='{'.95' if hue == 'volt' else '.7'}'/>" + (f"<g class='fade' style='animation-delay:{wait + 1:.1f}s'>{lanes(path, w, wait)}</g>" if rich else "")
    for i, (m, label, hue) in enumerate(IN):
        a, b = f"{TOP_IN + i * GAP_IN} + {total('i', i)} + __i{i} / 2", f"{TOP_MID} + {total('i', i)} + __i{i} / 2"
        left += ribbon(f"M{LEFT} {N(a)}C{LEFT + 190} {N(a)} {MID - 190} {N(b)} {MID} {N(b)}", f"__i{i}", hue, .1 * i, i < 2)
        right += words(M, N(a + " + 4.5"), label, "body", "on-blue") + words(LEFT - 12, N(a + " + 4.5"), T(num(f"[{m}]")), "body", "white", True, "end")
    for i, (m, label, hue) in enumerate(OUT):
        a, b = f"{TOP_MID} + {total('o', i)} + __o{i} / 2", f"{TOP_OUT + i * GAP_OUT} + {total('o', i)} + __o{i} / 2"
        left += ribbon(f"M{MID + 12} {N(a)}C{MID + 210} {N(a)} {RIGHT - 210} {N(b)} {RIGHT} {N(b)}", f"__o{i}", hue, .7 + .08 * i, i in (0, 2, 4, 6))
        right += f"<g class='up' style='animation-delay:{1.3 + .08 * i:.2f}s'>" + (f"<text x='{RIGHT + 14}' y='{N(b + ' + 10')}' class='hero' style='fill:{role('volt')};font-size:40px'>{T(num(f'[{m}]'))}</text>" + words(N(f"{RIGHT + 112} + IF ( [{m}] >= 1000, 26, 0 )"), N(b + " - 3"), "Résultat net", "body", "white", True) + words(N(f"{RIGHT + 112} + IF ( [{m}] >= 1000, 26, 0 )"), N(b + " + 12"), "part du groupe", "small", "on-blue") if i == 0
                                                                                        else words(RIGHT + 14, N(b + " + 5"), T(num(f"[{m}]")) + f"<tspan dx='8' class='small' style='font-weight:400;fill:{role('on-blue')}'>{label}</tspan>", "lead", "white", True)) + "</g>"
    # Les reprises ne sont pas du chiffre d'affaires : elles rejoignent le flux sous la barre.
    low = f"{TOP_MID} + {PX} * [CA]"
    left += f"<path class='draw' d='M{MID - 10} {N(low + ' + 40')}C{MID - 10} {N(low + ' + 14')} {MID - 6} {N(low + ' + __g / 2')} {MID + 12} {N(low + ' + __g / 2')}' pathLength='100' stroke-dasharray='100' style='stroke:{role('ice')};animation-delay:.6s' stroke-width='{N('__g')}'/>"
    right += words(MID - 10, N(low + " + 56"), f"Reprises et autres produits <tspan style='font-weight:600;fill:{role('white')}'>{T(num('[Reprises et divers]'))}</tspan>", "small", "on-blue", anchor="middle")
    return v + f"VAR __g = {PX} * [Reprises et divers] ", left, right


_v, _flows, _labels = river()
_all = " + ".join(f"__i{j}" for j in range(len(IN)))
HERO = scene(f"""<g fill='none'>{_flows}</g><g class='rise' style='animation-delay:.45s'><rect x='{MID}' y='{TOP_MID - 4}' width='12' height='{N(_all + ' + 8')}' rx='6' style='fill:{role('white')}'/></g>
<g class='up' style='animation-delay:.6s'><text x='{MID + 6}' y='{TOP_MID - 18}' text-anchor='middle' class='num' style='fill:{role('white')}'>{T(num('[CA]'))}</text>{words(MID + 6, TOP_MID - 52, "Chiffre d'affaires", "small", "on-blue", anchor="middle")}</g>{_labels}
{title(124, '"Sur 100 dirhams vendus,"', f'{num("100 * DIVIDE ( [Résultat net], [CA] )")} & " restent au groupe."', f'"Exercice " & __a & ", en millions de dirhams (MDH)."')}{box(M, 218, 372, 36, "tray", "tile")}""", "Comptes consolidés publiés", "VAR __a = [An] " + _v)

ALL_YEARS = "ALL ( Comptes[Année] )"
_cw = (W - 2 * M - 3 * GAP) / 4
_cx = [round(M + i * (_cw + GAP)) for i in range(4)]
_i = f"( Comptes[Année] - {YEARS[0]} )"


def change(now, before):
    return f'IF ( ISBLANK ( {before} ), "Première année de la série", {signed(f"100 * DIVIDE ( {now} - {before}, {before} )")} & " % sur un an" )'


def fact(i, name, value, unit, note):
    return section(_cx[i], 22, _cw, name) + f"<text x='{_cx[i] - 1}' y='86' class='hero' style='fill:{role('blue')};font-size:44px'>{value}<tspan class='lead' dx='6' letter-spacing='0' style='fill:{role('muted')}'>{unit}</tspan></text>" + words(_cx[i], 112, T(note), "body")


def columns(i, measure, label, top):
    """Quatre colonnes depuis zéro, l'année choisie en turquoise."""
    x, h = f"{_cx[i]} + 76 * {_i}", f"84 * DIVIDE ( {measure}, {top} )"
    return each(ALL_YEARS, f"<g class='rise' style='{after(f'0.07 * {_i}')}'>" + box(N(x), N(f"240 - {h}"), 60, N(h), tone("Comptes[Année] = __a", "teal", "subtle"), "bar") + "</g>"
                + words(N(f"{x} + 30"), N(f"234 - {h}"), T(label), "small", tone("Comptes[Année] = __a", "ink", "muted"), True, "middle") + words(N(f"{x} + 30"), 258, T('"" & Comptes[Année]'), "cap", "muted", anchor="middle"))


NINE = [("Chiffre d'affaires", "7 999", "+0,5 %"), ("EBITDA", "2 473", "+2,4 %"), ("Résultat net, part du groupe", "723", "+6,1 %"), ("Endettement net", "5 389", "-7,9 %"), ("Investissements", "643", "225 en 2025")]
FACTS = svg(W, 290, f"""{fact(0, "Chiffre d'affaires", T(num("[CA]")), "MDH", change("[CA]", "[CA avant]"))}{columns(0, "[CA]", num("[CA]"), "__ca")}
{fact(1, "EBITDA", T(num("[EBITDA]")), "MDH", change("[EBITDA]", "[EBITDA avant]"))}{columns(1, "[EBITDA]", num("[EBITDA]"), "__eb")}
{fact(2, "Marge d'exploitation", T(dec("100 * [Marge exploitation]")), "%", f'IF ( ISBLANK ( [Marge avant] ), "Première année de la série", {signed("100 * ( [Marge exploitation] - [Marge avant] )")} & " point sur un an" )')}{columns(2, "[Marge exploitation]", dec("100 * [Marge exploitation]"), "__mg")}
{section(_cx[3], 22, _cw, "Neuf mois 2026", "MDH, sur un an")}{"".join(words(_cx[3], 66 + 38 * k, a, "body", "muted") + words(_cx[3] + 218, 66 + 38 * k, b, "lead", "ink", True, "end") + words(_cx[3] + _cw, 66 + 38 * k, c, "body", "volt-strong", True, "end") + line(_cx[3], 80 + 38 * k, _cx[3] + _cw, 80 + 38 * k) for k, (a, b, c) in enumerate(NINE))}
{"".join(line(x - GAP / 2, 12, x - GAP / 2, 258) for x in _cx[1:])}{foot("Sources : comptes consolidés 2023, 2024 et 2025 ; EBITDA des présentations annuelles ; communiqué du 12 novembre 2026 (unités 5 et 6 arrêtées au 30 juin 2026). Maquette non officielle.")}""",
            f"VAR __a = [An] VAR __ca = MAXX ( {ALL_YEARS}, [CA] ) VAR __eb = MAXX ( {ALL_YEARS}, [EBITDA] ) VAR __mg = MAXX ( {ALL_YEARS}, [Marge exploitation] ) ")

CARDS = {"Card scene": stage(), "Card plateau": ISLAND, "Card capacite": CAPACITY, "Card carte": GROUND, "Card projets": PLACES, "Card projets titres": WORKS, "Card etape": PIPS, "Card centrale": HALL, "Card centrale titres": RATES, "Card resultats": HERO, "Card chiffres": FACTS}


# Pages ----------------------------------------------------------------------
def start(b, name, grid, card, alt, under=None):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    picture(b, p, "Card scene", (0, 0, W, 600), "Fond de page", 0)
    if under:
        picture(b, p, under, (0, 0, W, 600), "Carte du Maroc et loupe sur le Nord", 0)
    picture(b, p, card, (0, 0, W, 600), alt, 0)
    n = Native(b, p)
    n.tabs((440, 20, 520, 36), len(NAMES))
    o, lit = p.visuals[-1]["visual"]["objects"], b.lit
    o["shape"][0]["properties"]["rectangleRoundedCurve"] = lit("14L")
    for part in o["fill"] + o["text"]:
        if part.get("selector", {}).get("id") == "selected":
            part["properties"].update({"fillColor": n.fixed("white")} if "fillColor" in part["properties"] else {"fontColor": n.fixed("blue")})
    return p, n


def pages(b, grid, guids):
    col, m, r, out = lambda t, c: b.projection("Column", t, c), b.measure, RADIUS["control"], []
    left = {"left": True}
    p, n = start(b, NAMES[0], grid, "Card plateau", "Le portefeuille de TAQA Morocco, du charbon d'aujourd'hui à la cible 2030")
    slicer(b, p, "etape", (M + 5, 267, 362, 68), "Etapes", "Étape", STEPS[3], count=2, rows=2, size=10, radius=r)
    picture(b, p, "Card capacite", (0, 600, W, 290), "Capacité électrique actuelle et cible 2030", 0)
    n.table("usages", (M + 472, 644, 416, 190), [(col("Renouvelables", "Usage"), "Usage", 190, left), (m("GW prévus"), "GW", 50), (m("Barre GW"), " ", 110, {"bar": "teal", **left}), (m("Part du renouvelable"), "Part", 50)], (m("GW prévus"), "Descending"), "Capacités renouvelables prévues par usage")
    open_table(b, p)
    n.chart("blocs", (M + 940, 644, 420, 220), "columnChart", col("Metiers", "Métier"), m("Investissement"), "Color métier", "Investissements associés au partenariat, par métier", axis="Categorical")
    out.append(p)

    p, n = start(b, NAMES[1], grid, "Card projets", "Projets de TAQA Morocco sur la carte du Maroc", "Card carte")
    job = slicer(b, p, "metier", (M + 5, 267, 398, 68), "Metiers", "Métier", count=3, rows=2, size=10, radius=r)
    picture(b, p, "Card projets titres", (0, 600, W, 290), "Titres du tableau et du graphique", 0)
    n.table("projets", (M - 8, 644, 924, 220), [(col("Projets", "Projet"), "Projet", 230, left), (col("Metiers", "Métier"), "Métier", 120, left), (m("Capacité projet"), "Taille", 70), (col("Metiers", "Unité"), "Unité", 100, left), (m("Card etape"), "Étapes", 130, left), (col("Projets", "Avancement"), "Avancement", 240, left)],
            (col("Metiers", "Métier"), "Ascending"), "Taille et avancement de chaque projet", image=(PW, PH))
    open_table(b, p)
    p.interactions.append((job, n.chart("investissements", (M + 960, 644, 400, 220), "columnChart", col("Metiers", "Métier"), m("Investissement"), "Color métier", "Investissements associés par métier", axis="Categorical")))  # garde tous les métiers à comparer
    out.append(p)

    p, n = start(b, NAMES[2], grid, "Card centrale", "Les six unités de Jorf Lasfar et leur disponibilité")
    when_ = slicer(b, p, "periode", (M + 5, 267, 398, 34), "Periodes", "Période", "2025", count=5, size=10, radius=r)
    picture(b, p, "Card centrale titres", (0, 600, W, 290), "Disponibilité par an, titres du tableau et du graphique", 0)
    n.table("arrets", (M + 512, 644, 396, 220), [(col("Arrets", "Unité"), "Unité", 60, left), (col("Arrets", "Nature"), "Nature", 180, {"color": "Color nature", **left}), (m("Jours arrêt"), "Jours", 110)], (col("Arrets", "Unité"), "Ascending"), "Révisions et inspections de la période")
    open_table(b, p)
    p.interactions.append((when_, n.chart("production", (M + 960, 644, 400, 220), "columnChart", col("Periodes", "Période"), m("Production annuelle"), "Color production", "Production annuelle en GWh", axis="Categorical")))
    out.append(p)

    p, n = start(b, NAMES[3], grid, "Card resultats", "Du chiffre d'affaires au résultat net, en millions de dirhams")
    slicer(b, p, "annee", (M + 5, 222, 362, 28), "Comptes", "Année", 2025, count=4, size=10, radius=r)
    picture(b, p, "Card chiffres", (0, 600, W, 290), "Chiffre d'affaires, EBITDA et marge d'exploitation depuis 2022, neuf mois 2026", 0)
    out.append(p)
    return out
