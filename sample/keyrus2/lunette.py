"""Planche IV, Résultat. Que reste-t-il, du résultat opérationnel au résultat net ?

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
Que reste-t-il au bout ? | une lunette astronomique en coupe : la lumière du résultat courant entre par l'objectif, deux diaphragmes en arrêtent une part, le reste atteint l'œil |
un rayon, cent mille euros, soit dix fois plus fin que les étoiles des autres planches : c'est le grossissement de la lunette | le semestre et la lecture changent les rayons, l'ouverture des diaphragmes, la lentille latérale de la plus-value et la conclusion | tableau des marches

Un rayon arrêté est un coût. Un rayon en pointillé manque : la marche est passée sous zéro. Les tubes sont un dessin, seuls les rayons et les ouvertures mesurent.
"""
import math

import system
from system import S, T, role, svg, words

import atlas
import ciel
import data
from atlas import MINUS, NB, cluster, curve, dots, figure, fr, ring
from ciel import line, solid

BOX, TILT, OX, OY = (40, 92, 1352, 548), 11, 118, 158  # origine de l'axe optique dans l'image
LENS, SIDE, STOP1, STOP2, EYE = 236, 424, 628, 866, 1152
READINGS = {"S1 2025 publié": ("2025 S1", data.GAIN), "S1 2025 sans plus-value": ("2025 S1", 0), "S1 2026": ("2026 S1", 0)}
DEFAULT = "S1 2026"


def walls(name):
    """Marches en centaines de milliers d'euros : courant, plus-value, autres éléments, financier et impôts, net."""
    half, gain = READINGS[name]
    now = data.PUBLISHED[half]["Groupe"][1]
    v = {s[1]: s[4] for s in data.STEPS if s[0] == half}
    steps = [now, gain, v[3], v[4]]
    return [round(10 * k) for k in (*steps, sum(steps))]


def spread(n, pitch):
    return sorted(((i - (n - 1) / 2) * pitch for i in range(n)), key=abs)


def light(name):
    """Rayons et diaphragmes d'une lecture, dans le repère de l'axe optique."""
    now, gain, other, below, net = walls(name)
    full = now + gain
    pitch = min(3.4, 182 / full, 108 / max(1, abs(net)))
    v = spread(full, pitch)
    first, side = v[:now], v[now:]
    ray = lambda rows, a, b: "".join(f"M{a:.0f} {y:.1f}H{b:.0f}" for y in rows)
    after1, after2 = full + other, full + other + below
    out = line(ray(first, LENS + 8, STOP1 if after1 <= 0 else STOP1 - 4), "ink", .8)
    out += dots([(LENS + 8, y) for y in first], min(3, pitch * .9), "ink")
    if gain:
        out += line("".join(f"M{SIDE + y:.1f} -206V{y:.1f}H{STOP1 - 4}" for y in side), "gold", .7)
    through = v[:max(0, after1)]
    both = lambda rows, a, b: line(ray([y for y in rows if y in set(first)], a, b), "ink", .8) + (line(ray([y for y in rows if y not in set(first)], a, b), "gold", .7) if gain else "")
    out += both(through, STOP1 - 4, STOP2 - 4)
    last = v[:max(0, after2)]
    out += both(last, STOP2 - 4, 1046)
    meet = lambda rows: "".join(f"M1046 {y:.1f}L{EYE - 4} {y * .07:.1f}" for y in rows)
    out += line(meet([y for y in last if y in set(first)]), "ink", .8) + (line(meet([y for y in last if y not in set(first)]), "gold", .7) if gain else "")
    miss = lambda n: spread(n, pitch)
    if after1 < 0:
        out += line(ray(miss(-after1), STOP1 + 6, STOP2 - 4), "lost", .9, " stroke-dasharray='5 4'")
    if after2 < 0:
        out += line(ray(miss(-after2), STOP2 + 6, 1046) + meet(miss(-after2)), "lost", .9, " stroke-dasharray='5 4'")
    plates = ""
    for u, half, left in ((STOP1, 96, after1), (STOP2, 72, after2)):
        gap = max(0, left) * pitch / 2 + (1.5 if left > 0 else 0)
        for s in (-1, 1):
            plates += f"<path class='draw' d='M{u} {s * half}V{s * gap:.1f}' pathLength='100' stroke-dasharray='100' stroke-width='7' style='stroke:{role('lost')};animation-delay:.4s'/>"
    cap = "" if gain else solid(f"M{SIDE - 98} -200h196v-12h-196z", "body") + line(f"M{SIDE - 98} -200h196v-12h-196z", "engrave", 1)
    mirror = line(f"M{SIDE - 94} -94L{SIDE + 94} 94", "gold" if gain else "engrave", 3.2 if gain else .8, "" if gain else " stroke-dasharray='3 4'")
    return f"<g clip-path='url(#b)'>{out}</g>{plates}{cap}{mirror}"


def spot(u, v):
    """Un point de l'axe optique, en coordonnées de l'image."""
    a = math.radians(TILT)
    return OX + u * math.cos(a) - v * math.sin(a), OY + u * math.sin(a) + v * math.cos(a)


def pins(name):
    now, gain, other, below, net = (k / 10 for k in walls(name))
    half = READINGS[name][0]
    rays = lambda v: f"{abs(round(10 * v))} rayon{'s' if abs(round(10 * v)) > 1 else ''}"
    full = data.PUBLISHED[half]["Groupe"][0]
    one = lambda x, y, title, value, note, wire, hue="ink", anchor="start": ciel.pin(x, y, title, note, value, wire, anchor, hue, 1.6)
    out = words(OX, 296, f"{fr(full)}{NB}M€ de ventes", "lead s", anchor="middle") + words(OX, 313, f"{round(full)} étoiles, dont {round(now)} de résultat", "small", "muted", anchor="middle")
    p1, p2, p3, p4 = spot(LENS + 4, -110), spot(STOP1, 110), spot(STOP2, 84), spot(EYE, 14)
    out += words(OX, 336, "Grossissement × 10", "lead s it", "gold", anchor="middle") + words(OX, 353, "un rayon, cent mille euros", "small", "muted", anchor="middle")
    out += one(292, 26, "Résultat courant", fr(now), f"opérationnel, {rays(now)} entrent", ((346, 78), p1))
    side = spot(SIDE, -206)
    out += one(side[0] + 130, 26, "Plus-value", fr(gain, True), f"Life Sciences, {rays(gain)} par le côté", ((side[0] + 122, 21), (side[0] + 60, 21), spot(SIDE + 60, -170)), "gold") if gain else words(f"{side[0] + 118:.0f}", 30, "Entrée latérale fermée", "body s it", "muted") + words(f"{side[0] + 118:.0f}", 47, "plus-value de cession retirée" if half == "2025 S1" else "pas de plus-value isolée en 2026", "small", "muted")
    after = round(now + gain + other, 1)
    out += one(p2[0] - 152, 446, "Autres éléments", fr(other, True), f"opérationnels, {rays(other)} {'arrêtés' if after >= 0 else 'en moins'}", ((p2[0] - 92, 428), p2), "lost")
    out += one(p3[0] - 4, 480, "Financier, impôts", fr(below, True), f"et divers, {rays(below)} {'arrêtés' if after + below >= 0 else 'en moins'}", ((p3[0] + 32, 462), p3), "lost")
    out += one(1348, 480, "Résultat net", fr(net), f"{rays(net)} {'à l' + chr(39) + 'œil' if net > 0 else 'manquants'}", ((1300, 462), p4), "lost" if net < 0 else "gold", "end")
    return out


def medal(name):
    """Le champ visé : toutes les étoiles du semestre, et au cœur celles du résultat courant."""
    half = READINGS[name][0]
    total, core = (round(data.PUBLISHED[half]["Groupe"][k]) for k in (0, 1))
    pts = cluster(total, 7)
    lens = lambda s: f"M{16 * .98:.0f} {16 * s}L{LENS - 4} {112 * s}"
    return (dots(pts[core:], 2.6, "engrave") + f"<g class='wink'>{dots(pts[:core], 5, 'gold')}</g>" + ring(17, "gold", 1.2) + line(lens(-1) + lens(1), "gold", .8, " stroke-dasharray='4 3'"))


RAYONS = ([("Lecture", "string"), ("Lumière", "string"), ("Repères", "string"), ("Champ", "string"), ("Net", "double")], [(k, light(k), pins(k), medal(k), walls(k)[-1] / 10) for k in READINGS])
CHOICE = f'VAR __r = SELECTEDVALUE ( Rayons[Lecture], "{DEFAULT}" ) '
_of = lambda c: S(f'CONCATENATEX ( FILTER ( ALL ( Rayons ), Rayons[Lecture] = __r ), Rayons[{c}], "" )')


def tube():
    """Le corps de la lunette en coupe : parois hachurées, bagues, lentilles, oculaire, œil. Rien n'y dépend d'un choix."""
    def wall(a, b, h, t=9, gap=None):
        """Les deux parois d'un tube entre a et b, de demi-hauteur h. gap : ouverture de l'entrée latérale dans la paroi du haut."""
        out = ""
        for s in (-1, 1):
            for x0, x1 in ([(a, gap[0]), (gap[1], b)] if gap and s < 0 else [(a, b)]):
                y0 = s * h if s > 0 else -h - t
                out += f"<path d='M{x0} {y0}H{x1}v{t}H{x0}z' style='fill:{role('body')};stroke:{role('engrave')}' stroke-width='.9'/>" + line("".join(f"M{x} {y0 + t}l4 {-t}" for x in range(int(x0) + 4, int(x1) - 4, 9)), "engrave", .4)
        return out

    def collar(u, h, w=16):
        """Bague moletée qui tient deux tubes."""
        return "".join(f"<path d='M{u - w / 2} {y}h{w}v13h{-w}z' style='fill:{role('body')};stroke:{role('engrave')}' stroke-width='1'/>" + line("".join(f"M{u - w / 2 + 3 + 3.3 * k:.1f} {y + 2}v9" for k in range(int(w / 3.3) - 1)), "engrave", .7) for y in (-h - 13, h))
    inside = "".join(f"<path d='M{a} {-h}H{b}V{h}H{a}z' style='fill:{role('shade')}' opacity='.5'/>" for a, b, h in ((LENS, STOP1, 100), (STOP1, STOP2, 76), (STOP2, 1040, 62)))
    sheen = "".join(f"<path d='M{a} {-h}H{b}v{.28 * h:.0f}H{a}z' style='fill:{role('body')}' opacity='.35'/>" for a, b, h in ((LENS, STOP1, 100), (STOP1, STOP2, 76), (STOP2, 1040, 62)))
    side = f"<path d='M{SIDE - 92} -109V-206H{SIDE + 92}V-109z' style='fill:{role('shade')}' opacity='.5'/>" + "".join(f"<path d='M{x} -109V-200h9V-109z' style='fill:{role('body')};stroke:{role('engrave')}' stroke-width='.9'/>" for x in (SIDE - 101, SIDE + 92)) + line("".join(f"M{x} {y}l9 -4" for x in (SIDE - 101, SIDE + 92) for y in range(-112, -196, -9)), "engrave", .4)
    glass = lambda u, h, b: f"<path d='M{u} {-h}Q{u + b} 0 {u} {h}Q{u - b} 0 {u} {-h}z' style='fill:{role('gc')};stroke:{role('gc')}' fill-opacity='.2' stroke-width='1'/>"
    hood = "".join(f"<path d='M{LENS - 34} {s * 122}L{LENS} {s * 112}v{-s * 12}H{LENS - 34}z' style='fill:{role('body')};stroke:{role('engrave')}' stroke-width='1'/>" for s in (-1, 1))
    # l'oculaire, puis l'œil de profil, comme sur une planche d'optique
    ocular = "".join(f"<path d='M1040 {s * 62}L1058 {s * 48}H1084L1096 {s * 58}V{s * 42}L1084 {s * 36}H1040z' style='fill:{role('body')};stroke:{role('engrave')}' stroke-width='1'/>" for s in (-1, 1)) + glass(1046, 58, 16)
    eye = (f"<g transform='translate({EYE} 0)'><path d='M2 -19C22 -38 58 -34 66 0C58 34 22 38 2 19C-5 10 -5 -10 2 -19z' style='fill:{role('cream')};stroke:{role('engrave')}' stroke-width='1.2'/><path d='M2 -19C-9 -11 -9 11 2 19' style='fill:none;stroke:{role('gc')}' stroke-width='2'/><path d='M8 -20Q14 0 8 20' style='fill:none;stroke:#17669F' stroke-width='4'/><path d='M9 -5v10' style='stroke:#0A1130' stroke-width='5'/>"
           + line("M-12 -30C10 -56 50 -54 78 -30M-10 32C14 50 44 50 64 38", "engrave", 1.6) + line("".join(f"M{-8 + 11 * k} {-34 - 4.5 * k + .62 * k * k:.0f}l{-13 + 1.6 * k:.0f} {-10 - k}" for k in range(6)), "engrave", 1.2) + "</g>")
    # trépied, derrière le tube
    foot = spot(744, 88)
    down = lambda x: f"M{foot[0] - 7:.0f} {foot[1]:.0f}L{x} 548H{x + 9}L{foot[0] + 7:.0f} {foot[1]:.0f}z"
    stand = "".join(solid(down(x), "body", .7) + line(down(x), "engrave", .7) for x in (foot[0] - 96, foot[0] - 3, foot[0] + 84)) + f"<circle cx='{foot[0]:.0f}' cy='{foot[1]:.0f}' r='15' style='fill:{role('body')};stroke:{role('engrave')}'/>" + f"<circle cx='{foot[0]:.0f}' cy='{foot[1]:.0f}' r='6' style='fill:none;stroke:{role('engrave')}'/>"
    field = "<circle r='104' style='fill:url(#g)'/>" + ring(104, "engrave", 1.2) + ring(109, "engrave", 5, ".28 .72", " pathLength='120'") + ring(114, "engrave", .8) + line("M-104 0H104M0 -104V104", "line", .6) + ring(60, "line", .6)
    return svg(*BOX[2:], f"<defs><radialGradient id='g' cx='.42' cy='.36' r='.75'><stop offset='0' style='stop-color:{role('plate')}'/><stop offset='1' style='stop-color:{role('rim')}'/></radialGradient></defs>{stand}<g transform='translate({OX} {OY}) rotate({TILT})'><g class='orbit' style='animation-duration:160s'>{field}</g>{side}{inside}{sheen}"
               + wall(LENS, STOP1, 100, gap=(SIDE - 92, SIDE + 92)) + wall(STOP1, STOP2, 76) + wall(STOP2, 1040, 62) + collar(STOP1, 98, 20) + collar(STOP2, 74, 18) + collar(LENS + 14, 106, 16) + hood + glass(LENS + 6, 100, 20) + ocular + eye + line(f"M-140 0H{EYE + 90}", "engrave", .5, " stroke-dasharray='14 4 2 4'") + "</g>")


def rays():
    return svg(*BOX[2:], f"<defs><clipPath id='b'><rect class='beam' x='0' y='-240' width='{EYE + 10}' height='480'/></clipPath></defs><g transform='translate({OX} {OY}) rotate({TILT})'>{_of('Champ')}{_of('Lumière')}</g>{_of('Repères')}", CHOICE)


def say(key, l1, l2, *rest):
    atlas.TEXTS.append((f"IV|{key}", l1, l2, *rest))


W26, W25, W0 = (walls(k) for k in ("S1 2026", "S1 2025 publié", "S1 2025 sans plus-value"))
_x = lambda k: fr(k / 10)
say("S1 2026", "Presque toute la lumière", "s'arrête en chemin", f"Sur {W26[0]} rayons entrés, {W26[-1]} atteignent l'œil. Le résultat courant", f"progresse pourtant : {_x(W26[0])}{NB}M€, contre {_x(W25[0])}{NB}M€ un an plus tôt.", f"Sans plus-value, le S1 2025 finissait à {_x(W0[-1])}{NB}M€ : 2026 fait mieux de {_x(W26[-1] - W0[-1])}{NB}M€.")
say("S1 2025 publié", "Une lumière venue", "d'une cession", f"La vente de Life Sciences CRO apporte {W25[1]} rayons, le courant {W25[0]}.", f"Elle couvre {_x(-W25[2] - W25[3])}{NB}M€ d'autres éléments, de financier, d'impôts et divers.", "Elle ne se répète pas en 2026.")
say("S1 2025 sans plus-value", "Sans la cession,", "l'œil est dans le noir", f"Les {W0[0]} rayons du courant sont tous arrêtés au premier diaphragme,", f"et il en manque {-W0[-1]} au bout : le semestre aurait perdu {_x(-W0[-1])}{NB}M€.", "Lecture hors plus-value, donnée par le communiqué.")

NET = "MAXX ( FILTER ( ALL ( Rayons ), Rayons[Lecture] = __r ), Rayons[Net] )"


def title():
    up = lambda k, t: f"<g class='up' style='animation-delay:{.1 * k:.1f}s'>{t}</g>"
    read = "".join(f" VAR __{c.lower()} = {atlas.row('Textes', '__k', c)}" for c in ("L1", "L2"))
    big = f'IF ( {NET} < 0, "{MINUS}", "" ) & {ciel.ONE.format(NET)}'
    hue = system.tone(f"{NET} < 0", "lost", "gold")
    return svg(440, 236, words(4, 16, "PLANCHE IV. CE QUI ATTEINT L'ŒIL", "cap sc", "muted") + up(1, words(3, 62, T("__l1"), "head s")) + up(2, words(3, 106, T("__l2"), "head s it"))
               + up(3, f"<text x='0' y='206' class='giga s' style='font-size:96px;fill:{hue}'>{T(big)}<tspan dx='10' class='s it' style='font-size:30px;letter-spacing:0'>M€</tspan></text>") + up(4, words(262, 190, "Résultat net du groupe", "body") + words(262, 209, T('IF ( __r = "S1 2026", "1er semestre 2026", "1er semestre 2025" )'), "body", "muted")), CHOICE + 'VAR __k = "IV|" & __r' + read)


def low():
    """Bas de planche : la conclusion et le choix à gauche, trois figures en marge à droite."""
    read = "".join(f" VAR __{c.lower()} = {atlas.row('Textes', '__k', c)}" for c in ("S1", "S2", "S3"))
    left = "".join(f"<g class='up' style='animation-delay:{.4 + .1 * i:.1f}s'>{words(4, 16 + 21 * i, T(f'__s{i + 1}'), 'body', 'ink' if i == 0 else 'muted')}</g>" for i in range(3))
    return svg(496, 136, left + atlas.tray(4, 88, 484, 44, "Régler la lunette sur un semestre"), CHOICE + 'VAR __k = "IV|" & __r' + read)


def margin():
    halves = sorted(data.HALVES)
    out, w = "", 244
    short = lambda h: h[2:4] + NB + h[5:]
    out += figure(0, 4, w, 1, "Le courant par segment", "en M€ par semestre, cercle vide : calculé")
    x, y = lambda i: 20 + 51 * i, lambda v: 140 - 8.8 * v
    out += line(f"M0 {y(0):.0f}H{w}", "engrave", .7)
    for seg, hue, dx in (("Grands Comptes", "gc", -8), ("Mid-Market", "mm", 9)):
        for i, h in enumerate(halves):
            v = data.HALVES[h][seg][1]
            empty = h.endswith("S2")
            out += line(f"M{x(i) + dx} {y(0):.0f}V{y(v):.0f}", hue, 1.2) + f"<circle class='pop' cx='{x(i) + dx}' cy='{y(v):.0f}' r='4' style='fill:{role('canvas' if empty else hue)};stroke:{role(hue)};animation-delay:{.1 * i:.1f}s' stroke-width='1.3'/>" + (words(x(i) + dx - 9, f"{y(v) + 5:.0f}", fr(v), "cap", hue, True, "end") if v < 0 else words(x(i) + dx + (-3 if dx < 0 else 3), f"{y(v) - 9:.0f}", fr(v), "cap", hue, True, "middle"))
    out += "".join(words(x(i), 180, short(h), "cap", "muted", anchor="middle") for i, h in enumerate(halves))
    out += f"<circle cx='4' cy='195' r='3.6' style='fill:{role('gc')}'/>" + words(12, 199, "Grands Comptes", "cap", "muted") + f"<circle cx='114' cy='195' r='3.6' style='fill:{role('mm')}'/>" + words(122, 199, "Mid-Market", "cap", "muted")
    g = 288
    out += f"<g transform='translate({g} 0)'>" + figure(0, 4, w, 2, "Dette et trésorerie", "en M€, fin de période")
    x, y = lambda i: 22 + 66 * i, lambda v: 160 - 4.2 * (v - 30)
    cash = [(x(i), y(c[2])) for i, c in enumerate(data.CASH)]
    debt = [(x(i), y(c[1])) for i, c in enumerate(data.CASH) if c[1]]
    out += curve(debt[:2], ["", ""], "epm", dashed=True) + curve(debt[1:], [fr(data.CASH[2][1]), fr(data.CASH[3][1])], "epm", below=(0,)) + curve(debt[:1], [fr(data.CASH[0][1])], "epm", below=(0,)) + curve(cash, [fr(c[2]) for c in data.CASH], "gc", below=(3,))
    out += "".join(words(x(i), 180, c[0].replace("20", ""), "cap", "muted", anchor="middle") for i, c in enumerate(data.CASH))
    out += f"<circle cx='4' cy='195' r='3.6' style='fill:{role('epm')}'/>" + words(12, 199, "dette nette", "cap", "muted") + f"<circle cx='88' cy='195' r='3.6' style='fill:{role('gc')}'/>" + words(96, 199, "trésorerie nette des découverts", "cap", "muted") + "</g>"
    out += f"<g transform='translate({2 * g} 0)'>" + figure(0, 4, w, 3, "La marge courante", "en % du chiffre d'affaires, calculé")
    years = list(data.HISTORY.items())
    x, y = lambda i: 14 + 31 * i, lambda v: 160 - 19 * (v - 1)
    margins = [100 * b / a for _, (a, b) in years]
    out += line("".join(f"M0 {y(v)}H{w}" for v in (2, 4)), "line", .6) + curve([(x(i), y(v)) for i, v in enumerate(margins)], [fr(v) for v in margins], "ink", below=(1,))
    out += "".join(words(x(i), 180, k, "cap", "muted", anchor="middle") for i, (k, _) in enumerate(years)) + words(0, 199, "Années telles que publiées à l'origine.", "cap", "muted") + "</g>"
    return svg(2 * g + w, 204, out)


SOURCE = svg(1352, 24, words(0, 14, "Sources : communiqués de résultats semestriels et annuels de Keyrus. Dette nette de juin 2025 non publiée. Dette et trésorerie n'ont pas la même définition. Tubes et œil : décor.", "cap", "muted"))
CARDS = {"Card lunette": tube(), "Card lumière": rays(), "Card titre lunette": title(), "Card conclusion lunette": low(), "Card marge lunette": margin(), "Card source lunette": SOURCE}

MARCHES = ["1. Courant", "2. Plus-value", "3. Autres éléments", "4. Financier, impôts", "5. Résultat net"]
ETAPES = ([("Étape", "string"), ("A", "double"), ("B", "double"), ("C", "double")], [(m, walls("S1 2026")[i] / 10, walls("S1 2025 publié")[i] / 10, walls("S1 2025 sans plus-value")[i] / 10) for i, m in enumerate(MARCHES)])


def page(b, grid):
    q, n = atlas.start(b, atlas.TABS[3], grid)
    show = lambda name, at_, alt: atlas.picture(b, q, name, at_, alt, 0)
    show("Card lunette", BOX, "Une lunette astronomique en coupe, pointée sur le ciel du groupe")
    show("Card lumière", BOX, "Les rayons, un pour cent mille euros : ceux qui entrent, ceux qui s'arrêtent, ceux qui arrivent")
    show("Card titre lunette", (948, 92, 440, 236), "La réponse et le résultat net")
    show("Card conclusion lunette", (40, 504, 496, 136), "La conclusion et le choix du semestre")
    show("Card marge lunette", (572, 648, 820, 204), "Résultat courant par segment, dette et trésorerie, marge courante")
    show("Card source lunette", (44, 852, 1352, 24), "Sources et conventions")
    atlas.pick(b, q, "lecture", (48, 596, 476, 36), "Rayons", "Lecture", DEFAULT, count=3, size=9)
    n.table("etapes", (44, 656, 484, 188), [(b.projection("Column", "Etapes", "Étape"), "En M€", 172, {"left": True}), (b.measure("S1 2026 (M€)"), "S1 2026", 80), (b.measure("S1 2025 (M€)"), "S1 2025", 80), (b.measure("S1 2025 hors plus-value (M€)"), "sans plus-value", 120)], (b.projection("Column", "Etapes", "Étape"), "Ascending"), "Du résultat courant au résultat net, pour les trois lectures")
    atlas.ledger(b, q, 4)
    atlas.finish(b, q, n)
    return q
