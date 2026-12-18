"""Rapport Banque de Tunisie : quatre pages. Chacune pose une scène bleue avec la réponse en titre, puis le détail sur fond blanc.

La scène reprend le logo : une feuille au coin replié, avec le guilloché des billets en filigrane.
À importer après que report.py a mis les couleurs de la banque à la place de celles du générateur.
"""
import json
import math
from pathlib import Path

import system
from frame import picture, slicer
from kit import color, headline, open_table, section
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import KM, MAP, RADAR

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, M, GAP, EDGE = 1440, 40, 40, 566
NAMES = ["Synthèse", "Réseau", "Croissance", "Simulateur"]
Q = chr(34)
dec = lambda e: f'FORMAT ( {e}, "0.0", "fr-FR" )'
num = lambda e: f'FORMAT ( {e}, "#,0", "fr-FR" )'
signed = lambda e: f'FORMAT ( {e}, "+0.0;-0.0;0.0", "fr-FR" )'
pct = lambda e: f'FORMAT ( 100 * {e}, "0", "fr-FR" ) & " %"'

# Les pièces circulent le long des flux : des points espacés de 5, décalés de 100.
system.MOTION = system.MOTION.replace("@media(", ".coins{animation:flow 14s linear infinite}.sweep{transform-origin:0 0;animation:turn 7s linear infinite}@media(", 1).replace(".fly,.flow,.ping{", ".fly,.flow,.ping,.coins,.sweep{")


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color evolution": color([('IF ( SELECTEDVALUE ( Postes[Poste] ) = "Contentieux", [Évolution 1 an] > 0, [Évolution 1 an] < 0 )', "red-strong")], "ink"),
          "Color region": color([('SELECTEDVALUE ( Agences[Région] ) = "Grand Tunis"', "amber")], "blue"),
          "Color total": color([("SELECTEDVALUE ( Postes[Année] ) = 2025", "amber")], "blue"),
          "Color ecart": color([("[Ligne écart] = 0", "muted")], "ink"),
          "Color simule": color([("[Écart résultat] < 0", "red")], "blue")}


# Éléments communs -------------------------------------------------------------
def rosette(r, depth, petals, turns=24):
    """Courbe de guilloché : un seul tracé, répété en rotation."""
    pts = [((r + depth * math.cos(petals * a)) * math.cos(a), (r + depth * math.cos(petals * a)) * math.sin(a)) for a in (2 * math.pi * k / 96 for k in range(97))]
    d = "M" + " ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    step = 360 / petals / turns
    return d, "".join(f"<use href='#g{petals}' transform='rotate({k * step:.2f})'/>" for k in range(turns))


def stage():
    """Fond commun : la feuille bleue, le guilloché qui tourne lentement et le coin replié. Aucun filtre ne le change, il ne redémarre donc jamais."""
    f, (d1, u1), (d2, u2) = 58, rosette(250, 74, 8, 16), rosette(128, 46, 6, 14)
    sheet = f"M0 0H{W}V{EDGE - f}L{W - f} {EDGE}H0Z"
    return svg(W, 600, f"""<defs><linearGradient id='sky' x1='0' y1='0' x2='.5' y2='1'><stop offset='0' style='stop-color:{role('deep')}'/><stop offset='1' style='stop-color:{role('blue')}'/></linearGradient>
<radialGradient id='halo'><stop offset='0' style='stop-color:{role('sky')};stop-opacity:.42'/><stop offset='1' style='stop-color:{role('sky')};stop-opacity:0'/></radialGradient>
<linearGradient id='fold' x1='0' y1='0' x2='.6' y2='.6'><stop offset='0' style='stop-color:{role('white')}'/><stop offset='1' style='stop-color:{role('ice')}'/></linearGradient>
<filter id='lift' x='-5%' y='-5%' width='110%' height='115%'><feDropShadow dx='0' dy='8' stdDeviation='9' style='flood-color:{role('deep')};flood-opacity:.28'/></filter><clipPath id='in'><path d='{sheet}'/></clipPath><path id='g8' d='{d1}'/><path id='g6' d='{d2}'/></defs>
<path d='{sheet}' fill='url(#sky)' filter='url(#lift)'/><g clip-path='url(#in)'><circle cx='900' cy='300' r='520' fill='url(#halo)'/>
<g transform='translate(1010 300)' style='fill:none;stroke:{role('coast')}' stroke-width='.7' opacity='.24'><g class='turn' style='animation-duration:240s'>{u1}</g><g class='turn' style='animation-duration:170s;animation-direction:reverse'>{u2}</g></g></g>
<path d='M{W - f} {EDGE}L{W} {EDGE - f}Q{W - f + 8} {EDGE - f - 4} {W - f + 6} {EDGE - f + 6}Q{W - f + 8} {EDGE - 26} {W - f} {EDGE}Z' fill='url(#fold)' filter='url(#lift)'/>""")


def logo():
    w, h = LOGO["size"]
    return svg(w, h, f"<image width='{w}' height='{h}' href='data:image/png;base64,{LOGO['png']}'/>")


def chrome():
    return words(98, 36, "Banque de Tunisie", "lead", "white", True) + words(98, 54, "Nous réaliserons vos vœux", "small", "on-blue") + words(W - M, 43, "Maquette, chiffres publiés 2021 à 2025", "small", "on-blue", anchor="end")


def title(y, one, two, three):
    """La réponse en deux lignes, puis une précision. Tout est calculé."""
    return headline(M, y, [(one, "white"), (two, "yellow")], three, 34, "on-blue")


def scene(body, variables="", defs=""):
    return svg(W, 600, f"<defs>{defs}</defs>{chrome()}{body}", variables)


def foot(source):
    return words(M, 284, source, "cap", "muted")


# Synthèse : du produit net bancaire au résultat --------------------------------
PX = 0.42  # pixels par million de dinars
IN = [("Marge intérêts", "Marge d'intérêts", "sky"), ("Portefeuille titres", "Portefeuille titres", "ice"), ("Commissions nettes", "Commissions nettes", "sky"), ("Portefeuille commercial", "Portefeuille commercial", "ice")]
OUT = [("Résultat net", "Résultat net", "yellow"), ("Personnel", "Salaires", "coast"), ("Impôts", "Impôts", "coast"), ("Fonctionnement", "Fonctionnement et amortissements", "coast"), ("Provisions", "Provisions", "coast"), ("Autres pertes", "Autres pertes", "coast")]
LEFT, MID, RIGHT, TOP_IN, TOP_OUT, TOP_MID, GAP_IN, GAP_OUT = 262, 668, 1120, 282, 112, 236, 11, 34


def river():
    v, left, right = "", "", ""
    for i, (m, _, _) in enumerate(IN):
        v += f"VAR __i{i} = {PX} * [{m}] "
    for i, (m, _, _) in enumerate(OUT):
        v += f"VAR __o{i} = {PX} * [{m}] "
    total = lambda k, n: " + ".join([f"__{k}{j}" for j in range(n)]) or "0"
    lanes = lambda path, w, delay: "".join(f"<g transform='translate(0 {N(f'{o} * {w}')})'><path class='coins' d='{path}' pathLength='100' stroke-dasharray='.01 4.99' stroke-linecap='round' style='stroke:{role('white')};animation-delay:-{delay + k * 1.7:.1f}s' stroke-width='2.4' opacity='.75'/></g>" for k, o in enumerate((-.3, 0, .3)))

    def ribbon(path, w, hue, wait, rich):
        return f"<path class='draw' d='{path}' pathLength='100' stroke-dasharray='100' style='stroke:{role(hue)};animation-delay:{wait}s' stroke-width='{N(w)}' opacity='{'.95' if hue == 'yellow' else '.62'}'/>" + (f"<g class='fade' style='animation-delay:{wait + 1:.1f}s'>{lanes(path, w, wait)}</g>" if rich else "")
    for i, (m, label, hue) in enumerate(IN):
        a, b = f"{TOP_IN + i * GAP_IN} + {total('i', i)} + __i{i} / 2", f"{TOP_MID} + {total('i', i)} + __i{i} / 2"
        left += ribbon(f"M{LEFT} {N(a)}C{LEFT + 190} {N(a)} {MID - 190} {N(b)} {MID} {N(b)}", f"__i{i}", hue, .1 * i, i < 4)
        right += words(M, N(a + " + 4.5"), label, "body", "on-blue") + words(LEFT - 12, N(a + " + 4.5"), T(dec(f"[{m}]")), "body", "white", True, "end")
    for i, (m, label, hue) in enumerate(OUT):
        a, b = f"{TOP_MID} + {total('o', i)} + __o{i} / 2", f"{TOP_OUT + i * GAP_OUT} + {total('o', i)} + __o{i} / 2"
        show = lambda s: when(f"__o{i} > 0", s) if i == 5 else s
        left += show(ribbon(f"M{MID + 12} {N(a)}C{MID + 210} {N(a)} {RIGHT - 210} {N(b)} {RIGHT} {N(b)}", f"__o{i}", hue, .7 + .08 * i, i < 5))
        big = i == 0
        right += show(f"<g class='up' style='animation-delay:{1.3 + .08 * i:.2f}s'>" + (f"<text x='{RIGHT + 14}' y='{N(b + ' + 8')}' class='hero' style='fill:{role('yellow')};font-size:44px'>{T(dec(f'[{m}]'))}</text>" + words(RIGHT + 16, N(b + " + 29"), T(f'"Résultat net, " & {pct("[Part résultat]")} & " du PNB"'), "body", "white") if big
                      else words(RIGHT + 14, N(b + " - 1"), T(dec(f"[{m}]")), "lead", "white", True) + words(RIGHT + 14, N(b + " + 15"), label, "small", "on-blue")) + "</g>")
    # Les autres produits ne font pas partie du PNB : ils rejoignent le flux sous la barre.
    foot_y = f"{TOP_MID} + {PX} * [PNB]"
    left += f"<path class='draw' d='M{MID - 10} {N(foot_y + ' + 48')}C{MID - 10} {N(foot_y + ' + 16')} {MID - 6} {N(foot_y + ' + __g / 2')} {MID + 12} {N(foot_y + ' + __g / 2')}' pathLength='100' stroke-dasharray='100' style='stroke:{role('ice')};animation-delay:.6s' stroke-width='{N('__g')}'/>"
    right += words(MID - 10, N(foot_y + " + 64"), "Autres produits <tspan style='font-weight:600;fill:" + role("white") + "'>" + T(dec("[Autres gains]")) + "</tspan>", "small", "on-blue", anchor="middle")
    return v + f"VAR __g = {PX} * [Autres gains] ", left, right


_v, _flows, _labels = river()
_all = " + ".join(f"__i{j}" for j in range(len(IN)))
HERO = scene(f"""<g fill='none'>{_flows}</g><g class='rise' style='animation-delay:.45s'><rect x='{MID}' y='{TOP_MID - 6}' width='12' height='{N(_all + ' + 12')}' rx='6' style='fill:{role('white')}'/></g>
<g class='up' style='animation-delay:.6s'><text x='{MID + 6}' y='{TOP_MID - 22}' text-anchor='middle' class='num' style='fill:{role('white')}'>{T(dec('[PNB]'))}</text>{words(MID + 6, TOP_MID - 58, "Produit net bancaire", "small", "on-blue", anchor="middle")}</g>{_labels}
{title(124, f'"Sur 100 dinars de PNB,"', f'{num("100 * [Part résultat]")} & " restent en résultat."', f'"Exercice " & __a & ", en millions de dinars."')}{box(W - M - 330, 64, 330, 36, "tray", "tile")}""", "VAR __a = [An] " + _v)

YEARS = "ALL ( Comptes[Année] )"
_cw = (W - 2 * M - 3 * GAP) / 4
_cx = [round(M + i * (_cw + GAP)) for i in range(4)]


def fact(i, name, value, unit, note):
    return section(_cx[i], 22, _cw, name) + f"<text x='{_cx[i] - 1}' y='86' class='hero' style='fill:{role('blue')};font-size:44px'>{value}<tspan class='lead' dx='6' letter-spacing='0' style='fill:{role('muted')}'>{unit}</tspan></text>" + words(_cx[i], 112, T(note), "body")


def change(now, before, unit=" %", points=False):
    move = f"100 * ( {now} - {before} )" if points else f"100 * DIVIDE ( {now} - {before}, {before} )"
    return f'IF ( ISBLANK ( {before} ), "Première année de la série", {signed(move)} & "{unit} sur un an" )'


def columns(i, measure, label, top):
    """Cinq colonnes depuis zéro, l'année choisie en orange."""
    x, h = f"{_cx[i]} + 62 * ( Comptes[Année] - 2021 )", f"84 * DIVIDE ( {measure}, {top} )"
    return each(YEARS, f"<g class='rise' style='{after('0.07 * ( Comptes[Année] - 2021 )')}'>" + box(N(x), N(f"240 - {h}"), 48, N(h), tone("Comptes[Année] = __a", "amber", "subtle"), "bar") + "</g>"
                + words(N(f"{x} + 24"), N(f"234 - {h}"), T(label), "small", tone("Comptes[Année] = __a", "ink", "muted"), True, "middle") + words(N(f"{x} + 24"), 258, T('"" & Comptes[Année]'), "cap", "muted", anchor="middle"))


_card = f"{_cx[3]} + 62 * ( Comptes[Année] - 2021 )"
_cash, _pay = "84 * DIVIDE ( [Retraits DAB], __flux )", "84 * DIVIDE ( [Paiements carte], __flux )"
FACTS = svg(W, 290, f"""{fact(0, "Produit net bancaire", T(dec("[PNB]")), "MDT", change("[PNB]", "[PNB avant]"))}{columns(0, "[PNB]", num("[PNB]"), "__pnb")}
{fact(1, "Résultat net", T(dec("[Résultat net]")), "MDT", change("[Résultat net]", "[Résultat avant]"))}{columns(1, "[Résultat net]", num("[Résultat net]"), "__net")}
{fact(2, "Coefficient d'exploitation", T(dec("100 * [Coefficient exploitation]")), "%", change("[Coefficient exploitation]", "[Coefficient avant]", " point", True))}{columns(2, "[Coefficient exploitation]", dec("100 * [Coefficient exploitation]"), "__coef")}
{fact(3, "La carte gagne du terrain", T(num("100 * [Part carte]")), "% des flux par carte", change("[Paiements carte]", "[Cartes avant]", " % de paiements"))}{each(YEARS, f"<g class='rise' style='{after('0.07 * ( Comptes[Année] - 2021 )')}'>" + box(N(_card), N(f"240 - {_cash}"), 48, N(_cash), "subtle", "bar") + box(N(_card), N(f"238 - {_cash} - {_pay}"), 48, N(_pay), tone("Comptes[Année] = __a", "amber", "blue"), "bar") + "</g>" + words(N(f"{_card} + 24"), N(f"232 - {_cash} - {_pay}"), T(f'{num("100 * [Part carte]")} & " %"'), "small", tone("Comptes[Année] = __a", "ink", "muted"), True, "middle") + words(N(f"{_card} + 24"), 258, T('"" & Comptes[Année]'), "cap", "muted", anchor="middle"))}
{"".join(line(x - GAP / 2, 12, x - GAP / 2, 258) for x in _cx[1:])}{foot("Source : rapport annuel 2025, pages 28 à 36. Carte : TPE et e-commerce, comparés aux retraits DAB (en gris). Maquette non officielle, MDT : millions de dinars.")}""",
            f"VAR __a = [An] VAR __pnb = MAXX ( {YEARS}, [PNB] ) VAR __net = MAXX ( {YEARS}, [Résultat net] ) VAR __coef = MAXX ( {YEARS}, [Coefficient exploitation] ) VAR __flux = MAXX ( {YEARS}, [Retraits DAB] + [Paiements carte] ) ")

# Réseau ---------------------------------------------------------------------
ON = "CONTAINSSTRING ( __regions, Agences[Région] )"
CAPITAL = 'Agences[Région] = "Grand Tunis"'
RX, RY = RADAR
R = 200
_beam = f"M0 0L{R * math.cos(math.radians(-32)):.1f} {R * math.sin(math.radians(-32)):.1f}A{R} {R} 0 0 1 {R} 0Z"
GROUND = svg(W, 600, f"""<defs><clipPath id='sheet'><path d='M0 0H{W}V508L1382 {EDGE}H0Z'/></clipPath><linearGradient id='south' x2='0' y2='1'><stop offset='.72' stop-color='#fff'/><stop offset='1' stop-color='#000'/></linearGradient><mask id='melt'><rect width='{W}' height='{EDGE}' fill='url(#south)'/></mask>
<radialGradient id='dish'><stop offset='0' style='stop-color:{role('land')}'/><stop offset='1' style='stop-color:{role('deep')}'/></radialGradient><linearGradient id='beam' x1='0' y1='0' x2='1' y2='.4'><stop offset='0' style='stop-color:{role('sky')};stop-opacity:0'/><stop offset='1' style='stop-color:{role('ice')};stop-opacity:.5'/></linearGradient></defs>
<g clip-path='url(#sheet)'><g mask='url(#melt)' stroke-linejoin='round'><path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='5' opacity='.35'/><path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='.8'/></g></g>
<g style='fill:none;stroke:{role('coast')}' stroke-dasharray='3 4' opacity='.8'><path d='M762 138L{RX - 60} {RY - R + 9}M762 166L{RX - 60} {RY + R - 9}'/><circle cx='758' cy='152' r='15' stroke-dasharray='none'/></g>
<circle cx='{RX}' cy='{RY}' r='{R}' fill='url(#dish)' style='stroke:{role('coast')}' stroke-width='1.5'/>
<g style='fill:none;stroke:{role('coast')}' opacity='.55'>{"".join(f"<circle cx='{RX}' cy='{RY}' r='{KM * k:.0f}'/>" for k in (5, 10, 15, 20))}<path d='M{RX - R} {RY}H{RX + R}M{RX} {RY - R}V{RY + R}'/></g>
<g transform='translate({RX} {RY})'><g class='sweep'><path d='{_beam}' fill='url(#beam)'/></g></g>{"".join(words(RX + 4, RY + KM * k - 4, f"{k} km", "cap", "on-blue") for k in (10, 15, 20))}{words(RX, RY + R + 24, "Le Grand Tunis, distance au siège", "small", "on-blue", anchor="middle")}""")
_seen = S(f'IF ( {ON}, "1", ".22" )')
_hue = S(f'IF ( {CAPITAL}, "{role("yellow")}", "{role("white")}" )')
DOTS = scene(f"""<g>{each("ALL ( Agences )", f"<circle class='pop' cx='{N('Agences[Carte x]')}' cy='{N('Agences[Carte y]')}' r='{S(f'IF ( {ON}, "3.4", "2" )')}' opacity='{_seen}' style='fill:{_hue};{after('0.1 + Agences[Km du siège] / 260')}'/>")}</g>
<g>{each(f"FILTER ( ALL ( Agences ), {CAPITAL} )", f"<circle class='pop' cx='{N('Agences[Radar x]')}' cy='{N('Agences[Radar y]')}' r='4.2' opacity='{_seen}' style='fill:{role('yellow')};{after('0.3 + Agences[Km du siège] / 18')}'/>")}</g>
<circle class='ping' cx='{RX}' cy='{RY}' r='12' style='fill:none;stroke:{role('white')}' stroke-width='1.5'/><circle cx='{RX}' cy='{RY}' r='6' style='fill:{role('white')};stroke:{role('amber')}' stroke-width='3'/>{words(RX + 12, RY - 12, "Siège", "small", "white", True)}
<g stroke-width='3' stroke-linejoin='round' style='stroke:{role('deep')};stroke-opacity:.7;paint-order:stroke'>{"".join(words(x, y, n, "small", "white", True, a) for n, x, y, a in (("Bizerte", 726, 94, "end"), ("Sousse", 822, 254, "start"), ("Sfax", 820, 368, "start"), ("Gabès", 738, 462, "end"), ("Djerba", 838, 458, "start"), ("Tozeur", 590, 464, "end"), ("Le Kef", 622, 212, "end"), ("Kasserine", 606, 326, "end")))}</g>
{title(150, '__line1', '__line2', '__line3')}{words(M, 276, "Région", "small", "on-blue")}{box(M, 286, 372, 78, "tray", "tile")}
<g class='up' style='animation-delay:.34s'><text x='{M - 2}' y='446' class='hero' style='fill:{role('white')}'>{I("[Points]")}</text>{words(M, 472, "points de contact", "body", "on-blue")}<text x='{M + 188}' y='446' class='hero' style='fill:{role('white')}'>{I("[Km moyen]")}<tspan class='num' dx='6'>km</tspan></text>{words(M + 190, 472, "du siège en moyenne", "body", "on-blue")}</g>""",
             f'VAR __regions = CONCATENATEX ( VALUES ( Agences[Région] ), Agences[Région], "|" ) VAR __r = SELECTEDVALUE ( Agences[Région], "" ) VAR __all = COUNTROWS ( ALL ( Agences ) ) VAR __tunis = COUNTROWS ( FILTER ( ALL ( Agences ), {CAPITAL} ) ) '
             f'VAR __towns = COUNTROWS ( VALUES ( Agences[Gouvernorat] ) ) VAR __line1 = IF ( __r = "", pLead, __r & " :" ) VAR __line2 = IF ( __r = "", {pct("DIVIDE ( __tunis, __all )")} & " dans le Grand Tunis.", {pct("[Part réseau]")} & " du réseau." ) '
             f'VAR __line3 = __towns & " gouvernorats couverts" & IF ( __r = "", " sur 24.", " dans cette région." ) '.replace("pLead", f'__all & " points de contact,"'))
NET = svg(W, 290, section(M, 22, 380, "Par gouvernorat") + section(M + 420, 22, 380, "Du plus proche au plus loin du siège") + section(M + 840, 22, 520, "Par région", "points de contact") + line(M + 400, 12, M + 400, 262) + line(M + 820, 12, M + 820, 262)
          + foot("Source : carte des agences de bt.com.tn, décembre 2026, siège, centres d'affaires et bureaux de change compris. Le rapport annuel 2025 compte 124 agences. Maquette non officielle."))

# Croissance -----------------------------------------------------------------
HX, HY, SX, SY = 30, 12, 62, 24


def tower(x, y, h, hue, delay):
    """Tour en perspective : deux faces et un toit, ombrés par-dessus une seule couleur."""
    return (f"<g transform='translate({N(x)} {N(y)})'><g class='rise' style='fill:{hue};{after(delay)}'><path d='M-{HX} 0l{HX} {HY}v{N(f'0 - {h}')}l-{HX} -{HY}z'/><path d='M0 {HY}l{HX} -{HY}v{N(f'0 - {h}')}l-{HX} {HY}z'/><path d='M0 {HY}l{HX} -{HY}v{N(f'0 - {h}')}l-{HX} {HY}z' style='fill:{role('deep')}' opacity='.38'/>"
            f"<path d='M-{HX} {N(f'0 - {h}')}l{HX} {HY}l{HX} -{HY}l-{HX} -{HY}z'/><path d='M-{HX} {N(f'0 - {h}')}l{HX} {HY}l{HX} -{HY}l-{HX} -{HY}z' style='fill:{role('white')}' opacity='.34'/></g></g>")


def floor(x0, y0, cols, rows):
    """Sol quadrillé. `rows` est du DAX."""
    p = lambda i, j: f"{N(f'{x0} + {SX} * ( {i} - ( {j} ) )')} {N(f'{y0} + {SY} * ( {i} + ( {j} ) )')}"
    return f"<path d='M{p(-.6, '-0.6')}L{p(cols - .4, '-0.6')}L{p(cols - .4, f'{rows} - 0.4')}L{p(-.6, f'{rows} - 0.4')}Z' style='fill:{role('deep')};stroke:{role('coast')}' opacity='.55'/>"


_x0, _y0 = "__x", "__y"
_i, _j = "( Postes[Année] - 2021 )", "Postes[Ordre]"
_px, _py = f"{_x0} + {SX} * ( {_i} - {_j} )", f"{_y0} + {SY} * ( {_i} + {_j} )"
_h = "( 4 + 172 * DIVIDE ( [Montant], __top ) )"
SKYLINE = scene(f"""{floor(_x0, _y0, 5, "__n")}{each("Postes", tower(_px, _py, _h, tone("Postes[Poste] = __best", "amber", "sky"), f"0.12 * {_i} + 0.06 * {_j}"), f"{_i} + {_j}")}
{each("FILTER ( Postes, Postes[Année] = 2025 )", f"<g class='fade' style='{after('1.1 + 0.08 * Postes[Ordre]')}'>" + words(N(f"{_px} + 46"), N(f"{_py} + 14"), T("Postes[Poste]") + f"<tspan dx='8' style='font-weight:600;fill:{role('white')}'>{I('[Montant]')}</tspan>", "body", tone("Postes[Poste] = __best", "yellow", "on-blue")) + "</g>")}
{"".join(words(N(f"{_x0} + {SX} * ( {i} - __n ) - 8"), N(f"{_y0} + {SY} * ( {i} + __n ) + 8"), str(2021 + i), "small", "on-blue", anchor="end") for i in range(5))}
{title(150, '__line1', '__line2', '__line3')}{words(M, 276, "Afficher", "small", "on-blue")}{box(M, 286, 324, 44, "tray", "tile")}
<g class='up' style='animation-delay:.34s'><text x='{M - 2}' y='420' class='hero' style='fill:{role('white')}'>{I("[Montant 2025]")}<tspan class='num' dx='8'>MDT</tspan></text>{words(M, 446, "au dernier exercice publié", "body", "on-blue")}{words(M, 476, T(f'{signed("100 * [Évolution 1 an]")} & " % sur un an"'), "lead", "white", True)}</g>""",
               f'VAR __view = SELECTEDVALUE ( Postes[Vue], "Dépôts" ) VAR __n = COUNTROWS ( VALUES ( Postes[Poste] ) ) VAR __x = 700 + 48 * __n VAR __y = 322 - 12 * __n VAR __top = MAXX ( Postes, [Montant] ) '
               'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( VALUES ( Postes[Poste] ), [Part 2025] > 0.05 ), "@g", [Évolution 4 ans] ), [@g], DESC ) VAR __best = MINX ( __w, Postes[Poste] ) '
               f'VAR __line1 = IF ( __view = "Dépôts", "Les dépôts", IF ( __view = "Crédits", "Les crédits bruts", "Retraits et paiements" ) ) & " ont pris" VAR __line2 = {pct("[Évolution 4 ans]")} & " en quatre ans." VAR __line3 = __best & " : " & FORMAT ( 100 * MINX ( __w, [@g] ), "+0;-0;0", "fr-FR" ) & " %, la plus forte hausse des grands postes."')
GROW = svg(W, 290, section(M, 22, 880, "Poste par poste", "millions de dinars") + section(M + 940, 22, 420, "Total par année", "millions de dinars") + line(M + 920, 12, M + 920, 262)
           + foot("Source : rapport annuel 2025, pages 24 à 29. Crédits bruts avant provisions. Autres crédits : ressources spéciales et créances rattachées. Maquette non officielle."))
CW, CH = 150, 18
_sx, _sy = f"6 + 34 * {_i}", "15 - 12 * DIVIDE ( [Montant] - __lo, __hi - __lo, 0.5 )"
TREND = svg(CW, CH, f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{each('Postes', S(f'IF ( Postes[Année] = 2021, {Q}M{Q}, {Q}L{Q} )') + N(_sx) + ' ' + N(_sy), 'Postes[Année]')}' style='fill:none;stroke:{role('blue')}' stroke-width='2' stroke-linejoin='round' stroke-linecap='round'/>" + each("FILTER ( Postes, Postes[Année] = 2025 )", f"<circle class='pop' cx='{N(_sx)}' cy='{N(_sy)}' r='3' style='fill:{role('amber')};animation-delay:1s'/>"),
            "VAR __lo = MINX ( Postes, [Montant] ) VAR __hi = MAXX ( Postes, [Montant] ) ", test="NOT ISBLANK ( [Montant 2025] )")

# Simulateur -----------------------------------------------------------------
_a, _b = "( Marge[Variation] + 10 ) / 5", "Frais[Variation] / 3"
_gx, _gy = f"960 + {SX} * ( {_a} - {_b} )", f"268 + {SY} * ( {_a} + {_b} )"
_gh = "( 0.8 * [Résultat simulé] )"
_me = "Marge[Variation] = __m && Frais[Variation] = __f"
SIM = scene(f"""{floor(960, 268, 5, "5")}{each("ALL ( Marge[Variation] )", each("ALL ( Frais[Variation] )", tower(_gx, _gy, _gh, S(f'IF ( {_me}, "{role("yellow")}", IF ( [Écart résultat] >= 0, "{role("sky")}", "{role("red")}" ) )'), f"0.07 * ( {_a} + {_b} )"), "Frais[Variation]"), "Marge[Variation]")}
<g class='up' style='animation-delay:.9s'><path d='M{N('__sx')} {N('__sy - 10')}V{N('__sy - 44')}' style='stroke:{role('yellow')}' stroke-width='1.5'/><rect x='{N('__sx - 62')}' y='{N('__sy - 78')}' width='124' height='36' rx='18' style='fill:{role('yellow')}'/><text x='{N('__sx')}' y='{N('__sy - 54')}' text-anchor='middle' class='lead b'>{T(dec('[Résultat simulé]') + ' & " MDT"')}</text></g>
{"".join(words(N(f"960 + {SX} * ( {i} - 5 ) - 4"), N(f"268 + {SY} * ( {i} + 5 ) + 4"), f"{(i * 5 - 10):+d} %".replace("+0", "0"), "small", "on-blue", anchor="end") for i in range(5))}{"".join(words(N(f"960 + {SX} * ( 4.8 - {j} )"), N(f"268 + {SY} * ( 4.8 + {j} ) + 6"), f"{j * 3:+d} %".replace("+0", "0"), "small", "on-blue") for j in range(5))}
{words(742, 494, "Marge d'intérêts", "small", "white", True, "end")}{words(1176, 494, "Frais généraux", "small", "white", True)}
{title(130, '__line1', '__line2', '__line3')}{words(M, 250, "Marge d'intérêts, variation en %", "small", "on-blue")}{box(M, 260, 372, 44, "tray", "tile")}{words(M, 332, "Frais généraux, variation en %", "small", "on-blue")}{box(M, 342, 372, 44, "tray", "tile")}
<g class='up' style='animation-delay:.34s'><text x='{M - 2}' y='460' class='hero' style='fill:{role('white')}'>{T(dec('[Résultat simulé]'))}</text>{words(M, 486, "MDT de résultat net simulé", "body", "on-blue")}<text x='{M + 228}' y='460' class='hero' style='fill:{role('white')}'>{T(dec('100 * [Coefficient simulé]'))}<tspan class='num' dx='4'>%</tspan></text>{words(M + 230, 486, "de coefficient d'exploitation", "body", "on-blue")}</g>
<g transform='translate({M} 530)'>{"".join(f"<circle cx='{x + 5}' cy='-4' r='5' style='fill:{role(c)}'/>" + words(x + 16, 0, t, "small", "on-blue") for x, c, t in ((0, "yellow", "votre choix"), (104, "sky", "au moins le résultat 2025"), (284, "red", "en dessous")))}</g>""",
            f'VAR __m = [Choix marge] VAR __f = [Choix frais] VAR __gap = [Écart résultat] VAR __a = ( __m + 10 ) / 5 VAR __b = __f / 3 VAR __sx = 960 + {SX} * ( __a - __b ) VAR __sy = 268 + {SY} * ( __a + __b ) - {HY} - 0.8 * [Résultat simulé] '
            f'VAR __line1 = "Avec ces hypothèses, le résultat" VAR __line2 = IF ( ABS ( __gap ) < 0.05, "reste à son niveau de 2025.", IF ( __gap < 0, "perd ", "gagne " ) & {dec("ABS ( __gap )")} & " MDT." ) '
            f'VAR __line3 = IF ( __f = 0, "Sans hausse des frais, toute la marge gagnée compte.", "La marge doit gagner " & {dec("[Marge équilibre]")} & " % pour absorber la hausse des frais." )')
COST = svg(W, 290, section(M, 22, 560, "Compte de résultat simulé", "millions de dinars") + section(M + 620, 22, 740, "Résultat net selon la marge, à frais choisis", "pointillé : résultat 2025") + line(M + 600, 12, M + 600, 262)
           + foot("Calcul : base 2025 publiée, provisions et autres produits inchangés, impôt au taux effectif de 2025 (37,4 %). Illustration, pas une prévision. Maquette non officielle."))

CARDS = {"Card scene": stage(), "Card logo": logo(), "Card synthese": HERO, "Card chiffres": FACTS, "Card carte": GROUND, "Card reseau": DOTS, "Card reseau titres": NET, "Card croissance": SKYLINE, "Card croissance titres": GROW, "Card tendance": TREND, "Card simulateur": SIM, "Card simulateur titres": COST}


# Pages ----------------------------------------------------------------------
def start(b, name, grid, card, alt, under=None):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    picture(b, p, "Card scene", (0, 0, W, 600), "Fond de page", 0)
    if under:
        picture(b, p, under, (0, 0, W, 600), "Carte de la Tunisie et radar du Grand Tunis", 0)
    picture(b, p, card, (0, 0, W, 600), alt, 0)
    picture(b, p, "Card logo", (M, 14, 42, 65), "Logo de la Banque de Tunisie", 0)
    n = Native(b, p)
    n.tabs((470, 20, 480, 36), len(NAMES))
    o, lit = p.visuals[-1]["visual"]["objects"], b.lit
    o["shape"][0]["properties"]["rectangleRoundedCurve"] = lit("14L")
    for part in o["fill"] + o["text"]:
        if part.get("selector", {}).get("id") == "selected":
            part["properties"].update({"fillColor": n.fixed("white")} if "fillColor" in part["properties"] else {"fontColor": n.fixed("blue")})
    return p, n


def pages(b, grid, guids):
    col, m, r, out = lambda t, c: b.projection("Column", t, c), b.measure, RADIUS["control"], []
    left = {"left": True}
    p, n = start(b, "Synthèse", grid, "Card synthese", "Du produit net bancaire au résultat net, en millions de dinars")
    slicer(b, p, "annee", (W - M - 325, 68, 320, 28), "Comptes", "Année", 2025, count=5, size=10, radius=r)
    picture(b, p, "Card chiffres", (0, 600, W, 290), "Produit net bancaire, résultat net, coefficient d'exploitation et part des paiements par carte depuis 2021", 0)
    out.append(p)

    p, n = start(b, "Réseau", grid, "Card reseau", "Points de contact de la banque en Tunisie et dans le Grand Tunis", "Card carte")
    region = slicer(b, p, "region", (M + 5, 291, 362, 68), "Agences", "Région", count=3, rows=2, size=10, radius=r)
    picture(b, p, "Card reseau titres", (0, 600, W, 290), "Titres des tableaux", 0)
    n.table("gouvernorats", (M - 8, 644, 396, 220), [(col("Agences", "Gouvernorat"), "Gouvernorat", 120, left), (m("Points"), "Points", 64), (m("Barre points"), " ", 130, {"bar": "blue", **left}), (m("Part réseau"), "Part", 70)], (m("Points"), "Descending"), "Points de contact par gouvernorat")
    open_table(b, p)
    n.table("agences", (M + 412, 644, 396, 220), [(col("Agences", "Agence"), "Agence", 232, left), (col("Agences", "Gouvernorat"), "Gouvernorat", 88, left), (m("Km moyen"), "Km du siège", 76)], (m("Km moyen"), "Ascending"), "Liste des points de contact et distance au siège")
    open_table(b, p)
    p.interactions.append((region, n.chart("regions", (M + 840, 644, 520, 220), "columnChart", col("Agences", "Région"), m("Points"), "Color region", "Points de contact par région", axis="Categorical")))  # garde les six régions à comparer
    out.append(p)

    p, n = start(b, "Croissance", grid, "Card croissance", "Montant de chaque poste de 2021 à 2025")
    slicer(b, p, "vue", (M + 5, 291, 314, 34), "Postes", "Vue", "Dépôts", count=3, size=10, radius=r)
    picture(b, p, "Card croissance titres", (0, 600, W, 290), "Titres du tableau et du graphique", 0)
    n.table("postes", (M - 8, 644, 908, 220), [(col("Postes", "Poste"), "Poste", 190, left), (m("Montant 2021"), "2021", 70), (m("Montant 2025"), "2025", 70), (m("Card tendance"), "Tendance", 170, left), (m("Évolution 1 an"), "Sur un an", 90, {"color": "Color evolution"}), (m("Évolution 4 ans"), "Sur quatre ans", 100), (m("Part 2025"), "Part", 70), (m("Barre part"), " ", 120, {"bar": "blue", **left})],
            (m("Montant 2025"), "Descending"), "Montant et évolution de chaque poste", image=(CW, CH))
    open_table(b, p)
    n.chart("total", (M + 940, 644, 420, 220), "columnChart", col("Postes", "Année"), m("Montant"), "Color total", "Total par année", axis="Categorical")
    out.append(p)

    p, n = start(b, "Simulateur", grid, "Card simulateur", "Résultat net simulé pour 25 combinaisons de marge et de frais")
    margin = slicer(b, p, "marge", (M + 5, 265, 362, 34), "Marge", "Variation", -5, count=5, size=10, radius=r)
    slicer(b, p, "frais", (M + 5, 347, 362, 34), "Frais", "Variation", 6, count=5, size=10, radius=r)
    picture(b, p, "Card simulateur titres", (0, 600, W, 290), "Titres du tableau et du graphique", 0)
    n.table("compte", (M - 8, 644, 588, 220), [(col("Lignes", "N"), "N°", 36, left), (col("Lignes", "Ligne"), "Ligne", 190, left), (m("Ligne 2025"), "2025 publié", 100), (m("Ligne simulée"), "Simulé", 100), (m("Ligne écart"), "Écart", 90, {"color": "Color ecart"})], (col("Lignes", "N"), "Ascending"), "Compte de résultat 2025 et simulé")
    open_table(b, p)
    p.interactions.append((margin, n.chart("marges", (M + 620, 644, 740, 220), "columnChart", col("Marge", "Variation"), m("Résultat simulé"), "Color simule", "Résultat net simulé pour chaque variation de la marge", line=(190.265, "Résultat 2025"), axis="Categorical")))  # le graphique garde les cinq hypothèses visibles
    out.append(p)
    return out
