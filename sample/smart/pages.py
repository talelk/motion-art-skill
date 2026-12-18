"""SMART Tunisie report, in French: sales in boxes, a hundred-key keyboard for the margin, the range and the days between buying and being paid.

A white side bar holds the logo, native vertical tabs and the native slicer of the page. No custom visual is needed.
Import after report.py has put the SMART tokens in place of the desk tokens.
"""
import json
from pathlib import Path

import system
from frame import picture, slicer
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import DAYS, keys

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, BAR, X0, X1 = 1440, 216, 256, 1400
NAMES = ["Ventes", "Marge", "Gamme", "Trésorerie"]
NB, Q = "\u00a0", chr(34)
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'
one = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0.0", "en-US" ), ".", "," )'
two = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.00", "en-US" ), ".", "," )'
signed = lambda e: f'IF ( {e} < 0, "\u2212", "+" ) & ' + one(f"ABS ( 100 * ( {e} ) )") + f' & "{NB}%"'
if ".truck" not in system.MOTION:
    system.MOTION = system.MOTION.replace("@media(", "@keyframes truck{from{transform:translateX(170px)}}@keyframes tap{0%,90%,100%{transform:translateY(0)}94%{transform:translateY(4px)}}@keyframes blink{0%,60%{opacity:1}70%,90%{opacity:.25}}@keyframes roll{to{stroke-dashoffset:-24}}"
                                          ".truck{animation:truck 1.6s cubic-bezier(.2,.8,.3,1) both}.tap{animation:tap 5s ease-in-out infinite}.blink{animation:blink 1.8s linear infinite}.roll{animation:roll 1.4s linear infinite}@media(", 1)


def style():
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head,.hero{letter-spacing:-.02em}.num,.hero{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}.keys text{fill:var(--white)}.keys .dark{fill:var(--ink)}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"), "Color croissance": color([("[Sur un an] < 0", "red-strong")], "lime-strong"),
          "Color solde": color([("[Trésorerie nette] < 0", "red")], "lime"), "Color net": color([('SELECTEDVALUE ( Compte[Poste] ) = "Bénéfice net"', "lime-strong")], "ink")}


# Shared parts ---------------------------------------------------------------
BRUSH = f"<linearGradient id='brush' x1='0' x2='1' y1='1' y2='0'><stop offset='0' style='stop-color:{role('navy')}'/><stop offset='1' style='stop-color:{role('sky')}'/></linearGradient>"
HALL = f"<linearGradient id='hall' x1='0' x2='0' y1='0' y2='1'><stop offset='0' style='stop-color:{role('hall')}'/><stop offset='1' style='stop-color:{role('hall-2')}'/></linearGradient>"
OFFICIAL = "".join(words(24, 806 + 16 * i, t, "cap", "muted") for i, t in enumerate(["Rapport non officiel, d'après les", "publications de SMART Tunisie SA.", "Comptes individuels,", "hors filiales."]))


def rail(label, height):
    """Side bar: logo, tray of the page slicer and the status of the figures."""
    return svg(BAR, 900, f"<rect width='{BAR}' height='900' style='fill:{role('surface')}'/><line x1='{BAR - .5}' y1='0' x2='{BAR - .5}' y2='900' style='stroke:{role('line')}'/>"
               f"<image x='22' y='26' width='170' height='68' href='data:image/png;base64,{LOGO['png']}'/>" + words(24, 372, label, "small", "ink", True) + box(20, 384, 176, height, "tray", "tile") + OFFICIAL)


def stage(h, body, variables="", defs=""):
    """Pale hall whose floor line is the brush stroke of the logo."""
    return svg(W - BAR, h, f"<defs>{BRUSH}{HALL}{defs}</defs><g transform='translate({-BAR} 0)'><rect x='{BAR}' width='{W - BAR}' height='{h}' fill='url(#hall)'/>{body}</g>", variables)


def title(first, second):
    return f"<g class='up'>{words(X0 - 1, 64, T(first), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(X0 - 1, 107, T(second), 'head')}</g>"


def section(x, w, text, note=None):
    return words(x, 34, text, "title", "ink") + f"<path d='M{x} 44q14 -5 34 -1' fill='none' stroke='url(#brush)' stroke-width='3.5' stroke-linecap='round'/>" + (words(x + w, 34, note, "small", "muted", anchor="end") if note else "")


def under(body, variables="", source=""):
    return svg(W - BAR, 280, f"<defs>{BRUSH}</defs><g transform='translate({-BAR} 0)'>{body}{words(X0, 263, source, 'cap', 'muted')}</g>", variables)


# Ventes: one box is one million dinars ---------------------------------------
FLOOR, PITCH, CELL = 548, 48, 11
carton = lambda id, fill, edge: f"<pattern id='{id}' width='11' height='11' patternUnits='userSpaceOnUse'><rect x='.5' y='.5' width='10' height='10' rx='1.5' style='fill:{role(fill)}'/><rect x='.5' y='.5' width='10' height='2.6' rx='1.3' style='fill:{role(edge)}' opacity='.45'/></pattern>"
_v = "INT ( Trimestre[Revenus] / 1000 + 0.5 )"
_on = "CONTAINSSTRING ( __vus, Trimestre[Trimestre] )"
_pile = S(f'IF ( {_on}, IF ( __y = "", IF ( MOD ( INT ( ( Trimestre[Rang] - 1 ) / 4 ), 2 ) = 0, "url(#c-blue)", "url(#c-navy)" ), "url(#c-lime)" ), "url(#c-off)" )')
FORK = (f"<g class='truck'><g transform='translate(1318 {FLOOR})'><g transform='translate(0 -46)'><rect width='44' height='33' transform='translate(-2 -3)' fill='url(#c-kraft)'/><rect y='30' width='44' height='4' style='fill:{role('wood')}'/></g><path d='M0 -10H46M46 -86V-4' style='stroke:{role('ink')}' stroke-width='4' fill='none'/>"
        f"<path d='M50 -12V-40Q50 -44 54 -44H70L80 -24H98Q104 -24 104 -18V-8H50Z' style='fill:{role('lime')}'/><path d='M56 -44V-78H86L94 -24' style='stroke:{role('ink')}' stroke-width='4' fill='none' stroke-linejoin='round'/><circle cx='72' cy='-56' r='6' style='fill:{role('navy')}'/><path d='M64 -28Q66 -48 73 -48Q81 -47 80 -28Z' style='fill:{role('blue')}'/>"
        f"<circle cx='62' cy='-7' r='8' style='fill:{role('ink')}'/><circle cx='62' cy='-7' r='3' style='fill:{role('pale')}'/><circle cx='95' cy='-7' r='8' style='fill:{role('ink')}'/><circle cx='95' cy='-7' r='3' style='fill:{role('pale')}'/></g></g>")


def flag(rank, y, text, left=False):
    x = X0 + PITCH * (rank - 1) + (41 if left else 6)
    return (f"<g class='fade' style='animation-delay:1.2s'><path d='M{x} {y - 10}V{N(f'{FLOOR} - 14 - {CELL} * INT ( ( MAXX ( FILTER ( ALL ( Trimestre ), Trimestre[Rang] = {rank} ), Trimestre[Revenus] ) / 1000 + 0.5 ) / 4 )')}' style='stroke:{role('navy')}' stroke-width='1.5'/><circle cx='{x}' cy='{y - 10}' r='3.5' style='fill:{role('red')}'/>"
            + words(x + (-9 if left else 9), y - 6, text, "small", "ink", True, "end" if left else None) + "</g>")


VENTES = stage(620, f"""{title('__l1', '__l2')}
<path d='M{X0 - 20} 432H{X1 - 34}M{X0 - 20} 322H{X1 - 34}M{X0 - 20} 212H{X1 - 34}' style='stroke:{role('white')}' stroke-width='4' opacity='.7'/>{words(X1, 436, 40, "small", "muted", anchor="end")}{words(X1, 326, 80, "small", "muted", anchor="end")}{words(X1, 216, 120, "small", "muted", anchor="end")}
{each("ALL ( Trimestre )", f"<g transform='translate({N(f'{X0} + {PITCH} * ( Trimestre[Rang] - 1 )')} {FLOOR - 6})'><g class='rise' style='{after('0.035 * Trimestre[Rang]')}'><rect y='{N(f'0 - {CELL} * INT ( {_v} / 4 )')}' width='44' height='{N(f'{CELL} * INT ( {_v} / 4 )')}' fill='{_pile}'/><rect y='{N(f'0 - {CELL} * INT ( {_v} / 4 ) - {CELL}')}' width='{N(f'{CELL} * MOD ( {_v}, 4 )')}' height='{CELL}' fill='{_pile}'/></g><rect x='-1' width='46' height='4' style='fill:{role('wood')}'/>"
  + when(f"{_on} && __y <> " + Q + Q, words(22, N(f"0 - {CELL} * INT ( ( {_v} + 3 ) / 4 ) - 8"), T(one("Trimestre[Revenus] / 1000")), "small", "ink", True, "middle"))
  + words(22, 24, T('"T" & ( 1 + MOD ( Trimestre[Rang] - 1, 4 ) )'), "cap", tone(_on, "ink", "grey"), anchor="middle") + "</g>")}
{each("FILTER ( ALL ( Trimestre ), MOD ( Trimestre[Rang], 4 ) = 1 )", words(N(f"{X0} + {PITCH} * ( Trimestre[Rang] - 1 ) + IF ( Trimestre[Année] = " + Q + "2026" + Q + ", 46, 94 )"), FLOOR + 38, T("Trimestre[Année]"), "lead", tone('CONTAINSSTRING ( __ans, Trimestre[Année] )', "ink", "grey"), True, "middle"))}
<path d='M{X0 - 14} {FLOOR + 1}C{X0 + 300} {FLOOR - 4} {X1 - 320} {FLOOR + 5} {X1 + 8} {FLOOR - 1}' fill='none' stroke='url(#brush)' stroke-width='5' stroke-linecap='round'/>
{flag(11, 186, "HONOR")}{flag(12, 212, "SAMSUNG et ARISTON")}{flag(13, 238, "dépôt agrandi")}{flag(19, 182, "surface doublée", True)}
{FORK}{words(X0, 606, "Un carton vaut un million de dinars de ventes. Les repères rouges sont les nouveautés citées par SMART dans ses avis.", "small", "muted")}""",
    'VAR __y = SELECTEDVALUE ( Trimestre[Année], "" ) VAR __vus = CONCATENATEX ( VALUES ( Trimestre[Trimestre] ), Trimestre[Trimestre], "|" ) VAR __ans = CONCATENATEX ( VALUES ( Trimestre[Année] ), Trimestre[Année], "|" ) '
    'VAR __a = IF ( __y = "", "2025", __y ) VAR __t = SUMX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __a ), Trimestre[Revenus] ) VAR __p = IF ( __a = "2021", CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = "2020" ), SUMX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __a ), Trimestre[Revenus avant] ) ) '
    f'VAR __g = DIVIDE ( __t, __p ) - 1 VAR __l1 = {one("__t / 1000")} & " millions de dinars " & IF ( __a = "2026", "au premier semestre 2026,", "de ventes en " & __a & "," ) '
    f'VAR __l2 = {one("ABS ( 100 * __g )")} & "{NB}% de " & IF ( __g < 0, "moins", "plus" ) & IF ( __a = "2026", " qu\'un an plus tôt.", " que l\'année précédente." )',
    carton("c-blue", "blue", "pale") + carton("c-navy", "navy", "sky") + carton("c-lime", "lime", "white") + carton("c-off", "subtle", "hall") + carton("c-kraft", "kraft", "tape"))
B1 = under(section(X0, 660, "Trimestre par trimestre", "en milliers de dinars") + section(X0 + 710, 434, "L'équipe", "effectif moyen du trimestre") + line(X0 + 685, 16, X0 + 685, 246),
           source="Sources : avis du CMF, non audités. Calculés par différence avec les totaux audités : ventes T3 2021 et T4 2025, marges T2 2022 et T4.")


# Marge: a keyboard of one hundred keys ----------------------------------------
KX, KY, U = 292, 160, 47
_mid = "( Touche[Touche] - 0.5 ) / 100"
_kx, _ky = f"( {KX} + {U} * Touche[X] / 100 )", f"( {KY} + {U} * Touche[Y] / 100 )"
# Each shape of key is drawn once. A key then takes a place, a colour and a letter, which keeps the picture short.
CAPS = "".join(f"<g id='k{w}-{h}'><rect y='3' width='{U * w / 100 - 5:g}' height='{U * h / 100 - 5:g}' rx='7' style='fill:{role('ink')}' opacity='.45'/><rect width='{U * w / 100 - 5:g}' height='{U * h / 100 - 5:g}' rx='7'/><rect x='4' y='3' width='{U * w / 100 - 13:g}' height='{U * h / 100 - 14:g}' rx='5' style='fill:{role('white')}' opacity='.16'/></g>" for w, h in sorted({k[3:5] for k in keys()}))
_tap = f'LEN ( Touche[Lettre] ) = 1 && CONTAINSSTRING ( {Q}SMART{Q}, Touche[Lettre] )'
KEYS = each("__k", f"<g class='pop' style='{after('0.0006 * Touche[X]')}'><g{when(_tap, f" class='tap' style='{after(f'1.6 + 0.35 * SWITCH ( Touche[Lettre], {Q}S{Q}, 0, {Q}M{Q}, 1, {Q}A{Q}, 2, {Q}R{Q}, 3, 4 )')}'")}><use href='#k{S('Touche[L] & ' + Q + '-' + Q + ' & Touche[H]')}' x='{N(_kx)}' y='{N(_ky)}' style='fill:var(--{S('[@r]')})'/>"
            + when('Touche[Lettre] <> ""', f"<text x='{N(_kx + ' + 10')}' y='{N(_ky + ' + 22')}'{S('IF ( [@r] = ' + Q + 'blue' + Q + ' || [@r] = ' + Q + 'red' + Q + ', ' + Q + Q + ', ' + Q + " class='dark'" + Q + ' )')}>{T('Touche[Lettre]')}</text>") + "</g></g>")
_lx = f"( {X0} + 163.4 * ( Compte[Ordre] - 1 ) )"
MARGE = stage(620, f"""{title('__l1', '__l2')}
<rect x='{X0}' y='138' width='1144' height='338' rx='22' style='fill:{role('navy')}' opacity='.18' transform='translate(0 8)'/><rect x='{X0}' y='138' width='1144' height='334' rx='22' style='fill:{role('chassis')}'/><rect x='{X0 + 1}' y='139' width='1142' height='332' rx='21' fill='none' style='stroke:{role('white')}' opacity='.14'/>
<g class='small b keys'>{KEYS}</g>
<g class='fade' style='animation-delay:.9s'>{each("__c", f"<rect x='{N(_lx)}' y='504' width='143' height='6' rx='3' style='fill:var(--{S('Compte[Couleur]')})'/>" + words(N(_lx), 538, T(two("100 * [@s] / __t")), "num", "ink") + words(N(_lx), 559, T("Compte[Court]"), "body", "ink", True) + words(N(_lx), 577, T(one("[@s] / 1000000") + f' & "{NB}millions"'), "small", "muted"))}</g>
{words(X0, 604, "Une touche vaut un dinar sur cent dinars de ventes, arrondi à la touche entière. Une couleur, un poste.", "small", "muted")}""",
    'VAR __y = SELECTEDVALUE ( Choix[Exercice choisi], "2025" ) VAR __r = FILTER ( ALL ( Compte ), Compte[Exercice choisi] = __y ) VAR __t = SUMX ( __r, Compte[Dinars] ) VAR __c = ADDCOLUMNS ( __r, "@s", Compte[Dinars], "@o", Compte[Ordre], "@a", VAR __o = Compte[Ordre] RETURN DIVIDE ( COALESCE ( SUMX ( FILTER ( __r, Compte[Ordre] < __o ), Compte[Dinars] ), 0 ), __t ) ) '
    f'VAR __k = ADDCOLUMNS ( ALL ( Touche ), "@r", VAR __v = {_mid} VAR __n = MAXX ( FILTER ( __c, [@a] <= __v ), [@o] ) RETURN MAXX ( FILTER ( __c, [@o] = __n ), Compte[Couleur] ) ) '
    f'VAR __b = MAXX ( FILTER ( __c, [@o] = 7 ), [@s] ) VAR __m = MAXX ( FILTER ( __c, [@o] = 1 ), [@s] ) VAR __l1 = "Sur 100 dinars vendus en " & __y & "," VAR __l2 = "SMART en garde " & {two("100 * __b / __t")} & " une fois tout payé."', CAPS)
B2 = under(section(X0, 620, "Le compte de résultat", "en milliers de dinars") + section(X0 + 670, 474, "Taux de marge brute", "en % des ventes, quatrièmes trimestres calculés") + line(X0 + 645, 16, X0 + 645, 246),
           source="Sources : états financiers individuels audités 2024 et 2025 (2024 retraité), avis trimestriels du CMF. Autres charges nettes des autres produits et gains.")


# Gamme: four objects at the size of their sales -------------------------------
_r = lambda x, y, w, h, c, rx=4, extra="": f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' style='fill:{role(c)}'{extra}/>"
OBJECTS = {
    "laptop": _r(-92, -134, 184, 118, "ink", 9) + _r(-85, -127, 170, 104, "chassis", 4) + f"<path d='M-70 -50L-38 -72L-8 -60L26 -96L66 -108' pathLength='100' stroke-dasharray='100 101' class='draw' style='fill:none;stroke:{role('lime')};animation-delay:.6s' stroke-width='5' stroke-linecap='round' stroke-linejoin='round'/><path d='M-70 -36H66' style='stroke:{role('grey')}' stroke-width='2' opacity='.6'/>"
              + f"<path d='M-112 -16H112L104 -3Q102 0 98 0H-98Q-102 0 -104 -3Z' style='fill:{role('grey')}'/><path d='M-112 -16H112L110 -12H-110Z' style='fill:{role('white')}' opacity='.5'/><path d='M-18 -16H18L15 -11H-15Z' style='fill:{role('navy')}' opacity='.5'/>",
    "printer": _r(-60, -150, 120, 60, "white", 3, f" stroke='{TOKENS['Light']['subtle']}'") + f"<path d='M-44 -134H44M-44 -120H28M-44 -106H36' style='stroke:{role('pale')}' stroke-width='5' stroke-linecap='round'/>" + _r(-96, -96, 192, 78, "ink", 12) + _r(-96, -96, 192, 30, "navy", 12) + _r(-74, -44, 148, 10, "chassis", 4)
               + f"<circle cx='72' cy='-80' r='5' class='blink' style='fill:{role('lime')}'/>" + f"<g class='up' style='animation-delay:.8s'>{_r(-58, -40, 116, 40, 'white', 2)}<rect x='-46' y='-30' width='26' height='20' style='fill:{role('sky')}'/><path d='M-10 -26H42M-10 -15H30' style='stroke:{role('subtle')}' stroke-width='5' stroke-linecap='round'/></g>",
    "server": _r(-70, -170, 140, 170, "ink", 8) + "".join(_r(-60, -160 + i * 32, 120, 26, "chassis", 4) + f"<circle cx='-46' cy='{-147 + i * 32}' r='4' class='blink' style='fill:{role('lime' if i % 2 else 'sky')};animation-delay:{-.37 * i:.2f}s'/><circle cx='-33' cy='{-147 + i * 32}' r='4' class='blink' style='fill:{role('sky')};animation-delay:{-.6 * i:.2f}s'/><path d='M-8 {-151 + i * 32}H48M-8 {-143 + i * 32}H48' style='stroke:{role('grey')}' stroke-width='3' opacity='.7'/>" for i in range(5)),
    "phone": _r(-46, -184, 92, 184, "ink", 16) + f"<rect x='-40' y='-177' width='80' height='170' rx='11' fill='url(#brush)'/>" + _r(-14, -172, 28, 7, "ink", 3.5) + f"<g class='pop' style='animation-delay:.9s'>{_r(-30, -140, 46, 22, 'white', 8)}</g><g class='pop' style='animation-delay:1.3s'>{_r(-12, -110, 42, 22, 'lime', 8)}</g><g class='pop' style='animation-delay:1.7s'>{_r(-30, -80, 52, 22, 'white', 8)}</g>" + _r(-16, -16, 32, 4, "white", 2),
}
SILHOUETTE = {"laptop": 25200, "printer": 23540, "server": 23800, "phone": 16700}  # drawn area in px², so that equal sales give equal areas
_gx = "SWITCH ( Segment[Place], 0, 478, 1, 826, 2, 1052, 1284 )"
GAMME = stage(620, f"""{title('__l1', '__l2')}
<path d='M{X0 - 14} 487C{X0 + 300} 481 {X1 - 320} 491 {X1 + 8} 485' fill='none' stroke='url(#brush)' stroke-width='5' stroke-linecap='round'/>
{each("__s", f"<g transform='translate({N(_gx)} 482)'><g class='rise' style='{after('0.12 * Segment[Place]')}'><use href='#{S('Segment[Objet]')}' transform='scale({N('2 * [@k]')})'/></g></g>"
  + words(N(_gx), 522, T(one("[@v] / 1000") + f' & "{NB}millions"'), "num", "ink", anchor="middle") + words(N(_gx), 545, T("Segment[Segment]"), "lead", "ink", True, "middle") + words(N(_gx), 566, T(f'{one("100 * [@v] / __t")} & "{NB}% des ventes" & IF ( __y = "2018", "", ", " & {signed("[@v] / [@p] - 1")} )'), "body", "muted", anchor="middle"))}
{words(X0, 604, "La surface de chaque objet suit ses ventes, dans la même échelle pour les trois années.", "small", "muted")}{words(X1, 604, "Dernier détail publié : 2020", "small", "red-strong", True, "end")}""",
    'VAR __y = SELECTEDVALUE ( Gamme[Année gamme], "2020" ) VAR __avant = SWITCH ( __y, "2020", "2019", "2019", "2018", "" ) VAR __max = MAXX ( ALL ( Segment ), Segment[Ventes segment] ) VAR __f = FILTER ( ALL ( Segment ), Segment[Année gamme] = __y ) VAR __t = SUMX ( __f, Segment[Ventes segment] ) '
    'VAR __s = ADDCOLUMNS ( __f, "@v", Segment[Ventes segment], "@k", SQRT ( DIVIDE ( Segment[Ventes segment], __max ) ), "@p", VAR __n = Segment[Place] RETURN MAXX ( FILTER ( ALL ( Segment ), Segment[Année gamme] = __avant && Segment[Place] = __n ), Segment[Ventes segment] ) ) '
    f'VAR __tel = MAXX ( FILTER ( __s, Segment[Place] = 3 ), [@v] ) VAR __pc = MAXX ( FILTER ( __s, Segment[Place] = 0 ), [@v] ) VAR __l1 = "En " & __y & ", la téléphonie pèse " & {one("100 * __tel / __t")} & "{NB}% des ventes," VAR __l2 = "et les ordinateurs " & {one("100 * __pc / __t")} & "{NB}%."',
    "".join(f"<g id='{k}'><g transform='scale({(25200 / SILHOUETTE[k]) ** .5:.3f})'>{v}</g></g>" for k, v in OBJECTS.items()))
B3 = under(section(X0, 470, "Achats par marque", "en milliers de dinars") + section(X0 + 520, 270, "Les clients, 2020", "en % des ventes") + section(X0 + 840, 304, "Les régions, 2020", "en % des ventes") + line(X0 + 495, 16, X0 + 495, 246) + line(X0 + 815, 16, X0 + 815, 246)
           + each("ALL ( Region )", words(X0 + 840, N("84 + 36 * Region[Rang région]"), T("Region[Région]"), "body", "ink") + f"<rect x='{X0 + 940}' y='{N('72 + 36 * Region[Rang région]')}' width='152' height='14' rx='3' style='fill:{role('tray')}'/><rect class='wide' x='{X0 + 940}' y='{N('72 + 36 * Region[Rang région]')}' width='{N('2 * Region[Part région]')}' height='14' rx='3' style='fill:{role('blue')}'/>" + words(X1, N("84 + 36 * Region[Rang région]"), T(one("Region[Part région]")), "body", "ink", True, "end")),
           source="Source : prospectus d'introduction de SMART Tunisie, décembre 2021, pages 107 à 113. Achats hors frais d'approche. Aucun détail plus récent dans les documents consultés.")


# Trésorerie: the days between buying and being paid ----------------------------
DX, DS, BELT = 276, 5.25, 420
day = lambda e: f"( {DX} + {DS} * ( {e} ) )"
paper = lambda x, y, s=1: f"<g transform='translate({x} {y}) scale({s})'><rect x='-15' y='-38' width='30' height='38' rx='3' style='fill:{role('white')};stroke:{role('sky')}' stroke-width='1.5'/><path d='M-9 -29H9M-9 -22H9M-9 -15H3' style='stroke:{role('subtle')}' stroke-width='2.5' stroke-linecap='round'/></g>"
CYCLE = stage(620, f"""{title('__l1', '__l2')}
{words(X0, 150, "À gauche, choisissez des jours gagnés sur le délai client. C'est une hypothèse, pas une prévision.", "small", "muted")}
<g class='fade'>{words(DX, 196, T(f'"2024 : " & {num("__s4")} & " jours de stock, puis " & {num("__c4")} & " jours de crédit client"'), "small", "muted")}<rect class='wide' x='{DX}' y='206' width='{N(f'{DS} * __s4')}' height='8' rx='3' style='fill:{role('navy')}' opacity='.45'/><rect class='wide' x='{N(day('__s4') + ' + 2')}' y='206' width='{N(f'{DS} * __c4')}' height='8' rx='3' style='fill:{role('sky')}' opacity='.6'/></g>
<path d='{N(day('__f')).join(['M', f' 266V{BELT + 54}'])}' style='stroke:{role('red')}' stroke-width='2' stroke-dasharray='5 4'/><g class='pop' style='animation-delay:.7s'><rect x='{N(day('__f') + ' - 84')}' y='240' width='168' height='30' rx='8' style='fill:{role('red-strong')}'/></g>{words(N(day('__f')), 260, T('"SMART paie, jour " & __f'), "body", "white", True, "middle")}
<rect x='{DX}' y='{BELT}' width='{N(f'{DS} * __s')}' height='16' rx='8' style='fill:{role('navy')}'/><path class='roll' d='M{DX + 8} {BELT + 8}H{N(day('__s') + ' - 8')}' style='stroke:{role('sky')}' stroke-width='7' stroke-linecap='round' stroke-dasharray='.1 11.9'/>
{when('__j > 0', f"<rect x='{N(day('__s') + ' + 3')}' y='{BELT}' width='{N(f'{DS} * __c0 - 3')}' height='16' rx='8' style='fill:none;stroke:{role('blue')}' stroke-width='1.5' stroke-dasharray='4 4'/>")}<rect x='{N(day('__s') + ' + 3')}' y='{BELT}' width='{N(f'{DS} * __c - 3')}' height='16' rx='8' style='fill:{role('blue')}'/><path class='roll' d='M{N(day('__s') + ' + 11')} {BELT + 8}H{N(day('__s + __c') + ' - 8')}' style='stroke:{role('pale')}' stroke-width='7' stroke-linecap='round' stroke-dasharray='.1 11.9'/>
<g class='fade'>{each("GENERATESERIES ( 0, INT ( __s / 12 ) - 1, 1 )", f"<g transform='translate({N(f'{DX} + 8 + 63 * [Value]')} {BELT - 1})'><rect y='-40' width='40' height='40' fill='url(#c-kraft4)'/></g>")}{each("GENERATESERIES ( 0, INT ( __c / 12 ) - 1, 1 )", paper(N(f"{day('__s')} + 36 + 63 * [Value]"), BELT - 2))}</g>
<g>{f"<rect x='-9' y='-9' width='18' height='18' rx='3' style='fill:{role('lime')};stroke:{role('white')}' stroke-width='2'/>"}<animateMotion dur='9s' repeatCount='indefinite' path='M{DX + 10} {BELT + 8}H{N(day('__s + __c') + ' - 10')}'/></g>
{words(DX, 340, T(f'{num("__s")} & " jours en stock"'), "lead", "ink", True)}{words(DX, 360, T(f'{one("__st / 1000")} & "{NB}millions"'), "small", "muted")}
{words(N(day('__s') + ' + 14'), 340, T(f'{num("__c")} & " jours de crédit client"'), "lead", "ink", True)}{words(N(day('__s') + ' + 14'), 360, T(f'{one("__cl / 1000")} & "{NB}millions bruts au bilan et " & {one("__es / 1000")} & "{NB}millions d\'effets déjà escomptés à la banque"'), "small", "muted")}
<g class='pop' style='animation-delay:1s'><circle cx='{N(day('__s + __c') + ' + 2')}' cy='{BELT + 8}' r='17' style='fill:{role('lime')};stroke:{role('white')}' stroke-width='3'/></g>{words(N(day('__s + __c') + ' + 2'), BELT + 13, "DT", "body", "ink", True, "middle")}{words(N(day('__s + __c') + ' + 2'), BELT + 46, T('"jour " & ' + num("__s + __c")), "body", "ink", True, "middle")}
<path d='M{N(day('__f'))} {BELT + 60}v14H{N(day('__s + __c'))}v-14' style='fill:none;stroke:{role('red')}' stroke-width='3' stroke-linejoin='round'/>{words(N(f"( {day('__f')} + {day('__s + __c')} ) / 2"), BELT + 104, T(f'{num("__s + __c - __f")} & " jours à financer"'), "num", "red-strong", anchor="middle")}
{words(X0, 566, "Stock × 360 / coût d'achat. Clients et effets escomptés non échus × 360 / (ventes × 1,1), la formule du prospectus complétée des effets. Délai fournisseurs publié.", "small", "muted")}{words(X0, 586, "Sans les effets escomptés, qui sont hors bilan, le délai client de 2025 paraîtrait plus de deux fois plus court.", "small", "muted")}""",
    'VAR __j = [Jours gagnés] VAR __c5 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2025" ) VAR __x4 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2024" ) VAR __s = SUMX ( __c5, Cycle[Stocks] * 360 / Cycle[Coût vendu] ) VAR __c0 = SUMX ( __c5, ( Cycle[Clients] + Cycle[Escompte] ) * 360 / ( Cycle[Ventes nettes] * 1.1 ) ) VAR __c = __c0 - __j VAR __f = SUMX ( __c5, Cycle[Délai fournisseurs] ) '
    'VAR __st = SUMX ( __c5, Cycle[Stocks] ) VAR __cl = SUMX ( __c5, Cycle[Clients] ) VAR __es = SUMX ( __c5, Cycle[Escompte] ) VAR __s4 = SUMX ( __x4, Cycle[Stocks] * 360 / Cycle[Coût vendu] ) VAR __c4 = SUMX ( __x4, ( Cycle[Clients] + Cycle[Escompte] ) * 360 / ( Cycle[Ventes nettes] * 1.1 ) ) '
    f'VAR __l1 = IF ( __j = 0, "SMART paie ses fournisseurs au jour " & __f & ",", "Être payé " & __j & " jours plus tôt" ) VAR __l2 = IF ( __j = 0, "mais ses clients ne paient qu\'au jour " & {num("__s + __c")} & ".", "libérerait " & {one("[Argent libéré] / 1000")} & " millions de dinars." )',
    f"<pattern id='c-kraft4' width='20' height='20' patternUnits='userSpaceOnUse'><rect x='.6' y='.6' width='18.8' height='18.8' rx='1.5' style='fill:{role('kraft')}'/><rect x='8' y='.6' width='4' height='18.8' style='fill:{role('tape')}'/></pattern>")
B4 = under(section(X0, 560, "Trésorerie nette", "en fin de trimestre, en milliers de dinars") + line(X0 + 585, 16, X0 + 585, 246) + section(X0 + 610, 534, "Gagner des jours, à quel prix ?", T('IF ( __j = 0, "pour 10 jours gagnés", "pour " & __j & " jours gagnés" )'))
           + words(X0 + 610, 96, T(one("__lib / 1000") + f' & "{NB}millions"'), "num", "lime-strong") + words(X0 + 610, 116, "d'argent libéré, une fois", "small", "muted")
           + words(X0 + 800, 96, T(two("__eco / 1000") + f' & "{NB}million" & IF ( __eco >= 2000, "s", "" )'), "num", "lime-strong") + words(X0 + 800, 116, "d'intérêts d'escompte évités par an", "small", "muted")
           + words(X0 + 610, 164, T('"C\'est " & ' + one("100 * __lib / ( __ba + __es )") + f' & "{NB}% des crédits bancaires et des effets escomptés."'), "body", "ink", True)
           + f"<rect x='{X0 + 610}' y='174' width='534' height='14' rx='4' style='fill:{role('pale')}'/><rect class='wide' x='{X0 + 610}' y='174' width='{N('534 * __lib / ( __ba + __es )')}' height='14' rx='4' style='fill:{role('lime')}'/>"
           + words(X0 + 610, 214, T(f'"Mais des clients peuvent partir : au-delà de " & {one("100 * __eco / __ma")} & "{NB}% de ventes perdues,"'), "body", "ink") + words(X0 + 610, 233, "la marge brute perdue dépasse les intérêts évités.", "body", "ink"),
           'VAR __j = [Jours gagnés] VAR __d = IF ( __j = 0, 10, __j ) VAR __c5 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2025" ) VAR __lib = SUMX ( __c5, __d * Cycle[Ventes nettes] * 1.1 / 360 ) VAR __es = SUMX ( __c5, Cycle[Escompte] ) VAR __ba = SUMX ( __c5, Cycle[Banques] ) VAR __taux = DIVIDE ( SUMX ( __c5, Cycle[Intérêts escompte] ), SUMX ( ALL ( Cycle ), Cycle[Escompte] ) / 2 ) VAR __eco = __lib * __taux VAR __ma = SUMX ( __c5, Cycle[Ventes nettes] - Cycle[Coût vendu] ) ',
           source="Sources : avis du CMF, états financiers 2025 (notes 4, 5, 13, 21, engagements). Taux : intérêts d'escompte 2025 / encours moyen des effets, soit 9,0 %.")

CARDS = {"Card barre ventes": rail("Année", 232), "Card barre marge": rail("Exercice", 118), "Card barre gamme": rail("Année", 118), "Card barre cash": rail("Jours gagnés, hypothèse", 194),
         "Card ventes": VENTES, "Card ventes bas": B1, "Card marge": MARGE, "Card marge bas": B2, "Card gamme": GAMME, "Card gamme bas": B3, "Card cycle": CYCLE, "Card cycle bas": B4}


# Pages ------------------------------------------------------------------------
def start(b, name, grid, bar, hero, alt, low, low_alt):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    picture(b, p, hero, (BAR, 0, W - BAR, 620), alt, 0)
    picture(b, p, low, (BAR, 620, W - BAR, 280), low_alt, 0)
    picture(b, p, bar, (0, 0, BAR, 900), "Logo SMART Tunisie et statut des chiffres", 0)
    n = Native(b, p)
    n.tabs((20, 128, 176, 196), len(NAMES))
    o = p.visuals[-1]["visual"]["objects"]
    o["layout"][0]["properties"].update(orientation=b.lit("1D"), rowCount=b.lit(f"{len(NAMES)}L"), columnCount=b.lit("1L"))
    o["shape"][0]["properties"]["rectangleRoundedCurve"] = b.lit("22L")
    for part, key, fill in (("fill", "fillColor", "blue"), ("text", "fontColor", "white")):
        for e in o[part]:
            if e.get("selector", {}).get("id") == "selected":
                e["properties"][key] = n.fixed(fill)
    return p, n


def open_table(b, p, padding=4):
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    tray = lambda p, key, entity, column, count, height, value=None: slicer(b, p, key, (25, 389, 166, height - 10), entity, column, value, count=1, rows=count, size=10, radius=RADIUS["control"])

    p1, n = start(b, "Ventes", grid, "Card barre ventes", "Card ventes", "Ventes de 22 trimestres en piles de cartons, un carton par million de dinars", "Card ventes bas", "Titres du tableau et du graphique, sources")
    tray(p1, "annee", "Trimestre", "Année", 6, 232)
    n.table("trimestres", (X0 - 8, 672, 676, 198), [(col("Trimestre", "Trimestre"), "Trimestre", 84, left), (m("Ventes"), "Ventes", 72), (m("Barre ventes"), " ", 110, {"bar": "sky", "left": True}), (m("Sur un an"), "Sur un an", 80, {"color": "Color croissance"}), (m("Marge brute"), "Marge brute", 92), (col("Trimestre", "Statut"), "Chiffre", 70, left), (col("Trimestre", "Document"), "Document", 110, left)], (col("Trimestre", "Trimestre"), "Descending"), "Ventes, croissance et marge par trimestre")
    open_table(b, p1)
    n.chart("equipe", (X0 + 710, 676, 434, 194), "lineChart", col("Trimestre", "Trimestre"), m("Effectif"), "Color line", "Effectif moyen par trimestre", span=(150, 230))

    p2, n = start(b, "Marge", grid, "Card barre marge", "Card marge", "Clavier de cent touches : une touche par dinar sur cent dinars de ventes", "Card marge bas", "Titres du tableau et du graphique, sources")
    tray(p2, "exercice", "Choix", "Exercice choisi", 3, 118, "2025")
    n.table("compte", (X0 - 8, 672, 636, 198), [(col("Compte", "Ordre"), "N°", 36, left), (col("Compte", "Poste"), "Poste", 190, {**left, "color": "Color net"}), (m("Montant 2023"), "2023", 80), (m("Montant 2024"), "2024", 80), (m("Montant 2025"), "2025", 80), (m("Evolution 2025"), "2025 / 2024", 90)], (col("Compte", "Ordre"), "Ascending"), "Compte de résultat 2023 à 2025 par poste")
    open_table(b, p2, 1)
    n.chart("taux", (X0 + 670, 676, 474, 194), "lineChart", col("Trimestre", "Trimestre"), m("Marge brute"), "Color line", "Taux de marge brute par trimestre depuis 2022", span=(.1, .18))

    p3, n = start(b, "Gamme", grid, "Card barre gamme", "Card gamme", "Ordinateur, imprimante, serveur et téléphone à la taille de leurs ventes", "Card gamme bas", "Régions en 2020, titres et source")
    tray(p3, "gamme", "Gamme", "Année gamme", 3, 118, "2020")
    n.table("marques", (X0 - 8, 672, 486, 198), [(col("Marque", "Marque"), "Marque", 96, left), (m("Marque 2018"), "2018", 66), (m("Marque 2019"), "2019", 66), (m("Marque 2020"), "2020", 66), (m("Barre marque"), "Année choisie", 120, {"bar": "sky", "left": True})], (m("Marque 2020"), "Descending"), "Achats par marque de 2018 à 2020")
    open_table(b, p3, 0)
    n.table("clients", (X0 + 512, 672, 286, 198), [(col("Client", "Client"), "Type de client", 124, left), (m("Part des clients"), "%", 34), (m("Barre clients"), " ", 84, {"bar": "blue", "left": True})], (m("Part des clients"), "Descending"), "Part des ventes par type de client en 2020")
    open_table(b, p3)

    p4, n = start(b, "Trésorerie", grid, "Card barre cash", "Card cycle", "Tapis roulant gradué en jours : stock, crédit client et paiement des fournisseurs", "Card cycle bas", "Effet des jours gagnés, titres et sources")
    tray(p4, "jours", "Jours", "Jours", len(DAYS), 194, 0)
    n.chart("solde", (X0, 676, 560, 194), "columnChart", col("Trimestre", "Trimestre"), m("Trésorerie nette"), "Color solde", "Trésorerie nette en fin de trimestre depuis 2022", span=(-15000, 5000))
    return [p1, p2, p3, p4]
