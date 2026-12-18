"""Le récit : 86 points, un pour 100 MW, qui changent de place à chaque chapitre.

Power BI recharge l'image à chaque choix. Le mouvement reste continu, car l'image connaît aussi la place du chapitre précédent et part de là.
Le film joue les cinq chapitres dans une seule image. Sans animation, il montre le dernier.
"""
from system import N, S, T, box, each, role, svg, when, words
from story import travel_css

from commun import M, Q, W, dec, foot, num, scene, section, volt
from data import CHAPTERS, CLUSTERS, LANES, MAP, STAGES, STORY_MAP, TOWERS, at

HUES = {"Charbon": "ice", "Gaz": "sky", "Renouvelable": "volt"}
SHOT = 6  # secondes par chapitre
SIZES = ("1", "1.35", "1.3", ".62", "1")  # taille des points à chaque chapitre
count = lambda test="": f"COUNTROWS ( FILTER ( ALL ( Points ), {test} ) )" if test else "COUNTROWS ( ALL ( Points ) )"
stage_ = lambda k: count(f'Points[Stade] = "{STAGES[k]}"')
of = lambda use: f"Points[Destination] = {Q}{use}{Q}"
VARS = (f'VAR __n = SELECTEDVALUE ( Recit[Numero], 0 ) VAR __all = {count()} VAR __coal = {stage_(0)} VAR __new = __all - __coal VAR __site = {stage_(1)} VAR __bids = {stage_(2)} VAR __deal = {stage_(3)} VAR __mute = {stage_(4)} '
        f'VAR __gas = {count(f"Points[Techno] = {Q}Gaz{Q}")} VAR __h2 = {count(of("Hydrogène vert"))} VAR __line = {count(of("Ligne HVDC"))} VAR __water = {count(of("Dessalement et eau"))} VAR __law = {count(of("Projets loi 13-09"))} VAR __lost = __h2 + __water + __law - __site ')
gw = lambda e: dec(f"DIVIDE ( {e}, 10 )")
share = lambda a, b: num(f"100 * DIVIDE ( {a}, {b} )")


size = lambda n: f"SWITCH ( {n}, " + ", ".join(f'{k}, "{v}"' for k, v in enumerate(SIZES, 1)) + ', "1" )'


def say(one, two, *notes):
    """Le titre du chapitre, puis ses deux lignes de précision."""
    late = lambda s: f" style='animation-delay:{s}s'"
    return (f"<g class='up'>{words(M - 1, 130, T(one), 'head', 'white')}</g><g class='up'{late('.12')}>{words(M - 1, 174, T(two), 'head', 'volt')}</g>"
            f"<g class='up'{late('.24')}>{''.join(words(M, 204 + 20 * k, T(n), 'body', 'on-blue') for k, n in enumerate(notes))}</g>")


def tag(x, y, name, dax, hue="white", anchor="middle"):
    return words(x, y, name, "small", "on-blue", anchor=anchor) + words(x, y + 23, T(dax), "lead", hue, True, anchor)


def today():
    tail = f"<path d='M1062 399L1170 507' style='stroke:{role('sky')}' stroke-width='16' opacity='.5'/>"  # la barre du Q
    return (tail + f"<circle cx='985' cy='322' r='62' style='fill:none;stroke:{role('coast')}' stroke-width='1.5' opacity='.5'/><text x='985' y='336' text-anchor='middle' class='hero' style='fill:{role('white')};font-size:46px'>{T('"" & __coal')}</text>"
            + words(985, 358, "points allumés", "small", "on-blue", anchor="middle") + words(1230, 300, T('"+ " & __new'), "num", "coast") + words(1230, 322, "points à construire", "small", "on-blue"))


def target():
    names = {"Charbon": "__coal", "Gaz": "__gas", "Renouvelable": "( __new - __gas )"}
    return "".join(tag(x, y + 172, t, f'{gw(names[t])} & " GW, " & {share(names[t], "__all")} & " %"') for t, (x, y) in CLUSTERS.items())


def uses():
    label = {"Centrale de Jorf Lasfar": ("Jorf Lasfar", "charbon"), "Tahaddart": ("Tahaddart", "gaz"), "Hydrogène vert": ("Hydrogène", "vert"), "Ligne HVDC": ("Ligne HVDC", "vers le Centre"), "Dessalement et eau": ("Dessalement", "et eau"), "Projets loi 13-09": ("Loi 13-09", "projets")}
    return f"<path d='M540 488H1390' style='stroke:{role('coast')}' stroke-width='1.5' opacity='.6'/>" + "".join(words(x + 32, 508, label[k][0], "body", "white", True, "middle") + words(x + 32, 524, label[k][1], "small", "on-blue", anchor="middle") for k, x in TOWERS.items()) + "".join(
        words(x + 32, N(f"430 - 32 * INT ( ( {n} - 1 ) / 3 )"), T(f'{gw(n)} & " GW"'), "lead", "white", True, "middle") for x, n in zip(TOWERS.values(), ("__coal", "__gas", "__h2", "__line", "__water", "__law")))


_a, _b = at(24.9, -15.1), at(32.2, -7.9)
CABLE = f"M{_a[0]} {_a[1]}C{_a[0] + 92} {_a[1] - 34} {_b[0] - 34} {_b[1] + 118} {_b[0]} {_b[1]}"  # la ligne HVDC prévue, du Sud au Centre


def land():
    x, y, k = STORY_MAP
    return (f"<g transform='translate({x - 560 * k:.1f} {y - 72 * k:.1f}) scale({k})'><path d='{MAP['land']}' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='1.2'/>{volt(CABLE, 12, 3, 'volt')}</g>"
            + words(846, 98, "Tahaddart, gaz, et premier parc éolien", "small", "white", True) + words(660, 196, "Jorf Lasfar", "small", "white", True, "end") + words(498, 412, "Éolien HVDC", "small", "white", True, "end")
            + words(1128, 262, T('__lost & " points sans lieu publié"'), "lead", "white", True) + words(1128, 280, "hydrogène, eau et loi 13-09", "small", "on-blue"))


def progress():
    label = ("En service", "En chantier", "Offres reçues", "Accord ou foncier", "Non publié")
    number = ("__coal", "__site", "__bids", "__deal", "__mute")
    rows = "".join(words(560, y + 5, label[k], "lead", "volt" if k == 1 else "white", True) + words(722, y + 5, T('"" & ' + number[k]), "lead", "on-blue", True, "end") for k, y in enumerate(LANES))
    x, y = 760, LANES[1]
    return rows + f"<circle class='ping' cx='{x}' cy='{y}' r='11' style='fill:none;stroke:{role('volt')}' stroke-width='2'/>" + words(x + 22, y + 5, "Parc éolien de Boujmil, 96 MW", "body", "volt")


SHOTS = [
    (say(f'"Aujourd\'hui, " & {gw("__coal")} & " GW,"', '"tout au charbon."', '"Un point vaut 100 MW."', '"Les points pâles restent à construire."'), today()),
    (say(f'"En 2030, " & {gw("__all")} & " GW,"', f'{dec("DIVIDE ( __all, __coal )")} & " fois la capacité actuelle."', '"Le charbon garde ses points,"', f'"mais sa part tombe à " & {share("__coal", "__all")} & " %."'), target()),
    (say('"L\'hydrogène vert prend"', f'{share("__h2", "__new")} & " % du neuf."', '"C\'est le plus gros bloc à construire,"', '"devant le gaz et la ligne HVDC."'), uses()),
    (say('"Le gaz au Nord,"', '"le grand éolien au Sud."', '"Les positions sont indicatives."', '"La ligne HVDC relierait le Sud au Centre."'), land()),
    (say('__new & " points à ajouter,"', 'IF ( __site = 1, "un seul est en chantier.", __site & " sont en chantier." )', '__bids & " ont reçu des offres, " & __deal & " en sont à l\'accord"', '"ou au foncier. Situation au 17 septembre 2026."'), progress()),
]


def dots(kind):
    """Les points d'une technologie. La couleur et l'allumage sont sur le groupe, une seule fois."""
    on = 'IF ( CONTAINSSTRING ( __on, Points[Stade] ), "", ";opacity:.12" )'
    rows = f'FILTER ( ALL ( Points ), Points[Techno] = "{kind}" )'
    film = each(rows, "<use href='#p' class='film' style='" + ";".join(f"--{c}:{S(f'Points[P{k}]')}" for k, c in enumerate("abcde", 1)) + f";animation-delay:{S('FORMAT ( Points[Point] * 8, "0", "en-US" )')}ms{S(on)}'/>")
    at = lambda shift: "SWITCH ( __n" + (' - 1' if shift else '') + ", 1, Points[P1], 2, Points[P2], 3, Points[P3], 4, Points[P4], 5, Points[P5], " + '"985px,322px" )'
    step = each(rows, f"<use href='#p' class='move' style='--a:{S(at(True))};--b:{S(at(False))};animation-delay:{S('FORMAT ( Points[Point] * 6, "0", "en-US" )')}ms{S(on)}'/>")
    late = kind != "Charbon"
    look = S('SWITCH ( __n, 0, "lit", 2, "dawn", "" )') if late else ""
    pale = S('IF ( __n = 1, ";opacity:.16", "" )') if late else ""
    return f"<g class='{look}' style='fill:{role(HUES[kind])}{pale}'>{when('__n = 0', film, step)}</g>"


def reel():
    """Les décors : un seul au choix, ou les cinq l'un après l'autre dans le film."""
    out = ""
    for k, (words_, decor) in enumerate(SHOTS, 1):
        show = f"<g class='{'last' if k == 5 else 'shot'}' style='animation-delay:{SHOT * (k - 1)}s'>{decor}{words_}</g>"
        out += when(f"__n = 0", show, when(f"__n = {k}", f"<g class='fade' style='animation-delay:.5s'>{decor}</g>{words_}"))
    return out


def clock():
    """Cinq traits sous le choix : le chapitre en cours, ou l'avancée du film."""
    x = lambda k: M + 82 * k
    bars = "".join(box(x(k), 394, 74, 4, "tray", 2) + when("__n = 0", f"<g class='wide' style='animation-duration:{SHOT}s;animation-timing-function:linear;animation-delay:{SHOT * k}s'>{box(x(k), 394, 74, 4, 'volt', 2)}</g>", when(f"__n > {k}", box(x(k), 394, 74, 4, "volt", 2))) for k in range(5))
    key = "".join(f"<circle cx='{x_}' cy='430' r='6' style='fill:{role(HUES[t])}'/>" + words(x_ + 13, 434, t, "small", "white") for t, x_ in (("Charbon", 46), ("Gaz", 138), ("Renouvelable", 204)))
    return bars + key + words(M, 462, "Cliquer une colonne sous la scène isole ses points.", "small", "on-blue")


STORY = scene(f"{reel()}{''.join(dots(k) for k in HUES)}{box(M, 262, 408, 116, 'tray', 'tile')}{clock()}", "Un point = 100 MW, cible 2030, projets à 100 %",
              'VAR __on = CONCATENATEX ( VALUES ( Points[Stade] ), Points[Stade], "|" ) ' + VARS,
              f"<g id='p'><circle r='10.5' opacity='.22'/><circle r='7.5'/></g><style>{travel_css(SHOT, SIZES)}.move{{--s:{S(size("__n - 1"))};--z:{S(size("__n"))}}}</style>")


def lesson(k, figure, unit, *text):
    y = 68 + 66 * k
    return f"<text x='{M + 960}' y='{y + 12}' class='num' style='fill:{role('blue')}'>{T(figure)}<tspan class='lead' dx='4' style='fill:{role('muted')}'>{unit}</tspan></text>" + "".join(words(M + 1054, y - 4 + 18 * i, T(t), "body", "ink") for i, t in enumerate(text))


FACTS = svg(W, 290, section(M, 22, 480, "De quoi sont faits les points", "GW") + section(M + 530, 22, 380, "Où en est la capacité", "GW") + section(M + 960, 22, 400, "Ce que disent les chiffres", "calculé")
            + lesson(0, share("__deal + __mute", "__new"), "%", '"de la capacité nouvelle n\'a"', '"ni offre ni chantier publié."')
            + lesson(1, share("__h2", "__new"), "%", '"tient à un seul bloc, l\'hydrogène"', '"vert, qui en est au foncier."')
            + lesson(2, share("__coal + __site", "__all"), "%", '"de la cible 2030 tourne déjà"', '"ou se construit."')
            + "".join(f"<path d='M{x} 12V258' style='stroke:{role('line')}'/>" for x in (M + 505, M + 935))
            + foot("Source : présentation du 17 septembre 2026, pages 12 et 13. Capacités arrondies à 100 MW. « Non publié » : le document ne dit rien de l'avancement. Maquette non officielle."), VARS)
