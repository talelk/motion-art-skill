"""Finances : l'argent traverse le site. Ce qui entre à gauche, ce qui sort à droite, à la même largeur : un carreau, 3 000 MDH."""
from blocs import dot, head, plate, prism, tray
from commun import dec, num, signed
from site_iso import at_iso, tile
from system import N, S, T, line, role, svg, text, when, words

SIDE, HERO, WHY_CARD, BOOK_CARD = (24, 72, 292, 504), (332, 72, 1084, 504), (24, 592, 1010, 284), (1050, 592, 366, 284)
FLOWS = [("in", "Énergie", "gas", "Énergie"), ("in", "Puissance", "water", "Puissance"), ("in", "Autres revenus", "shell", "Autres revenus"),
         ("out", "Achats", "coal", "Achats"), ("out", "Amortissements", "coal", "Dotations"), ("out", "Personnel", "coal", "Personnel"), ("out", "Taxes", "coal", "Taxes")]
UNIT = 3000  # MDH pour un carreau de large
U, V, X0, Y0, LONG, WIDE, GATE, TALL = 36, 18, 432, 100, 13.4, 7.4, 5.4, 11
GAP = {"in": .62, "out": .5}
now = lambda column: f"DIVIDE ( MAXX ( FILTER ( ALL ( Comptes ), Comptes[Année] = __y ), Comptes[{column} kDH] ), 1000 )"
x_at = lambda i, j: f"{X0 + U * i:g} - {U} * ( {j} )"
y_at = lambda i, j, up=0: f"{Y0 + V * i - up:g} + {V} * ( {j} )"
point = lambda i, j, up=0: f"{N(x_at(i, j))} {N(y_at(i, j, up))}"


def floor():
    """Le terrain et ses carreaux : c'est l'échelle du dessin."""
    z, (bx, by) = U / 38, at_iso(0, 0)
    grid = "".join(f"M{X0 - U * j} {Y0 + V * j}l{U * LONG:g} {V * LONG:g}" for j in range(1, 8)) + "".join(f"M{X0 + U * i} {Y0 + V * i}l-{U * WIDE:g} {V * WIDE:g}" for i in range(1, 14))
    return svg(HERO[2], HERO[3], f"""<defs><radialGradient id='h'><stop offset='0' style='stop-color:{role('halo')};stop-opacity:.55'/><stop offset='1' style='stop-color:{role('halo')};stop-opacity:0'/></radialGradient></defs><ellipse cx='560' cy='300' rx='520' ry='200' fill='url(#h)'/>
<g transform='translate({X0 - z * bx:.1f} {Y0 - z * by:.1f}) scale({z:.4f})'>{tile(0, 0, LONG, WIDE, 14)}</g><path d='{grid}' style='fill:none;stroke:{role('plate-line')}' stroke-width='.8' opacity='.8'/>""")


def band(i, a, b, start, stop, hue, wait):
    """Un courant d'argent, en relief : le dessus, le bord de devant et le bout. a et b : milieu au départ et à l'arrivée, __h{i} : demi-largeur.

    Rend (variables, dessin). Les tracés partagent quatre morceaux de texte : départ, courbe, courbe au retour, largeur.
    """
    half, run, gap = f"__h{i}", stop - start, f"( {b} - {a} )"
    d = lambda x, y: f"{N(x)} {N(y)}"
    u, v = U * run, V * run
    texts = {"A": point(start, f"{a} - {half}", TALL), "M": point(start, a, TALL), "D": d(f"0 - {2 * U} * {half}", f"{2 * V} * {half}"),
             "C": f"c{u / 2:g} {v / 2:g} {d(f'{u / 2:g} - {U} * {gap}', f'{v / 2:g} + {V} * {gap}')} {d(f'{u:g} - {U} * {gap}', f'{v:g} + {V} * {gap}')}",
             "R": f"c{-u / 2:g} {-v / 2:g} {d(f'{U} * {gap} - {u / 2:g}', f'0 - {V} * {gap} - {v / 2:g}')} {d(f'{U} * {gap} - {u:g}', f'0 - {V} * {gap} - {v:g}')}"}
    variables = "".join(f"VAR __t{k}{i} = {text(t)} " for k, t in texts.items())
    p = {k: S(f"__t{k}{i}") for k in texts}
    top, side = f"M{p['A']}{p['C']}l{p['D']}{p['R']}z", f"M{p['A']}m{p['D']}{p['C']}v{TALL}{p['R']}z"
    end = f"M{point(stop, f'{b} - {half}', TALL)}l{p['D']}v{TALL}L{point(stop, f'{b} - {half}')}z"
    return variables, (f"<g class='fade' style='animation-delay:{wait:.1f}s'><path d='{side}{end}{top}' style='fill:{role(hue)}'/><path class='l' d='{side}' style='opacity:.22'/><path class='d' d='{end}'/><path class='l' d='{top}' style='opacity:.12'/>"
                       f"<path class='volt' d='M{p['M']}{p['C']}' pathLength='100' stroke-dasharray='.01 6.24' stroke-linecap='round' style='fill:none;stroke:{role('white')};animation-duration:16s;animation-delay:-{i}s' stroke-width='{N(f'MIN ( 4, 1 + 12 * {half} )')}' opacity='.85'/></g>")


def river():
    """Les largeurs sont les montants, au même carreau des deux côtés. Une seule couleur vive, pour ce qui reste."""
    variables = f"VAR __y = [An] VAR __ca = {now('Chiffre affaires')} " + "".join(f"VAR __f{i} = {now(f[3])} " for i, f in enumerate(FLOWS)) + "VAR __f7 = __ca - __f3 - __f4 - __f5 - __f6 "
    variables += "".join(f"VAR __h{i} = MAX ( 0.02, DIVIDE ( __f{i}, {2 * UNIT} ) ) " for i in range(8)) + f"VAR __w = DIVIDE ( __ca, {2 * UNIT} ) "
    middle, art, marks = WIDE / 2, {"in": "", "out": ""}, ""
    slots = {0: 150, 1: 198, 2: 246, 3: 296, 4: 342, 5: 386, 6: 430, 7: 474}
    for side in ("in", "out"):
        ids = [i for i, f in enumerate(FLOWS) if f[0] == side] + ([7] if side == "out" else [])
        free = GAP[side] * (len(ids) - 1) / 2
        for n, i in enumerate(ids):
            name, hue = ("Reste", "green") if i == 7 else FLOWS[i][1:3]
            before = " + ".join(f"2 * __h{k}" for k in ids[:n]) or "0"
            variables += f"VAR __c{i} = {middle:g} - __w + {before} + __h{i} VAR __e{i} = __c{i} + {GAP[side] * n - free:g} "
            into = side == "in"
            own, flow = band(i, f"__e{i}", f"__c{i}", .0, GATE, hue, .1 * n) if into else band(i, f"__c{i}", f"__e{i}", GATE + .7, LONG, hue, .6 + .1 * n)
            variables, art[side] = variables + own + f"VAR __p{i} = {text(flow)} ", art[side] + S(f"__p{i}")
            y, big, tip = slots[i], i == 7, f"__e{i} - 0.6 * __h{i}" if i == 3 else f"__e{i}"
            px, py = (x_at(0, f"__e{i}"), y_at(0, f"__e{i}", TALL)) if into else (x_at(LONG, tip), y_at(LONG, tip, TALL / 2))
            x, turn, anchor = (128, 138, "end") if into else (956, 944, "start")
            note = (f"<g class='fade' style='animation-delay:{.5 if into else 1.1}s'><path d='M{turn} {y}H{turn + (14 if into else -14)}L{N(px)} {N(py)}' style='fill:none;stroke:{role('muted')}'/>{dot(N(px), N(py))}"
                      + words(x, y - 3, name, "small", "green-ink" if big else "muted", big, anchor) + words(x, y + 15, T(num(f"__f{i}")), "title", "green-ink" if big else "ink", anchor=anchor) + "</g>")
            variables, marks = variables + f"VAR __n{i} = {text(note)} ", marks + S(f"__n{i}")
    a, b, high = f"{middle:g} - __w - 0.12", f"{middle:g} + __w + 0.12", 40
    g0, g1 = GATE, GATE + .7
    front = f"M{point(g0, b, high)}L{point(g1, b, high)}L{point(g1, b)}L{point(g0, b)}Z"
    face = f"M{point(g1, b, high)}L{point(g1, a, high)}L{point(g1, a)}L{point(g1, b)}Z"
    top = f"M{point(g0, a, high)}L{point(g1, a, high)}L{point(g1, b, high)}L{point(g0, b, high)}Z"
    gate = f"<g style='fill:{role('shell')}'><path d='{front}{face}{top}'/></g><path class='d' d='{face}'/><path class='l' d='{top}'/>"
    gx, gy = x_at(GATE + .35, f"{middle:g} - __w"), y_at(GATE + .35, f"{middle:g} - __w", high)
    pin = f"<path d='M{N(gx)} {N(gy)}V96' style='stroke:{role('muted')}'/>{dot(N(gx), N(gy))}<g transform='translate({N(f'{gx} - 70')} 56)'><rect y='2' width='186' height='42' rx='11' style='fill:{role('shade')}' opacity='.13'/><rect width='186' height='42' rx='11' style='fill:{role('rail')}'/>" + words(12, 18, T(f'{num("__ca")} & " MDH"'), "lead", "rail-ink", True) + words(12, 33, T('"de chiffre d\'affaires en " & __y'), "cap", "rail-quiet") + "</g>"
    said = f'IF ( __a = __b, "Choisir deux années différentes", "De " & __a & " à " & __b & ", l\'exploitation " & IF ( __g < 0, "perd ", "gagne " ) & {num("ABS ( __g )")} & " MDH" )'
    note = f'"Avec " & {num(now("Reprises") + " + " + now("Autres produits"))} & " MDH de reprises et produits divers, le reste donne le résultat d\'exploitation : " & {num(now("Exploitation"))} & "."'
    body = (f"<g class='up'>{words(4, 32, T(said), 'head')}</g>" + words(5, 54, "Largeur des courants : 1 carreau = 3 000 MDH. Taxes : trait élargi.", "small", "muted") + art["in"] + gate + art["out"] + pin + marks + words(5, 496, T(note), "small", "muted"))
    return svg(HERO[2], HERO[3], body, variables + "VAR __a = [Année de départ] VAR __b = __y VAR __g = [Résultat d'arrivée] - [Résultat de départ] ")


def margin():
    """Le choix des deux années, et ce qui reste de cent dirhams vendus : une colonne de verre, remplie à l'échelle."""
    w, h = SIDE[2:]
    tall, foot = 148, 436
    glass = lambda x, year, value, hue: (f"<g transform='translate({x} {foot})'>{prism(26, tall, 'glass', 'plan')}<g class='rise'>{prism(26, f'{tall} * {value}', hue)}</g></g>"
                                         + words(x, foot + 22, T(f'{dec(f"100 * {value}")} & " %"'), "title", "rail-ink", anchor="middle") + words(x, foot + 37, T(f'"" & {year}'), "small", "rail-quiet", anchor="middle"))
    body = (f"<defs><linearGradient id='r' x1='0' y1='0' x2='.5' y2='1'><stop offset='0' style='stop-color:{role('rail')}'/><stop offset='1' style='stop-color:{role('rail-deep')}'/></linearGradient></defs><rect y='5' width='{w}' height='{h}' rx='20' style='fill:{role('shade')}' opacity='.12'/><rect width='{w}' height='{h}' rx='20' fill='url(#r)'/>"
            + words(20, 36, "Comparer deux années", "lead", "accent", True) + words(20, 64, "De", "small", "rail-quiet") + tray(20, 72, 252, 44) + words(20, 140, "À", "small", "rail-quiet") + tray(20, 148, 252, 44)
            + words(20, 230, "Marge d'exploitation", "title", "rail-ink") + words(20, 250, "Part du chiffre d'affaires qui reste", "cap", "rail-quiet")
            + glass(64, "__a", "__m", "shell") + glass(150, "__b", "__n", "green") + words(192, 382, T(f'{signed("ROUND ( 100 * __n, 1 ) - ROUND ( 100 * __m, 1 )")}'), "num", "rail-ink") + words(193, 402, "points", "small", "rail-quiet") + words(20, 494, "Colonne entière : 100 % des ventes", "cap", "rail-quiet"))
    return svg(w, h + 8, body, "VAR __a = [Année de départ] VAR __b = [An] VAR __m = [Marge de départ] VAR __n = [Marge d'arrivée]")


def causes():
    """Les six postes, du pire au meilleur : chaque bloc part du niveau où le précédent s'arrête."""
    w, h = WHY_CARD[2:]
    x0, step, half, px, foot, high = 74, 123, 25, .13, 232, 132
    level = lambda v: f"( {high} - {px} * ( __top - ( {v} ) ) )"
    x = f"( {x0} + {step} * __r )"
    wait = "animation-delay:" + N("0.3 + 0.2 * __r") + "s"
    piece = (f"<path class='fade' style='{wait};stroke:{role('subtle')}' d='M{N(f'{x} - {step - half}')} {N(f'{foot} - {level('__s')}')}h{step - 2 * half}' stroke-dasharray='3 3'/>"
             f"<g class='fade' style='{wait}'><g transform='translate({N(x)} {foot})'>{prism(half, f'MAX ( 1.5, {px} * ABS ( __e ) )', S('IF ( ROUND ( __e, 0 ) = 0, "subtle", IF ( __e < 0, "bad", "good" ) )'), up=level('__s + MIN ( __e, 0 )'))}</g>"
             + words(N(x), N(f"{foot - 34} - {level('__s + MAX ( __e, 0 )')}"), T('FORMAT ( ROUND ( __e, 0 ), "+#,0;-#,0;0", "fr-FR" )'), "title", S(f'IF ( ROUND ( __e, 0 ) = 0, "{role("muted")}", IF ( __e < 0, "{role("bad")}", "{role("good")}" ) )'), anchor="middle")
             + words(N(x), foot + 22, T("Causes[Ligne 1]"), "small", "ink", anchor="middle") + words(N(x), foot + 37, T("Causes[Ligne 2]"), "small", "ink", anchor="middle") + "</g>")
    before = "SUMX ( FILTER ( ALL ( Causes ), [Rang de la cause] < __r ), [Effet] )"
    chain = S(f'CONCATENATEX ( ALL ( Causes ), VAR __r = [Rang de la cause] VAR __e = [Effet] VAR __s = __from + {before} RETURN {text(piece)}, "" )')
    pillar = lambda at, value, year, hue: f"<g transform='translate({at} {foot})'><g class='rise'>{prism(half, level(value), hue)}</g></g>" + words(at, N(f"{foot - 34} - {level(value)}"), T(num(value)), "title", "ink", anchor="middle") + words(at, foot + 22, T(f'"" & {year}'), "small", "ink", True, "middle")
    body = when("__a = __b", words(w // 2, 160, "Choisir deux années différentes pour voir les causes.", "lead", "muted", anchor="middle"), line(40, foot + 4, w - 40, foot + 4) + pillar(x0, "__from", "__a", "coal") + chain + pillar(x0 + 7 * step, "__to", "__b", "coal"))
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 34, "Ce qui explique l'écart", "scale", "Résultat d'exploitation, MDH. Pied des piliers coupé", w - 40) + body, "VAR __a = [Année de départ] VAR __b = [An] VAR __from = [Résultat de départ] VAR __to = [Résultat d'arrivée] VAR __top = MAX ( __from, __to )")


BOOK = svg(BOOK_CARD[2], BOOK_CARD[3] + 8, plate(0, 0, *BOOK_CARD[2:]) + head(20, 34, "Comptes publiés", "table", "MDH", BOOK_CARD[2] - 40)
           + words(20, 258, T(f'IF ( __a = __b, "", "Ventes : " & {signed("100 * DIVIDE ( __z - __s, __s )")} & " % de " & __a & " à " & __b )'), "small", "muted"), "VAR __a = [Année de départ] VAR __b = [An] VAR __s = CALCULATE ( [CA], Comptes[Année] = __a ) VAR __z = CALCULATE ( [CA], Comptes[Année] = __b )")
CARDS = {"Fond argent": floor(), "Card argent": river(), "Card marge": margin(), "Card causes": causes(), "Card cadre comptes": BOOK}
