"""Planche I, Activités. De quoi le groupe est-il fait ?

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
De quoi le groupe est-il fait, qu'est-ce qui a bougé, que reste-t-il ? | un ciel de 170 étoiles, groupées en trois outils d'architecte, car Keyrus se dit « Architecte de l'Intelligence » |
une étoile, un million d'euros du premier semestre 2026 | la question regroupe les 170 étoiles, chacune partant de sa place d'avant ; l'activité allume les siennes dans chaque question | tableau « Catalogue »

Les figures : la Voûte (Grands Comptes hors EPM, 94), l'Équerre (Mid-Market, 57), le Compas (pilotage EPM, 19).
"""
import math

import system
from system import N, S, role, svg, words

import atlas
import data
from atlas import NB, dots, figure, fr, limb, p, path, polar, ring, star

CX, CY, R = 376, 384, 340  # centre de la planche dans son image
BOX = (360, 92, 752, 768)
ACTS = [a[0] for a in data.ACTIVITIES]
GC, MM, EPM = ACTS
VALUES = {a[0]: a[2] for a in data.ACTIVITIES}
NICK = {GC: "La Voûte", MM: "L'Équerre", EPM: "Le Compas"}
ORDER = {GC: 1, MM: 2, EPM: 3}
TOTAL = data.PUBLISHED["2026 S1"]["Groupe"][0]
ROC = data.PUBLISHED["2026 S1"]["Groupe"][1]
COUNT = dict(zip(ACTS, atlas.share([VALUES[a] for a in ACTS]), strict=True))
STARS = sum(COUNT.values())

# Croissance organique en M€, calculée : montant de 2026 moins le montant de 2025 ramené au périmètre et au change de 2026
_gain = lambda now, organic: now - now / (1 + organic / 100)
SEG = data.PUBLISHED["2026 S1"]
GAIN = {MM: _gain(SEG["Mid-Market"][0], data.GROWTH["Mid-Market"][1]), EPM: _gain(VALUES[EPM], data.EPM[2])}
GAIN[GC] = TOTAL - data.BASE - GAIN[MM] - GAIN[EPM]
NEW = dict(zip(ACTS, atlas.share([GAIN[a] for a in ACTS]), strict=True))
KEPT = {GC: SEG["Grands Comptes"][1], MM: SEG["Mid-Market"][1]}  # résultat opérationnel courant, l'EPM est compris dans les Grands Comptes
CORE = {**dict(zip((GC, MM), atlas.share([KEPT[GC], KEPT[MM]]), strict=True)), EPM: 0}
QUESTIONS = ["1. Par activité", "2. Par mouvement", "3. Par résultat"]


# Les trois figures -------------------------------------------------------------------------------------
def dome():
    """Nœuds d'une coupole : neuf nervures, neuf cercles, un tambour, une lanterne."""
    wide, high, base, bulge = 226, 206, -44, 30
    node = lambda lon, t: (wide * math.cos(t) * math.sin(lon), base - high * math.sin(t) + bulge * math.cos(t) * math.cos(lon))
    lons, lats = [math.radians(-84 + 21 * i) for i in range(9)], [math.radians(78 * (j / 8) ** .92) for j in range(9)]
    mesh = [[node(lo, t) for t in lats] for lo in lons]
    drum = [(x, y + 42) for x, y in (m[0] for m in mesh)]
    top = base - high * math.sin(lats[-1])
    lantern = [(-17, top - 18), (17, top - 18), (0, top - 34), (0, top - 52)]
    return mesh, drum, lantern


def along(corners, n):
    """n points à distance égale sur le contour."""
    legs = [(a, b, math.dist(a, b)) for a, b in zip(corners, corners[1:] + corners[:1], strict=True)]
    total, out = sum(k for *_, k in legs), []
    for i in range(n):
        at = total * i / n
        for a, b, k in legs:
            if at <= k:
                out.append((a[0] + (b[0] - a[0]) * at / k, a[1] + (b[1] - a[1]) * at / k))
                break
            at -= k
    return out


MESH, DRUM, LANTERN = dome()
SQUARE = [(8, 98), (284, 170), (130, 286)]
_c = (138, 184)
INNER = [(_c[0] + .42 * (x - _c[0]), _c[1] + .42 * (y - _c[1])) for x, y in SQUARE]
HINGE, TIP1, TIP2 = (-168, 92), (-262, 198), (-92, 236)
_leg = lambda tip: [(HINGE[0] + (tip[0] - HINGE[0]) * k / 6, HINGE[1] + (tip[1] - HINGE[1]) * k / 6) for k in range(1, 7)]
_angle = lambda q: math.degrees(math.atan2(q[1] - HINGE[1], q[0] - HINGE[0]))
_span = (_angle(TIP2), _angle(TIP1))
ARC = [(HINGE[0] + x, HINGE[1] + y) for x, y in (polar(150, _span[0] + (_span[1] - _span[0]) * k / 5) for k in range(1, 5))]
SHAPE = {GC: [q for rib in MESH for q in rib] + DRUM + LANTERN, MM: along(SQUARE, 37) + along(INNER, 20), EPM: [(-176, 66), (-172, 78), HINGE, *_leg(TIP1), *_leg(TIP2), *ARC]}


def places():
    """Place de chaque étoile pour chaque question : (n, activité, rang, départ, 1, 2, 3, entrée, reste)."""
    out, stay, arrive, spent, core = [], [], [], [], []
    for a in (GC, EPM, MM):
        for i in range(COUNT[a]):
            s = {"act": a, "i": i, "one": SHAPE[a][i], "new": i >= COUNT[a] - NEW[a], "core": i < CORE[a]}
            out.append(s)
            (arrive if s["new"] else stay).append(s)
            (core if s["core"] else spent).append(s)
    orbits = [(118, 34), (160, 54), (202, 73)]
    spots = sorted(((k / n, r) for r, n in orbits for k in range(n)))
    for s, (turn, r) in zip(stay, spots, strict=True):
        s["two"] = polar(r, 360 * turn - 90)
    for k, s in enumerate(arrive):
        s["two"] = polar(262 + 8 * (k % 2), -70 + 8.5 * k)
    for k, s in enumerate(sorted(spent, key=lambda s: (s["i"] * 7919 + math.floor(s["one"][0])) % 173)):
        arm, far = k % 5, (k // 5 + .5) / (len(spent) / 5)  # cinq bras, comme les cinq étoiles du cœur
        s["three"] = polar(84 + 224 * far, 72 * arm + 196 * far ** .8)
    for k, s in enumerate(core):
        s["three"] = polar(27, 72 * k - 90)
    for k, s in enumerate(out):
        s["zero"] = polar(316 * math.sqrt((k + .5) / STARS), k * 137.508 + 40)
    return out


ALL = places()
OUT = [polar(262 + 8 * (k % 2), 110 + 8.5 * k) for k in range(round(-data.SCOPE))]


def spin(q, deg):
    """Départ tourné : l'étoile suit un arc, pas une droite."""
    r, a = math.hypot(*q), math.degrees(math.atan2(q[1], q[0]))
    return polar(r, a + deg)


ETOILES = ([("Id", "int64"), ("Act", "int64"), *((k, "string") for k in ("P0", "P1", "P2", "P3")), ("Neuve", "int64"), ("Reste", "int64")],
           [(k, ORDER[s["act"]], p(*s["zero"]), p(*s["one"]), p(*s["two"]), p(*s["three"]), int(s["new"]), int(s["core"])) for k, s in enumerate(ALL, 1)])


# Les dessins sous les étoiles ---------------------------------------------------------------------------
def _hatch(a, b, c, d, n):
    """Hachures entre deux segments."""
    mix = lambda u, v, k: (u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n)
    return "".join(path([mix(a, b, k), mix(c, d, k)]) for k in range(n + 1))


line = lambda d, colour, width=.9, extra="": f"<path d='{d}' stroke-width='{width}' style='fill:none;stroke:{role(colour)}'{extra}/>"
solid = lambda d, colour, opacity=1: f"<path d='{d}' style='fill:{role(colour)}' opacity='{opacity}'/>"
draw = lambda d, colour, late=1.3, width=1: f"<path class='draw' pathLength='100' stroke-dasharray='100' stroke-width='{width}' d='{d}' style='fill:none;stroke:{role(colour)};animation-delay:{late}s'/>"


def engraved():
    """Corps gravé de chaque outil, puis les lignes de la constellation, tracées quand les étoiles sont arrivées."""
    left, right = [m[0] for m in MESH], DRUM
    vault = solid(path([*left, *reversed(right)], True), "body", .95)
    vault += "".join(solid(path([*MESH[k], *reversed(MESH[k + 1])], True), "body" if o > 0 else "shade", abs(o)) for k, o in enumerate((.6, 1, .9, .72, .55, .42, .3, .2)))
    vault += "".join(solid(path([*MESH[k], *reversed(MESH[k + 1])], True), "shade", o) for k, o in ((5, .14), (6, .28), (7, .42)))
    # hachures du graveur sur le flanc à l'ombre, puis les baies du tambour
    vault += line("".join(_hatch(MESH[k][j], MESH[k][j + 1], MESH[k + 1][j], MESH[k + 1][j + 1], n) for k, n in ((6, 3), (7, 5)) for j in range(7)), "engrave", .45, " opacity='.75'")
    bay = lambda a, b, c, d: (lambda m: f"M{m(.28, .94)}L{m(.28, .42)}Q{m(.5, .02)} {m(.72, .42)}L{m(.72, .94)}z")(lambda u, v: f"{a[0] + (b[0] - a[0]) * u:.0f} {(a[1] + (b[1] - a[1]) * u) * (1 - v) + (c[1] + (d[1] - c[1]) * u) * v:.0f}")
    bays = "".join(bay(left[k], left[k + 1], right[k], right[k + 1]) for k in range(8))
    vault += solid(bays, "shade", .8) + line(bays, "engrave", .7)
    step, sole = [(x * 1.05, y + 8) for x, y in DRUM], [(x * 1.1, y + 17) for x, y in DRUM]
    vault += solid(path([*DRUM, *reversed(step)], True), "body", 1) + solid(path([*step, *reversed(sole)], True), "body", .75) + line(path(step) + path(sole) + path([step[0], sole[0]]) + path([step[-1], sole[-1]]), "engrave") + line("".join(path([a, b]) for a, b in zip(left, right, strict=True)), "engrave", .8)
    vault += solid(path([(-17, LANTERN[0][1]), (17, LANTERN[0][1]), (14, LANTERN[0][1] + 24), (-14, LANTERN[0][1] + 24)], True), "body") + line(path([(-17, LANTERN[0][1]), LANTERN[2], (17, LANTERN[0][1])], True) + path([LANTERN[2], LANTERN[3]]), "engrave")
    ribs = "".join(path(m) for m in MESH)
    rounds = "".join(path([m[j] for m in MESH]) for j in range(9)) + path(DRUM)
    a, b, v = SQUARE
    bevel = [(138 + .93 * (x - 138), 184 + .93 * (y - 184)) for x, y in SQUARE]
    cut = lambda k, n=28: (a[0] + (v[0] - a[0]) * k / n, a[1] + (v[1] - a[1]) * k / n)
    along_leg = "".join(f"M{cut(k)[0]:.0f} {cut(k)[1]:.0f}l{(14 if k % 5 == 0 else 8) * .82:.1f} {-(14 if k % 5 == 0 else 8) * .57:.1f}" for k in range(2, 27))
    rule = (f"<path fill-rule='evenodd' d='{path(SQUARE, True)}{path(INNER, True)}' style='fill:{role('body')}' opacity='.75'/>" + line(path(bevel, True), "engrave", .6) + line(along_leg, "engrave", .8)
            + line(_hatch(INNER[0], INNER[1], (INNER[0][0] + 5, INNER[0][1] - 9), (INNER[1][0] + 2, INNER[1][1] - 9), 34), "engrave", .5))
    def leg(tip, w):
        dx, dy = tip[0] - HINGE[0], tip[1] - HINGE[1]
        k = math.hypot(dx, dy)
        nx, ny, knee = -dy / k * w, dx / k * w, .62
        mid = (HINGE[0] + dx * knee, HINGE[1] + dy * knee)
        return (path([(HINGE[0] + nx, HINGE[1] + ny), (mid[0] + nx * .8, mid[1] + ny * .8), tip, (mid[0] - nx * .8, mid[1] - ny * .8), (HINGE[0] - nx, HINGE[1] - ny)], True), path([(mid[0] + nx * .8, mid[1] + ny * .8), (mid[0] - nx * .8, mid[1] - ny * .8)]) + path([(HINGE[0], HINGE[1]), (mid[0], mid[1])]))
    l1, l2 = leg(TIP1, 8), leg(TIP2, 8)
    disc = lambda q, r: f"M{q[0] - r:.0f} {q[1]:.0f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"
    sweep = [(HINGE[0] + x, HINGE[1] + y) for x, y in (polar(150, _span[0] - 14 + (_span[1] - _span[0] + 28) * k / 12) for k in range(13))]
    tool = solid(l1[0] + l2[0], "body") + line(l1[0] + l2[0] + l1[1] + l2[1], "engrave", .8) + solid(disc(HINGE, 13), "body") + line(disc(HINGE, 13) + disc(HINGE, 8), "engrave", .8) + solid(path([(-181, 60), (-171, 57), (-165, 80), (-174, 82)], True), "body") + line(path([(-181, 60), (-171, 57), (-165, 80), (-174, 82)], True), "engrave", .8)
    return {GC: vault + draw(ribs, "gc", 1.3) + draw(rounds, "gc", 1.6, .7), MM: rule + draw(path(SQUARE, True), "mm") + draw(path(INNER, True), "mm"),
            EPM: tool + draw(path([TIP1, HINGE, TIP2]), "epm") + draw(path(sweep), "epm", 1.7)}


def pin(x, y, name, label, value, wire, anchor="start", hue="ink", late=1.7):
    """Étiquette gravée : un fil jusqu'au point exact, le nom en italique, la valeur, ce qu'elle mesure."""
    *way, (x2, y2) = wire
    return (f"<g class='fade' style='animation-delay:{late}s'><path d='{path(wire)}' stroke-width='.9' style='fill:none;stroke:{role('ink')}'/><circle cx='{x2:.0f}' cy='{y2:.0f}' r='5.5' style='fill:none;stroke:{role('ink')}'/>"
            + words(x, y, name, "title s it", hue, anchor=anchor) + f"<text x='{x}' y='{y + 27}' class='num s' text-anchor='{anchor}'>{value}<tspan class='small' dx='5' style='fill:{role('muted')}'>M€</tspan></text>" + words(x, y + 45, label, "small", "muted", anchor=anchor) + "</g>")


def drawings():
    """(question, activité ou 0, dessin)."""
    body = engraved()
    part = lambda a: f"{100 * VALUES[a] / TOTAL:.0f}{NB}%"
    out = [(1, ORDER[GC], body[GC] + pin(-366, -336, NICK[GC], "Grands Comptes hors EPM", fr(VALUES[GC]), ((-292, -342), (-216, -342), MESH[1][4]), hue="gc")),
           (1, ORDER[MM], body[MM] + pin(366, 318, NICK[MM], f"Mid-Market, {part(MM)} du ciel", fr(VALUES[MM]), ((286, 312), (SQUARE[1][0] - 46, SQUARE[1][1] + 35)), "end", hue="mm")),
           (1, ORDER[EPM], body[EPM] + pin(-366, 318, NICK[EPM], f"Pilotage EPM, {part(EPM)} du ciel", fr(VALUES[EPM]), ((-282, 312), TIP1), hue="epm"))]
    orbits = "".join(ring(r, "engrave", .7) for r in (118, 160, 202))
    first = ALL_NEW[0]["two"]

    def trail(q, turn):
        """Traînée effilée : large près de l'étoile, nulle au loin."""
        rad, a = math.hypot(*q), math.degrees(math.atan2(q[1], q[0]))
        far, mid = polar(rad + 62, a + turn), polar(rad + 12, a + turn * .55)
        n1, n2 = polar(rad - 2.6, a), polar(rad + 2.6, a)
        return f"M{n1[0]:.1f} {n1[1]:.1f}Q{mid[0]:.0f} {mid[1]:.0f} {far[0]:.0f} {far[1]:.0f}Q{mid[0]:.0f} {mid[1] - 3:.0f} {n2[0]:.1f} {n2[1]:.1f}z"
    come, leave = "".join(trail(s["two"], -22) for s in ALL_NEW), "".join(trail(q, 22) for q in OUT)
    hollow = "".join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4'/>" for x, y in OUT)
    centre = f"<g class='fade' style='animation-delay:1.2s'>{words(0, -26, 'Ce qui reste', 'title s it', anchor='middle')}{words(0, 14, fr(data.BASE), 'head s', anchor='middle')}{words(0, 36, 'M€ comparables', 'small', 'muted', anchor='middle')}</g>"
    out += [(2, 0, orbits + f"<g class='fade' style='animation-delay:1.5s'>{solid(come, 'gold', .75)}</g><g class='fade' style='animation-delay:.3s'>{solid(leave, 'lost', .7)}</g>" + f"<g class='fade' style='animation-delay:.3s;fill:none;stroke:{role('lost')}' stroke-width='1.3'>{hollow}</g>" + centre
             + pin(366, -336, "Ce qui entre", "croissance organique, calculé", fr(data.FLOWS[1][2], True), ((258, -342), (204, -342), first), "end", hue="gold") + pin(-366, 318, "Ce qui sort", "effet de périmètre, net", fr(data.SCOPE, True), ((-282, 312), OUT[3]), hue="lost"))]
    out += [(3, 0, ring(46, "gold", 1.2) + ring(52, "gold", .6) + ring(76, "engrave", .6) + ring(318, "engrave", .6)
             + pin(366, -336, "Ce qui reste", "résultat opérationnel courant", fr(ROC), ((258, -342), (204, -342), polar(52, -58)), "end", hue="gold") + pin(-366, 318, "Ce qui est dépensé", "charges nettes courantes, calculé", fr(TOTAL - ROC), ((-222, 312), min((s['three'] for s in ALL if not s['core']), key=lambda q: math.dist(q, (-170, 250)))), hue="ink"))]
    return out


ALL_NEW = [s for s in ALL if s["new"]]
DESSINS = ([("Question", "int64"), ("Act", "int64"), ("Dessin", "string")], drawings())

# Choix -------------------------------------------------------------------------------------------------
CHOICE = 'VAR __q = SELECTEDVALUE ( Questions[N], 1 ) VAR __a = IF ( COUNTROWS ( VALUES ( Activite[Activité] ) ) = 1, SUM ( Activite[Ordre] ), 0 ) '


def sky():
    """Fond de la planche : disque, cercles de déclinaison, heures, voie lactée au trait, limbe gradué qui tourne très lentement."""
    hours = "".join(path([polar(70, 15 * k), polar(R, 15 * k)]) for k in range(24))
    wave = lambda g, w: path([(x, .42 * x + g + w * math.sin(x / 47) + w * .6 * math.sin(x / 21 + g)) for x in range(-352, 353, 11)]) + path([(x, .42 * x - g + w * math.sin(x / 61 + 1) + w * .5 * math.sin(x / 17)) for x in range(352, -353, -11)]).replace("M", "L") + "z"
    numerals = "".join(f"<text transform='rotate({15 * k}) translate(0 {-R + 12})' text-anchor='middle' class='cap s' style='fill:{role('muted')}'>{n}</text>" for k, n in enumerate(["XXIV", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII"]))
    return svg(*BOX[2:], f"<defs><radialGradient id='g' cx='.42' cy='.36' r='.75'><stop offset='0' style='stop-color:{role('plate')}'/><stop offset='1' style='stop-color:{role('rim')}'/></radialGradient><clipPath id='k'><circle r='{R}'/></clipPath></defs>"
               f"<g transform='translate({CX} {CY})'><g class='grow'><circle r='{R + 22}' style='fill:{role('rim')}'/><circle r='{R}' fill='url(#g)'/><g clip-path='url(#k)'><g style='fill:{role('engrave')}' opacity='.08'><path d='{wave(84, 12)}'/><path d='{wave(58, 11)}'/><path d='{wave(28, 8)}'/></g>"
               f"<ellipse rx='{R}' ry='150' transform='rotate(-23.4)' style='fill:none;stroke:{role('engrave')}' stroke-dasharray='7 5' stroke-width='.8' opacity='.7'/>{line(hours, 'line', .5)}</g>"
               + "".join(ring(r, "line", .6) for r in (70, 160, 250)) + f"</g><g class='orbit'>{limb(R)}{numerals}</g></g>")


def figures():
    rows = "FILTER ( ALL ( Dessins ), Dessins[Question] = __q )"
    glow = "IF ( __a = 0 || Dessins[Act] = 0 || Dessins[Act] = __a, 1, 0.2 )"
    body = S(f'CONCATENATEX ( {rows}, {system.text("<g opacity=" + chr(39) + N(glow) + chr(39) + ">" + S("Dessins[Dessin]") + "</g>")}, "", Dessins[Act], ASC )')
    return svg(*BOX[2:], f"<g transform='translate({CX} {CY})'>{body}</g>", CHOICE)


def stars():
    """170 étoiles. Quand une activité est choisie, rien ne voyage : les siennes brillent, les autres pâlissent sur place."""
    before = "SWITCH ( TRUE (), __a > 0, SWITCH ( __q, 1, Etoiles[P1], 2, Etoiles[P2], Etoiles[P3] ), __q = 1, Etoiles[P0], __q = 2, Etoiles[P1], Etoiles[P2] )"
    after = "SWITCH ( __q, 1, Etoiles[P1], 2, Etoiles[P2], Etoiles[P3] )"
    quiet = "IF ( __a > 0 && Etoiles[Act] <> __a, \" opacity='.2'\", IF ( __a = 0 && __q = 3 && Etoiles[Reste] = 0, \" opacity='.6'\", \"\" ) )"
    one = f"<g class='go' style='--a:{S(before)};--b:{S(after)}'><use href='#e' class='c{S('Etoiles[Act]')}'{S(quiet)}/></g>"
    halo = system.each("FILTER ( ALL ( Etoiles ), __q = 2 && Etoiles[Neuve] = 1 || __q = 3 && Etoiles[Reste] = 1 )", f"<g class='go' style='--a:{S(before)};--b:{S(after)}'><g class='wink'><path d='M-13 0h26M0 -13v26' style='stroke:{role('gold')}' stroke-width='.9'/></g></g>")
    return svg(*BOX[2:], f"<defs>{star()}</defs><g transform='translate({CX} {CY})'>{halo}{system.each('ALL ( Etoiles )', one, 'Etoiles[Id]')}</g>", CHOICE)


# Textes : (question, activité) ---------------------------------------------------------------------------
def say(q, a, l1, l2, s1, s2, s3):
    atlas.TEXTS.append((f"I|{q}|{a}", l1, l2, s1, s2, s3))


_pc = lambda a: f"{100 * VALUES[a] / TOTAL:.0f}{NB}%"
_g = lambda v: f"{fr(v, True)}{NB}%"
say(1, 0, "Trois figures", "dans un même ciel", "Chiffre d'affaires du 1er semestre 2026.", f"La Voûte tient {_pc(GC)} des étoiles,", f"l'Équerre {_pc(MM)} et le Compas {_pc(EPM)}.")
say(1, 1, "La Voûte", "porte le groupe", f"{_pc(GC)} du chiffre d'affaires. Calculé :", f"{fr(SEG['Grands Comptes'][0])}{NB}M€ de Grands Comptes moins", f"{fr(VALUES[EPM])}{NB}M€ d'EPM, dessinés à part.")
say(1, 2, "L'Équerre", "prend de l'ampleur", f"{_pc(MM)} du chiffre d'affaires, {_g(data.GROWTH['Mid-Market'][0])} en un an.", f"Chez Absys Cyborg, 61{NB}% des revenus", "sont récurrents.")
say(1, 3, "Le Compas", "s'ouvre vite", f"{_g(data.EPM[1])} publié, {_g(data.EPM[2])} en organique.", "Vuealta et NetPartners l'ont rejoint", "au semestre, puis inlumi et Profit&.")
say(2, 0, "Le total tient,", "le ciel a bougé", f"{_g(data.GROWTH['Groupe'][0])} publié, {_g(data.GROWTH['Groupe'][1])} en organique.", f"{round(-data.SCOPE)} étoiles sont parties avec le périmètre,", f"{sum(NEW.values())} se sont allumées.")
say(2, 1, "La Voûte", "se maintient", f"{NEW[GC]} des {sum(NEW.values())} étoiles nouvelles, calculé.", f"Le segment entier fait {_g(data.GROWTH['Grands Comptes'][1])} en organique", f"et {_g(data.GROWTH['Grands Comptes'][0])} en publié.")
say(2, 2, "L'Équerre allume", "l'essentiel du neuf", f"{NEW[MM]} des {sum(NEW.values())} étoiles nouvelles, calculé.", f"{_g(data.GROWTH['Mid-Market'][1])} en publié comme en organique :", "ni périmètre ni change ne l'expliquent.")
say(2, 3, "Le Compas", "grandit par achats", f"{NEW[EPM]} étoile nouvelle sur {sum(NEW.values())}, calculé.", f"{_g(data.EPM[2])} en organique, {_g(data.EPM[1])} en publié :", "l'écart vient des sociétés acquises.")
say(3, 0, "Cinq étoiles", "restent allumées", "Résultat opérationnel courant du semestre,", f"soit {fr(100 * ROC / TOTAL)}{NB}% du chiffre d'affaires, calculé.", f"En net, il reste {fr(data.NET['2026 S1'])}{NB}M€ : moins d'une étoile.")
say(3, 1, "Deux étoiles", "pour la Voûte", "Le segment Grands Comptes, avec l'EPM, fait", f"{fr(KEPT[GC])}{NB}M€ en courant, contre {fr(data.PUBLISHED['2025 S1']['Grands Comptes'][1])}{NB}M€", "au 1er semestre 2025.")
say(3, 2, "Trois étoiles", "pour l'Équerre", f"Le Mid-Market gagne {fr(KEPT[MM])}{NB}M€ en courant,", f"contre {fr(data.PUBLISHED['2025 S1']['Mid-Market'][1])}{NB}M€ un an plus tôt. Il pèse {_pc(MM)}", f"des ventes et {100 * KEPT[MM] / ROC:.0f}{NB}% du résultat courant.")
say(3, 3, "Le Compas", "ne dit pas son gain", "Le résultat de l'EPM n'est pas publié à part :", "il est compris dans les Grands Comptes.", "Ses étoiles sont comptées en dépenses.")
assert CORE == {GC: 2, MM: 3, EPM: 0}  # les titres « Deux » et « Trois étoiles »

ONE = 'SUBSTITUTE ( FORMAT ( ABS ( {} ), "0.0", "en-US" ), ".", "," )'
AMOUNT = "IF ( __a = 0, SUMX ( ALL ( Activite ), Activite[Montant] ), MAXX ( FILTER ( ALL ( Activite ), Activite[Ordre] = __a ), Activite[Montant] ) )"
_roc = lambda seg: f'MAXX ( FILTER ( ALL ( Semestre ), Semestre[Semestre] = "2026 S1" && Semestre[Segment] = "{seg}" ), Semestre[ROC] )'
BIG = (f'SWITCH ( __q, 1, {ONE.format(AMOUNT)}, 2, SWITCH ( __a, 0, "{fr(data.GROWTH["Groupe"][0])}", 1, "+{fr(GAIN[GC])}", 2, "+{fr(GAIN[MM])}", "+{fr(GAIN[EPM])}" ), '
       f'SWITCH ( __a, 0, {ONE.format(_roc("Groupe"))}, 1, {ONE.format(_roc("Grands Comptes"))}, 2, {ONE.format(_roc("Mid-Market"))}, "n. p." ) )')
UNIT = 'IF ( __q = 2 && __a = 0, "%", IF ( __q = 3 && __a = 3, "", "M€" ) )'
HUE = S(f'SWITCH ( __a, 1, "{role("gc")}", 2, "{role("mm")}", 3, "{role("epm")}", "{role("ink")}" )')
TRAYS = (atlas.tray(4, 366, 304, 120, "Poser une question au ciel") + atlas.tray(4, 528, 304, 120, "Allumer une figure, ou la relâcher")
         + words(4, 680, "Keyrus se dit « Architecte de l'Intelligence » :", "small s it", "muted") + words(4, 698, "ses activités prennent la forme de trois outils", "small s it", "muted") + words(4, 716, "d'architecte.", "small s it", "muted"))


# Marge droite --------------------------------------------------------------------------------------------
def margin():
    """Trois figures en marge : le mouvement propre, la courbe de lumière et l'équipage. 272 de large."""
    x0, px = 72, 3.85
    at = lambda v: x0 + px * (v + 5)
    rows = [("Grands", "Comptes*", "gc", *data.GROWTH["Grands Comptes"][:2], 1), ("Mid-", "Market", "mm", *data.GROWTH["Mid-Market"][:2], 2), ("Pilotage", "EPM", "epm", *data.EPM[1:], 3)]
    y0 = 172
    out = figure(0, y0, 272, 2, "Le mouvement propre", "croissance en un an, en %")
    out += line(f"M{at(0):.0f} {y0 + 56}v122", "engrave", .8, " stroke-dasharray='2 3'") + words(f"{at(0):.0f}", y0 + 192, "0", "cap", "muted", anchor="middle")
    for k, (n1, n2, hue, total, organic, act) in enumerate(rows):
        y = y0 + 76 + 40 * k
        a, b = at(organic), at(total)
        same = abs(a - b) < 2
        right, left = max(a, b), min(a, b)
        out += (f"<g opacity='{N(f'IF ( __a = 0 || __a = {act}, 1, 0.3 )')}'>" + words(0, y - 1, n1, "small") + words(0, y + 13, n2, "small")
                + (line(f"M{a:.0f} {y}H{b:.0f}", hue, 1.4) if not same else "") + f"<circle class='pop' cx='{b:.0f}' cy='{y}' r='5.5' style='fill:{role('canvas')};stroke:{role(hue)}' stroke-width='1.5'/><circle class='pop' cx='{a:.0f}' cy='{y}' r='3.6' style='fill:{role(hue)}'/>"
                + words(f"{right + 10:.0f}", y + 4, fr(organic if a > b or same else total, True), "small", "ink", True) + ("" if same else words(f"{left + (0 if left < x0 + 20 else 0):.0f}", y - 11, fr(total if a > b else organic, True), "cap", "muted", anchor="middle")) + "</g>")
    ky = y0 + 212
    out += f"<circle cx='5' cy='{ky - 4}' r='3.6' style='fill:{role('ink')}'/>" + words(14, ky, "organique", "cap", "muted") + f"<circle cx='82' cy='{ky - 4}' r='5' style='fill:none;stroke:{role('ink')}' stroke-width='1.3'/>" + words(92, ky, "publié", "cap", "muted") + words(272, ky, "* EPM compris", "cap", "muted", anchor="end")
    y1 = 410
    halves = [(h, data.HALVES[h]["Groupe"][0]) for h in sorted(data.HALVES)]
    sx, sy = (lambda i: 26 + 55 * i), (lambda v: y1 + 124 - 3 * (v - 160))
    pts = [(sx(i), sy(v)) for i, (_, v) in enumerate(halves)]
    out += figure(0, y1, 272, 3, "La courbe de lumière", "ventes du groupe par semestre, en M€")
    out += line("".join(f"M0 {sy(v):.0f}h272" for v in (160, 170, 180)), "line", .6) + f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{path(pts)}' stroke-width='1.2' style='fill:none;stroke:{role('ink')}'/>"
    out += "".join((f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4.5' style='fill:{role('canvas')};stroke:{role('ink')}' stroke-width='1.3'/>" if h.endswith("S2") else f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4.2' style='fill:{role('ink')}'/>") + words(f"{x:.0f}", f"{y - 11:.0f}", fr(v), "small", "ink", True, "middle") + words(f"{x:.0f}", y1 + 150, h[2:4] + NB + h[5:], "cap", "muted", anchor="middle") for (h, v), (x, y) in zip(halves, pts, strict=True))
    out += words(0, y1 + 170, "Cercle vide : calculé, année moins 1er semestre.", "cap", "muted")
    y2 = 610
    out += figure(0, y2, 272, 4, "L'équipage")
    out += dots([(8 + 13 * (k % 10), y2 + 46 + 14 * (k // 10)) for k in range(30)], 6, "ink")
    out += words(272, y2 + 64, f"3{NB}000", "num s", anchor="end") + words(272, y2 + 80, "personnes, 30 pays", "small", "muted", anchor="end") + words(0, y2 + 98, "Un point, cent personnes.", "cap", "muted")
    return svg(272, 736, figure(0, 4, 272, 1, "Le catalogue", "1er semestre 2026, en M€") + out, CHOICE)


SOURCE = svg(1352, 24, words(0, 14, "Sources : communiqués des 29/09/2025, 23/04/2026 et 30/09/2026, keyrus.com. Arrondi au million, au plus fort reste. Les cercles, les heures et la voie lactée sont un décor.", "cap", "muted"))
CARDS = {"Card ciel": sky(), "Card figures": figures(), "Card étoiles": stars(),
         "Card lecture ciel": atlas.reading(320, 740, 4, 16, "PLANCHE I. DE QUOI LE GROUPE EST FAIT", '"I|" & __q & "|" & __a', BIG, UNIT, HUE, TRAYS, CHOICE, gap=104), "Card marge ciel": margin(), "Card source ciel": SOURCE}


def page(b, grid):
    q, n = atlas.start(b, atlas.TABS[0], grid)
    show = lambda name, at, alt: atlas.picture(b, q, name, at, alt, 0)
    show("Card ciel", BOX, "Fond de la planche : un disque céleste gradué qui tourne lentement")
    show("Card figures", BOX, "Les figures gravées et leurs montants")
    show("Card étoiles", BOX, "170 étoiles, une par million d'euros, groupées selon la question")
    show("Card lecture ciel", (40, 92, 320, 740), "La réponse en une phrase, le chiffre et les choix")
    show("Card marge ciel", (1120, 100, 272, 736), "Croissance par activité, ventes par semestre, effectif")
    show("Card source ciel", (44, 852, 1352, 24), "Sources et conventions")
    atlas.pick(b, q, "question", (48, 462, 296, 112), "Questions", "Question", QUESTIONS[0], rows=3)
    act = atlas.pick(b, q, "activite", (48, 624, 296, 112), "Activite", "Activité", rows=3)
    n.table("catalogue", (1120, 148, 272, 108), [(b.projection("Column", "Activite", "Activité"), "Activité", 176, {"left": True}), (b.measure("Ventes de l'activité"), "M€", 46), (b.measure("Part du ciel"), "Part", 50)], (b.projection("Column", "Activite", "Activité"), "Ascending"), "Chiffre d'affaires et part de chaque activité")
    atlas.ledger(b, q, 2)
    q.interactions.append((act, q.visuals[-1]["name"]))  # le catalogue garde les trois lignes à comparer
    atlas.finish(b, q, n)
    return q
