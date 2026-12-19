"""Vue d'ensemble : le site en quatre quartiers. Sur chaque quartier, une colonne par projet, à l'échelle : un étage, 100 MW."""
from blocs import cube, dot, drum, floors, head, label, plate, prism, tray
from commun import dec, num, ring as orbit, signed, volt
from data import BLOCKS, BUSINESS, GREEN, PROJECTS, TECHNOLOGIES
from site_iso import at_iso, block, faces, ground, poly, sail, solar, steam, tank, tile, tower, tube
from system import N, S, T, after, each, line, role, svg, when, words

HERO, Z = (332, 72, 776, 552), 1.08
SX, SY = 388 - 985 * Z, 164 - 172 * Z
STEP, HALF = 7, 20  # hauteur d'un étage, demi-largeur d'une colonne
FAMILY = {1: ("coal", "Charbon"), 2: ("gas", "Gaz"), 3: ("green", "Renouvelable"), 4: ("water", "Eau et réseau")}
CORNERS = {1: (0, 0), 2: (5, 0), 3: (0, 5), 4: (5, 5)}
of = lambda q, column: f"MAXX ( FILTER ( ALL ( Quartiers ), Quartiers[N] = {q} ), Quartiers[{column}] )"
on = lambda i, j, h=0: (round(SX + Z * at_iso(i, j, h)[0]), round(SY + Z * at_iso(i, j, h)[1]))
spaced = lambda n: f"{n:,}".replace(",", " ")

# Colonnes : quartier, projet, taille, dont en service, dont en chantier, arête de devant sur le plan. Les tailles viennent de data.py.
_mw, _use = {t[0]: t[2] for t in TECHNOLOGIES}, dict(GREEN)
_size = lambda job, part="": sum(p[2] for p in PROJECTS if p[0] == job and part in p[1])
BUILDING = sum(p[2] for p in PROJECTS if p[3] == 5)
WATER = _size("Dessalement") + _size("Transfert d'eau")
COLUMNS = [(1, "Centrale de Jorf Lasfar", _mw["Charbon"], _mw["Charbon"], 0, (3.9, 1.5)),
           (2, "Tahaddart 2 et 3", _size("Gaz", "2 et 3"), 0, 0, (8.75, .9)), (2, "Tahaddart 1, reprise", _size("Gaz", "1, reprise"), 0, 0, (5.75, 3.75)),
           (3, "Hydrogène vert", _use["Hydrogène vert"], 0, 0, (.75, 5.8)), (3, "Éolien de la ligne HVDC", _use["Ligne HVDC"], 0, 0, (.75, 6.9)),
           (3, "Pour l'eau", _use["Dessalement et transfert d'eau"], 0, 0, (.75, 8.0)), (3, "Projets loi 13-09", _use["Projets loi 13-09"], 0, BUILDING, (.75, 9.0 - .1)),
           (4, "Transfert d'eau", _size("Transfert d'eau"), 0, 0, (7.3, 5.75)), (4, "Dessalement", _size("Dessalement"), 0, 0, (8.5, 5.75))]
COLONNES = ([("N", "int64"), ("Rang", "int64"), ("Projet", "string"), ("Taille", "int64"), ("En service", "int64"), ("En chantier", "int64"), ("Teinte", "string"), ("X", "int64"), ("Y", "int64")],
            [(n, r, name, size, run, work, FAMILY[n][0], *map(round, at_iso(*at))) for r, (n, name, size, run, work, at) in enumerate(COLUMNS, 1)])

# Étages par stade publié, par quartier. Puissance : blocs de data.py. Eau : somme des projets, en centaines de Mm³ par an.
STADES = ["En service", "En chantier", "Offres reçues", "Études finies", "Accord en cours", "Stade non publié"]
_of = {0: 0, 1: 1, 2: 2, 3: 4, 4: 5}


def stades():
    rows, rank = {}, {t[0]: t[1] for t in TECHNOLOGIES}
    for tech, _, stage, n, *_ in BLOCKS:
        rows[(rank[tech], _of[stage])] = rows.get((rank[tech], _of[stage]), 0) + n
    for job, _, size, step, *_ in PROJECTS:
        if job in ("Dessalement", "Transfert d'eau"):
            k = (4, {3: 2, 2: 3}[step])
            rows[k] = rows.get(k, 0) + size / 100
    return [(n, s + 1, STADES[s], float(v)) for (n, s), v in sorted(rows.items())]


ETAGES = ([("N", "int64"), ("Ordre stade", "int64"), ("Stade", "string"), ("Étages", "double")], stades())
MONEY = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}
for _job, _md, _ in BUSINESS:
    MONEY[{"Gaz": 2, "Hydrogène": 3, "Renouvelable": 3}.get(_job, 4)] += _md or 0
QUARTIERS = ([("N", "int64"), ("Quartier", "string"), ("Teinte", "string"), ("MW", "int64"), ("Md DH", "double"), ("Écrit", "string")],
             [(n, name, hue, _mw.get(name, 0), round(MONEY[n], 1), f"{spaced(_mw[name])} MW" if n < 4 else f"{spaced(WATER)} Mm³/an") for n, (hue, name) in FAMILY.items()])


# Étiquettes : vue (0 le site entier, sinon le quartier), titre, texte, coin, fil. Le fil finit sur la partie nommée.
def _pin(view, name, value, x, y, i, j, h, side="bas"):
    wide = max(round(max(len(name) * 6.5, len(value) * 5.9)) + 26, 96)
    x = min(x, HERO[2] - wide - 8)
    px, py = on(i, j, h + (14 if view else 0))  # le quartier choisi est levé de 14
    start = {"bas": (min(max(px, x + 14), x + wide - 14), y + 40), "haut": (min(max(px, x + 14), x + wide - 14), y), "droite": (x + wide, y + 20), "gauche": (x, y + 20)}[side]
    return (view, name, value, x, y, wide, f"M{start[0]} {start[1]}L{px} {py}", px, py)


def pins():
    mw = lambda k: f"{spaced(COLUMNS[k][2])} MW"
    top = lambda k, part=1.0: (COLUMNS[k][5][0] - .26, COLUMNS[k][5][1] - .26, STEP * COLUMNS[k][2] / 100 * part)
    hvdc = next(p for p in PROJECTS if p[0] == "Réseau")
    return [_pin(0, "Charbon, 2 000 MW", "en service à Jorf Lasfar", 526, 62, *top(0), side="gauche"), _pin(0, "Gaz, " + spaced(_mw["Gaz"]) + " MW", "à construire ou à reprendre", 572, 142, *top(1)),
            _pin(0, f"Renouvelable, {spaced(_mw['Renouvelable'])} MW", f"dont {BUILDING} MW en chantier", 4, 78, *top(3)),
            _pin(0, f"Eau, {spaced(WATER)} Mm³ par an", "dessalement et transfert", 592, 470, *top(8), side="haut"), _pin(0, f"Ligne HVDC, {spaced(hvdc[2])} MW", "1 400 km, transport", 90, 486, 5.45, 8.6, 40, side="haut"),
            _pin(1, "Centrale de Jorf Lasfar", f"{mw(0)}, six unités en service", 526, 62, *top(0), side="gauche"),
            _pin(2, "Tahaddart 2 et 3", f"{mw(1)}, offres reçues", 572, 142, *top(1)), _pin(2, "Tahaddart 1, reprise", f"{mw(2)}, acquisition à finaliser", 560, 440, COLUMNS[2][5][0] - .1, COLUMNS[2][5][1] - .3, 12, side="haut"),
            _pin(3, "Hydrogène vert", f"{mw(3)}, foncier réservé", 206, 70, *top(3), side="gauche"), _pin(3, "Éolien, ligne HVDC", f"{mw(4)}, accord", 4, 100, *top(4)),
            _pin(3, "Projets loi 13-09", f"{mw(6)}, dont {BUILDING} en chantier", 4, 486, *top(6, .08), side="haut"), _pin(3, "Pour l'eau", f"{mw(5)}, dont 300 en offres", 206, 498, COLUMNS[5][5][0] - .1, COLUMNS[5][5][1] - .3, 14, side="haut"),
            _pin(4, "Dessalement", f"{spaced(COLUMNS[8][2])} Mm³ par an, cinq stations", 592, 452, *top(8), side="haut"), _pin(4, "Transfert d'eau", f"{spaced(COLUMNS[7][2])} Mm³ par an, offres reçues", 560, 506, COLUMNS[7][5][0] - .1, COLUMNS[7][5][1] - .3, 14, side="haut"),
            _pin(4, "Ligne HVDC Sud-Centre", f"{spaced(hvdc[2])} MW sur 1 400 km, études finies", 60, 486, 5.45, 8.6, 40, side="haut")]


REPERES = ([("Vue", "int64"), ("Titre", "string"), ("Texte", "string"), ("X", "int64"), ("Y", "int64"), ("Large", "int64"), ("Fil", "string"), ("Point x", "int64"), ("Point y", "int64")], pins())


# Le dessin --------------------------------------------------------------------------
def plant():
    """La centrale qui tourne : six chaudières, trois cheminées, la salle des turbines éclairée."""
    i = lambda k: .25 + .5 * k
    lamp = lambda k: "{:.0f} {:.0f}".format(*at_iso(.42 + .46 * k, 3.3, 7))
    return ("".join(tank(a, .5, .12, h, "ice") for a, h in ((.55, 88), (1.4, 98), (2.25, 88))) + "".join(block(i(k), 1.05, .4, 1.2, 40 if k < 4 else 48, "coal") for k in range(6))
            + block(.25, 2.5, 2.95, .8, 18, "shell") + "".join(f"<path d='M{lamp(k)}l9 4.5v6l-9 -4.5z' style='fill:{role('lamp')}'/>" for k in range(6)))


MODEL = {2: [tube(6.35, .55, .1, 64), tube(7.6, .55, .1, 64), faces(5.95, .85, .95, 1.45, 34), faces(7.2, .85, .95, 1.45, 34), faces(5.95, 2.3, .95, .55, 15), faces(7.2, 2.3, .95, .55, 15), *(tube(i, 3.45, .27, 16) for i in (6.7, 7.5, 8.3))],
         3: [*(sail(i, j, h, 24, t) for i, j, h, t in ((1.75, 5.5, 62, 12), (2.75, 5.6, 62, 50), (3.7, 5.7, 62, 84), (1.65, 6.7, 60, 70))), solar(2.65, 6.3, 1.0, .5), *(solar(i, j, 1.0, .58) for j in (7.1, 8.0) for i in (1.5, 2.65))],
         4: [*(tower(5.45, j, 58) for j in (6.2, 7.4, 8.6)), faces(6.3, 6.4, 1.0, .7, 20), faces(7.6, 6.4, 1.0, .7, 13)]}
_sea = [at_iso(*p) for p in ((6.1, 7.6), (9, 7.6), (9, 9), (6.1, 9))]
SEA = poly(_sea, "sea") + "".join(f"<path d='{ground((6.3, j), (8.8, j))}' style='fill:none;stroke:{role('white')}' stroke-dasharray='9 7' opacity='.6'/>" for j in (8.05, 8.5))
LINE = "".join(f"M{a[0]:.0f} {a[1]:.0f}Q{(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2 + 9:.0f} {b[0]:.0f} {b[1]:.0f}" for k in (-13, 13) for a, b in ((tuple(p + q for p, q in zip(at_iso(5.45, j, 45), (k, 0))), tuple(p + q for p, q in zip(at_iso(5.45, m, 45), (k, 0)))) for j, m in ((6.2, 7.4), (7.4, 8.6))))


def columns(k):
    """Une colonne par projet. Pleine si elle produit, orange si elle est en chantier, en pointillé si elle est prévue."""
    high = lambda c: f"{STEP / 100} * Colonnes[{c}]"
    hue = FAMILY[k][0]
    body = drum(17, high("Taille"), hue, "INT ( Colonnes[Taille] / 100 )", STEP) if k == 4 else (
        when("Colonnes[En service] > 0", prism(HALF, high("En service"), hue, trame="s")) + when("Colonnes[En chantier] > 0", prism(HALF, high("En chantier"), "work"))
        + when("Colonnes[Taille] > Colonnes[En service] + Colonnes[En chantier]", prism(HALF, f"{STEP / 100} * ( Colonnes[Taille] - Colonnes[En service] - Colonnes[En chantier] )", hue, "plan", "p" + str(k), f"{STEP / 100} * ( Colonnes[En service] + Colonnes[En chantier] )")))
    return each(f"FILTER ( ALL ( Colonnes ), Colonnes[N] = {k} )", f"<g transform='translate({N('Colonnes[X]')} {N('Colonnes[Y]')})'><g class='{S('IF ( ISBLANK ( __q ), "rise", "" )')}' style='{after('0.5 + 0.12 * Colonnes[Rang]')}'>{body}</g></g>", "Colonnes[Rang]")


def quarter(k):
    i, j = CORNERS[k]
    hue, (x, y) = FAMILY[k][0], at_iso(i + 3.72, j + 3.72)
    edge = "".join(f"{'ML'[n > 0]}{a:.0f} {b:.0f}" for n, (a, b) in enumerate(at_iso(*p) for p in ((i, j), (i + 4, j), (i + 4, j + 4), (i, j + 4)))) + "Z"
    lit = when(f"__q = {k}", f"<path class='fade' d='{edge}' style='fill:none;stroke:{role('accent')}' stroke-width='4' stroke-linejoin='round'/>")
    art = (tile(i, j, 4, 4) + lit + (plant() if k == 1 else (SEA if k == 4 else "") + f"<g class='m' style='fill:{role(hue + '-soft')};stroke:{role(hue + '-ink')}'>" + "".join(f"<path d='{d}'/>" for d in MODEL[k]) + "</g>" + (f"<path d='{LINE}' style='fill:none;stroke:{role(hue + '-ink')}' stroke-dasharray='3 2'/>" if k == 4 else "")) + columns(k)
           + f"<circle cx='{x:.0f}' cy='{y:.0f}' r='9' style='fill:{role(hue)}'/><text x='{x:.0f}' y='{y + 4:.0f}' text-anchor='middle' class='small b' style='fill:{role('white')}'>{k}</text>")
    return (f"<g transform='translate(0 {N(f'IF ( __q = {k}, -14, 0 )')})' opacity='{S(f'IF ( ISBLANK ( __q ) || __q = {k}, "1", "0.3" )')}'><g class='{S(f'IF ( ISBLANK ( __q ), "up", IF ( __q = {k}, "lift", "" ) )')}' style='animation-delay:{.15 * (k - 1):.2f}s'>{art}</g></g>")


CHOICE = "VAR __q = SELECTEDVALUE ( Etapes[N] ) "
puff = lambda i, h: steam(i, .5, h).replace(role('white'), role('puff'))
GROUND = svg(HERO[2], HERO[3], f"""<defs><radialGradient id='h'><stop offset='0' style='stop-color:{role('halo')};stop-opacity:.55'/><stop offset='1' style='stop-color:{role('halo')};stop-opacity:0'/></radialGradient></defs><ellipse cx='388' cy='350' rx='388' ry='200' fill='url(#h)'/>
<g transform='translate(388 350) scale(1 .5)' style='fill:none;stroke:{role('motif')}' opacity='.1'>{orbit(372, 16, '46 4 46 4', 160)}{orbit(340, 1.5, '1 1', 220, True)}</g>
<g transform='translate({SX:.1f} {SY:.1f}) scale({Z})'>{poly([at_iso(-.25, -.25), at_iso(9.25, -.25), at_iso(9.25, 9.25), at_iso(-.25, 9.25)], 'street')}{puff(.55, 88)}{puff(1.4, 98)}{puff(2.25, 88)}
<path d='{ground((2, 3.9), (2, 4.5), (4.5, 4.5))}' style='fill:none;stroke:{role('lamp')}' stroke-width='3' opacity='.5'/>{volt(ground((2, 3.9), (2, 4.5), (4.5, 4.5)), 12, 4, 'accent-strong')}<path d='{ground((4.5, 4.5), (6.9, 4.5), (6.9, 4))}{ground((4.5, 4.5), (4.5, 7), (4, 7))}{ground((4.5, 4.5), (5, 5))}' style='fill:none;stroke:{role('subtle')}' stroke-width='1.6' stroke-dasharray='5 4'/></g>""")


def site():
    inks = floors("s", STEP) + "".join(floors(f"p{k}", STEP, FAMILY[k][0] + "-ink", .7) for k in (2, 3))
    return svg(HERO[2], HERO[3], f"<defs>{inks}</defs><g transform='translate({SX:.1f} {SY:.1f}) scale({Z})'>{''.join(quarter(k) for k in (1, 2, 3, 4))}{block(4.2, 4.2, .6, .6, 9, 'accent')}</g>", CHOICE)


def marks():
    """La réponse, la légende et les étiquettes. Un choix les remplace toutes."""
    rows = "FILTER ( ALL ( Reperes ), Reperes[Vue] = __q + 0 )"
    share = lambda part, whole: f'FORMAT ( 100 * DIVIDE ( {part}, {whole} ), "0" )'
    floor = lambda n, stage="Etages[Ordre stade] > 0": f"SUMX ( FILTER ( ALL ( Etages ), Etages[N] = {n} && {stage} ), Etages[Étages] )"
    answer = (f'IF ( ISBLANK ( __q ), {dec("DIVIDE ( [Capacité actuelle], 1000 )")} & " GW en service, " & {dec("DIVIDE ( [Capacité 2030] - [Capacité actuelle], 1000 )")} & " GW à venir", SWITCH ( __q, 1, "Seul le charbon est en service", '
              f'2, {share(floor(2, "Etages[Ordre stade] = 3"), floor(2))} & " % du gaz a reçu des offres", 3, {num("SUMX ( FILTER ( ALL ( Colonnes ), Colonnes[N] = 3 ), Colonnes[En chantier] )")} & " MW en chantier sur " & {num(of(3, "MW"))}, '
              f'{share(floor(4, "Etages[Ordre stade] = 3"), floor(4))} & " % de l\'eau au stade des offres" ) )')
    legend = "".join(cube(x, 32, 8, hue, kind) + words(x + 14, 31, name, "small", "muted") for x, hue, kind, name in ((508, "coal", "solid", "En service"), (604, "work", "solid", "En chantier"), (706, "green", "plan", "Prévu")))
    legend += words(5, 54, "1 étage de colonne = 100 MW. Cuves : 1 étage = 100 Mm³ d'eau par an.", "small", "muted")
    return svg(HERO[2], HERO[3], f"<g class='up'>{words(4, 32, T(answer), 'head')}</g>" + label(rows, "Reperes[X]", "Reperes[Y]", "Reperes[Titre]", "Reperes[Texte]", "Reperes[Fil]", "Reperes[Large]", "NOT ISBLANK ( __q )", "Reperes[Y]", "IF ( ISBLANK ( __q ), 0.9, 0.3 )")
               + each(rows, f"<g class='pop' style='animation-delay:{N('IF ( ISBLANK ( __q ), 0.9, 0.3 )')}s'>{dot(N('Reperes[Point x]'), N('Reperes[Point y]'))}</g>") + f"<g>{legend}</g>", CHOICE)


# Les cartes ---------------------------------------------------------------------------
SIDE, AHEAD, YEAR_CARD = (24, 72, 292, 552), (1124, 72, 292, 552), (24, 640, 1392, 236)
ROW, FIRST_ROW = 50, 300  # les quatre lignes du choix


def programme():
    """Le total, ou le quartier choisi. Les quatre lignes portent le segment natif."""
    w, h = SIDE[2:]
    value = f'IF ( ISBLANK ( __q ), {dec("DIVIDE ( __all, 1000 )")}, IF ( __q = 4, {num(f"{WATER}")}, {dec("DIVIDE ( __mw, 1000 )")} ) )'
    note = (f'IF ( ISBLANK ( __q ), {dec("DIVIDE ( __all, [Capacité actuelle] )")} & " fois la puissance en service", IF ( __q = 4, FORMAT ( 100 * DIVIDE ( __md, __mds ), "0" ) & " % des investissements prévus", FORMAT ( 100 * DIVIDE ( __mw, __all ), "0" ) & " % de la puissance de 2030" ) )')
    parts, variables = "", ""
    for k in (1, 2, 3):
        start = " + ".join(f"__w{m}" for m in range(1, k)) or "0"
        variables += f"VAR __w{k} = 252 * DIVIDE ( {of(k, 'MW')}, __all ) "
        parts += f"<rect x='{N(f'20 + {start}')}' y='186' width='{N(f'__w{k} - 2')}' height='14' rx='3' style='fill:{role(FAMILY[k][0])}' opacity='{S(f'IF ( ISBLANK ( __q ) || __q = {k}, "1", "0.25" )')}'/>" + (f"<rect x='{N(f'20 + {start}')}' y='186' width='{N(f'__w{k} - 2')}' height='14' rx='3' fill='url(#v)'/>" if k > 1 else "")
    rows = "".join(line(20, FIRST_ROW + ROW * k, 272, FIRST_ROW + ROW * k, "tray") + cube(34, FIRST_ROW + ROW * k + 35, 10, FAMILY[k + 1][0]) for k in range(4))
    rows += each("ALL ( Quartiers )", words(272, N(f"{FIRST_ROW + 30} + {ROW} * ( Quartiers[N] - 1 )"), T("Quartiers[Écrit]"), "small", "rail-ink", True, "end"))
    body = (f"<defs><linearGradient id='r' x1='0' y1='0' x2='.5' y2='1'><stop offset='0' style='stop-color:{role('rail')}'/><stop offset='1' style='stop-color:{role('rail-deep')}'/></linearGradient><pattern id='v' width='6' height='6' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><path d='M0 0V6' style='stroke:{role('rail-deep')}' stroke-width='5' opacity='.5'/></pattern></defs>"
            f"<rect y='5' width='{w}' height='{h}' rx='20' style='fill:{role('shade')}' opacity='.12'/><rect width='{w}' height='{h}' rx='20' fill='url(#r)'/>" + words(20, 36, T('IF ( ISBLANK ( __q ), "Le programme 2030", ' + of("__q", "Quartier") + ' )'), "lead", "accent", True)
            + f"<g class='up'><text x='16' y='112' class='giant' style='fill:{role('rail-ink')}'>{T(value)}<tspan dx='8' class='title' style='fill:{role('rail-quiet')}'>{T('IF ( __q = 4, "Mm³/an", "GW" )')}</tspan></text></g>" + words(20, 146, T(note), "body", "rail-ink")
            + f"<g class='wide'>{parts}</g>" + words(20, 222, "plein : en service", "cap", "rail-quiet") + words(272, 222, "rayé : à venir", "cap", "rail-quiet", anchor="end")
            + words(20, 276, "Choisir un quartier", "title", "rail-ink") + rows + words(20, 526, "Un second clic revient au site entier.", "cap", "rail-quiet"))
    return svg(w, h + 8, body, CHOICE + f"VAR __all = [Capacité 2030] VAR __mw = {of('__q', 'MW')} VAR __md = {of('__q', 'Md DH')} VAR __mds = SUMX ( ALL ( Quartiers ), Quartiers[Md DH] ) " + variables, 0)


def ahead():
    """À droite : les étages rangés par stade publié, puis l'argent prévu, à l'échelle."""
    tall, base, shade = 196, 288, (None, None, .62, .46, .3, .1)
    variables = CHOICE + 'VAR __t = IF ( ISBLANK ( __q ), "green", ' + of("__q", "Teinte") + " ) " + "".join(f"VAR __e{k} = SUMX ( FILTER ( ALL ( Etages ), Etages[Ordre stade] = {k} && ( Etages[N] = __q || ISBLANK ( __q ) && Etages[N] < 4 ) ), Etages[Étages] ) + 0 " for k in range(1, 7))
    variables += "VAR __e = " + " + ".join(f"__e{k}" for k in range(1, 7)) + f" VAR __p = DIVIDE ( {tall}, __e ) "
    pile, rows, hue = "", "", S("__t")
    for k, name in enumerate(STADES, 1):
        under = " + ".join(f"__e{m}" for m in range(1, k)) or "0"
        look = prism(30, f"__p * __e{k}", "coal" if k == 1 else "work" if k == 2 else hue, "solid" if k < 3 else "plan", None, f"__p * ( {under} )", shade[k - 1])
        pile += when(f"__e{k} > 0", f"<g class='fade' style='animation-delay:{.12 * k:.2f}s'>{look}</g>")
        y = f"( {base - 8} - 34 * ( {' + '.join(f'IF ( __e{m} > 0, 1, 0 )' for m in range(1, k)) or '0'} ) )"
        count = f'FORMAT ( __e{k} * IF ( __q = 4, 100, 1 ), "#,0", "fr-FR" )'
        rows += when(f"__e{k} > 0", words(100, N(y), name, "small", "ink") + words(272, N(y), T(count), "lead", "ink", True, "end") + f"<path d='M100 {N(f'{y} + 9')}H272' style='stroke:{role('line')}'/>")
    title = 'IF ( ISBLANK ( __q ), "Où en sont les " & FORMAT ( __e, "#,0" ) & " blocs", IF ( __q = 4, "Où en sont les projets", "Où en sont les " & FORMAT ( __e, "#,0" ) & " blocs" ) )'
    one = plate(0, 0, 292, 316) + head(20, 34, T(title), "layers") + words(20, 56, T('IF ( __q = 4, "Mm³ par an, hors ligne HVDC", "1 bloc = 100 MW, arrondi" )'), "cap", "muted") + f"<g transform='translate(52 {base + 8})'>{pile}</g>" + rows
    foot, px = 520, .88
    cols = "".join(f"<g opacity='{S(f'IF ( ISBLANK ( __q ) || __q = {k}, "1", "0.3" )')}'><g transform='translate({x} {foot - 18})'><g class='rise' style='animation-delay:{.3 + .1 * k:.1f}s'>{prism(17, f'{px} * {of(k, 'Md DH')}', FAMILY[k][0], 'plan', None, '0', .34)}</g></g>" + words(x, N(f"{foot - 44} - {px} * {of(k, 'Md DH')}"), T(dec(of(k, "Md DH"))), "lead", "ink", True, "middle") + words(x, foot + 2, name, "cap", "muted", anchor="middle") + "</g>" for k, x, name in ((2, 56, "Gaz"), (3, 146, "Renouvelable"), (4, 236, "Eau, réseau")))
    two = f"<g>{plate(0, 332, 292, 220)}" + head(20, 366, T(dec("SUMX ( ALL ( Quartiers ), Quartiers[Md DH] )") + ' & " Md DH prévus"'), "coins") + words(20, 386, T('SWITCH ( __q + 0, 1, "Charbon : pas de montant publié", 3, "Hydrogène : montant non publié", "Investissement, Md DH" )'), "cap", "muted") + cols + "</g>"
    return svg(292, 560, one + two, variables)


def year():
    """L'année : quatre chiffres, chacun avec ses quatre colonnes à l'échelle depuis zéro."""
    w, h = YEAR_CARD[2:]
    variables, parts = "VAR __y = [An] ", ""
    for i, (name, measure, unit) in enumerate((("Chiffre d'affaires", "CA", "MDH"), ("EBITDA", "EBITDA", "MDH"), ("Résultat net", "Résultat net", "MDH, part du groupe"), ("Production", "Production", "GWh"))):
        at = (lambda y: f'Periodes[Période] = "" & ( {y} )') if measure == "Production" else (lambda y: f"Comptes[Année] = {y}")
        variables += "".join(f"VAR __v{i}{k} = CALCULATE ( [{measure}], {at(f'{2022 + k}')} ) " for k in range(4))
        variables += f"VAR __v{i} = CALCULATE ( [{measure}], {at('__y')} ) VAR __b{i} = CALCULATE ( [{measure}], {at('__y - 1')} ) VAR __d{i} = IF ( ISBLANK ( __b{i} ), BLANK (), DIVIDE ( __v{i} - __b{i}, __b{i} ) ) VAR __m{i} = DIVIDE ( 104, MAX ( MAX ( __v{i}0, __v{i}1 ), MAX ( __v{i}2, __v{i}3 ) ) ) "
        x = 300 + 274 * i
        change = S(f'IF ( ISBLANK ( __d{i} ), "{role("muted")}", IF ( __d{i} >= 0, "{role("good")}", "{role("bad")}" ) )')
        bars = "".join(f"<g transform='translate({x + 124 + 32 * k} 192)'><g class='rise' style='animation-delay:{.1 * k + .08 * i:.2f}s'><g opacity='{S(f'IF ( __y = {2022 + k}, "1", "0.34" )')}'>{prism(11, f'__m{i} * __v{i}{k}', 'gas')}</g></g></g>" + words(x + 124 + 32 * k, 212, f"{22 + k}", "cap", S(f'IF ( __y = {2022 + k}, "{role("ink")}", "{role("muted")}" )'), anchor="middle") for k in range(4))
        parts += line(x - 24, 34, x - 24, h - 26) + words(x, 44, name, "lead", "muted") + f"<g class='up'>{words(x - 1, 96, T(num(f'__v{i}')), 'num')}</g>" + words(x, 116, unit, "cap", "muted") + words(x, 192, T(f'IF ( ISBLANK ( __d{i} ), "1re année", {signed(f"100 * __d{i}")} & " %" )'), "lead", change, True) + words(x, 210, T(f'IF ( ISBLANK ( __d{i} ), "pas de comparaison", "sur un an" )'), "cap", "muted") + bars
    said = f'IF ( ISBLANK ( __d1 ), "EBITDA : " & {num("__v1")} & " MDH", "L\'EBITDA " & IF ( __d1 < 0, "recule de ", "progresse de " ) & {dec("100 * ABS ( __d1 )")} & " %" )'
    return svg(w, h + 8, plate(0, 0, w, h) + head(20, 42, T('"L\'année " & __y'), "calendar-days") + f"<g class='up'>{words(20, 92, T(said), 'lead', 'ink', True)}</g>" + words(20, 114, "Comptes consolidés publiés", "cap", "muted") + tray(20, 160, 232, 48) + parts, variables)


CARDS = {"Fond site": GROUND, "Card site": site(), "Card repères": marks(), "Card programme": programme(), "Card avancement": ahead(), "Card année": year()}
