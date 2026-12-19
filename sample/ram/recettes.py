"""Page « Les recettes ».

question | objet | ce que vaut une marque | ce qu'un choix déplace | visuel natif qui donne les mêmes chiffres
D'où viendront les 94 milliards de dirhams ? | un seul avion de la rosace, vu de près, dont la cabine est pavée |
une tesselle de la cabine, un milliard de dirhams par an | l'année de départ repave la cabine : recettes déjà là, puis les trois causes de la hausse | tableaux des causes et des comptes
"""
from system import BLEED, N, T, each, role, svg, tone, words

import data
import zellige as z
from zellige import DIAMOND, NB, khatam, one, whole

BOX = (44, 196, 1352, 408)
CABIN, PITCH, MID = 190, 21.2, 204  # première tesselle, pas, axe de l'avion
HUES = ["sea", "green", "gold"]
TABLES = {
    "Départs": ([("Départ", "string"), ("Parc", "int64"), ("Voyageurs M", "double"), ("Recettes Md", "double")], data.BASES),
    "Causes": ([("Départ", "string"), ("Cause", "string"), ("Rang", "int64"), ("Effet", "double"), ("Avant", "string"), ("Après", "string")],
               [(b[0], c, i + 1, round(data.effects(b)[i], 4), *t) for b in data.BASES for i, (c, t) in enumerate(zip(data.CAUSES, (
                   (str(b[1]), "200"), (f"{b[2] / b[1] * 1000:.0f}{NB}000", f"{31.6 / 200 * 1000:.0f}{NB}000"), (f"{b[3] / b[2] * 1000:,.0f}".replace(",", NB), f"{94 / 31.6 * 1000:,.0f}".replace(",", NB))), strict=True))]),
    "Comptes": ([("Poste", "string"), ("MDH 2024", "int64"), ("MDH 2025", "int64"), ("Ordre", "int64")], [(*a, i) for i, a in enumerate(data.ACCOUNTS, 1)])}
BASE = f'SELECTEDVALUE ( \'Départs\'[Départ], "{data.BASES[-1][0]}" )'
effect = lambda k: f"SUMX ( FILTER ( ALL ( Causes ), Causes[Départ] = __b && Causes[Rang] = {k} ), Causes[Effet] )"
READ = f"VAR __b = {BASE} VAR __r0 = MAXX ( FILTER ( ALL ( 'Départs' ), 'Départs'[Départ] = __b ), 'Départs'[Recettes Md] ) VAR __e1 = {effect(1)} VAR __e2 = {effect(2)} VAR __e3 = {effect(3)} "


def jet():
    """L'avion vu de dessus, nez à droite. Ailes et empennage sortent de l'image."""
    a, b = MID - 46, MID + 46
    wing = f"M812 {a}L640-40H540L622 {a}ZM812 {b}L640 448H540L622 {b}Z"
    tail = f"M206 {a + 12}L132 {a - 66}H86L128 {a + 20}ZM206 {b - 12}L132 {b + 66}H86L128 {b - 20}Z"
    body = f"M60 {MID}Q96 {a + 14} 190 {a}H1180Q1276 {a + 4} 1326 {MID}Q1276 {b - 4} 1180 {b}H190Q96 {b - 14} 60 {MID}Z"
    engines = "".join(f"<rect x='680' y='{y}' width='84' height='34' rx='15' style='fill:{role('strap')};stroke:{role('strap')}' stroke-width='1.4'/>" for y in (52, 322))
    streaks = "".join(f"<path class='flow' pathLength='100' d='M1352 {y}H0' stroke-width='1.4' stroke-dasharray='6 44' style='stroke:{role('strap')};animation-duration:{d}s' opacity='.55'/>" for y, d in ((22, 7), (96, 9), (312, 8), (388, 6)))
    trim = f"<path d='{wing}' style='fill:{role('plaster')};stroke:{role('strap')}' stroke-width='1.6'/><path d='{tail}' style='fill:{role('hub')}'/>" + "".join(f"<path d='{khatam(11)}' transform='translate(134 {y})' style='fill:{role('hub-on')}' opacity='.9'/>" for y in (a - 30, b + 30))
    glass = f"<path d='M1268 {MID - 25}Q1292 {MID - 14} 1303 {MID}Q1292 {MID + 14} 1268 {MID + 25}L1254 {MID + 19}Q1262 {MID} 1254 {MID - 19}Z' style='fill:{role('ink')}' opacity='.82'/>"
    return svg(BOX[2], BOX[3], streaks + engines + trim + f"<path d='{body}' style='fill:{role('surface')};stroke:{role('strap')}' stroke-width='1.8'/>{glass}")


def cabin():
    """94 tesselles, deux rangées. Pleines : recettes de départ. Contours : la hausse, par cause."""
    place = f"x='{N(f'{CABIN + PITCH / 2:.1f} + {PITCH} * INT ( ( [Value] - 1 ) / 2 )')}' y='{N(f'{MID - 15} + 30 * MOD ( [Value] - 1, 2 )')}'"
    tiles, ahead = "", f'__b = "{data.BASES[-1][0]}"'  # la dernière année de départ est une prévision : en contour
    steps = ["0", "__r0", "__r0 + __e1", "__r0 + __e1 + __e2", "94"]
    for k, hue in enumerate(["red", *HUES]):
        look = f"fill:{tone(ahead, 'red-soft', 'red')};stroke:{role(hue)}" if not k else f"fill:{role(hue + '-soft')};stroke:{role(hue)}"
        tiles += f"<g class='fade' style='{look};animation-delay:{.25 * k:.2f}s'>" + each(f"FILTER ( GENERATESERIES ( 1, 94, 1 ), [Value] - 0.5 > {steps[k]} && [Value] - 0.5 <= {steps[k + 1]} )", f"<use href='#m' {place}/>", "[Value]") + "</g>"
    x = lambda e: f"{CABIN} + {PITCH / 2} * ( {e} )"
    tag = lambda at, y, dy, text, value, hue, late: f"<g transform='translate({N(at)} 0)'><g class='up' style='animation-delay:{late}s'><path d='M0 {MID + (dy * 46)}V{y + (14 if dy < 0 else -14)}' stroke-width='1.4' style='stroke:{role(hue)}'/><rect x='-100' y='{y - 15}' width='200' height='30' rx='15' style='fill:{role(hue)}'/>" + f"<text x='0' y='{y + 5}' class='small' text-anchor='middle' style='fill:{role('canvas')}'>{T(text) if '__' in text else text} <tspan class='b'>{T(value)}</tspan></text></g></g>"
    md = f' & "{NB}Md"'
    tags = tag(x("__r0 / 2"), 118, -1, f'IF ( {ahead}, "Prévu en 2026 :", "En " & __b & " :" )', f'IF ( {ahead}, "plus de 25", {one("__r0")} )' + md, "red", .5) + tag(x("__r0 + __e1 / 2"), 290, 1, "Plus d'avions", '"+" & ' + one("__e1") + md, "sea", .7)
    tags += tag(x("__r0 + __e1 + __e2 / 2") + " - 30", 118, -1, "Par avion", '"+" & ' + one("__e2") + md, "green", .9) + tag(x("__r0 + __e1 + __e2 + __e3 / 2"), 290, 1, "Recette unitaire", '"+" & ' + one("__e3") + md, "gold", 1.1)
    return svg(BOX[2], BOX[3], f"<defs><path id='m' d='{DIAMOND}' transform='scale(2 2.5)' stroke-width='.7'/></defs>{tiles}{tags}", READ)


def title():
    share = "DIVIDE ( 100 * __e1, __e1 + __e2 + __e3 )"
    l1 = f'{whole(share)} & " % de la hausse viendrait du nombre d\'avions."'
    return svg(900, 96, f"<g class='up'>{words(0, 34, T(l1), 'head')}</g>" + words(0, 66, T(f'IF ( __b = "{data.BASES[-1][0]}", "De plus de 25", "De " & {one("__r0")} ) & " à 94 milliards de dirhams par an. Le reste : plus de voyageurs par avion et une recette par voyageur plus haute."'), "lead", "muted"), READ, BLEED)


CARDS = {"Card jet": jet(), "Card cabine": cabin(), "Card recettes titre": title(),
         "Card plateau départ": svg(340, 68, z.tray(0, 24, 340, 44, "Année de départ"), "", 0),
         "Card causes tête": svg(560, 44, words(0, 14, "Trois causes, une multiplication", "title") + words(0, 34, "Recettes = avions × voyageurs par avion × recette par voyageur. Calculé.", "small", "muted"), "", BLEED),
         "Card comptes tête": svg(560, 44, words(0, 14, "Ce que la compagnie met déjà sur la table", "title") + words(0, 34, "Investissements multipliés par 12 en un an, dette en hausse de 15 %.", "small", "muted"), "", BLEED),
         "Card source recettes": svg(1352, 32, words(0, 10, "Une tesselle vaut un milliard de dirhams. La recette par voyageur est le chiffre d'affaires total divisé par les voyageurs. 2025 est absent : 7,5, 8 ou 8,8 millions de voyageurs selon la source. 2026 est une prévision (PLF 2027).", "cap", "muted") + words(0, 26, "Parc de fin d'année, 52 avions fin 2024 par calcul. Compagnie seule. De janvier à avril 2026, résultat net de -71 MDH, contre -58 un an plus tôt. Sources : Air Journal, Hespress, Le360 et Visa-Algérie, qui citent le rapport officiel.", "cap", "muted"), "", BLEED)}
SEL = f"VAR __b = {BASE} "
text = lambda c: f"{SEL}VAR __c = SELECTEDVALUE ( Causes[Cause] ) RETURN MAXX ( FILTER ( ALL ( Causes ), Causes[Départ] = __b && Causes[Cause] = __c ), Causes[{c}] )"
MEASURES = {"Causes": {"Au départ": (text("Avant"), None), "En 2037": (text("Après"), None), "Hausse Md DH": (text("Effet"), "+0.0")},
            "Comptes": {"2024 (MDH)": ("SUM ( Comptes[MDH 2024] )", "#,0"), "2025 (MDH)": ("SUM ( Comptes[MDH 2025] )", "#,0"), "Variation": ("DIVIDE ( [2025 (MDH)], [2024 (MDH)] ) - 1", "+0 %;-0 %")}}
COLORS = {"Color cause": z.native.pick([(f'SELECTEDVALUE ( Causes[Cause] ) = "{c}"', h) for c, h in zip(data.CAUSES[:2], HUES[:2], strict=True)], "gold")}
NOTES = {"Hausse Md DH": "Part de la cause dans la hausse des recettes jusqu'à 94 Md DH. Partage logarithmique : les trois parts donnent la hausse exacte. Calculé."}
CHECKS = [("Chiffre d'affaires 2025, MDH", "CALCULATE ( [2025 (MDH)], Comptes[Ordre] = 1 )", 21529), ("Hausse due aux avions depuis 2026, Md DH", f"CALCULATE ( SUM ( Causes[Effet] ), Causes[Départ] = \"{data.BASES[-1][0]}\", Causes[Rang] = 1 )", round(data.effects(data.BASES[-1])[0], 2), .01)]


def page(b, grid):
    from frame import picture
    from native import Native
    p = z.start(b, z.TABS[3], grid)
    picture(b, p, "Card jet", BOX, "Un avion vu de dessus", 0)
    picture(b, p, "Card cabine", BOX, "Cabine pavée de 94 tesselles, un milliard de dirhams chacune : recettes de départ et trois causes de hausse", 0)
    picture(b, p, "Card recettes titre", (44, 112, 900, 96), "Réponse : part de la hausse due au nombre d'avions")
    picture(b, p, "Card plateau départ", (1056, 100, 340, 68), "Année de départ", 0)
    z.pick(b, p, "départ", (1060, 128, 332, 36), "Départs", "Départ", data.BASES[-1][0], count=3, size=10)
    n, col = Native(b, p), lambda t, c: b.projection("Column", t, c)
    picture(b, p, "Card causes tête", (44, 612, 560, 44), "Trois causes de la hausse")
    n.table("causes", (44, 660, 640, 130), [(col("Causes", "Cause"), "Cause", 210, {"left": True, "color": "Color cause"}), (b.measure("Au départ"), "Au départ", 130), (b.measure("En 2037"), "En 2037", 130), (b.measure("Hausse Md DH"), "Hausse, Md DH", 150)], (b.measure("Hausse Md DH"), "Descending"), "Avions, voyageurs par avion, recette par voyageur en dirhams, et effet de chacun")
    z.ledger(b, p, 5)
    picture(b, p, "Card comptes tête", (756, 612, 560, 44), "Comptes 2024 et 2025")
    n.table("comptes", (756, 660, 640, 184), [(col("Comptes", "Poste"), "Millions de dirhams", 250, {"left": True}), (b.measure("2024 (MDH)"), "2024", 120), (b.measure("2025 (MDH)"), "2025", 120), (b.measure("Variation"), "Variation", 120)], (b.measure("2025 (MDH)"), "Descending"), "Comptes de la compagnie, 2024 et 2025")
    z.ledger(b, p, 5)
    picture(b, p, "Card source recettes", (44, 852, 1352, 32), "Méthode et sources")
    z.finish(b, p)
    return p
