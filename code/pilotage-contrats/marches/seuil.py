"""Un seuil légal laisse-t-il une trace ? Méthode de l'accumulation (« bunching »), courante en économie publique.

On regarde combien de marchés s'arrêtent juste avant le seuil, comparé à ce qu'on attendrait
si la répartition était lisse. Puis on refait le calcul là où il n'y a pas de seuil.
"""
from __future__ import annotations

import numpy as np

PAS = 0.25


def histogramme(h: np.ndarray, bas: float = 2, haut: float = 30) -> tuple[np.ndarray, np.ndarray]:
    bornes = np.arange(bas, haut + PAS / 2, PAS)
    return bornes[:-1], np.histogram(h, bornes)[0]


def courbe_lisse(x: np.ndarray, n: np.ndarray, exclu: np.ndarray, degre: int = 4, tours: int = 50) -> np.ndarray:
    """Régression de Poisson polynomiale, ajustée sans les cases proches du seuil."""
    u = (x - x.mean()) / (np.ptp(x) / 2)
    X = np.vander(u, degre + 1)
    b = np.linalg.lstsq(X[~exclu], np.log(n[~exclu] + .5), rcond=None)[0]
    for _ in range(tours):
        mu = np.exp(X @ b)
        W = mu[~exclu][:, None]
        pas = np.linalg.solve(X[~exclu].T @ (W * X[~exclu]), X[~exclu].T @ (n - mu)[~exclu])
        b = b + pas
        if np.abs(pas).max() < 1e-9:
            break
    return np.exp(X @ b)


def exces(h: np.ndarray, seuil: float, avant: float = 1.0, apres: float = 1.0) -> dict:
    x, n = histogramme(h)
    zone = (x >= seuil - avant - 1e-9) & (x < seuil + apres - 1e-9)
    lisse = courbe_lisse(x, n, zone)
    a = (x >= seuil - avant - 1e-9) & (x < seuil - 1e-9)
    return {"observes": int(n[a].sum()), "attendus": float(lisse[a].sum()), "exces": float(n[a].sum() - lisse[a].sum()), "lisse": lisse, "x": x, "n": n}


def rapport(h: np.ndarray, seuil: float, largeur: float = .5) -> float:
    """Marchés juste avant le seuil pour un marché juste après."""
    return float(((h >= seuil - largeur) & (h < seuil)).sum() / max(((h >= seuil) & (h < seuil + largeur)).sum(), 1))


def bootstrap(h: np.ndarray, acheteurs: np.ndarray, seuil: float, tirages: int = 300, graine: int = 0) -> tuple[float, float]:
    """Intervalle à 95 % en retirant des acheteurs entiers : les marchés d'une même mairie se ressemblent."""
    rng = np.random.default_rng(graine)
    garde = (h >= 2) & (h < 30)
    h, acheteurs = h[garde], acheteurs[garde]
    _, code = np.unique(acheteurs, return_inverse=True)
    blocs = np.split(h[np.argsort(code, kind="stable")], np.cumsum(np.bincount(code))[:-1])
    v = [exces(np.concatenate([blocs[i] for i in rng.integers(0, len(blocs), len(blocs))]), seuil)["exces"] for _ in range(tirages)]
    return tuple(float(q) for q in np.percentile(v, [2.5, 97.5]))
