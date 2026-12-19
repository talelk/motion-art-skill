"""Page Magasins : la rue. Une façade vaut un magasin. Cent un ne bougent pas depuis fin 2021 ; les six du premier rang ouvrent, ferment ou attendent en pointillé."""
import math

from data import MOVES, PARK
from papier import DIGITS, NB, Q, W, cut, digits, fill, ground, late, num, one, paper, rect, sheet, signed, source, tray, two, zigzag
from system import N, S, T, after, each, svg, when, words

SKY, HERO, YEARS_AT = (900, 76, 540, 190), (0, 88, 1440, 492), (440, 584, 560, 44)
TEAM, STACKS, TABLE = (24, 640, 520, 232), (556, 640, 404, 232), (992, 654, 408, 206)
ALWAYS = PARK[0][1] - sum(m[1] == "Fermeture" and m[0] != "2021" for m in MOVES)  # ouverts sans interruption depuis fin 2021
COLORS = ["red", "yellow", "blue", "orange", "green"]


def shops():
    """Cinq petites façades de papier, 34 sur 40 : murs blancs, store, coupole ou terrasse, porte bleue."""
    roofs = ["M2 13V6H32V13Z", "M2 13V8H9Q17 -6 25 8H32V13Z", "M2 13V3H14V8H32V13Z", "M2 13V5L17 -2L32 5V13Z", "M2 13V7H20V1H30V7H32V13Z"]
    return "".join(f"<g id='s{i}'><path d='M5 8H36V43H5Z' {fill('shade')} opacity='.2'/>{cut(roofs[i], ('paper', 'white', 'paper', 'kraft', 'white')[i])}{cut('M2 13H32V40H2Z', 'white')}{cut('M5 24H17V34H5Z', 'glass')}{cut('M21 23H29V40H21Z', ('blue-strong', 'ink', 'blue', 'green-strong', 'ink')[i])}"
                   f"{cut('M0 12H34V19Q29.800 23 25.500 19Q21.300 23 17 19Q12.800 23 8.500 19Q4.300 23 0 19Z', c)}{cut('M8.500 12H17V19Q12.800 23 8.500 19ZM25.500 12H34V19Q29.800 23 25.500 19Z', 'white', chr(111) + 'pacity=' + chr(39) + '.6' + chr(39))}</g>" for i, c in enumerate(COLORS))


_wave = lambda x: math.sin(x / 230 + 2.4)
HILLS = [("hill1", lambda x: 268 + 24 * _wave(x) + 5 * math.sin(x / 80), 33), ("hill2", lambda x: 334 + 14 * _wave(x - 60) + 4 * math.sin(x / 120 + 2), 34), ("hill3", lambda x: 399 + 7 * _wave(x - 160), 34)]


def town():
    """Trois collines, l'une devant l'autre, et les magasins posés sur leur crête."""
    out, n = "", 0
    for k, (c, y, count) in enumerate(HILLS):
        step = W / count
        row = "".join(f"<use href='#s{(n + i * 3 + i // 4) % 5}' x='{step * (i + .5) - 17:.0f}' y='{y(step * (i + .5)) - 37:.0f}'/>" for i in range(count))
        trees = "".join(f"<use href='#t' x='{x}' y='{y(x) - 16:.0f}'/>" for x in range(22 + 130 * k, W, 340 + 40 * k))
        out += trees + row + sheet("M0 900V" + "L".join(f"{x if x else ''}{' ' if x else ''}{y(x):.0f}" for x in range(0, W + 1, 48)).replace("L", "L", 1) + "V900Z", c)
        n += count
    assert n == ALWAYS, n
    return out


def street():
    ground_y = 566
    stripes = "".join(f"M{x} 606h34v5h-34Z" for x in range(20, W, 78) if not 400 < x < 1010)
    cards = sheet(rect(TEAM[0], TEAM[1], TEAM[2], TEAM[3], 6), "white") + sheet(rect(STACKS[0], STACKS[1], STACKS[2], STACKS[3], 6), "white") + sheet(f"M{TABLE[0] - 16} {STACKS[1]}h{TABLE[2] + 32}v{STACKS[3] - 4}{zigzag(0, 0, TABLE[2] + 32, 28, 7, True)}Z", "white")
    return cut(f"M0 {ground_y}H{W}V900H0Z", "dawn-deep", "filter='url(#o)'") + sheet(f"M0 {ground_y + 12}H{W}V{ground_y + 64}H0Z", "road") + cut(stripes, "white", "opacity='.7'") + tray(*YEARS_AT) + cards


FOND = ground("dawn", cut("M0 300Q200 150 470 250T960 230T1440 180V900H0Z", "dawn-deep", "opacity='.75'"), "blue", town() + street()
              + source("Avis trimestriels du CMF. Ventes hors taxes / magasins en fin de période / jours de calendrier. Les emplacements sont un dessin, pas une carte."),
              shops() + f"<g id='t'><path d='M0 -22Q11 -8 9 6Q0 13 -9 6Q-11 -8 0 -22Z' {fill('leaf')}/><path d='M0 -22Q11 -8 9 6Q5 10 0 10Z' {fill('green-strong')} opacity='.5'/><path d='M-1 8h2v9h-2Z' {fill('kraft-dark')}/></g>")
CLOUD = "M0 30a16 16 0 0 1 8 -30a24 24 0 0 1 44 -6a18 18 0 0 1 30 10a14 14 0 0 1 4 26Z"
CIEL = svg(SKY[2], SKY[3], f"""<g transform='translate(430 84)'><g class='turn' style='animation-duration:90s'>{"".join(f"<path d='M0 -62L9 -44H-9Z' transform='rotate({30 * i})' {fill('orange')}/>" for i in range(12))}</g><circle r='38' cx='3' cy='5' {fill('shade')} opacity='.13'/><circle r='38' {fill('yellow')}/></g>
<g transform='translate(300 96)'><g class='drift'>{paper(CLOUD, 'white', 4, 6, .1)}</g></g><g transform='translate(60 44) scale(.8)'><g class='drift' style='animation-duration:23s'>{paper(CLOUD, 'white', 4, 6, .1)}</g></g>""")

# Les six façades du premier rang ----------------------------------------------------------
SIGNS = [("MG Maxi", "Kairouan"), ("MG Proxi", "Nabeul"), ("MG Proxi", "Ariana Essoughra"), ("MG City", "Douar Hicher"), ("Batam", "Ain Zaghouan"), ("MG", "Mourouj 3")]
assert [f'{a} {b}' for a, b in SIGNS] == [m[2] for m in MOVES]
FW, FH, BASE = 184, 176, 490  # façade, et le trottoir dans l'image
_fx = lambda i: 40 + i * (FW + 51.2)


def awning(c):
    s = FW / 8
    part = lambda odd: "".join(f"M{i * s:g} 0h{s:g}v22a{s / 2:g} 12 0 0 1 {-s:g} 0Z" for i in range(8) if i % 2 == odd)
    return f"<g transform='translate(0 56)'><path d='M0 0H{FW}V22H0Z' transform='translate(0 12)' {fill('shade')} opacity='.16'/>{cut(part(0), c)}{cut(part(1), 'white')}</g>"


def facade(i):
    year, kind, _, _ = MOVES[i]
    opens, c = kind == "Ouverture", ("red", "blue", "green", "orange", "yellow", "red")[i]
    wall = paper(f"M8 {FH}V26H{FW - 8}V{FH}Z", "white", 5, 6, .12) + cut("M8 26H24V56H8Z", "back")
    sign = paper(rect(0, -2, FW, 58, 5), "{C}", 3, 4, .1) + words(FW / 2, 21, SIGNS[i][0], "body", "white" if c not in ("yellow", "green") else "ink", False, "middle") + words(FW / 2, 43, SIGNS[i][1], "title", "white" if c not in ("yellow", "green") else "ink", True, "middle")
    crate = lambda x, f: f"<g transform='translate({x} {FH - 26})'><circle cx='9' cy='2' r='7' {fill(f)}/><circle cx='22' cy='2' r='7' {fill(f)}/><circle cx='35' cy='2' r='7' {fill(f)}/>{cut('M0 4H44V26H0Z', 'kraft')}<path d='M0 11H44M0 18H44' style='stroke:var(--kraft-dark)'/></g>"
    alive = (wall + cut("M20 90H102V146H20Z", "glass") + cut("M20 90H58L34 146H20Z", "white", "opacity='.5'") + cut(f"M116 88H164V{FH}H116Z", "ink") + cut(f"M122 94H158V{FH}H122Z", "yellow", "opacity='.85'") + f"<path d='M140 94V{FH}' style='stroke:var(--ink);stroke-width:2'/>"
             + crate(18, "orange") + crate(64, "red") + awning(c) + sign.replace("{C}", c).replace("'fill:var(--{C})'", f"'fill:var(--{c})'"))
    shut = (wall + cut(f"M20 88H164V{FH}H20Z", "subtle") + "<path d='" + "".join(f"M20 {y}H164" for y in range(98, FH, 10)) + "' style='stroke:var(--stone);stroke-width:2'/>" + sign.replace("{C}", "stone").replace("var(--ink)", "var(--white)"))
    ghost = f"<path d='M8 {FH}V0H{FW - 8}V{FH}M0 56H{FW}V82H0ZM20 96H102V146H20ZM116 {FH}V92H164V{FH}' style='fill:none;stroke:var(--white);stroke-width:2;stroke-dasharray:7 5'/>" + words(FW / 2, 24, SIGNS[i][0], "body", "ink", False, "middle") + words(FW / 2, 43, SIGNS[i][1], "title", "ink", True, "middle")
    sticker = lambda word, hue, d: f"<g transform='translate({FW / 2} {122 if not opens else -20}) rotate(-7)'><g class='stamp' {late(d)}>{paper(rect(-62, -17, 124, 34, 4), hue, 3, 4, .16)}{words(0, 6, word, 'lead', 'white', True, 'middle')}</g></g>"
    note = lambda word, hue: f"<g transform='translate({FW / 2} 124)'>{paper(rect(-58, -13, 116, 26, 13), 'white', 2, 3, .14)}{words(0, 5, word, 'small', hue, True, 'middle')}</g>"
    test = f'VALUE_Y < {year}'
    draw = (when(test.replace("<", "<"), ghost + note("pas encore ouvert", "ink"), f"<g class='rise' {late(.2 + .1 * i)}>{alive}</g>" + when(f"VALUE_Y = {year}", sticker(f"Ouvert en {year}", "green-strong", 1.1))) if opens
            else when(test, f"<g class='rise' {late(.2 + .1 * i)}>{alive}</g>", shut + when(f"VALUE_Y = {year}", sticker(f"Fermé en {year}", "red", 1.1), note(f"fermé en {year}", "red-strong"))))
    return f"<g transform='translate({_fx(i):.0f} {BASE - FH})'>{draw.replace('VALUE_Y', '__i')}</g>"


_park = "FILTER ( ALL ( Parc ), Parc[Année parc] = __y )"
YEAR = f'VAR __y = SELECTEDVALUE ( Parc[Année parc], "2025" ) VAR __i = 2020 + SUMX ( {_park}, Parc[Rang parc] ) VAR __m = SUMX ( {_park}, Parc[Magasins] ) '
PER_DAY = "ROUND ( Parc[Ventes parc] * 1000 / Parc[Magasins] / Parc[Jours ouverts], 0 )"
_new = 'COUNTROWS ( FILTER ( ALL ( Mouvement ), Mouvement[Année mouvement] = __y && Mouvement[Sens] = "{}" ) ) + 0'
RUE = svg(HERO[2], HERO[3], f"""<defs>{DIGITS}</defs>{digits('__m', 40, 20, 84, decimals=0, top=3)}<g class='up'>{words(252, 54, T('IF ( __y = "2026", "magasins fin septembre 2026", "magasins fin " & __y )'), "head")}{words(253, 88, T('"Chacun vend en moyenne pour " & ' + num('__d') + ' & " dinars par jour" & __t'), "title")}</g>
<g class='fade' style='animation-delay:.6s'>{words(253, 112, T('__s'), "lead")}</g>{"".join(facade(i) for i in range(6))}""",
          YEAR + f'VAR __d = SUMX ( {_park}, {PER_DAY} ) VAR __b = SUMX ( FILTER ( ALL ( Parc ), 2021 + Parc[Rang parc] = __i ), {PER_DAY} ) VAR __t = IF ( __y = "2026" || __b = 0, "", ", " & {signed("100 * ( __d / __b - 1 )")} & "{NB}% sur un an" ) VAR __o = {_new.format("Ouverture")} VAR __f = {_new.format("Fermeture")} '
          f'VAR __s = IF ( __o + __f = 0, "Aucune ouverture ni fermeture publiée cette année-là", IF ( __o > 0, __o & " ouverture" & IF ( __f > 0, " et ", "" ), "" ) & IF ( __f > 0, __f & " fermeture" & IF ( __f > 1, "s", "" ), "" ) & " dans l\'année" ) & ". Une façade, un magasin : {ALWAYS} n\'ont pas bougé depuis fin 2021, d\'après les mouvements publiés."')

# L'équipe : une guirlande de papier --------------------------------------------------------
DOLL = "M12 0a6.500 6.500 0 0 1 4 11.600Q18 13 24 16V21L18 20V46H13V32H11V46H6V20L0 21V16Q6 13 8 11.600A6.500 6.500 0 0 1 12 0Z"
EQUIPE = svg(TEAM[2], TEAM[3], f"""<defs><g id='d'><path d='{DOLL}' transform='translate(2 3)' {fill('shade')} opacity='.18'/><path d='{DOLL}'/></g></defs>{words(20, 34, T(one("__e") + ' & " personnes par magasin, siège compris"'), "title")}
{each("GENERATESERIES ( 0, INT ( __e ), 1 )", f"<g transform='translate({N('20 + 24 * MOD ( [Value], 20 )')} {N('52 + 58 * INT ( [Value] / 20 )')})'><g class='pop' style='{after('0.3 + 0.02 * [Value]')};fill:var(--{S('IF ( MOD ( [Value], 3 ) = 0, "red", IF ( MOD ( [Value], 3 ) = 1, "blue", "orange" ) )')})'><svg width='{N('26 * MIN ( 1, __e - [Value] )')}' height='52'><use href='#d'/></svg></g></g>")}
{words(20, 192, T(two("__p") + f' & "{NB}DT de salaires et charges pour 100 DT vendus"'), "body", "ink", True)}{words(20, 212, T('IF ( __i >= 2025, "Depuis mai 2025, la loi 2025-9 interdit la sous-traitance de main-d\'œuvre, selon les avis.", "Une silhouette, une personne. La dernière est coupée à la mesure." )'), "small")}""",
             YEAR + f"VAR __e = ROUND ( SUMX ( {_park}, Parc[Effectif] ) / __m, 1 ) VAR __p = SUMX ( {_park}, 100 * Parc[Salaires] / Parc[Ventes parc] )")

# Ventes par magasin et par jour ---------------------------------------------------------------
CH, CW = 17, 46
_n = f"( {PER_DAY} / 5000 )"
PILES = svg(STACKS[2], STACKS[3], f"""<defs><g id='k'><circle cx='10' cy='3' r='5.500' {fill('orange')}/><circle cx='22' cy='3' r='5.500' {fill('red')}/><circle cx='34' cy='3' r='5.500' {fill('green')}/>{cut(f'M0 4H{CW}V{CH}H0Z', 'kraft')}<path d='M0 8H{CW}M0 12.500H{CW}' style='stroke:var(--kraft-dark)'/></g></defs>{words(20, 34, "Ventes par magasin et par jour", "title")}{words(20, 54, f"Une cagette, 5{NB}000 dinars", "small", "muted")}
<path d='M16 206H388' style='stroke:var(--ink);stroke-width:1.5'/>{each("ALL ( Parc )", f"<g transform='translate({N('22 + 62 * ( Parc[Rang parc] - 1 )')} 0)'><g opacity='{S(f'IF ( Parc[Année parc] = __y, {Q}1{Q}, {Q}.4{Q} )')}'>" + each(f"GENERATESERIES ( 0, INT ( {_n} ), 1 )", f"<g transform='translate(0 {N(f'{206 - CH} - {CH} * [Value]')})'><svg width='{N(f'{CW} * MIN ( 1, {_n} - [Value] )')}' height='{CH}' overflow='hidden'><use href='#k' class='drop' style='{after('0.1 * [Value]')}'/></svg></g>") + "</g>"
      + words(CW / 2, N(f"{206 - 8} - {CH} * INT ( {_n} + 0.99 )"), T(num(PER_DAY)), "small", "ink", True, "middle") + words(CW / 2, 223, T('Parc[Année parc] & IF ( Parc[Année parc] = "2026", "*", "" )'), "small", "ink", True, "middle") + "</g>")}{words(388, 34, "* neuf mois", "small", "muted", anchor="end")}""", YEAR)
CARDS = {"Fond rue": FOND, "Vie ciel": CIEL, "Card rue": RUE, "Card équipe": EQUIPE, "Card cagettes": PILES}
