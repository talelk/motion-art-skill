"""Page « La cadence ».

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
À quel rythme livrer pour tenir 2030 et 2037 ? | le profil de montée des pilotes : le niveau de vol est le nombre d'avions, FL200 vaut 200 avions |
un petit avion sous l'axe, une livraison | le rythme et les retraits redessinent la montée, l'avion, les écarts et les livraisons | tableau année par année
"""
from system import BLEED, N, T, each, role, svg, tone, words

import data
import zellige as z
from zellige import PLANE, khatam, whole

BOX = (394, 112, 1002, 740)
X0, X1, Y0, PX = 62, 966, 566, 2.06
at = lambda year: round(X0 + (year - 2021) * (X1 - X0) / 16, 1)  # un repère marque la fin de son année
day = lambda date: at(date - 1)  # date décimale : le 26 septembre 2026 est avant le repère « fin 2026 »
up = lambda n: round(Y0 - PX * n, 1)
STEP = (X1 - X0) / 16
FIRST = 88  # avions prévus fin 2027, dernier point annoncé avant la grande commande

TABLES = {"Rythme": ([("Par année", "int64")], [(10,), (12,), (13,), (15,)]), "Retraits": ([("737 remplacés", "int64")], [(0,), (9,), (18,), (27,)]), "Annees": ([("Année civile", "int64"), ("Rang", "int64")], [(2027 + i, i) for i in range(1, 11)])}
PACE, OUT = "SELECTEDVALUE ( Rythme[Par année], 15 )", f"SELECTEDVALUE ( Retraits[737 remplacés], {data.OLD_JETS} )"
fleet = lambda i, p="__p", r="__r": f"( {FIRST} + {p} * {i} - ROUND ( {r} * {i} / 10, 0 ) )"
READ = f"VAR __p = {PACE} VAR __r = {OUT} "


def sky():
    """Niveaux de vol, années, Atlas en facettes, route annoncée et route réelle. Aucun choix ne les change."""
    levels = "".join(f"<path d='M{X0} {up(n)}H{X1 + 22}' stroke-width='1' stroke-dasharray='2 6' style='stroke:{role('subtle')}'/>" + words(X0 - 10, up(n) + 4, f"FL{n:03d}", "cap", "muted", True, "end") for n in (50, 100, 150, 200, 250))
    peaks = [(0, 0), (70, 44), (120, 22), (190, 78), (262, 34), (330, 96), (402, 48), (470, 112), (548, 52), (628, 92), (700, 40), (780, 82), (846, 30), (905, 56), (926, 0)]
    hill = ""
    for k, ((a, h), (c, i)) in enumerate(zip(peaks, peaks[1:], strict=False)):
        foot = (a + c) / 2
        hill += f"<path d='M{X0 + a} {Y0 - h}L{X0 + c} {Y0 - i}L{X0 + c} {Y0}H{X0 + a}Z' style='fill:{role('land')}' opacity='{.95 if k % 2 else .7}'/><path d='M{X0 + a} {Y0 - h}L{X0 + foot:.0f} {Y0}H{X0 + a}Z' style='fill:{role('strap')}' opacity='.14'/>"
    clouds = "".join(f"<g class='drift' style='animation-delay:-{d}s'><path d='M{x} {y}h{w}' stroke-width='7' stroke-linecap='round' style='stroke:{role('plaster')}'/><path d='M{x + 22} {y + 13}h{w - 60}' stroke-width='5' stroke-linecap='round' style='stroke:{role('plaster')}'/></g>" for x, y, w, d in ((130, 210, 120, 0), (330, 120, 150, 7), (560, 70, 110, 3), (840, 330, 110, 11)))
    years = "".join(words(at(y), Y0 + 20, str(y), "cap", "ink" if y in (2023, 2030, 2037) else "muted", y in (2023, 2030, 2037), "middle") for y in range(2021, 2038))
    real = "M" + "L".join(f"{at(2021) if x < 2022 else day(x)} {up(n)}" for x, n in data.TRACK)
    plan = f"M{day(2026.74)} {up(70)}L{at(2026)} {up(74)}L{at(2027)} {up(88)}"
    goal = f"M{at(2027)} {up(88)}L{at(2030)} {up(130)}L{at(2037)} {up(200)}"
    stars = "".join(f"<path d='{khatam(13)}' transform='translate({at(x)} {up(n)})' stroke-width='1.6' style='fill:{role(c + '-soft')};stroke:{role(c)}'/>" for x, n, c in ((2030, 130, "green"), (2037, 200, "sea")))
    now = f"<circle cx='{day(2026.74)}' cy='{up(70)}' r='5' style='fill:{role('red')}'/><circle class='ping' cx='{day(2026.74)}' cy='{up(70)}' r='6' style='fill:{role('red')}'/>"
    labels = words(at(2021.7), up(50) - 12, "50 avions", "small", "old", True, "middle") + words(day(2026.74) - 10, up(70) - 14, "70 aujourd'hui", "small hl", "red", True, "end") + words(at(2030) - 18, up(130) - 12, "Visé : 130 en 2030", "small hl", "green", True, "end")
    return svg(BOX[2], BOX[3], levels + clouds + hill + f"<path d='M{X0} {Y0}H{X1 + 22}' stroke-width='1.4' style='stroke:{role('ink')}'/>" + years
               + f"<path class='k' d='{goal}' stroke-width='5' stroke-dasharray='1 9' stroke-linecap='round' style='stroke:{role('strap')}' opacity='.8'/>"
               + f"<path class='k' d='{plan}' stroke-width='2.4' stroke-dasharray='5 4' style='stroke:{role('gold')}'/><path class='k' d='{real}' stroke-width='5' stroke-linecap='round' style='stroke:{role('red')}'/>" + stars + now + labels
               + words(X0 - 2, Y0 + 48, "Livraisons de la grande commande, un avion dessiné par avion livré", "small", "ink", True) + z.key(X0 + 430, Y0 + 48, "sea", "agrandit le parc") + z.key(X0 + 566, Y0 + 48, "old", "remplace un 737-800"))


def climb():
    """La montée choisie et ses livraisons."""
    point = lambda i: f'KR.Svg.Num ( {at(2027)} + {STEP:.2f} * {i} ) & " " & KR.Svg.Num ( {Y0} - {PX} * {fleet(i)} )'
    route = "{{s: \"M\" & CONCATENATEX ( GENERATESERIES ( 0, 10, 1 ), " + point("[Value]") + ", \"L\", [Value], ASC ) }}"
    end = f"{Y0} - {PX} * __f37"
    under = f"<path class='fade' d='{route}L{at(2037)} {Y0}H{at(2027)}Z' style='fill:{role('sea')}' opacity='.1'/>"
    body = under + f"<path class='k draw' pathLength='100' stroke-dasharray='100' d='{route}' stroke-width='4' stroke-linecap='round' style='stroke:{role('ink')}'/>"
    body += f"<g transform='translate({at(2037)} {N(end)}) rotate({N('90 - 57.3 * __s')})'><g class='pop' style='animation-delay:1.1s'><path d='{PLANE}' transform='scale(2.5)' stroke-width='1.4' style='fill:{role('red')};stroke:{role('canvas')}'/></g></g>"
    pill = lambda x, y, t, test, late: (f"<g transform='translate({x} {N(y)})'><g class='up' style='animation-delay:{late}s'><rect x='-48' y='-13' width='96' height='26' rx='13' style='fill:{tone(test, 'green', 'red')}'/>" + words(0, 4.5, T(t), "small", "canvas", True, "middle") + "</g></g>")
    gap = lambda n, goal: f'IF ( {n} = {goal}, "juste à temps", FORMAT ( {n} - {goal}, "+0;-0" ) & " avions" )'
    f30 = fleet(3)
    body += pill(at(2030) + 8, f"{Y0} - {PX} * MIN ( {f30}, 130 ) + 34", gap(f30, 130), f"{f30} >= 130", .7)
    body += pill(at(2037) - 18, f"{Y0} - {PX} * MIN ( __f37, 200 ) + 62", gap("__f37", 200), "__f37 >= 200", 1.2)
    # un avion par livraison : [Value] donne l'année (rang) et la place dans l'année
    rank, seat = "( INT ( [Value] / __p ) + 1 )", "MOD ( [Value], __p )"
    body += words(at(2037), N(f"{up(200)} + IF ( __f37 >= 200, 36, -24 )"), "Visé : 200", "small hl", "sea", True, "middle")  # toujours du côté opposé à l'avion
    old = f"( ROUND ( __r * {rank} / 10, 0 ) - ROUND ( __r * ( {rank} - 1 ) / 10, 0 ) )"
    used = lambda test: each(f"FILTER ( GENERATESERIES ( 0, 10 * __p - 1, 1 ), {seat} {test} {old} )", f"<use href='#d' x='{N(f'{at(2027) - 22:.1f} + {STEP:.1f} * {rank} + 17 * MOD ( {seat}, 3 )')}' y='{N(f'{Y0 + 72} + 17 * INT ( {seat} / 3 )')}'/>", "[Value]")
    body += f"<g class='fade' stroke-width='1.8' style='animation-delay:.5s'><g style='fill:{role('sea-soft')};stroke:{role('sea')}'>{used('>=')}</g><g style='fill:{role('old')};stroke:{role('old')}'>{used('<')}</g></g>"
    slope = f"VAR __f37 = {fleet(10)} VAR __s = 0.5 + ( __p - 10 ) * 0.03 "
    return svg(BOX[2], BOX[3], f"<defs><g id='d'><path d='{PLANE}' transform='scale(.52)'/></g></defs>{body}", READ + slope)


def title():
    f30 = fleet(3)
    reach = f"VAR __y = MINX ( FILTER ( Annees, {fleet('Annees[Rang]')} >= 200 ), Annees[Année civile] ) VAR __f37 = {fleet(10)} VAR __f30 = {f30} "
    l1 = f'IF ( ISBLANK ( __y ), "Il manque " & {whole("200 - __f37")}, "200 avions" )'
    l2 = 'IF ( ISBLANK ( __y ), "avions en 2037,", "en " & __y & "," )'
    l3 = f'IF ( __f30 >= 130, "et " & {whole("__f30")} & " dès 2030.", IF ( ISBLANK ( __y ), "et ", "mais " ) & {whole("130 - __f30")} & " de moins" )'
    l4 = 'IF ( __f30 >= 130, "La Coupe du monde est servie.", "que les 130 visés pour la Coupe du monde." )'
    more = words(0, 138, T(l4), "lead", "muted") + f"<g class='up' style='animation-delay:.35s'>{words(-3, 214, T(whole('10 * __p')), 'huge', 'red')}</g>" + words(132, 190, "avions à recevoir", "lead", "ink", True) + words(132, 211, T(f'"dont " & {whole("__r")} & " pour remplacer des 737-800"'), "small", "muted")
    more += words(0, 240, "de 2028 à 2037. Le prix et le financement ne sont pas publiés.", "small", "muted")
    return z.answer(340, 250, [(l1, "ink"), (l2, "ink"), (l3, "red")], more, READ + reach, gap=38)


CARDS = {"Card montée ciel": sky(), "Card montée": climb(), "Card montée titre": title(),
         "Card leviers": svg(340, 150, z.tray(0, 24, 340, 42, "Avions livrés par an, dès 2028") + z.tray(0, 102, 340, 42, "737-800 remplacés d'ici 2037, sur 27"), "", 0),
         "Card source cadence": svg(1002, 32, words(0, 10, "FL200 est un niveau de vol, ici 200 avions. Un repère marque la fin de l'année. Montée calculée : 88 avions fin 2027, plus les livraisons, moins les retraits étalés sur dix ans.", "cap", "muted") + words(0, 26, "RAM annonce 10 à 15 avions par an, 15 en moyenne dès 2028. Les retraits sont une hypothèse. Sources : Le360, Agence Ecofin, Al3omk, Aujourd'hui le Maroc, Financial Afrik.", "cap", "muted"), "", BLEED)}
ROW = "VAR __i = SELECTEDVALUE ( Annees[Rang] ) "
MEASURES = {"Annees": {"Avions calculés": (f"{READ}{ROW}RETURN IF ( ISBLANK ( __i ), BLANK (), {fleet('__i')} )", "#,0"), "Livrés": (f"VAR __p = {PACE} {ROW}RETURN IF ( ISBLANK ( __i ), BLANK (), __p * __i )", "#,0"), "Reste à gagner": ("VAR __f = [Avions calculés] RETURN IF ( ISBLANK ( __f ), BLANK (), __f - 200 )", "+#,0;-#,0;0")}}
NOTES = {"Avions calculés": "88 avions fin 2027, plus les livraisons au rythme choisi, moins les 737-800 remplacés, étalés sur dix ans. Calculé.", "Livrés": "Livraisons cumulées depuis 2028 au rythme choisi. Calculé."}
CHECKS = [("Avions en 2037, 15 par an et 27 retraits", "CALCULATE ( [Avions calculés], Annees[Rang] = 10 )", 211)]


def page(b, grid):
    from frame import picture
    from native import Native
    p = z.start(b, z.TABS[1], grid)
    picture(b, p, "Card montée ciel", BOX, "Profil de montée : avions réels en rouge, objectifs 130 en 2030 et 200 en 2037", 0)
    picture(b, p, "Card montée", BOX, "Montée calculée et livraisons par an, selon le rythme et les retraits choisis", 0)
    picture(b, p, "Card montée titre", (44, 118, 340, 250), "Réponse : année du 200e avion et écart pour 2030")
    picture(b, p, "Card leviers", (44, 388, 340, 150), "Deux leviers : rythme de livraison et 737-800 remplacés", 0)
    one = z.pick(b, p, "rythme", (48, 415, 332, 36), "Rythme", "Par année", 15, count=4, size=11)
    two = z.pick(b, p, "retraits", (48, 493, 332, 36), "Retraits", "737 remplacés", 27, count=4, size=11)
    assert one != two
    n, col = Native(b, p), lambda c: b.projection("Column", "Annees", c)
    n.table("années", (44, 560, 340, 296), [(col("Année civile"), "Année", 74, {"left": True}), (b.measure("Livrés"), "Livrés", 78), (b.measure("Avions calculés"), "Parc", 78), (b.measure("Reste à gagner"), "Face à 200", 98)], (col("Année civile"), "Ascending"), "Livraisons cumulées, parc et écart à 200, année par année")
    z.ledger(b, p, 2)
    picture(b, p, "Card source cadence", (394, 852, 1002, 32), "Méthode et sources")
    z.finish(b, p)
    return p
