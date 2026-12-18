"""Magasin Général report, in French: a supermarket shelf for the sales, a till receipt, a street of stores and a market scale for the debts.

A white band holds the logo, the native tabs and the native slicer. Each page takes one colour of the logo, like the signs of the aisles. No custom visual is needed.
Import after report.py has put the MG tokens in place of the desk tokens.
"""
import json
from pathlib import Path

import system
from frame import picture, slicer
from native import Native
from system import N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import LOST

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, TOP, MID, X0, X1 = 1440, 76, 590, 40, 1400
NAMES = ["Ventes", "Ticket", "Magasins", "Dettes"]
NB, Q = "\u00a0", chr(34)
num = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "#,0", "en-US" ), ",", "{NB}" )'
one = lambda e: f'SUBSTITUTE ( SUBSTITUTE ( FORMAT ( {e}, "#,0.0", "en-US" ), ",", "{NB}" ), ".", "," )'
two = lambda e: f'SUBSTITUTE ( FORMAT ( {e}, "0.00", "en-US" ), ".", "," )'
if ".print" not in system.MOTION:
    system.MOTION = system.MOTION.replace("@media(", "@keyframes print{from{transform:translateY(-430px)}}@keyframes scan{0%{transform:translateX(0)}50%{transform:translateX(888px)}100%{transform:translateX(0)}}@keyframes bob{50%{transform:translateY(-4px)}}"
                                          ".print{animation:print 2.2s steps(22) both}.scan{animation:scan 7s ease-in-out infinite}.bob{animation:bob 2.4s ease-in-out infinite}@media(", 1)


def style():
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head,.hero{letter-spacing:-.02em}.num,.hero{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"), "Color line red": color([], "red"),
          "Color croissance": color([("[Sur un an] < 0", "red-strong")], "green-strong"), "Color net": color([("[Résultat] < 0", "red")], "green"),
          "Color sens": color([('SELECTEDVALUE ( Mouvement[Sens] ) = "Fermeture"', "red-strong")], "green-strong"), "Color ligne": color([('SELECTEDVALUE ( Ligne[Ligne] ) = "Résultat net"', "red-strong")], "ink")}


# Shared parts ---------------------------------------------------------------
def mark(x, y, k):
    parts = LOGO["paths"]
    return f"<g transform='translate({x} {y}) scale({k})' fill-rule='evenodd'>" + "".join(f"<path d='{parts[c]}' style='fill:{role(c)}'/>" for c in ("blue", "orange", "yellow", "green", "red")) + "</g>"


def petals(fill="white", at=(1120, -40), k=6.4, opacity=.22):
    """The three petals of the logo, large and quiet behind the drawing."""
    return f"<g transform='translate({at[0]} {at[1]}) scale({k})' opacity='{opacity}' style='fill:{role(fill)}' fill-rule='evenodd'>" + "".join(f"<path d='{LOGO['paths'][c]}'/>" for c in ("orange", "yellow", "green")) + "</g>"


def head(label, left, width):
    """White band: logo, label and tray of the page slicer. The red rail under it is the price rail of a shelf."""
    return svg(W, TOP, f"<rect width='{W}' height='{TOP}' style='fill:{role('surface')}'/><rect y='{TOP - 5}' width='{W}' height='5' style='fill:{role('red')}'/>" + mark(34, 8, .82)
               + words(left - 14, 42, label, "small", "ink", True, "end") + box(left - 5, 15, width + 10, 44, "tray", "tile"))


def stage(fill, body, variables="", defs="", shape=True):
    return svg(W, MID - TOP, f"<defs>{defs}</defs><rect width='{W}' height='{MID - TOP}' style='fill:{role(fill)}'/>{petals() if shape else ''}{body}", variables)


def title(first, second, y=50):
    return f"<g class='up'>{words(X0 - 1, y, T(first), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(X0 - 1, y + 44, T(second), 'head')}</g>"


def section(x, w, text, note=None):
    """Title on a small price tag hole: a red dot and a thin rail."""
    return f"<circle cx='{x + 5}' cy='30' r='5' style='fill:{role('red')}'/>" + words(x + 18, 36, text, "title", "ink") + (words(x + w, 36, note, "small", "muted", anchor="end") if note else "")


def under(body, variables="", source=""):
    return svg(W, 900 - MID, body + words(X0, 298, "Rapport non officiel, d'après les publications de la Société Magasin Général, comptes individuels. " + source, "cap", "muted"), variables)


# Ventes: one product on the shelf is ten million dinars -----------------------
SHELF, ROW, BAY, STEP = 124, 60, 318, 15
_px = lambda id, body: f"<pattern id='{id}' width='{STEP}' height='24' patternUnits='userSpaceOnUse'>{body}</pattern>"
FRUITS = (_px("p1", f"<circle cx='7.500' cy='16' r='6.800' style='fill:{role('orange')}'/><circle cx='5.6' cy='13.4' r='1.8' style='fill:{role('white')}' opacity='.5'/><path d='M8 9.5Q9 5 13 5Q12.500 9 8 9.500Z' style='fill:{role('green')}'/>")
          + _px("p2", f"<path d='M8 23.500Q1 18 1.500 12.500Q4 8.500 8 10.500Q12 8.500 14.500 12.500Q15 18 8 23.500Z' style='fill:{role('red')}'/><path d='M3 10.500L6.500 10L8 6L9.500 10L13 10.500L8 13Z' style='fill:{role('green')}'/><path d='M5 15v1.500M8 16.500v1.500M11 15v1.500M6.500 19v1' style='stroke:{role('yellow')}' stroke-width='1'/>")
          + _px("p3", f"<circle cx='7.500' cy='16' r='6.900' style='fill:{role('green-strong')}'/><path d='M7.500 9.200v13.600M4 10.500Q1.500 16 4 21.500M11 10.500Q13.500 16 11 21.500' style='stroke:{role('green')}' stroke-width='1.700' fill='none'/>")
          + _px("p4", f"<path d='M6 2.500h4v4q3 1.500 3 4v11q0 2 -2 2H5q-2 0 -2 -2v-11q0 -2.500 3 -4Z' style='fill:{role('yellow')}'/><rect x='6' y='1.500' width='4' height='3' rx='1' style='fill:{role('ink')}'/><rect x='3' y='12.500' width='10' height='6.500' style='fill:{role('white')}'/><circle cx='8' cy='15.700' r='1.900' style='fill:{role('green-strong')}'/>"))
_n = "INT ( Trimestre[Revenus] / 10000 + 0.5 )"
_on = "CONTAINSSTRING ( __vus, Trimestre[Trimestre] )"
_bx = f"( 98 + {BAY + 9} * ( Trimestre[Casier] - 1 ) )"
_by = f"( {SHELF} + {ROW} * ( 0 + INT ( ( Trimestre[Rang] - 1 ) / 4 ) ) )"
_pat = "url(#p" + S("Trimestre[Casier]") + ")"
BAYS = each("ALL ( Trimestre )", f"<g transform='translate({N(_bx)} {N(_by)})' opacity='{S(f'IF ( {_on}, {Q}1{Q}, {Q}.22{Q} )')}'><g class='rise' style='{after('0.04 * Trimestre[Rang]')}'>"
            f"<rect width='{N(f'{STEP} * MIN ( 18, {_n} )')}' height='24' fill='{_pat}' transform='translate(4 23)'/><rect width='{N(f'{STEP} * MAX ( 0, {_n} - 18 )')}' height='24' fill='{_pat}' transform='translate(4 0)'/></g></g>"
            f"<g opacity='{S(f'IF ( {_on}, {Q}1{Q}, {Q}.35{Q} )')}'>" + words(N(f"{_bx} + {BAY - 3}"), N(f"{_by} + 21"), T(one("Trimestre[Revenus] / 1000")), "small", "ink", True, "end") + "</g>")
VENTES = stage("aisle-blue", f"""<g class='up'>{words(X0 - 1, 46, T('__l1'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(X0, 73, T('__l2'), 'title')}</g>
<rect x='{X0}' y='{SHELF - 14}' width='{X1 - X0}' height='{6 * ROW + 20}' rx='12' style='fill:{role('shelf')}'/><rect x='{X0}' y='{SHELF - 14}' width='54' height='{6 * ROW + 20}' rx='12' style='fill:{role('red')}'/><rect x='{X0 + 40}' y='{SHELF - 14}' width='14' height='{6 * ROW + 20}' style='fill:{role('red')}'/>
{"".join(f"<rect x='{X0 + 54}' y='{SHELF + ROW * i + 47}' width='{X1 - X0 - 54}' height='5' style='fill:{role('subtle')}'/>" + words(X0 + 27, SHELF + ROW * i + 30, 2021 + i, "lead", "white", True, "middle") for i in range(6))}
{"".join(f"<rect x='{98 + (BAY + 9) * c - 8}' y='{SHELF - 14}' width='3' height='{6 * ROW + 20}' style='fill:{role('shade')}'/>" for c in range(1, 4))}
{BAYS}{words(98 + (BAY + 9) * 3 + 10, SHELF + ROW * 5 + 30, "T4 2026 : pas encore publié", "small", "muted")}
{"".join(words(98 + (BAY + 9) * c + 4, SHELF - 21, t, "small", "ink", True) for c, t in enumerate(["T1, au temps des oranges", "T2, au temps des fraises", "T3, au temps des pastèques", "T4, au temps de l'huile d'olive"]))}
{words(X0, 506, "Un article vaut 10 millions de dinars. Le fruit rappelle la saison, pas ce qui a été vendu. Depuis 2022, l'alcool au détail est soumis à la TVA : les ventes hors taxes de 2022 reculent plus que les ventes TTC.", "small", "ink")}""",
    'VAR __y = SELECTEDVALUE ( Trimestre[Année], "" ) VAR __vus = CONCATENATEX ( VALUES ( Trimestre[Trimestre] ), Trimestre[Trimestre], "|" ) VAR __a = IF ( __y = "", "2025", __y ) VAR __r = FILTER ( ALL ( Trimestre ), Trimestre[Année] = __a ) VAR __t = SUMX ( __r, Trimestre[Revenus] ) '
    'VAR __p = IF ( __a = "2021", CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = "2020" ), SUMX ( __r, Trimestre[Revenus avant] ) ) VAR __g = DIVIDE ( __t, __p ) - 1 '
    f'VAR __l1 = IF ( __a = "2026", "Neuf mois 2026 : ", "Année " & __a & " : " ) & {one("__t / 1000")} & " millions de dinars de ventes" VAR __l2 = {one("ABS ( 100 * __g )")} & "{NB}% de " & IF ( __g < 0, "moins", "plus" ) & " qu\'un an plus tôt, hors taxes"',
    FRUITS, shape=False)
B1 = under(section(X0, 780, "Trimestre par trimestre", "en milliers de dinars, hors taxes") + section(X0 + 830, 530, "Taux de marge sur achats vendus", "par trimestre, en % des ventes") + line(X0 + 805, 20, X0 + 805, 276),
           source="Sources : avis trimestriels du CMF, non audités. Ventes et marge du T4 2025 : année moins les trois premiers trimestres.")


# Ticket: what becomes of one hundred dinars -----------------------------------
RX, RW = 1018, 346
_line = lambda y, left, right, kind="lead", color="ink", bold=False: words(22, y, left, kind, color, bold) + words(RW - 22, y, right, kind, color, bold, "end")
_dash = lambda y: f"<path d='M22 {y}H{RW - 22}' style='stroke:{role('ink')}' stroke-width='1.200' stroke-dasharray='5 4'/>"
_zig = "".join(f"L{RW - 11.53 * (i + .5):.1f} {446 + (0 if i % 2 else 9)}" for i in range(30))
_part = lambda i: f"MAXX ( FILTER ( __c, [@o] = {i} ), [@s] )"
RECEIPT = (f"<defs><clipPath id='slot'><rect x='-20' y='18' width='{RW + 40}' height='500'/></clipPath></defs><g transform='translate({RX} 0)'><g clip-path='url(#slot)'><g class='print'><path d='M4 8H{RW + 4}V450H4Z' style='fill:{role('ink')}' opacity='.14'/><path d='M0 0H{RW}V446{_zig}L0 446Z' style='fill:{role('paper')}'/>"
           + words(RW / 2, 62, "MAGASIN GÉNÉRAL", "title", "ink", True, "middle") + words(RW / 2, 82, T('"Exercice " & __y & ", pour 100 dinars de ventes"'), "small", "muted", anchor="middle") + _dash(98)
           + "".join(_line(126 + 30 * i, t, T(two(_part(i + 1)))) for i, t in enumerate(["Marchandises", "Personnel", "Banque, nette", "Tout le reste, net"])) + _dash(234)
           + _line(262, "Dépensé", T(two("100 - __n")), "lead", "ink", True) + _line(288, "Reçu des clients", "100,00") + f"<rect x='14' y='304' width='{RW - 28}' height='62' rx='8' style='fill:{tone('__n < 0', 'red-strong', 'green-strong')}'/>" + words(28, 343, T('IF ( __n < 0, "Il manque", "Il reste" )'), "title", "white", True) + words(RW - 28, 346, T(two("ABS ( __n )") + f' & "{NB}DT"'), "num", "white", anchor="end")
           + words(RW / 2, 392, T('IF ( __y = "2025", "Avis du CMF et résultat approuvé en assemblée", "États financiers individuels audités" )'), "small", "muted", anchor="middle")
           + "<g style='fill:var(--ink)'>" + "".join(f"<rect x='{70 + 5.2 * i:.1f}' y='404' width='{(1.4, 2.8, 2, 3.4)[i * 7 % 4]}' height='26'/>" for i in range(40)) + "</g>"
           + f"</g></g><rect x='-26' y='8' width='{RW + 52}' height='20' rx='10' style='fill:{role('ink')}'/><rect x='-8' y='15' width='{RW + 16}' height='5' rx='2.500' style='fill:{role('white')}' opacity='.25'/></g>")
_lx = f"( {X0} + 224 * ( [@o] - 1 ) )"
BH = 190
TICKET = stage("aisle-yellow", f"""{title('__l1', '__l2')}
<rect x='{X0 - 12}' y='128' width='932' height='{BH + 46}' rx='14' style='fill:{role('white')}'/>
<g transform='translate({X0} 142)'><g>{each("__z", f"<rect class='rise' x='{N('Barre[Bord]')}' width='{N('Barre[Trait]')}' height='{BH}' style='fill:var(--{S('[@r]')});{after('0.008 * Barre[Barre]')}'/>")}</g>
{when('__n > 0', f"<rect x='{N('MAXX ( FILTER ( ALL ( Barre ), Barre[Barre] = 100 ), Barre[Bord] )')}' y='{N(f'{BH} - {BH} * MIN ( 1, __n )')}' width='6.400' height='{N(f'{BH} * MIN ( 1, __n )')}' style='fill:{role('green')}'/>")}
<rect class='scan' x='0' y='-8' width='4' height='{BH + 16}' rx='2' style='fill:{role('red')}' opacity='.75'/>{words(0, BH + 22, "1", "small", "muted")}{words(845, BH + 22, "100", "small", "muted", anchor="end")}{when('__n < -0.5', words(892, BH + 22, "en trop", "small", "red-strong", True, "end"))}</g>
{each("__c", f"<rect x='{N(_lx)}' y='384' width='200' height='7' rx='3.500' style='fill:var(--{S('Poste[Couleur]')})'/>" + words(N(_lx), 420, T(two("[@s]")), "num", "ink") + words(N(_lx), 441, T("Poste[Poste]"), "body", "ink", True) + words(N(_lx), 459, T(one("[@m] / 1000000") + f' & "{NB}millions"'), "small", "ink"))}
{words(X0, 488, "Une barre vaut un dinar ; en rouge, ce qui dépasse 100. Tout le reste : amortissements, provisions, loyers, énergie et impôt, moins les autres produits et gains.", "small", "ink")}
{words(X0, 506, T('SWITCH ( __y, "2022", "En 2022, 38,5 millions de plus-values sur cessions d\'immobilisations portent le résultat.", "2023", "En 2023, 53,5 millions d\'amortissements et de provisions creusent la perte.", "2024", "En 2024, les provisions reviennent à 24,9 millions, amortissements compris.", "En 2025, le détail du reste n\'est pas dans les documents consultés : il est calculé par différence." )'), "small", "ink", True)}
{RECEIPT}""",
    'VAR __y = SELECTEDVALUE ( Choix[Exercice ticket], "2024" ) VAR __v = CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = __y ) * 1000 VAR __r = FILTER ( ALL ( Poste ), Poste[Exercice ticket] = __y ) VAR __n = 100 - DIVIDE ( 100 * SUMX ( __r, Poste[Dinars] ), __v ) '
    'VAR __c = ADDCOLUMNS ( __r, "@o", Poste[Ordre], "@m", Poste[Dinars], "@s", DIVIDE ( 100 * Poste[Dinars], __v ), "@d", VAR __o = Poste[Ordre] RETURN DIVIDE ( 100 * COALESCE ( SUMX ( FILTER ( __r, Poste[Ordre] < __o ), Poste[Dinars] ), 0 ), __v ) ) '
    'VAR __z = ADDCOLUMNS ( ALL ( Barre ), "@r", VAR __v1 = Barre[Barre] - 0.5 VAR __o1 = MAXX ( FILTER ( __c, [@d] <= __v1 ), [@o] ) RETURN IF ( __v1 > MAX ( 100, 100 - __n ), "white", IF ( __v1 > 100, "red", IF ( __v1 > 100 - __n, "green", MAXX ( FILTER ( __c, [@o] = __o1 ), Poste[Couleur] ) ) ) ) ) '
    f'VAR __l1 = "En " & __y & ", sur 100 dinars de ventes," VAR __l2 = IF ( __n < 0, "MG en perd ", "MG en garde " ) & {two("ABS ( __n )")} & "."', shape=False)
B2 = under(section(X0, 780, "Le compte, ligne par ligne", "en milliers de dinars") + section(X0 + 830, 530, "Résultat net", "en milliers de dinars") + line(X0 + 805, 20, X0 + 805, 276),
           source="États financiers 2023 et 2024 ; 2025 : avis du T3 2026 et assemblée du 19 juin 2026.")


# Magasins: the street ---------------------------------------------------------
AWN = ["red", "yellow", "blue", "orange"]
SHOPS = "".join(f"<g id='s{i}'><rect x='2' y='15' width='42' height='33' style='fill:{role('white')}'/><rect x='6' y='26' width='19' height='14' style='fill:{role('aisle-blue')}'/><rect x='29' y='26' width='11' height='22' style='fill:{role('ink')}'/><rect x='31' y='28' width='7' height='9' style='fill:{role('yellow')}'/>"
                f"<path d='M0 23V14L4 8H42L46 14V23Q42 26 38 23Q34 26 30.700 23Q27 26 23 23Q19 26 15.300 23Q11 26 7.700 23Q4 26 0 23Z' style='fill:{role(c)}'/><path d='M7.700 23V14L10 8H16L15.300 14V23Q11 26 7.700 23ZM23 23V8H30L30.700 14V23Q27 26 23 23ZM38 23V14L36 8H42L46 14V23Q42 26 38 23Z' style='fill:{role('white')}' opacity='.55'/><rect x='13' y='0' width='20' height='9' rx='2' style='fill:{role('blue')}'/><circle cx='19' cy='4.500' r='2' style='fill:{role('orange')}'/><circle cx='24' cy='4.500' r='2' style='fill:{role('yellow')}'/><circle cx='28.500' cy='4.500' r='1.600' style='fill:{role('green')}'/></g>" for i, c in enumerate(AWN))
MAN = (f"<g id='man'><circle cx='10' cy='7' r='5' style='fill:{role('skin')}'/><path d='M4.500 7Q4 1 10 1Q16 1 15.500 7Q13 4 10 4Q7 4 4.500 7Z' style='fill:{role('ink')}'/><path d='M2 34V20Q2 13 10 13Q18 13 18 20V34Z' style='fill:{role('red')}'/><path d='M6 18H14V34H6Z' style='fill:{role('white')}' opacity='.9'/><path d='M4 34H9V48H4ZM11 34H16V48H11Z' style='fill:{role('ink')}'/></g>")
MAGASINS = stage("aisle-green", f"""{title('__l1', '__l2')}
{"".join(f"<rect y='{170 + 62 * i}' width='{W}' height='5' style='fill:{role('green')}'/>" for i in range(4))}
{each("GENERATESERIES ( 1, 104, 1 )", f"<g transform='translate({N('40 + 52.600 * MOD ( [Value] - 1, 26 )')} {N('122 + 62 * INT ( ( [Value] - 1 ) / 26 )')})'>" + when("[Value] <= __m", f"<use href='#s{S('MOD ( [Value] - 1 + INT ( ( [Value] - 1 ) / 26 ), 4 )')}' class='rise' style='{after('0.008 * [Value]')}'/>", f"<path d='M3 47V14H43V47' style='fill:none;stroke:{role('green-strong')}' stroke-width='1.500' stroke-dasharray='4 3'/>") + "</g>")}
<rect x='0' y='378' width='{W}' height='{514 - 378}' style='fill:{role('white')}' opacity='.5'/>
{words(X0, 408, T('"L\'équipe moyenne d\'un magasin : " & ' + one("__e / __m") + ' & " personnes, siège compris"'), "lead", "ink", True)}
{each("GENERATESERIES ( 1, INT ( __e / __m + 0.5 ), 1 )", f"<g transform='translate({N('40 + 22.600 * ( [Value] - 1 )')} {N('424 + 4 * MOD ( [Value], 2 )')})'><use href='#man' class='pop' style='{after('0.5 + 0.015 * [Value]')}'/></g>")}
{words(X0, 498, "Ventes hors taxes / magasins en fin de période / jours de calendrier. Contours en pointillé : magasins pas encore ouverts ou fermés.", "small", "ink")}
<g class='fade' style='animation-delay:.7s'>{words(930, 408, "Pour 100 dinars vendus", "body", "ink", True)}{words(930, 450, T(two("100 * __p / __v") + f' & "{NB}DT"'), "num", "ink")}{words(930, 471, "de salaires et charges", "small", "ink")}{words(1130, 408, "Évolution sur un an", "body", "ink", True)}{words(1130, 450, T(f'IF ( ISBLANK ( __avant ), "n.c.", IF ( __x < __avant, "\u2212", "+" ) & {one("ABS ( 100 * ( DIVIDE ( __x, __avant ) - 1 ) )")} & "{NB}%" )'), "num", "ink")}{words(1130, 471, "de ventes par magasin et par jour", "small", "ink")}</g>""",
    'VAR __y = SELECTEDVALUE ( Parc[Année parc], "2025" ) VAR __r = FILTER ( ALL ( Parc ), Parc[Année parc] = __y ) VAR __m = SUMX ( __r, Parc[Magasins] ) VAR __e = SUMX ( __r, Parc[Effectif] ) VAR __p = SUMX ( __r, Parc[Salaires] ) VAR __v = SUMX ( __r, Parc[Ventes parc] ) VAR __x = SUMX ( __r, Parc[Ventes parc] * 1000 / Parc[Magasins] / Parc[Jours ouverts] ) '
    'VAR __i = SUMX ( __r, Parc[Rang parc] ) VAR __avant = SUMX ( FILTER ( ALL ( Parc ), __y <> "2026" && Parc[Rang parc] = __i - 1 ), Parc[Ventes parc] * 1000 / Parc[Magasins] / Parc[Jours ouverts] ) '
    f'VAR __l1 = IF ( __y = "2026", "Neuf mois 2026", "En " & __y ) & ", " & __m & " magasins." VAR __l2 = "Chacun vend en moyenne pour " & {num("__x")} & " dinars par jour."',
    SHOPS + MAN, shape=False)
B3 = under(section(X0, 640, "Effectif moyen", "depuis le 1er janvier de chaque année") + section(X0 + 690, 670, "Ouvertures et fermetures", "depuis 2021") + line(X0 + 665, 20, X0 + 665, 276)
           + words(X0, 276, "La hausse de 2025 suit la loi 2025-9, qui interdit la sous-traitance de main-d'œuvre depuis mai 2025, selon les avis de MG.", "small", "ink"),
           source="Sources : avis trimestriels du CMF.")


# Dettes: a market scale -------------------------------------------------------
CX, CY, ARM, HANG = 720, 176, 300, 168
_pan = lambda s: f"( {CX} {'+' if s > 0 else '-'} {ARM} * COS ( __k * 0.0174533 ) )"
_pany = lambda s: f"( {CY} {'+' if s > 0 else '-'} {ARM} * SIN ( __k * 0.0174533 ) )"
SACK = (f"<g id='sac'><path d='M3 22Q0 22 1 17L3 8Q7 6 6 3H18Q17 6 21 8L23 17Q24 22 21 22Z' style='fill:{role('blue')}'/><path d='M6 4.500H18' style='stroke:{role('ink')}' stroke-width='2'/><circle cx='12' cy='14.500' r='4.600' style='fill:{role('yellow')}'/><circle cx='12' cy='14.500' r='2.600' style='fill:none;stroke:{role('ink')}' stroke-width='1'/></g>"
        f"<g id='cag'><path d='M2 10Q4 2 8 6Q12 0 15 6Q20 2 22 10Z' style='fill:{role('green')}'/><circle cx='8' cy='8' r='3.600' style='fill:{role('red')}'/><circle cx='16' cy='8' r='3.600' style='fill:{role('yellow')}'/><path d='M0 9H24V22H0Z' style='fill:{role('crate')}'/><path d='M0 13.500H24M0 18H24' style='stroke:{role('wood')}' stroke-width='1.500'/></g>")


def pan(s, use, count, width):
    """One pan with its chains and its load, ten million dinars an item. It settles from the level position."""
    move = f"<animateTransform attributeName='transform' type='translate' from='{CX + s * ARM} {CY}' to='{N(_pan(s))} {N(_pany(s))}' dur='1.4s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/>"
    per = f"( {width} )"
    return (f"<g transform='translate({N(_pan(s))} {N(_pany(s))})'>{move}<path d='M0 0L-160 {HANG}M0 0L160 {HANG}' style='stroke:{role('ink')}' stroke-width='2'/><circle r='6' style='fill:{role('ink')}'/>"
            + each(f"GENERATESERIES ( 0, {count} - 1, 1 )", f"<g transform='translate({N(f'-16 * {per} + 32 * MOD ( [Value], {per} )')} {N(f'{HANG} - 27.500 - 27.500 * INT ( [Value] / {per} )')}) scale(1.25)'><use href='#{use}' class='pop' style='{after('0.2 + 0.02 * [Value]')}'/></g>")
            + f"<path d='M-178 {HANG}H178Q166 {HANG + 26} 124 {HANG + 26}H-124Q-166 {HANG + 26} -178 {HANG}Z' style='fill:{role('red')}'/><path d='M-168 {HANG + 5}H168' style='stroke:{role('white')}' stroke-width='2' opacity='.45'/></g>")


DETTES = stage("aisle-orange", f"""{title('__l1', '__l2')}
<rect y='476' width='{W}' height='38' style='fill:{role('white')}' opacity='.5'/><rect x='{CX - 8}' y='{CY}' width='16' height='286' style='fill:{role('ink')}'/><path d='M{CX - 120} 476Q{CX - 116} 452 {CX - 60} 452H{CX + 60}Q{CX + 116} 452 {CX + 120} 476Z' style='fill:{role('ink')}'/>
{pan(-1, "sac", "INT ( __b / 10000 + 0.5 )", 9)}{pan(1, "cag", "INT ( __f / 10000 + 0.5 )", 9)}
<g transform='rotate({N('__k')} {CX} {CY})'><animateTransform attributeName='transform' type='rotate' from='0 {CX} {CY}' to='{N('__k')} {CX} {CY}' dur='1.4s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/><path d='M{CX - ARM} {CY}Q{CX} {CY - 34} {CX + ARM} {CY}Q{CX} {CY + 4} {CX - ARM} {CY}Z' style='fill:{role('red')}'/></g><g transform='translate({CX} {CY + 74})'><circle r='56' style='fill:{role('ink')}'/><circle r='49' style='fill:{role('white')}'/>{"".join(f"<path d='M0 -45V-{36 if a % 30 == 0 else 40}' transform='rotate({a})' style='stroke:{role('ink')}' stroke-width='{2 if a % 30 == 0 else 1}'/>" for a in range(-120, 121, 10))}<g transform='rotate({N('6 * __k')})'><animateTransform attributeName='transform' type='rotate' from='0' to='{N('6 * __k')}' dur='1.4s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/><path d='M-3.500 8L0 -38L3.500 8Z' style='fill:{role('red')}'/></g><circle r='6' style='fill:{role('ink')}'/></g><circle cx='{CX}' cy='{CY - 8}' r='13' style='fill:{role('ink')}'/><circle cx='{CX}' cy='{CY - 8}' r='6' style='fill:{role('yellow')}'/>
{words(X0, 210, "Banques", "lead", "ink", True)}{words(X0, 262, T(one("__b / 1000")), "hero", "ink")}{words(X0, 284, "millions de dinars", "body", "ink")}{when('__y <> "2022"', words(X0, 306, T(f'IF ( __b < __b0, "\u2212", "+" ) & {one("ABS ( __b - __b0 ) / 1000")} & " depuis fin 2022"'), "body", "ink", True))}
{words(X1, 210, "Fournisseurs", "lead", "ink", True, "end")}{words(X1, 262, T(one("__f / 1000")), "hero", "ink", anchor="end")}{words(X1, 284, "millions de dinars", "body", "ink", anchor="end")}{when('__y <> "2022"', words(X1, 306, T(f'IF ( __f < __f0, "\u2212", "+" ) & {one("ABS ( __f - __f0 ) / 1000")} & " depuis fin 2022"'), "body", "ink", True, "end"))}
{words(X0, 506, "Un sac ou une cagette vaut 10 millions de dinars. Banques : emprunts à plus d'un an et concours bancaires. Fournisseurs : effets à payer et fournisseurs d'immobilisations compris.", "small", "ink")}""",
    'VAR __y = SELECTEDVALUE ( Dette[Fin], "2025" ) VAR __b = SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = __y ), Dette[Banques] ) VAR __f = SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = __y ), Dette[Fournisseurs] ) VAR __b0 = SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = "2022" ), Dette[Banques] ) VAR __f0 = SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = "2022" ), Dette[Fournisseurs] ) VAR __k = 22 * DIVIDE ( __f - __b, __f + __b ) '
    f'VAR __l1 = "Fin " & __y & ", MG doit " & IF ( __f > __b, "davantage à ses fournisseurs", "davantage à ses banques" ) VAR __l2 = IF ( __f > __b, "qu\'à ses banques : " & {one("__f / __b")} & " fois plus.", "qu\'à ses fournisseurs." )', SACK)
B4 = under(section(X0, 620, "Le bilan au 31 décembre", "en milliers de dinars") + line(X0 + 645, 20, X0 + 645, 276) + section(X0 + 670, 690, "Et si les fournisseurs accordaient moins de jours ?", "hypothèse, sur l'année 2025")
           + words(X0 + 670, 76, "Jours perdus", "small", "ink", True) + box(X0 + 758, 54, 350, 36, "tray", "tile")
           + words(X0 + 670, 136, T(one("__cash / 1000") + f' & "{NB}millions"'), "num", "red-strong") + words(X0 + 670, 156, "à trouver, une fois", "small", "muted")
           + words(X0 + 890, 136, T(one("__cout / 1000") + f' & IF ( __cout >= 2000, "{NB}millions", "{NB}million" )'), "num", "red-strong") + words(X0 + 890, 156, "de charges financières en plus, par an", "small", "muted")
           + words(X0 + 670, 192, T('"C\'est " & ' + num("100 * __cout / __net") + f' & "{NB}% du bénéfice net de 2025, sans compter l\'économie d\'impôt, pour " & __d & " jours."'), "body", "ink", True) + box(X0 + 670, 202, 690, 14, "shade", "bar")
           + f"<rect class='wide' x='{X0 + 670}' y='202' width='{N('690 * MIN ( 1, __cout / __net )')}' height='14' rx='3' style='fill:{role('red')}'/>"
           + words(X0 + 670, 240, f"Un jour = achats 2025 × ventes TTC / HT ÷ 360, soit 2,9{NB}millions. Coût : charges financières / dette bancaire moyenne, 12,3{NB}%.", "small", "muted")
           + words(X0 + 670, 258, "MG déclare 90 jours de délai. Toute la dette fournisseurs du bilan en représente 144, le stock 46.", "small", "muted"),
           'VAR __j = [Jours de délai perdus] VAR __d = __j VAR __cash = __d * [Achats par jour] VAR __cout = __cash * [Coût de la dette] VAR __net = CALCULATE ( SUM ( Exercice[Solde net] ), Exercice[Exercice] = "2025" )',
           source="Sources : bilans individuels 2022 à 2025, avis du T3 2026.")
CARDS = {"Card tete ventes": head("Année", 920, 480), "Card tete ticket": head("Exercice", 1040, 360), "Card tete magasins": head("Année", 920, 480), "Card tete dettes": head("Fin d'année", 1040, 360),
         "Card ventes": VENTES, "Card ventes bas": B1, "Card ticket": TICKET, "Card ticket bas": B2, "Card magasins": MAGASINS, "Card magasins bas": B3, "Card dettes": DETTES, "Card dettes bas": B4}


# Pages ------------------------------------------------------------------------
def start(b, name, grid, top, hero, alt, low, low_alt):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    picture(b, p, hero, (0, TOP, W, MID - TOP), alt, 0)
    picture(b, p, low, (0, MID, W, 900 - MID), low_alt, 0)
    picture(b, p, top, (0, 0, W, TOP), "Logo Magasin Général", 0)
    n = Native(b, p)
    n.tabs((190, 17, 400, 40), len(NAMES))
    o = p.visuals[-1]["visual"]["objects"]
    for part, key, fill in (("fill", "fillColor", "red"), ("text", "fontColor", "white")):
        for e in o[part]:
            if e.get("selector", {}).get("id") == "selected":
                e["properties"][key] = n.fixed(fill)
    return p, n


def open_table(b, p, padding=3):
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    tray = lambda p, key, at, entity, column, count, value=None: slicer(b, p, key, at, entity, column, value, count=count, rows=1, size=10, radius=RADIUS["control"])
    low = MID + 48

    p1, n = start(b, "Ventes", grid, "Card tete ventes", "Card ventes", "Rayon de supermarché : une étagère par année, un casier par trimestre, un article pour dix millions de dinars", "Card ventes bas", "Titres et sources")
    tray(p1, "annee", (920, 19, 480, 36), "Trimestre", "Année", 6)
    n.table("trimestres", (X0 - 8, low, 796, 226), [(col("Trimestre", "Trimestre"), "Trimestre", 90, left), (m("Ventes"), "Ventes", 80), (m("Barre ventes"), " ", 170, {"bar": "blue", "left": True}), (m("Sur un an"), "Sur un an", 90, {"color": "Color croissance"}), (m("Taux de marge"), "Marge", 80), (col("Trimestre", "Statut"), "Chiffre", 80, left), (col("Trimestre", "Document"), "Document", 130, left)], (col("Trimestre", "Trimestre"), "Descending"), "Ventes, croissance et marge par trimestre")
    open_table(b, p1)
    n.chart("marge", (X0 + 830, low + 4, 530, 220), "lineChart", col("Trimestre", "Trimestre"), m("Taux de marge"), "Color line red", "Taux de marge par trimestre", span=(.12, .2))

    p2, n = start(b, "Ticket", grid, "Card tete ticket", "Card ticket", "Ticket de caisse et code-barres : l'emploi de cent dinars de ventes", "Card ticket bas", "Titres et sources")
    tray(p2, "exercice", (1040, 19, 360, 36), "Choix", "Exercice ticket", 4, "2024")
    n.table("lignes", (X0 - 8, low - 4, 796, 236), [(col("Ligne", "Rang ligne"), "N°", 36, left), (col("Ligne", "Ligne"), "Ligne", 260, {**left, "color": "Color ligne"}), *[(m(f"Compte {y}"), y if y != "2025" else "2025, connu", 110) for y in ("2022", "2023", "2024", "2025")]], (col("Ligne", "Rang ligne"), "Ascending"), "Compte de résultat 2022 à 2025")
    open_table(b, p2, 0)
    n.chart("net", (X0 + 830, low + 4, 530, 220), "columnChart", col("Exercice", "Exercice"), m("Résultat"), "Color net", "Résultat net par année", span=(-36000, 12000))

    p3, n = start(b, "Magasins", grid, "Card tete magasins", "Card magasins", "Une rue de magasins, un par point de vente, et l'équipe moyenne d'un magasin", "Card magasins bas", "Titres et sources")
    tray(p3, "parc", (920, 19, 480, 36), "Parc", "Année parc", 6, "2025")
    n.chart("effectif", (X0, low + 4, 656, 200), "lineChart", col("Trimestre", "Trimestre"), m("Personnes employées"), "Color line", "Effectif moyen depuis le 1er janvier, à la fin de chaque trimestre", span=(3200, 4000))
    n.table("mouvements", (X0 + 682, low, 686, 220), [(col("Mouvement", "Rang mouvement"), "N°", 36, left), (col("Mouvement", "Année mouvement"), "Année", 70, left), (col("Mouvement", "Sens"), "Sens", 110, {**left, "color": "Color sens"}), (col("Mouvement", "Magasin"), "Magasin", 220, left), (col("Mouvement", "Source"), "Document", 150, left), (m("Nombre de mouvements"), "Magasins", 70)], (col("Mouvement", "Rang mouvement"), "Ascending"), "Ouvertures et fermetures depuis 2021")
    open_table(b, p3)

    p4, n = start(b, "Dettes", grid, "Card tete dettes", "Card dettes", "Balance de marché : dette bancaire à gauche, dette fournisseurs à droite", "Card dettes bas", "Simulateur de délai fournisseurs, titres et sources")
    tray(p4, "fin", (1040, 19, 360, 36), "Dette", "Fin", 4, "2025")
    n.table("bilan", (X0 - 8, low, 636, 200), [(col("Bilan", "Rang bilan"), "N°", 36, left), (col("Bilan", "Bilan"), "Poste", 210, left), *[(m(f"Solde {y}"), y, 90) for y in ("2022", "2023", "2024", "2025")]], (col("Bilan", "Rang bilan"), "Ascending"), "Bilans individuels 2022 à 2025")
    open_table(b, p4, 5)
    tray(p4, "jours", (X0 + 763, MID + 58, 340, 28), "Jours", "Jours perdus", len(LOST), 10)
    return [p1, p2, p3, p4]
