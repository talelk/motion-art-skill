"""Planche 3, Gamme : quatre appareils dont la façade a une surface proportionnelle aux ventes. L'appareil choisi montre ses deux autres années, en verre, derrière lui."""
from system import N, S, T, after, each, role, svg, words
from trait import AX, AY, FLANC, NB, UP, WX, WY, one, plate

Q = chr(34)

BASE, NORM, ZOOM = 546, 138213, 1.1  # pied de l'arête avant ; les ventes les plus fortes des trois années, à l'échelle 1
HERO, PEOPLE, TRENDS = (260, 148, 1152, 460), (36, 148, 216, 508), (616, 692, 428, 172)
TITLE_AT, TRAY_AT, YEARS_AT = (36, 88, 1110, 62), (340, 626, 1056, 30), (1180, 92, 216, 40)
NAMES = ["1. Ordinateurs", "2. Impression", "3. Solutions, logiciels", "4. Téléphonie"]
APPAREILS = ([("Appareil", "string")], [(n,) for n in NAMES])
PLACE = {0: 352, 1: 838, 2: 1082, 3: 1256}  # arête avant de chaque appareil
FRONTS = {0: (381, 237), 1: (367, 246), 2: (219, 412), 3: (213, 424)}  # quatre façades de même surface
DEPTH = {0: 9, 1: 120, 2: 130, 3: 14}
R = lambda x, y, w, h, c, rx=2, more="": f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' style='fill:{c if 'url' in c else role(c)}'{more}/>"


def body(k, side="m3", top="m1"):
    """Le volume derrière la façade : le flanc gauche et le dessus."""
    (w, h), d = FRONTS[k], DEPTH[k]
    bx, by = WX * d, WY * d
    return (f"<path d='M0 0l{-bx:.1f} {-by:.1f}v-{UP * h:.1f}l{bx:.1f} {by:.1f}z' style='fill:{side if 'url' in side else role(side)}'/>"
            f"<path d='M0 -{UP * h:.1f}l{-bx:.1f} {-by:.1f}l{AX * w:.1f} {AY * w:.1f}l{bx:.1f} {by:.1f}z' style='fill:{role(top)}'/>")


def front(k, art):
    w, h = FRONTS[k]
    return f"<g transform='{FLANC}'><g transform='translate(0 -{h})'>{art}</g></g>"


keys = "".join(f"<path d='M18 {26 + 17 * r}H363' stroke-dasharray='19 4.2' style='stroke:{role('graph')};stroke-width:13'/>" for r in range(5)) + f"<path d='M18 111H82M112 111H268M298 111H363' style='stroke:{role('graph')};stroke-width:13'/>"
D, WALL = 190, 9
LAPTOP = (body(0, "m4") + front(0, R(0, 0, 381, 237, "graph", 9) + R(9, 9, 363, 212, "url(#ec)", 3)
          + f"<path d='M30 176L92 132L140 150L206 92L262 106L338 40' style='fill:none;stroke:{role('lime')};stroke-width:5' stroke-linecap='round' stroke-linejoin='round'/><path d='M30 196H338M30 60V196' style='fill:none;stroke:{role('white')};stroke-width:1.5' opacity='.5'/><path d='M9 150L250 9H372V70L120 221H9Z' style='fill:{role('glare')}' opacity='.09' stroke='none'/><circle cx='190' cy='5' r='1.6' style='fill:{role('sky')}'/>")
          + f"<path d='M0 0l{WX * D:.1f} {WY * D:.1f}v{WALL}l{-WX * D:.1f} {-WY * D:.1f}z' style='fill:{role('m4')}'/><path d='M{WX * D:.1f} {WY * D:.1f}l{AX * 381:.1f} {AY * 381:.1f}v{WALL}l{-AX * 381:.1f} {-AY * 381:.1f}z' fill='url(#al)'/>"
          + f"<g transform='matrix({AX} {AY} {WX} {WY} 0 0)'>{R(0, 0, 381, D, 'm2', 0)}<g stroke-linecap='butt' class='n'>{keys}</g>{R(132, 128, 118, 54, 'm3', 4)}</g>")
PRINTER = (body(1) + f"<path d='M{-WX * 90:.1f} {-UP * 246 - WY * 90:.1f}l{AX * 60:.1f} {AY * 60:.1f}v-84l{AX * 240:.1f} {AY * 240:.1f}v84z' style='fill:{role('white')}'/><path d='M{-WX * 90 + AX * 78:.1f} {-UP * 246 - WY * 90 + AY * 78 - 60:.1f}l{AX * 150:.1f} {AY * 150:.1f}m{-AX * 150:.1f} {-AY * 150 + 18:.1f}l{AX * 190:.1f} {AY * 190:.1f}m{-AX * 190:.1f} {-AY * 190 + 18:.1f}l{AX * 110:.1f} {AY * 110:.1f}' style='fill:none;stroke:{role('subtle')};stroke-width:4'/>"
           + front(1, R(0, 0, 367, 246, "url(#al)", 10) + R(0, 0, 367, 72, "graph", 10) + R(22, 18, 112, 38, "url(#ec)", 3) + R(290, 28, 18, 18, "m4", 9) + R(322, 28, 18, 18, "lime", 9, " class='led'") + R(38, 94, 291, 64, "graph", 4) + R(38, 186, 291, 40, "m3", 4) + R(158, 200, 50, 8, "m5", 4)
                   + f"<g>{R(62, 120, 243, 112, 'white', 1)}<path d='M84 146h92M84 164h190M84 182h190M84 200h130' style='stroke:{role('subtle')};stroke-width:5'/>{R(236, 136, 48, 16, 'sky', 1)}</g>"))
SERVER = (body(2, "url(#tl)") + front(2, R(0, 0, 219, 412, "graph", 6) + "".join(R(12, 14 + 64 * i, 195, 54, "graph-2", 3) + "".join(R(66 + 22 * j, 22 + 64 * i, 17, 38, "m5" if i < 3 else "m4", 1) for j in range(6)) + f"<circle cx='28' cy='{34 + 64 * i}' r='5' class='led' style='fill:{role('lime' if i % 2 else 'sky')};animation-delay:{-.4 * i:.1f}s'/><circle cx='46' cy='{34 + 64 * i}' r='5' class='led' style='fill:{role('sky')};animation-delay:{-.7 * i:.1f}s'/><path d='M22 {54 + 64 * i}h30' style='stroke:{role('m4')};stroke-width:3'/>" for i in range(6))))
PHONE = (f"<g transform='translate({-WX * 14:.1f} {-WY * 14:.1f})'>{front(3, R(0, 0, 213, 424, 'm4', 34))}</g><g transform='translate({-WX * 7:.1f} {-WY * 7:.1f})'>{front(3, R(0, 0, 213, 424, 'm3', 34) )}</g>"
         + front(3, R(0, 0, 213, 424, "graph", 34) + R(8, 8, 197, 408, "url(#ec)", 27) + R(76, 18, 60, 17, "graph", 8) + "".join(R(28 + 43 * (i % 4), 70 + 46 * (i // 4), 30, 30, c, 8, " opacity='.92'") for i, c in enumerate(["white", "lime", "sky", "glass", "copper-2", "white", "glass", "lime", "glass", "sky", "white", "copper-2"])) + R(28, 232, 157, 74, "white", 12, " opacity='.2'") + f"<path d='M42 284L74 262L104 272L170 246' style='fill:none;stroke:{role('white')};stroke-width:4' stroke-linecap='round' stroke-linejoin='round'/>" + R(26, 350, 161, 44, "white", 16, " opacity='.25'") + R(76, 404, 62, 4, "white", 2)))
ART = {0: LAPTOP, 1: PRINTER, 2: SERVER, 3: PHONE}
DEFS = (f"<linearGradient id='ec' x1='0' y1='1' x2='.8' y2='0'><stop offset='0' stop-color='#1A2E5C'/><stop offset='.6' stop-color='#1D6EB2'/><stop offset='1' stop-color='#52B6E8'/></linearGradient><linearGradient id='al' x1='0' y1='0' x2='.4' y2='1'><stop offset='0' style='stop-color:{role('m1')}'/><stop offset='1' style='stop-color:{role('m3')}'/></linearGradient><linearGradient id='tl' x1='0' x2='1' y1='0' y2='0'><stop offset='0' style='stop-color:{role('m4')}'/><stop offset='1' style='stop-color:{role('m2')}'/></linearGradient>"
        + "".join(f"<g id='a{k}'>{v}</g>" for k, v in ART.items())
        + "".join(f"<g id='v{k}' transform='{FLANC}'><rect y='-{h}' width='{w}' height='{h}' rx='{34 if k == 3 else 8}'/></g>" for k, (w, h) in FRONTS.items()))

CHOIX = ('VAR __y = SELECTEDVALUE ( Gamme[Année gamme], "2020" ) VAR __avant = SWITCH ( __y, "2020", "2019", "2019", "2018", "" ) '
         + "VAR __k = SWITCH ( SELECTEDVALUE ( Appareils[Appareil], " + Q + Q + " ), " + ", ".join(f"{Q}{n}{Q}, {i}" for i, n in enumerate(NAMES)) + ", -1 ) "
         + f'VAR __a = ADDCOLUMNS ( ALL ( Segment ), "@v", Segment[Ventes segment], "@k", {ZOOM} * SQRT ( DIVIDE ( Segment[Ventes segment], {NORM} ) ), "@x", SWITCH ( Segment[Place], 0, {PLACE[0]}, 1, {PLACE[1]}, 2, {PLACE[2]}, {PLACE[3]} ), '
           '"@r", IF ( Segment[Année gamme] = __y, 0, IF ( Segment[Année gamme] = "2018" || Segment[Année gamme] = "2020" && __y = "2018", 2, 1 ) ) ) '
           'VAR __s = FILTER ( __a, Segment[Année gamme] = __y ) VAR __t = SUMX ( __s, [@v] ) ')
BACK = 70  # écart entre deux années, en unités de profondeur
_gx, _gy = f"( [@x] - {WX * BACK:.1f} * [@r] )", f"( {BASE} - {WY * BACK:.1f} * [@r] )"
_h = "SWITCH ( Segment[Place], 0, 237, 1, 246, 2, 412, 424 )"
GHOSTS = each("FILTER ( __a, Segment[Place] = __k && [@r] > 0 )", f"<g transform='translate({N(_gx)} {N(_gy)})'><g class='out' style='--x:{N(f'{WX * BACK:.1f} * [@r]')}px;--y:{N(f'{WY * BACK:.1f} * [@r]')}px;animation-duration:.9s'><g class='e' transform='scale({N('[@k]')})' style='fill:{role('glass')};fill-opacity:.5;stroke:{role('blue')};stroke-width:1.4'><use href='#v{S('Segment[Place]')}'/></g></g></g>"
              + f"<g class='up' style='animation-delay:.7s'><path class='t' d='M{N(_gx + ' + 5')} {N(f'{_gy} - {UP} * [@k] * {_h} + 4')}V{N('214 - 28 * [@r]')}h10' style='stroke:{role('edge')}'/><circle cx='{N(_gx + ' + 5')}' cy='{N(f'{_gy} - {UP} * [@k] * {_h} + 4')}' r='3' style='fill:{role('surface')};stroke:{role('edge')}'/>" + words(N(f"{_gx} + 20"), N("218 - 28 * [@r]"), T(f'Segment[Année gamme] & {Q} : {Q} & {one("[@v] / 1000")}'), "body halo", "ink", True) + "</g>", "0 - [@r]")
DEVICES = GHOSTS + each("__s", f"<g transform='translate({N('[@x]')} {BASE})'{S('IF ( __k < 0 || __k = Segment[Place], ' + Q + Q + ', ' + Q + " opacity='.28'" + Q + ' )')}><g class='{S('IF ( __k < 0, ' + Q + 'pop' + Q + ', ' + Q + Q + ' )')}' style='{after('0.12 * Segment[Place]')}'><use href='#a{S('Segment[Place]')}' class='e' transform='scale({N('[@k]')})'/></g></g>")
VALUES = each("__s", f"<g{S('IF ( __k < 0 || __k = Segment[Place], ' + Q + Q + ', ' + Q + " opacity='.45'" + Q + ' )')}>" + words(N(f"{TRAY_AT[0]} + 132 + 264 * Segment[Place]"), 616, T(f'{one("[@v] / 1000")} & {Q} millions, {Q} & {one("100 * [@v] / __t")} & {Q}{NB}%{Q}'), "title", "ink", anchor="middle") + "</g>")
SCENE = svg(HERO[2], HERO[3], f"<defs>{DEFS}</defs><g transform='translate({-HERO[0]} {-HERO[1]})'>{DEVICES}</g>", CHOIX)
FLOOR = svg(HERO[2], HERO[3], f"<g transform='translate({-HERO[0]} {-HERO[1]})'>" + "".join(f"<ellipse cx='{x}' cy='{y}' rx='{w}' ry='{h}' style='fill:{role('graph')}' opacity='.09'/>" for x, y, w, h in ((570, 556, 260, 24), (900, 538, 130, 14), (1122, 542, 100, 12), (1316, 542, 84, 10)))
            + "".join(f"<path class='t axe' d='M{x - 130} {BASE - 41}L{x + 96} {BASE + 30}' style='stroke:{role('subtle')}' stroke-dasharray='26 6 6 6'/>" for x in PLACE.values()) + "</g>")

# Titre, clients, régions, trois années --------------------------------------------
PHRASE = CHOIX + 'VAR __v = MAXX ( FILTER ( __s, Segment[Place] = __k ), [@v] ) VAR __p = MAXX ( FILTER ( __a, Segment[Place] = __k && Segment[Année gamme] = __avant ), [@v] ) VAR __tel = MAXX ( FILTER ( __s, Segment[Place] = 3 ), [@v] ) VAR __pc = MAXX ( FILTER ( __s, Segment[Place] = 0 ), [@v] ) VAR __n = SWITCH ( __k, 0, "les ordinateurs et accessoires", 1, "l\'impression", 2, "les solutions et logiciels", "la téléphonie mobile" ) VAR __g = ROUND ( __v / 1000, 1 ) - ROUND ( __p / 1000, 1 ) '
TITLE = svg(TITLE_AT[2], TITLE_AT[3], f"<g class='up'>{words(0, 30, T(f'IF ( __k < 0, {Q}En {Q} & __y & {Q}, {Q} & {one("100 * __pc / __t")} & {Q}{NB}% des ventes en ordinateurs, {Q} & {one("100 * __tel / __t")} & {Q}{NB}% en téléphones.{Q}, {Q}En {Q} & __y & {Q}, {Q} & __n & IF ( __k = 0 || __k = 2, {Q} pèsent {Q}, {Q} pèse {Q} ) & {one("__v / 1000")} & {Q} millions de dinars.{Q} )'), 'head')}</g><g class='up' style='animation-delay:.1s'>"
            + words(1, 53, T(f'IF ( __k < 0, {Q}Dernier détail publié : 2020. Choisissez un appareil pour voir ses trois années.{Q}, IF ( __avant = {Q}{Q}, {Q}Première année du détail publié.{Q}, {one("ABS ( __g )")} & {Q} millions de {Q} & IF ( __g < 0, {Q}moins{Q}, {Q}plus{Q} ) & {Q} qu{chr(39)}en {Q} & __avant & {Q}.{Q} ) & {Q} Dernier détail publié : 2020.{Q} )'), "lead", "muted") + "</g>", PHRASE)


def gauge(table, name, rank, share, text, first, pitch):
    """Barres cotées : une réglette de métal, sa cote au bout."""
    y = f"( {first} + {pitch} * {rank} )"
    return each(f"ALL ( {table} )", words(16, N(f"{y} - 7"), T(name), "body") + words(200, N(f"{y} - 7"), T(text), "body", "ink", True, "end")
                + f"<rect x='16.5' y='{N(y)}' width='183' height='8' style='fill:{role('paper-2')}'/><g class='e'><rect class='wide' x='16.5' y='{N(y)}' width='{N(f'1.83 * {share}')}' height='8' style='fill:{role('blue')}'/></g>")


CLIENTS = svg(*PEOPLE[2:], plate(0, 0, *PEOPLE[2:], "À qui, en 2020") + words(16, 290, "Où, en 2020", "title") + f"<path d='M16 262.5H200' style='stroke:{role('line')}'/>" + gauge("Client", "Client[Client]", "Client[Rang client]", "Client[Part client]", f'FORMAT ( Client[Part client], "0" ) & {Q}{NB}%{Q}', 62, 43) + gauge("Region", "Region[Région]", "Region[Rang région]", "Region[Part région]", f'{one("Region[Part région]")} & {Q}{NB}%{Q}', 326, 40))
_i = f'SWITCH ( Segment[Année gamme], {Q}2018{Q}, 0, {Q}2019{Q}, 1, 2 )'
_tx, _ty = f"( 46 + 96 * {_i} )", "( 146 - 0.76 * [@v] / 1000 )"
_show = "( __k < 0 || Segment[Place] = __k )"
_hue = f'IF ( __k = Segment[Place], {Q}var(--blue){Q}, {Q}var(--m4){Q} )'
TREND = svg(TRENDS[2], TRENDS[3], plate(0, 0, TRENDS[2], TRENDS[3], "Trois années, quatre familles", "millions de dinars")
            + "".join(words(46 + 96 * i, 164, y, "small", "muted", anchor="middle") + f"<path d='M{46 + 96 * i} 38V150' style='stroke:{role('line')}' stroke-dasharray='2 3'/>" for i, y in enumerate((2018, 2019, 2020)))
            + each("__s", f"<path d='M{S(f'( VAR __f = Segment[Place] RETURN CONCATENATEX ( FILTER ( __a, Segment[Place] = __f ), KR.Svg.Num ( {_tx} ) & {Q} {Q} & KR.Svg.Num ( {_ty} ), {Q}L{Q}, Segment[Année gamme], ASC ) )')}' pathLength='100' stroke-dasharray='100' class='draw' style='fill:none;stroke:{S(f'IF ( __k < 0, {Q}var(--blue){Q}, {_hue} )')}' stroke-width='{S('IF ( __k = Segment[Place], 2.6, 1.5 )')}'/>")
            + each("__a", f"<circle cx='{N(_tx)}' cy='{N(_ty)}' r='{S('IF ( Segment[Année gamme] = __y, 4, 2.6 )')}' style='fill:{S(f'IF ( Segment[Année gamme] = __y, {Q}var(--blue){Q}, {Q}var(--surface){Q} )')};stroke:{role('blue')}'/>")
            + each("FILTER ( __a, Segment[Année gamme] = " + Q + "2020" + Q + " )", words(252, N(f"{_ty} + SWITCH ( Segment[Place], 1, 11, 2, -1, 4 )"), T(f'{one("[@v] / 1000")} & {Q}  {Q} & SWITCH ( Segment[Place], 0, {Q}Ordinateurs{Q}, 1, {Q}Impression{Q}, 2, {Q}Solutions{Q}, {Q}Téléphonie{Q} )'), "small", S(f'IF ( __k = Segment[Place], {Q}var(--ink){Q}, {Q}var(--muted){Q} )'), True)), CHOIX)
TRAY = svg(TRAY_AT[2], TRAY_AT[3], f"<rect width='{TRAY_AT[2]}' height='{TRAY_AT[3]}' rx='3' style='fill:{role('chassis')}'/>")
LABELS = svg(1056, 24, f"<g transform='translate({-TRAY_AT[0]} -600)'>{VALUES}</g>", CHOIX)
CARDS = {"Card titre gamme": TITLE, "Card sol": FLOOR, "Card appareils": SCENE, "Card ventes appareils": LABELS, "Card plateau gamme": TRAY, "Card clients": CLIENTS, "Card familles": TREND}


def page(b, col, m, left, put, start, choices, tight):
    p, n = start(2)
    put(p, "Card titre gamme", TITLE_AT, "La réponse : le poids des familles, ou de l'appareil choisi")
    put(p, "Card clients", PEOPLE, "Part des ventes par type de client et par région en 2020")
    put(p, "Card sol", HERO, "Ombres et axes")
    put(p, "Card appareils", HERO, "Ordinateur, imprimante, serveur et téléphone : la surface de chaque façade suit ses ventes")
    put(p, "Card ventes appareils", (TRAY_AT[0], 600, 1056, 24), "Ventes et part de chaque famille")
    put(p, "Card plateau gamme", TRAY_AT, "Plateau du choix de l'appareil")
    choices(p, "appareil", TRAY_AT, "Appareils", "Appareil", None, count=4, gap=8)
    put(p, "Card plateau années", YEARS_AT, "Plateau du choix de l'année")
    choices(p, "annee", YEARS_AT, "Gamme", "Année gamme", "2020", count=3)
    n.table("marques", (36, 668, 564, 196), [(col("Marque", "Marque"), "Achats par marque, milliers DT", 210, left), (m("Marque 2018"), "2018", 76), (m("Marque 2019"), "2019", 76), (m("Marque 2020"), "2020", 76), (m("Barre marque"), "Année choisie", 126, {"bar": "sky", "left": True})], (m("Marque 2020"), "Descending"), "Achats par marque de 2018 à 2020")
    tight(p, n)
    put(p, "Card familles", TRENDS, "Ventes des quatre familles de 2018 à 2020")
    return p
