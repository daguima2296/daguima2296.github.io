"""Calendrier bancaire français : la trésorerie suit les jours ouvrés, pas les jours du mois."""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

import numpy as np
import pandas as pd


def paques(annee: int) -> date:
    """Dimanche de Pâques (algorithme de Butcher-Meeus)."""
    a, b, c = annee % 19, annee // 100, annee % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mois, jour = divmod(h + l - 7 * m + 114, 31)
    return date(annee, mois, jour + 1)


@lru_cache(maxsize=None)
def feries(annee: int) -> frozenset[date]:
    p = paques(annee)
    fixes = [(1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25)]
    return frozenset([date(annee, m, j) for m, j in fixes] + [p + timedelta(n) for n in (1, 39, 50)])


def jours_ouvres(debut: str, fin: str) -> pd.DatetimeIndex:
    j = pd.bdate_range(debut, fin)
    return j[[d.date() not in feries(d.year) for d in j]]


def descripteurs(jours: pd.DatetimeIndex) -> pd.DataFrame:
    """Tout ce que l'on connaît d'avance sur une date future."""
    tous = pd.Series(1, index=jours_ouvres(f"{jours[0].year}-01-01", f"{jours[-1].year}-12-31"))
    cle = tous.index.to_period("M")
    rang, taille = tous.groupby(cle).cumcount(), tous.groupby(cle).transform("size")
    x = pd.DataFrame(index=jours)
    x["rang"], x["reste"] = rang.loc[jours], (taille - 1 - rang).loc[jours]
    x["mois"], x["semaine"] = jours.month, jours.dayofweek
    veille = pd.Series(tous.index, index=tous.index).diff().dt.days
    x["ecart_veille"] = veille.loc[jours].fillna(1).clip(1, 6)
    return x
