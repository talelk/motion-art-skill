"""Page « Le plan ».

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
Où en est le plan, et que reste-t-il à trouver ? | une rosace de zellige autour de Casablanca : 200 avions en cercles, un cercle par étape |
un avion ; sur la bande, une tesselle vaut un mois du plan | l'année allume les avions de cette étape et pâlit les suivants ; le cœur, le titre et le rythme suivent | tableau des étapes
"""
import math

from system import BLEED, N, T, role, svg, words

import data
import zellige as z
from zellige import DIAMOND, NB, PLANE, girih, khatam, whole

BOX = (394, 120, 652, 652)
C = 326
GAP = 26  # demi-largeur du couloir vertical où se lit l'échelle
# Anneau, rayon, places. Les groupes suivent les étapes : rang de la première place, nombre, année, état.
RINGS = [(1, 100, 18), (2, 140, 32), (3, 181, 38), (4, 221, 42), (5, 304, 70)]
GROUPS = [(1, 0, 18, 2023, "old"), (2, 0, 32, 2023, "old"), (3, 0, 20, 2026, "red"), (3, 20, 4, 2026, "gold"), (3, 24, 14, 2027, "gold"), (4, 0, 42, 2030, "green"), (5, 0, 70, 2037, "sea")]
assert sum(g[2] for g in GROUPS) == 200 and sum(n for *_, n in RINGS) == 200
BAND = 263


def spots(r, n):
    a = math.degrees(math.asin(GAP / r)) + (4 if n == 70 else 5)
    return [a + (360 - 2 * a) * k / (n - 1) for k in range(n)]


def ground():
    """Ce qu'aucun choix ne change : l'entrelacs qui tourne, la bande des mois et le trafic qui part du cœur."""
    weave = f"<g class='orbit'>{girih(246, 16, 5, opacity=.34)}{girih(246, 16, 7, opacity=.22)}{girih(120, 8, 3, opacity=.5)}</g><g class='back'>{girih(322, 24, 7, opacity=.2)}</g>"
    a = math.degrees(math.asin(GAP / BAND))
    step = (360 - 2 * a) / data.MONTHS
    tile = lambda k: f"<use href='#t' transform='rotate({a + step * (k + .5):.1f})translate(0-{BAND})'/>"
    past, ahead = "".join(tile(k) for k in range(data.ELAPSED)), "".join(tile(k) for k in range(data.ELAPSED, data.MONTHS))
    years = "".join(f"<path d='M0-{BAND - 11}V-{BAND + 11}' transform='rotate({a + step * 12 * k:.1f})'/>" for k in range(16))
    band = (f"<circle r='{BAND}' class='k' stroke-width='20' style='stroke:{role('plaster')}'/><g style='fill:{role('strap')}'>{past}</g><g class='k' stroke-width='.8' style='stroke:{role('strap')}' opacity='.75'>{ahead}</g>"
            f"<g stroke-width='1.2' style='stroke:{role('strap')}'>{years}</g>")
    fly = "".join(f"<g transform='rotate({d})'><g class='out' style='--u:-84px;--v:-{C - 8}px;animation-delay:-{i * 1.5:.1f}s'><path d='{PLANE}' transform='scale(.36)' style='fill:{role('ink')}'/></g></g>" for i, d in enumerate((24, 141, 258, 64, 197, 318)))
    return svg(BOX[2], BOX[3], f"<defs><path id='t' d='{DIAMOND}' transform='scale(.82 1.5)'/></defs><g transform='translate({C} {C})'>{weave}{band}{fly}</g>")


CHOSEN = "SELECTEDVALUE ( Jalons[Année] )"


def planes():
    """Les 200 avions. Plein : il vole. Contour : il est annoncé ou à trouver. Pâle : après l'année choisie."""
    places = {i: spots(r, n) for i, r, n in RINGS}
    radius = {i: r for i, r, _ in RINGS}
    out = ""
    for g, (ring, first, n, year, colour) in enumerate(GROUPS):
        here = colour in ("old", "red")
        uses = "".join(f"<use href='#p' transform='rotate({a:.1f})translate(0-{radius[ring]})'/>" for a in places[ring][first:first + n])
        look = f"fill:{role(colour)}" if here else f"fill:{role(colour + '-soft')};stroke:{role(colour)}"
        fade = N(f"IF ( __y = 0 || __y >= {year}, 1, 0.16 )")
        out += f"<g class='lay' style='animation-delay:{.16 * g:.2f}s'><g style='{look}' opacity='{fade}'>{uses}</g></g>"
    scale = "".join(f"<g class='fade' style='animation-delay:{.5 + .15 * i:.2f}s'><g opacity='{N(f'IF ( __y = 0 || __y >= {y}, 1, 0.35 )')}'>{words(0, -r + 5, t, 'body hl', c, True, 'middle')}</g></g>"
                    for i, (r, t, c, y) in enumerate(((140, "50", "old", 2023), (181, "88", "gold", 2027), (221, "130", "green", 2030), (304, "200", "sea", 2037))))
    heart = (f"<path class='pop' d='{khatam(74)}' style='fill:{role('hub')}'/><path d='{khatam(66)}' class='k' stroke-width='1' style='stroke:#FFFFFF' opacity='.5'/>"
             f"<g class='pop' style='animation-delay:.3s'>{words(0, 13, T(whole('__n')), 'huge', 'hub-on', anchor='middle')}</g>" + words(0, 33, T('IF ( __y = 0, "en service", IF ( __y = 2023, "au départ", "visés" ) )'), "small", "hub-on", True, "middle"))
    return svg(BOX[2], BOX[3], f"<defs><path id='p' d='{PLANE}' stroke-width='1.3'/></defs><g transform='translate({C} {C})'>{out}{scale}{heart}</g>",
               f"VAR __y = COALESCE ( {CHOSEN}, 0 ) VAR __n = [Avions de l'étape]")


def title():
    """Titre calculé, à gauche de la rosace."""
    l1 = f'''SWITCH ( __y, 0, {whole(data.NOW)} & " avions volent.", 2023, "Le départ :", 2026, "Fin 2026 :", 2027, "En 2027 :", 2030, "Coupe du monde :", "Fin du plan :" )'''
    l2 = f'''IF ( __y = 0, {whole(f"200 - {data.NOW}")} & " à trouver.", IF ( __y = 2023, {whole("__n")} & " avions.", {whole("__n")} & " avions visés." ) )'''
    note1 = f'''SWITCH ( __y, 0, "Le contrat signé avec l'État en 2023", 2023, "Le contrat avec l'État est signé", 2026, {whole(f"__n - {data.NOW}")} & " de plus que les 70 d'aujourd'hui :", 2027, {whole(f"__n - {data.NOW}")} & " de plus que les 70 d'aujourd'hui, dont", 2030, {whole(f"__n - {data.NOW}")} & " de plus que les 70 d'aujourd'hui, pour", {whole(f"__n - {data.NOW}")} & " de plus que les 70 d'aujourd'hui. Les" )'''
    note2 = '''SWITCH ( __y, 0, "en demande 200 en 2037.", 2023, "le 11 juillet 2023.", 2026, "les livraisons sont en cours.", 2027, "13 loués à Dubai Aerospace Enterprise.", 2030, "un tournoi partagé avec l'Espagne et le Portugal.", "premiers avions de la grande commande : 2028." )'''
    pace = "[Avions par an]"
    big = (f"<g class='up' style='animation-delay:.35s'>{words(-4, 228, T('__big'), 'giga', 'red')}</g>" + words(0, 258, T("__unit"), "lead", "ink", True) + words(0, 280, T("__why"), "body", "muted"))
    strip = f"<g transform='translate(0 306)'><rect width='300' height='10' rx='5' style='fill:{role('plaster')}'/><rect class='wide' width='{N('300 * __a')}' height='10' rx='5' style='fill:{role('red')}'/></g><g transform='translate(0 344)'><rect width='300' height='10' rx='5' style='fill:{role('plaster')}'/><rect class='wide' width='{data.ELAPSED / data.MONTHS * 300:.0f}' height='10' rx='5' style='fill:{role('strap')}'/></g>"
    strip += words(0, 332, "des avions à ajouter sont arrivés", "small", "muted") + words(300, 332, T(f'{whole("100 * __a")} & " %"'), "small", "red", True, "end") + words(0, 370, "du temps du plan, au 26 septembre 2026", "small", "muted") + words(300, 370, f"{100 * data.ELAPSED / data.MONTHS:.0f} %", "small", "gold", True, "end")
    variables = (f'VAR __y = COALESCE ( {CHOSEN}, 0 ) VAR __n = [Avions de l\'étape] VAR __a = {data.NOW - 50} / 150 VAR __p = {pace} '
                 f'VAR __big = IF ( __y = 0, {whole("100 * __a")} & " %", IF ( __y = 2023, "50", {whole("ROUND ( __p, 0 )")} ) ) '
                 'VAR __unit = IF ( __y = 0, "du chemin, après 25 % du temps", IF ( __y = 2023, "avions, le point de départ", "avions de plus par an" ) ) '
                 'VAR __why = IF ( __y = 0, "20 avions ajoutés sur les 150 du plan", IF ( __y = 2023, "quatre fois moins que la cible de 2037", "en moyenne depuis l\'étape " & [Étape précédente] & ", calculé" ) )')
    return z.answer(330, 390, [(l1, "ink"), (l2, "red")], words(0, 106, T(note1), "lead", "muted") + words(0, 127, T(note2), "lead", "muted") + big + strip, variables)


def goals():
    """Quatre promesses. Une tesselle vaut un vingtième de l'objectif."""
    out = ""
    for i, (name, now, when, end, unit, digits) in enumerate(data.GOALS):
        y, show = 46 + 78 * i, lambda v, d=digits: f"{v:.{d}f}".replace(".", ",").replace(",0", "") if d else f"{v:.0f}"
        full, real = now / end * 20, "prévision" not in when
        tiles = "".join(f"<use href='#g' x='0' y='0' transform='translate({8 + 15.2 * k:.1f} {y + 18})' style='fill:{(role('red') if real else role('red-soft')) if k + .5 <= full else 'none'};stroke:{role('red' if k + .5 <= full else 'strap')}'/>" for k in range(20))
        unit = f"{NB}{unit}" if unit else ""
        out += f"<g class='up' style='animation-delay:{.1 * i:.1f}s'>" + words(0, y, name, "body", "ink", True) + f"<text x='312' y='{y}' class='lead' text-anchor='end'><tspan class='b' style='fill:{role('red')}'>{show(now)}</tspan><tspan style='fill:{role('muted')}'> sur {show(end)}{unit}</tspan></text>{tiles}" + words(0, y + 42, when, "cap", "muted") + "</g>"
    return svg(316, 360, f"<defs><path id='g' d='{DIAMOND}' transform='scale(1.15)' stroke-width='1'/></defs>" + words(0, 14, "Quatre promesses pour 2037", "title") + out, "", BLEED)


def legend():
    """Comment lire la rosace."""
    rows = (("old", "50 avions au départ, en 2023", 1), ("red", "20 arrivés depuis", 1), ("gold", "18 annoncés d'ici fin 2027", 0), ("green", "42 visés pour 2030", 0), ("sea", "70 visés pour 2037", 0))
    body = words(0, 14, "Lire la rosace", "title") + words(0, 36, "Une pièce, un avion. Pleine : il vole.", "small", "muted") + "".join(z.key(10, 66 + 25 * i, c, t, s) for i, (c, t, s) in enumerate(rows))
    return svg(330, 220, body + f"<path d='{DIAMOND}' transform='translate(10 187) scale(.9 1.5)' style='fill:{role('strap')}'/>" + words(24, 191, "une tesselle de la bande, un mois du plan", "small", "muted"), "", BLEED)


CARDS = {"Card rosace fond": ground(), "Card rosace": planes(), "Card plan titre": title(), "Card promesses": goals(), "Card légende": legend()}
MEASURES = {"Jalons": {
    "Avions de l'étape": (f"VAR __y = {CHOSEN} RETURN IF ( ISBLANK ( __y ), {data.NOW}, CALCULATE ( SUM ( Jalons[Avions] ), ALL ( Jalons ), Jalons[Année] = __y ) )", "#,0"),
    "Étape précédente": (f"VAR __y = {CHOSEN} RETURN MAXX ( FILTER ( ALL ( Jalons ), Jalons[Année] < __y ), Jalons[Année] )", "0"),
    "Avions par an": (f"VAR __y = {CHOSEN} VAR __b = [Étape précédente] VAR __n = CALCULATE ( SUM ( Jalons[Avions] ), ALL ( Jalons ), Jalons[Année] = __y ) VAR __m = CALCULATE ( SUM ( Jalons[Avions] ), ALL ( Jalons ), Jalons[Année] = __b ) RETURN IF ( ISBLANK ( __y ) || ISBLANK ( __b ), BLANK (), DIVIDE ( __n - __m, __y - __b ) )", "0.0"),
    "Avions visés": ("SUM ( Jalons[Avions] )", "#,0")}}


def page(b, grid):
    from frame import picture
    from native import Native
    p = z.start(b, z.TABS[0], grid)
    picture(b, p, "Card rosace fond", BOX, "Entrelacs de zellige et bande des 180 mois du plan", 0)
    picture(b, p, "Card rosace", BOX, "Rosace de 200 avions en cercles : 70 en service, 130 à venir d'ici 2037", 0)
    picture(b, p, "Card plan titre", (44, 120, 330, 390), "Réponse : où en est le plan et quel rythme il demande")
    picture(b, p, "Card promesses", (1080, 124, 316, 360), "Quatre objectifs pour 2037 : avions, voyageurs, chiffre d'affaires, remplissage")
    picture(b, p, "Card légende", (44, 570, 330, 220), "Légende : une pièce vaut un avion, pleine s'il vole, en contour s'il est prévu")
    picture(b, p, "Card plateau années", (450, 796, 540, 66), "Choisir une année", 0)
    years = z.pick(b, p, "années", (454, 822, 532, 36), "Jalons", "Année", count=5, size=11)
    n = Native(b, p)
    col = lambda c: b.projection("Column", "Jalons", c)
    table = n.table("étapes", (1080, 508, 316, 228), [(col("Année"), "Année", 58, {"left": True}), (col("Étape"), "Étape", 118, {"left": True}), (b.measure("Avions visés"), "Avions", 62), (b.measure("Avions par an"), "Par an", 62)], (col("Année"), "Ascending"), "Étapes du plan : année, avions, avions de plus par an")
    z.ledger(b, p)
    p.interactions.append((years, table))
    picture(b, p, "Card source plan", (44, 840, 380, 40), "Sources")
    picture(b, p, "Card note plan", (1080, 744, 316, 130), "Lecture du tableau")
    z.finish(b, p)
    return p


CARDS["Card plateau années"] = svg(540, 66, words(270, 13, "Choisir une année. Un second clic revient à aujourd'hui.", "small", "ink", True, "middle") + f"<rect y='22' width='540' height='44' rx='10' style='fill:{role('tray')}'/>")
CARDS["Card source plan"] = svg(380, 40, words(0, 12, "Sources : communiqué du gouvernement, Le360, Air Journal,", "cap", "muted") + words(0, 28, "Al3omk. Rosace : un avion dessiné vaut un avion réel.", "cap", "muted"), "", BLEED)
CARDS["Card note plan"] = svg(316, 130, f"<rect width='4' height='88' rx='2' style='fill:{role('red')}'/>" + words(18, 14, "Le rythme doit presque doubler", "lead", "ink", True) + words(18, 38, "8 avions de plus par an depuis 2023,", "body", "muted") + words(18, 57, "14 par an de 2026 à 2030. Aucune grande", "body", "muted") + words(18, 76, "commande n'est signée à notre connaissance.", "body", "muted"), "", BLEED)
NOTES = {"Avions de l'étape": "Avions de l'année choisie, ou les 70 en service au 26 septembre 2026 sans choix.", "Avions par an": "Avions ajoutés depuis l'étape précédente, divisés par le nombre d'années. Calculé."}
CHECKS = [("Avions en service", "[Avions de l'étape]", 70), ("Avions visés en 2037", "CALCULATE ( [Avions visés], Jalons[Année] = 2037 )", 200)]
