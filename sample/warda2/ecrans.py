"""Les pages. Une idée : la pâte posée sur la table est le graphique, parce que Warda vend au poids et qu'une pâte se compte.

Le logo caché, le rapport resterait celui d'un fabricant de pâtes : un brin, un morceau, un grain ou un paquet porte chaque chiffre.
"""
import p_gamme as gamme
import p_ramadan as ramadan
import p_regions as regions
import p_ventes as ventes
from cuisine import EMBLEM, NAMES, top  # noqa: F401
from frame import picture, slicer
from kit import blank, color, open_table

CARDS = {"Card logo": EMBLEM, **ventes.CARDS, **gamme.CARDS, **regions.CARDS, **ramadan.CARDS}
COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"),
          "Color croissance": color([("[Croissance] < 0", "red-strong")], "green"),
          "Color rayon": color([("[Présence] < 0.7", "red-strong")], "ink"),
          "Color manque": color([("[Manque] > 0", "red-strong")], "muted"), "Color stock": color([("[Stock] = 0", "red-strong")], "ink")}
TABLES = {"Debouche": ventes.DEBOUCHE, "Produit": gamme.PRODUIT, "Bouchee": gamme.BOUCHEE, "Rayon": regions.RAYON, "Gouvernorat": regions.GOUVERNORAT, "Etagere": regions.ETAGERE}



def read_only(p):
    """Une ligne choisie dans le dernier tableau ne filtre pas les images : leurs phrases parlent de la page entière. Gamme garde ce choix, il sert l'assiette."""
    table = p.visuals[-1]["name"]
    p.interactions += [(table, v["name"]) for v in p.visuals if v["visual"]["visualType"] == "image"]


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    p = blank(b, "Ventes", grid, "deep")
    picture(b, p, "Card nappe", (0, 0, 1440, 900), "Nappe rouge, farine et épis de blé", 0)
    picture(b, p, "Card air", (0, 0, 1440, 620), "Farine qui flotte dans la lumière", 0)
    picture(b, p, "Card brins", (0, 0, 1440, 740), "Cent spaghettis partent du paquet vers six débouchés, un brin pour un pour cent", 0)
    picture(b, p, "Card dit ventes", (0, 0, 1440, 660), "Tonnes vendues et tonnes de chaque débouché", 0)
    picture(b, p, "Card carnet", (0, 630, 1440, 270), "Tonnes par mois, familles et repères publiés", 0)
    n = top(b, p)
    slicer(b, p, "assiette", (1096, ventes.TOP, 196, ventes.STEP * 6), "Debouche", "Assiette", count=1, rows=6, size=10, radius=8, gap=14)
    n.table("familles", (1012, 676, 376, 198), [(col("Produit", "Famille"), "Famille", 122, left), (m("Tonnes"), "Tonnes", 74), (m("Croissance"), "Sur un an", 78, {"color": "Color croissance"}), (m("Marge par tonne"), "TND/t", 72)], (m("Tonnes"), "Descending"), "Tonnes, croissance et marge par famille")
    open_table(b, p, 1)

    p2 = blank(b, "Gamme", grid, "paper2")
    picture(b, p2, "Card marbre", (0, 0, 1440, 900), "Table farinée", 0)
    picture(b, p2, "Card filière", (0, 80, 1440, 540), "Seize pâtes sortent de la filière, leur longueur est leur tonnage", 0)
    picture(b, p2, "Card plaque", (0, 80, 1440, 130), "Plaque de bronze percée de seize formes", 0)
    picture(b, p2, "Card noms", (0, 80, 1440, 540), "Nom, tonnes et croissance de chaque produit", 0)
    picture(b, p2, "Card assiette", (280, 400, 1160, 500), "Assiette : cent portions l'an dernier, et les portions gagnées ou perdues cette année", 0)
    picture(b, p2, "Card fiche gamme", (0, 620, 660, 280), "Titre du tableau des produits", 0)
    n = top(b, p2)
    slicer(b, p2, "famille", (156, 98, 1128, 32), "Produit", "Famille", count=7, size=10, radius=8)
    n.table("produits", (52, 678, 568, 188), [(col("Produit", "Produit"), "Produit", 136, left), (m("Tonnes"), "Tonnes", 66), (m("Card mois"), "Déc. à nov.", 112, left), (m("Croissance"), "Sur un an", 76, {"color": "Color croissance"}), (m("Part export"), "Export", 62), (m("Marge par tonne"), "TND/t", 62)], (m("Tonnes"), "Descending"), "Tonnes, mois, croissance, export et marge par produit", image=(gamme.MW, gamme.MH))
    open_table(b, p2, 1)

    p3 = blank(b, "Régions", grid, "wine")
    picture(b, p3, "Card planche", (0, 0, 1440, 900), "Table sombre, semoule éparpillée et légende de la carte", 0)
    picture(b, p3, "Card semoule", (0, 80, 700, 820), "Carte de la Tunisie en semoule, plus épaisse où les rayons sont garnis", 0)
    picture(b, p3, "Card gondole", (680, 250, 740, 340), "Gondole : vingt paquets par famille, les emplacements vides en pointillé", 0)
    picture(b, p3, "Card liste", (680, 610, 760, 280), "Titre du tableau des gouvernorats", 0)
    picture(b, p3, "Card étiquettes", (0, 80, 1440, 820), "Présence en rayon, en chiffres et sur des étiquettes de prix", 0)
    n = top(b, p3)
    slicer(b, p3, "region", (192, 92, 292, 32), "Gouvernorat", "Région", count=3, size=10, radius=8)
    slicer(b, p3, "etagere", (704, 257, 160, 306), "Rayon", "Étagère", count=1, rows=7, size=9, radius=6, gap=8)
    n.table("gouvernorats", (712, 666, 676, 206), [(col("Gouvernorat", "Gouvernorat"), "Gouvernorat", 130, left), (col("Gouvernorat", "Région"), "Région", 80, left), (m("Présence"), "Présence", 80, {"color": "Color rayon"}), (m("Barre présence"), " ", 180, {"bar": "gold", "left": True}), (m("Rayons vides"), "Vides", 80), (m("Rayons relevés"), "Relevés", 90)], (m("Présence"), "Ascending"), "Présence en rayon par gouvernorat")
    open_table(b, p3, 1)

    p4 = blank(b, "Ramadan", grid, "deep")
    picture(b, p4, "Card soir", (0, 0, 1440, 900), "Étagère, et une arche de nuit derrière les cinq semaines du ramadan", 0)
    picture(b, p4, "Card lanterne", (980, 84, 360, 360), "Lanterne qui se balance", 0)
    picture(b, p4, "Card piles", (490, 120, 950, 740), "Paquets en stock chaque semaine, emplacements vides pour les tonnes manquantes, demande et production", 0)
    picture(b, p4, "Card coût", (0, 90, 490, 810), "Tonnes manquantes et coût de chaque renfort", 0)
    n = top(b, p4)
    slicer(b, p4, "renfort", (59, 572, 396, 34), "Renfort", "Renfort", 0, count=6, size=10, radius=8)
    n.table("plan", (52, 675, 406, 196), [(col("Semaine", "Semaine"), "Semaine du", 92, left), (m("Demande autour du ramadan"), "Demande", 76), (m("Production autour du ramadan"), "Production", 84), (m("Stock autour du ramadan"), "Stock", 66, {"color": "Color stock"}), (m("Manque autour du ramadan"), "Manque", 68, {"color": "Color manque"})], (col("Semaine", "Semaine"), "Ascending"), "Demande, production, stock et manque, semaines du 1er février au 15 mars")
    open_table(b, p4, 1)
    for x in (p, p3, p4):
        read_only(x)
    return [p, p2, p3, p4]
