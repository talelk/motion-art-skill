"""Chiffres publiés sur le contrat-programme 2023-2037 de Royal Air Maroc. Rien n'est inventé : ce qui est calculé est nommé ainsi sur la page.

Le rapport officiel « Établissements et entreprises publics », annexé au projet de loi de finances 2027 (PLF 2027), refuse la connexion depuis cette machine.
Ses chiffres viennent donc de la presse qui le cite, et la page le dit.
"""
import math
from pathlib import Path

HERE = Path(__file__).parent
READ = "19 décembre 2026"

# Année, avions, texte, source. 2026 à 2037 sont des objectifs annoncés.
JALONS = [(2023, 50, "À la signature"), (2026, 74, "Prévu fin 2026"), (2027, 88, "Prévu en 2027"), (2030, 130, "Coupe du monde"), (2037, 200, "Fin du plan")]
NOW, NOW_DATE = 70, "26 septembre 2026"
ELAPSED, MONTHS = 45, 180  # mois de janvier 2023 à septembre 2026, sur les quinze années 2023 à 2037
# Flotte réelle : année décimale, avions. 50 en 2021 et le 70e le 26 septembre 2026 (Le360), 50 à la signature, 55 fin mai 2025, 62 en 2025, 65 le 10 avril 2026, 69 le 27 août 2026.
TRACK = [(2021.5, 50), (2023.53, 50), (2025.41, 55), (2025.99, 62), (2026.27, 65), (2026.65, 69), (2026.74, 70)]
OLD_JETS = 27  # 737-800 au 27 août 2026 : 45 monocouloirs Boeing moins 18 MAX 8

# Promesse, aujourd'hui, date, objectif 2037, unité, décimales
GOALS = [("Avions", 70, "au 26 septembre 2026", 200, "", 0), ("Voyageurs par an", 9.3, "prévision 2026, en contour", 31.6, "M", 1), ("Chiffre d'affaires", 21.5, "en 2025", 94, "Md DH", 1), ("Sièges remplis", 77, "record de 2023", 82, "%", 0)]
SEATS_2037 = 38.6

# Nouvelles lignes annoncées le 12 juillet 2023, par continent (Le360)
LINES = [("Europe", 73), ("Afrique", 12), ("Amériques", 13), ("Asie", 8)]
SERVED, PLANNED, BY27, BY37 = "Desservie", "Avril 2026", "Visée 2027", "Visée 2037"
# Ville, continent, état, latitude, longitude
CITIES = [
    ("Manchester", "Europe", SERVED, 53.48, -2.24), ("Munich", "Europe", SERVED, 48.14, 11.58), ("Zurich", "Europe", SERVED, 47.37, 8.54), ("Naples", "Europe", SERVED, 40.85, 14.27), ("Saint-Pétersbourg", "Europe", SERVED, 59.94, 30.31),
    ("N'Djamena", "Afrique", SERVED, 12.13, 15.06), ("Abuja", "Afrique", SERVED, 9.06, 7.49), ("Tripoli", "Afrique", PLANNED, 32.89, 13.19), ("Nairobi", "Afrique", BY27, -1.29, 36.82), ("Johannesburg", "Afrique", BY27, -26.2, 28.05), ("Sal", "Afrique", BY27, 16.74, -22.94),
    ("Oran", "Afrique", BY37, 35.7, -0.63), ("Khartoum", "Afrique", BY37, 15.5, 32.56), ("Kigali", "Afrique", BY37, -1.94, 30.06), ("Dar es Salaam", "Afrique", BY37, -6.79, 39.21), ("Addis-Abeba", "Afrique", BY37, 9.03, 38.74),
    ("Los Angeles", "Amériques", SERVED, 34.05, -118.24), ("São Paulo", "Amériques", SERVED, -23.55, -46.63),
    ("Pékin", "Asie", SERVED, 39.9, 116.41), ("New Delhi", "Asie", BY37, 28.61, 77.21), ("Kuala Lumpur", "Asie", BY37, 3.14, 101.69), ("Shanghai", "Asie", BY37, 31.23, 121.47), ("Tokyo", "Asie", BY37, 35.68, 139.69), ("Séoul", "Asie", BY37, 37.57, 126.98)]
HOME = (33.37, -7.59)

# Départ, avions, millions de voyageurs, milliards de dirhams. 52 avions fin 2024 est calculé : 55 fin mai 2025, moins les trois reçus ce mois-là.
BASES = [("2023", 50, 7.2, 19.707), ("2024", 52, 7.4, 19.944), ("2026, prévu", 74, 9.3, 25.0)]  # « plus de 25 milliards » et 74 avions : prévisions, dessinées en contour
END = (200, 31.6, 94.0)
CAUSES = ["Plus d'avions", "Voyageurs par avion", "Recette par voyageur"]
# Millions de dirhams, compagnie seule : 2024 puis 2025
ACCOUNTS = [("Chiffre d'affaires", 19944, 21529), ("Résultat d'exploitation", 605, 1625), ("Résultat net", 473, 1336), ("Investissements", 291, 3578), ("Dette", 6028, 6926)]


def distance(lat, lon):
    """Grand cercle depuis Casablanca, en km."""
    a, b, c, d = map(math.radians, (*HOME, lat, lon))
    return 6371 * math.acos(math.sin(a) * math.sin(c) + math.cos(a) * math.cos(c) * math.cos(d - b))


def effects(base):
    """Part de chaque cause dans la hausse du chiffre d'affaires, en Md DH. Recettes = avions x voyageurs par avion x recette par voyageur ; partage logarithmique, sans reste."""
    _, f0, p0, r0 = base
    f1, p1, r1 = END
    k = (r1 - r0) / math.log(r1 / r0)
    return [k * math.log(v) for v in (f1 / f0, (p1 / f1) / (p0 / f0), (r1 / p1) / (r0 / p0))]


_TEXTS = {
    "plan": f"Le360, « Aérien : les détails du nouveau programme de développement de la RAM », 12 juillet 2023, lu le {READ}. https://fr.le360.ma/economie/aerien-les-details-du-nouveau-programme-de-developpement-de-la-ram_NKGKUH2CBNF6NBIA42KBTPSN7I/",
    "signature": f"Le360, « Contrat-programme 2023-2037 », 11 juillet 2023, communiqué du Chef du gouvernement, lu le {READ}. https://fr.le360.ma/economie/contrat-programme-2023-2037-ram-va-quadrupler-sa-flotte-au-cours-des-15-prochaines-annees_5BAMOLNBRJGCJPI72NRB5BPRT4/",
    "parc 2023": f"Air Journal, 13 juillet 2023, flotte par modèle, lu le {READ}. https://www.air-journal.fr/?p=250036",
    "70e": f"Le360, « Royal Air Maroc franchit le cap des 70 appareils », fin septembre 2026, lu le {READ}. https://fr.le360.ma/economie/info360-royal-air-maroc-franchit-le-cap-des-70-appareils-et-enchaine-avec-un-71eme_H7JGBYBYFNCZXARKCZ26PN2PSM/",
    "69e": f"Le360, 69e appareil, 27 août 2026 : 45 monocouloirs Boeing dont 18 MAX 8, 10 à 15 avions par an, lu le {READ}. https://fr.le360.ma/economie/royal-air-maroc-receptionne-un-nouveau-boeing-737-max-8-et-porte-sa-flotte-a-69-appareils_D5LQR7U5RFC25KTZGRTHPPV65A/",
    "55": f"Le360, « Dénouement imminent d'une méga-commande de 188 avions », juin 2025, lu le {READ}. https://fr.le360.ma/economie/denouement-imminent-dune-mega-commande-de-188-avions-le-point-sur-la-flotte-de-royal-air-maroc_U77KEBGNB5ERLCQOLFBQNCPTEU/",
    "carnet": f"Aujourd'hui le Maroc, « Les détails du carnet de commandes de la RAM », 2026 : 62 avions en 2025, 13 Boeing 737-8 loués à DAE pour 2027, lu le {READ}. https://aujourdhui.ma/actualite/flotte-aerienne-les-details-du-carnet-de-commandes-de-la-ram",
    "65": f"Financial Afrik, 13 avril 2026, 65 appareils, lu le {READ}. https://www.financialafrik.com/2026/04/13/royal-air-maroc-receptionne-un-nouvel-appareil-long-courrier-de-type-boeing-787-8-dreamliner/",
    "130": f"Al3omk, déclaration d'Abdelhamid Addou, 130 avions d'ici 2030, lu le {READ}. https://fr.al3omk.com/38202.html",
    "15 par an": f"Agence Ecofin, 5 novembre 2025, 15 avions par an en moyenne dès 2028, lu le {READ}. https://www.agenceecofin.com/actualites-infrastructures/0511-133053-royal-air-maroc-prepare-des-carnets-de-commandes-pour-renforcer-sa-flotte",
    "PLF 2027": f"Air Journal, 1er novembre 2026, citant le rapport sur les établissements et entreprises publics du PLF 2027, lu le {READ}. https://www.air-journal.fr/2026-11-01-royal-air-maroc-un-reseau-en-expansion-et-93-millions-de-passagers-attendus-en-2026-5278620.html",
    "PLF 2025": f"Hespress, 2024, citant le même rapport du PLF 2025 : 7,2 millions de voyageurs, remplissage 77 % et 19 707 MDH en 2023, lu le {READ}. https://fr.hespress.com/392146-rapport-la-ram-prevoit-de-cloturer-2024-avec-un-trafic-de-75-millions-de-passagers.html",
    "ministre": f"Le360, exposé du ministre du Transport : 7,4 millions de voyageurs en 2024, lu le {READ}. https://fr.le360.ma/economie/transport-aerien-voici-le-top-5-des-compagnies-desservant-le-maroc_XNWNHQ53GVBZNJ35WTFXIHCNIQ/",
    "dette": f"Visa-Algérie, 25 octobre 2026, citant Nichan : comptes 2024 et 2025 de la compagnie, lu le {READ}. https://www.visa-algerie.com/royal-air-maroc-une-dette-de-forte-hausse-ou-en-est-le-projet-dachat-davions/",
    "lignes ouvertes": f"Air Journal, 29 août 2026 : Pékin, São Paulo, Los Angeles, Saint-Pétersbourg, Manchester, N'Djamena, lu le {READ}. https://www.air-journal.fr/2026-08-29-royal-air-maroc-un-nouveau-737-max-8-pour-une-flotte-portee-a-69-appareils-5277187.html",
    "lignes 2026": f"The North Africa Post, 15 décembre 2025 : Tripoli dès avril 2026, Naples déjà desservie, lu le {READ}. https://northafricapost.com/93233-royal-air-maroc-to-add-nine-new-direct-routes-in-2026-across-three-continents.html",
    "réseau": f"Wikipédia, liste des destinations de Royal Air Maroc : Abuja, Munich et Zurich, lu le {READ}. https://en.wikipedia.org/wiki/List_of_Royal_Air_Maroc_destinations",
    "SNRT": f"SNRTnews, 12 juillet 2023 : 38 millions de sièges, 10 lignes vers l'Asie et le Moyen-Orient, lu le {READ}. https://snrtnews.com/fr/article/ram-comment-le-maroc-va-quadrupler-sa-flotte-79263",
    "carte": "Natural Earth, 1:110m et 1:50m, domaine public. https://www.naturalearthdata.com"}
CONFLICTS = [  # chiffre, retenu, source, écarté, source, raison
    ("Flotte de départ", "50", "communiqué du gouvernement", "52 ; 60", "Le360, infographie ; conférence de presse", "50 est aussi le total du parc par modèle d'Air Journal"),
    ("Flotte actuelle", "70 au 26 septembre 2026", "Le360", "71", "annoncé pour le 1er octobre", "le 70e avion est le dernier confirmé"),
    ("Voyageurs en 2024", "7,4 millions", "ministre du Transport, cité par Le360", "7,2 ; 7,5 millions", "Africa24 ; prévision du PLF 2025", "chiffre annuel constaté et non prévu"),
    ("Voyageurs en 2025", "aucun", "", "7,5 ; 8 ; 8,8 millions", "Africa24 ; Maroc Entreprise ; La Nouvelle Tribune", "trois chiffres sans document officiel lu"),
    ("Sièges en 2037", "38,6 millions", "Le360", "38 millions", "SNRTnews", "donne 82 % de remplissage avec 31,6 millions de voyageurs"),
    ("Nouvelles lignes vers l'Asie", "8", "Le360", "10", "SNRTnews", "10 compte aussi le Moyen-Orient"),
    ("Destinations en 2037", "143, citées en note", "Le360", "plus de 100 nouvelles", "PLF 2027", "les deux comptes ne s'additionnent pas avec les 99 de 2023"),
    ("Résultat net 2025", "1 336 MDH", "compagnie seule", "2 085 MDH", "groupe", "un seul périmètre dans le rapport"),
    ("Gros-porteurs dans la commande", "non repris", "", "un quart ; un tiers", "Agence Ecofin ; FlightGlobal", "aucune commande signée à notre connaissance")]

SOURCES = {k: {"title": v.split(f", lu le {READ}")[0].split(". https")[0], "read": READ, "url": "https" + v.split("https", 1)[1]} for k, v in _TEXTS.items()}
TABLE_SOURCES = {"Jalons": ["signature", "70e", "130", "plan"], "Anneaux": "layout", "Objectifs": ["PLF 2027", "PLF 2025", "plan", "70e"], "Passe": ["70e", "55", "carnet", "65", "69e", "parc 2023"], "Rythme": ["15 par an", "69e"],
                 "Retraits": "computed", "Annees": "computed", "Continents": ["plan", "SNRT"], "Villes": ["plan", "lignes ouvertes", "lignes 2026", "réseau", "carte"], "Départs": ["PLF 2025", "PLF 2027", "ministre", "dette", "55"],
                 "Causes": "computed", "Tesselles": "layout", "Comptes": "dette", "Theme": "layout", "Desk": "layout"}
TOTALS = [("Parc 2023 par modèle", [6, 28, 2, 1, 5, 4, 4], 50, 0), ("Avions à trouver", [NOW, 4, 14, 42, 70], 200, 0)]
