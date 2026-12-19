"""Planche 1, Marge : un téléphone dont les sept pièces s'écartent le long d'un axe. L'épaisseur de chaque pièce est son montant, sur 100 dinars vendus."""
from system import N, S, T, after, each, role, svg, when, words
from trait import ANGLE, AX, AY, FACE, UP, WX, WY, caps, one, plate, plural, slab, two

X0, Y0, K, GAP = 52, 344, 5, 116  # coin haut gauche de la première pièce ; unités d'axe par dinar ; vide entre deux pièces
PW, PH = 170, 312  # la façade, en unités
FIRST, STEP, BALLOON = 99, 105, 198  # centre du premier repère, pas, haut des repères
HERO, DETAIL = (28, 148, 1144, 540), (1180, 148, 216, 528)
NOTE_SCALE = f"{K * AX:.1f}".replace(".", ",")
SUJETS = {1: "le bénéfice représente", 2: "les impôts prennent", 3: "la banque et le change prennent", 4: "les amortissements prennent", 5: "les autres charges prennent", 6: "les salaires prennent", 7: "les achats prennent"}

# Les façades, dessinées à plat sur 170 x 312 -----------------------------------
R = lambda x, y, w, h, c, rx=2, more="": f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' style='fill:{role(c)}'{more}/>"
C = lambda x, y, r, c, more="": f"<circle cx='{x}' cy='{y}' r='{r}' style='fill:{role(c)}'{more}/>"
L = lambda d, c, w=1, more="": f"<path d='{d}' class='t' style='stroke:{role(c)};stroke-width:{w}'{more}/>"
BASE = "<use href='#s' style='fill:url(#metal)'/>"
screws = "".join(C(x, y, 3.4, "m3") + L(f"M{x - 2} {y}h4", "m5") for x in (14, 156) for y in (26, 286))
FACES = {
    1: "<use href='#s' style='fill:var(--graph)'/><rect x='6' y='6' width='158' height='300' rx='21' style='fill:url(#ecran)'/><path d='M6 150L164 20V27A21 21 0 0 0 143 6H27A21 21 0 0 0 6 27Z' style='fill:var(--glare)' opacity='.1'/>" + R(62, 13, 46, 12, "graph", 6) + R(58, 293, 54, 4, "glare", 2),
    2: BASE + R(16, 44, 138, 224, "copper", 8) + "<rect x='16' y='44' width='138' height='224' rx='8' style='fill:url(#raye)'/>" + R(40, 108, 90, 96, "copper-2", 4) + L("M52 124h66M52 136h66M52 148h44M52 176h66M52 188h30", "copper", 1.6) + screws,
    3: BASE + R(14, 56, 142, 142, "graph", 71) + "".join(f"<circle cx='85' cy='127' r='{r}' class='t' style='stroke:{role('copper-2')};stroke-width:3.2'/>" for r in (28, 36, 44, 52, 60)) + L("M106 188V232M114 184V232", "copper", 3) + R(64, 230, 72, 46, "copper-2", 7) + L("M64 246h24M64 260h24M136 246h-24M136 260h-24M88 230v46M112 230v46", "edge") + screws,
    4: BASE + R(18, 18, 134, 96, "m4", 8) + R(18, 122, 134, 118, "m4", 8) + R(18, 248, 134, 46, "m4", 8) + L("M18 30L152 102M152 30L18 102M18 136L152 226M152 136L18 226", "m2", 5) + C(85, 66, 13, "m2") + C(85, 181, 13, "m2") + C(85, 66, 5, "m5") + C(85, 181, 5, "m5") + screws,
    5: BASE + "<path d='M16 18H154V126H92V206H154V294H16Z' style='fill:var(--board)'/>" + L("M28 138V284M36 138V274M44 138V262H74M52 138V250H78M60 138V196M112 128V112M122 128V108M132 128V112", "sky", 1.1, " opacity='.7'") + R(30, 32, 52, 52, "graph", 3) + R(38, 40, 36, 36, "graph-2", 2) + R(94, 34, 46, 28, "m3", 2) + R(94, 72, 46, 34, "graph", 2) + R(30, 98, 28, 18, "m2", 1) + R(88, 224, 50, 40, "m3", 2) + R(88, 272, 50, 12, "copper-2", 1) + C(142, 138, 4, "m3") + R(104, 138, 44, 56, "m3", 3) + screws,
    6: BASE + R(20, 28, 130, 230, "graph", 10) + R(20, 28, 130, 34, "graph-2", 10) + "<path d='M92 98L62 158H84L76 204L110 140H88Z' style='fill:var(--sky)'/>" + L("M32 74h106M32 230h62M32 240h44", "m4", 1.4) + R(60, 258, 50, 12, "copper-2", 2) + L("M72 270v20M98 270v20", "copper", 4) + screws,
    7: "<use href='#s' style='fill:url(#dos)'/>" + R(16, 16, 74, 88, "glass", 18, " opacity='.55'") + "".join(C(x, y, 17, "graph") + C(x, y, 9, "navy") + C(x - 3, y - 4, 3, "sky") for x, y in ((39, 39), (39, 79))) + C(70, 59, 5, "glare") + "<path d='M62 170a34 34 0 1 0 46 0' class='t' style='stroke:var(--glass);stroke-width:2' opacity='.55'/>",
}
DEFS = (f"<linearGradient id='lustre' x1='0' y1='0' x2='.12' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.42'/><stop offset='.22' stop-color='#fff' stop-opacity='.04'/><stop offset='.3' stop-color='#fff' stop-opacity='.2'/><stop offset='.5' stop-color='#fff' stop-opacity='0'/><stop offset='1' stop-color='#001830' stop-opacity='.35'/></linearGradient><clipPath id='vitre'><rect x='6' y='6' width='158' height='300' rx='21'/></clipPath>"
        f"<linearGradient id='metal' x1='0' y1='0' x2='1' y2='1'><stop offset='0' style='stop-color:{role('m1')}'/><stop offset='.55' style='stop-color:{role('m2')}'/><stop offset='1' style='stop-color:{role('m3')}'/></linearGradient>"
        f"<linearGradient id='ecran' x1='0' y1='1' x2='.7' y2='0'><stop offset='0' style='stop-color:{role('navy')}'/><stop offset='.6' stop-color='#1D6EB2'/><stop offset='1' stop-color='#52B6E8'/></linearGradient>"
        f"<linearGradient id='dos' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#3D86C4'/><stop offset='1' stop-color='#1B4F85'/></linearGradient>"
        f"<pattern id='raye' width='7' height='7' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><path d='M0 0V7' style='stroke:{role('copper-2')}' stroke-width='1.4'/></pattern>"
        f"<rect id='s' width='{PW}' height='{PH}' rx='26' transform='{FACE}' class='e'/>")
DEFS += "".join(f"<g id='f{k}' class='e' transform='{FACE}' style='stroke-width:.9'>{v.replace(chr(39) + '#s' + chr(39), chr(39) + '#p' + chr(39))}</g>" for k, v in FACES.items()) + f"<rect id='p' width='{PW}' height='{PH}' rx='26'/>"

COMPTE = ('VAR __y = SELECTEDVALUE ( Choix[Exercice choisi], "2025" ) VAR __p = SELECTEDVALUE ( Pieces[Pièce], 0 ) VAR __r = FILTER ( ALL ( Compte ), Compte[Exercice choisi] = __y ) VAR __t = SUMX ( __r, Compte[Dinars] ) '
          'VAR __q = ADDCOLUMNS ( __r, "@n", 8 - Compte[Ordre], "@d", 100 * DIVIDE ( Compte[Dinars], __t ) ) ')
LAYERS = COMPTE + f'VAR __c = ADDCOLUMNS ( __q, "@s", VAR __n = [@n] RETURN {K} * COALESCE ( SUMX ( FILTER ( __q, [@n] < __n ), [@d] ), 0 ) + {GAP} * ( __n - 1 ) ) '
on = "( __p = 0 || [@n] = __p )"
RISE = 26  # une pièce choisie sort de l'axe de 26 pixels
_dx, _dy = f"( {X0} + {AX} * [@s] )", f"( {Y0} + {AY} * [@s] )"
_lift = f"IF ( [@n] = __p, 0 - {RISE}, 0 )"
_lame = f"{K} * ( [@d] - [Value] )"
PIECES = each("__c", f"<g transform='translate({N(_dx)} {N(_dy + ' + ' + _lift)})'{S('IF ( ' + on + ', "", " opacity=' + chr(39) + '.3' + chr(39) + '" )')}>"
              f"<g class='{S('IF ( __p = 0, "out", IF ( [@n] = __p, "pick", "" ) )')}' style='--x:{N(f'0 - {AX * GAP:.2f} * ( [@n] - 1 )')}px;--y:{N(f'IF ( __p = 0, {-AY * GAP:.2f} * ( [@n] - 1 ), {RISE} )')}px'>"
              + f"<g style='fill:var(--{S('SWITCH ( [@n], 1, "lime", 7, "blue", "m4" )')})'>"
              + each("GENERATESERIES ( 0, INT ( [@d] ), 1 )", f"<use href='#s' x='{N(f'{AX} * {_lame}')}' y='{N(f'{AY} * {_lame}')}'{S('IF ( [@n] = 7 && [Value] > 0 && MOD ( [Value], 10 ) = 0, " class=' + chr(39) + 'x' + chr(39) + '", "" )')}/>") + "</g>" + when("[@n] = 7", f"<path d='M{WX * PW:.1f} {WY * PW + 14:.1f}l{N(f'{AX * K} * [@d]')} {N(f'{AY * K} * [@d]')}v{UP * PH - 28:.1f}l{N(f'0 - {AX * K} * [@d]')} {N(f'0 - {AY * K} * [@d]')}z' fill='url(#lustre)'/>") + f"<use href='#f{S('[@n]')}'/>"
              + when("[@n] = 1", f"<g transform='{FACE}'><text x='85' y='150' text-anchor='middle' style='fill:{role('white')};font-size:58px;letter-spacing:-.04em'>{T(two('[@d]'))}</text><text x='85' y='176' text-anchor='middle' style='fill:{role('white')};font-size:16px'>dinars gardés</text>{R(34, 200, 102, 5, 'lime', 2)}<g clip-path='url(#vitre)'><g class='reflet'><path d='M-90 320L10 -10H50L-50 320Z' style='fill:var(--glare)' opacity='.22'/></g></g></g>")
              + "</g></g>", "Compte[Ordre]")
_bx = f"( {FIRST} + {STEP} * ( [@n] - 1 ) )"
CALLOUTS = each("__c", f"<g{S('IF ( ' + on + ', "", " opacity=' + chr(39) + '.45' + chr(39) + '" )')}><g class='{S('IF ( __p = 0, "up", "" )')}' style='{after('0.9 + 0.07 * [@n]')}'><path class='t' d='M{N(_bx)} {BALLOON + 30}V{N(_dy + ' - 24 - 8 * MOD ( [@n], 2 )')}L{N(_dx + f' + {WX * PW / 2:.1f}')} {N(_dy + f' + {WY * PW / 2 + 5:.1f} + ' + _lift)}' style='stroke:{role('edge')}'/><circle cx='{N(_dx + f' + {WX * PW / 2:.1f}')}' cy='{N(_dy + f' + {WY * PW / 2 + 5:.1f} + ' + _lift)}' r='3' style='fill:{role('surface')};stroke:{role('edge')}' stroke-width='1.4'/>"
                + f"<circle cx='{N(_bx)}' cy='{BALLOON + 15}' r='16' style='fill:{role('chip')};stroke:{role('paper')}' stroke-width='2'/>" + words(N(_bx), 167, T("Compte[Court]"), "small", "muted", anchor="middle") + words(N(_bx), 189, T(two("[@d]")), "num", S('IF ( [@n] = 1, "var(--lime-ink)", "var(--ink)" )'), anchor="middle") + "</g></g>")

# La cote de la grosse pièce suit son arête du bas
_lx, _ly = f"( {X0} + {WX * PW:.1f} + {AX} * __s7 )", f"( {Y0} + {WY * PW + UP * PH:.1f} + {AY} * __s7 )"
_len = f"{K} * __d7"
COTE = (f"<g class='{S('IF ( __p = 0, ' + chr(34) + 'fade' + chr(34) + ', ' + chr(34) + chr(34) + ' )')}' style='animation-delay:1.5s'{S('IF ( __p = 0 || __p = 7, "", " opacity=' + chr(39) + '.35' + chr(39) + '" )')}><g transform='{ANGLE} {N(_lx)} {N(_ly)})'><path class='t' d='M0 4V30M{N(f'0.8427 * {_len}')} 4V30M0 24H{N(f'0.8427 * {_len}')}M7 21L0 24L7 27M{N(f'0.8427 * {_len} - 7')} 21l7 3l-7 3' style='stroke:{role('edge')}'/>"
        + f"<g transform='translate({N(f'0.4213 * {_len}')} 46)'>" + words(0, 0, T(two("__d7") + ' & " lames d\'un dinar : les appareils achetés"'), "body", "ink", True, "middle") + "</g></g></g>")
HERO_SVG = svg(HERO[2], HERO[3], f"<defs>{DEFS}</defs><g transform='translate({-HERO[0]} {-HERO[1]})'>{PIECES}{CALLOUTS}{COTE}"
               f"<g class='t' style='stroke:{role('edge')}'><path d='M760 652v10h41.8v-10M768.4 662v-5M776.7 662v-5M785.1 662v-5M793.4 662v-5'/></g>{words(812, 663, '10 dinars. Une lame vaut un dinar, un trait clair en compte dix.', 'small', 'muted')}</g>",
               LAYERS + "VAR __s7 = MAXX ( FILTER ( __c, [@n] = 7 ), [@s] ) VAR __d7 = MAXX ( FILTER ( __c, [@n] = 7 ), [@d] ) ")

# Le titre et la vue de détail --------------------------------------------------
TITLE_AT = (36, 88, 1040, 62)
PIECE = COMPTE + 'VAR __k = IF ( __p = 0, 1, __p ) VAR __v = ROUND ( MAXX ( FILTER ( __q, [@n] = __k ), [@d] ), 2 ) VAR __m = MAXX ( FILTER ( __q, [@n] = __k ), Compte[Dinars] ) VAR __avant = SWITCH ( __y, "2025", "2024", "2024", "2023", "" ) '
PIECE += 'VAR __h = ADDCOLUMNS ( FILTER ( ALL ( Compte ), Compte[Ordre] = 8 - __k ), "@v", VAR __z = Compte[Exercice choisi] RETURN ROUND ( 100 * DIVIDE ( Compte[Dinars], SUMX ( FILTER ( ALL ( Compte ), Compte[Exercice choisi] = __z ), Compte[Dinars] ) ), 2 ) ) VAR __max = MAXX ( __h, [@v] ) VAR __e = __v - MAXX ( FILTER ( __h, Compte[Exercice choisi] = __avant ), [@v] ) '
_move = f'IF ( __avant = "", "Premier exercice de la série.", {two("ABS ( __e )")} & {plural("__e", "dinar")} & IF ( __e < 0, " de moins", " de plus" ) & " qu\'en " & __avant & "." )'
_sujet = "MAXX ( FILTER ( ALL ( Pieces ), Pieces[Pièce] = __k ), Pieces[Sujet] )"
_ach = "ROUND ( MAXX ( FILTER ( __q, [@n] = 7 ), [@d] ), 2 )"
TITLE = svg(TITLE_AT[2], TITLE_AT[3], f"<g class='up'>{words(0, 30, T(f'IF ( __p = 0, "Sur 100 dinars vendus en " & __y & ", SMART en garde " & {two("__v")} & ".", "En " & __y & ", " & {_sujet} & " " & {two("__v")} & {plural("__v", "dinar")} & " sur 100 vendus." )'), 'head')}</g><g class='up' style='animation-delay:.1s'>"
            + words(1, 53, T(f'IF ( __p = 0, "Les achats prennent " & {two(_ach)} & " dinars. Les six autres pièces se partagent " & {two("100 - " + _ach)} & " dinars.", "Soit " & {one("__m / 1000000")} & {plural("__m / 1000000", "million")} & " de dinars dans l\'année. Un second clic sur le repère referme la pièce." )'), "lead", "muted") + "</g>", PIECE)
DX, DY, DW, DH = DETAIL
_row = '( SWITCH ( Compte[Exercice choisi], "2023", 0, "2024", 1, 2 ) )'
DETAIL_SVG = svg(DW, DH, plate(0, 0, DW, DH) + caps(16, 26, T('"DÉTAIL, PIÈCE " & __k'), "blue-ink") + words(16, 48, T("MAXX ( FILTER ( ALL ( Pieces ), Pieces[Pièce] = __k ), Pieces[Désignation] )"), "title")
                 + f"<g class='up'>{words(13, 106, T(two('__v')), 'hero', S('IF ( __k = 1, "var(--lime-ink)", "var(--ink)" )'))}</g>" + words(16, 130, "dinars sur 100 vendus", "small", "muted") + words(16, 149, T(one("__m / 1000000") + f' & {plural("__m / 1000000", "million")} & " dans l\'année"'), "small", "muted")
                 + f"<path d='M16 166H{DW - 16}' style='stroke:{role('line')}'/>"
                 + each("__h", f"<g{S('IF ( Compte[Exercice choisi] = __y, "", " opacity=' + chr(39) + '.5' + chr(39) + '" )')}><g transform='translate(18 {N(f'258 + 92 * {_row}')})'><g class='wide' style='{after(f'0.15 * {_row}')}'>{slab('118 * [@v] / __max', 46, 48, S('IF ( Compte[Exercice choisi] = __y, IF ( __k = 1, "var(--lime)", "var(--blue)" ), "var(--m3)" )'))}</g></g>"
                        + words(DW - 16, N(f"234 + 92 * {_row}"), T(two("[@v]")), "num", "ink", anchor="end") + words(DW - 16, N(f"250 + 92 * {_row}"), T("Compte[Exercice choisi]"), "small", "muted", anchor="end") + "</g>")
                 + f"<path d='M16 466H{DW - 16}' style='stroke:{role('line')}'/>" + words(16, 490, T(_move), "body", "ink", True) + words(16, 510, "Plaques à l'échelle de la pièce.", "small", "muted"), PIECE)

# Le fond : l'axe et les lignes d'éclatement, que nul choix ne redessine ---------
END = 1140
_axis = lambda dx, dy, cls, dash, w: f"<path class='t {cls}' d='M{X0 + dx - 24:.1f} {Y0 + dy + 3.3:.1f}L{END + dx - 60:.1f} {Y0 + dy + AY / AX * (END - X0 - 60):.1f}' style='stroke:{role('subtle')}' stroke-dasharray='{dash}' stroke-width='{w}'/>"
GROUND = svg(HERO[2], HERO[3], f"<g transform='translate({-HERO[0]} {-HERO[1]})'>" + "".join(_axis(WX * x, WY * x + UP * y, "", "3 4", 1) for x, y in ((14, 26), (156, 26), (14, 286), (156, 286))) + _axis(WX * PW / 2, WY * PW / 2 + UP * PH / 2, "axe", "26 6 6 6", 1.2)
             + f"<ellipse cx='600' cy='650' rx='520' ry='16' transform='rotate(-5 600 650)' style='fill:{role('graph')}' opacity='.05'/></g>")

# Le taux de marge brute, trimestre par trimestre --------------------------------
RATE_AT = (616, 692, 428, 172)
_rx = "( 36 + 21 * ( Trimestre[Rang] - 5 ) )"
_rate = "( 100 * ( 1 - DIVIDE ( Trimestre[Achats vendus], Trimestre[Revenus] ) ) )"
_ry = f"( 134 - 14 * ( {_rate} - 11 ) )"
RATE = svg(RATE_AT[2], RATE_AT[3], plate(0, 0, RATE_AT[2], RATE_AT[3], "Marge brute, 2022 à 2026", "% des ventes, T2 2022 et T4 calculés") + "".join(f"<path d='M30 {134 - 14 * (v - 11)}H414' style='stroke:{role('line')}' stroke-dasharray='2 3'/>" + words(26, 138 - 14 * (v - 11), v, "small", "muted", anchor="end") for v in (12, 14, 16))
           + f"<path class='draw' pathLength='100' stroke-dasharray='100' d='M{S(f'CONCATENATEX ( __f, {chr(34)}{chr(34)} & KR.Svg.Num ( {_rx} ) & " " & KR.Svg.Num ( {_ry} ), "L", Trimestre[Rang], ASC )')}' style='fill:none;stroke:{role('blue')}' stroke-width='1.8' stroke-linejoin='round'/>"
           + each("__f", f"<circle cx='{N(_rx)}' cy='{N(_ry)}' r='{S('IF ( Trimestre[Année] = __y, 3.6, 2.2 )')}' style='fill:{S('IF ( Trimestre[Année] = __y, "var(--blue)", "var(--surface)" )')};stroke:{role('blue')}' stroke-width='1.3'/>")
           + each("FILTER ( __f, MOD ( Trimestre[Rang], 4 ) = 1 )", words(N(f"{_rx} + IF ( Trimestre[Année] = {chr(34)}2026{chr(34)}, 11, 32 )"), 160, T("Trimestre[Année]"), "small", S('IF ( Trimestre[Année] = __y, "var(--ink)", "var(--muted)" )'), anchor="middle"))
           + each("TOPN ( 1, __f, Trimestre[Rang], DESC )", words(N(f"{_rx} + 8"), N(f"{_ry} + 4"), T(one(_rate)), "small", "blue-ink", True)),
           'VAR __y = SELECTEDVALUE ( Choix[Exercice choisi], "2025" ) VAR __f = FILTER ( ALL ( Trimestre ), Trimestre[Rang] > 4 )')
CARDS = {"Card titre marge": TITLE, "Card axe": GROUND, "Card éclaté": HERO_SVG, "Card détail": DETAIL_SVG, "Card taux": RATE}
DESIGNATIONS = {1: "Bénéfice net", 2: "Impôts", 3: "Banque et change, nets", 4: "Amortissements", 5: "Autres charges nettes", 6: "Salaires", 7: "Achats"}
PIECES_TABLE = ([("Pièce", "int64"), ("Ordre", "int64"), ("Désignation", "string"), ("Sujet", "string")], [(k, 8 - k, DESIGNATIONS[k], SUJETS[k]) for k in SUJETS])
