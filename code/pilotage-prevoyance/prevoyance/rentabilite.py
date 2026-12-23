"""Rentabilité par segment, une fois les sinistres ramenés à leur coût final estimé."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .provisions import facteurs, triangle


def sp_par_segment(contrats: pd.DataFrame, paiements: pd.DataFrame, annees: list[int]) -> pd.DataFrame:
    f = facteurs(triangle(paiements).to_numpy(float))  # cadence commune : les petits segments sont trop bruités
    vers_final = dict(enumerate(np.r_[np.cumprod(f[::-1])[::-1], 1.0]))
    derniere = paiements.survenance.max()
    s = paiements.groupby(["secteur", "taille", "survenance"], as_index=False).montant.sum()
    s["charge"] = s.montant * (derniere - s.survenance).map(vers_final)
    x = contrats.merge(s.rename(columns={"survenance": "annee"}), on=["secteur", "taille", "annee"])
    x = x[x.annee.isin(annees)].groupby(["secteur", "taille"], as_index=False)[["contrats", "salaries", "prime", "charge"]].sum()
    x["sp"] = x.charge / x.prime
    return x


def credibilite(x: pd.DataFrame, sinistres: pd.Series, seuil: int = 1082) -> pd.Series:
    """Crédibilité limitée : on rapproche le S/P d'un petit segment de la moyenne du portefeuille."""
    z = np.minimum(np.sqrt(sinistres.to_numpy() / seuil), 1)
    return pd.Series(z * x.sp + (1 - z) * x.charge.sum() / x.prime.sum(), index=x.index)


def hausse_necessaire(sp: float, cible: float) -> float:
    return max(sp / cible - 1, 0)
