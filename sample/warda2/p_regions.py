"""Régions. Où les rayons sont-ils vides ?

objet : la carte de la Tunisie versée en semoule sur la table. Plus le rayon est garni, plus la semoule est épaisse.
La gondole : vingt paquets par famille, un paquet = 5 % des rayons relevés, un emplacement vide reste en pointillé.
choix : une famille verse une autre carte. Une région rapproche la table, et chaque gouvernorat reçoit son étiquette de prix avec sa présence.
mêmes chiffres en natif : le tableau des gouvernorats.
"""
import random

import data
from cuisine import M, NB, Q, blots, cloth, foot, head, num, paper, pct, pick, say
from system import N, S, T, after, each, role, svg, when, words

SHELF = ["Pâtes courtes", "Pâtes longues", "Couscous", "Pâtes à soupe", "Traditionnelles", "Spéciales", "Intégrales"]  # du plus vendu au moins vendu
_rc, _rr = data.TABLES["Rayon"]
RAYON = ([*_rc, ("Étagère", "string"), ("Niveau", "int64")], [(*r, f"{SHELF.index(r[1]) + 1}. {r[1]}", SHELF.index(r[1])) for r in _rr])
_gc, _gr = data.TABLES["Gouvernorat"]
GOUVERNORAT = ([*_gc, ("Numéro", "int64")], [(*r, i) for i, r in enumerate(sorted(_gr, key=lambda r: r[4]))])
ETAGERE = ([("Rang", "int64"), ("Nom de famille", "string")], [(i, f) for i, f in enumerate(SHELF)])

LEVELS = [(.9, 120, 1), (.8, 88, .78), (.7, 58, .52), (.6, 32, .28), (0, 12, .08)]  # présence à partir de, grains par tuile, épaisseur de la couche
NAMES_L = ["90 % et plus", "80 à 90 %", "70 à 80 %", "60 à 70 %", "moins de 60 %"]
TILE = 44


def _spread(n):
    """Grains bien répartis : chaque nouveau grain est le plus loin possible des autres, bord à bord. La tuile ne se voit pas."""
    rng, out = random.Random(12), []
    far = lambda p: min((min(abs(p[0] - x), TILE - abs(p[0] - x)) ** 2 + min(abs(p[1] - y), TILE - abs(p[1] - y)) ** 2 for x, y in out), default=1)
    for _ in range(n):
        out.append(max(((rng.random() * TILE, rng.random() * TILE) for _ in range(14)), key=far))
    return out


GRAINS = [(x, y, i % 5) for i, (x, y) in enumerate(_spread(LEVELS[0][1]))]


def grains():
    out = ""
    for k, (_, n, thick) in enumerate(LEVELS):
        marks = "".join(f"<path d='{''.join(f'M{x:.0f} {y:.0f}h0' for x, y, t in GRAINS[:n] if t in tints)}' stroke='{c}' stroke-width='{w}'/>" for tints, c, w in (((0,), "#9A5A12", 2), ((1, 2), "#FFF0B8", 2.1), ((3, 4), "#F9D370", 2.6)))
        out += f"<pattern id='m{k}' width='{TILE}' height='{TILE}' patternUnits='userSpaceOnUse'><rect width='{TILE}' height='{TILE}' fill='#DFA945' opacity='{thick}'/><g stroke-linecap='round'>{marks}</g></pattern>"
    return out


LEVEL = "SWITCH ( TRUE ( ), " + ", ".join(f"[@p] >= {v}, {k}" for k, (v, _, _) in enumerate(LEVELS[:-1])) + f", {len(LEVELS) - 1} )"
VIEW = {"": (228, 118, .97), "Nord": (-76, 146, 2.3), "Centre": (-70, -40, 2.2), "Sud": (72, -282, 1.5)}  # place de la carte, selon la région
_of = lambda i: 'SWITCH ( __reg, ' + ", ".join(f'"{r}", {v[i]}' for r, v in VIEW.items() if r) + f", {VIEW[''][i]} )"
STATE = ('VAR __reg = SELECTEDVALUE ( Gouvernorat[Région], "" ) VAR __f = SELECTEDVALUE ( Rayon[Famille], "" ) VAR __vus = CONCATENATEX ( VALUES ( Gouvernorat[Gouvernorat] ), "|" & Gouvernorat[Gouvernorat] & "|", "" ) '
         f'VAR __x = {_of(0)} VAR __y = {_of(1)} VAR __s = {_of(2)} VAR __t = ADDCOLUMNS ( ALL ( Gouvernorat ), "@p", CALCULATE ( [Présence] ), "@on", IF ( CONTAINSSTRING ( __vus, "|" & Gouvernorat[Gouvernorat] & "|" ), 1, 0 ) ) VAR __v = FILTER ( __t, [@on] = 1 ) ')
SEA = svg(700, 820, f"""<defs>{grains()}{each("ALL ( Gouvernorat )", f"<path id='g{S('Gouvernorat[Numéro]')}' d='{S('Gouvernorat[Shape]')}'/>")}<linearGradient id='bo' x1='0' x2='1'><stop offset='.9' stop-color='#fff'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></linearGradient><linearGradient id='bv' x1='0' x2='0' y1='0' y2='1'><stop offset='.045' stop-color='#000'/><stop offset='.072' stop-color='#000' stop-opacity='0'/><stop offset='.94' stop-color='#000' stop-opacity='0'/><stop offset='.985' stop-color='#000'/></linearGradient><mask id='mb'><rect width='700' height='820' fill='url(#bo)'/><rect width='700' height='820' fill='url(#bv)'/></mask></defs>
<g mask='url(#mb)'><g transform='translate(0 -80)'><g class='near' style='transform:translate({N('__x')}px,{N('__y')}px) scale({N('__s')})'>
<g transform='translate(5 8)' style='fill:{role('wine')}' opacity='.75'>{each("ALL ( Gouvernorat )", f"<use href='#g{S('Gouvernorat[Numéro]')}'/>")}</g>
<g stroke-linejoin='round'>{each("__t", f"<g class='{pick('__reg = ' + Q + Q, 'fade', 'set')}' style='{after('0.07 * Gouvernorat[Numéro]')}'><g opacity='{pick('[@on] = 1', '1', '.3')}'><use href='#g{S('Gouvernorat[Numéro]')}' style='fill:{role('wine')};stroke:{role('wine')}' stroke-width='2.6'/><use href='#g{S('Gouvernorat[Numéro]')}' fill='url(#m{S(LEVEL)})' stroke='#FFE3A0' stroke-width='.7' stroke-opacity='.75'/></g></g>", "Gouvernorat[Numéro]")}</g></g></g></g>""", STATE)

# Étiquettes de prix ---------------------------------------------------------------------------------------------------------------
_wide = "( 18 + 6.4 * LEN ( Gouvernorat[Gouvernorat] ) )"


def tag(width, name, value, low):
    """L'étiquette blanche d'un rayon de magasin."""
    half = f"{width} / 2"
    return (f"<rect x='{N(f'3 - {half}')}' y='-12' width='{N(width)}' height='32' rx='3' style='fill:{role('wine')}' opacity='.5'/><rect x='{N(f'0 - {half}')}' y='-15' width='{N(width)}' height='32' rx='3' style='fill:{role('surface')}'/><rect x='{N(f'0 - {half}')}' y='-15' width='{N(width)}' height='4' rx='2' style='fill:{pick(low, role('red'), role('gold'))}'/>"
            + words(0, "0.5", name, "cap", "ink", True, "middle") + words(0, 13, value, "small", pick(low, role("red-strong"), role("muted")), low != "", "middle"))


KEY = "".join(f"<circle cx='{M + 10}' cy='{736 + 24 * k}' r='9' fill='url(#m{k})' stroke='#FFE3A0' stroke-width='.8'/>" + words(M + 28, 740 + 24 * k, n, "small", "on-red") for k, n in enumerate(NAMES_L))
_px, _py = "( __x + __s * Gouvernorat[X] )", "( __y + __s * Gouvernorat[Y] )"
_slot = "( 244 + 150 * ( __n3 - COUNTROWS ( FILTER ( __b, Gouvernorat[Y] > __yy ) ) - 1 ) )"
TAGS = svg(1440, 820, f"""<defs>{grains()}</defs><g transform='translate(0 -80)'>{when('__reg <> ""', each("__v", f"<g transform='translate({N(_px)} {N(_py)})'><g class='pop' style='{after('0.7 + 0.04 * Gouvernorat[Numéro]')}'>{tag(_wide, T('Gouvernorat[Gouvernorat]'), T(pct('[@p]')), '[@p] < 0.7')}</g></g>", "Gouvernorat[Y]"),
  each("__pin", f"<path class='draw' pathLength='100' stroke-dasharray='100' d='M{N(_px)} {N(_py)}L176 {N('[@l]')}H150' style='fill:none;stroke:{role('cream')};animation-delay:1.6s' stroke-width='1.2'/><g transform='translate({N(_px)} {N(_py)})'><circle class='ping' r='9' style='fill:none;stroke:{role('cream')}' stroke-width='1.6'/><circle r='5' style='fill:{role('red')};stroke:{role('cream')}' stroke-width='2'/></g><g class='up' style='animation-delay:1.5s'><g transform='translate(100 {N('[@l]')})'>{tag('100', T('Gouvernorat[Gouvernorat]'), T(pct('1 - [@p]') + ' & " vides"'), '1 = 1')}</g></g>"))}
<rect x='188' y='88' width='300' height='40' rx='12' style='fill:{role('tray')};stroke:{role('deep')}'/><rect x='30' y='692' width='172' height='158' rx='10' style='fill:{role('wine')}' opacity='.62'/>{words(M, 712, "Rayons garnis", "small", "gold", True)}{KEY}
<g class='up'>{say(694, 224, T(pct('[Présence]')), 'hero')}</g><g class='up' style='animation-delay:.12s'>{say(1040, 148, T('__line1'), 'head', 'cream', italic=True)}{words(1040, 182, T('__line2'), 'lead', 'on-red')}{words(1040, 206, T('__line3'), 'lead', 'on-red')}{words(1040, 230, T('__line4'), 'lead', 'gold', True)}</g></g>""",
    STATE + 'VAR __b = TOPN ( 3, __v, [@p], ASC, Gouvernorat[Y], ASC ) VAR __n3 = COUNTROWS ( __b ) VAR __pin = ADDCOLUMNS ( __b, "@l", VAR __yy = Gouvernorat[Y] RETURN ' + _slot + ' ) '
    'VAR __1 = TOPN ( 1, __v, [@p], ASC, Gouvernorat[Y], ASC ) VAR __bas = COUNTROWS ( FILTER ( __v, [@p] < 0.7 ) ) + 0 '
    'VAR __line1 = "des rayons garnis" & IF ( __reg = "", "", IF ( __reg = "Centre", " au Centre", " au " & __reg ) ) '
    f'VAR __line2 = {num("[Rayons servis]")} & " rayons sur " & {num("[Rayons relevés]")} & IF ( __f = "", "", ", " & SWITCH ( __f, "Couscous", "couscous", "Intégrales", "intégrales", "Spéciales", "spéciales", "Traditionnelles", "traditionnelles", "Pâtes courtes", "pâtes courtes", "Pâtes longues", "pâtes longues", "pâtes à soupe" ) ) '
    f'VAR __line3 = IF ( __bas = 0, "Aucun gouvernorat sous 70{NB}%.", __bas & IF ( __bas = 1, " gouvernorat", " gouvernorats" ) & " sous 70{NB}%." ) '
    f'VAR __line4 = "Le moins servi : " & MINX ( __1, Gouvernorat[Gouvernorat] ) & ", " & {pct("MINX ( __1, [@p] )")} & "."')

# La gondole -------------------------------------------------------------------------------------------------------------------------
GX, GY, RH, PW = 700, 262, 44, 23.8  # coin, hauteur d'une étagère, largeur d'un paquet
PK = 166  # les boutons natifs tiennent à gauche des paquets
_gy = f"( {GY} + {RH} * Etagere[Rang] )"
_n = "ROUND ( 20 * [@p], 0 )"
GONDOLE = svg(740, 340, f"""<g transform='translate(-680 -250)'><defs><pattern id='pq' width='{PW}' height='40' patternUnits='userSpaceOnUse'><path d='M3 5.5L4.5 2H20L21.5 5.5V36H3Z' fill='#C10F28'/><path d='M3 5.5L4.5 2H20L21.5 5.5Z' fill='#E4485F'/><rect x='6' y='19' width='12.5' height='13' rx='5' fill='#F3BF48'/><path d='M8 22.5h8.5M8 25.5h8.5M8 28.5h8.5' stroke='#8A4A0E' stroke-width='.9'/><circle cx='12.2' cy='12' r='4.6' fill='#fff'/><path d='M12.2 9.6a2.4 2.4 0 1 0 .1 0' fill='none' stroke='#C10F28' stroke-width='1.1'/><path d='M4.2 6V35' stroke='#fff' stroke-opacity='.4' stroke-width='1.2'/><path d='M20.6 6V36' stroke='#3D040D' stroke-opacity='.45' stroke-width='1.8'/></pattern>
<pattern id='vd' width='{PW}' height='40' patternUnits='userSpaceOnUse'><path d='M4 6L5.5 3H19L20.5 6V35.5H4Z' fill='none' stroke='#F9D3BF' stroke-opacity='.6' stroke-dasharray='2.5 2.5'/></pattern></defs>
<rect x='{GX + 5}' y='{GY + 2}' width='700' height='{RH * 7 + 8}' rx='8' style='fill:{role('wine')}' opacity='.5'/><rect x='{GX}' y='{GY - 6}' width='700' height='{RH * 7 + 8}' rx='8' fill='#2B0308'/>
{each("__e", f"<g transform='translate({GX + PK} {N(_gy + ' - 3')})' opacity='{pick('__f = ' + Q + Q + ' || __f = Etagere[Nom de famille]', '1', '.3')}'><rect width='{N(f'{PW} * {_n}')}' height='38' fill='url(#pq)' class='fade' style='{after('0.1 + 0.05 * Etagere[Rang]')}'/><g transform='translate({N(f'{PW} * {_n}')} 0)'><rect width='{N(f'{PW} * ( 20 - {_n} )')}' height='38' fill='url(#vd)'/></g>"
  + words(523, 25, T(pct("[@p]")), "lead", pick("[@p] = MINX ( __e, [@p] )", role("gold"), role("cream")), True, "end").replace(" b'", " b d'") + "</g>")}
{"".join(f"<rect x='{GX + 2}' y='{GY + RH * (k + 1) - 8}' width='696' height='5' fill='#B4741C'/><rect x='{GX + 2}' y='{GY + RH * (k + 1) - 8}' width='696' height='1.4' fill='#F2D59A'/>" for k in range(7))}</g>""",
    'VAR __f = SELECTEDVALUE ( Rayon[Famille], "" ) VAR __e = ADDCOLUMNS ( ALL ( Etagere ), "@p", VAR __nom = Etagere[Nom de famille] RETURN CALCULATE ( [Présence], ALL ( Rayon ), Rayon[Famille] = __nom ) ) ')
LISTE = svg(760, 280, f"<g transform='translate(-680 -610)'>{paper(700, 622, 700, 256)}{say(722, 655, 'Du moins servi au mieux servi', 'title', 'ink')}{words(1378, 655, '1 paquet sur la gondole = 5 % des rayons relevés', 'small', 'muted', anchor='end')}</g>")
BOIS = cloth(head() + blots(260, 21, (330, 500), (230, 260), keep=[(690, 80, 1440, 250), (0, 690, 190, 900), (0, 870, 690, 900), (20, 100, 160, 600)])
             + foot(more=" Contours : geoBoundaries, OpenStreetMap (ODbL)."), ("#8F0E22", "#5E0715", "#2C0309"), (.3, .4), (330, 460, 420, 420), 14, .34)
CARDS = {"Card planche": BOIS, "Card semoule": SEA, "Card étiquettes": TAGS, "Card gondole": GONDOLE, "Card liste": LISTE}
