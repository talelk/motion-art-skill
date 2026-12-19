"""SMART Tunisie, version 2 : un carnet de planches techniques.

L'idée : la vue éclatée est le compte, parce que les pièces d'un appareil s'écartent et montrent leur épaisseur. SMART vend des appareils ; chaque question ouvre l'un d'eux.
Écartées : un entrepôt de cartons (c'était la v1), un rayon de magasin (SMART vend en gros, pas au comptoir).
Langage : une feuille de dessin avec ses zones et son cartouche, une seule projection, un trait fin, métal et verre, des repères numérotés, des cotes. Le thème sombre est le tirage bleu de la même feuille.

question | objet | ce que vaut une marque | ce qu'un choix déplace | où lire les mêmes chiffres en natif
1. Marge : que garde SMART de 100 dinars ? | un téléphone éclaté en sept pièces | une lame : un dinar sur 100 | l'année change les épaisseurs, un repère sort sa pièce de l'axe et ouvre le détail | la nomenclature
2. Ventes : comment avancent-elles ? | six baies de serveurs, une par année | 1 U : dix millions de dinars | l'année choisie sort ses tiroirs et donne ses quatre écarts | la liste des trimestres
3. Gamme : que vend-elle, et à qui ? | quatre appareils | la façade : sa surface suit les ventes | l'appareil choisi s'ouvre en trois années, l'année change les tailles | les achats par marque
4. Trésorerie : combien de jours financer ? | un pied à coulisse | une graduation : un jour | les jours gagnés referment le bec mobile | la trésorerie par trimestre
"""
import json
from pathlib import Path

import baies
import coulisse
import eclate
import gamme
from frame import picture, slicer
from kit import blank, tabs_look
from native import Native, pick
from system import THEMES, box, role, svg, words
from trait import caps

V1 = Path(__file__).resolve().parent.parent / "smart"
LOGO = json.loads((V1 / "logo.json").read_text(encoding="utf-8"))
W, H = 1440, 900
PAGES = ["Marge", "Ventes", "Gamme", "Trésorerie"]
TABS, THEME_AT = (420, 40, 500, 36), (1252, 40, 144, 36)
BLOCK = (1060, 692, 336, 172)  # le cartouche
SHEETS = [("VUE ÉCLATÉE, 100 DINARS DE VENTES", "1 lame = 1 dinar", "États financiers individuels audités 2024 et", "2025 (2024 retraité), avis trimestriels du CMF."),
          ("BAIES, VENTES PAR TRIMESTRE", "1 U = 10 millions de dinars", "Avis CMF non audités, écarts calculés en milliers.", "T3 2021, T4 2025 : total audité moins trimestres."),
          ("APPAREILS, VENTES PAR FAMILLE", "surface = ventes", "Prospectus d'introduction, décembre 2021,", "pages 107 à 113."),
          ("PIED À COULISSE, CYCLE DE 2025", "1 trait = 1 jour", "États financiers 2025, notes 4, 5, 13, 21 et", "engagements. Avis trimestriels du CMF.")]


DATES = ["2023-2025", "T2 2026", "2018-2020", "2025"]


def sheet(i):
    """La feuille : papier quadrillé, zones, logo, plateaux des boutons, cartouche. Seul le thème la redessine."""
    drawing, scale, *source = SHEETS[i]
    zones = "".join(f"<path d='M{28 + 173 * k} 12V28M{28 + 173 * k} 872V888'/>" for k in range(1, 8)) + "".join(f"<path d='M12 {28 + 140.7 * k:.1f}H28M1412 {28 + 140.7 * k:.1f}H1428'/>" for k in range(1, 6))
    marks = "".join(caps(114 + 173 * k, 23.5, k + 1, "muted", "middle") for k in range(8)) + "".join(caps(x, f"{102 + 140.7 * k:.1f}", "ABCDEF"[k], "muted", "middle") for k in range(6) for x in (20, 1420))
    x, y, w, h = BLOCK
    block = (f"<rect x='{x + .5}' y='{y + .5}' width='{w - 1}' height='{h - 1}' style='fill:{role('surface')};stroke:{role('edge')}'/><path d='M{x} {y + 42.5}H{x + w}M{x} {y + 84.5}H{x + w}M{x} {y + 128.5}H{x + w}M{x + 252.5} {y}V{y + 84}' style='stroke:{role('line')}'/>"
             + caps(x + 12, y + 17, "DESSIN") + words(x + 12, y + 33, drawing, "small", "ink", True) + caps(x + 262, y + 17, "PLANCHE") + words(x + 262, y + 33, f"{i + 1} / 4", "body", "ink", True)
             + caps(x + 12, y + 59, "ÉCHELLE") + words(x + 12, y + 76, scale, "body") + caps(x + 262, y + 59, "DONNÉES") + words(x + 262, y + 76, DATES[i], "body")
             + words(x + 12, y + 103, source[0], "small", "muted") + words(x + 12, y + 119, source[1], "small", "muted")
             + words(x + 12, y + 147, "Rapport non officiel, comptes individuels,", "small", "ink", True) + words(x + 12, y + 163, "hors filiales. Logo : propriété de SMART.", "small", "muted"))
    return svg(W, H, f"""<defs><pattern id='g' width='20' height='20' patternUnits='userSpaceOnUse' x='8' y='8'><path d='M20 0H0V20' style='fill:none;stroke:{role('grid')}'/></pattern><radialGradient id='v' cx='.45' cy='.42' r='.8'><stop offset='0' style='stop-color:{role('paper')};stop-opacity:1'/><stop offset='.45' style='stop-color:{role('paper')};stop-opacity:.55'/><stop offset='1' style='stop-color:{role('paper-2')};stop-opacity:.5'/></radialGradient></defs>
<rect width='{W}' height='{H}' style='fill:{role('paper')}'/><rect x='28' y='28' width='1384' height='844' fill='url(#g)'/><rect width='{W}' height='{H}' fill='url(#v)'/>
<g style='fill:none;stroke:{role('edge')}'><rect x='12.5' y='12.5' width='1415' height='875' opacity='.5'/><rect x='28.5' y='28.5' width='1383' height='843' stroke-width='1.4'/><g opacity='.5'>{zones}</g></g>{marks}
<rect x='36' y='35' width='118' height='47' rx='3' style='fill:{role('patch')}'/><image x='41' y='37' width='108' height='43' href='data:image/png;base64,{LOGO['png']}'/>{words(166, 55, "Carnet de planches", "body", "ink", True)}{words(166, 72, "Rapport non officiel", "small", "muted")}
{box(*TABS, 'chassis', 'control')}{box(*THEME_AT, 'chassis', 'control')}{block}""")


CARDS = {**{f"Card feuille {i + 1}": sheet(i) for i in range(4)}, **eclate.CARDS, **baies.CARDS, **gamme.CARDS, **coulisse.CARDS}
COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "blue"),
          "Color croissance": pick([("[Sur un an] < 0", "red-ink")], "lime-ink"), "Color solde": pick([("[Trésorerie nette] < 0", "red")], "lime"),
          "Color piece": pick([("SELECTEDVALUE ( Pieces[Pièce] ) = 1", "lime-ink")], "ink")}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    put = lambda p, name, at, alt: picture(b, p, name, at, alt, 0)

    def start(i):
        p = blank(b, PAGES[i], grid, "paper")
        put(p, f"Card feuille {i + 1}", (0, 0, W, H), "Feuille de dessin : zones, logo et cartouche avec échelle et sources")
        x, y, w, h = TABS
        n = Native(b, p)
        n.tabs((x + 4, y + 4, w - 8, h - 8), len(PAGES))
        tabs_look(n, p, "on", "chassis", 10)
        x, y, w, h = THEME_AT
        slicer(b, p, "theme", (x + 4, y + 4, w - 8, h - 8), "Theme", "Theme", THEMES[0], count=2, size=9, radius=2)
        return p, n

    def choices(p, key, at, *field, **look):
        """Boutons natifs. Leur plateau sombre est dans l'image qui est dessous."""
        x, y, w, h = at
        return slicer(b, p, key, (x + 4, y + 4, w - 8, h - 8), *field, **{"radius": 2, **look})

    def tight(p, n, rows=0):
        """Dernier tableau posé : des filets fins, des lignes serrées."""
        o = p.visuals[-1]["visual"]["objects"]
        o["grid"][0]["properties"].update(rowPadding=b.lit(f"{rows}D"), gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("subtle"), gridHorizontalWeight=b.lit("1D"))
        o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("night-ink"), backColor=n.fixed("chassis"))

    tools = dict(b=b, col=col, m=m, left=left, put=put, start=start, choices=choices, tight=tight)
    return [marge(**tools), baies.page(**tools), gamme.page(**tools), coulisse.page(**tools)]


def marge(b, col, m, left, put, start, choices, tight):
    p, n = start(0)
    put(p, "Card titre marge", eclate.TITLE_AT, "La réponse : ce que SMART garde de 100 dinars de ventes")
    put(p, "Card axe", eclate.HERO, "Axe d'éclatement")
    put(p, "Card éclaté", eclate.HERO, "Téléphone éclaté en sept pièces : l'épaisseur de chacune est sa part de 100 dinars de ventes")
    piece = choices(p, "piece", (eclate.FIRST - 34.5 - 4, eclate.BALLOON - 4, 7 * eclate.STEP - 36 + 8, 38), "Pieces", "Pièce", None, count=7, gap=36, size=10, radius=15)
    put(p, "Card détail", eclate.DETAIL, "La pièce choisie sur trois exercices")
    put(p, "Card plateau années", (1180, 92, 216, 40), "Plateau du choix de l'exercice")
    choices(p, "exercice", (1180, 92, 216, 40), "Choix", "Exercice choisi", "2025", count=3)
    table = n.table("nomenclature", (36, 692, 564, 174), [(col("Pieces", "Pièce"), "Rep.", 40, left), (col("Pieces", "Désignation"), "Nomenclature, milliers de dinars", 206, {**left, "color": "Color piece"}), (m("Montant 2023"), "2023", 74), (m("Montant 2024"), "2024", 74), (m("Montant 2025"), "2025", 74), (m("Evolution 2025"), "25 / 24", 74)], (col("Pieces", "Pièce"), "Ascending"), "Compte de résultat par pièce, trois exercices")
    tight(p, n)
    p.interactions.append((piece, table))
    put(p, "Card taux", eclate.RATE_AT, "Taux de marge brute de chaque trimestre depuis 2022")
    return p


CARDS["Card plateau années"] = svg(216, 40, box(0, 0, 216, 40, "chassis", "control"))
