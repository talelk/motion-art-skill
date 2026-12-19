"""Planche 4, Trésorerie : un pied à coulisse mesure les jours à financer. Une graduation vaut un jour, le bec fixe est le paiement du fournisseur, le bec mobile celui du client."""
from data import DAYS
from system import N, S, T, after, each, role, svg, when, words
from trait import ANGLE, AX, AY, FLANC, NB, UP, WX, WY, caps, num, one, plate, plural, two

Q = chr(34)

X0, Y0, U, RULE = 96, 452, 6.3, 60  # le jour 0 sur l'arête haute de la règle ; unités par jour ; hauteur de la règle
END = 1520
HERO, GAIN, COUNT = (28, 148, 1384, 528), (616, 572, 780, 104), (616, 692, 428, 172)
TITLE_AT, TRAY_AT = (36, 88, 1340, 62), (36, 178, 330, 36)
R = lambda x, y, w, h, c, rx=2, more="": f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' style='fill:{c if 'url' in c else role(c)}'{more}/>"
deep = lambda ref, n=5, step=3.4: "".join(f"<use href='#{ref}' x='0' y='0' transform='translate({-WX * step * k:.2f} {-WY * step * k:.2f})' style='fill:{role('m4')};stroke-width:{.9 if k == n else 0}'/>" for k in range(n, 0, -1))

ACIER = (f"<linearGradient id='acier' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:{role('m1')}'/><stop offset='.35' style='stop-color:{role('m2')}'/><stop offset='.5' style='stop-color:{role('m3')}'/><stop offset='.62' style='stop-color:{role('m1')}'/><stop offset='1' style='stop-color:{role('m3')}'/></linearGradient>"
         f"<linearGradient id='bec' x1='0' y1='0' x2='1' y2='.4'><stop offset='0' style='stop-color:{role('m3')}'/><stop offset='.5' style='stop-color:{role('m1')}'/><stop offset='1' style='stop-color:{role('m3')}'/></linearGradient>")
ticks = (f"<pattern id='j1' width='{U}' height='60' patternUnits='userSpaceOnUse'><path d='M.4 60V51' style='stroke:{role('edge')}' stroke-width='.8'/></pattern><pattern id='j5' width='{U * 5}' height='60' patternUnits='userSpaceOnUse'><path d='M.4 60V46' style='stroke:{role('edge')}' stroke-width='1'/></pattern><pattern id='j10' width='{U * 10}' height='60' patternUnits='userSpaceOnUse'><path d='M.4 60V41' style='stroke:{role('edge')}' stroke-width='1.3'/></pattern>")
GROUND = svg(HERO[2], HERO[3], f"<defs>{ACIER}{ticks}<g id='r' class='e'><g transform='{FLANC}'><rect x='-64' width='{END + 64}' height='{RULE}' rx='5'/></g></g></defs><g transform='translate({-HERO[0]} {-HERO[1]})'>"
             f"<ellipse cx='700' cy='560' rx='640' ry='13' transform='rotate(-7.8 700 560)' style='fill:{role('graph')}' opacity='.07'/>"
             f"<g transform='translate({X0} {Y0})'>{deep('r')}<use href='#r' style='fill:url(#acier)'/><g transform='{FLANC}'>" + "".join(f"<rect width='{212 * U}' height='60' fill='url(#j{k})'/>" for k in (1, 5, 10))
             + "".join(f"<text x='{U * 10 * k}' y='34' text-anchor='middle' class='b' style='font-size:14px'>{10 * k}</text>" for k in range(22) if k not in (2, 3)) + f"<text x='-52' y='34' class='c'>JOURS</text><path d='M0 12H{212 * U}' class='axe' style='stroke:{role('blue')};fill:none' stroke-width='1.6' stroke-dasharray='14 8'/></g></g></g>")

box = (f"<path d='M0 0l{-WX * 34:.1f} {-WY * 34:.1f}v-{UP * 48:.1f}l{WX * 34:.1f} {WY * 34:.1f}z' style='fill:{role('kraft-2')}'/><path d='M0 -{UP * 48:.1f}l{-WX * 34:.1f} {-WY * 34:.1f}l{AX * 58:.1f} {AY * 58:.1f}l{WX * 34:.1f} {WY * 34:.1f}z' style='fill:{role('copper-2')}'/>"
       f"<g transform='{FLANC}'>{R(0, -48, 58, 48, 'kraft', 1)}{R(25, -48, 8, 48, 'copper-2', 0, ' stroke=' + chr(39) + 'none' + chr(39))}<path d='M6 -8h12M6 -13h8M42 -14v-9M47 -14v-9M39 -20l3 -3l3 3M44.5 -20l2.5 -3l3 3' style='fill:none;stroke:{role('graph')}' stroke-width='1.2'/></g>")
bill = (f"<g transform='{FLANC}'><path d='M0 0V-56H34L44 -46V0Z' style='fill:{role('white')}'/><path d='M34 -56V-46H44' style='fill:{role('paper-2')}'/><path d='M7 -44h18M7 -36h30M7 -29h30M7 -22h22' style='fill:none;stroke:#A9B6BF' stroke-width='2'/>{R(26, -15, 12, 8, 'sky', 1, ' stroke=' + chr(39) + 'none' + chr(39))}</g>")
fixed = f"<g transform='{FLANC}'><path d='M0 -14V206L-12 206C-26 170 -62 150 -62 108V-8Q-62 -14 -56 -14Z'/></g>"
moving = f"<g transform='{FLANC}'><path d='M0 -14V206L12 206C26 170 40 140 40 108H150Q156 108 156 102V-8Q156 -14 150 -14Z'/></g>"
SLIDER = (deep("mb") + "<use href='#mb' style='fill:url(#bec)'/>" + f"<g transform='{FLANC}'>{R(14, 0, 128, 52, 'm5', 5)}{R(20, 6, 92, 40, 'lcd', 2)}<text x='106' y='40' text-anchor='end' class='b' style='fill:#15202B;font-size:36px;letter-spacing:-.02em'>{T(num('__s + __c - __f'))}</text><text x='24' y='18' class='c' style='fill:#15202B;font-size:8px;letter-spacing:.04em'>JOURS</text>{R(120, 10, 14, 12, 'sky', 6)}{R(120, 30, 14, 12, 'lime', 6)}{R(60, 70, 70, 22, 'm4', 4)}<path d='M67 72V90M74 72V90M81 72V90M88 72V90M95 72V90M102 72V90M109 72V90M116 72V90M123 72V90' style='stroke:{role('m5')};fill:none'/></g>")

VARS = ('VAR __j = [Jours gagnés] VAR __c5 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2025" ) VAR __x4 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2024" ) VAR __s = ROUND ( SUMX ( __c5, Cycle[Stocks] * 360 / Cycle[Coût vendu] ), 0 ) VAR __c0 = ROUND ( SUMX ( __c5, ( Cycle[Clients] + Cycle[Escompte] ) * 360 / ( Cycle[Ventes nettes] * 1.1 ) ), 0 ) VAR __c = __c0 - __j VAR __f = SUMX ( __c5, Cycle[Délai fournisseurs] ) '
        'VAR __st = SUMX ( __c5, Cycle[Stocks] ) VAR __es = SUMX ( __c5, Cycle[Escompte] ) VAR __cl = SUMX ( __c5, Cycle[Clients] + Cycle[Escompte] ) VAR __s4 = ROUND ( SUMX ( __x4, Cycle[Stocks] * 360 / Cycle[Coût vendu] ), 0 ) VAR __c4 = ROUND ( SUMX ( __x4, ( Cycle[Clients] + Cycle[Escompte] ) * 360 / ( Cycle[Ventes nettes] * 1.1 ) ), 0 ) VAR __f4 = SUMX ( __x4, Cycle[Délai fournisseurs] ) ')
PX, PY = AX * U, AY * U  # un jour, en pixels
at = lambda d, body, dy=0, cls="": f"<g transform='translate({N(f'{X0} + {PX:.4f} * ( {d} )')} {N(f'{Y0} + {PY:.5f} * ( {d} ) + {dy}')})'{cls}>{body}</g>"


def cote(a, b, up, first, second):
    """Cote couchée le long de la règle, entre deux jours, avec deux lignes de texte."""
    w = f"{.8427 * U:.4f} * ( {b} - {a} )".replace("(.", "(0.")
    return at(a, f"<g transform='{ANGLE} 0 {-up})'><path class='t' d='M0 -7V{up - 12}M{N(w)} -7V{up - 12}M0 0H{N(w)}M7 -3L0 0L7 3M{N(w + ' - 7')} -3l7 3l-7 3' style='stroke:{role('edge')}'/>" + words(N(f"0.5 * {w}"), -27, first, "title", "ink", anchor="middle") + words(N(f"0.5 * {w}"), -10, second, "small", "muted", anchor="middle") + "</g>")


FIRST_LOOK = 'IF ( __j = 0, "{}", "" )'  # le décor n'arrive qu'une fois, ensuite seul le bec bouge
HATCH = f"<pattern id='h' width='9' height='9' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><path d='M0 0V9' style='stroke:{role('red')}' stroke-width='1.5' opacity='.45'/></pattern>"
_gap = f"{U} * ( __s + __c - __f )"
BLOCK = at("__f", f"<g class='{S(FIRST_LOOK.format('fade'))}' style='animation-delay:.9s'><path d='M0 {UP * 76:.1f}l{N(f'{AX} * {_gap}')} {N(f'{AY} * {_gap}')}l-14 -4.4l{N(f'0 - {AX} * {_gap}')} {N(f'0 - {AY} * {_gap}')}z' style='fill:{role('paper-2')}' class='e'/><g transform='{FLANC}'><rect y='76' width='{N(_gap)}' height='88' style='fill:{role('red')}' opacity='.13'/><rect y='76' width='{N(_gap)}' height='88' fill='url(#h)'/><rect y='76' width='{N(_gap)}' height='88' class='e' style='fill:none;stroke:{role('red')}'/>"
           f"<path d='M{N(f'{U} * ( __s - __f )')} 76v88' style='stroke:{role('red')};fill:none' stroke-dasharray='5 4'/>"
           f"<text x='{N(f'0.5 * {_gap}')}' y='137' text-anchor='middle' class='b halo' style='fill:{role('red-ink')};font-size:46px;letter-spacing:-.03em'>{T(num('__s + __c - __f') + f' & {Q} jours à financer{Q}')}</text></g></g>")
TRIP = f"<g transform='translate({X0} {Y0 - 8})'><g><circle r='8' style='fill:{role('lime')};stroke:{role('edge')}' stroke-width='1.2'/><animateMotion dur='8s' repeatCount='indefinite' path='M0 0L{N(f'{PX:.4f} * ( __s + __c )')} {N(f'{PY:.5f} * ( __s + __c )')}'/></g></g>"
SCENE = svg(HERO[2], HERO[3], f"<defs>{ACIER}{HATCH}<g id='k' class='e'>{box}</g><g id='b' class='e'>{bill}</g><g id='fb' class='e'>{fixed}</g><g id='mb' class='e'>{moving}</g></defs><g transform='translate({-HERO[0]} {-HERO[1]})'>"
            + each("GENERATESERIES ( 0, INT ( __s / 13 ) - 1, 1 )", at("13 * [Value]", f"<g class='{S(FIRST_LOOK.format('pop'))}' style='{after('0.1 * [Value]')}'><use href='#k'/></g>").replace(f"{X0} +", f"{X0 + 8} +"))
            + each("GENERATESERIES ( 0, INT ( __c / 10 ) - 1, 1 )", at("__s + 2 + 10 * [Value]", f"<g class='{S(FIRST_LOOK.format('pop'))}' style='{after('0.5 + 0.05 * [Value]')}'><use href='#b'/></g>"))
            + cote("0", "__s", 84, T(f'{num("__s")} & {Q} jours en stock{Q}'), T(f'{one("__st / 1000")} & {Q} millions de marchandises{Q}')) + cote("__s", "__s + __c", 84, T(f'{num("__c")} & {Q} jours de crédit client{Q}'), T(f'IF ( __j = 0, {one("__cl / 1000")} & {Q} millions, dont {Q} & {one("__es / 1000")} & {Q} d{chr(39)}effets déjà escomptés à la banque{Q}, {Q}{NB}{Q} & __c0 & {Q} jours en 2025, moins {Q} & __j & {Q} gagnés, hypothèse{Q} )'))
            + BLOCK + when("__j > 0", at("__s + __c0", f"<use href='#mb' style='fill:none;stroke:{role('blue')}' stroke-dasharray='5 4' opacity='.8'/>"))
            + TRIP + at("__f", deep("fb") + "<use href='#fb' style='fill:url(#bec)'/>") + at("__s + __c", f"<g class='out' style='--x:{N(f'{PX:.4f} * MAX ( __j, IF ( __j = 0, 14, 0 ) )')}px;--y:{N(f'{PY:.5f} * MAX ( __j, IF ( __j = 0, 14, 0 ) )')}px'><g class='e'>{SLIDER}</g></g>")
            + words(190, 566, "SMART paie", "small", "muted", anchor="end") + words(190, 590, T(f'{Q}jour {Q} & __f'), "num", "ink", anchor="end")
            + words(N(f"{X0} + {PX:.4f} * ( __s + __c ) + 48"), 534, "SMART est payé", "small halo", "muted") + words(N(f"{X0} + {PX:.4f} * ( __s + __c ) + 48"), 558, T(f'{Q}jour {Q} & {num("__s + __c")}'), "num halo", "ink") + "</g>", VARS)

TITLE = svg(TITLE_AT[2], TITLE_AT[3], f"<g class='up'>{words(0, 30, T(f'IF ( __j = 0, {Q}SMART paie au jour {Q} & __f & {Q} et encaisse au jour {Q} & {num("__s + __c")} & {Q} : {Q} & {num("__s + __c - __f")} & {Q} jours à financer.{Q}, {Q}Être payé {Q} & __j & {Q} jours plus tôt libérerait {Q} & {one("[Argent libéré] / 1000")} & {Q} millions de dinars.{Q} )'), 'head')}</g><g class='up' style='animation-delay:.1s'>"
            + words(1, 53, T(f'IF ( __j = 0, {Q}Comptes de 2025. En 2024, il fallait financer {Q} & ( __s4 + __c4 - __f4 ) & {Q} jours.{Q}, {Q}Hypothèse, pas une prévision. Il resterait {Q} & {num("__s + __c - __f")} & {Q} jours à financer au lieu de {Q} & {num("__s + __c0 - __f")} & {Q}.{Q} )'), "lead", "muted") + "</g>", VARS)
TRAY = svg(TRAY_AT[2], 62, words(0, 14, "Jours gagnés sur le délai client, hypothèse", "small", "ink", True) + f"<rect y='24' width='{TRAY_AT[2]}' height='36' rx='3' style='fill:{role('chassis')}'/>")

MONEY = ('VAR __j = [Jours gagnés] VAR __d = IF ( __j = 0, 10, __j ) VAR __c5 = FILTER ( ALL ( Cycle ), Cycle[Fin] = "2025" ) VAR __lib = SUMX ( __c5, __d * Cycle[Ventes nettes] * 1.1 / 360 ) VAR __es = SUMX ( __c5, Cycle[Escompte] ) VAR __ba = SUMX ( __c5, Cycle[Banques] ) '
         'VAR __taux = DIVIDE ( SUMX ( __c5, Cycle[Intérêts escompte] ), SUMX ( ALL ( Cycle ), Cycle[Escompte] ) / 2 ) VAR __eco = __lib * __taux VAR __ma = SUMX ( __c5, Cycle[Ventes nettes] - Cycle[Coût vendu] ) ')
cell = lambda x, head, value, under, hue="lime-ink": caps(x, 24, head) + f"<g class='up'>{words(x - 1, 60, T(value), 'num', hue).replace(chr(39) + 'num' + chr(39), chr(39) + 'head b' + chr(39))}</g>" + words(x, 84, under, "small", "muted")
GAINS = svg(GAIN[2], GAIN[3], plate(0, 0, GAIN[2], GAIN[3]) + "".join(f"<path d='M{x} 14V90' style='stroke:{role('line')}'/>" for x in (206.5, 432.5))
            + cell(16, T(f'{Q}POUR {Q} & __d & {Q} JOURS GAGNÉS{Q}'), one("__lib / 1000") + f' & {Q} millions{Q}', "d'argent libéré, une seule fois")
            + cell(222, "CHAQUE ANNÉE", two("__eco / 1000") + f" & {plural('__eco / 1000', 'million')}", "d'intérêts d'escompte évités")
            + cell(448, "MAIS SI DES CLIENTS PARTENT", f'{one("100 * __eco / __ma")} & {Q}{NB}% des ventes{Q}', "perdues, et la marge brute perdue annule ce gain annuel", "red-ink"), MONEY)
HOW = svg(COUNT[2], COUNT[3], plate(0, 0, COUNT[2], COUNT[3], "Comment la mesure est faite") + words(14, 52, T(f'{Q}2025 : {Q} & {num("__s")} & {Q} de stock + {Q} & {num("__c0")} & {Q} de crédit \u2212 {Q} & __f & {Q} fournisseurs = {Q} & {num("__s + __c0 - __f")} & {Q} jours{Q}'), "body", "ink", True)
          + words(14, 72, T(f'{Q}2024 : {Q} & {num("__s4")} & {Q} de stock + {Q} & {num("__c4")} & {Q} de crédit \u2212 {Q} & __f4 & {Q} fournisseurs = {Q} & {num("__s4 + __c4 - __f4")} & {Q} jours{Q}'), "body")
          + words(14, 98, "Stock × 360 / coût d'achat. Délai fournisseurs publié.", "small", "muted") + words(14, 115, "(Clients + effets escomptés) × 360 / (ventes × 1,1), prospectus.", "small", "muted") + words(14, 135, "Les effets escomptés sont hors bilan : sans eux, le délai client", "small", "muted") + words(14, 151, "de 2025 paraîtrait plus de deux fois plus court.", "small", "muted"), VARS)
CASH_AT = (36, 692, 564, 172)
CASH = svg(CASH_AT[2], CASH_AT[3], plate(0, 0, CASH_AT[2], CASH_AT[3], "Trésorerie nette en fin de trimestre", "milliers de dinars"))
CARDS = {"Card titre cycle": TITLE, "Card règle": GROUND, "Card coulisse": SCENE, "Card plateau jours": TRAY, "Card gains": GAINS, "Card mesure": HOW, "Card cadre trésorerie": CASH}


def page(b, col, m, left, put, start, choices, tight):
    p, n = start(3)
    put(p, "Card titre cycle", TITLE_AT, "La réponse : les jours à financer, ou l'argent libéré par les jours gagnés")
    put(p, "Card règle", HERO, "Règle graduée, un trait par jour")
    put(p, "Card coulisse", HERO, "Pied à coulisse : stock, crédit client et jours à financer entre le paiement du fournisseur et celui du client")
    x, y, w, h = TRAY_AT
    put(p, "Card plateau jours", (x, y - 24, w, 62), "Plateau du choix des jours gagnés")
    choices(p, "jours", TRAY_AT, "Jours", "Jours", 0, count=len(DAYS))
    put(p, "Card gains", GAIN, "Argent libéré, intérêts évités et ventes perdues qui annulent le gain")
    x, y, w, h = CASH_AT
    put(p, "Card cadre trésorerie", CASH_AT, "Cadre du graphique")
    n.chart("solde", (x + 8, y + 34, w - 16, h - 38), "columnChart", col("Trimestre", "Trimestre"), m("Trésorerie nette"), "Color solde", "Trésorerie nette en fin de trimestre depuis 2021", span=(-15000, 5000))
    put(p, "Card mesure", COUNT, "Le calcul des jours de 2025 et de 2024")
    return p
