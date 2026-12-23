"""Évaluation glissante : on rejoue le passé, une origine après l'autre, sans jamais voir la suite."""
from __future__ import annotations

import numpy as np
import pandas as pd


def rejouer(y: pd.Series, fabrique, premiere: str, horizon: int = 21, pas: int = 21) -> pd.DataFrame:
    lignes, debut = [], y.index.searchsorted(pd.Timestamp(premiere))
    for k, o in enumerate(range(debut, len(y) - horizon + 1, pas)):
        futur = y.index[o:o + horizon]
        p = fabrique().apprendre(y.iloc[:o]).prevoir(futur)
        lignes.append(pd.DataFrame({"origine": k, "date": futur, "h": range(1, horizon + 1), "reel": y.iloc[o:o + horizon].to_numpy(), "prevu": p}))
    return pd.concat(lignes, ignore_index=True)


def erreurs(r: pd.DataFrame, reference: pd.DataFrame | None = None) -> dict:
    e = r.reel - r.prevu
    s = {"mae": e.abs().mean(), "rmse": float(np.sqrt((e ** 2).mean())), "biais": e.mean()}
    if reference is not None:
        s["gain"] = 1 - s["mae"] / (reference.reel - reference.prevu).abs().mean()
    return {k: round(float(v), 3) for k, v in s.items()}


def intervalles_conformes(r: pd.DataFrame, niveau: float = .9, minimum: int = 6) -> pd.DataFrame:
    """Largeur tirée des erreurs déjà observées aux origines précédentes, sans hypothèse de loi normale."""
    r = r.copy()
    r["marge"] = np.nan
    for o in range(minimum, r.origine.max() + 1):
        passe = (r.reel - r.prevu)[r.origine < o].abs().sort_values().to_numpy()
        rang = min(int(np.ceil((len(passe) + 1) * niveau)) - 1, len(passe) - 1)
        r.loc[r.origine == o, "marge"] = passe[rang]
    r["dedans"] = np.where(r.marge.isna(), np.nan, ((r.reel - r.prevu).abs() <= r.marge).astype(float))
    return r


def diebold_mariano(a: pd.DataFrame, b: pd.DataFrame, retard: int = 20) -> float:
    """Statistique DM : l'écart entre deux modèles dépasse-t-il le hasard ? (|DM| > 1,96 : oui, à 95 %)"""
    d = ((a.reel - a.prevu).abs() - (b.reel - b.prevu).abs()).to_numpy()
    n, m = len(d), d.mean()
    v = ((d - m) ** 2).mean() + 2 * sum((1 - k / (retard + 1)) * ((d[k:] - m) * (d[:-k] - m)).mean() for k in range(1, retard + 1))
    return float(m / np.sqrt(v / n))
