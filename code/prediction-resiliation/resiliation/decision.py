"""De la prédiction à l'action : qui appeler, avec quel budget."""
from __future__ import annotations

import numpy as np
import pandas as pd


def cible_trois_mois(x: pd.DataFrame, horizon: int = 3) -> pd.Series:
    """1 si le client part dans les trois mois. Les derniers mois, sans recul suffisant, sont vides."""
    depart = x.loc[x.resilie == 1].set_index("client_id").mois
    ecart = x.client_id.map(depart) - x.mois
    y = (ecart.between(0, horizon - 1)).astype(float)
    y[x.mois > x.mois.max() - horizon + 1] = np.nan
    return y


def valeur_attendue(p: np.ndarray, prime: np.ndarray, marge: float = 0.22, mois: int = 24, succes: float = 0.25, cout: float = 12.0) -> np.ndarray:
    """Gain espéré d'un appel : chance de départ x chance de convaincre x marge sauvée, moins le coût."""
    return p * succes * prime * marge * mois - cout


def courbe_ciblage(y: np.ndarray, score: np.ndarray, parts=np.linspace(0, 1, 21)) -> list[float]:
    o = np.argsort(-score, kind="stable")
    c = np.r_[0, np.cumsum(y[o])] / max(y.sum(), 1)
    return [round(float(c[int(round(q * len(y)))]), 4) for q in parts]


def calibration(y: np.ndarray, p: np.ndarray, groupes: int = 10) -> list[tuple[float, float]]:
    q = pd.qcut(p, groupes, labels=False, duplicates="drop")
    return [(round(float(p[q == k].mean()), 4), round(float(y[q == k].mean()), 4)) for k in range(int(q.max()) + 1)]
