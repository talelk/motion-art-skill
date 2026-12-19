"""Gamme. Quels produits montent, lesquels baissent ?

objet : les seize pâtes sortent de la filière, la plaque de bronze qui leur donne leur forme. La longueur est le tonnage, le trait de coupe est l'an dernier.
L'assiette : cent portions l'an dernier, plus ou moins celles de cette année. Une portion = 1 % des ventes de l'an dernier.
choix : une famille. Les autres pâtes pâlissent, l'assiette sert la pâte de la famille qui progresse le plus, la réponse suit.
mêmes chiffres en natif : le tableau des produits. Une ligne choisie dans ce tableau sert aussi l'assiette.
"""
import math
import re

import data
from cuisine import M, NB, Q, W, blots, cloth, ear, head, num, pick, say, signed
from system import N, S, T, after, each, role, svg, tone, when, words

SPLIT = {"Couscous moyen": ("Couscous", "moyen"), "Langue d'oiseau": ("Langue", "d'oiseau"), "Cheveux d'ange": ("Cheveux", "d'ange"), "Spaghetti intégraux": ("Spaghetti", "intégraux")}
_cols, _rows = data.TABLES["Produit"]
PRODUIT = ([*_cols, ("Nom 1", "string"), ("Nom 2", "string")], [(*r, *SPLIT.get(r[0], (r[0], ""))) for r in _rows])
_spot = lambda i: (17.4 * math.sqrt(i - .5) * math.cos(i * 2.39996), 17.4 * math.sqrt(i - .5) * math.sin(i * 2.39996), (i * 67 + i % 7 * 23) % 360)
BOUCHEE = ([("Bouchée", "int64"), ("BX", "int64"), ("BY", "int64"), ("Tour", "int64")], [(i, *(round(v) for v in _spot(i))) for i in range(1, 121)])

# Les pâtes, vues de près ------------------------------------------------------------------------------------------------------
C, E, D, L, A, G = "#F3BF48", "#8A4A0E", "#B4741C", "#FFF0B8", "#E5A02B", "#F9D370"


def rods(n, w, body=C, edge=E, shine=L):
    """n brins parallèles de largeur w, centrés."""
    xs = [-n * w / 2 + (i + .5) * w for i in range(n)]
    path = lambda on, c, k, dx=0: f"<path d='{''.join(f'M{x + dx * w:.1f} 0V80' for x in on)}' stroke='{c}' stroke-width='{w * k:.1f}'/>"
    return path(xs, edge, 1) + path(xs, body, .74) + (path(xs[1::3], G, .74) + path(xs[2::3], A, .74) if body == C else "") + path(xs, shine, .2, -.16)


def tube(d, w, hole=""):
    return f"<g fill='none' stroke-linecap='round'><path d='{d}' stroke='{E}' stroke-width='{w + 2.4}'/><path d='{d}' stroke='{C}' stroke-width='{w}'/><path d='{d}' stroke='{A}' stroke-width='{w * .42:.1f}' transform='translate({w * .24:.1f} {w * .1:.1f})' opacity='.75'/><path d='{d}' stroke='{L}' stroke-width='{w * .2:.1f}' transform='translate({-w * .22:.1f} {-w * .1:.1f})'/></g>{hole}"


CYL = f"<linearGradient id='cyl'><stop offset='0' stop-color='{D}'/><stop offset='.16' stop-color='{C}'/><stop offset='.34' stop-color='{L}'/><stop offset='.55' stop-color='{C}'/><stop offset='1' stop-color='{E}'/></linearGradient>"
_grain = lambda x, y, r: f"<circle cx='{x}' cy='{y}' r='{r}' fill='{D}'/><circle cx='{x - r * .12:.1f}' cy='{y - r * .14:.1f}' r='{r * .84:.1f}' fill='{C}'/><circle cx='{x - r * .3:.1f}' cy='{y - r * .34:.1f}' r='{r * .34:.1f}' fill='{L}'/>"


def grid(name, shape, dx, dy, w, tile, turn=None):
    """Grains en quinconce dans une tuile qui se répète sans couture. turn : angles d'une rangée sur deux."""
    out, rows = f"<defs><g id='u-{name}'>{shape}</g></defs>", round(tile / dy)
    for r in range(rows):
        shift = dx / 2 if r % 2 else 0
        x = -w / 2 + dx / 2 + shift
        while x <= w / 2 - dx / 2 + .1:
            out += f"<use href='#u-{name}' transform='translate({x:.3g} {r * dy + dy / 2:.3g}){f' rotate({turn[r % 2]})' if turn else ''}'/>"
            x += dx
    return out


# forme : (largeur, hauteur de la tuile, dessin de la tuile)
EXTRUDED = {
    "spaghetti": (48, 80, rods(8, 6)), "integral": (48, 80, rods(8, 6, "#B9793A", "#5E2F0C", "#E2B27A")), "vermicelle": (45, 80, rods(12, 3.75)), "cheveux": (44, 80, rods(18, 2.45)),
    "fell": (38, 42, f"<rect x='-19' width='38' height='42' fill='url(#cyl)'/><path d='M-19 0Q0 9 19 0' stroke='{E}' stroke-width='2.2' fill='none'/><path d='M-19 1.8Q0 10.8 19 1.8' stroke='{L}' stroke-width='1' fill='none' opacity='.8'/>"),
    "plume": (38, 48, f"<rect x='-19' width='38' height='48' fill='url(#cyl)'/><path d='{''.join(f'M{x} 0V48' for x in (-13, -8, -2, 4, 9, 14))}' stroke='{E}' stroke-width='1.3' opacity='.55'/><path d='M-19 34L19 12' stroke='{E}' stroke-width='3'/><path d='M-19 36.4L19 14.4' stroke='{L}' stroke-width='1.1'/>"),
    "coude": (44, 48, tube("M-9 -4C-22 12 22 12 9 24S-22 36 -9 48", 15)), "coquillette": (48, 34, tube("M-16 -3C-24 8 -4 8 -14 17S-24 26 -16 37", 9) + tube("M10 -3C2 8 22 8 12 17S2 26 10 37", 9)),
    "ressort": (42, 20, "".join(f"<path d='M-20 {y + 9}C-24 {y - 3} 10 {y - 8} 21 {y - 2}C23 {y + 6} -6 {y + 10} -20 {y + 19}Z' fill='{A}' stroke='{E}' stroke-width='1.2'/><path d='M-20 {y + 9}C-21 {y} 8 {y - 5} 21 {y - 2}C10 {y + 2} -10 {y + 4} -20 {y + 9}Z' fill='{L}'/>" for y in (-20, 0, 20))),
    "langue": (46, 36, grid("la", f"<ellipse rx='7' ry='3.4' fill='{D}'/><ellipse rx='6.2' ry='2.7' cy='-.4' fill='{G}'/><path d='M-3 -1.2H3' stroke='{L}'/>", 11.5, 9, 46, 36, (-24, 28))),
    "mhammas": (46, 30, grid("mh", _grain(0, 0, 4.9), 9.2, 7.5, 46, 30)), "couscous": (50, 20, grid("co", f"<circle r='2.7' fill='{D}'/><circle cx='-.3' cy='-.4' r='2.1' fill='{G}'/><circle cx='-.8' cy='-.9' r='.8' fill='{L}'/>", 5, 4, 50, 20)),
    "hlalem": (46, 32, grid("hl", f"<g stroke-linecap='round'><path d='M-4 0H4' stroke='{E}' stroke-width='5'/><path d='M-4 0H4' stroke='{C}' stroke-width='3.6'/><path d='M-3 -1H3' stroke='{L}'/></g>", 11.5, 8, 46, 32, (12, 60))),
    "naousser": (46, 44, grid("na", f"<rect x='-5' y='-5' width='10' height='10' rx='1' fill='{C}' stroke='{E}'/><path d='M-3.4 -3.4H3.4' stroke='{L}' stroke-width='1.4'/>", 11.5, 11, 46, 44, (-12, 18))),
    "tagliatelle": (46, 80, rods(4, 11.5)),
    "lasagne": (58, 14, f"<rect x='-24' width='48' height='14' fill='{C}'/><path d='M-24 0q-8 3.5 0 7t0 7M24 0q8 3.5 0 7t0 7' fill='{A}' stroke='{E}' stroke-width='1.3'/><path d='M-15 0V14M15 0V14' stroke='{D}' stroke-width='1' opacity='.6'/><path d='M-19 0V14' stroke='{L}' stroke-width='2.4'/>"),
}
PATTERNS = "".join(f"<pattern id='f-{k}' x='{-w / 2}' width='{w}' height='{h}' patternUnits='userSpaceOnUse' viewBox='{-w / 2} 0 {w} {h}'>{d}</pattern>" for k, (w, h, d) in EXTRUDED.items())
# trou de la filière, vu de face
_o = lambda x, y, r: f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"
HOLES = {**{k: "".join(_o(5.6 * math.cos(i * 1.047), 5.6 * math.sin(i * 1.047), r) for i in range(6)).replace("  ", " ") + _o(0, 0, r) for k, r in (("spaghetti", 1.9), ("integral", 1.9), ("vermicelle", 1.4), ("cheveux", 1.1))},
         **dict.fromkeys(("fell", "coude", "coquillette", "plume"), _o(0, 0, 8) + _o(0, 0, 4.6)), "ressort": "M-8 -2C-4 -9 2 -5 0 0S4 9 8 2C5 4 3 3 2 0S-3 -6 -8 -2Z", "tagliatelle": "M-8 -5h16v2.4h-16zM-8 -1h16v2.4h-16zM-8 3h16v2.4h-16z", "lasagne": "M-9 -1.6q3 -2 6 0t6 0t6 0v3.2q-3 2 -6 0t-6 0t-6 0z",
         "langue": "M-7 0Q0 -7 7 0Q0 7 -7 0Z", "mhammas": _o(0, 0, 4.4), "couscous": "".join(_o(x, y, 1.5) for x in (-5, 0, 5) for y in (-5, 0, 5)), "hlalem": _o(0, 0, 3), "naousser": "M-5.5 -5.5h11v11h-11z"}
HOLES = {k: re.sub(r"-?\d+\.\d{2,}", lambda m: f"{float(m[0]):.1f}", d) for k, d in HOLES.items()}

# La filière ---------------------------------------------------------------------------------------------------------------------
X0, PITCH, LIP, LONG, MOST = 82, 85, 104, 350, 31000  # premier axe, pas, bord d'où sort la pâte, longueur de 31 000 t
_x = f"( {X0} + {PITCH} * Produit[Place] )"
_len = lambda v: f"( {LONG} * {v} / {MOST} )"
PICK = 'VAR __noms = CONCATENATEX ( VALUES ( Produit[Produit] ), "|" & Produit[Produit] & "|", "" ) '
IN = 'CONTAINSSTRING ( __noms, "|" & Produit[Produit] & "|" )'
WIDTH = {k: w for k, (w, _, _) in EXTRUDED.items()}
_wide = "SWITCH ( Produit[Forme], " + ", ".join(f'"{k}", {w}' for k, w in WIDTH.items()) + " )"
_low = f"MAX ( {_len('[@t]')}, {_len('[@p]')} )"
_lab = f"( {LIP} + {_low} + 18 )"
_two = 'IF ( Produit[Nom 2] = "", 0, 14 )'
_seen = pick(IN, "1", ".16")
STATE = PICK + f'VAR __t = ADDCOLUMNS ( ALL ( Produit ), "@t", CALCULATE ( [Tonnes] ), "@p", CALCULATE ( [Tonnes an dernier] ), "@c", CALCULATE ( [Croissance] ), "@w", {_wide} ) '
DIE = svg(W, 540, f"""<defs>{CYL}{PATTERNS}<clipPath id='un'><rect y='{LIP}' width='{W}' height='440'/></clipPath></defs>
<g clip-path='url(#un)'>{each("__t", f"<g transform='translate({N(_x)} {LIP})' opacity='{_seen}'><g class='down' style='{after('0.05 * Produit[Place]')}'><rect x='{N('6 - [@w] / 2')}' width='{N('[@w]')}' height='{N(_len('[@t]') + ' + 7')}' rx='3' style='fill:{role('crust')}' opacity='.28'/><rect x='{N('0 - [@w] / 2')}' width='{N('[@w]')}' height='{N(_len('[@t]'))}' fill='url(#f-{S('Produit[Forme]')})'/></g>"
  + when("[@c] >= 0", f"<path class='fade' d='M-34 {N(_len('[@p]'))}H34' style='stroke:{role('red')};animation-delay:1.4s' stroke-width='2'/>", f"<rect class='fade' x='{N('0 - [@w] / 2')}' y='{N(_len('[@t]') + ' + 1')}' width='{N('[@w]')}' height='{N(_len('( [@p] - [@t] )'))}' style='fill:none;stroke:{role('red')};animation-delay:1.4s' stroke-dasharray='3 2.5' stroke-width='1.4'/>") + "</g>")}</g>""",
    STATE)

BRONZE = svg(W, 130, f"""<defs><linearGradient id='bz' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#F2D59A'/><stop offset='.06' stop-color='#C99A55'/><stop offset='.5' stop-color='#A87536'/><stop offset='.9' stop-color='#6B4218'/><stop offset='1' stop-color='#3E220A'/></linearGradient>
<linearGradient id='bl' x1='0' x2='1' y1='0' y2='.1'><stop offset='0' stop-color='#fff' stop-opacity='.05'/><stop offset='.28' stop-color='#fff' stop-opacity='.35'/><stop offset='.4' stop-color='#fff' stop-opacity='0'/><stop offset='.72' stop-color='#fff' stop-opacity='.22'/><stop offset='1' stop-color='#2A1204' stop-opacity='.3'/></linearGradient>
<linearGradient id='fa' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2A1204' stop-opacity='.5'/><stop offset='1' stop-color='#2A1204' stop-opacity='0'/></linearGradient></defs><rect y='{LIP}' width='{W}' height='22' fill='url(#fa)'/>
<rect y='8' width='{W}' height='88' fill='url(#bz)'/><rect y='8' width='{W}' height='88' fill='url(#bl)'/><rect x='144' y='13' width='1152' height='42' rx='10' style='fill:{role('wine')}'/><rect x='144' y='13.5' width='1152' height='42' rx='10' fill='none' stroke='#F2D59A' stroke-opacity='.55'/>
{"".join(f"<g transform='translate({x} 34)'><circle r='13' cx='1' cy='2' fill='#2A1204' opacity='.5'/><circle r='12' fill='#B98A4A'/><circle r='12' fill='none' stroke='#F2D59A'/><path d='M-5 -3L0 -6L5 -3V3L0 6L-5 3Z' fill='#3E220A'/></g>" for x in (124, 1328, 1366, 1404))}
{"".join(f"<g transform='translate({X0 + PITCH * i} 0)'><circle cy='76' r='14' fill='#D9B274'/><circle cy='76' r='12.6' fill='#8A5A24'/><circle cy='76' r='12.6' fill='#A87536'/><path transform='translate(0 76)' fill-rule='evenodd' d='{HOLES[v[1]]}' fill='#2A1204'/><path d='M-33 96H33L29 {LIP + 2}H-29Z' fill='#5A3612'/><path d='M-33 96.5H33' stroke='#F2D59A' stroke-opacity='.7'/></g>" for i, v in enumerate(sorted(data.PRODUCTS.values(), key=lambda v: -v[2])))}""")
NAMES_ = svg(W, 540, f"""{each("__t", f"<g class='up' style='{after('1 + 0.04 * Produit[Place]')}'><g opacity='{pick(IN, '1', '.42')}'>" + words(N(_x), N(_lab), T("Produit[Nom 1]"), "small", "ink", True, "middle") + when('Produit[Nom 2] <> ""', words(N(_x), N(_lab + " + 14"), T("Produit[Nom 2]"), "small", "ink", True, "middle"))
  + words(N(_x), N(f"{_lab} + 16 + {_two}"), T(num("[@t]") + f' & "{NB}t"'), "small", "muted", anchor="middle") + words(N(_x), N(f"{_lab} + 33 + {_two}"), T(signed("[@c]")), "body", tone("[@c] < 0", "red-strong", "green"), True, "middle") + "</g></g>")}""", STATE)

# L'assiette ---------------------------------------------------------------------------------------------------------------------
# Les pâtes longues se servent en nids : une spirale ovale, un bout qui dépasse
_curl = "M" + "L".join(f"{(3 + 12 * t / 18) * math.cos(t * .72):.1f} {(2 + 11 * t / 18) * math.sin(t * .72):.1f}" for t in range(19)) + "Q21 5 17 14"
_strand = lambda w, body=C, edge=E, shine=L: f"<g fill='none' stroke-linecap='round'><path d='{_curl}' stroke='{edge}' stroke-width='{w + 1.6}'/><path d='{_curl}' stroke='{body}' stroke-width='{w}'/><path d='{_curl}' stroke='{shine}' stroke-width='{w * .3:.1f}' transform='translate(-.4 -.8)'/></g>"
PIECE = {"spaghetti": _strand(3.4), "integral": _strand(3.4, "#B9793A", "#5E2F0C", "#E2B27A"), "vermicelle": _strand(2.4), "cheveux": _strand(1.7), "tagliatelle": _strand(4.4),
         "fell": f"<g><path d='M-15 -9H13A4 9 0 0 1 13 9H-15Z' fill='{C}' stroke='{E}'/><path d='M-14 -5H14' stroke='{L}' stroke-width='3.4'/><path d='M-14 5.5H14' stroke='{D}' stroke-width='3' opacity='.6'/><ellipse cx='-15' rx='4' ry='9' fill='{D}' stroke='{E}'/><ellipse cx='-15' rx='2.4' ry='6' fill='#5E2F0C'/></g>",
         "plume": f"<g><path d='M-20 -8H12L20 8H-12Z' fill='{C}' stroke='{E}'/><path d='M-16 -5H13' stroke='{L}' stroke-width='2.6'/><path d='M-15 -1H15M-13 3H17M-11 6H18' stroke='{D}' stroke-width='1.1'/><path d='M-20 -8Q-10 -6 -12 8Q-21 4 -20 -8Z' fill='#5E2F0C' stroke='{E}'/></g>",
         "coude": tube("M-12 8C-13 -11 13 -11 12 8", 9), "coquillette": tube("M-8 6C-9 -8 9 -8 8 6", 7),
         "ressort": "<g transform='rotate(90)'>" + "".join(f"<path d='M-8 {y + 5}C-10 {y - 2} 5 {y - 4} 9 {y - 1}C10 {y + 3} -3 {y + 5} -8 {y + 10}Z' fill='{A}' stroke='{E}' stroke-width='.9'/><path d='M-8 {y + 5}C-8 {y} 4 {y - 2.5} 9 {y - 1}C4 {y + 1} -5 {y + 2} -8 {y + 5}Z' fill='{L}'/>" for y in (-21, -13, -5, 3, 11)) + "</g>",
         "langue": f"<ellipse rx='15' ry='6.5' fill='{C}' stroke='{E}'/><ellipse rx='10' ry='2.4' cy='-2' fill='{L}'/>", "mhammas": _grain(0, 0, 12), "couscous": "".join(_grain(x, y, 4.2) for x, y in ((-8, -3), (0, -7), (7, -2), (-4, 4), (4, 6), (11, 6), (-11, 6))),
         "hlalem": tube("M-11 0H11", 7), "naousser": f"<rect x='-12' y='-12' width='24' height='24' rx='2' fill='{C}' stroke='{E}'/><path d='M-9 -9H9' stroke='{L}' stroke-width='3'/>",
         "lasagne": f"<path d='M-16 -10q3 -4 6.4 0t6.4 0t6.4 0t6.4 0t6.4 0V10q-3 4 -6.4 0t-6.4 0t-6.4 0t-6.4 0t-6.4 0Z' fill='{C}' stroke='{E}'/><path d='M-14 -4H14' stroke='{L}' stroke-width='3'/>"}
PX, PY = 900, 284  # centre de l'assiette dans son image
PIECES = "SWITCH ( __forme, " + ", ".join(f'"{k}", "{v}"' for k, v in PIECE.items()) + " )"
_at = f"translate({N('Bouchee[BX]')} {N('Bouchee[BY]')}) rotate({N('Bouchee[Tour]')})"
PLATE = svg(1160, 500, f"""<defs><g id='pc'>{S('__pc')}</g><radialGradient id='r1' cx='.36' cy='.28' r='.85'><stop offset='0' stop-color='#E03A50'/><stop offset='.45' stop-color='#B00D24'/><stop offset='1' stop-color='#5A0713'/></radialGradient><radialGradient id='r2' cx='.6' cy='.7' r='.8'><stop offset='0' stop-color='#B5142C'/><stop offset='.75' stop-color='#7E0A1C'/><stop offset='1' stop-color='#4A0610'/></radialGradient></defs>
<ellipse cx='{PX + 12}' cy='{PY + 24}' rx='258' ry='252' style='fill:{role('crust')}' opacity='.2'/><ellipse cx='{PX + 8}' cy='{PY + 14}' rx='252' ry='250' style='fill:{role('wine')}' opacity='.3'/>
<circle cx='{PX}' cy='{PY}' r='250' fill='url(#r1)'/><circle cx='{PX}' cy='{PY}' r='245' fill='none' stroke='#F3BF48' stroke-width='2.4' opacity='.9'/><path d='M{PX - 212} {PY - 88}A230 230 0 0 1 {PX - 50} {PY - 224}' fill='none' stroke='#fff' stroke-opacity='.4' stroke-width='5' stroke-linecap='round'/><circle cx='{PX}' cy='{PY}' r='203' fill='url(#r2)'/><circle cx='{PX}' cy='{PY}' r='203' fill='none' stroke='#FF8A96' stroke-opacity='.28' stroke-width='1.5'/>
<g transform='translate({PX} {PY})'>
{each("FILTER ( ALL ( Bouchee ), Bouchee[Bouchée] <= MIN ( __now, 100 ) )", f"<use href='#pc' transform='{_at}'/>", "Bouchee[Bouchée]")}
{each("FILTER ( ALL ( Bouchee ), Bouchee[Bouchée] > 100 && Bouchee[Bouchée] <= __now )", f"<g class='fade' style='{after('0.6 + 0.07 * ( Bouchee[Bouchée] - 100 )')}'><circle cx='{N('Bouchee[BX]')}' cy='{N('Bouchee[BY]')}' r='18' fill='#FFF0B8' fill-opacity='.22' style='stroke:{role('gold')}' stroke-width='1.8'/><use href='#pc' transform='{_at} scale(.86)'/></g>", "Bouchee[Bouchée]")}
{each("FILTER ( ALL ( Bouchee ), Bouchee[Bouchée] > __now && Bouchee[Bouchée] <= 100 )", f"<circle class='fade' style='fill:none;stroke:{role('cream')};{after('0.6 + 0.07 * ( 100 - Bouchee[Bouchée] )')}' cx='{N('Bouchee[BX]')}' cy='{N('Bouchee[BY]')}' r='14' stroke-width='1.8' stroke-dasharray='4 4'/>", "Bouchee[Bouchée]")}</g>
<g class='up'>{say(26, 40, T('__nom'), 'head', 'ink', italic=True)}</g><g class='up' style='animation-delay:.1s'>{say(20, 158, T(signed('__c')), 'plate', tone('__c < 0', 'red-strong', 'ink'))}</g>
<g class='up' style='animation-delay:.2s'>{words(28, 197, T('__dit'), 'lead', 'ink')}{words(28, 220, T('__dit2'), 'body', 'muted')}</g>""",
    PICK + 'VAR __vu = ADDCOLUMNS ( FILTER ( ALL ( Produit ), ' + IN + ' ), "@t", CALCULATE ( [Tonnes] ), "@c", CALCULATE ( [Croissance] ) ) VAR __haut = TOPN ( 1, __vu, [@c], DESC ) VAR __bas = TOPN ( 1, __vu, [@c], ASC ) VAR __n = COUNTROWS ( __vu ) '
    'VAR __nom = MINX ( __haut, Produit[Produit] ) VAR __forme = MINX ( __haut, Produit[Forme] ) VAR __c = MINX ( __haut, [@c] ) VAR __t = MINX ( __haut, [@t] ) VAR __now = ROUND ( 100 * ( 1 + __c ), 0 ) '
    f'VAR __pc = {PIECES} VAR __b = MINX ( __bas, [@c] ) '
    f'VAR __dit = {num("__t")} & " tonnes. Pour 100 portions l\'an dernier, " & __now & " cette année." '
    f'VAR __dit2 = IF ( __n = 1, "Une portion vaut 1{NB}% des ventes de l\'an dernier.", IF ( __b < 0, "Plus forte baisse : ", "Plus petite hausse : " ) & MINX ( __bas, Produit[Produit] ) & ", " & {signed("__b")} & "." )')

MW, MH = 104, 16
MINI = svg(MW, MH, each("ADDCOLUMNS ( ALL ( Mois ), " + Q + "@t" + Q + ", CALCULATE ( [Tonnes] ) )", f"<rect class='rise' x='{N('8.6 * INT ( ( Mois[Mois] - MINX ( ALL ( Mois[Mois] ), Mois[Mois] ) ) / 30.42 + 0.5 )')}' y='{N('16 - 16 * DIVIDE ( [@t], __h )')}' width='6.8' height='{N('16 * DIVIDE ( [@t], __h )')}' rx='1' style='fill:{tone('Mois[Ramadan] = 1', 'red', 'gold')}'/>", "Mois[Mois]"),
           "VAR __h = MAXX ( ALL ( Mois[Mois] ), [Tonnes] ) ", test="NOT ISBLANK ( [Tonnes] )")
_ph = f"MIN ( 246, {74 + 23.5:.1f} + 23.2 * COUNTROWS ( VALUES ( Produit[Produit] ) ) )"  # la feuille suit le nombre de lignes
_leaf = lambda x, y, less, look: f"<rect x='{x}' y='{y}' width='{592 - less}' height='{N(f'{_ph} - {less}')}' rx='5' {look}/>"
SHEET = svg(660, 280, f"{_leaf(45, 16, 0, f"style='fill:{role('wine')}' opacity='.4'")}{_leaf(40, 8, 0, f"style='fill:{role('surface')}'")}{_leaf(45.5, 13.5, 11, f"style='fill:none;stroke:{role('line')}'")}{say(60, 42, 'La gamme, du plus vendu au moins vendu', 'title', 'ink')}{words(612, 42, 'en rouge, ramadan', 'small', 'muted', anchor='end')}" + words(M, 274, "Rapport non officiel. Logo et nom : Pâtes Warda, groupe Rose Blanche.", "cap", "muted"))
RULE = (f"<path d='M1392 {LIP + 190}V{LIP + 190 + LONG * 5000 / MOST:.1f}M1386 {LIP + 190}h12M1386 {LIP + 190 + LONG * 5000 / MOST:.1f}h12' style='fill:none;stroke:{role('ink')}' stroke-width='1.4'/>" + words(1378, LIP + 213, "La longueur est le tonnage : 5 000 t", "small", "ink", True, "end")
        + words(1378, LIP + 231, "Trait rouge : l'an dernier", "small", "red-strong", anchor="end"))
MARBLE = cloth(head("ink", "muted") + f"<g transform='translate(0 80)'>{RULE}</g>" + ear(850, 700, 100, .8) + blots(260, 11, (900, 470), (330, 90), keep=[(290, 380, 960, 640), (0, 620, 640, 900), (0, 180, 1440, 345), (1130, 345, 1440, 440)]),
               ("#FFF6E2", "#F7E6C6", "#E2C392"), (.4, .4), (620, 560, 620, 260), 9, .9, 0)
CARDS = {"Card marbre": MARBLE, "Card filière": DIE, "Card plaque": BRONZE, "Card noms": NAMES_, "Card assiette": PLATE, "Card fiche gamme": SHEET, "Card mois": MINI}
