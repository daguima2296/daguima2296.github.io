"""Portefeuille entièrement inventé : clients, montants et clauses."""
import random
from datetime import date

from .dates import ajouter_mois
from .modele import Avenant, Contrat, Mois

D = date
CONTRATS = [
    Contrat("C-001", "Banque Horizon", D(2023, 1, 1), 36, 3, 12, plafond=5_200_000, part_sous_traitance_max=.30, remise_seuil=1_300_000, remise_taux=.02, avenants=(Avenant(D(2025, 3, 10), plafond=6_400_000, objet="Hausse du plafond"),)),
    Contrat("C-002", "Assurances du Midi", D(2024, 4, 1), 24, 6, 12, plafond=1_900_000, part_sous_traitance_max=.40, revision_annuelle=True),
    Contrat("C-003", "Rail Atlantique", D(2024, 9, 1), 24, 3, 0, plafond=1_450_000, part_sous_traitance_max=.20),
    Contrat("C-004", "Énergie Garonne", D(2022, 6, 15), 12, 2, 12, 4, remise_seuil=600_000, remise_taux=.03, revision_annuelle=True),
    Contrat("C-005", "Santé Pyrénées", D(2025, 2, 1), 18, 3, 0, plafond=820_000, part_sous_traitance_max=.50, avenants=(Avenant(D(2026, 5, 20), fin=D(2026, 12, 31), objet="Prolongation"),)),
    Contrat("C-006", "Logistique Océane", D(2025, 1, 1), 12, 3, 12, plafond=2_600_000, part_sous_traitance_max=.35, revision_annuelle=True),
    Contrat("C-007", "Mutuelle des Landes", D(2025, 10, 1), 36, 6, 12, remise_seuil=450_000, remise_taux=.015),
    Contrat("C-008", "Aéro Sud-Ouest", D(2025, 7, 1), 12, 1, 0, plafond=700_000, part_sous_traitance_max=.25)]
_PROFIL = {"C-001": (11, .24, 560), "C-002": (4.2, .30, 540), "C-003": (4.9, .15, 590), "C-004": (5.1, .10, 520), "C-005": (3.1, .42, 530), "C-006": (6.2, .39, 545), "C-007": (4.4, .05, 555), "C-008": (4.6, .22, 610)}


def activite(jusqu_a: date = D(2026, 12, 1), graine: int = 4) -> list[Mois]:
    rng, lignes = random.Random(graine), []
    for c in CONTRATS:
        etp, part, tjm = _PROFIL[c.reference]
        arret = D(2026, 8, 1) if c.reference == "C-008" else jusqu_a
        m = D(c.debut.year, c.debut.month, 1)
        while m <= arret:
            e = max(etp * rng.gauss(1, .06), .5)
            jours = round(e * (18.5 if m.month not in (8, 12) else 13) * 2) / 2
            ca = round(jours * tjm * (1 + .02 * (m.year - 2024)))
            lignes.append(Mois(c.reference, m, jours, ca, round(ca * min(max(rng.gauss(part, .03), 0), 1)), round(e, 1)))
            m = ajouter_mois(m, 1)
    return lignes
