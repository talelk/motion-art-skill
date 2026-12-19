"""Page Dettes : la balance du marché. Une pièce vaut 10 millions de dinars, la dernière est coupée à la mesure. Des délais plus courts font passer des cagettes du côté des banques."""
from papier import DIGITS, NB, SCISSORS, cut, digits, fill, ground, num, one, paper, rect, sheet, signed, source, title, tray, zigzag
from system import N, T, after, each, role, svg, when, words

HERO, YEARS_AT = (24, 88, 960, 780), (328, 752, 352, 44)
TERMS, DAYS_AT, TABLE = (984, 92, 456, 520), (1008, 180, 392, 44), (990, 640, 436, 218)
HY, CX, SPAN, PLATE = HERO[1], 480, 250, 440  # centre, bras et hauteur des plateaux à l'équilibre, dans l'image
IW, IH, ROW = 50, 37, 7  # une pièce, et le nombre de pièces par rang
BASE = 620  # bas de la balance dans l'image


def wood(x, y, w, h, c="kraft"):
    return sheet(f"M{x} {y}h{w}v{h}h{-w}Z", c) + "".join(f"<path d='M{x + 8} {y + k}h{w - 16}' style='stroke:var(--kraft-dark);stroke-width:1' opacity='.35'/>" for k in range(9, h, 12))


def stall():
    """L'étal : une planche de bois, un tapis de papier, le socle de la balance. Le fléau et les plateaux viennent dans l'autre image."""
    x, y = HERO[0] + CX, HY + BASE
    out = wood(0, y - 4, 1440, 34) + wood(0, y + 34, 1440, 104, "kraft-deep")
    out += sheet(f"M{x - 250} {y}L{x - 214} {y - 108}Q{x - 206} {y - 128} {x - 184} {y - 128}H{x + 184}Q{x + 206} {y - 128} {x + 214} {y - 108}L{x + 250} {y}Z", "red") + cut(f"M{x - 250} {y}L{x - 244} {y - 18}H{x + 244}L{x + 250} {y}Z", "red-strong") + f"<path d='M{x - 232} {y - 34}L{x - 204} {y - 104}Q{x - 198} {y - 118} {x - 180} {y - 118}H{x - 40}' style='fill:none;stroke:var(--white);stroke-width:4;stroke-linecap:round' opacity='.4'/>"
    return out + sheet(rect(YEARS_AT[0] - 12, YEARS_AT[1] - 34, YEARS_AT[2] + 24, YEARS_AT[3] + 44, 8), "white", False) + words(x, YEARS_AT[1] - 12, "Au 31 décembre", "body", "ink", True, "middle") + tray(*YEARS_AT)


FOND = ground("sage", cut("M0 470Q220 330 520 420T1060 360T1440 330V900H0Z", "sage-deep", "filter='url(#o)'"), "green-strong",
              stall() + sheet(f"M{TABLE[0] - 4} {TABLE[1] - 10}h{TABLE[2] + 8}v{TABLE[3] + 8}{zigzag(0, 0, TABLE[2] + 8, 26, 7, True)}Z", "white")
              + source("Bilans individuels 2022 à 2025, avis du T3 2026. Banques : emprunts à plus d'un an et concours bancaires. Fournisseurs : effets à payer et immobilisations compris."))

PIECES = (f"<g id='cag'><circle cx='10' cy='9' r='7.500' {fill('red')}/><circle cx='25' cy='8' r='8' {fill('orange')}/><circle cx='40' cy='9' r='7.500' {fill('yellow')}/><path d='M16 4Q18 -2 25 0Q22 6 16 4ZM32 5Q33 -1 40 1Q38 7 32 5Z' {fill('leaf')}/>{cut('M1 11H49V36H1Z', 'kraft')}{cut('M1 11H6V36H1ZM44 11H49V36H44Z', 'kraft-deep')}<path d='M6 18.500H44M6 27.500H44' style='stroke:var(--kraft-dark);stroke-width:2'/></g>"
          f"<g id='sac'><path d='M5 36Q0 36 1 29Q3 16 15 11L12 2H38L35 11Q47 16 49 29Q50 36 45 36Z' {fill('blue')}/><path d='M35 11Q47 16 49 29Q50 36 45 36H36Q44 24 33 11Z' {fill('blue-strong')}/><path d='M14 11H36' style='stroke:var(--ink);stroke-width:3'/><circle cx='24' cy='24' r='7.500' {fill('yellow')}/><circle cx='24' cy='24' r='4.500' style='fill:none;stroke:var(--orange-strong);stroke-width:1.500'/></g>")


def load(s, piece, value, gone):
    """Les pièces d'un plateau, rangées par sept. gone : dernières pièces qui partent, en pointillé."""
    n = f"( {value} / 10 )"
    at = f"translate({N(f'{-IW * ROW // 2} + {IW} * MOD ( [Value], {ROW} )')} {N(f'-{IH} - {IH} * INT ( [Value] / {ROW} )')})"
    share = f"MIN ( 1, {n} - [Value] )"
    one_piece = f"<g transform='{at}'><g class='drop' style='{after('0.3 + 0.025 * [Value]')}'><svg width='{N(f'{IW} * {share}')}' height='{IH}' overflow='hidden'><use href='#{piece}'/></svg></g></g>"
    return each(f"GENERATESERIES ( 0, INT ( {n} - 0.001 ), 1 )", one_piece) + gone


def slot(index, share, stroke):
    return f"<rect x='{N(f'{-IW * ROW // 2} + {IW} * MOD ( {index}, {ROW} ) + 1')}' y='{N(f'-{IH} - {IH} * INT ( {index} / {ROW} )')}' width='{N(f'{IW - 2} * {share}')}' height='{IH - 2}' style='fill:var(--white);fill-opacity:.72;stroke:{role(stroke)};stroke-width:2;stroke-dasharray:5 3'/>"


# Les cagettes que des délais plus courts retirent, et les sacs qu'il faut emprunter à la place : mêmes millions, des deux côtés
LEAVES = when("__on", "<g class='fade' style='animation-delay:1.4s'>" + each("GENERATESERIES ( INT ( ( __f - __cash ) / 10 ), INT ( __f / 10 - 0.001 ), 1 )", f"<g transform='translate({N(f'{IW} * MAX ( 0, ( __f - __cash ) / 10 - [Value] )')} 0)'>" + slot("[Value]", "( MIN ( 1, __f / 10 - [Value] ) - MAX ( 0, ( __f - __cash ) / 10 - [Value] ) )", "red") + "</g>") + "</g>")
COMES = when("__on", "<g class='fade' style='animation-delay:1.9s'>" + each("GENERATESERIES ( INT ( __b / 10 ), INT ( ( __b + __cash ) / 10 - 0.001 ), 1 )", f"<g transform='translate({N(f'{IW} * MAX ( 0, __b / 10 - [Value] )')} 0)'>" + slot("[Value]", "( MIN ( 1, ( __b + __cash ) / 10 - [Value] ) - MAX ( 0, __b / 10 - [Value] ) )", "blue-strong") + "</g>") + "</g>")


def pan(s, piece, value, extra):
    """Un plateau sur sa tige. Il part de l'équilibre et descend selon la part de la dette."""
    y = f"( {PLATE} {'+' if s > 0 else '-'} __k )"
    move = f"<animateTransform attributeName='transform' type='translate' from='{CX + s * SPAN} {PLATE}' to='{CX + s * SPAN} {N(y)}' begin='.9s' dur='1.1s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/>"
    plate = paper("M-196 0H196L182 16Q176 24 160 24H-160Q-176 24 -182 16Z", "white", 4, 6, .14) + cut("M-190 7H190L182 16Q176 24 160 24H-160Q-176 24 -182 16Z", "back") + cut("M-9 24H9V90H-9Z", "ink")
    plate += f"<circle cy='84' r='13' {fill('ink')}/><circle cy='84' r='6' {fill('yellow')}/>"
    return f"<g transform='translate({CX + s * SPAN} {N(y)})'>{move}{plate}{load(s, piece, value, extra)}</g>"


_turn = lambda k: f"transform='rotate({N(k)} {CX} {PLATE + 84})'><animateTransform attributeName='transform' type='rotate' from='0 {CX} {PLATE + 84}' to='{N(k)} {CX} {PLATE + 84}' begin='.9s' dur='1.1s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/"
BEAM = paper(f"M{CX - SPAN - 24} {PLATE + 76}L{CX} {PLATE + 66}L{CX + SPAN + 24} {PLATE + 76}V{PLATE + 92}L{CX} {PLATE + 102}L{CX - SPAN - 24} {PLATE + 92}Z", "red-strong", 3, 5, .14)
DIAL = (f"<g transform='translate({CX} {PLATE + 10})'><circle r='62' cx='4' cy='6' {fill('shade')} opacity='.16'/><circle r='62' {fill('red')}/><circle r='52' {fill('paper')}/>" + "".join(f"<path d='M0 -{46 if a % 30 else 48}V-{41 if a % 30 else 37}' transform='rotate({a})' style='stroke:var(--ink);stroke-width:{1 if a % 30 else 2.2}'/>" for a in range(-90, 91, 10))
        + f"<g transform='rotate({N('1.6 * __k')})'><animateTransform attributeName='transform' type='rotate' from='0' to='{N('1.6 * __k')}' begin='.9s' dur='1.1s' calcMode='spline' keyTimes='0;1' keySplines='.3 0 .2 1' fill='freeze'/><path d='M-4 10L0 -42L4 10Z' {fill('red')}/></g><circle r='7' {fill('ink')}/></g>")
SIDE = lambda x, name, v, v0, anchor: (digits(v, x, BASE + 46, 46, "ink", anchor=anchor, top=3) + words(x, BASE + 112, T(f'"{name}"'), "title", "ink", True, anchor)
                                      + words(x, BASE + 130, T(f'"millions de dinars" & IF ( __y = "2022", "", ", " & {signed(f"{v} - {v0}")} & " depuis fin 2022" )'), "small", "ink", True, anchor))
_of = lambda y, c: f"ROUND ( SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = {y} ), Dette[{c}] ) / 1000, 1 )"
CASH = "ROUND ( [Jours de délai perdus] * [Achats par jour] / 1000, 1 )"
BALANCE = svg(HERO[2], HERO[3], f"""<defs>{DIGITS}{PIECES}</defs>{title(16, 42, ['__l1', '__l2'])}{words(16, 112, T('IF ( __on, "En pointillé : " & __j & " jours de délai en moins, " & ' + one('__cash') + ' & " millions passent des fournisseurs aux banques", "Le calcul des délais porte sur 2025 : choisir 2025 pour le voir sur la balance" )'), "small", "ink", True)}
<path d='M{CX - 26} {PLATE + 60}H{CX + 26}L{CX + 40} {BASE - 126}H{CX - 40}Z' {fill('ink')}/><g {_turn('__a')}>{BEAM}</g>{pan(-1, 'sac', '__b', COMES)}{pan(1, 'cag', '__f', LEAVES)}{DIAL}
{SIDE(16, "Banques", "__b", "__b0", "start")}{SIDE(944, "Fournisseurs", "__f", "__f0", "end")}""",
              'VAR __y = SELECTEDVALUE ( Dette[Fin], "2025" ) ' + " ".join(f"VAR __{k} = {_of(y, c)}" for k, y, c in (("b", "__y", "Banques"), ("f", "__y", "Fournisseurs"), ("b0", '"2022"', "Banques"), ("f0", '"2022"', "Fournisseurs")))
              + f' VAR __j = [Jours de délai perdus] VAR __cash = {CASH} VAR __on = __y = "2025" VAR __k = 80 * DIVIDE ( __f - __b, __f + __b ) VAR __a = __k / {SPAN} * 57.3 '
              f'VAR __l1 = "Fin " & __y & ", MG doit " & {one("MAX ( __f, __b ) / MIN ( __f, __b )")} & " fois plus" VAR __l2 = IF ( __f > __b, "à ses fournisseurs qu\'à ses banques", "à ses banques qu\'à ses fournisseurs" )')

# Le levier : moins de jours, et ce que cela coupe dans le bénéfice -----------------------------
PXM, BX, BY = 48, 24, 366
DELAIS = svg(TERMS[2], TERMS[3], f"""<defs>{DIGITS}{SCISSORS}<pattern id='h' width='8' height='8' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><rect width='8' height='8' {fill('red')}/><rect width='3' height='8' {fill('red-strong')}/></pattern></defs>
{paper(rect(2, 2, 444, 506, 6), 'paper', 4, 6, .12)}{words(24, 38, "Et si les fournisseurs attendaient moins ?", "title")}{words(24, 60, "Hypothèse sur l'année 2025, en jours de délai perdus", "small", "muted")}{paper(rect(DAYS_AT[0] - TERMS[0], DAYS_AT[1] - TERMS[1], DAYS_AT[2], DAYS_AT[3], 10), 'ink', 2, 3, .14)}
{digits('__cash', 24, 154, 50, 'red-strong', top=2)}{words(24, 226, "millions de dinars", "body", "ink", True)}{words(24, 243, "à trouver, une fois", "small", "muted")}{digits('__cout', 216, 154, 50, 'red-strong', top=1, delay=.4)}{words(216, 226, "millions de dinars", "body", "ink", True)}{words(216, 243, "de charges financières par an", "small", "muted")}
<path d='M24 264H416' style='stroke:var(--line)'/>{words(24, 292, T('IF ( __cout > __net, "Le bénéfice de 2025 n\'y suffirait pas", "Coupé dans le bénéfice : " & ' + num('100 * __cout / __net') + f' & "{NB}%")'), "title")}{words(24, 312, T('"Bénéfice net 2025 : " & ' + one('__net') + f' & "{NB}millions. Hors économie d\'impôt."'), "small", "muted")}
<rect x='{BX + 3}' y='{BY - 31}' width='{N(f'{PXM} * __net')}' height='46' {fill('shade')} opacity='.16'/><rect x='{BX}' y='{BY - 36}' width='{N(f'{PXM} * __net')}' height='46' {fill('green')}/><g class='unroll' style='animation-delay:.7s'><rect x='{BX}' y='{BY - 36}' width='{N(f'{PXM} * __cout')}' height='46' fill='url(#h)'/></g><rect x='{BX + 1}' y='{BY - 35}' width='{N(f'{PXM} * __net - 2')}' height='44' style='fill:none;stroke:var(--green-strong);stroke-width:2.5'/><path d='M0 {BY - 44}V{BY + 18}' transform='translate({N(f'{BX} + {PXM} * __cout')} 0)' style='stroke:var(--ink);stroke-width:1.500;stroke-dasharray:4 3'/><use href='#cis' transform='translate({N(f'{BX} + {PXM} * __cout')} {BY + 18}) rotate(-90)' class='fade' style='animation-delay:1.4s'/>
{words(24, 416, "En jours d'achats, fin 2025", "body", "ink", True)}""" + "".join(words(24, 440 + 20 * i, t, "small") + f"<rect class='wide' x='186' y='{430 + 20 * i}' width='{1.1 * d:.0f}' height='12' {fill(c)}/>" + words(192 + 1.1 * d, 440 + 20 * i, d, "small", "ink", True) for i, (t, d, c) in enumerate((("Stock en magasin", 46, "stone"), ("Délai déclaré par MG", 90, "orange"), ("Toute la dette fournisseurs", 144, "ink"))))
             + words(24, 500, f"Un jour : 2,9{NB}millions d'achats TTC. Coût de la dette : 12,3{NB}%. Calculé.", "cap", "muted"),
             f'VAR __cash = {CASH} VAR __cout = ROUND ( [Jours de délai perdus] * [Achats par jour] * [Coût de la dette] / 1000, 1 ) VAR __net = ROUND ( CALCULATE ( SUM ( Exercice[Solde net] ), Exercice[Exercice] = "2025" ) / 1000, 1 )')
FLAGS = (664, 64, 340, 130)
_sag = lambda x: 12 + 62 * (1 - (x / 170 - 1) ** 2)
FANIONS = svg(FLAGS[2], FLAGS[3], "<path d='M0 12Q170 136 340 12' style='fill:none;stroke:var(--kraft-dark);stroke-width:2'/>" + "".join(f"<g transform='translate({x} {_sag(x):.0f}) rotate({(170 - x) / 8:.0f})'><g class='sway' style='animation-duration:{4 + i % 3}s'>{paper('M-17 0H17L0 38Z', ('red', 'yellow', 'blue', 'white', 'orange', 'green')[i % 6], 3, 4, .1)}</g></g>" for i, x in enumerate(range(26, 340, 41))))
CARDS = {"Fond dettes": FOND, "Vie fanions": FANIONS, "Card balance": BALANCE, "Card délais": DELAIS}
