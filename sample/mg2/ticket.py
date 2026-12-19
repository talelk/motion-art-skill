"""Page Ticket : un ticket de caisse géant. Une barre imprimée vaut un dinar ; au-delà de cent, l'encre et le papier passent au rouge."""
from data import NET
from papier import DIGITS, NB, Q, cut, digits, fill, ground, one, paper, rect, sheet, signed, source, title, tray, two, zigzag
from system import N, S, T, each, role, svg, tone, when, words

HERO, SLOT = (484, 112, 400, 776), (464, 72, 412, 64)
SAY, ROPE, YEARS_AT = (24, 92, 448, 340), (24, 440, 448, 372), (44, 816, 404, 44)
TABLE, GAPS = (900, 108, 528, 340), (892, 484, 532, 392)
RX, RW, BARS, STEP = 8, 356, 126, 5  # ticket dans son image : bord, largeur, première barre, pas d'une barre
BOTTOM = BARS + 100 * STEP
POSTS = ["Marchandises", "Personnel", "Banque, nette", "Tout le reste, net"]
ROLES = ["ink", "blue", "orange", "stone"]

# Les quatre parts de cent dinars, arrondies. La dernière est la différence, donc les lignes font toujours le total imprimé.
_sales = "CALCULATE ( SUM ( Exercice[Chiffre annuel] ), Exercice[Exercice] = {} ) * 1000"
_part = lambda y, v, i: f"ROUND ( DIVIDE ( 100 * SUMX ( FILTER ( ALL ( Poste ), Poste[Exercice ticket] = {y} && Poste[Ordre] = {i} ), Poste[Dinars] ), {v} ), 2 )"
_net = lambda y, v: f"ROUND ( 100 - DIVIDE ( 100 * SUMX ( FILTER ( ALL ( Poste ), Poste[Exercice ticket] = {y} ), Poste[Dinars] ), {v} ), 2 )"


def shares(y, p):
    return f"VAR __v{p} = {_sales.format(y)} " + "".join(f"VAR __{p}{i} = {_part(y, f'__v{p}', i)} " for i in (1, 2, 3)) + f"VAR __{p}n = {_net(y, f'__v{p}')} VAR __{p}4 = ROUND ( 100 - __{p}n - __{p}1 - __{p}2 - __{p}3, 2 ) "


YEAR = 'VAR __y = SELECTEDVALUE ( Choix[Exercice ticket], "2024" ) '
FOND = ground("butter", cut("M0 560Q260 470 520 600T1010 560T1440 470V900H0Z", "butter-deep", "filter='url(#o)'"), "orange",
              sheet(rect(SLOT[0] - 8, 40, SLOT[2] + 16, 84, 14), "ink") + sheet(f"M{TABLE[0] - 8} {TABLE[1] - 10}h{TABLE[2] + 24}v{TABLE[3] + 20}{zigzag(0, 0, TABLE[2] + 24, 28, 7, True)}Z", "white")
              + words(TABLE[0] + 8, TABLE[1] + TABLE[3] - 14, "* 2025 : seulement les lignes publiées", "small", "muted") + tray(*YEARS_AT) + source("États financiers individuels 2023 et 2024, audités. 2025 : avis du T3 2026 et assemblée du 19 juin 2026. Tout le reste : calculé par différence."))

# Le ticket -----------------------------------------------------------------------------
_w = lambda i: 3.1 + (0, .9, .4, 1.2, .2, .8)[i * 5 % 6]
_bar = f"( {BARS} + {STEP} * ( [Value] - 1 ) )"
_hue = 'IF ( [Value] > 100, "red", IF ( [Value] - 0.5 <= __a1, "ink", IF ( [Value] - 0.5 <= __a1 + __a2, "blue", IF ( [Value] - 0.5 <= __a1 + __a2 + __a3, "orange", IF ( [Value] - 0.5 <= 100 - __an, "stone", "green" ) ) ) ) )'
_thick = "( 2.8 + 0.4 * MOD ( [Value] * 5, 4 ) )"
_end = "( 12 + __x )"  # l'excès de papier, sous le centième dinar
_row = lambda i, y: (f"<path d='M174 {N(f'{BARS} + {STEP} * ( {"__a1" if i == 2 else "__a1 + __a2" if i == 3 else "__a1 + __a2 + __a3"} + __a{i} / 2 )')}L188 {y - 5}H196' style='fill:none;stroke:{role(ROLES[i - 1])};stroke-width:1.5'/>"
                     + words(201, y, POSTS[i - 1], "body") + words(RW - 24, y, T(two(f"__a{i}")), "lead", "ink", True, "end"))
TOTAL = BOTTOM + 14
TICKET = svg(HERO[2], HERO[3], f"""<defs>{DIGITS}<linearGradient id='n' x2='0' y2='1'><stop style='stop-color:var(--shade)' stop-opacity='.3'/><stop offset='1' style='stop-color:var(--shade)' stop-opacity='0'/></linearGradient><clipPath id='c'><path d='M0 0H{HERO[2]}V{HERO[3]}H0Z'/></clipPath></defs><g clip-path='url(#c)'><g transform='translate({RX} 0)'><g class='print'>
<path d='M6 0H{RW + 6}V{N(f'{TOTAL + 84} + __x')}{zigzag(0, 0, RW, 26, 9, True)}Z' {fill('shade')} opacity='.12' transform='translate(0 5)'/><path d='M0 0H{RW}V{N(f'{TOTAL + 84} + __x')}{zigzag(0, 0, RW, 26, 9, True)}Z' {fill('paper')}/>
<rect width='{RW}' height='44' fill='url(#n)'/>{words(RW / 2, 52, "MAGASIN GÉNÉRAL", "title", "ink", True, "middle")}{words(RW / 2, 72, T('"Exercice " & __y & " · pour 100 dinars de ventes"'), "small", "muted", anchor="middle")}
<path d='M24 88H{RW - 24}' style='stroke:var(--ink);stroke-dasharray:5 4'/>{words(24, 111, "1 barre, 1 dinar", "small", "muted")}{words(RW - 24, 111, "DT", "small", "muted", True, "end")}
{each("GENERATESERIES ( 1, 100 + INT ( MAX ( 0, 0 - __an ) ) + IF ( __an < 0, 1, 0 ), 1 )", f"<rect x='24' y='{N(_bar)}' width='{N('IF ( [Value] > 100, MIN ( 1, 100 - __an - [Value] + 1 ), 1 ) * 146')}' height='{N(_thick)}' style='fill:var(--{S(_hue)})' />")}{when('__an > 0', f"<rect x='{N('170 - 146 * __an')}' y='{BARS + 99 * STEP - .5:g}' width='{N('146 * __an')}' height='5' {fill('green')}/>")}
<path d='M174 {BARS}h8v{N(f'{STEP} * __a1 - 3')}h-8' style='fill:none;stroke:var(--ink);stroke-width:1.5'/>
{words(198, BARS + 168, "Marchandises", "title")}{digits('__a1', 197, BARS + 184, 45, decimals=2, top=2)}{words(198, BARS + 266, T(one('__m') + f' & "{NB}millions de dinars"'), "small", "muted")}{words(198, BARS + 284, "de coût d'achat", "small", "muted")}
{_row(2, BOTTOM - 70)}{_row(3, BOTTOM - 38)}{_row(4, BOTTOM - 6)}
{when('__an < 0', f"<path d='M14 {BOTTOM + .5}H{RW - 14}' style='stroke:var(--red);stroke-width:1.5;stroke-dasharray:4 4'/>" + words(178, N(f'{BOTTOM} + 9 + __x / 2'), "en trop, au-delà de 100", "small", "red-strong", True))}
<g transform='translate(0 {N(f'{TOTAL} + __x')})'><g class='up' style='animation-delay:2.2s'><rect x='14' y='6' width='{RW - 28}' height='56' rx='6' style='fill:{tone('__an < 0', 'red-strong', 'green-strong')}'/>{words(30, 41, T('IF ( __an < 0, "Il manque", "Il reste" )'), "title", "white", True)}{words(RW - 30, 43, T(two("ABS ( __an )") + f' & "{NB}DT"'), "num", "white", True, "end")}</g>
{words(RW / 2, 80, T('IF ( __y = "2025", "Avis du CMF et résultat approuvé", "États financiers audités" )'), "cap", "muted", anchor="middle")}</g></g></g></g>""",
             YEAR + shares("__y", "a") + f"VAR __x = {STEP} * MAX ( 0, 0 - __an ) + IF ( __an < 0, 8, 0 ) VAR __m = SUMX ( FILTER ( ALL ( Poste ), Poste[Exercice ticket] = __y && Poste[Ordre] = 1 ), Poste[Dinars] ) / 1000000")
IMPRIMANTE = svg(SLOT[2], SLOT[3], f"<path d='M0 0H{SLOT[2]}V40H0Z' {fill('ink')}/><path d='M8 36H{SLOT[2] - 8}V46H8Z' {fill('shade')}/><path d='M0 0H{SLOT[2]}V38H0Z' {fill('ink')}/><path d='M18 40H{SLOT[2] - 18}' style='stroke:var(--white);stroke-width:2' opacity='.35'/>"
                 f"<circle cx='30' cy='20' r='5' {fill('green')}/><circle class='ping' cx='30' cy='20' r='5' {fill('green')}/>{words(46, 24, 'Caisse', 'small', 'white', True)}{words(SLOT[2] - 24, 24, 'que deviennent 100 dinars ?', 'small', 'white', anchor='end')}")

# La réponse, en grand -------------------------------------------------------------------
_why = {"2022": ("38,5 millions de plus-values sur cessions", "d'immobilisations portent le résultat."), "2023": ("53,5 millions d'amortissements et de provisions", "creusent la perte."),
        "2024": ("Amortissements et provisions reviennent", "de 53,5 à 24,9 millions, la perte fond."), "2025": ("Le détail du reste n'est pas dans les documents", "consultés : il est calculé par différence.")}
_say = lambda k: "SWITCH ( __y, " + ", ".join(f'"{y}", "{t[k]}"' for y, t in _why.items()) + ' )'
RESTE = svg(SAY[2], SAY[3], f"""<defs>{DIGITS}</defs>{title(16, 52, ['"Sur 100 dinars de ventes,"', '"en " & __y & ", MG " & IF ( __an < 0, "perd", "garde" )'], step=44)}
{digits('__z', 14, 120, 118, tone('__an < 0', 'red-strong', 'green-strong'), 2, top=1, delay=.4)}<g class='fade' style='animation-delay:.9s'>{words(306, 182, T('IF ( __z >= 2, "dinars", "dinar" )'), "title", "ink", True)}{words(306, 204, T(signed("__net / 1000") + f' & "{NB}millions"'), "lead", "ink", True)}{words(306, 222, "de résultat net", "small")}</g>
{words(16, 286, T(_say(0)), "lead")}{words(16, 308, T(_say(1)), "lead")}""",
            YEAR + f"VAR __v = {_sales.format('__y')} VAR __an = {_net('__y', '__v')} VAR __z = ABS ( __an ) VAR __net = CALCULATE ( SUM ( Exercice[Solde net] ), Exercice[Exercice] = __y )")

# La corde à linge : quatre résultats nets --------------------------------------------------
_c = lambda i: YEARS_AT[0] - ROPE[0] + 4 + 99 * i + 49.5
LINE_Y, M = 86, 6.4  # corde, pixels par million
def strip(i, y):
    """Une bande de papier pendue à la corde : vers le haut un gain, vers le bas une perte."""
    v, shape = f"__r{y}", lambda c, e="": f"<path d='M-34 0H34V{N(f'0 - {M} * __r{y} / 1000')}H-34Z' {fill(c) if '{{' not in c else f"style='fill:{c}'"} {e}/>"
    return (f"<g transform='translate({_c(i)} {LINE_Y})'><g class='rise' style='transform-origin:50% {S(f'IF ( {v} < 0, {Q}0{Q}, {Q}100%{Q} )')};animation-delay:{.3 + .15 * i:.2f}s'>"
            + shape("shade", "opacity='.16' transform='translate(4 5)'") + shape(S(f'IF ( __y = {Q}{y}{Q}, IF ( {v} < 0, "{role("red")}", "{role("green")}" ), IF ( {v} < 0, "{role("red-pale")}", "{role("green-pale")}" ) )')) + f"</g><path d='M-22 -8h7v18h-7ZM15 -8h7v18h-7Z' {fill('kraft')}/><path d='M-18.500 -8v18M18.500 -8v18' style='stroke:var(--kraft-dark)'/>"
            + words(0, N(f"IF ( {v} < 0, 22 - {M} * {v} / 1000, 30 )"), T(signed(f"{v} / 1000")), "lead", "ink", True, "middle") + "</g>")


CORDE = svg(ROPE[2], ROPE[3], f"""{words(16, 24, "Résultat net, en millions de dinars", "title")}<path d='M0 {LINE_Y - 7}Q224 {LINE_Y + 8} 448 {LINE_Y - 7}' style='fill:none;stroke:var(--kraft-dark);stroke-width:3'/>{"".join(strip(i, y) for i, y in enumerate(NET))}""",
            YEAR + "".join(f'VAR __r{y} = CALCULATE ( SUM ( Exercice[Solde net] ), Exercice[Exercice] = "{y}" ) ' for y in NET))

# Les écarts d'une année à l'autre -----------------------------------------------------------
_e = lambda i: f"ROUND ( __a{i} - __b{i}, 2 )"
ZERO, U, TOP = 300, 27, 106
_gap = lambda i: (lambda y: words(20, y + 5, POSTS[i - 1], "body", "ink", True) + f"<path class='wide' style='animation-delay:{.3 + .1 * i:.1f}s;fill:{tone(f'__e{i} > 0', 'red', 'green')}' d='M{N(f'{ZERO} + {U} * MIN ( 0, __e{i} )')} {y - 13}h{N(f'{U} * ABS ( __e{i} )')}v26h{N(f'-{U} * ABS ( __e{i} )')}Z'/>"
                  + f"<text x='{N(f'{ZERO} + {U} * __e{i} + IF ( __e{i} < 0, -8, 8 )')}' y='{y + 5}' class='lead b' text-anchor='{S(f'IF ( __e{i} < 0, {Q}end{Q}, {Q}start{Q} )')}'>{T(signed(f'__e{i}', two))}</text>")(TOP + 48 * i)
ECARTS = svg(GAPS[2], GAPS[3], f"""{paper(rect(0, 2, 524, 380, 6), 'paper', 4, 6, .1)}{words(20, 36, T('IF ( __y = "2022", "Ce que coûtent 100 dinars de ventes", "Par rapport à " & __q & ", sur 100 dinars" )'), "title")}
{when('__y <> "2022"', words(20, 60, T('"Le plus gros écart : " & __name & ", " & ' + signed('__max', two) + f' & "{NB}DT"'), 'body') + words(20, TOP, 'Plus de dépense à droite, moins à gauche', 'small', 'muted') + f"<path d='M{ZERO} {TOP + 20}V{TOP + 222}' style='stroke:var(--ink);stroke-width:1.5'/>" + "".join(_gap(i) for i in range(1, 5))
      + f"<path d='M20 {TOP + 228}H504' style='stroke:var(--ink);stroke-dasharray:5 4'/>" + words(20, TOP + 254, T('"Au total, le résultat change de " & ' + signed("ROUND ( __an - __bn, 2 )", two) + f' & "{NB}DT"'), "lead", "ink", True),
      words(20, 70, "2022 est la première année détaillée ici :", "lead") + words(20, 94, "pas d'année précédente à comparer.", "lead") + "".join(words(20, 108 + 44 * i, POSTS[i - 1], "lead") + words(504, 108 + 44 * i, T(two(f"__a{i}") + f' & "{NB}DT"'), "lead", "ink", True, "end") + f"<path d='M20 {122 + 44 * i}H504' style='stroke:var(--line)'/>" for i in range(1, 5)) + words(20, 340, "Dépensé en tout", "lead", "ink", True) + words(504, 340, T(two("100 - __an") + f' & "{NB}DT"'), "lead", "ink", True, "end"))}""",
             YEAR + 'VAR __q = SWITCH ( __y, "2025", "2024", "2024", "2023", "2022" ) ' + shares("__y", "a") + shares("__q", "b") + "".join(f"VAR __e{i} = {_e(i)} " for i in range(1, 5))
             + 'VAR __top = MAX ( MAX ( ABS ( __e1 ), ABS ( __e2 ) ), MAX ( ABS ( __e3 ), ABS ( __e4 ) ) ) VAR __name = IF ( ABS ( __e4 ) = __top, "tout le reste", IF ( ABS ( __e1 ) = __top, "les marchandises", IF ( ABS ( __e3 ) = __top, "la banque", "le personnel" ) ) ) '
             'VAR __max = IF ( ABS ( __e4 ) = __top, __e4, IF ( ABS ( __e1 ) = __top, __e1, IF ( ABS ( __e3 ) = __top, __e3, __e2 ) ) )')
CARDS = {"Fond ticket": FOND, "Card ticket": TICKET, "Vie imprimante": IMPRIMANTE, "Card reste": RESTE, "Card corde": CORDE, "Card écarts": ECARTS}
