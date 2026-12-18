"""Warda concept report, in French: sales, range, regions and the Ramadan plan.

The stage is the red of the packs and closes on the gold ring of the logo. No custom visual is needed.
Import after report.py has put the Warda tokens in place of the desk tokens.
"""
import json
import math
from pathlib import Path

import system
from frame import picture, slicer
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import LOST, MAP, OVERTIME, STORAGE

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, M = 1440, 40
NAMES = ["Ventes", "Gamme", "Régions", "Ramadan"]
NB = "\u00a0"
Q = chr(34)
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'  # spaces are written here, so no host setting changes them
one = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.0", "en-US" ), ".", "," )'
pct = lambda e: f'FORMAT ( 100 * ( {e} ), "0", "en-US" ) & "{NB}%"'
signed = lambda e: f'IF ( {e} < 0, "−", "+" ) & ' + one(f"ABS ( 100 * ( {e} ) )") + f' & "{NB}%"'
system.MOTION = system.MOTION.replace("@media(", "@keyframes sway{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}@keyframes shine{from{stroke-dashoffset:120}to{stroke-dashoffset:0}}.sway{transform-box:fill-box;transform-origin:50% 50%;animation:sway 3.6s ease-in-out infinite alternate}.shine{animation:shine 6s linear infinite}@media(", 1).replace(".fly,.flow,.ping{", ".fly,.flow,.ping,.shine{")


def style():
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head,.hero{letter-spacing:-.02em}.num,.hero{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "red"),
          "Color mois": color([("MAX ( Mois[Ramadan], 0 ) = 1", "red")], "gold"), "Color croissance": color([("[Croissance] < 0", "red-strong")], "green"),
          "Color rayon": color([("[Présence] < 0.7", "red-strong")], "ink"), "Color manque": color([("[Manque] > 0", "red-strong")], "muted"), "Color stock": color([("[Stock] = 0", "red-strong")], "ink")}
COLORS["Color mois"] = color([("SUM ( Mois[Ramadan] ) = 1", "red")], "gold")


# Shared parts ---------------------------------------------------------------
GOLD = f"<linearGradient id='gold' x1='0' y1='0' x2='1' y2='1'><stop offset='0' style='stop-color:{role('light')}'/><stop offset='.4' style='stop-color:{role('ring')}'/><stop offset='1' style='stop-color:{role('brown')}'/></linearGradient>"
RED = f"<radialGradient id='red' cx='.5' cy='.1' r='.95'><stop offset='0' style='stop-color:{role('red')}'/><stop offset='1' style='stop-color:{role('deep')}'/></radialGradient>"


def emblem():
    """The logo on its white disc with the gold ring. A picture of its own, so a choice never redraws it."""
    return svg(124, 124, f"<defs>{GOLD}</defs><circle cx='62' cy='62' r='61' style='fill:{role('wine')}' opacity='.28'/><circle cx='62' cy='60' r='57' style='fill:{role('white')}'/><circle cx='62' cy='60' r='55' fill='none' stroke='url(#gold)' stroke-width='5'/>"
               f"<g transform='translate(5.5 3.5) scale(.665)' style='fill:{role('red')}'><path class='fade' d='{LOGO['rose']}'/><path d='{LOGO['word']}'/></g>")


def stage(edge, body, variables="", defs=""):
    """Red stage closed by a wide arc, like a piece of the ring of the logo."""
    arc = f"Q720 {edge + 34} 0 {edge - 34}"
    return svg(W, edge + 8, f"<defs>{GOLD}{RED}{defs}</defs><path d='M0 0H{W}V{edge - 34}{arc}Z' fill='url(#red)'/><path d='M{W} {edge - 34}{arc}' fill='none' stroke='url(#gold)' stroke-width='5'/>{body}", variables)


NOTE = words(W - M, 47, "Concept avec données fictives", "small", "on-red", anchor="end")


def title(y, first, second, ink="white"):
    return f"<g class='up'>{words(M - 1, y, T(first), 'head', ink)}</g><g class='up' style='animation-delay:.12s'>{words(M - 1, y + 43, T(second), 'head', ink)}</g>"


def section(x, y, w, text, note=None):
    return words(x, y, text, "title", "red") + box(x, y + 9, 28, 3, "gold", "mark") + (words(x + w, y, note, "small", "muted", anchor="end") if note else "")


def key(x, y, fill, label, ink="on-red"):
    return f"<circle cx='{x + 5}' cy='{y - 4}' r='5' style='fill:{role(fill)}'/>" + words(x + 16, y, label, "small", ink)


# Ventes: one hundred strands of spaghetti ------------------------------------
Y0, TALL, GL, GR, XL, XR = 226, 280, 7.5, 9, 318, 1128
FLOWS = ('VAR __m = SELECTEDVALUE ( Debouche[Marché], "" ) VAR __a = ADDCOLUMNS ( ALL ( Flux ), "@s", CALCULATE ( COALESCE ( [Tonnes], 0 ), ALL ( Debouche ) ) ) VAR __all = SUMX ( __a, [@s] ) '
         'VAR __c = ADDCOLUMNS ( __a, "@g", VAR __o = Flux[Ordre] RETURN DIVIDE ( COALESCE ( SUMX ( FILTER ( __a, Flux[Ordre] < __o ), [@s] ), 0 ), __all ), "@d", VAR __r = Flux[Ordre droite] RETURN DIVIDE ( COALESCE ( SUMX ( FILTER ( __a, Flux[Ordre droite] < __r ), [@s] ), 0 ), __all ) ) '
         'VAR __p = ADDCOLUMNS ( ALL ( Brin[Brin] ), "@v", ( Brin[Brin] - 0.5 ) / 100, "@f", VAR __v = ( Brin[Brin] - 0.5 ) / 100 RETURN MAXX ( FILTER ( __c, [@g] <= __v && [@s] > 0 ), Flux[Ordre] ) ) '
         f'VAR __b = ADDCOLUMNS ( __p, "@l", VAR __f = [@f] RETURN {Y0} + {TALL} * [@v] + {GL} * MAXX ( FILTER ( __c, Flux[Ordre] = __f ), Flux[Rang famille] - 1 ), '
         f'"@r", VAR __f = [@f] VAR __v = [@v] RETURN MAXX ( FILTER ( __c, Flux[Ordre] = __f ), {Y0} + {TALL} * ( [@d] + __v - [@g] ) + {GR} * ( Flux[Rang débouché] - 1 ) ), "@on", VAR __f = [@f] RETURN MAXX ( FILTER ( __c, Flux[Ordre] = __f ), IF ( __m = "" || Flux[Sortie] = __m, 1, 0 ) ) ) ')
_x = f"( {XL} + 5 * MOD ( Brin[Brin] * 7, 5 ) )"
_e = f"( {XR} - 5 * MOD ( Brin[Brin] * 3, 5 ) )"
_hue = S(f'SWITCH ( MOD ( Brin[Brin], 4 ), 0, "{role("durum")}", 1, "{role("gold")}", 2, "{role("amber")}", "{role("ring")}" )')
_road = f"M{N(_x)} {N('[@l]')}C{XL + 330} {N('[@l]')} {XR - 350} {N('[@r]')} {N(_e)} {N('[@r]')}"
STRANDS = (f"<g style='fill:none' stroke-linecap='round' stroke-width='2.9'>{each('__b', f"<path class='draw' d='{_road}' pathLength='100' stroke-dasharray='100 101' style='stroke:{_hue};{after('0.008 * Brin[Brin]')}' opacity='{S('IF ( [@on] = 1, ' + Q + '1' + Q + ', ' + Q + '.13' + Q + ' )')}'/>", "[@on]")}</g>"
           f"<g class='fade' style='fill:none;stroke:{role('white')};animation-delay:1.6s' stroke-linecap='round' stroke-width='2'>{each('FILTER ( __b, [@on] = 1 && MOD ( Brin[Brin], 8 ) = 3 )', f"<path class='shine' d='{_road}' pathLength='100' stroke-dasharray='3 117' style='{after('0 - 0.31 * MOD ( Brin[Brin], 19 )')}'/>")}</g>")
_fs = "SUMX ( FILTER ( __c, Flux[Rang famille] = Famille[Ordre] ), [@s] )"
_fv = 'SUMX ( FILTER ( __c, Flux[Rang famille] = Famille[Ordre] && ( __m = "" || Flux[Sortie] = __m ) ), [@s] )'
_fy = f"( {Y0} + {GL} * ( Famille[Ordre] - 1 ) + {TALL} * ( MINX ( FILTER ( __c, Flux[Rang famille] = Famille[Ordre] ), [@g] ) + DIVIDE ( {_fs}, __all ) / 2 ) )"
_ds = "SUMX ( FILTER ( __c, Flux[Rang débouché] = Debouche[Rang] ), [@s] )"
_dy = f"( {Y0} + {GR} * ( Debouche[Rang] - 1 ) + {TALL} * ( MINX ( FILTER ( __c, Flux[Rang débouché] = Debouche[Rang] ), [@d] ) + DIVIDE ( {_ds}, __all ) / 2 ) )"
VENTES = stage(600, f"""{NOTE}{title(128, '__line1', '__line2')}{box(1096, 118, 304, 44, "tray", "tile")}
{STRANDS}
<g class='fade' style='animation-delay:.3s'>{each("ALL ( Famille )", words(M, N(f"{_fy} + 5"), T("Famille[Nom]"), "body", "white", True) + words(XL - 16, N(f"{_fy} + 5"), T(num(_fv) + f' & "{NB}t"'), "body", "on-red", anchor="end"))}</g>
<g class='fade' style='animation-delay:1.1s'>{each("ALL ( Debouche )", words(XR + 22, N(f"{_dy} - 1"), T("Debouche[Débouché]"), "lead", tone('__m = "" || Debouche[Marché] = __m', "white", "seam"), True) + words(XR + 22, N(f"{_dy} + 17"), T(num(_ds) + f' & "{NB}t, " & ' + pct(f"DIVIDE ( {_ds}, __all )")), "small", tone('__m = "" || Debouche[Marché] = __m', "on-red", "seam")))}</g>
{words(720, 590, "Un spaghetti vaut 1 % du tonnage", "small", "on-red", anchor="middle")}""",
    FLOWS + f'VAR __line1 = {num("[Tonnes]")} & " tonnes " & SWITCH ( __m, "Export", "à l\'export", "Tunisie", "en Tunisie", "en douze mois" ) & "," '
    f'VAR __line2 = IF ( __m = "", "dont " & {pct("DIVIDE ( CALCULATE ( [Tonnes], Debouche[Marché] = " + Q + "Export" + Q + " ), __all )")} & " à l\'export.", {signed("[Croissance]")} & " sur un an." )')
_fact = lambda x, y, big, small: words(x, y, big, "num", "red") + words(x, y + 20, small, "small", "muted")
B1 = svg(W, 290, section(M, 22, 420, "Tonnes par mois", "en rouge, les mois de ramadan") + section(M + 460, 22, 500, "Les familles") + section(M + 1000, 22, 360, "Warda en vrai")
         + line(M + 440, 12, M + 440, 268) + line(M + 980, 12, M + 980, 268)
         + _fact(M + 1000, 82, "1997", "naissance de la marque") + _fact(M + 1190, 82, "N° 1", "des ventes de pâtes en Tunisie") + _fact(M + 1000, 158, "63 pays", "où Warda est exportée") + _fact(M + 1190, 158, "520 t", "de capacité par jour, au moins")
         + words(M + 1000, 222, "Seuls ces quatre repères sont publiés par la marque.", "small", "ink", True) + words(M + 1000, 240, "Sources : warda.tn et rose-blanche.com", "small", "muted"))


# Gamme: the pasta itself -----------------------------------------------------
def scatter(n, draw, seed, r=40):
    """Small shapes on a loose pile, placed by the golden angle."""
    return "".join(draw(round(r * math.sqrt((i + .5) / n) * math.cos(i * 2.4 + seed)), round(r * .8 * math.sqrt((i + .5) / n) * math.sin(i * 2.4 + seed)), (i * 47 + seed * 13) % 180) for i in range(n))


_tube = lambda d, w: f"<path d='{d}' class='o' stroke-width='{w + 3}'/><path d='{d}' class='p' stroke-width='{w}'/><path d='{d}' class='h' stroke-width='{w * .26:.1f}' transform='translate({-w * .14:.1f} {-w * .17:.1f})'/>"
_hole = lambda x, y, rx, ry, a=0: f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' transform='rotate({a} {x} {y})' class='k'/>"
_fan = lambda n, wide, top=-46: "".join(f"<path d='M{-wide + 2 * wide * i / (n - 1):.0f} {top}Q{(-wide + 2 * wide * i / (n - 1)) * .12:.0f} 4 {(wide - 2 * wide * i / (n - 1)) * .8:.0f} 47' class='{'p' if i % 2 else 'q'}' stroke-width='3.2'/>" for i in range(n))
_nest = lambda w, n: "".join(f"<ellipse rx='{44 - i * (30 / n):.0f}' ry='{30 - i * (21 / n):.0f}' cx='{(i % 3 - 1) * 2}' cy='{(i % 2) * 3 - 1}' transform='rotate({i * 31 % 50 - 25})' class='{'p' if i % 2 else 'q'}' stroke-width='{w}'/>" for i in range(n))


def plume(x, y, a):
    ribs = "".join(f"<path d='M-31 {k}H31' class='s' stroke-width='1.4'/>" for k in (-6, -1, 4, 9))
    return f"<g transform='translate({x} {y}) rotate({a})'><path d='M-40 -11H28L42 12H-26Z' class='f'/><path d='M-40 -11H28L31 -6H-37Z' class='l'/>{ribs}<path d='M28 -11Q44 -8 42 12Q27 8 28 -11Z' class='k2'/></g>"


def ressort():
    out = ""
    for i in range(6):
        y = -42 + i * 15
        out += f"<path d='M-21 {y + 9}C-25 {y - 4} 12 {y - 8} 22 {y - 3}C25 {y + 6} -8 {y + 10} -21 {y + 19}Z' class='f'/><path d='M-21 {y + 9}C-22 {y - 1} 10 {y - 6} 22 {y - 3}C10 {y} -12 {y + 3} -21 {y + 9}Z' class='l'/>"
    return f"<g transform='rotate(24)'>{out}</g>"


GRAINS = [(x + k % 2 * 3, 30 - k * 6, "l" if (x * 3 + k * 7) % 5 == 2 else "g") for k in range(11) for wide in [round(48 * math.sqrt(1 - (k / 11) ** 1.6))] for x in range(-wide, wide + 1, 8)]
SHAPES = {
    "spaghetti": f"<g transform='rotate(12)'>{_fan(15, 30)}<path d='M-9 2Q0 8 9 2' class='t' stroke-width='7'/></g>",
    "integral": f"<g transform='rotate(12)' class='w'>{_fan(15, 30)}<path d='M-9 2Q0 8 9 2' class='t' stroke-width='7'/></g>",
    "vermicelle": "<g transform='rotate(-58)'>" + "".join(f"<path d='M{-4 + (i * 7) % 11 - 40} {-15 + i * 2}Q0 {-15 + i * 2 + (i % 5 - 2) * 3} {36 + (i * 5) % 11} {-19 + i * 2.5:.1f}' class='{'p' if i % 2 else 'q'}' stroke-width='1.7'/>" for i in range(16)) + "</g>",
    "fell": "".join(f"<g transform='translate({x} {y}) rotate({a})'><rect x='-13' y='-22' width='26' height='44' class='f'/><rect x='-9' y='-22' width='5' height='44' class='l'/><ellipse cy='22' rx='13' ry='6' class='f'/><ellipse cy='-22' rx='13' ry='6' class='l'/><ellipse cy='-22' rx='9' ry='3.8' class='k2'/></g>" for x, y, a in ((-22, 6, -14), (22, -2, 20), (2, 16, 66))),
    "coude": _tube("M-32 22C-30 -30 30 -30 32 22", 19) + _hole(-32, 24, 8, 4) + _hole(32, 24, 8, 4),
    "coquillette": _tube("M-38 8C-36 -24 2 -24 2 6", 14) + _hole(-38, 10, 5.5, 3) + _hole(2, 8, 5.5, 3) + "<g transform='translate(20 18) rotate(200)'>" + _tube("M-18 10C-17 -18 17 -18 18 10", 14) + _hole(-18, 12, 5.5, 3) + _hole(18, 12, 5.5, 3) + "</g>",
    "plume": plume(-4, -17, -20) + plume(5, 19, 14),
    "ressort": ressort(),
    "langue": scatter(22, lambda x, y, a: f"<ellipse cx='{x}' cy='{y}' rx='10' ry='3.8' transform='rotate({a} {x} {y})' class='f'/>", 1),
    "cheveux": _nest(1.7, 13),
    "mhammas": scatter(34, lambda x, y, a: f"<circle cx='{x}' cy='{y}' r='5.6' class='f'/>", 3, 42),
    "lasagne": "".join(f"<g transform='translate({k * 7} {12 - k * 13}) skewX(-24)'><path d='M-34 -16q4 -5 8.5 0t8.5 0t8.5 0t8.5 0t8.5 0t8.5 0t8.5 0t8.5 0V16q-4 5 -8.5 0t-8.5 0t-8.5 0t-8.5 0t-8.5 0t-8.5 0t-8.5 0t-8.5 0Z' class='f'/><path d='M-30 -9H30' class='s' stroke-width='1.4'/></g>" for k in range(3)),
    "tagliatelle": _nest(6, 5),
    "hlalem": scatter(20, lambda x, y, a: f"<path d='M{x - 9} {y}h18' transform='rotate({a} {x} {y})' class='p' stroke-width='4.6'/>", 2),
    "naousser": scatter(21, lambda x, y, a: f"<rect x='{x - 8}' y='{y - 8}' width='16' height='16' rx='1.5' transform='rotate({a} {x} {y})' class='f'/>", 5),
    "couscous": "".join(f"<path d='{''.join(f'M{x} {y}h0' for x, y, tint in GRAINS if tint in tints)}' class='{c}' stroke-width='{w}'/>" for c, w, tints in (("o", 8.8, "gl"), ("p", 6.6, "g"), ("h", 6.6, "l"))),
}
PASTA = (f".p,.q,.o,.h,.s,.t{{fill:none;stroke-linecap:round;stroke:{role('gold')}}}.q{{stroke:{role('amber')}}}.o{{stroke:{role('brown')}}}.h,.s{{stroke:{role('light')}}}.s{{opacity:.55}}.t{{stroke:{role('white')}}}.f{{fill:{role('gold')};stroke:{role('brown')};stroke-width:1.2;stroke-linejoin:round}}"
         f".l{{fill:{role('light')}}}.k{{fill:{role('brown')}}}.k2{{fill:{role('brown')}}}.w .p{{stroke:{role('old-gold')}}}.w .q{{stroke:{role('brown')}}}")
CX, CY = 170, 168
_px, _py = f"( {M + CX / 2} + {CX} * MOD ( Produit[Place], 8 ) )", f"( 268 + {CY} * INT ( Produit[Place] / 8 ) )"
SEL = 'VAR __noms = CONCATENATEX ( VALUES ( Produit[Produit] ), "|" & Produit[Produit] & "|", "" ) VAR __fam = SELECTEDVALUE ( Produit[Famille], "" ) '
IN = 'CONTAINSSTRING ( __noms, "|" & Produit[Produit] & "|" )'
GAMME = stage(600, f"""<style>{PASTA}</style>{NOTE}{title(128, '__line1', '__line2')}{box(664, 132, 736, 44, "tray", "tile")}
{each("ALL ( Produit )", f"<g transform='translate({N(_px)} {N(_py)})' opacity='{S('IF ( ' + IN + ', ' + Q + '1' + Q + ', ' + Q + '.16' + Q + ' )')}'><ellipse cy='50' rx='{N('52 * ( 0.5 + 0.5 * SQRT ( DIVIDE ( [@t], __max ) ) )')}' ry='6' style='fill:{role('wine')}' opacity='.45'/><g class='pop' style='{after('0.04 * Produit[Place]')}'><g class='sway' style='{after('0 - 0.5 * Produit[Place]')}'><use href='#{S('Produit[Forme]')}' transform='scale({N('0.62 + 0.52 * SQRT ( DIVIDE ( [@t], __max ) )')})'/></g></g>"
  + words(0, 74, T("Produit[Produit]"), "body", "white", True, "middle") + words(0, 91, T(num("[@t]") + f' & "{NB}t, " & ' + signed("[@c]")), "small", tone("[@c] < 0", "light", "on-red"), anchor="middle") + "</g>").replace('ALL ( Produit )', '__t')}""",
    SEL + 'VAR __t = ADDCOLUMNS ( ALL ( Produit ), "@t", CALCULATE ( [Tonnes] ), "@c", CALCULATE ( [Croissance] ) ) VAR __max = MAXX ( __t, [@t] ) VAR __vu = FILTER ( __t, ' + IN + ' ) '
    'VAR __haut = TOPN ( 1, __vu, [@c], DESC ) VAR __bas = TOPN ( 1, __vu, [@c], ASC ) '
    f'VAR __line1 = MINX ( __haut, Produit[Produit] ) & " : " & {signed("MINX ( __haut, [@c] )")} & IF ( COUNTROWS ( __vu ) = 1, " sur un an.", "," ) VAR __line2 = IF ( COUNTROWS ( __vu ) = 1, {num("[Tonnes]")} & " tonnes en douze mois.", MINX ( __bas, Produit[Produit] ) & " : " & {signed("MINX ( __bas, [@c] )")} & "." )',
    "".join(f"<g id='{k}'>{v}</g>" for k, v in SHAPES.items()))
B2 = svg(W, 290, section(M, 22, 880, "Les produits, du plus vendu au moins vendu", T('IF ( __fam = "", "toute la gamme", __fam )')) + section(M + 940, 22, 420, "Tonnes par mois", T('IF ( __fam = "", "toute la gamme", __fam )')) + line(M + 910, 12, M + 910, 268), 'VAR __fam = SELECTEDVALUE ( Produit[Famille], "" ) ')
MW, MH = 160, 18
_m = "( ( Mois[Mois] - MINX ( ALL ( Mois[Mois] ), Mois[Mois] ) ) / 30.42 )"
MINI = svg(MW, MH, each("ADDCOLUMNS ( ALL ( Mois ), " + Q + "@t" + Q + ", CALCULATE ( [Tonnes] ) )", f"<rect class='rise' x='{N(f'13.3 * INT ( {_m} + 0.5 )')}' y='{N('18 - 18 * DIVIDE ( [@t], __h )')}' width='10.6' height='{N('18 * DIVIDE ( [@t], __h )')}' rx='1.5' style='fill:{tone('Mois[Ramadan] = 1', 'red', 'durum')}'/>", "Mois[Mois]"),
           "VAR __h = MAXX ( ALL ( Mois[Mois] ), [Tonnes] ) ", test="NOT ISBLANK ( [Tonnes] )")


# Régions: a tall map on the left ---------------------------------------------
PW = 640
BAND = 'IF ( {0} >= 0.85, "' + role("gold") + '", IF ( {0} >= 0.7, "' + role("seam") + '", "' + role("wine") + '" ) )'
MAPX, MAPY = 168, 124
CARTE = svg(W, 900, f"""<defs>{GOLD}<linearGradient id='side' x1='0' y1='0' x2='.5' y2='1'><stop offset='0' style='stop-color:{role('red')}'/><stop offset='1' style='stop-color:{role('deep')}'/></linearGradient></defs>
<path d='M0 0H{PW - 60}Q{PW + 60} 450 {PW - 60} 900H0Z' fill='url(#side)'/><path d='M{PW - 60} 0Q{PW + 60} 450 {PW - 60} 900' fill='none' stroke='url(#gold)' stroke-width='5'/>
<g transform='translate({MAPX} {MAPY})'><g transform='translate(0 7)' style='fill:{role('wine')}' opacity='.55'>{each("ALL ( Gouvernorat )", f"<path d='{S('Gouvernorat[Shape]')}'/>")}</g>
<g style='stroke:{role('on-red')};stroke-linejoin:round' stroke-width='1.1'>{each("__t", f"<path class='fade' d='{S('Gouvernorat[Shape]')}' style='fill:{S(BAND.format('[@p]'))};{after('0.0011 * Gouvernorat[Y]')}'/>", "Gouvernorat[Y]")}</g>
{each("__b", f"<g transform='translate({N('Gouvernorat[X]')} {N('Gouvernorat[Y]')})'><circle class='ping' r='15' style='fill:none;stroke:{role('white')}' stroke-width='2'/><circle r='5' style='fill:{role('white')}'/></g><path d='M{N('Gouvernorat[X] - 8')} {N('Gouvernorat[Y]')}H-22' style='fill:none;stroke:{role('white')}' stroke-width='1'/>" + words(-28, N("Gouvernorat[Y] - 2"), T("Gouvernorat[Gouvernorat]"), "lead", "white", True, "end") + words(-28, N("Gouvernorat[Y] + 15"), T(pct("[@p]")), "body", "on-red", anchor="end"))}</g>
{key(M, 806, "gold", "85 % ou plus")}{key(M, 828, "seam", "de 70 à 85 %")}{key(M, 850, "wine", "moins de 70 %")}
{words(M, 876, "Contours : geoBoundaries, OpenStreetMap (ODbL)", "cap", "on-red")}
{words(W - M, 47, "Concept avec données fictives", "small", "muted", anchor="end")}
<g transform='translate(660 0)'>{title(172, '__line1', '__line2', 'ink')}</g>{words(700, 248, "Part des rayons relevés où Warda est présente, un rayon par famille et par magasin", "small", "muted")}{box(700, 264, 700, 44, "tray", "tile")}
<g class='up' style='animation-delay:.3s'>{words(699, 378, T(pct("[Présence]")), "hero", "red")}{words(700, 402, T(num("[Rayons servis]") + ' & " rayons sur " & ' + num("[Rayons relevés]")), "body", "muted")}</g>
{each("__z", f"<g transform='translate({N('940 + 160 * __RANG')} 0)'>" + words(0, 352, T("Gouvernorat[Région]"), "lead", "ink", True) + words(0, 378, T(pct("[@p]")), "num", "ink") + box(0, 392, 130, 6, "line", "bar") + f"<rect class='wide' y='392' width='{N('130 * [@p]')}' height='6' rx='3' style='fill:{role('gold')}'/></g>")}
{section(700, 450, 700, "Les gouvernorats, du moins servi au mieux servi", T('IF ( __f = "", "toutes les familles", __f )'))}""",
    'VAR __f = SELECTEDVALUE ( Rayon[Famille], "" ) VAR __t = ADDCOLUMNS ( ALL ( Gouvernorat ), "@p", CALCULATE ( [Présence] ) ) VAR __b = TOPN ( 3, __t, [@p], ASC, Gouvernorat[Y], ASC ) VAR __1 = TOPN ( 1, __t, [@p], ASC, Gouvernorat[Y], ASC ) '
    'VAR __z = ADDCOLUMNS ( ALL ( Gouvernorat[Région] ), "@p", CALCULATE ( [Présence] ) ) VAR __n = COUNTROWS ( FILTER ( __t, [@p] < 0.7 ) ) + 0 '
    f'VAR __line1 = "À " & MINX ( __1, Gouvernorat[Gouvernorat] ) & ", " & {pct("1 - MINX ( __1, [@p] )")} & " des rayons" VAR __line2 = "sont vides. " & IF ( __n = 0, "Aucune zone", __n & IF ( __n = 1, " gouvernorat", " gouvernorats" ) ) & " sous 70{NB}%."').replace("__RANG", f'SWITCH ( Gouvernorat[Région], "Nord", 0, "Centre", 1, 2 )')


# Ramadan: how much to add before the peak ------------------------------------
SX, SW, FLOOR, TOP = 92, 98, 520, 158  # tonnes of stock
_ly = lambda v: f"( 322 - 92 * ( {v} - 2500 ) / 1800 )"  # demand and production, tonnes a week
_wx = f"( {SX} + {SW} * Semaine[Rang] )"
_h = f"( {TOP} * [@s] / 6000 )"
MOON = "M0 -15A15 15 0 1 0 13 8A12 12 0 1 1 0 -15Z"
PLAN = stage(600, f"""<rect x='{SX + SW * 7 - 8}' y='190' width='{SW * 5 - 2}' height='{FLOOR - 190}' rx='14' style='fill:{role('wine')}' opacity='.42'/><g class='pop'><path d='{MOON}' transform='translate({SX + SW * 7 + 18} 212) scale(.8)' style='fill:{role('gold')}'/></g>{words(SX + SW * 7 + 38, 217, "Ramadan 2027, dates attendues, hausse supposée", "small", "on-red")}
{NOTE}{title(128, '__line1', '__line2')}{words(932, 110, "Production en plus du 4 janvier au 28 février, en %", "small", "on-red")}{box(932, 118, 468, 44, "tray", "tile")}
<path d='{each("__s", f"{S('IF ( Semaine[Rang] = 0, ' + Q + 'M' + Q + ', ' + Q + 'L' + Q + ' )')}{N(_wx + ' + 40')} {N(_ly('[@d]'))}", "Semaine[Rang]")}L{SX + SW * 12 + 40} 336H{SX + 40}Z' class='fade' style='fill:{role('white')}' opacity='.1'/>
<path class='draw' pathLength='100' stroke-dasharray='100 101' d='{each("__s", f"{S('IF ( Semaine[Rang] = 0, ' + Q + 'M' + Q + ', ' + Q + 'L' + Q + ' )')}{N(_wx + ' + 40')} {N(_ly('[@d]'))}", "Semaine[Rang]")}' style='fill:none;stroke:{role('white')}' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'/>
<path class='draw' pathLength='100' stroke-dasharray='100 101' d='M{SX} {N(_ly("MINX ( FILTER ( __s, Semaine[Rang] = 0 ), [@p] )"))}{each("__s", f"V{N(_ly('[@p]'))}H{N(_wx + ' + 89')}", "Semaine[Rang]")}' style='fill:none;stroke:{role('gold')}' stroke-width='3' stroke-linejoin='round'/>
{words(SX, 206, "Par semaine, en tonnes", "small", "on-red")}<path d='M{SX} 226h18' style='stroke:{role('white')}' stroke-width='3'/>{words(SX + 25, 230, "demande", "small", "white", True)}<path d='M{SX + 96} 226h18' style='stroke:{role('gold')}' stroke-width='3'/>{words(SX + 121, 230, "production", "small", "gold", True)}
{line(SX - 8, FLOOR, SX + SW * 13 - 10, FLOOR, "ring", 2)}
{each("__s", f"<g class='rise' style='{after('0.05 * Semaine[Rang]')}'><rect x='{N(_wx)}' y='{N(f'{FLOOR} - {_h}')}' width='80' height='{N(_h)}' rx='3' fill='url(#grain)'/></g>"
   + when("[@s] > 0", words(N(f"{_wx} + 40"), N(f"{FLOOR} - {_h} - 8"), T(num("[@s]")), "body", "white", True, "middle"))
   + when("[@m] > 0", f"<g class='up' style='{after('0.5 + 0.05 * Semaine[Rang]')}'><rect x='{N(_wx)}' y='{N(f'{FLOOR} - 8 - {TOP} * [@m] / 6000 - 34')}' width='80' height='{N(f'{TOP} * [@m] / 6000 + 34')}' rx='4' style='fill:{role('white')}'/>" + words(N(f"{_wx} + 40"), FLOOR - 24, T(f'"−" & {num("[@m]")}'), "lead", "red-strong", True, "middle") + "</g>")
   + words(N(f"{_wx} + 40"), FLOOR + 20, T("Semaine[Libellé]"), "small", "on-red", anchor="middle"))}
{key(SX, 566, "gold", "stock en fin de semaine, en tonnes")}<rect x='{SX + 250}' y='557' width='12' height='10' rx='2' style='fill:{role('white')}'/>{words(SX + 268, 566, "tonnes manquantes", "small", "on-red")}""",
    'VAR __r = SELECTEDVALUE ( Renfort[Renfort], 0 ) VAR __s = ADDCOLUMNS ( ALL ( Semaine ), "@s", CALCULATE ( COALESCE ( [Stock], 0 ) ), "@m", CALCULATE ( COALESCE ( [Manque], 0 ) ), "@d", CALCULATE ( [Demande] ), "@p", CALCULATE ( [Production] ) ) VAR __manque = COALESCE ( [Manque], 0 ) VAR __c = ADDCOLUMNS ( ALL ( Renfort[Renfort] ), "@c", CALCULATE ( [Coût total] ) ) VAR __best = MINX ( TOPN ( 1, __c, [@c], ASC ), Renfort[Renfort] ) '
    f'VAR __line1 = IF ( __r = 0, "Sans renfort, il manque " & {num("__manque")} & "{NB}t.", IF ( __manque = 0, "Avec " & __r & "{NB}% de plus, rien ne manque.", "Avec " & __r & "{NB}% de plus, il manque " & {num("__manque")} & "{NB}t." ) ) '
    f'VAR __line2 = IF ( __r = __best, "C\'est le choix le moins cher.", "Le moins cher : produire " & __best & "{NB}% de plus." )',
    f"<linearGradient id='grain' x1='0' x2='1' y1='0' y2='0'><stop offset='0' style='stop-color:{role('amber')}'/><stop offset='.35' style='stop-color:{role('durum')}'/><stop offset='1' style='stop-color:{role('ring')}'/></linearGradient>")
_cx, _ch = "( 1010 + Renfort[Renfort] / 5 * 66 )", 142
_bar = lambda below, v, fill: f"<rect x='{N(_cx)}' y='{N(f'232 - {_ch} * ( {below} + {v} ) / __top')}' width='50' height='{N(f'{_ch} * {v} / __top')}' style='fill:{role(fill)}'/>"
B4 = svg(W, 290, section(M, 22, 420, "Tonnes manquantes par semaine") + section(M + 460, 22, 470, "Le plan, semaine par semaine") + section(M + 970, 22, 390, "Coût de chaque choix", "en milliers de TND")
         + words(M + 970, 50, f"Hypothèses, TND par tonne : perte {LOST}, heures {OVERTIME}, stock {STORAGE} par semaine", "cap", "muted")
         + line(M + 440, 12, M + 440, 268) + line(M + 950, 12, M + 950, 268)
         + each("__c", f"<g class='rise' style='{after('0.06 * Renfort[Renfort] / 5')}' opacity='{S('IF ( Renfort[Renfort] = __r, ' + Q + '1' + Q + ', ' + Q + '.5' + Q + ' )')}'>" + _bar("0", "[@k]", "gold") + _bar("[@k]", "[@h]", "old-gold") + _bar("( [@k] + [@h] )", "[@l]", "red") + "</g>"
                + words(N(f"{_cx} + 25"), N(f"224 - {_ch} * [@c] / __top"), I("[@c]"), "body", tone("Renfort[Renfort] = __r", "red-strong", "ink"), True, "middle") + words(N(f"{_cx} + 25"), 250, T('IF ( Renfort[Renfort] = 0, "", "+" ) & Renfort[Renfort] & "' + NB + '%"'), "small", tone("Renfort[Renfort] = __r", "red-strong", "muted"), True, "middle"))
         + key(1010, 274, "red", "ventes perdues", "muted") + key(1126, 274, "old-gold", "heures en plus", "muted") + key(1240, 274, "gold", "stockage", "muted"),
         'VAR __r = SELECTEDVALUE ( Renfort[Renfort], 0 ) VAR __c = ADDCOLUMNS ( ALL ( Renfort[Renfort] ), "@l", CALCULATE ( COALESCE ( [Coût ventes perdues], 0 ) ), "@h", CALCULATE ( COALESCE ( [Coût heures], 0 ) ), "@k", CALCULATE ( COALESCE ( [Coût stockage], 0 ) ), "@c", CALCULATE ( [Coût total] ) ) VAR __top = MAXX ( __c, [@c] ) ')

CARDS = {"Card logo": emblem(), "Card ventes": VENTES, "Card ventes bas": B1, "Card gamme": GAMME, "Card gamme bas": B2, "Card mois": MINI, "Card carte": CARTE, "Card plan": PLAN, "Card plan bas": B4}


# Pages ------------------------------------------------------------------------
def page(b, name, grid):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    return p


def top(b, p, x=658):
    """Logo in the middle, native tabs on the left."""
    picture(b, p, "Card logo", (x, 2, 124, 124), "Logo Warda", 0)
    n = Native(b, p)
    n.tabs((M - 10, 24, 400, 36), len(NAMES))
    for part in p.visuals[-1]["visual"]["objects"]["fill"]:
        if part.get("selector", {}).get("id") == "selected":
            part["properties"]["fillColor"] = n.fixed("white")
    for part in p.visuals[-1]["visual"]["objects"]["text"]:
        if part.get("selector", {}).get("id") == "selected":
            part["properties"]["fontColor"] = n.fixed("red")
    return n


def open_table(b, p):
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"))


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    p1 = page(b, "Ventes", grid)
    picture(b, p1, "Card ventes", (0, 0, W, 608), "Cent spaghettis relient les familles de produits à leurs débouchés", 0)
    n = top(b, p1)
    slicer(b, p1, "marche", (1101, 123, 294, 34), "Debouche", "Marché", count=2, size=10, radius=RADIUS["control"])
    picture(b, p1, "Card ventes bas", (0, 608, W, 290), "Titres des graphiques et repères réels de la marque", 0)
    n.chart("mois", (M, 652, 420, 232), "columnChart", col("Mois", "Mois"), m("Tonnes"), "Color mois", "Tonnes vendues par mois, les mois de ramadan en rouge", axis="Categorical")
    n.table("familles", (M + 452, 652, 516, 236), [(col("Produit", "Famille"), "Famille", 128, left), (m("Tonnes"), "Tonnes", 76), (m("Barre tonnes"), " ", 120, {"bar": "gold", "left": True}), (m("Croissance"), "Sur un an", 82, {"color": "Color croissance"}), (m("Marge par tonne"), "Marge, TND/t", 104)], (m("Tonnes"), "Descending"), "Tonnes, croissance et marge par famille")
    open_table(b, p1)

    p2 = page(b, "Gamme", grid)
    picture(b, p2, "Card gamme", (0, 0, W, 608), "Seize produits dessinés à la taille de leurs ventes", 0)
    n = top(b, p2)
    slicer(b, p2, "famille", (669, 137, 726, 34), "Produit", "Famille", count=7, size=9, radius=RADIUS["control"])
    picture(b, p2, "Card gamme bas", (0, 608, W, 290), "Titres du tableau et du graphique", 0)
    n.table("produits", (M - 8, 652, 898, 236), [(col("Produit", "Produit"), "Produit", 142, left), (col("Produit", "Famille"), "Famille", 118, left), (m("Tonnes"), "Tonnes", 72), (m("Card mois"), "Déc. 2025 à nov. 2026", 176, left), (m("Croissance"), "Sur un an", 78, {"color": "Color croissance"}), (m("Part export"), "Export", 70), (m("Marge par tonne"), "Marge, TND/t", 100)], (m("Tonnes"), "Descending"), "Ventes, croissance, export et marge par produit", image=(MW, MH))
    open_table(b, p2)
    n.chart("courbe", (M + 940, 652, 420, 232), "lineChart", col("Mois", "Mois"), m("Tonnes"), "Color line", "Tonnes vendues par mois pour la famille choisie")

    p3 = page(b, "Régions", grid)
    picture(b, p3, "Card carte", (0, 0, W, 900), "Carte des 24 gouvernorats selon la présence de Warda en rayon", 0)
    n = top(b, p3, 530)
    slicer(b, p3, "rayon", (705, 269, 690, 34), "Rayon", "Famille", count=7, size=9, radius=RADIUS["control"])
    n.table("gouvernorats", (692, 490, 716, 390), [(col("Gouvernorat", "Gouvernorat"), "Gouvernorat", 130, left), (col("Gouvernorat", "Région"), "Région", 80, left), (m("Présence"), "Présence", 80, {"color": "Color rayon"}), (m("Barre présence"), " ", 190, {"bar": "gold", "left": True}), (m("Rayons vides"), "Rayons vides", 100), (m("Rayons relevés"), "Rayons relevés", 120)], (m("Présence"), "Ascending"), "Présence en rayon par gouvernorat")
    open_table(b, p3)

    p4 = page(b, "Ramadan", grid)
    picture(b, p4, "Card plan", (0, 0, W, 608), "Stock et tonnes manquantes de chaque semaine jusqu'à la fin du ramadan", 0)
    n = top(b, p4)
    slicer(b, p4, "renfort", (937, 123, 458, 34), "Renfort", "Renfort", 0, count=6, size=10, radius=RADIUS["control"])
    picture(b, p4, "Card plan bas", (0, 608, W, 290), "Coût de chaque niveau de renfort", 0)
    n.chart("manque", (M, 652, 420, 232), "columnChart", col("Semaine", "Semaine"), m("Manque"), "Color line", "Tonnes manquantes par semaine", span=(0, 1000), axis="Categorical")
    n.table("plan", (M + 452, 652, 486, 236), [(col("Semaine", "Semaine"), "Semaine du", 92, left), (m("Demande"), "Demande", 78), (m("Production"), "Production", 86), (m("Stock"), "Stock", 74, {"color": "Color stock"}), (m("Manque"), "Manque", 76, {"color": "Color manque"})], (col("Semaine", "Semaine"), "Ascending"), "Demande, production, stock et manque par semaine")
    open_table(b, p4)
    return [p1, p2, p3, p4]
