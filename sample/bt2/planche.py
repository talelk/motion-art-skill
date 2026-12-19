"""Banque de Tunisie, version 2 : quatre pages gravées comme un billet.

L'idée : le billet est le graphique, parce qu'une banque rend compte en dinars et que le dinar se grave, se coupe, se met en liasse et s'imprime en planche.
Écartées : la porte de coffre dont les pênes sont les ratios (elle ne dit rien des agences) et le grand livre ouvert (une image derrière des chiffres).
Une seule main : trames de traits, rosaces, papier, encre bleue, or pour ce qui reste ou ce qui est choisi, rouge pour ce qui manque.
Le thème sombre est la lampe UV du caissier : le papier s'éteint et une encre verte, invisible de jour, montre la référence de chaque page.

Contrat : question | objet | ce que vaut une marque | ce qu'un choix déplace | sous la lampe | les mêmes chiffres en natif
1. Le billet : que reste-t-il de 100 dinars de PNB ? | un billet coupé en six | 10,6 px : un dinar | l'année déplace les coupes, la phrase, les cartes | la largeur de chaque part un an plus tôt | le tableau des parts
2. Le réseau : où sont les agences ? | une rosace de 127 pétales et la carte gravée | un pétale : un point de contact, sa longueur suit la distance au siège | la région dore ses pétales, ses fils et ses points, le centre recompte | la distance moyenne de la région | les gouvernorats
3. Les liasses : comment ont grandi dépôts et crédits ? | cinq piles de liasses | une liasse : 200 MDT (50 pour les paiements) | la vue change les piles, l'année de départ sort les liasses gagnées | le niveau de l'année de départ | les postes
4. La planche : que fait un scénario de marge et de frais ? | une planche non coupée de 25 billets | un billet : un scénario ; le billet agrandi est à l'échelle du résultat | les deux curseurs lèvent un billet et le recoupent | le coefficient d'exploitation de chaque scénario | le compte de résultat
"""
from frame import picture, slicer
from kit import blank
from native import Native, pick
from pages import CH, CW  # la tendance en cellule vient de la v1
from system import THEMES

import billet
import epreuve
import liasses
import rosace
from taille import H, LAMP, TABS, W, ground

PAGES = ["Le billet", "Le réseau", "Les liasses", "La planche"]
CARDS = {"Card fond": ground(), **billet.CARDS, **rosace.CARDS, **liasses.CARDS, **epreuve.CARDS}
COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "blue"),
          "Color reste": pick([("SELECTEDVALUE ( Coupes[N] ) = 1", "gold-strong")], "ink"),
          "Color écart": pick([('[Écart départ] < 0 || SELECTEDVALUE ( Postes[Poste] ) = "Contentieux"', "red-strong")], "gold-strong"), "Color simulé": pick([("[Ligne écart affiché] < 0", "red-strong"), ("[Ligne écart affiché] = 0", "muted")], "ink")}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    put = lambda p, name, at, alt: picture(b, p, name, at, alt, 0)

    def start(i):
        p = blank(b, PAGES[i], grid, "canvas")
        put(p, "Card fond", (0, 0, W, H), "Fond de la page et en-tête")
        x, y, w, h = TABS
        Native(b, p).tabs((x + 4, y + 4, w - 8, h - 8), len(PAGES))
        x, y, w, h = LAMP
        slicer(b, p, "lampe", (x + 4, y + 4, w - 8, h - 8), "Theme", "Theme", THEMES[0], count=2, size=9)
        return p

    def tight(p, rows=1):
        p.visuals[-1]["visual"]["objects"]["grid"][0]["properties"]["rowPadding"] = b.lit(f"{rows}D")

    one = start(0)
    put(one, "Card billet", billet.HERO_AT, "Un billet de 100 dinars de produit net bancaire, coupé à l'échelle : résultat net, salaires, impôts, fonctionnement, provisions")
    slicer(b, one, "annee", (1084, 92, 312, 32), "Comptes", "Année", 2025, count=5, size=10)
    for name, (x, y, w, h), alt in (("Card coupes", billet.FIVE_AT, "Ce qui reste sur 100 dinars, de 2021 à 2025"), ("Card coefficient", billet.DIAL_AT, "Coefficient d'exploitation"), ("Card cadre coupes", billet.LIST_AT, "Cadre du tableau")):
        put(one, name, (x, y, w, h + 8), alt)
    x, y, w, h = billet.LIST_AT
    Native(b, one).table("coupes", (x + 12, y + 12, w - 24, h - 20), [(col("Coupes", "N"), "N°", 34, left), (col("Coupes", "Coupe"), "Part", 170, left), (m("Coupe part"), "Sur 100", 74, {"color": "Color reste"}), (m("Coupe part avant"), "Un an avant", 94), (m("Coupe montant"), "MDT", 70)], (col("Coupes", "N"), "Ascending"), "Les parts de 100 dinars, en dinars et en millions")
    tight(one)
    put(one, "Card pied billet", (40, 876, 860, 20), "Source")

    two = start(1)
    put(two, "Fond carte", rosace.HERO_AT, "Carte gravée de la Tunisie et fond de la rosace")
    put(two, "Card rosace", rosace.HERO_AT, "Une rosace de 127 pétales, un par point de contact, rangés par région, et les mêmes points sur la carte")
    put(two, "Card régions", rosace.PICK_AT, "Nombre et part des points de contact par région")
    x, y, w, h = rosace.PICK_AT
    slicer(b, two, "region", (x + 10, y + 14, 138, 222), "Agences", "Région", None, count=1, rows=6, size=10, radius=8, gap=4)
    x, y, w, h = rosace.LIST_AT
    put(two, "Card cadre gouvernorats", (x, y, w, 526), "Cadres des deux tableaux")
    Native(b, two).table("gouvernorats", (x + 10, y + 10, w - 20, h - 20), [(col("Agences", "Gouvernorat"), "Gouvernorat", 104, left), (m("Points"), "Points", 56), (m("Km moyen"), "Km moyen", 76)], (m("Points"), "Descending"), "Points de contact et distance moyenne au siège par gouvernorat")
    tight(two, 0)
    Native(b, two).table("agences", (x + 10, y + 260, w - 20, 248), [(col("Agences", "Agence"), "Agence", 212, left), (m("Km moyen"), "Km", 48)], (m("Km moyen"), "Ascending"), "Points de contact, du plus proche au plus loin du siège")
    two.visuals[-1]["visual"]["objects"]["values"][0]["properties"]["fontSize"] = b.lit("9D")
    tight(two, 0)
    put(two, "Card pied réseau", (40, 876, 880, 20), "Source")

    three = start(2)
    put(three, "Card liasses", liasses.HERO_AT, "Cinq piles de liasses, de 2021 à 2025, une bande de couleur par poste, les liasses gagnées sorties de la pile de 2025")
    x, y, w, h = liasses.VIEW_AT
    slicer(b, three, "vue", (x + 4, y + 4, w - 8, h - 8), "Postes", "Vue", "Dépôts", count=3, size=10)
    x, y, w, h = liasses.SINCE_AT
    slicer(b, three, "depuis", (x + 4, y + 4, w - 8, h - 8), "Depart", "Depuis", 2021, count=4, size=10)
    x, y, w, h = liasses.LIST_AT
    put(three, "Card cadre postes", (x, y, w, h + 8), "Cadre du tableau")
    Native(b, three).table("postes", (x + 12, y + 10, w - 24, h - 16), [(col("Postes", "Poste"), "Poste", 230, left), (m("Montant départ"), "Au départ, MDT", 130), (m("Montant 2025"), "2025, MDT", 110), (m("Écart départ"), "Écart, MDT", 120, {"color": "Color écart"}), (m("Évolution départ"), "Évolution", 110), (m("Évolution 1 an"), "Sur un an", 110),
                           (m("Part 2025"), "Part en 2025", 120), (m("Card tendance"), "2021 à 2025", 190)], (m("Montant 2025"), "Descending"), "Montant et évolution de chaque poste", image=(CW, CH))
    tight(three)
    put(three, "Card pied liasses", (40, 876, 860, 20), "Source")

    four = start(3)
    put(four, "Card planche", epreuve.HERO_AT, "Planche de 25 billets, un par scénario de marge et de frais, et le billet choisi agrandi")
    x, y, w, h = epreuve.MARGIN_AT
    slicer(b, four, "marge", (x, y + 4, w, h - 8), "Marge", "Variation", -5, count=5, size=10, radius=6, gap=8)
    x, y, w, h = epreuve.COST_AT
    slicer(b, four, "frais", (x + 4, y, w - 8, h), "Frais", "Variation", 6, count=1, rows=5, size=10, radius=6, gap=8)
    for name, (x, y, w, h), alt in (("Card ratio", epreuve.RATIO_AT, "Coefficient d'exploitation simulé"), ("Card équilibre", epreuve.EVEN_AT, "Marge à gagner pour chaque hausse des frais"), ("Card cadre compte", epreuve.LIST_AT, "Cadre du tableau")):
        put(four, name, (x, y, w, h + 8), alt)
    x, y, w, h = epreuve.LIST_AT
    Native(b, four).table("compte", (x + 12, y + 12, w - 24, h - 20), [(col("Lignes", "N"), "N°", 32, left), (col("Lignes", "Ligne"), "Ligne", 158, left), (m("Ligne 2025"), "2025", 72), (m("Ligne affichée"), "Simulé", 76), (m("Ligne écart affiché"), "Écart", 70, {"color": "Color simulé"})], (col("Lignes", "N"), "Ascending"), "Compte de résultat 2025 et simulé, en millions de dinars")
    tight(four)
    put(four, "Card pied planche", (40, 876, 860, 20), "Source")
    return [one, two, three, four]
