"""Centrale : les six unités de Jorf Lasfar. Sur chaque toit, les jours d'arrêt publiés, à l'échelle : un étage, cinq jours."""
from blocs import cube, dot, floors, head, plate, prism, tray
from commun import dec, num, ring as orbit, volt
from data import PERIODS
from site_iso import at_iso, block, ground, steam, tank, tile
from system import N, S, T, box, icon, line, role, svg, text, when, words

HERO, Z = (24, 72, 1010, 552), 1.02
SX, SY = 412 - 985 * Z, 206 - 172 * Z
DAY, LONG, WIDE = 3.2, 11.8, 5.1  # hauteur d'un jour, longueur et largeur du terrain
left = lambda u: .35 + 1.88 * (u - 1)  # bord gauche d'une unité
roof = lambda u: 66 if u < 5 else 80
on = lambda i, j, h=0: (round(SX + Z * at_iso(i, j, h)[0]), round(SY + Z * at_iso(i, j, h)[1]))
at_unit = lambda u: f"FILTER ( ALL ( Arrets ), Arrets[Période] = __p && Arrets[Unité] = {u} )"
NO_STOP = "ISBLANK ( COUNTROWS ( FILTER ( ALL ( Arrets ), Arrets[Période] = __p ) ) )"
CHOICE = "VAR __p = [Période choisie] "
share = lambda measure: f"CALCULATE ( [{measure}], Periodes[Période] = __p )"


def plant():
    """Le terrain, la vapeur, les chaudières et les salles des turbines. Aucun choix ne le redessine."""
    art = tile(0, 0, LONG, WIDE, 14)
    art += "".join(tank(i, .5, .17, 132, "ice") + steam(i, .5, 132, 3, 8).replace(role("white"), role("puff")) for i in (2.1, 5.86, 9.62))
    for u in range(1, 7):
        i = left(u)
        art += block(i, 1.3, 1.35, 1.35, roof(u), "coal") + block(i, 2.95, 1.35, 1.35, 22, "shell")
        lamp = lambda k, i=i: "{:.0f} {:.0f}".format(*at_iso(i + .15 + .4 * k, 4.3, 8))
        art += "".join(f"<path d='M{lamp(k)}l9 4.5v6l-9 -4.5z' style='fill:{role('lamp')}'/>" for k in range(3))
    grid = ground((.2, 4.72), (LONG, 4.72))
    art += f"<path d='{grid}' style='fill:none;stroke:{role('lamp')}' stroke-width='3' opacity='.5'/>{volt(grid, 11, 4, 'accent-strong')}"
    return svg(HERO[2], HERO[3], f"""<defs><radialGradient id='h'><stop offset='0' style='stop-color:{role('halo')};stop-opacity:.55'/><stop offset='1' style='stop-color:{role('halo')};stop-opacity:0'/></radialGradient></defs><ellipse cx='500' cy='330' rx='500' ry='210' fill='url(#h)'/>
<g transform='translate(520 340) scale(1 .5)' style='fill:none;stroke:{role('motif')}' opacity='.1'>{orbit(410, 16, '46 4 46 4', 160)}{orbit(378, 1.5, '1 1', 220, True)}</g><g transform='translate({SX:.1f} {SY:.1f}) scale({Z})'>{art}</g>""")


def stops():
    """Une colonne de jours sur chaque unité arrêtée, son étiquette, et la disponibilité des deux groupes le long du terrain."""
    variables, art = CHOICE, ""
    for u in range(1, 7):
        variables += f"VAR __s{u} = MAXX ( {at_unit(u)}, Arrets[Nature] ) VAR __d{u} = SUMX ( {at_unit(u)}, Arrets[Durée] ) "
        halt, hue = f"NOT ISBLANK ( __s{u} )", S(f'IF ( __s{u} = "Révision mineure", "work", "gas" )')
        i = left(u)
        (x, y), (px, py) = on(i + 1.05, 2.35, roof(u)), on(i + .675, 1.975, roof(u))
        tall = f"( {DAY} * IF ( ISBLANK ( __d{u} ), 5, __d{u} ) )"
        a, b = on(i - .12, 4.45), on(i + 1.47, 4.45)
        ring = f"<path d='M{a[0]} {a[1]}L{b[0]} {b[1]}' style='stroke:{role(hue)}' stroke-width='6' stroke-linecap='round'/>"
        tx, ty = px - (64 if u % 2 == 0 else 18), py - round(25 * DAY) - 42 + (0, 0, 0, 0, 0, 13, 10)[u]  # une cheminée à droite des unités paires, des toits plus hauts pour 5 et 6
        days = f'IF ( ISBLANK ( __d{u} ), "non publiée", "" & __d{u} & " jours" )'
        pill = (f"<path d='M{px} {ty + 24}V{N(f'{py} - {tall}')}' style='stroke:{role('muted')}'/><rect x='{tx}' y='{ty + 2}' width='78' height='24' rx='9' style='fill:{role('shade')}' opacity='.13'/><rect x='{tx}' y='{ty}' width='78' height='24' rx='9' style='fill:{role('surface')};stroke:{role(hue)}'/>"
                + words(tx + 39, ty + 16, T(days), "small", "ink", True, "middle") + dot(px, N(f"{py} - {tall}")))
        art += when(halt, f"<g class='fade' style='animation-delay:{.1 * u:.1f}s'>{ring}</g><g transform='translate({x} {y})'><g class='rise' style='animation-delay:{.1 * u:.1f}s'>{S(f'IF ( ISBLANK ( __d{u} ), {text(prism(15, tall, hue, "plan"))}, {text(prism(15, tall, hue, "solid", "j"))} )')}</g></g><g class='fade' style='animation-delay:{.5 + .1 * u:.1f}s'>{pill}</g>")
        cx, cy = on(i + .675, 3.62, 22)
        art += f"<circle cx='{cx}' cy='{cy}' r='11' style='fill:{role('surface')};stroke:{role('plate-line')}'/><text x='{cx}' y='{cy + 5}' text-anchor='middle' class='lead b'>{u}</text>"

    def group(first, last, name, size, measure):
        a, b = on(left(first), WIDE + .55), on(left(last) + 1.35, WIDE + .55)
        mx, my = (a[0] + b[0]) // 2, (a[1] + b[1]) // 2
        return (f"<path d='M{a[0] + 8} {a[1] - 4}L{a[0]} {a[1]}L{b[0]} {b[1]}L{b[0] + 8} {b[1] - 4}M{mx} {my}h-50' style='fill:none;stroke:{role('muted')}' stroke-width='1.4'/>"
                + words(mx - 58, my - 14, name, "small", "muted", anchor="end") + f"<text x='{mx - 58}' y='{my + 18}' text-anchor='end' class='num'>{T(dec(share(measure)))}<tspan dx='4' class='lead'>%</tspan></text>" + words(mx - 58, my + 36, size, "cap", "muted", anchor="end"))
    art += group(1, 4, "Unités 1 à 4, disponibles", "du temps, pour 1 356 MW", "Disponibilité 1 à 4") + group(5, 6, "Unités 5 et 6, disponibles", "du temps, pour 700 MW", "Disponibilité 5 et 6")
    answer = f'"Disponible " & {dec(share("Disponibilité"))} & " % du temps, " & IF ( __p = "S1 2026", "au 1er semestre 2026", "en " & __p )'
    legend = "".join(cube(x, 72, 8, hue, "solid") + words(x + 14, 71, name, "small", "muted") for x, hue, name in ((724, "work", "Révision mineure"), (862, "gas", "Inspection")))
    end = on(LONG, 4.72)
    art += f"<path d='M{end[0]} {end[1]}h52' style='stroke:{role('muted')}'/>{dot(end[0], end[1])}<text x='{end[0] + 62}' y='{end[1] - 2}' class='title'>{T(num(share('Production')))}<tspan dx='4' class='small'>GWh</tspan></text>" + words(end[0] + 62, end[1] + 15, "produits", "cap", "muted")
    none = when(NO_STOP, f"<g class='fade'>{box(690, 148, 226, 44, 'surface', 'control')}{icon('info', 702, 161, 18, 'accent-strong')}{words(728, 167, 'Aucun arrêt publié', 'small', 'ink', True)}{words(728, 182, 'pour cette année', 'cap', 'muted')}</g>")
    return svg(HERO[2], HERO[3], f"<defs>{floors('j', 5 * DAY)}</defs>{tray(690, 0, 320, 44)}<g class='up'>{words(4, 32, T(answer), 'head')}</g>" + words(5, 54, "Jorf Lasfar. Sur les toits, les jours d'arrêt : 1 étage = 5 jours. En pointillé : durée non publiée.", "small", "muted") + legend + art + none, variables)


# Les cartes ------------------------------------------------------------------------------
GOAL_CARD, MADE_CARD, LIST_CARD, STOP_CARD = (1050, 72, 366, 552), (24, 640, 452, 236), (492, 640, 542, 236), (1050, 640, 366, 236)


def goal():
    """Un seul levier. Cent cubes : le temps où la centrale tourne, ce que l'objectif ajoute, le reste à l'arrêt."""
    w, h = GOAL_CARD[2:]
    variables = CHOICE + f"VAR __o = [Objectif choisi] VAR __a = {share('Disponibilité')} VAR __g = {share('GWh gagnés')} VAR __j = {share('Jours gagnés')} VAR __n = ROUND ( __a, 0 ) "
    shapes = "".join(f"<g id='{key}'>{prism(11, '11', hue, kind)}</g>" for key, hue, kind in (("c1", "coal", "solid"), ("c2", "green", "plan")))
    shapes += f"<g id='c3'><path d='M0 0l-11 -5.5l11 -5.5l11 5.5z' style='fill:none;stroke:{role('subtle')}' stroke-dasharray='2 2'/></g>"
    cubes = S(f"CONCATENATEX ( GENERATESERIES ( 0, 99, 1 ), {text('<use href=' + chr(39) + '#c{{s: IF ( [Value] < __n, 1, IF ( [Value] < __o, 2, 3 ) )}}' + chr(39) + ' transform=' + chr(39) + 'translate({{n: 34 + 33 * MOD ( [Value], 10 )}} {{n: 198 + 18 * INT ( DIVIDE ( [Value], 10 ) )}})' + chr(39) + '/>')}, \"\" )")
    body = (f"<defs>{shapes}</defs>" + plate(0, 0, w, h) + head(20, 34, "Et si on visait plus haut", "target") + words(20, 56, "Disponibilité visée, en %", "cap", "muted") + tray(20, 70, w - 40, 48)
            + words(20, 148, "100 cubes = 100 % du temps, arrondi", "cap", "muted") + cubes
            + "".join(f"<use href='#{k}' transform='translate({x} 400) scale(.7)'/>" + words(x + 14, 399, name, "small", "muted") for k, x, name in (("c1", 32, "en marche"), ("c2", 134, "à gagner"), ("c3", 232, "à l'arrêt")))
            + line(20, 420, w - 20, 420) + f"<g class='up'>{words(19, 464, T('"+" & ' + num('__g') + ' & " GWh"'), 'num', 'green-ink')}</g>" + words(20, 488, T(f'"soit " & {dec("__j")} & " jours de marche de plus par unité"'), "body", "ink") + words(20, 526, "Calcul : même production par point de disponibilité.", "cap", "muted"))
    return svg(w, h + 8, body, variables)


def made():
    """La production de chaque période, depuis zéro. Le semestre reste à part : six mois ne se comparent pas à douze."""
    w, h = MADE_CARD[2:]
    top = max(p[5] for p in PERIODS)
    bars = ""
    for k, p in enumerate(PERIODS):
        x, value, lit = 64 + 80 * k, f"SUMX ( FILTER ( ALL ( Periodes ), Periodes[Rang] = {k} ), Periodes[GWh] )", f'__p = "{p[0]}"'
        bars += (f"<g opacity='{S(f'IF ( {lit}, "1", "0.36" )')}'><g transform='translate({x} 196)'><g class='rise' style='animation-delay:{.08 * k:.2f}s'>{prism(19, f'{98 / top:.6f} * {value}', 'coal')}</g></g>" + words(x, N(f"168 - {98 / top:.6f} * {value}"), T(num(value)), "small", "ink", True, "middle") + "</g>"
                 + words(x, 218, p[0], "small", S(f'IF ( {lit}, "{role("ink")}", "{role("muted")}" )'), anchor="middle"))
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 34, "Production", "zap", "GWh. S1 2026 : six mois", w - 40) + line(344, 80, 344, 200) + bars, CHOICE)


def _frame(place, title, mark, note, body="", variables=""):
    w, h = place[2:]
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 34, title, mark, note, w - 40) + body, variables)


CARDS = {"Fond centrale": plant(), "Card centrale": stops(), "Card levier": goal(), "Card production": made(), "Card cadre périodes": _frame(LIST_CARD, "Les périodes publiées", "table", "disponibilité en %"), "Card cadre arrêts": _frame(STOP_CARD, "Arrêts de la période", "calendar-days", "jours", when(NO_STOP, words(183, 138, T('"Aucun arrêt publié pour " & __p'), "body", "muted", anchor="middle")), CHOICE)}
