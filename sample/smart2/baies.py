"""Planche 2, Ventes : six baies de serveurs, une par année. Chaque tiroir est un trimestre, sa hauteur suit ses ventes : 1 U vaut dix millions de dinars."""
from system import N, S, T, after, each, role, svg, when, words
from trait import AX, AY, FLANC, NB, UP, WX, WY, caps, one, plate, signed, slab

Q = chr(34)
X0, PITCH, BASE = 118, 160, 640  # arête avant de la première baie, pas, pied de l'arête
RW, RD, RH = 118, 52, 454  # façade, profondeur et hauteur d'une baie, en unités ; une unité vaut un million
HERO, PANEL = (28, 144, 1032, 516), (1060, 92, 336, 584)
TILES = (X0 + 35 - PITCH / 2, 658, 6 * PITCH, 30)
_x = f"( {X0} + {PITCH} * [@a] )"

# La baie vide, au trait -------------------------------------------------------
rack = (f"<path d='M0 0l{-WX * RD:.1f} {-WY * RD:.1f}v-{UP * RH:.1f}l{WX * RD:.1f} {WY * RD:.1f}z' fill='url(#tole)'/>"
        + f"<path d='M0 -{UP * RH:.1f}l{-WX * RD:.1f} {-WY * RD:.1f}l{AX * RW:.1f} {AY * RW:.1f}l{WX * RD:.1f} {WY * RD:.1f}z' style='fill:{role('m1')}'/>"
        + "".join(f"<path d='M-5 {-60 - 40 * k}l-17 -5.4v-18l17 5.4z' style='fill:{role('m4')}' opacity='.45' stroke='none'/>" for k in range(10))
        + f"<g transform='{FLANC}'><rect y='-{RH}' width='{RW}' height='{RH}' style='fill:{role('m3')}'/><rect x='7' y='-{RH - 6}' width='{RW - 14}' height='{RH - 6}' style='fill:{role('graph')}'/><rect x='7' y='-450' width='{RW - 14}' height='450' fill='url(#vide)' stroke='none'/><rect x='0' y='-{RH}' width='{RW}' height='6' style='fill:{role('m2')}'/></g>"
        + f"<path d='M4 0v7h9v-8.5zM84 -11.5v7h9v-8.5z' style='fill:{role('graph')}'/>")
RAIL = f"<pattern id='vide' width='104' height='10' patternUnits='userSpaceOnUse' x='7'><path d='M0 9.5H104' style='stroke:{role('m5')}' stroke-width='.6'/><circle cx='3.5' cy='5' r='1.2' style='fill:{role('m4')}'/><circle cx='100.5' cy='5' r='1.2' style='fill:{role('m4')}'/></pattern><linearGradient id='tole' x1='0' x2='1' y1='0' y2='0'><stop offset='0' style='stop-color:{role('m4')}'/><stop offset='1' style='stop-color:{role('m2')}'/></linearGradient>"
_level = lambda v: BASE - UP * v
GROUND = svg(HERO[2], HERO[3], f"<defs>{RAIL}<g id='b' class='e'>{rack}</g></defs><g transform='translate({-HERO[0]} {-HERO[1]})'>"
             + "".join(f"<path d='M72 {_level(v):.1f}H1040' style='stroke:{role('subtle')}' stroke-dasharray='1 4'/>" + words(66, f"{_level(v) + 4:.1f}", v, "small", "muted", anchor="end") for v in (0, 100, 200, 300, 400))
             + caps(36, 182, "MILLIONS")
             + "".join(f"<ellipse cx='{X0 + PITCH * k + 42}' cy='{BASE + 2}' rx='84' ry='9' style='fill:{role('graph')}' opacity='.1'/><use href='#b' x='{X0 + PITCH * k}' y='{BASE}'/>" for k in range(6)) + "</g>")

# Les tiroirs --------------------------------------------------------------------
PAS = 'VAR __y = SELECTEDVALUE ( Trimestre[Année], "" ) VAR __c = IF ( __y = "", "2025", __y ) VAR __avant = SWITCH ( __c, "2026", "2025", "2025", "2024", "2024", "2023", "2023", "2022", "2022", "2021", "2020" ) '
ROWS = PAS + ('VAR __q = ADDCOLUMNS ( ALL ( Trimestre ), "@a", INT ( ( Trimestre[Rang] - 1 ) / 4 ), "@t", 1 + MOD ( Trimestre[Rang] - 1, 4 ), "@v", Trimestre[Revenus] / 1000 ) '
              'VAR __d = ADDCOLUMNS ( __q, "@b", VAR __n = Trimestre[Rang] VAR __an = [@a] RETURN COALESCE ( SUMX ( FILTER ( __q, [@a] = __an && Trimestre[Rang] < __n ), [@v] ), 0 ), "@o", IF ( Trimestre[Année] = __y, 100 - 20 * [@t], 0 ) ) ')
_ink = 'IF ( [@t] < 3, "q-ink", "white" )'
_wx, _wy = f"{WX} * [@o]", f"{WY} * [@o]"
_h = f"{UP} * [@v]"
DRAWER = (f"<g transform='translate({N(f'{_x} + {AX * 7:.2f} + {_wx}')} {N(f'{BASE} + {AY * 7:.2f} - {UP} * [@b] + {_wy}')})'><g class='{S('IF ( __y = ' + Q + Q + ', ' + Q + 'rise' + Q + ', IF ( [@o] > 0, ' + Q + 'out' + Q + ', ' + Q + Q + ' ) )')}' style='--x:{N('0 - ' + _wx)}px;--y:{N('0 - ' + _wy)}px;{after('IF ( __y = ' + Q + Q + ', 0.07 * [@a] + 0.14 * [@t], 0.1 * ( 4 - [@t] ) )')}'>"
          + when("[@o] > 0", f"<path d='M0 0l{N('0 - ' + _wx)} {N('0 - ' + _wy)}v{N('0 - ' + _h)}l{N(_wx)} {N(_wy)}z' style='fill:{role('m3')}'/><path d='M0 {N('0 - ' + _h)}l{N('0 - ' + _wx)} {N('0 - ' + _wy)}l{AX * 104:.1f} {AY * 104:.1f}l{N(_wx)} {N(_wy)}z' style='fill:{role('m1')}'/>")
          + f"<g transform='{FLANC}'><rect y='{N('0 - [@v]')}' width='104' height='{N('[@v]')}' style='fill:var(--q{S('[@t]')})'/><rect y='{N('0 - [@v]')}' width='104' height='{N('[@v]')}' fill='url(#u)' stroke='none'/>"
          + f"<text x='9' y='{N('13 - [@v]')}' class='b' style='fill:var(--{S(_ink)});font-size:10px'>T{S('[@t]')}</text><text x='9' y='{N('31 - [@v]')}' class='b' style='fill:var(--{S(_ink)});font-size:17px'>{T(one('[@v]'))}</text>"
          + f"<circle cx='95' cy='{N('9 - [@v]')}' r='2.2' class='led' style='fill:{role('lime')};{after('0 - 0.37 * Trimestre[Rang]')}'/></g></g></g>")
MARKS = [(11, "A", "HONOR"), (12, "B", "SAMSUNG et ARISTON"), (13, "C", "dépôt agrandi une première fois"), (19, "D", "surface du dépôt doublée, 4 000 m²")]
_pin = lambda rank, letter: each(f"FILTER ( __d, Trimestre[Rang] = {rank} )", f"<g{S('IF ( __y = ' + Q + Q + ' || Trimestre[Année] = __y, ' + Q + Q + ', ' + Q + " opacity='.3'" + Q + ' )')}><g class='pop' style='animation-delay:1.2s'><circle cx='{N(f'{_x} + 99 + {_wx}')}' cy='{N(f'{BASE} - 13 - {UP} * ( [@b] + [@v] / 2 ) + {_wy}')}' r='9' style='fill:{role('red-ink')};stroke:{role('paper')}' stroke-width='1.6'/></g>" + f"<text x='{N(f'{_x} + 99 + {_wx}')}' y='{N(f'{BASE} - 9 - {UP} * ( [@b] + [@v] / 2 ) + {_wy}')}' text-anchor='middle' class='c' style='fill:{role('paper')};letter-spacing:0'>{letter}</text></g>")
TOTAL = each("FILTER ( __d, [@t] = 1 )", f"<g{S('IF ( __y = ' + Q + Q + ' || Trimestre[Année] = __y, ' + Q + Q + ', ' + Q + " opacity='.45'" + Q + ' )')}>" + words(N(f"{_x} + 35"), 163, T("VAR __an = [@a] RETURN " + one("SUMX ( FILTER ( __q, [@a] = __an ), [@v] )")), "num", "ink", anchor="middle") + "</g>")
SLOT = f"<pattern id='u' width='104' height='10' patternUnits='userSpaceOnUse'><path d='M0 .4H104' style='stroke:{role('edge')}' stroke-width='.7' opacity='.55'/><path d='M58 3.4H88M58 6.6H88' style='stroke:{role('graph')}' stroke-width='1.1' opacity='.4'/><path d='M2.5 3V7M101.5 3V7' style='stroke:{role('white')}' stroke-width='1.2' opacity='.7'/></pattern>"
VEIL = each(f"FILTER ( __d, [@t] = 1 && __y <> {Q}{Q} && Trimestre[Année] <> __y )", f"<path class='fade' d='M{N(_x)} {BASE + 8}l{-WX * RD:.1f} {-WY * RD:.1f}v{-UP * RH - 8:.1f}l{AX * RW:.1f} {AY * RW:.1f}l{WX * RD:.1f} {WY * RD:.1f}v{UP * RH + 8:.1f}z' style='fill:{role("paper")}' opacity='.66'/>")
SALES = svg(HERO[2], HERO[3], f"<defs>{SLOT}</defs><g transform='translate({-HERO[0]} {-HERO[1]})'>{TOTAL}<g class='e'>{each('__d', DRAWER, 'Trimestre[Rang]')}</g>{VEIL}{''.join(_pin(r, c) for r, c, _ in MARKS)}"
            + words(N(f"{X0} + 5 * {PITCH} + 49"), 320, "T3 et T4", "small", "white", anchor="middle") + words(N(f"{X0} + 5 * {PITCH} + 49"), 336, "non publiés", "small", "white", anchor="middle") + "</g>", ROWS)

# Le titre et l'année choisie ------------------------------------------------------
SUMS = PAS + ('VAR __t = SUMX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __c ), Trimestre[Revenus] ) / 1000 VAR __p = IF ( __c = "2021", CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = "2020" ), SUMX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __c ), Trimestre[Revenus avant] ) ) / 1000 '
              'VAR __g = DIVIDE ( __t, __p ) - 1 VAR __un = SUMX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = "2021" ), Trimestre[Revenus] ) / 1000 VAR __top = MAXX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __c ), Trimestre[Revenus] ) VAR __tr = MAXX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __c && Trimestre[Revenus] = __top ), 1 + MOD ( Trimestre[Rang] - 1, 4 ) ) ')
_pct = f'{one("ABS ( 100 * __g )")} & "{NB}% de " & IF ( __g < 0, "moins", "plus" )'
TITLE_AT = (36, 88, 1010, 62)
TITLE = svg(TITLE_AT[2], TITLE_AT[3], f"<g class='up'>{words(0, 30, T(f'IF ( __y = {Q}{Q}, {Q}De 2021 à 2025, les ventes passent de {Q} & {one("__un")} & {Q} à {Q} & {one("__t")} & {Q} millions de dinars.{Q}, {one("__t")} & {Q} millions de dinars {Q} & IF ( __c = {Q}2026{Q}, {Q}au premier semestre 2026.{Q}, {Q}de ventes en {Q} & __c & {Q}.{Q} ) )'), 'head')}</g>"
            + f"<g class='up' style='animation-delay:.1s'>{words(1, 53, T(f'IF ( __y = {Q}{Q}, {Q}Soit {Q} & {one("100 * ( __t / __un - 1 )")} & {Q}{NB}% de plus en quatre ans. Chaque baie est une année, chaque tiroir un trimestre.{Q}, {_pct} & IF ( __c = {Q}2026{Q}, {Q} qu{chr(39)}un an plus tôt{Q}, {Q} qu{chr(39)}en {Q} & __avant ) & {Q}. Le plus gros trimestre est le T{Q} & __tr & {Q}, avec {Q} & {one("__top / 1000")} & {Q} millions.{Q} )'), 'lead', 'muted')}</g>", SUMS)
PW, PH = PANEL[2:]
_r = "( 1 + MOD ( Trimestre[Rang] - 1, 4 ) )"
_py = f"( 222 + 82 * {_r} )"
YEAR = svg(PW, PH, plate(0, 0, PW, PH) + caps(20, 28, T(f'IF ( __c = {Q}2026{Q}, {Q}PREMIER SEMESTRE 2026{Q}, {Q}ANNÉE {Q} & __c )'), "blue-ink")
           + f"<g class='up'>{words(16, 84, T(one('__t')), 'hero')}</g>" + words(20, 108, "millions de dinars de ventes", "small", "muted")
           + words(20, 142, T(_pct), "title", S(f'IF ( __g < 0, {Q}var(--red-ink){Q}, {Q}var(--lime-ink){Q} )')) + words(20, 160, T(f'IF ( __c = {Q}2026{Q}, {Q}que le premier semestre 2025, {Q}, {Q}qu{chr(39)}en {Q} & __avant & {Q}, {Q} ) & {one("__p")} & {Q} millions{Q}'), "small", "muted")
           + f"<path d='M20 182.5H{PW - 20}' style='stroke:{role('line')}'/>" + words(20, 206, "Trimestre par trimestre, sur un an", "title")
           + words(20, 226, "Le trait pointillé marque le même trimestre un an avant.", "small", "muted")
           + each("FILTER ( ALL ( Trimestre ), Trimestre[Année] = __c )", f"<g transform='translate(54 {N(_py)})'><g class='wide' style='{after(f'0.1 * {_r}')}'>{slab('1.35 * Trimestre[Revenus] / 1000', 18, 30, f'var(--q{{{{s: {_r}}}}})')}</g>"
                  + when("NOT ISBLANK ( Trimestre[Revenus avant] )", f"<path d='M{N(f'{WX * 18:.1f} + {AX} * 1.35 * Trimestre[Revenus avant] / 1000')} {N(f'9 + {AY} * 1.35 * Trimestre[Revenus avant] / 1000')}v-42' style='stroke:{role('red-ink')}' stroke-width='1.6' stroke-dasharray='3 2.4'/>") + "</g>"
                  + words(20, N(f"{_py} - 8"), T(f'{Q}T{Q} & {_r}'), "title") + words(PW - 20, N(f"{_py} - 18"), T(one("Trimestre[Revenus] / 1000")), "num", "ink", anchor="end")
                  + words(PW - 20, N(f"{_py}"), T(f'IF ( ISBLANK ( Trimestre[Revenus avant] ), {Q}2020 non détaillé{Q}, {signed("Trimestre[Revenus] / Trimestre[Revenus avant] - 1")} )'), "small", S(f'IF ( ISBLANK ( Trimestre[Revenus avant] ), {Q}var(--muted){Q}, IF ( Trimestre[Revenus] < Trimestre[Revenus avant], {Q}var(--red-ink){Q}, {Q}var(--lime-ink){Q} ) )'), True, "end")
                  + words(20, N(f"{_py} + 22"), T("Trimestre[Fait]"), "small", "red-ink", True)), SUMS)
CREW_AT = (692, 692, 352, 172)
CREW = svg(CREW_AT[2], CREW_AT[3], plate(0, 0, CREW_AT[2], CREW_AT[3], "Ce que SMART cite dans ses avis")
           + "".join(f"<circle cx='24' cy='{56 + 29 * i}' r='9' style='fill:{role('red-ink')}'/>" + f"<text x='24' y='{60 + 29 * i}' text-anchor='middle' class='c' style='fill:{role('surface')};letter-spacing:0'>{c}</text>" + words(42, 60 + 29 * i, f"T{1 + (r - 1) % 4} {2021 + (r - 1) // 4}", "body", "ink", True) + words(110, 60 + 29 * i, t, "body") for i, (r, c, t) in enumerate(MARKS)))
TRAY = svg(TILES[2], TILES[3], f"<rect width='{TILES[2]}' height='{TILES[3]}' rx='3' style='fill:{role('chassis')}'/>")
CARDS = {"Card titre ventes": TITLE, "Card baies": GROUND, "Card tiroirs": SALES, "Card année": YEAR, "Card repères": CREW, "Card plateau baies": TRAY}


def page(b, col, m, left, put, start, choices, tight):
    p, n = start(1)
    put(p, "Card titre ventes", TITLE_AT, "La réponse : les ventes de l'année choisie ou des cinq années")
    put(p, "Card baies", HERO, "Six baies vides, une par année, et l'échelle en millions de dinars")
    put(p, "Card tiroirs", HERO, "Les ventes de 22 trimestres : un tiroir par trimestre, sa hauteur suit le montant")
    put(p, "Card plateau baies", TILES, "Plateau du choix de l'année")
    choices(p, "annee", TILES, "Trimestre", "Année", None, count=6, gap=8)
    put(p, "Card année", PANEL, "Les quatre trimestres de l'année, comparés à l'année précédente")
    n.table("trimestres", (36, 692, 640, 174), [(col("Trimestre", "Trimestre"), "Trimestre", 86, left), (m("Ventes"), "Milliers DT", 92), (m("Sur un an"), "Sur un an", 86, {"color": "Color croissance"}), (m("Marge brute"), "Marge brute", 100), (m("Effectif"), "Effectif", 74), (col("Trimestre", "Statut"), "Chiffre", 62, left), (col("Trimestre", "Document"), "Document", 132, left)], (col("Trimestre", "Trimestre"), "Descending"), "Ventes, croissance, marge et effectif par trimestre")
    tight(p, n)
    put(p, "Card repères", CREW_AT, "Quatre nouveautés citées par SMART, repérées sur les tiroirs")
    return p
