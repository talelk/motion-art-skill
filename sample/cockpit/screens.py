"""Rapport TAQA Morocco, édition application : barre latérale, cartes à icônes, photos, tiroir de filtres, clair et sombre.

Les chiffres et les mesures viennent de sample/taqa. Ici, seulement le dessin.
"""
import app
from app import GAP, LEFT, RIGHT, TOP, at, card, figure, figures, photo_frame, pill, spark
from commun import dec, mark, num, signed
from data import BUSINESS, GOALS, PERIODS, PROJECTS, YEARS
from frame import picture
from native import Native, pick
from story import bridge
from system import N, S, T, after, box, each, icon, line, role, svg, text, tone, when, words

ITEMS = [("Vue d'ensemble", "house"), ("Projets", "folder"), ("Centrale", "factory"), ("Finances", "chart-column")]
MARKS = {"Dessalement": "droplets", "Gaz": "flame", "Hydrogène": "atom", "Renouvelable": "wind", "Réseau": "utility-pole", "Transfert d'eau": "waves"}
STAGES = ["À venir", "Accord", "Études", "Offres", "Contrats", "Chantier"]
DRAWER = (1056, 16, 368, 868)
YEAR_ROWS, ORDER = "ALL ( Comptes )", "( Comptes[Année] - 2022 )"
FULL_YEARS = "FILTER ( ALL ( Periodes ), Periodes[Rang] <= 3 )"
rank = "MAXX ( FILTER ( ALL ( Metiers ), Metiers[Métier] = __m ), Metiers[Rang métier] )"


def fold(name, size=22):
    """Nom sur deux lignes au plus."""
    if len(name) <= size:
        return name, ""
    cut = name.rfind(" ", 0, size + 1)
    return name[:cut].rstrip(), name[cut + 1:]


def slips():
    """Une fiche par projet, avec sa colonne et sa place dans la colonne. Tiré de la table des projets."""
    units, seen, rows = {b[0]: b[2].replace(" par ", "/") for b in BUSINESS}, {}, []
    for i, (business, name, size, step, state, *_) in enumerate(PROJECTS, 1):
        place = seen[step] = seen.get(step, -1) + 1
        rows.append((i, business, name, *fold(name), f"{size:,}".replace(",", " ") + " " + units[business], step, place, list(MARKS).index(business), state))
    return rows


SLIPS = ([("Fiche", "int64"), ("Métier", "string"), ("Nom", "string"), ("Haut", "string"), ("Bas", "string"), ("Capacité écrite", "string"), ("Colonne", "int64"), ("Place", "int64"), ("Signe", "int64"), ("État écrit", "string")], slips())

TRADES = ([("Métier", "string"), ("Md DH", "double"), ("Unité", "string"), ("Rang métier", "int64")], [(*b, list(MARKS).index(b[0])) for b in BUSINESS])


# Fond et barre -----------------------------------------------------------------
def motif():
    """Le Q du logo, en grand. Il tourne lentement."""
    turn = lambda r, w, dash, s: f"<g class='turn' style='animation-duration:{s}s'><circle r='{r}' pathLength='100' stroke-dasharray='{dash}' stroke-width='{w}'/></g>"
    return f"<g transform='translate(1180 120)' style='fill:none;stroke:{role('motif')}' opacity='.1'>{turn(520, 30, '46 4 46 4', 200)}{turn(440, 2, '1 1', 260)}{turn(380, 14, '22 3 22 3 47 3', 150)}</g>"


BRAND = f"<g transform='translate(-18 10)'>{mark()}</g>" + words(88, 45, "TAQA", "title", "rail-ink") + words(88, 62, "Morocco", "small", "rail-quiet")
FOOT = line(20, 728, 180, 728, "tray") + words(20, 752, "Maquette non officielle", "small", "rail-ink", True) + words(20, 770, "Chiffres publiés,", "cap", "rail-quiet") + words(20, 785, "arrêtés au 30 juin 2026", "cap", "rail-quiet")


# Vue d'ensemble -----------------------------------------------------------------
def kpis():
    """Quatre chiffres de l'année, en une seule image."""
    both, parts, declared = {}, [], "VAR __y = [An] "
    for i, (label, sign, measure, unit) in enumerate((("Chiffre d'affaires", "banknote", "CA", "MDH"), ("EBITDA", "activity", "EBITDA", "MDH"), ("Résultat net", "wallet", "Résultat net", "MDH, part du groupe"), ("Production", "zap", "Production", "GWh"))):
        made = measure == "Production"  # la production est rangée par période, les comptes par année
        when_ = lambda year, made=made: f'Periodes[Période] = "" & ( {year} )' if made else f"Comptes[Année] = {year}"
        both[i], line_ = spark(152, 68, 106, 28, FULL_YEARS if made else YEAR_ROWS, "Periodes[Rang]" if made else ORDER, f"[{measure}]", when_("__y"), key=i)
        declared += (f"VAR __v{i} = CALCULATE ( [{measure}], {when_('__y')} ) VAR __b{i} = CALCULATE ( [{measure}], {when_('__y - 1')} ) VAR __d{i} = IF ( ISBLANK ( __b{i} ), BLANK (), DIVIDE ( __v{i} - __b{i}, __b{i} ) ) ")
        parts.append(figure(label, sign, num(f"__v{i}"), unit, (f"__d{i}", f'IF ( ISBLANK ( __d{i} ), "1re année", {signed(f"100 * __d{i}")} & " %" )'), line=line_))
    return figures(parts, declared + " ".join(both.values()))


def ladder():
    """De la centrale actuelle au programme 2030. Chaque marche part du haut de la précédente."""
    foot, k, wide, step, x0 = 262, .0196, 112, 136, 32
    rows = [("Charbon", "factory", "coal", "En service"), ("Gaz", "flame", "motif", "Tahaddart"), ("Renouvelable", "wind", "accent", "Éolien et solaire")]
    variables = "".join(f"VAR __c{i} = CALCULATE ( [Capacité 2030], Technologies[Rang] = {i} ) " for i in (1, 2, 3)) + "VAR __t0 = 0 VAR __t1 = __c1 VAR __t2 = __c1 + __c2 VAR __t3 = __c1 + __c2 + __c3"
    body = line(20, foot, 560, foot, "line")
    for i, (name, sign, hue, note) in enumerate(rows, 1):
        x, top, size = x0 + (i - 1) * step, f"( {foot} - {k} * __t{i} )", f"( {k} * __c{i} )"
        body += (f"<g class='rise' style='animation-delay:{.25 * i:.2f}s'>{box(x, N(top), wide, N(size), hue, 'tile')}</g>"
                 f"<g class='fade' style='animation-delay:{.25 * i + .3:.2f}s'><path d='M{x + wide} {N(top)}h{step - wide}' style='fill:none;stroke:{role('subtle')}' stroke-width='1.5' stroke-dasharray='3 4'/>"
                 + words(x + wide // 2, N(f"{top} - 10"), T(f'{"" if i == 1 else chr(34) + "+" + chr(34) + " & "}{num(f"__c{i}")}'), "title", "ink", anchor="middle")
                 + f"</g>{icon(sign, x, 276, 16, 'accent-strong')}{words(x + 22, 289, name, 'small', 'ink', True)}{words(x, 306, note, 'cap', 'muted')}")
    x = x0 + 3 * step
    for i, (_, _, hue, _) in enumerate(rows, 1):
        body += f"<g class='rise' style='animation-delay:{1 + .1 * i:.1f}s'>{box(x, N(f'{foot} - {k} * __t{i}'), wide, N(f'{k} * __c{i} - 2'), hue, 'bar')}</g>"
    body += words(x + wide // 2, N(f"{foot} - {k} * __t3 - 12"), T(num("__t3")), "num", "ink", anchor="middle") + words(x, 289, "Programme 2030", "small", "ink", True) + words(x, 306, T(f'{dec("DIVIDE ( __t3, __c1 )")} & " fois la capacité actuelle"'), "cap", "muted")
    return card(580, 320, "Capacité de production", "zap", body, "En MW, à 100 % des projets", variables)


def ring(measure, variables, parts, h=320):
    """Un anneau de 0 à 100 %, puis les deux groupes d'unités. Bouts plats : un bout rond ferait lire plus que la valeur."""
    r = 58 if h < 400 else 84
    cy, foot = 82 + r, h - 80
    body = (f"<g transform='translate(141 {cy}) rotate(-90)' style='fill:none'><circle r='{r}' style='stroke:{role('sunken')}' stroke-width='16'/><circle class='draw' r='{r}' pathLength='100' stroke-dasharray='{N(measure)} 100' style='stroke:{role('motif')}' stroke-width='16'/></g>"
            + words(141, cy + 8, T(dec(measure)), "num", "ink", anchor="middle") + words(141, cy + 26, "% du temps", "cap", "muted", anchor="middle"))
    for i, (label, value) in enumerate(parts):
        y = foot + i * 40
        body += words(20, y, label, "small", "muted") + words(262, y, T(f'{dec(value)} & " %"'), "small", "ink", True, "end") + box(20, y + 8, 242, 6, "sunken", "pill") + f"<g class='wide'>{box(20, y + 8, N(f'2.42 * {value}'), 6, 'motif', 'pill')}</g>"
    return card(282, h, "Disponibilité", "gauge", body, variables=variables)


ONE = lambda name, filters: f"VAR __p = {filters} " + "".join(f"VAR __{k} = CALCULATE ( [{m}], Periodes[Période] = __p ) " for k, m in name)
PARTS = (("g", "Disponibilité"), ("a", "Disponibilité 1 à 4"), ("z", "Disponibilité 5 et 6"))
GROUPS = [("Unités 1 à 4", "__a"), ("Unités 5 et 6", "__z")]

BOUJMIL = next(p for p in PROJECTS if "Boujmil" in p[1])
STEPS_5 = "".join(box(20 + i * 49, 262, 44, 6, "accent" if i < BOUJMIL[3] else "rail", "pill") for i in range(5))
FEATURED = photo_frame(282, 320, pill(20, 20, '"À la une"', "rail-deep", "accent") + words(20, 216, "Parc éolien de Boujmil", "title", "rail-ink") + words(20, 238, f"{BOUJMIL[2]} MW, première phase", "body", "rail-quiet") + STEPS_5
                       + words(20, 288, "En construction", "small", "rail-ink", True) + words(20, 307, "Photo d'illustration, M. Turullols, CC0", "cap", "rail-quiet"))


def pipeline():
    """Un point par projet, à la dernière étape publiée."""
    x, y = lambda level: f"( 246 + 57 * {level} )", "( 108 + 32 * __i )"
    body = "".join(words(246 + 57 * j, 78, s, "cap", "rail-quiet", anchor="middle") + line(246 + 57 * j, 90, 246 + 57 * j, 288, "tray") for j, s in enumerate(STAGES))
    body += "".join(icon(sign, 22, 99 + 32 * i, 18, "accent") + words(52, 113 + 32 * i, name, "body", "rail-ink") for i, (name, sign) in enumerate(MARKS.items()))
    row = f"<g class='pop' style='{after('0.05 * __o')}'><circle cx='{N(f'{x('Projets[Niveau]')} + 17 * __k - 8.5 * __n')}' cy='{N(y)}' r='7' style='fill:{tone('Projets[Niveau] = 5', 'accent', 'coast')}'/></g>"
    same = "FILTER ( ALL ( Projets ), Projets[Métier] = __m && Projets[Niveau] = __l"
    body += S(f"CONCATENATEX ( ALL ( Projets ), VAR __m = Projets[Métier] VAR __l = Projets[Niveau] VAR __o = Projets[Ordre] VAR __i = {rank} VAR __k = COUNTROWS ( {same} && Projets[Ordre] < __o ) ) + 0 VAR __n = COUNTROWS ( {same} ) ) - 1 RETURN {text(row)}, \"\" )")
    return card(580, 308, "Où en sont les projets", "git-branch", body, "Un point par projet", dark=True)


def money():
    """Investissement par métier : longueur à l'échelle, de zéro."""
    y = "( 92 + 34 * __i )"
    body = "".join(icon(sign, 22, 82 + 34 * i, 18, "accent-strong") + words(52, 96 + 34 * i, name, "body", "ink") + box(180, 86 + 34 * i, 300, 10, "sunken", "pill") for i, (name, sign) in enumerate(MARKS.items()))
    row = (f"<g class='wide' style='{after('0.08 * __i')}'>{box(180, N(f'{y} - 6'), N('300 * DIVIDE ( __v, __max )'), 10, 'motif', 'pill')}</g>"
           + words(560, N(f"{y} + 4"), T(f'IF ( ISBLANK ( __v ), "non publié", {dec("__v")} )'), "body", tone("ISBLANK ( __v )", "muted", "ink"), True, "end"))
    body += S(f"CONCATENATEX ( ALL ( Metiers ), VAR __m = Metiers[Métier] VAR __v = Metiers[Md DH] VAR __i = {rank} RETURN {text(row)}, \"\" )")
    return card(580, 308, "Investissements prévus", "coins", body, T(f'{dec("SUMX ( ALL ( Metiers ), Metiers[Md DH] )")} & " Md DH au total"'), "VAR __max = MAXX ( ALL ( Metiers ), Metiers[Md DH] )")


# Projets ------------------------------------------------------------------------
def board():
    """Treize fiches rangées par étape. Le filtre éclaire, il n'efface rien."""
    wide, pitch = 182, 198.8
    lanes = "".join(f"<g opacity='.55'>{box(round(j * pitch, 1), 0, wide, 548, 'sunken', 'control')}</g>" for j in range(len(STAGES)))
    defs = "".join(f"<g id='m{i}'>{icon(s, 0, 0, 16, 'accent-strong')}</g>" for i, s in enumerate(MARKS.values()))
    body = "".join(box(round(j * pitch, 1), 0, wide, 32, "surface", "control") + words(round(j * pitch + 14, 1), 21, s, "body", "ink", True)
                   + words(round(j * pitch + wide - 14, 1), 21, T(f'"" & ( COUNTROWS ( FILTER ( ALL ( Fiches ), Fiches[Colonne] = {j} ) ) + 0 )'), "body", "muted", True, "end") for j, s in enumerate(STAGES))
    slip = (f"<g opacity='{S('IF ( COUNTROWS ( FILTER ( VALUES ( Metiers[Métier] ), Metiers[Métier] = Fiches[Métier] ) ) > 0, 1, 0.35 )')}'><g transform='translate({N(f'{pitch} * Fiches[Colonne]')} {N('40 + 102 * Fiches[Place]')})'><g class='up' style='{after('0.04 * Fiches[Fiche]')}'>"
            + box(6, 0, wide - 12, 92, "surface", "tile") + box(16, 12, 26, 26, "accent-soft", "tile") + "<use href='#m" + S('"" & Fiches[Signe]') + "' x='21' y='17'/>"
            + words(wide - 18, 30, T("Fiches[Capacité écrite]"), "small", "muted", anchor="end") + words(16, 58, T("Fiches[Haut]"), "small", "ink", True) + words(16, 75, T("Fiches[Bas]"), "small", "ink", True) + "</g></g></g>")
    return svg(1176, 548, f"<defs>{defs}</defs>{lanes}{body}{each('ALL ( Fiches )', slip)}")


HVDC = next(p for p in PROJECTS if "HVDC Sud" in p[1])
HVDC_CARD = photo_frame(282, 216, words(20, 126, "Ligne HVDC Sud-Centre", "title", "rail-ink") + words(20, 148, "1 400 km, " + f"{HVDC[2]:,} MW".replace(",", " "), "body", "rail-quiet") + words(20, 172, "Études finalisées", "small", "rail-ink", True)
                        + words(20, 198, "Photo d'illustration, E. Sanchez, CC0", "cap", "rail-quiet"), start=.15)
CHOSEN = '( VAR __k = COUNTROWS ( Metiers ) RETURN IF ( __k = 1, SELECTEDVALUE ( Metiers[Métier] ), IF ( __k = COUNTROWS ( ALL ( Metiers ) ), "Tous les métiers", __k & " métiers" ) ) )'
OPENER = svg(200, 44, icon("sliders-horizontal", 16, 13, 18, "accent") + words(44, 27, T(CHOSEN), "body", "rail-ink", True))
SCRIM = svg(1440, 900, f"<rect class='fade' width='1440' height='900' style='fill:{role('rail-deep')}' opacity='.5'/>")


def drawer_plate():
    count = "COUNTROWS ( Projets )"
    body = (words(24, 48, "Filtres", "head") + icon("x", 324, 28, 20, "muted") + words(24, 76, "S'applique aux fiches et au tableau.", "small", "muted") + line(24, 96, 344, 96) + icon("layers", 24, 120, 18, "accent-strong") + words(52, 134, "Métier", "title")
            + box(24, 152, 320, 144, "rail", "control") + box(24, 328, 320, 96, "sunken", "control") + words(44, 382, T(f'"" & {count}'), "hero") + words(44, 406, "projets sur 13", "body", "muted")
            + box(24, 800, 320, 44, "accent", "control") + words(184, 827, "Voir les projets", "lead", "rail-deep", True, "middle"))
    return svg(DRAWER[2], DRAWER[3], f"<g class='slide'><rect width='{DRAWER[2]}' height='{DRAWER[3]}' rx='24' style='fill:{role('surface')}'/>{body}</g>")


# Centrale -----------------------------------------------------------------------
def units():
    """Six unités. Chaque tuile dit les arrêts publiés de la période."""
    body = ""
    for u in range(1, 7):
        x, y = 20 + (u - 1) % 3 * 184, 72 + (u - 1) // 3 * 176
        here = f"FILTER ( ALL ( Arrets ), Arrets[Période] = __p && Arrets[Unité] = {u} )"
        test = f"ISBLANK ( COUNTROWS ( {here} ) )"
        major = f'COUNTROWS ( FILTER ( {here}, Arrets[Nature] = "Révision mineure" ) ) > 0'
        body += (f"<g class='up' style='animation-delay:{.06 * u:.2f}s'>" + box(x, y, 172, 164, "tray", "control") + icon("cog", x + 14, y + 16, 20, tone(test, "rail-quiet", "accent")) + words(x + 44, y + 31, f"Unité {u}", "title", "rail-ink")
                 + words(x + 14, y + 90, T(f'IF ( {test}, "Aucun arrêt", IF ( {major}, "Révision", "Inspection" ) )'), "lead", "rail-ink", True)
                 + words(x + 14, y + 112, T(f'IF ( {test}, "publié", VAR __j = SUMX ( {here}, Arrets[Durée] ) RETURN IF ( ISBLANK ( __j ), "durée non précisée", __j & " jours" ) )'), "small", "rail-quiet")
                 + box(x + 14, y + 134, 144, 6, "rail", "pill") + box(x + 14, y + 134, N(f"144 * DIVIDE ( SUMX ( {here}, Arrets[Durée] ), 25 )"), 6, tone(major, "warn", "accent"), "pill") + "</g>")
    return card(580, 436, "Arrêts programmés par unité", "wrench", body, "Barre pleine : 25 jours", "VAR __p = [Période choisie]", dark=True)


def lever():
    """Un seul levier : la disponibilité visée, et ce qu'elle rapporte."""
    variables = "VAR __p = [Période choisie] VAR __o = [Objectif choisi] VAR __g = CALCULATE ( [GWh gagnés], Periodes[Période] = __p ) VAR __j = CALCULATE ( [Jours gagnés], Periodes[Période] = __p )"
    body = (words(20, 84, "Disponibilité visée, en %", "small", "muted") + box(20, 100, 242, 44, "rail", "control") + words(20, 228, T(f'{num("__g")} & " GWh"'), "num", "accent-strong") + words(20, 252, "de production en plus", "body", "muted")
            + words(20, 308, T(f'{dec("__j")} & " jours"'), "title") + words(20, 330, "de marche gagnés par unité", "body", "muted") + words(20, 392, "Calcul, à production égale", "cap", "muted") + words(20, 408, "par point de disponibilité", "cap", "muted"))
    return card(282, 436, "Et si on visait plus haut", "target", body, variables=variables)


# Finances -----------------------------------------------------------------------
def causes():
    """Les six postes qui mènent d'un résultat à l'autre, du pire au meilleur."""
    x0, step, wide, top, px, foot = 150, 100, 68, 124, .24, 448
    high = lambda v: f"( {top} + {px} * ( __top - ( {v} ) ) )"
    variables = ("VAR __a = [Année de départ] VAR __b = [An] VAR __from = [Résultat de départ] VAR __to = [Résultat d'arrivée] VAR __low = MINX ( ALL ( Causes ), [Rang de la cause] ) VAR __top = MAX ( __from, __to )")
    end = x0 + 6 * step

    def pillar(x, value, year, wait):
        return (f"<g class='up' style='animation-delay:{wait}s'>{box(x, N(high(value)), wide, N(f'{foot - 24} - {high(value)}'), 'motif', 'bar')}{words(x + wide // 2, N(f'{high(value)} - 10'), T(num(value)), 'title', 'ink', anchor='middle')}"
                + words(x + wide // 2, foot, T(f'"" & {year}'), "small", "ink", True, "middle") + "</g>")
    chart = pillar(x0 - step, "__from", "__a", 0) + bridge("Causes", "Effet", "Rang de la cause", ("Ligne 1", "Ligne 2"), x0, step, wide, top, px, foot, lambda e: f'FORMAT ( ROUND ( {e}, 0 ), "+#,0;-#,0;0", "fr-FR" )', "bad", "good", "ink", "muted") + pillar(end, "__to", "__b", 2)
    return card(878, 504, "Ce qui explique l'écart", "scale", when("__a = __b", words(439, 260, "Choisir deux années différentes pour voir les causes.", "lead", "muted", anchor="middle"), chart), "Résultat d'exploitation, MDH. Pied des piliers coupé", variables)


def margin():
    variables = "VAR __a = [Année de départ] VAR __b = [An] VAR __m = [Marge de départ] VAR __n = [Marge d'arrivée]"
    bar = lambda y, year, value, hue: words(20, y, T(f'"" & {year}'), "small", "muted") + words(262, y, T(f'{dec(f"100 * {value}")} & " %"'), "title", "ink", anchor="end") + box(20, y + 12, 242, 10, "sunken", "pill") + f"<g class='wide'>{box(20, y + 12, N(f'242 * {value}'), 10, hue, 'pill')}</g>"
    body = (words(20, 84, "Part du chiffre d'affaires qui reste", "small", "muted") + words(20, 100, "après les charges d'exploitation", "small", "muted") + bar(156, "__a", "__m", "coal") + bar(224, "__b", "__n", "motif")
            + words(20, 350, T(f'{signed("100 * ( __n - __m )")} & " pts"'), "num", tone("__n >= __m", "good", "bad")) + words(20, 376, "entre les deux années", "body", "muted"))
    return card(282, 504, "Marge d'exploitation", "percent", body, variables=variables)


YEAR_AT, FROM_AT = (RIGHT - 296, 40, 296, 44), (RIGHT - 296 - 12 - 242, 40, 242, 44)
TRAYS = [[(YEAR_AT, "Année")], [((RIGHT - 200, 40, 200, 44), "Métier")], [(YEAR_AT, "Période")], [(FROM_AT, "De"), (YEAR_AT, "À")]]
CARDS = {
    **{f"Card frame {i + 1}": app.frame(ITEMS, i, BRAND, FOOT, motif(), TRAYS[i]) for i in range(len(ITEMS))},
    "Card titre ensemble": app.title("Vue d'ensemble", f'IF ( ISBLANK ( __d ), "En " & __y & ", l\'EBITDA atteint " & {num("__v")} & " MDH", "En " & __y & ", l\'EBITDA " & IF ( __d < 0, "recule", "progresse" ) & " de " & {dec("100 * ABS ( __d )")} & " %" )',
                                     "VAR __y = [An] VAR __v = CALCULATE ( [EBITDA], Comptes[Année] = __y ) VAR __b = CALCULATE ( [EBITDA], Comptes[Année] = __y - 1 ) VAR __d = IF ( ISBLANK ( __b ), BLANK (), DIVIDE ( __v - __b, __b ) )"),
    "Card chiffres": kpis(),
    "Card capacité": ladder(), "Card disponibilité": ring("__g", ONE(PARTS, '"" & [An]'), GROUPS), "Card une": FEATURED, "Card avancement": pipeline(), "Card investissements": money(),
    "Card titre projets": app.title("Projets", 'VAR __n = COUNTROWS ( FILTER ( Projets, Projets[Niveau] = 5 ) ) + 0 VAR __t = COUNTROWS ( Projets ) RETURN IF ( __n = 0, "Aucun des " & __t & " projets n\'est en chantier", IF ( __t = 1, "Le projet est en chantier", __n & " projet sur " & __t & " est en chantier" ) )'),
    "Card fiches": board(), "Card hvdc": HVDC_CARD, "Card filtre": OPENER, "Card voile": SCRIM, "Card tiroir": drawer_plate(), "Card liste": card(878, 216, "Liste des projets", "list-checks"),
    "Card titre centrale": app.title("Centrale de Jorf Lasfar", f'"Disponible " & {dec("__g")} & " % du temps, " & __p', "VAR __p = [Période choisie] VAR __g = CALCULATE ( [Disponibilité], Periodes[Période] = __p )"),
    "Card unités": units(), "Card disponibilité période": ring("__g", ONE(PARTS, "[Période choisie]"), GROUPS, 436), "Card levier": lever(), "Card cadre production": card(580, 328, "Production par an", "chart-column", note="GWh"), "Card cadre arrêts": card(580, 328, "Arrêts de la période", "calendar-days", note="Jours"),
    "Card titre finances": app.title("Finances", f'IF ( __a = __b, "Choisir deux années différentes", "De " & __a & " à " & __b & ", l\'exploitation " & IF ( __g < 0, "perd ", "gagne " ) & {num("ABS ( __g )")} & " MDH" )', "VAR __a = [Année de départ] VAR __b = [An] VAR __g = [Résultat d'arrivée] - [Résultat de départ]"),
    "Card causes": causes(), "Card marge": margin(), "Card cadre comptes": card(580, 260, "Comptes par année", "table", note="MDH"), "Card cadre ebitda": card(580, 260, "EBITDA", "trending-up", note="MDH"),
}
COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "motif")}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    start = lambda i, answer, alt: app.page(b, ITEMS[i][0], grid, ITEMS, answer, alt)
    put = lambda p, name, place, alt: picture(b, p, name, place, alt)

    # 1. Vue d'ensemble
    one = start(0, "Card titre ensemble", "EBITDA de l'année et son évolution")
    app.choices(b, one, "year", YEAR_AT, "Comptes", "Année", YEARS[-1], count=4)
    put(one, "Card chiffres", (LEFT, TOP, 1176, 120), "Chiffre d'affaires, EBITDA, résultat net et production de l'année, avec l'évolution sur un an")
    put(one, "Card capacité", at(0, 2, 240, 320), "Capacité par technologie, d'aujourd'hui au terme du programme")
    put(one, "Card disponibilité", at(2, 1, 240, 320), "Disponibilité de la centrale dans l'année")
    app.photo(b, one, "eolien.png", at(3, 1, 240, 320), "Éoliennes dans un paysage aride, photo d'illustration")
    picture(b, one, "Card une", at(3, 1, 240, 320), "Projet à la une : parc éolien de Boujmil, 96 MW, en construction", 0)
    put(one, "Card avancement", at(0, 2, 576, 308), "Étape atteinte par chacun des treize projets")
    put(one, "Card investissements", at(2, 2, 576, 308), "Investissement prévu par métier, en milliards de dirhams")

    # 2. Projets
    two = start(1, "Card titre projets", "Nombre de projets en chantier")
    picture(b, two, "Card fiches", (LEFT, TOP, 1176, 548), "Les treize projets rangés par étape", 0)
    app.photo(b, two, "ligne.png", at(0, 1, 668, 216), "Pylônes d'une ligne à courant continu, photo d'illustration")
    picture(b, two, "Card hvdc", at(0, 1, 668, 216), "Ligne HVDC Sud-Centre, études finalisées", 0)
    put(two, "Card liste", at(1, 3, 668, 216), "Cadre de la liste")
    Native(b, two).table("list", (LEFT + 282 + GAP + 12, 724, 854, 140), [(col("Fiches", "Nom"), "Projet", 250, left), (col("Fiches", "Métier"), "Métier", 140, left), (col("Fiches", "Capacité écrite"), "Capacité", 110), (col("Fiches", "État écrit"), "Avancement", 260, left)],
                         (col("Fiches", "Nom"), "Ascending"), "Liste des projets, métier, capacité et avancement")
    picture(b, two, "Card filtre", (RIGHT - 200, 40, 200, 44), "Filtre actif", 0)

    def inside(close):
        x, y, w, h = DRAWER
        picture(b, two, "Card voile", (0, 0, 1440, 900), "Voile derrière le tiroir", 0)
        picture(b, two, "Card tiroir", DRAWER, "Tiroir des filtres et nombre de projets retenus", 0)
        app.slicer(b, two, "business", (x + 28, y + 156, 312, 136), "Metiers", "Métier", None, count=2, rows=3, radius=8, gap=4)
        app.button(b, two, "close x", (x + 312, y + 16, 44, 44), "Fermer les filtres", close)
        app.button(b, two, "close", (x + 24, y + 800, 320, 44), "Voir les projets", close)
    app.drawer(b, two, "Filtres", ((RIGHT - 200, 40, 200, 44), "Ouvrir les filtres"), inside)

    # 3. Centrale
    three = start(2, "Card titre centrale", "Disponibilité de la période")
    app.choices(b, three, "period", YEAR_AT, "Periodes", "Période", "2025", count=len(PERIODS), size=9)
    put(three, "Card unités", at(0, 2, TOP, 436), "Arrêts publiés de chaque unité dans la période")
    put(three, "Card disponibilité période", at(2, 1, TOP, 436), "Disponibilité globale et par groupe d'unités")
    put(three, "Card levier", at(3, 1, TOP, 436), "Production gagnée si la disponibilité atteint l'objectif")
    app.choices(b, three, "goal", (LEFT + 3 * (282 + GAP) + 20, TOP + 100, 242, 44), "Objectifs", "Objectif", GOALS[1], count=4)
    put(three, "Card cadre production", at(0, 2, 556, 328), "Cadre du graphique")
    put(three, "Card cadre arrêts", at(2, 2, 556, 328), "Cadre de la liste des arrêts")
    trend = Native(b, three).chart("made", (LEFT + 16, 620, 548, 248), "columnChart", col("Periodes", "Période"), m("Production annuelle"), "Color line", "Production par an, en GWh")
    three.interactions.append((next(v["name"] for v in three.visuals if v["visual"]["visualType"] == "advancedSlicerVisual" and "Période" in str(v)), trend))
    Native(b, three).table("stops", (LEFT + 2 * (282 + GAP) + 12, 616, 556, 256), [(col("Arrets", "Unité"), "Unité", 80, left), (col("Arrets", "Nature"), "Nature", 260, left), (m("Jours arrêt"), "Jours", 140)], (col("Arrets", "Unité"), "Ascending"), "Arrêts de la période, par unité")

    # 4. Finances
    four = start(3, "Card titre finances", "Écart du résultat d'exploitation entre deux années")
    app.choices(b, four, "from", FROM_AT, "Depart", "Depuis", YEARS[0], count=3)
    app.choices(b, four, "year", YEAR_AT, "Comptes", "Année", YEARS[-1], count=4)
    put(four, "Card causes", at(0, 3, TOP, 504), "Écart de résultat expliqué par six postes")
    put(four, "Card marge", at(3, 1, TOP, 504), "Marge d'exploitation des deux années")
    put(four, "Card cadre comptes", at(0, 2, 624, 260), "Cadre du tableau")
    put(four, "Card cadre ebitda", at(2, 2, 624, 260), "Cadre du graphique")
    years = [v["name"] for v in four.visuals if v["visual"]["visualType"] == "advancedSlicerVisual" and "'Année'" in str(v)]
    table = Native(b, four).table("accounts", (LEFT + 12, 684, 556, 180), [(col("Comptes", "Année"), "Année", 90, left), (m("CA"), "Chiffre d'affaires", 150), (m("EBITDA"), "EBITDA", 100), (m("Résultat exploitation"), "Exploitation", 120), (m("Résultat net"), "Net", 90)], (col("Comptes", "Année"), "Descending"), "Comptes par année")
    trend = Native(b, four).chart("ebitda", (LEFT + 2 * (282 + GAP) + 16, 686, 548, 182), "columnChart", col("Comptes", "Année"), m("EBITDA"), "Color line", "EBITDA par année, en MDH", axis="Categorical")
    four.interactions += [(y, v) for y in years for v in (table, trend)]
    return [one, two, three, four]
