"""Les mesures de sample/mg/report.py, réécrites ici : ce fichier règle des variables globales quand on l'importe. Les chiffres viennent de data.py."""
import data
from papier import Q

YEARS = list(data.NET)
MEASURES = {
    "Trimestre": {"Ventes": ("SUM ( Trimestre[Revenus] )", "#,0"), "Sur un an": ("IF ( NOT ISBLANK ( SUM ( Trimestre[Revenus avant] ) ), DIVIDE ( [Ventes], SUM ( Trimestre[Revenus avant] ) ) - 1 )", "+0.0 %;-0.0 %"),
                  "Taux de marge": ("1 - DIVIDE ( SUM ( Trimestre[Achats vendus] ), [Ventes] )", "0.0 %")},
    "Ligne": {f"Compte {y}": (f"SUM ( Ligne[Exercice {y}] )", "#,0") for y in YEARS},
    "Bilan": {f"Solde {y}": (f"SUM ( Bilan[Fin {y}] )", "#,0") for y in data.DEBT},
    "Mouvement": {"Nombre de mouvements": (f"SUMX ( Mouvement, IF ( Mouvement[Sens] = {Q}Fermeture{Q}, -1, 1 ) )", "+0;-0")},
    # Hypothèse sur l'année 2025 : les fournisseurs accordent quelques jours de moins. Achats TTC au rapport publié des ventes TTC / HT
    "Jours": {"Jours de délai perdus": ("SELECTEDVALUE ( Jours[Jours perdus], 10 )", "0"), "Achats par jour": (f"{data.COST} * 1255691 / 1161085 / 360", "#,0"),
              "Coût de la dette": (f"DIVIDE ( {data.CHARGES}, SUMX ( FILTER ( ALL ( Dette ), Dette[Fin] = {Q}2024{Q} || Dette[Fin] = {Q}2025{Q} ), Dette[Banques] ) / 2 )", "0.0 %")},
}
VISIBLE = {("Jours", "Jours perdus"), ("Ligne", "Rang ligne"), ("Mouvement", "Rang mouvement"), ("Bilan", "Rang bilan")}
CHECKS = [("Compte 2023, part du ticket", "[Compte 2023]", -68018), ("Compte 2025, part du ticket", "[Compte 2025]", 92479)]
