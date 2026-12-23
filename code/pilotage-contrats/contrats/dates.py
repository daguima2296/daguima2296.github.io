"""Calcul des échéances contractuelles : la partie où une erreur d'un jour coûte un an d'engagement."""
from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta


def ajouter_mois(d: date, n: int) -> date:
    """31 janvier + 1 mois = 28 ou 29 février, jamais 3 mars."""
    a, m = divmod(d.month - 1 + n, 12)
    a, m = d.year + a, m + 1
    return date(a, m, min(d.day, monthrange(a, m)[1]))


def fin_de_periode(debut: date, mois: int) -> date:
    """Dernier jour couvert : un contrat de 12 mois du 1er janvier finit le 31 décembre."""
    return ajouter_mois(debut, mois) - timedelta(1)


def terme_en_cours(debut: date, duree: int, reconduction: int, jour: date, maximum: int | None = None) -> tuple[date, int]:
    """Fin de la période en cours et nombre de reconductions déjà faites.
    On repart toujours de la date de début, sinon les fins de mois dérivent à chaque renouvellement."""
    n, fin = 0, fin_de_periode(debut, duree)
    while reconduction and fin < jour and (maximum is None or n < maximum):
        n += 1
        fin = fin_de_periode(debut, duree + n * reconduction)
    return fin, n


def limite_preavis(fin: date, preavis_mois: int) -> date:
    """Dernier jour pour dénoncer, avancé au vendredi si la date tombe un week-end."""
    d = ajouter_mois(fin, -preavis_mois)
    return d - timedelta(max(d.weekday() - 4, 0))
