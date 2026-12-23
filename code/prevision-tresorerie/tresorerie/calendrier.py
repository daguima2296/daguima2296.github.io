"""Calendrier du Trésor américain : ce que l'on sait d'avance sur une date future."""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

import numpy as np
import pandas as pd


def n_ieme(annee: int, mois: int, jour: int, n: int) -> date:
    """n-ième jour de semaine du mois (lundi = 0) ; n = -1 pour le dernier."""
    if n < 0:
        d = date(annee + mois // 12, mois % 12 + 1, 1) - timedelta(1)
        return d - timedelta((d.weekday() - jour) % 7)
    d = date(annee, mois, 1)
    return d + timedelta((jour - d.weekday()) % 7 + 7 * (n - 1))


@lru_cache(maxsize=None)
def feries(annee: int) -> frozenset[date]:
    """Jours fériés fédéraux. Un dimanche férié est reporté au lundi ; un samedi ne l'est pas pour la Réserve fédérale."""
    fixes = [date(annee, m, j) for m, j in ((1, 1), (6, 19), (7, 4), (11, 11), (12, 25))]
    fixes = [d + timedelta(1) if d.weekday() == 6 else d for d in fixes]
    mobiles = [n_ieme(annee, 1, 0, 3), n_ieme(annee, 2, 0, 3), n_ieme(annee, 5, 0, -1), n_ieme(annee, 9, 0, 1), n_ieme(annee, 10, 0, 2), n_ieme(annee, 11, 3, 4)]
    return frozenset(fixes + mobiles)


def ouvre(d: date) -> bool:
    return d.weekday() < 5 and d not in feries(d.year)


def suivant(d: date) -> date:
    while not ouvre(d):
        d += timedelta(1)
    return d


def precedent(d: date) -> date:
    while not ouvre(d):
        d -= timedelta(1)
    return d


@lru_cache(maxsize=None)
def rendez_vous(annee: int) -> dict[date, tuple[str, ...]]:
    """Grandes échéances connues à l'avance, décalées au bon jour ouvré."""
    r: dict[date, list[str]] = {}
    pose = lambda d, nom: r.setdefault(d, []).append(nom)
    for m in range(1, 13):
        pose(precedent(date(annee, m, 1)), "prestations_1er")   # pensions et aides : versées avant le week-end
        pose(precedent(date(annee, m, 3)), "retraites_3")
        for n in (2, 3, 4):
            pose(precedent(n_ieme(annee, m, 2, n)), "retraites_mercredi")
        pose(suivant(date(annee, m, 15)), "obligations_15")
        fin = date(annee + m // 12, m % 12 + 1, 1) - timedelta(1)
        pose(suivant(fin), "obligations_fin")
        pose(suivant(date(annee, m, 20)), "taxes_20")
    for m in (1, 4, 6, 9):
        pose(suivant(date(annee, m, 15)), "acompte_impot")
    pose(suivant(date(annee, 4, 15)), "impot_avril")
    pose(suivant(date(annee, 12, 15)), "impot_decembre")
    return {d: tuple(v) for d, v in r.items()}


NOMS = ["prestations_1er", "retraites_3", "retraites_mercredi", "obligations_15", "obligations_fin", "taxes_20", "acompte_impot", "impot_avril", "impot_decembre"]


def descripteurs(jours: pd.DatetimeIndex) -> pd.DataFrame:
    x = pd.DataFrame(0.0, index=jours, columns=NOMS + [n + "_apres" for n in ("acompte_impot", "impot_avril")])
    for i, j in enumerate(jours):
        d = j.date()
        for a in (d.year, d.year + 1):
            for n in rendez_vous(a).get(d, ()):
                x.iat[i, NOMS.index(n)] = 1
        for n in ("acompte_impot", "impot_avril"):
            for k in range(1, 6):  # les chèques arrivent dans les jours qui suivent
                if n in rendez_vous(d.year).get(d - timedelta(k), ()):
                    x.iat[i, x.columns.get_loc(n + "_apres")] = 1
    x["semaine"], x["mois"], x["jour"] = jours.dayofweek, jours.month, jours.day
    rang = pd.Series([sum(ouvre(date(d.year, d.month, k)) for k in range(1, d.day + 1)) for d in jours], index=jours)
    x["rang"] = rang
    x["reste"] = [sum(ouvre(d.date() + timedelta(k)) for k in range(1, 32) if (d + timedelta(k)).month == d.month) for d in jours]
    return x
