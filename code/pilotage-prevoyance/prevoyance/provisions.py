"""Provisionnement : combien reste-t-il à payer pour des sinistres déjà survenus ?

Chain Ladder pour l'estimation, formule de Mack (1993) pour l'incertitude,
Bornhuetter-Ferguson pour les années trop jeunes, puis bootstrap sur les résidus de Pearson.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def triangle(paiements: pd.DataFrame) -> pd.DataFrame:
    """Paiements cumulés : une ligne par année de survenance, une colonne par année de développement."""
    t = paiements.pivot_table(index="survenance", columns="developpement", values="montant", aggfunc="sum").cumsum(axis=1)
    n = len(t)
    assert t.shape == (n, n) and all(t.iloc[i].notna().sum() == n - i for i in range(n)), "Triangle incomplet"
    return t


@dataclass
class ChainLadder:
    facteurs: np.ndarray
    complet: np.ndarray
    provisions: np.ndarray
    erreurs: np.ndarray
    erreur_totale: float

    @property
    def total(self) -> float:
        return float(self.provisions.sum())


def facteurs(c: np.ndarray) -> np.ndarray:
    n = len(c)
    return np.array([c[:n - k - 1, k + 1].sum() / c[:n - k - 1, k].sum() for k in range(n - 1)])


def completer(c: np.ndarray, f: np.ndarray) -> np.ndarray:
    n, r = len(c), c.copy()
    for i in range(1, n):
        for k in range(n - i, n):
            r[i, k] = r[i, k - 1] * f[k - 1]
    return r


def chain_ladder(t: pd.DataFrame) -> ChainLadder:
    c, n = t.to_numpy(float), len(t)
    f, r = facteurs(c), None
    r = completer(c, f)
    dernier = np.array([c[i, n - 1 - i] for i in range(n)])
    prov = r[:, -1] - dernier
    # Variances de Mack
    s2 = np.zeros(n - 1)
    for k in range(n - 2):
        p = c[:n - k - 1, k]
        s2[k] = (p * (c[:n - k - 1, k + 1] / p - f[k]) ** 2).sum() / (n - k - 2)
    s2[-1] = min(s2[-2] ** 2 / s2[-3], s2[-3], s2[-2]) if s2[-3] > 0 else 0.0
    mse = np.zeros(n)
    for i in range(1, n):
        mse[i] = r[i, -1] ** 2 * sum(s2[k] / f[k] ** 2 * (1 / r[i, k] + 1 / c[:n - k - 1, k].sum()) for k in range(n - 1 - i, n - 1))
    total = 0.0
    for i in range(1, n):  # les années partagent les mêmes facteurs : leurs erreurs sont liées
        total += mse[i] + r[i, -1] * r[i + 1:, -1].sum() * sum(2 * s2[k] / f[k] ** 2 / c[:n - k - 1, k].sum() for k in range(n - 1 - i, n - 1))
    return ChainLadder(f, r, prov, np.sqrt(mse), float(np.sqrt(total)))


def bornhuetter_ferguson(t: pd.DataFrame, primes: np.ndarray, sp_attendu: float) -> np.ndarray:
    """Mélange le constaté et l'attendu : plus stable que Chain Ladder pour la dernière année."""
    f = facteurs(t.to_numpy(float))
    cadence = 1 / np.cumprod(np.r_[1, f[::-1]])  # part déjà payée, de l'année la plus ancienne à la plus récente
    return primes * sp_attendu * (1 - cadence)


def bootstrap(t: pd.DataFrame, tirages: int = 3000, graine: int = 0) -> np.ndarray:
    """Distribution de la provision totale (England et Verrall)."""
    rng, c, n = np.random.default_rng(graine), t.to_numpy(float), len(t)
    f, vus = facteurs(c), np.fromfunction(lambda i, j: i + j < n, (n, n))
    ajuste = np.zeros((n, n))
    for i in range(n):
        ajuste[i, n - 1 - i] = c[i, n - 1 - i]
        for k in range(n - 2 - i, -1, -1):
            ajuste[i, k] = ajuste[i, k + 1] / f[k]
    inc, mu = np.diff(np.nan_to_num(c), axis=1, prepend=0), np.diff(ajuste, axis=1, prepend=0)
    mu_v = np.abs(mu[vus])
    libre = vus.sum() - (2 * n - 1)
    res = (inc[vus] - mu[vus]) / np.sqrt(mu_v)
    phi = (res ** 2).sum() / libre
    res = res * np.sqrt(vus.sum() / libre)
    res -= res.mean()
    sorties = np.empty(tirages)
    for b in range(tirages):
        x = np.zeros((n, n))
        x[vus] = mu[vus] + rng.choice(res, len(res)) * np.sqrt(mu_v)
        faux = np.where(vus, x.cumsum(1), np.nan)
        plein = completer(faux, facteurs(faux))
        futur = np.maximum(np.diff(plein, axis=1, prepend=0)[~vus], 1e-6)
        sorties[b] = (rng.gamma(futur / phi, phi)).sum()  # incertitude du paiement lui-même
    return sorties
