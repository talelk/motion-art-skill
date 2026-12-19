"""Projets : les treize projets sur la ligne. Une dalle par étape, une colonne par projet, toutes sur la même base : un étage, 100 MW ou 100 Mm³ par an."""
import math

from accueil import spaced
from blocs import cube, drum, head, plate, prism
from commun import dec, volt
from data import BUSINESS, PROJECTS
from site_iso import at_iso, faces, sail, tower, tube
from system import N, S, T, after, box, each, icon, line, role, svg, text, when, words

LINE, STAGES = (24, 116, 1392, 412), ["À venir", "Accord", "Études", "Offres", "Contrats", "Chantier"]
PITCH, BASE, STEP, HALF = 232, 226, 5.8, 15  # écart des dalles, ligne de base des colonnes, hauteur d'un étage, demi-largeur
HUES = {"Dessalement": "water", "Transfert d'eau": "water", "Réseau": "water", "Gaz": "gas", "Hydrogène": "green", "Renouvelable": "green"}
MARKS = {"Dessalement": "droplets", "Gaz": "flame", "Hydrogène": "atom", "Renouvelable": "wind", "Réseau": "utility-pole", "Transfert d'eau": "waves"}


def slips():
    """Une ligne par projet : sa dalle, sa place sur la base, sa taille. Tiré de la table des projets."""
    units, seen, rows = {b[0]: b[2].replace(" par ", "/") for b in BUSINESS}, {}, []
    count = {s: sum(p[3] == s for p in PROJECTS) for s in range(6)}
    for i, (job, name, size, step, state, *_) in enumerate(sorted(PROJECTS, key=lambda p: (p[3], list(MARKS).index(p[0]))), 1):
        place = seen[step] = seen.get(step, -1) + 1
        rows.append((i, job, name, name.split(",")[0] if len(name) > 24 else name, size, f"{spaced(size)} {units[job]}", spaced(size), HUES[job], int(job in ("Dessalement", "Transfert d'eau")), step, place, round(PITCH * step + 116 + (place - (count[step] - 1) / 2) * 38), state))
    return rows


FICHES = ([("Fiche", "int64"), ("Métier", "string"), ("Nom", "string"), ("Court", "string"), ("Taille", "int64"), ("Capacité écrite", "string"), ("Chiffre", "string"), ("Teinte", "string"), ("Cuve", "int64"), ("Étape", "int64"), ("Place", "int64"), ("X", "int64"), ("État écrit", "string")], slips())
METIERS = ([("Métier", "string"), ("Md DH", "double"), ("Unité", "string"), ("Rang métier", "int64"), ("Teinte", "string")], [(*b, list(MARKS).index(b[0]), HUES[b[0]]) for b in BUSINESS])
LIT = "COUNTROWS ( FILTER ( VALUES ( Metiers[Métier] ), Metiers[Métier] = Fiches[Métier] ) ) > 0"


def slab(x, y, u, depth=11, empty=False):
    """Dalle d'une étape : un losange de demi-largeur u."""
    v = u / 2
    top = f"M{x - u} {y}L{x} {y - v:g}L{x + u} {y}L{x} {y + v:g}Z"
    if empty:
        return f"<path d='{top}' style='fill:{role('plate')};stroke:{role('subtle')}' fill-opacity='.45' stroke-dasharray='5 4'/>"
    return (f"<path d='M{x - u} {y}L{x} {y + v:g}v{depth}L{x - u} {y + depth}Z' style='fill:{role('plate-l')}'/><path d='M{x + u} {y}L{x} {y + v:g}v{depth}L{x + u} {y + depth}Z' style='fill:{role('plate-r')}'/>"
            f"<path d='{top}' style='fill:{role('plate')};stroke:{role('plate-line')}'/>")


def pole(x, y, h=96):
    return f"M{x - 13} {y}L{x - 3} {y - h + 22}V{y - h}H{x + 3}V{y - h + 22}L{x + 13} {y}M{x - 10} {y - 22}L{x + 5} {y - 50}M{x + 10} {y - 22}L{x - 5} {y - 50}M{x - 20} {y - h + 22}H{x + 20}M{x - 14} {y - h + 7}H{x + 14}"


def ground():
    """Les six dalles, les pylônes entre elles et le courant qui court vers le chantier. Aucun choix ne le redessine."""
    w, h = LINE[2:]
    wires = [f"M0 {BASE - 74 + dy}" + "".join(f"q{PITCH // 2} 34 {PITCH} 0" for _ in range(6)) for dy in (0, -15)]
    tiles = "".join(slab(PITCH * k + 116, BASE, 112, empty=not any(p[3] == k for p in PROJECTS)) for k in range(6))
    posts = "".join(f"<path d='{pole(PITCH * k, BASE + 6)}'/>" for k in range(1, 6))
    return svg(w, h, f"<g style='fill:none;stroke:{role('subtle')}' stroke-width='1.2'>{''.join(f'<path d={chr(39)}{d}{chr(39)}/>' for d in wires)}</g>" + "".join(volt(d, 26, 3.6, "accent-strong", k * 5) for k, d in enumerate(wires)) + tiles
               + f"<g style='fill:none;stroke:{role('muted')}' stroke-width='1.6' stroke-linejoin='round'>{posts}</g>")


def crane(x, y, h=120):
    """La grue du chantier, en orange comme tous les travaux."""
    braces = "".join(f"M{x - 4} {y - 14 * k}l8 -14" for k in range(h // 14))
    return (f"<g style='fill:none;stroke:{role('work')}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M{x - 4} {y}V{y - h}M{x + 4} {y}V{y - h}{braces}M{x} {y - h - 12}L{x - 62} {y - h + 2}M{x} {y - h - 12}L{x + 26} {y - h + 2}M{x - 66} {y - h + 2}H{x + 28}'/>"
            f"<path d='M{x - 46} {y - h + 2}v26m-4 0h8v7h-8z'/></g>")


def turbine(x, y, h, blade, hue="green-ink", fill="green-soft", turn=20):
    """Une éolienne posée en (x, y)."""
    tips = "".join(f"M{x} {y - h}L{x + blade * math.sin(a) - 2 * math.cos(a):.1f} {y - h - blade * math.cos(a) - 2 * math.sin(a):.1f}L{x + 9 * math.sin(a) + 3 * math.cos(a):.1f} {y - h - 9 * math.cos(a) + 3 * math.sin(a):.1f}Z" for a in (math.radians(turn + k) for k in (0, 120, 240)))
    return f"<path d='M{x - 3} {y}L{x - 1.4:g} {y - h}H{x + 1.4:g}L{x + 3} {y}Z{tips}' style='fill:{role(fill)};stroke:{role(hue)}' stroke-linejoin='round'/>"


def power_line():
    """Les colonnes, leurs tailles et leurs noms. Le filtre éclaire, il n'efface rien."""
    w, h = LINE[2:]
    high, hue = f"{STEP / 100} * Fiches[Taille]", S("Fiches[Teinte]")
    inks = "".join(f"<pattern id='{k}{side}' width='60' height='{STEP}' patternUnits='userSpaceOnUse' patternTransform='skewY({a})'><path d='M0 0H60' style='stroke:{role(k + '-ink')}' stroke-width='1.2' opacity='.6'/></pattern>" for k in ("gas", "green", "water") for side, a in (("a", 26.565), ("b", -26.565)))
    column = when("Fiches[Cuve] = 1", drum(HALF, high, hue, "INT ( Fiches[Taille] / 100 )", STEP), S(f"IF ( Fiches[Étape] = 5, {text(prism(HALF, high, 'work'))}, {text(prism(HALF, high, hue, 'plan', hue))} )"))
    mark = (f"<g opacity='{S(f'IF ( {LIT}, "1", "0.2" )')}'><g transform='translate({N('Fiches[X]')} {BASE + 6})'><g class='rise' style='{after('0.06 * Fiches[Fiche]')}'>{column}</g></g>"
            f"<g class='fade' style='{after('0.5 + 0.06 * Fiches[Fiche]')}'>" + words(N("Fiches[X]"), N(f"{BASE - 12} - {high}"), T("Fiches[Chiffre]"), "small", "ink", True, "middle").replace("class='small b'", "class='small b halo'")
            + f"<circle cx='{N('Fiches[X]')}' cy='{BASE + 19}' r='8' style='fill:{S('IF ( Fiches[Étape] = 5, "' + role('work') + '", "var(--" & Fiches[Teinte] & ")" )')}'/>" + words(N("Fiches[X]"), BASE + 23, T('"" & Fiches[Fiche]'), "cap", "white", True, "middle")
            + f"<g transform='translate({N(f'{PITCH} * Fiches[Étape] + 34')} {N('326 + 19 * Fiches[Place]')})'>" + words(0, 0, T('"" & Fiches[Fiche]'), "cap", "muted", True) + words(18, 0, T("Fiches[Court]"), "small", "ink") + "</g></g></g>")
    heads = "".join(words(PITCH * k + 34, 302, name, "title", "ink") + words(PITCH * (k + 1) - 22, 302, T(f'IF ( __n{k} = 0, "aucun", "" & __n{k} )'), "title", S(f'IF ( __n5 > 0, "{role("work-ink")}", "{role("muted")}" )') if k == 5 else "muted", anchor="end") + line(PITCH * k + 34, 310, PITCH * (k + 1) - 22, 310, "subtle") for k, name in enumerate(STAGES))
    variables = "".join(f"VAR __n{k} = COUNTROWS ( FILTER ( ALL ( Fiches ), Fiches[Étape] = {k} && {LIT} ) ) + 0 " for k in range(6))
    boat = PITCH * 5 + 116
    site = f"<g opacity='{S('IF ( __n5 > 0, "1", "0.25" )')}'>" + turbine(boat + 52, BASE + 10, 86, 30, turn=14) + crane(boat + 74, BASE + 2, 110) + "</g>"
    return svg(w, h, f"<defs>{inks}</defs>{site}{each('ALL ( Fiches )', mark, 'Fiches[Fiche]')}{heads}", variables)


CHOSEN = '( VAR __k = COUNTROWS ( Metiers ) RETURN IF ( __k = 1, SELECTEDVALUE ( Metiers[Métier] ), IF ( __k = COUNTROWS ( ALL ( Metiers ) ), "Tous les métiers", __k & " métiers" ) ) )'
OPENER_AT, DRAWER = (1216, 72, 200, 44), (1056, 16, 368, 868)
OPENER = svg(200, 44, box(0, 0, 200, 44, "rail", "control") + icon("sliders-horizontal", 16, 13, 18, "accent") + words(44, 27, T(CHOSEN), "body", "rail-ink", True))
SCRIM = svg(1440, 900, f"<rect class='fade' width='1440' height='900' style='fill:{role('rail-deep')}' opacity='.5'/>")


def answer():
    lit = "FILTER ( Fiches, Fiches[Étape] = 5 )"
    said = 'IF ( __n = 0, IF ( __t = 1, "Ce projet n\'est pas encore en chantier", "Aucun des " & __t & " projets n\'est encore en chantier" ), __n & " projet sur " & __t & " est en chantier" )'
    return svg(1100, 56, f"<g class='up'>{words(4, 32, T(said), 'head')}</g>" + words(5, 54, "Sur la même base : 1 étage = 100 MW, ou 100 Mm³ d'eau par an pour les cuves. La ligne HVDC transporte, elle ne produit pas.", "small", "muted"), f"VAR __n = COUNTROWS ( {lit} ) + 0 VAR __t = COUNTROWS ( Fiches )")


def drawer_plate():
    body = (words(24, 48, "Filtres", "head") + icon("x", 324, 28, 20, "muted") + words(24, 76, "S'applique à la ligne, aux cartes et au tableau.", "small", "muted") + line(24, 96, 344, 96) + icon("layers", 24, 120, 18, "accent-strong") + words(52, 134, "Métier", "title")
            + box(24, 152, 320, 144, "rail", "control") + box(24, 328, 320, 96, "sunken", "control") + words(44, 382, T('"" & COUNTROWS ( Projets )'), "num") + words(44, 406, "projets sur 13", "body", "muted")
            + box(24, 800, 320, 44, "accent", "control") + words(184, 827, "Voir les projets", "lead", "rail-deep", True, "middle"))
    return svg(DRAWER[2], DRAWER[3], f"<g class='slide'><rect width='{DRAWER[2]}' height='{DRAWER[3]}' rx='24' style='fill:{role('surface')}'/>{body}</g>")


# Les cartes ------------------------------------------------------------------------------
TABLE_CARD, MONEY_CARD, NEXT_CARD = (24, 540, 600, 336), (640, 540, 428, 336), (1084, 540, 332, 336)


def money():
    """L'argent prévu par métier, à l'échelle depuis zéro."""
    w, h = MONEY_CARD[2:]
    x, high = "( 46 + 67 * Metiers[Rang métier] )", "3.9 * Metiers[Md DH]"
    lit = "COUNTROWS ( FILTER ( VALUES ( Metiers[Métier] ), Metiers[Métier] = __m ) ) > 0"
    one = (f"<g opacity='{S(f'IF ( {lit}, "1", "0.25" )')}'><g transform='translate({N(x)} 282)'><g class='rise' style='{after('0.08 * Metiers[Rang métier]')}'>" + when("ISBLANK ( Metiers[Md DH] )", prism(17, "1", S("Metiers[Teinte]"), "plan"), prism(17, high, S("Metiers[Teinte]"), "plan", None, "0", .36)) + "</g></g>"
           + when("ISBLANK ( Metiers[Md DH] )", words(N(x), 256, "non publié", "cap", "muted", anchor="middle"), words(N(x), N(f"254 - {high}"), T(dec("Metiers[Md DH]")), "lead", "ink", True, "middle")) + "</g>")
    body = S(f'CONCATENATEX ( ALL ( Metiers ), VAR __m = Metiers[Métier] RETURN {text(one)}, "" )')
    names = "".join(icon(sign, 46 + 67 * i - 9, 294, 18, "muted") + words(46 + 67 * i, 326, name.replace("Transfert d'eau", "Transfert"), "cap", "muted", anchor="middle") for i, (name, sign) in enumerate(MARKS.items()))
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 34, T(f'IF ( __s = 0, "Montant non publié", {dec("__s")} & " Md DH " & IF ( COUNTROWS ( Metiers ) = COUNTROWS ( ALL ( Metiers ) ), "prévus", "prévus sur " & {dec("__a")} ) )'), "coins") + words(20, 56, "Investissement par métier", "cap", "muted") + body + names, "VAR __s = SUM ( Metiers[Md DH] ) + 0 VAR __a = SUMX ( ALL ( Metiers ), Metiers[Md DH] )")


def leader():
    """Le projet le plus avancé parmi les métiers retenus : son dessin, sa taille et ses cinq étapes."""
    w, h = NEXT_CARD[2:]
    best = "MAXX ( Fiches, 100000 * Fiches[Étape] + Fiches[Taille] )"
    pick = lambda column: f"MAXX ( FILTER ( Fiches, 100000 * Fiches[Étape] + Fiches[Taille] = __b ), Fiches[{column}] )"
    local = lambda paths, hue: f"<g class='m' transform='translate(234 188) scale(.92) translate({-at_iso(6, 6)[0]} {-at_iso(6, 6)[1]})' style='fill:{role(hue + '-soft')};stroke:{role(hue + '-ink')}'>" + "".join(f"<path d='{d}'/>" for d in paths) + "</g>"
    art = {"Gaz": local([tube(5.0, 4.6, .12, 74), tube(6.3, 4.6, .12, 74), faces(4.6, 5.0, 1.0, 1.4, 34), faces(5.95, 5.0, 1.0, 1.4, 34), tube(6.9, 6.9, .28, 16)], "gas"),
           "Réseau": local([tower(5.4, 5.0, 84), tower(6.2, 6.6, 84)], "water"), "Hydrogène": local([sail(4.9, 5.2, 74, 28, 10), sail(6.2, 5.4, 74, 28, 60), faces(5.4, 6.2, 1.2, .9, 20)], "green"),
           "Renouvelable": turbine(206, 190, 96, 38, turn=14) + turbine(252, 178, 88, 34, turn=64) + when("__e = 5", crane(296, 192, 112) + cube(240, 206, 12, "work")),
           "eau": local([tube(5.2, 5.4, .42, 24), tube(6.4, 5.4, .42, 24), faces(5.3, 6.3, 1.4, .8, 18)], "water")}
    chosen = S("SWITCH ( __m, " + ", ".join(f'"{k}", {text(v)}' for k, v in art.items() if k != "eau") + f", {text(art['eau'])} )")
    steps = "".join(f"<g transform='translate({34 + 62 * k} 296)'>" + when(f"__e > {k}", prism(13, "13", "work") if k == 4 else prism(13, "13", "coal"), prism(13, "13", "coal", "plan")) + "</g>" + words(34 + 62 * k, 318, name, "cap", S(f'IF ( __e > {k}, "{role("ink")}", "{role("muted")}" )'), anchor="middle") for k, name in enumerate(STAGES[1:]))
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 34, "Le plus avancé", "flag") + slab(234, 186, 92, 9) + f"<g class='fade'>{chosen}</g>" + words(19, 96, T(pick("Chiffre")), "num") + words(20, 116, T(f'SUBSTITUTE ( {pick("Capacité écrite")}, {pick("Chiffre")} & " ", "" )'), "small", "muted")
               + words(20, 236, T(pick("Court")), "title") + words(20, 254, T(pick("État écrit")), "small", "muted") + steps, f"VAR __b = {best} VAR __m = {pick('Métier')} VAR __e = {pick('Étape')} ")


LIST = svg(TABLE_CARD[2], TABLE_CARD[3] + 8, plate(0, 0, TABLE_CARD[2], TABLE_CARD[3]) + head(20, 30, "Liste des projets", "list-checks"))
CARDS = {"Fond ligne": ground(), "Card ligne": power_line(), "Card titre projets": answer(), "Card filtre": OPENER, "Card voile": SCRIM, "Card tiroir": drawer_plate(), "Card liste": LIST, "Card investissements": money(), "Card avance": leader()}
