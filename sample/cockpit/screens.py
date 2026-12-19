"""Rapport TAQA Morocco, édition application.

L'idée : le bloc est l'unité. Un étage vaut toujours une quantité écrite sur la page, plein s'il existe, en fil de fer s'il est prévu.
Une seule main pour les quatre pages : perspective isométrique, dalles claires, une couleur par famille, l'orange pour les travaux.

Contrat de chaque page : question | objet | ce que vaut une marque | ce qu'un choix déplace | où lire les mêmes chiffres en natif
1. Vue d'ensemble : d'où part l'entreprise, où va-t-elle ? | le site en quatre quartiers | un étage : 100 MW, ou 100 Mm³ par an pour les cuves | le quartier s'allume, les autres pâlissent, réponse, étiquettes et cartes suivent | les tableaux de Projets et de Finances
2. Projets : lequel avance, lequel attend ? | la ligne électrique et ses six dalles | un étage : 100 MW ou 100 Mm³ par an, sur la même base | les métiers retenus restent vifs, le projet le plus avancé change | la liste des projets
3. Centrale : quand s'arrête-t-elle, que vaut un point de disponibilité ? | les six unités | un étage : cinq jours d'arrêt ; un cube : 1 % du temps | les colonnes de jours changent d'unité, les cubes suivent l'objectif | les périodes et les arrêts
4. Finances : où va l'argent, qu'est-ce qui explique l'écart ? | l'argent qui traverse une porte | un carreau de large : 3 000 MDH | les largeurs, la marge et les six causes suivent les deux années | les comptes
"""
import accueil
import app
from blocs import CSS  # noqa: F401  (lu par report.py)
import centrale
import finances
import projets
from commun import mark
from data import GOALS, PERIODS, YEARS
from frame import picture, slicer
from kit import blank
from native import Native, pick
from system import RADIUS, THEMES, box, role, svg, words

PAGES = ["Vue d'ensemble", "Projets", "Centrale", "Finances"]
W, H = 1440, 900
TABS, THEME_AT = (476, 18, 488, 40), (1256, 18, 160, 40)


def frame():
    """Le fond, la marque, les plateaux des boutons natifs. Seul le thème le redessine."""
    logo = mark().replace(role("white"), role("logo")).replace("translate(40 20) scale(.98)", "translate(24 14) scale(.98)")
    return svg(W, H, f"""<defs><radialGradient id='g' cx='.5' cy='.38' r='.75'><stop offset='0' style='stop-color:{role('glow')}'/><stop offset='1' style='stop-color:{role('canvas')}'/></radialGradient></defs><rect width='{W}' height='{H}' fill='url(#g)'/>
{logo}{words(104, 35, 'TAQA Morocco', 'title')}{words(104, 52, 'Maquette non officielle', 'cap', 'muted')}{words(1240, 35, 'Chiffres publiés', 'small', 'ink', True, 'end')}{words(1240, 51, 'au 30 juin 2026', 'cap', 'muted', anchor='end')}
{box(*TABS, 'rail', 'pill')}{box(*THEME_AT, 'rail', 'pill')}{words(24, 893, 'Schéma, hors échelle des bâtiments. Capacités à 100 % des projets. Le fil de fer montre le prévu et le projet de reprise.', 'cap', 'muted')}""")


CARDS = {"Card frame": frame(), **accueil.CARDS, **projets.CARDS, **centrale.CARDS, **finances.CARDS}
COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "gas")}


def pages(b, grid, guids):
    col, m, left, n = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}, lambda p: Native(b, p)
    put = lambda p, name, place, alt, bleed=0: picture(b, p, name, place, alt, bleed)

    def start(i):
        """Une page avec son en-tête : marque, onglets natifs, thème."""
        p = blank(b, PAGES[i], grid, "canvas")
        put(p, "Card frame", (0, 0, W, H), "Fond de la page et en-tête")
        x, y, w, h = TABS
        Native(b, p).tabs((x + 4, y + 4, w - 8, h - 8), len(PAGES))
        x, y, w, h = THEME_AT
        slicer(b, p, "theme", (x + 4, y + 4, w - 8, h - 8), "Theme", "Theme", THEMES[0], count=2, size=9)
        return p

    def choices(p, key, place, *field, **look):
        """Boutons natifs sur leur plateau, avec une marge de 4."""
        x, y, w, h = place
        return slicer(b, p, key, (x + 4, y + 4, w - 8, h - 8), *field, radius=RADIUS["control"] - 4, **look)

    def tight(p, rows=0):
        """Dernier tableau posé : des lignes serrées, sans bande sous chaque ligne."""
        p.visuals[-1]["visual"]["objects"]["grid"][0]["properties"]["rowPadding"] = b.lit(f"{rows}D")

    # 1. Vue d'ensemble : le site
    one = start(0)
    x, y, w, h = accueil.HERO
    for name, alt in (("Fond site", "Le sol du site, la vapeur et le courant"), ("Card site", "Le site en quatre quartiers : charbon en service, gaz, renouvelable, eau et réseau prévus, une colonne par projet"), ("Card repères", "La réponse et les étiquettes des projets")):
        put(one, name, accueil.HERO, alt)
    x, y, w, h = accueil.SIDE
    put(one, "Card programme", (x, y, w, h + 8), "Puissance du programme 2030, ou du quartier choisi")
    slicer(b, one, "step", (x + 56, y + accueil.FIRST_ROW + 7, 128, 4 * accueil.ROW - 14), "Etapes", "Étape", None, count=1, rows=4, size=10, radius=8, gap=14)
    x, y, w, h = accueil.AHEAD
    put(one, "Card avancement", (x, y, w, h + 8), "Blocs rangés par stade publié, et investissement par quartier")
    x, y, w, h = accueil.YEAR_CARD
    put(one, "Card année", (x, y, w, h + 8), "Chiffre d'affaires, EBITDA, résultat net et production, quatre années")
    choices(one, "year", (x + 20, y + 162, 232, 44), "Comptes", "Année", YEARS[-1], count=4)

    # 2. Projets : la ligne
    two = start(1)
    put(two, "Fond ligne", projets.LINE, "Six dalles reliées par une ligne électrique, une par étape")
    put(two, "Card ligne", projets.LINE, "Les treize projets, une colonne par projet, rangés par étape")
    put(two, "Card titre projets", (24, 72, 1100, 56), "Nombre de projets en chantier")
    for name, (x, y, w, h), alt in (("Card liste", projets.TABLE_CARD, "Cadre de la liste"), ("Card investissements", projets.MONEY_CARD, "Investissement prévu par métier, en milliards de dirhams"), ("Card avance", projets.NEXT_CARD, "Le projet le plus avancé parmi les métiers retenus")):
        put(two, name, (x, y, w, h + 8), alt)
    x, y, w, h = projets.TABLE_CARD
    n(two).table("list", (x + 12, y + 42, w - 24, h - 48), [(col("Fiches", "Nom"), "Projet", 220, left), (col("Fiches", "Capacité écrite"), "Capacité", 104), (col("Fiches", "État écrit"), "Avancement", 230, left)], (col("Fiches", "Nom"), "Ascending"), "Liste des projets, capacité et avancement")
    tight(two)
    put(two, "Card filtre", projets.OPENER_AT, "Filtre actif")

    def inside(close):
        x, y, w, h = projets.DRAWER
        put(two, "Card voile", (0, 0, W, H), "Voile derrière le tiroir")
        put(two, "Card tiroir", projets.DRAWER, "Tiroir des filtres et nombre de projets retenus")
        slicer(b, two, "business", (x + 28, y + 156, 312, 136), "Metiers", "Métier", None, count=2, rows=3, radius=8, gap=4)
        app.button(b, two, "close x", (x + 312, y + 16, 44, 44), "Fermer les filtres", close)
        app.button(b, two, "close", (x + 24, y + 800, 320, 44), "Voir les projets", close)
    app.drawer(b, two, "Filtres", (projets.OPENER_AT, "Ouvrir les filtres"), inside)

    # 3. Centrale : les six unités
    three = start(2)
    put(three, "Fond centrale", centrale.HERO, "Les six unités de la centrale, la vapeur et le courant")
    put(three, "Card centrale", centrale.HERO, "Jours d'arrêt publiés sur chaque unité et disponibilité des deux groupes")
    choices(three, "period", (714, 72, 320, 44), "Periodes", "Période", PERIODS[-1][0], count=len(PERIODS), size=9)
    for name, (x, y, w, h), alt in (("Card levier", centrale.GOAL_CARD, "Production gagnée si la disponibilité atteint l'objectif"), ("Card production", centrale.MADE_CARD, "Production de chaque période, en GWh"),
                                    ("Card cadre périodes", centrale.LIST_CARD, "Cadre du tableau des périodes"), ("Card cadre arrêts", centrale.STOP_CARD, "Cadre de la liste des arrêts")):
        put(three, name, (x, y, w, h + 8), alt)
    x, y, w, h = centrale.GOAL_CARD
    choices(three, "goal", (x + 20, y + 72, w - 40, 44), "Objectifs", "Objectif", GOALS[1], count=4)
    x, y, w, h = centrale.LIST_CARD
    table = n(three).table("periods", (x + 12, y + 52, w - 24, 170), [(col("Periodes", "Période"), "Période", 92, left), (m("Disponibilité"), "Ensemble", 92), (m("Disponibilité 1 à 4"), "Unités 1 à 4", 108), (m("Disponibilité 5 et 6"), "Unités 5 et 6", 112), (m("Production"), "GWh", 90)], (col("Periodes", "Période"), "Descending"), "Disponibilité et production de chaque période")
    tight(three, 4)
    three.interactions.append((next(v["name"] for v in three.visuals if v["visual"]["visualType"] == "advancedSlicerVisual" and "Période" in str(v)), table))
    x, y, w, h = centrale.STOP_CARD
    n(three).table("stops", (x + 12, y + 52, w - 24, 178), [(col("Arrets", "Unité"), "Unité", 60, left), (col("Arrets", "Nature"), "Nature", 170, left), (m("Jours arrêt"), "Jours", 100)], (col("Arrets", "Unité"), "Ascending"), "Arrêts de la période, par unité")
    tight(three, 4)

    # 4. Finances : le chemin de l'argent
    four = start(3)
    put(four, "Fond argent", finances.HERO, "Le terrain en carreaux, un carreau pour 3 000 MDH")
    put(four, "Card argent", finances.HERO, "D'où vient le chiffre d'affaires de l'année et où il part, à la même échelle")
    for name, (x, y, w, h), alt in (("Card marge", finances.SIDE, "Marge d'exploitation des deux années"), ("Card causes", finances.WHY_CARD, "Écart de résultat expliqué par six postes"), ("Card cadre comptes", finances.BOOK_CARD, "Cadre du tableau")):
        put(four, name, (x, y, w, h + 8), alt)
    x, y, w, h = finances.SIDE
    choices(four, "from", (x + 20, y + 72, 252, 44), "Depart", "Depuis", YEARS[0], count=3)
    choices(four, "year", (x + 20, y + 148, 252, 44), "Comptes", "Année", YEARS[-1], count=4)
    years = [v["name"] for v in four.visuals if v["visual"]["visualType"] == "advancedSlicerVisual" and "'Année'" in str(v)]
    x, y, w, h = finances.BOOK_CARD
    table = n(four).table("accounts", (x + 12, y + 52, w - 24, 170), [(col("Comptes", "Année"), "Année", 62, left), (m("CA"), "Ventes", 72), (m("EBITDA"), "EBITDA", 72), (m("Résultat exploitation"), "Exploit.", 72), (m("Résultat net"), "Net", 60)], (col("Comptes", "Année"), "Descending"), "Comptes par année")
    tight(four, 6)
    four.interactions += [(v, table) for v in years]
    return [one, two, three, four]
