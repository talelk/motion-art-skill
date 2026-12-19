"""Page Ventes : la gondole. Une étagère par année, une travée par trimestre, un article pour 25 millions de dinars, le dernier coupé à la mesure."""
from papier import DIGITS, NB, Q, SCISSORS, cut, digits, fill, ground, late, leaves, one, paper, rect, sheet, signed, source, title, tray, zigzag
from system import N, S, T, after, each, role, svg, tone, when, words

HERO, SIDE, TABLE = (16, 88, 1060, 776), (1076, 88, 348, 516), (1096, 612, 304, 252)
X, Y, ROW, SIDE_POST, BAY, TILE, PER = 40, 216, 100, 84, 230, 31, 25  # le rayon dans la page ; PER : millions par article
RIGHT = X + SIDE_POST + 4 * BAY + 16
YEARS = range(2021, 2027)


def products():
    """Quatre motifs de deux articles sur deux, découpés en trois papiers : la forme, son ombre, son détail."""
    a = TILE
    put = lambda x, y, s, r=0: f"<g transform='translate({x * a + a / 2} {y * a + a / 2}) rotate({r})'>{s}</g>"
    disc = lambda r, c, e="": f"<circle r='{r}' {fill(c)} {e}/>"
    low = f"<circle r='13.5' cx='1.5' cy='1.8' {fill('shade')} opacity='.2'/>"
    orange = low + disc(13.5, "orange") + cut("M-9 10A13.500 13.500 0 0 0 10 -9A16 16 0 0 1 -9 10Z", "orange-strong") + cut("M0 -10Q2 -17 10 -15Q8 -8 0 -10Z", "leaf")
    half = low + disc(13.5, "orange") + disc(11.3, "paper") + "".join(f"<path d='M0 -1.500L-3.200 -9Q0 -11 3.200 -9Z' transform='rotate({k * 60})' {fill('pulp')}/>" for k in range(6))
    berry = cut("M1.500 15.500Q-13 6 -11 -5Q-7 -11 1.500 -7Q10 -11 13 -5Q15 6 1.500 15.500Z", "shade", "opacity='.2'") + cut("M0 14Q-14 5 -12 -6Q-8 -12 0 -8Q8 -12 12 -6Q14 5 0 14Z", "red") + cut("M0 14Q14 5 12 -6Q11 -8 9 -9Q10 3 0 14Z", "red-strong") + cut("M-9 -10L-3 -9L0 -15L3 -9L9 -10L4 -5L0 -2L-4 -5Z", "leaf") + "<path d='M-6 -1v2M0 1v2M6 -1v2M-3 5v2M3 5v2' style='stroke:var(--yellow);stroke-width:1.5'/>"
    melon = low + disc(13.5, "melon") + "<path d='M0 -13V13M-6 -11.500Q-10 0 -6 11.500M6 -11.500Q10 0 6 11.500' style='fill:none;stroke:var(--green);stroke-width:2.6'/>"
    slice_ = cut("M-13 -4A14 14 0 0 0 15 -4Z", "shade", "opacity='.2' transform='translate(1 2)'") + cut("M-14 -5A14 14 0 0 0 14 -5Z", "melon") + cut("M-11.500 -5A11.500 11.500 0 0 0 11.500 -5Z", "paper") + cut("M-10 -5A10 10 0 0 0 10 -5Z", "red") + "<path d='M-4 -2v2M0 1v2M4 -2v2' style='stroke:var(--ink);stroke-width:1.6'/>"
    tin = lambda c, d: cut("M-10 -11H13V15H-10Z", "shade", "opacity='.2'") + cut("M-12 -10H11V14H-12Z", c) + cut("M5 -10H11V14H5Z", d) + cut("M-5 -14H2V-10H-5Z", "ink") + cut("M-12 -3H11V8H-12Z", "paper") + cut("M-7 4Q-6 -2 1 -1Q0 5 -7 4Z", "leaf") + f"<circle cx='4.500' cy='3.500' r='2.600' {fill('green-strong')}/>"
    sets = [(orange, half, orange, orange), (berry, berry, berry, berry), (melon, melon, slice_, melon), (tin("yellow", "orange"), tin("yellow", "orange"), tin("green", "leaf"), tin("yellow", "orange"))]
    turn = [(0, 0, 8, -14), (-9, 10, 12, -6), (14, 70, -8, 40), (0, 0, 0, 0)]
    return "".join(f"<pattern id='p{i}' width='{2 * a}' height='{2 * a}' patternUnits='userSpaceOnUse'>" + "".join(put(k % 2, k // 2, s[k], turn[i - 1][k]) for k in range(4)) + "</pattern>" for i, s in enumerate(sets, 1))


SEASONS = [("T1", "au temps des oranges", "orange"), ("T2", "au temps des fraises", "red"), ("T3", "au temps des pastèques", "melon"), ("T4", "au temps de l'huile d'olive", "orange-strong")]
bay = lambda c: X + SIDE_POST + 10 + BAY * c


def furniture():
    """La gondole vide : caisson, dos, montants, planches, fronton. Rien ne bouge ici."""
    bottom = Y + 6 * ROW
    out = cut(f"M{X + 6} {bottom + 42}H{RIGHT + 10}L{RIGHT + 34} {bottom + 60}H{X - 14}Z", "shade", "opacity='.16'")
    out += sheet(rect(X, Y - 54, RIGHT - X, 6 * ROW + 94, 10), "white") + cut(rect(X + SIDE_POST, Y - 8, 4 * BAY + 6, 6 * ROW + 8, 2), "back") + f"<path d='{rect(X + SIDE_POST, Y - 8, 4 * BAY + 6, 6 * ROW + 8, 2)}' fill='url(#trous)'/>"
    for c in range(5):
        out += cut(f"M{X + SIDE_POST + BAY * c} {Y - 8}h6v{6 * ROW + 8}h-6Z", "shelf", "filter='url(#o1)'")
    out += "".join(cut(f"M{X + SIDE_POST} {Y + ROW * r - 4}h{4 * BAY + 6}v7h{-4 * BAY - 6}Z", "shade", "opacity='.10'") + sheet(f"M{X + SIDE_POST - 4} {Y + ROW * (r + 1) - 24}h{4 * BAY + 14}v20h{-4 * BAY - 14}Z", "white", False) for r in range(6))
    out += sheet(rect(X - 8, Y - 60, RIGHT - X + 16, 48, 8), "red") + cut(f"M{X - 8} {Y - 20}h{RIGHT - X + 16}v0a8 8 0 0 1 -8 8h{X - RIGHT}a8 8 0 0 1 -8 -8Z", "red-strong")
    out += words(X + 34, Y - 30, "Année", "body", "white", True, "middle")
    for c, (q, when_, _) in enumerate(SEASONS):
        out += words(bay(c), Y - 30, f"{q} <tspan class='small' style='font-weight:400'>{when_}</tspan>", "title", "white", True)
    out += sheet(rect(X + 6, Y, SIDE_POST - 12, 6 * ROW - 6, 8), "ink", False) + sheet(f"M{X - 4} {bottom + 6}H{RIGHT + 4}V{bottom + 40}H{X - 4}Z", "red") + cut(f"M{X - 4} {bottom + 30}H{RIGHT + 4}V{bottom + 40}H{X - 4}Z", "red-strong")
    return out + words(X + 18, bottom + 24, f"Un article vaut {PER} millions de dinars, le dernier est coupé à la mesure. Le fruit rappelle la saison, pas ce qui a été vendu.", "small", "white", True)


def wall():
    """Le mur : deux grandes découpes rondes derrière le rayon."""
    return cut("M0 300Q120 180 340 220T760 160T1130 200T1440 120V900H0Z", "sky-deep", "filter='url(#o)'") + cut("M700 900Q860 700 1120 640T1440 560V900Z", "sky", "filter='url(#o)'")


FOND = ground("sky", wall(), "red", furniture() + sheet(f"M{TABLE[0] - 12} {TABLE[1] - 8}h{TABLE[2] + 24}v{TABLE[3] + 2}{zigzag(0, 0, TABLE[2] + 24, 20, 7, True)}Z", "white")
              + source("Avis trimestriels du CMF, non audités. T4 2025 : année moins les trois premiers trimestres, donc calculé. En 2022, l'alcool au détail entre dans la TVA et réduit les ventes hors taxes."),
              "<pattern id='trous' width='14' height='14' patternUnits='userSpaceOnUse'><circle cx='7' cy='7' r='1.6' style='fill:var(--shade)' opacity='.1'/></pattern>")

# Les articles, l'année choisie en avant -------------------------------------------------
_w = f"( Trimestre[Revenus] / {1000 * PER} * {TILE / 2} )"  # deux articles l'un sur l'autre : la largeur vaut la vente
_x, _y = f"( {bay(0) - HERO[0]} + {BAY} * ( Trimestre[Casier] - 1 ) )", f"( {Y - HERO[1]} + {ROW} * INT ( ( Trimestre[Rang] - 1 ) / 4 ) )"
_on = '( __y = "" || Trimestre[Année] = __y )'
_g = "( DIVIDE ( Trimestre[Revenus], Trimestre[Revenus avant] ) - 1 )"
_cut = '( Trimestre[Année] = IF ( __y = "", "2025", __y ) )'
GROWTH = S(f'IF ( {_on} && __y <> "", "{role("white")}", IF ( {_g} < 0, "{role("red-strong")}", "{role("green-strong")}" ) )')
TAG = "M0 10L9 0H74V20H9Z"
GOODS = each("ALL ( Trimestre )", f"<g transform='translate({N(_x)} {N(_y)})'><g opacity='{S(f'IF ( {_on}, {Q}1{Q}, {Q}.26{Q} )')}'><g class='slide' style='{after('0.1 * INT ( ( Trimestre[Rang] - 1 ) / 4 ) + 0.08 * Trimestre[Casier]')}'>"
             f"<g transform='translate(0 13)'><rect width='{N(_w)}' height='62' fill='url(#p{S('Trimestre[Casier]')})'/></g></g></g>" + when(_cut, f"<use href='#cis' transform='translate({N(f'{_w} + 1')} 7) rotate(90)' class='fade' style='animation-delay:1.1s'/><path d='M0 10V76' transform='translate({N(f'{_w} + 1')} 0)' style='stroke:var(--ink);stroke-width:1.2;stroke-dasharray:3 3' opacity='.55'/>")
             + f"<g transform='translate(-4 77)'><path d='{TAG}' transform='translate(1.500 2.500)' {fill('shade')} opacity='.22'/><path d='{TAG}' style='fill:{tone(_on, 'yellow', 'white')}'/><circle cx='10' cy='10' r='2' {fill('white')}/>" + words(69, 14.6, T(one("Trimestre[Revenus] / 1000")), "small", "ink", True, "end")
             + when("NOT ISBLANK ( Trimestre[Revenus avant] )", words(82, 14.6, T(f'{signed(f"100 * {_g}")} & "{NB}%"'), "small", GROWTH, True)) + when('Trimestre[Statut] = "calculé"', words(BAY - 14, 14.6, "calculé", "cap", tone(f"__y = {Q}2025{Q}", "white", "muted"), anchor="end")) + "</g></g>")
_front = f"( {Y - HERO[1]} + {ROW} * ( __i - 2021 ) )"
_bl, _br = X + SIDE_POST - HERO[0], RIGHT - HERO[0]
RAYON = svg(HERO[2], HERO[3], f"""<defs>{products()}{SCISSORS}</defs>{title(X - HERO[0], 42, ['__l1'])}
{when('__y <> ""', f"<g transform='translate(0 {N(_front)})'><path d='M{_bl - 2} 100H{_br + 6}L{_br + 2} 112H{_bl + 4}Z' {fill('shade')} opacity='.2'/><path d='M{_bl - 8} 74H{_br + 8}V99H{_bl - 8}Z' {fill('shade')} opacity='.16' transform='translate(2 5)'/>{cut(f'M{_bl - 8} 74H{_br + 8}V99H{_bl - 8}Z', 'red')}</g>")}
{GOODS}{f"<g transform='translate({bay(3) - HERO[0]} {Y - HERO[1] + 5 * ROW + 14})'><path d='M0 0H190V56H0Z' style='fill:none;stroke:var(--stone);stroke-width:1.5;stroke-dasharray:5 4'/>" + words(95, 24, "T4 2026", "body", "muted", True, "middle") + words(95, 42, "pas encore publié", "small", "muted", anchor="middle") + "</g>"}""",
            'VAR __y = SELECTEDVALUE ( Trimestre[Année], "" ) VAR __i = MAXX ( FILTER ( ALL ( Trimestre ), Trimestre[Année] = __y ), 2021 + INT ( ( Trimestre[Rang] - 1 ) / 4 ) ) VAR __r = FILTER ( ALL ( Trimestre ), Trimestre[Année] = __y ) VAR __n = COUNTROWS ( __r ) VAR __up = COUNTROWS ( FILTER ( __r, Trimestre[Revenus] > Trimestre[Revenus avant] ) ) + 0 '
            'VAR __l1 = IF ( __y = "", "Chaque année, le rayon le plus plein est celui de l\'été", IF ( __y = "2021", "2021 : le T3 remplit déjà le mieux le rayon", IF ( __up = __n, "Les " & __n & " trimestres " & IF ( __y = "2026", "publiés ", "" ) & "de " & __y & " battent ceux de " & ( __i - 1 ), "En " & __y & ", " & __up & " trimestres sur " & __n & " battent ceux de " & ( __i - 1 ) ) ) )')

# Le sac : sa hauteur vaut les ventes de l'année --------------------------------------------
PX, FLOOR, WIDE, CX = .262, 480, 248, 24  # pixels par million, bas du sac
_h = f"( {PX} * __v )"
for_back = f"M4 8V-6{zigzag(0, 0, WIDE - 8, 17, -5)}V8Z"
BAG = (f"<g transform='translate({CX} {N(f'{FLOOR} - {_h}')})'><g class='up'>" + cut(for_back, "kraft-dark") + "<g>"
       + f"<g transform='translate(62 -2) rotate(-12)'>{paper('M-13 30V-44Q-13 -58 0 -58T13 -44V30Z', 'orange')}<path d='M-8 -38L8 -46M-8 -22L8 -30M-8 -6L8 -14' style='stroke:var(--pulp);stroke-width:4'/></g>"
       + f"<g transform='translate(112 6)'>{paper('M-6 20Q-34 -20 -20 -58Q-8 -40 -4 -12Q-8 -50 8 -72Q20 -44 6 -10Q16 -40 34 -48Q36 -14 10 20Z', 'leaf')}</g>"
       + f"<g transform='translate(172 -4)'><circle r='27' cx='3' cy='5' {fill('shade')} opacity='.2'/><circle r='27' {fill('orange')}/>{cut('M-18 20A27 27 0 0 0 20 -18A32 32 0 0 1 -18 20Z', 'orange-strong')}{cut('M0 -22Q4 -38 22 -34Q18 -18 0 -22Z', 'green')}</g>"
       + f"<g transform='translate(216 0)'>{paper('M-12 30V-14L-6 -26V-42H8V-26L14 -14V30Z', 'yellow')}{cut('M-6 -48H8V-38H-6Z', 'ink')}</g></g>"
       + paper(f"M0 6{zigzag(0, 0, WIDE, 18, -6)}V{{H}}H0Z".replace("{H}", N(_h)), "kraft", 5, 7, .12) + f"<path d='M{WIDE - 34} 4V{N(_h)}H{WIDE}V4Z' {fill('kraft-deep')} opacity='.55'/><path d='M0 {N(f'{_h} - 16')}H{WIDE}' style='stroke:var(--kraft-deep);stroke-width:1.5'/>"
       + "</g></g>")
SAC = svg(SIDE[2], SIDE[3], f"""<defs>{DIGITS}{SCISSORS}</defs><path d='M8 {FLOOR}H296L336 {FLOOR + 14}H30Z' {fill('shade')} opacity='.15'/>{BAG}
{when('__p > 0', f"<path class='fade' d='M{CX - 10} {FLOOR}V{N(f'{FLOOR} - {PX} * __p')}H{CX + WIDE + 12}V{FLOOR}' style='fill:none;stroke:var(--ink);stroke-width:1.6;stroke-dasharray:6 5;animation-delay:.9s'/>" + words(CX + WIDE + 18, N(f'{FLOOR} - {PX} * __p + 4'), T('__q'), 'small', 'ink', True))}
{words(CX + 20, FLOOR - 176, T('__t1'), "title", "ink", True)}{digits('__v', CX + 18, FLOOR - 156, 58)}{words(CX + 20, FLOOR - 66, "millions de dinars", "lead", "ink")}{words(CX + 20, FLOOR - 42, T('__t2'), "small", "ink", True)}
{when('__p > 0', f"<g transform='translate({CX + WIDE + 8} {FLOOR - 66}) rotate(9)'><g class='stamp' style='animation-delay:.8s'><circle r='41' cx='3' cy='5' {fill('shade')} opacity='.2'/><circle r='41' style='fill:{tone('__g < 0', 'ink', 'red')}'/><circle r='36' style='fill:none;stroke:var(--white);stroke-width:1.2;stroke-dasharray:3 3'/>{words(0, 3, T(signed('100 * __g') + f' & {Q}{NB}%{Q}'), 'lead', 'white', True, 'middle')}{words(0, 20, 'sur un an', 'cap', 'white', anchor='middle')}</g></g>")}
{words(CX - 10, FLOOR + 32, "Hauteur du sac : les ventes. Pointillé : un an plus tôt.", "small", "ink")}""",
          'VAR __c = SELECTEDVALUE ( Trimestre[Année], "" ) VAR __y = IF ( __c = "", "2025", __c ) VAR __r = FILTER ( ALL ( Trimestre ), Trimestre[Année] = __y ) VAR __k = SUMX ( __r, Trimestre[Revenus] ) VAR __a = SUMX ( __r, Trimestre[Achats vendus] ) VAR __v = __k / 1000 '
          'VAR __p = IF ( __y = "2021", CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = "2020" ), SUMX ( __r, Trimestre[Revenus avant] ) ) / 1000 VAR __g = __v / __p - 1 VAR __q = MAXX ( __r, 2020 + INT ( ( Trimestre[Rang] - 1 ) / 4 ) ) & "" '
          f'VAR __t1 = IF ( __y = "2026", "Neuf mois 2026", IF ( __c = "", "2025, dernière année pleine", "Année " & __y ) ) VAR __t2 = "marge : " & {one("100 - 100 * __a / __k")} & "{NB}% des ventes"')
CARDS = {"Fond ventes": FOND, "Vie feuilles": leaves(), "Card rayon": RAYON, "Card sac": SAC}
__all__ = ["late", "role", "tray"]
