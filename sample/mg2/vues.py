"""Magasin Général, version 2 : le magasin découpé dans du papier.

L'idée : chaque papier vaut une somme, et le dernier est coupé à la mesure. L'article au rayon, la barre du ticket, la façade de la rue, la cagette sur la balance : l'objet du commerce est le graphique.
Deux idées écartées : un caddie qui se remplit (il porte un total, pas vingt-trois trimestres) et un plan du magasin vu d'en haut (MG ne publie rien par rayon).
Un seul thème : un papier imprimé n'a qu'une couleur, et ses ombres demandent un fond clair.

Contrat de chaque page : question | objet | ce que vaut une marque | ce qu'un choix déplace | où lire les mêmes chiffres en natif
1. Ventes : comment bougent les ventes, trimestre par trimestre ? | la gondole et le sac | un article : 25 millions ; la hauteur du sac : l'année | l'étagère avance, les autres pâlissent, le sac change de taille devant celui d'un an plus tôt | le tableau des trimestres
2. Ticket : que reste-t-il de 100 dinars en caisse ? | le ticket géant | une barre : un dinar, en rouge au-delà de cent | le ticket se réimprime, la corde à linge et les écarts suivent | le compte, ligne par ligne
3. Magasins : que rapporte un magasin, lesquels ouvrent ou ferment ? | la rue | une façade : un magasin ; une silhouette : une personne ; une cagette : 5 000 dinars par jour | les six façades du premier rang ouvrent, ferment ou attendent en pointillé | les ouvertures et fermetures
4. Dettes : à qui doit-on, et que coûtent des délais plus courts ? | la balance du marché | une cagette ou un sac : 10 millions | les plateaux bougent ; les jours perdus font passer des cagettes du côté des banques | le bilan
"""
import balance
import mesures
import rayon
import rue
import ticket
from frame import picture, slicer
from kit import blank, color, open_table, tabs_look
from native import Native
from papier import H, TABS, W

PAGES = ["Ventes", "Ticket", "Magasins", "Dettes"]
ACCENTS = ["red", "orange-strong", "blue-strong", "green-strong"]
CARDS = {**rayon.CARDS, **ticket.CARDS, **rue.CARDS, **balance.CARDS}
COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color croissance": color([("[Sur un an] < 0", "red-strong")], "green-strong"),
          "Color sens": color([('SELECTEDVALUE ( Mouvement[Sens] ) = "Fermeture"', "red-strong")], "green-strong")}


def pages(b, grid, guids):
    col, m, left = lambda t, c: b.projection("Column", t, c), b.measure, {"left": True}
    put = lambda p, name, at, alt: picture(b, p, name, at, alt, 0)

    def start(i, fond, alt):
        p = blank(b, PAGES[i], grid, "surface")
        put(p, fond, (0, 0, W, H), alt)
        n = Native(b, p)
        n.tabs(TABS, 4)
        tabs_look(n, p, ACCENTS[i], "white")
        return p, n

    one, n = start(0, "Fond ventes", "Un mur de papier et la gondole vide, sous le store du magasin")
    put(one, "Vie feuilles", (W - 260, 64, 260, 250), "Trois feuilles du logo, en papier")
    put(one, "Card rayon", rayon.HERO, "Gondole de supermarché : une étagère par année, une travée par trimestre, un article pour 25 millions de dinars de ventes")
    put(one, "Card sac", rayon.SIDE, "Sac en papier kraft dont la hauteur vaut les ventes de l'année, devant le contour de l'année précédente")
    slicer(b, one, "année", (rayon.X + 10, rayon.Y, rayon.SIDE_POST - 20, 6 * rayon.ROW - 4), "Trimestre", "Année", None, count=1, rows=6, size=12, radius=8, gap=22)
    n.table("trimestres", rayon.TABLE, [(col("Trimestre", "Trimestre"), "Trimestre", 84, left), (m("Ventes"), "Milliers DT", 84), (m("Sur un an"), "Sur un an", 80, {"color": "Color croissance"}), (m("Taux de marge"), "Marge", 64)], (col("Trimestre", "Trimestre"), "Descending"), "Ventes, évolution sur un an et marge de chaque trimestre")
    open_table(b, one, 12)

    two, n = start(1, "Fond ticket", "Comptoir de caisse, imprimante et corde à linge, en papier")
    put(two, "Card ticket", ticket.HERO, "Ticket de caisse géant : une barre par dinar, en rouge au-delà de cent dinars")
    put(two, "Vie imprimante", ticket.SLOT, "Fente et voyant de l'imprimante")
    put(two, "Card reste", ticket.SAY, "Ce que le magasin garde ou perd sur cent dinars de ventes")
    put(two, "Card corde", ticket.ROPE, "Résultat net de chaque année, pendu à une corde : au-dessus un gain, en dessous une perte")
    put(two, "Card écarts", ticket.GAPS, "Ce qui change dans les cent dinars par rapport à l'année précédente, poste par poste")
    x, y, w, h = ticket.YEARS_AT
    slicer(b, two, "exercice", (x + 4, y + 4, w - 8, h - 8), "Choix", "Exercice ticket", "2024", count=4, rows=1, size=11, radius=8, gap=4)
    n.table("lignes", ticket.TABLE, [(col("Ligne", "Rang ligne"), "N°", 34, left), (col("Ligne", "Ligne"), "En milliers de dinars", 210, left), *[(m(f"Compte {y}"), y if y != "2025" else "2025*", 71) for y in mesures.YEARS]], (col("Ligne", "Rang ligne"), "Ascending"), "Compte de résultat 2022 à 2025, ligne par ligne")
    open_table(b, two, 3)

    three, n = start(2, "Fond rue", "Cent un petits magasins en papier sur trois collines")
    put(three, "Vie ciel", rue.SKY, "Soleil et nuages de papier")
    put(three, "Card rue", rue.HERO, "Les six magasins ouverts ou fermés depuis 2021, au premier rang de la rue")
    x, y, w, h = rue.YEARS_AT
    slicer(b, three, "parc", (x + 4, y + 4, w - 8, h - 8), "Parc", "Année parc", "2025", count=6, rows=1, size=11, radius=8, gap=4)
    put(three, "Card équipe", rue.TEAM, "Guirlande de papier : une silhouette par personne dans un magasin moyen")
    put(three, "Card cagettes", rue.STACKS, "Ventes par magasin et par jour : une cagette pour 5 000 dinars")
    n.table("mouvements", rue.TABLE, [(col("Mouvement", "Année mouvement"), "Année", 56, left), (col("Mouvement", "Magasin"), "Magasin", 180, left), (col("Mouvement", "Sens"), "Sens", 92, {**left, "color": "Color sens"}), (m("Nombre de mouvements"), "Parc", 48)], (col("Mouvement", "Année mouvement"), "Ascending"), "Ouvertures et fermetures depuis 2021")
    open_table(b, three, 3)

    four, n = start(3, "Fond dettes", "Étal de marché en papier et socle de la balance")
    put(four, "Vie fanions", balance.FLAGS, "Guirlande de fanions en papier au-dessus de l'étal")
    put(four, "Card balance", balance.HERO, "Balance de marché : la dette aux banques à gauche, la dette aux fournisseurs à droite, une pièce pour 10 millions de dinars")
    x, y, w, h = balance.YEARS_AT
    slicer(b, four, "fin", (x + 4, y + 4, w - 8, h - 8), "Dette", "Fin", "2025", count=4, rows=1, size=11, radius=8, gap=4)
    put(four, "Card délais", balance.TERMS, "Coût de délais plus courts, et part du bénéfice de 2025 que cela coupe")
    x, y, w, h = balance.DAYS_AT
    slicer(b, four, "jours", (x + 4, y + 4, w - 8, h - 8), "Jours", "Jours perdus", 10, count=4, rows=1, size=11, radius=8, gap=4)
    n.table("bilan", balance.TABLE, [(col("Bilan", "Rang bilan"), "N°", 28, left), (col("Bilan", "Bilan"), "En milliers de dinars", 160, left), *[(m(f"Solde {y}"), y, 62) for y in ("2022", "2023", "2024", "2025")]], (col("Bilan", "Rang bilan"), "Ascending"), "Bilans individuels au 31 décembre, 2022 à 2025")
    open_table(b, four, 5)
    return [one, two, three, four]
