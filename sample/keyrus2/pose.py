"""Planche II, Opérations. Comment les achats et les ventes d'activités ont-ils changé le groupe ?

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
Qu'est-ce qui est parti, entré, resté entre deux semestres ? | une photographie en pose longue : douze mois de traînées d'étoiles autour du pôle, sur un cadran de vingt-quatre mois |
une traînée, un million d'euros de ventes du semestre ; dans un amas, une étoile vaut un million de ventes annuelles | un flux allume ses traînées ; une opération allume son amas à son mois et ouvre sa fiche | tableau des huit opérations

Le départ d'une traînée dans le semestre et son rayon sont schématiques. Les neuf sorties sont un effet net : aucune n'est attribuée à une société.
"""
import math

import system
from system import N, S, role, svg, words

import atlas
import ciel
import data
from atlas import NB, cluster, dots, fr, limb, p, path, polar, ring  # noqa: F401
from ciel import line, solid

BOX, CX, CY, R = (520, 92, 872, 768), 376, 396, 300
MONTH = 11.25  # degrés par mois : deux ans sur trois quarts de tour, janvier 2025 à neuf heures
at = lambda month: 180 + MONTH * month
LANES, RIM = (82, 226), (233, 288)  # couloirs de ce qui reste, puis de ce qui sort et entre
STAY = {a: ciel.COUNT[a] - ciel.NEW[a] for a in ciel.ACTS}
GONE, COME = round(-data.SCOPE), sum(ciel.NEW.values())
DEALS = data.DEALS
month_of = lambda d: (d[3] // 100 - 2025) * 12 + d[3] % 100 - .5
pole = lambda r, a: f"{polar(r, a)[0]:.0f} {polar(r, a)[1]:.0f}"
OUT, IN, BASE = (f[0] for f in data.FLOWS)


def trails():
    """Une traînée par million d'euros. Les couloirs du socle sont mêlés, comme sur une vraie photographie ; sorties et entrées se partagent le bord."""
    kept, tint = sum(STAY.values()), {ciel.GC: "gc", ciel.MM: "mm", ciel.EPM: "epm"}
    names = [a for a in ciel.ACTS for _ in range(STAY[a])]
    lines, ends = {k: "" for k in (*ciel.ACTS, OUT, IN)}, {k: [] for k in (*ciel.ACTS, OUT, IN)}
    for lane in range(kept):
        name, r, begin = names[(lane * 79) % kept], LANES[0] + (LANES[1] - LANES[0]) * (lane + .5) / kept, 5.5 * ((lane * 47) % 101) / 100
        lines[name] += f"<path pathLength='100' d='M{pole(r, at(begin))}A{r:.1f} {r:.1f} 0 0 1 {pole(r, at(begin + 12))}'/>"
        ends[name].append(polar(r, at(begin + 12)))
    bend = lambda r, a, side: pole(r / math.cos(math.radians(13)), a + 13 * side)  # la traînée quitte son cercle par la tangente
    for k in range(GONE):
        r, a, turn = RIM[0] + 6 * k, at(.3 + (k * 4 % 9) * .5), at(8.6 - .42 * k)
        lines[OUT] += f"<path pathLength='100' d='M{pole(r, a)}A{r} {r} 0 0 1 {pole(r, turn)}Q{bend(r, turn, 1)} {pole(R + 9, turn + 26)}'/>"
        ends[OUT].append(polar(R + 9, turn + 26))
    for k in range(COME):
        r, z, turn = RIM[0] + 3 + 6 * k, at(16 + (k * 4 % 9) * .17), at(13.2 + .24 * k)
        lines[IN] += f"<path pathLength='100' d='M{pole(R + 9, turn - 26)}Q{bend(r, turn, -1)} {pole(r, turn)}A{r} {r} 0 0 1 {pole(r, z)}'/>"
        ends[IN].append(polar(r, z))
    late = lambda t: f"<g class='fade' style='animation-delay:2s'>{t}</g>"
    stay = "".join(f"<g class='tr' style='stroke:{role(tint[a])}' opacity='.8'>{lines[a]}</g>" + late(dots(ends[a], 3.6, tint[a])) for a in ciel.ACTS)
    thick = lambda name, c: f"<g class='tr' style='stroke:{role(c)}'>{lines[name].replace('<path ', chr(60) + 'path style=' + chr(39) + 'stroke-width:1.9;animation-delay:.9s' + chr(39) + ' ')}</g>"
    hollow = "".join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4'/>" for x, y in ends[OUT])
    return [(BASE, stay), (OUT, thick(OUT, "lost") + late(f"<g style='fill:{role('canvas')};stroke:{role('lost')}' stroke-width='1.4'>{hollow}</g>")), (IN, thick(IN, "gold") + late(dots(ends[IN], 6.5, "gold")))]


def swarm(k, d):
    """Amas d'une opération : une étoile par million de ventes annuelles, pleine pour un achat, vide pour une vente, un cercle pointillé quand rien n'est publié."""
    name, kind, date, _, _, _, _, sales, _ = d
    a, hue = at(month_of(d)), "gold" if kind == "Acquisitions" else "lost"
    x, y = polar(R + 50 + (8 if sales and sales > 20 else 0), a)
    n = round(sales) if sales else 0
    wide = 4.5 * math.sqrt(n + 1) + 6 if n else 12
    right = math.cos(math.radians(a)) > 0
    marks = "".join(f"<circle class='pop' cx='{u:.1f}' cy='{v:.1f}' r='{1.9 if kind == 'Acquisitions' else 1.6}' style='animation-delay:{1.2 + .02 * i:.2f}s'/>" for i, (u, v) in enumerate(cluster(n, 4.5)))
    body = f"<g style='{'fill:' + role(hue) if kind == 'Acquisitions' else 'fill:none;stroke:' + role(hue)}' stroke-width='1.2'>{marks}</g>" if n else f"<circle r='9' style='fill:none;stroke:{role(hue)}' stroke-width='1.3' stroke-dasharray='3 3'/>"
    foot, tx = polar(R + 18, a), (wide + 9) * (1 if right else -1)
    amount = f"{fr(sales)}{NB}M€ par an" if sales else "non publié"
    return (path([foot, polar(math.hypot(x, y) - wide + 4, a)]), f"<g transform='translate({x:.0f} {y:.0f})'>{body}" + words(f"{tx:.0f}", -1, f"<tspan class='it' style='fill:{role('muted')}'>{k}</tspan> {name.replace('&', '&amp;')}", "lead s", hue, anchor="start" if right else "end")
            + words(f"{tx:.0f}", 14, f"{date}, {amount}", "cap", "muted", anchor="start" if right else "end") + "</g>", p(x, y), f"{wide:.0f}")


def hand(d):
    """L'aiguille du cadran, du pôle au mois de l'opération."""
    a = at(month_of(d))
    return f"<g class='fade' style='animation-delay:.2s'><path d='M{pole(12, a - 8)}L{pole(R + 16, a)}L{pole(12, a + 8)}z' style='fill:{role('ink')}' opacity='.9'/><circle r='9' style='fill:{role('rim')};stroke:{role('ink')}' stroke-width='1.2'/><circle r='3.4' style='fill:{role('ink')}'/></g>"


POSES = ([("Flux", "string"), ("Rang", "int64"), ("Dessin", "string")], [(f, i, t) for i, (f, t) in enumerate(trails(), 1)])
AMAS = ([("Rang", "int64"), ("Fil", "string"), ("Dessin", "string"), ("Lieu", "string"), ("Rayon", "string"), ("Aiguille", "string")], [(k, *swarm(k, d), hand(d)) for k, d in enumerate(DEALS, 1)])
OPERATIONS = ([*data.TABLES["Operation"][0], ("Opération", "string"), ("Rang", "int64")], [(*r, f"{k}. {r[0]}", k) for k, r in enumerate(data.TABLES["Operation"][1], 1)])

CHOICE = 'VAR __f = SELECTEDVALUE ( Flux[Flux], "" ) VAR __d = IF ( COUNTROWS ( VALUES ( Operation[Opération] ) ) = 1, SUM ( Operation[Rang] ), 0 ) '


def dial():
    """Fond : le disque, les deux semestres comparés, les mois du cadran, l'étoile du pôle."""
    wedge = lambda a, b, r: f"M0 0L{pole(r, a)}A{r} {r} 0 0 1 {pole(r, b)}z"
    months = "".join(path([polar(R, at(m)), polar(R + (16 if m % 6 == 0 else 9), at(m))]) for m in range(25))
    names = "".join(f"<text transform='rotate({at(m + .5) + 90:.1f}) translate(0 {-R - 4})' text-anchor='middle' class='cap s' style='fill:{role('muted')}'>{'JFMAMJJASOND'[m % 12]}</text>" for m in range(24))
    rim = lambda r, w: f"<path d='M{pole(r, 180)}A{r} {r} 0 1 1 {pole(r, 90)}' stroke-width='{w}' style='fill:none;stroke:{role('engrave')}'/>"
    return svg(*BOX[2:], f"<defs><radialGradient id='g' cx='.42' cy='.36' r='.75'><stop offset='0' style='stop-color:{role('plate')}'/><stop offset='1' style='stop-color:{role('rim')}'/></radialGradient></defs><g transform='translate({CX} {CY})'><circle r='{R}' fill='url(#g)'/>"
               + solid(wedge(at(0), at(6), R) + wedge(at(12), at(18), R), "engrave", .13) + line("".join(path([(0, 0), polar(R, at(m))]) for m in range(0, 25, 3)), "line", .6)
               + "".join(ring(r, "line", .5) for r in (74, 146, 218)) + rim(R, 1.2) + rim(R + 18, .7) + f"<path d='M{pole(R, 90)}A{R} {R} 0 0 1 {pole(R, 180)}' stroke-width='.8' stroke-dasharray='2 5' style='fill:none;stroke:{role('engrave')}'/>" + line(months, "engrave", .9) + names + words(-R + 8, 20, "1er semestre 2025", "small s it")
               + f"<g class='orbit' style='animation-duration:90s'><path d='M0 -40V40M-40 0H40M-22 -22L22 22M-22 22L22 -22' style='stroke:{role('engrave')}' stroke-width='.7'/></g><circle r='4' class='wink' style='fill:{role('ink')}'/></g>")


def exposure():
    """Les traînées, par flux."""
    lit = "IF ( __f = \"\", IF ( __d > 0, 0.45, 1 ), IF ( Poses[Flux] = __f, 1, 0.13 ) )"
    q = "'"
    body = S(f'CONCATENATEX ( ALL ( Poses ), {system.text(f"<g opacity={q}" + N(lit) + f"{q}>" + S("Poses[Dessin]") + "</g>")}, "", Poses[Rang], ASC )')
    return svg(*BOX[2:], f"<g transform='translate({CX} {CY})'>{body}</g>", CHOICE)


def swarms():
    """Huit amas, et les ventes publiées dans la moitié du cadran que les traînées laissent vide."""
    near, q = f'IF ( __d = Amas[Rang] || __d = 0 && ( __f = "" || __f = "{OUT}" ), 1, 0.24 )', "'"
    body = S(f'CONCATENATEX ( ALL ( Amas ), {system.text(f"<g class={q}fade{q}><g opacity={q}" + N(near) + f"{q}><path d={q}" + S("Amas[Fil]") + f"{q} style={q}stroke:{role('engrave')}{q}/>" + S("Amas[Dessin]") + "</g></g>")}, "", Amas[Rang], ASC )')
    body += S(f'CONCATENATEX ( FILTER ( ALL ( Amas ), Amas[Rang] = __d ), {system.text(S("Amas[Aiguille]") + f"<g style={q}transform:translate(" + S("Amas[Lieu]") + f"){q}><circle r={q}" + S("Amas[Rayon]") + f"{q} style={q}fill:none;stroke:{role('ink')}{q} stroke-width={q}1.2{q}/><circle class={q}ping{q} r={q}" + S("Amas[Rayon]") + f"{q} style={q}fill:none;stroke:{role('ink')}{q} stroke-width={q}.6{q}/></g>")}, "" )')
    sold, bought = (sum(d[7] or 0 for d in DEALS if d[1] == k) for k in ("Cessions", "Acquisitions"))
    cell = lambda k: (-104 + 13 * (k % 17), 0)
    rows = lambda n, y, hue, full: "".join(f"<circle cx='{cell(k)[0]}' cy='{y + 13 * (k // 17)}' r='{3 if full else 2.8}'/>" for k in range(n))
    foot = (words(0, 78, "Les ventes annuelles publiées", "lead s it", anchor="middle") + words(-109, 104, "Cédées", "small") + words(109, 104, f"{fr(sold)}{NB}M€", "lead s", "lost", anchor="end") + f"<g style='fill:none;stroke:{role('lost')}' stroke-width='1.2'>{rows(round(sold), 120, 'lost', False)}</g>"
            + words(-109, 162, "Acquises", "small") + words(109, 162, f"{fr(bought)}{NB}M€", "lead s", "gold", anchor="end") + f"<g style='fill:{role('gold')}'>{rows(round(bought), 178, 'gold', True)}</g>"
            + words(0, 216, "Une étoile, un million d'euros par an.", "cap", "muted", anchor="middle") + words(0, 231, "Quatre montants non publiés.", "cap", "muted", anchor="middle"))
    legend = words(-372, 290, "Une traînée, un million d'euros", "small s it") + "".join(f"<circle cx='-368' cy='{304 + 16 * i}' r='3.6' style='fill:{role(c)}'/>" + words(-358, 308 + 16 * i, f"{t}, {STAY[a]}", "cap", "muted") for i, (c, t, a) in enumerate((("gc", "Grands Comptes hors EPM", ciel.GC), ("mm", "Mid-Market", ciel.MM), ("epm", "Pilotage EPM", ciel.EPM))))
    half = f"<g transform='rotate({at(18):.1f})' style='paint-order:stroke;stroke:{role('rim')};stroke-width:5'>{words(R - 8, 18, '1er semestre 2026', 'small s it', anchor='end')}</g>"  # au-dessus de l'aiguille
    return svg(*BOX[2:], f"<g transform='translate({CX} {CY})'>{body}{foot}{half}{legend}</g>", CHOICE)


def say(key, l1, l2, *rest):
    atlas.TEXTS.append(("II|" + key, l1, l2, *rest))


say("", "Le total tient,", "le groupe a changé", f"{ciel._g(data.GROWTH['Groupe'][0])} en un an, {ciel._g(data.GROWTH['Groupe'][1])} à périmètre et change constants.", "Pose de douze mois, du 1er semestre 2025", f"au 1er semestre 2026 : {sum(STAY.values())} traînées continuent.")
say(OUT, "Le périmètre", "se resserre", "Effet net des cessions et des acquisitions", f"entre les deux semestres. {GONE} traînées quittent le disque :", "un solde, que le communiqué ne détaille pas par société.")
say(IN, "La croissance", "prend le relais", f"{ciel._g(data.GROWTH['Groupe'][1])} en organique. Montant calculé :", f"{fr(ciel.TOTAL)} moins {fr(data.BASE)}{NB}M€. {COME} traînées entrent", "dans le disque, hors effet de périmètre et de change.")
say(BASE, "Le socle", "comparable", "Le 1er semestre 2025 ramené au périmètre", f"et au change de 2026 : {fr(data.PUBLISHED['2025 S1']['Groupe'][0])} moins {fr(-data.SCOPE)},", f"plus {fr(data.FX)} de change, en M€.")
for k, (name, kind, date, _, buyer, land, trade, sales, note) in enumerate(DEALS, 1):
    sold = kind == "Cessions"
    note = "Ventes annuelles publiées, montant approché." if note == "environ" else f"Ventes annuelles publiées ({note})." if sales and note != "annuel" else "Ventes annuelles publiées." if sales else "Le montant des ventes n'est pas publié."
    say(f"D{k}", name.replace("&", "&amp;") if False else name, f"{'cédée' if sold else 'acquise'} en {date}", f"{trade}. {land}.", f"Repreneur : {buyer}." if sold else "Entrée dans le groupe.", note)

_flow = "MAXX ( FILTER ( ALL ( Flux ), Flux[Flux] = __f ), Flux[Montant] )"
_sale = "MAXX ( FILTER ( ALL ( Operation ), Operation[Rang] = __d ), Operation[CA annuel] )"
BIG = (f'IF ( __d > 0, IF ( ISBLANK ( {_sale} ), "n. p.", {ciel.ONE.format(_sale)} ), IF ( __f = "", "{fr(data.GROWTH["Groupe"][0])}", IF ( __f = "{BASE}", "", IF ( {_flow} < 0, "{atlas.MINUS}", "+" ) ) & {ciel.ONE.format(_flow)} ) )')
UNIT = f'IF ( __d > 0, IF ( ISBLANK ( {_sale} ), "", "M€ par an" ), IF ( __f = "", "%", "M€" ) )'
HUE = S(f'IF ( __d > 0, IF ( MAXX ( FILTER ( ALL ( Operation ), Operation[Rang] = __d ), Operation[Sens] ) = "Cessions", "{role("lost")}", "{role("gold")}" ), SWITCH ( __f, "{OUT}", "{role("lost")}", "{IN}", "{role("gold")}", "{role("ink")}" ) )')
TRAYS = atlas.tray(4, 326, 448, 44, "Suivre un flux, ou le relâcher") + atlas.tray(4, 406, 448, 128, "Ouvrir une opération, dans l'ordre des dates")
SOURCE = svg(1352, 24, words(0, 14, "Sources : communiqués du 23/06/2025 au 09/11/2026. inlumi et Agence Digitale : arrondis. Ventes annuelles, à ne pas comparer au semestre. Départ et rayon des traînées schématiques.", "cap", "muted"))
CARDS = {"Card cadran": dial(), "Card pose": exposure(), "Card amas": swarms(), "Card lecture pose": atlas.reading(470, 560, 4, 16, "PLANCHE II. CE QUE LES OPÉRATIONS ONT CHANGÉ", 'IF ( __d > 0, "II|D" & __d, "II|" & __f )', BIG, UNIT, HUE, TRAYS, CHOICE, size=92, gap=88), "Card source pose": SOURCE}


def page(b, grid):
    q, n = atlas.start(b, atlas.TABS[1], grid)
    show = lambda name, at_, alt: atlas.picture(b, q, name, at_, alt, 0)
    show("Card cadran", BOX, "Cadran de vingt-quatre mois, de janvier 2025 à décembre 2026")
    show("Card pose", BOX, "Pose longue : une traînée par million d'euros")
    show("Card amas", BOX, "Huit amas, un par opération, une étoile par million de ventes annuelles")
    show("Card lecture pose", (40, 92, 470, 560), "La réponse, le chiffre et les choix")
    show("Card source pose", (44, 852, 1352, 24), "Sources et conventions")
    col = lambda c: b.projection("Column", "Operation", c)
    flow = atlas.pick(b, q, "flux", (48, 422, 440, 36), "Flux", "Flux", count=3)
    deal = atlas.pick(b, q, "operation", (48, 502, 440, 120), "Operation", "Opération", count=2, rows=4, size=9)
    n.table("operations", (44, 644, 448, 204), [(col("Mois"), "Mois", 66, {"left": True}), (col("Société"), "Société", 140, {"left": True, "color": "Color sens"}), (col("Métier"), "Métier", 172, {"left": True}), (b.measure("CA publié"), "M€ par an", 70)], (col("Mois"), "Ascending"), "Les huit opérations, avec leurs ventes annuelles publiées")
    atlas.ledger(b, q, 0)
    q.interactions += [(deal, q.visuals[-1]["name"]), (flow, q.visuals[-1]["name"])]
    atlas.finish(b, q, n)
    return q
