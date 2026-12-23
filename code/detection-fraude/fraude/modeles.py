"""Quatre approches, de la plus simple à la plus complexe, évaluées sur le futur."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .variables import VARIABLES


def regles_metier(x: pd.DataFrame) -> np.ndarray:
    """Le point de comparaison : ce qu'un gestionnaire coderait dans un tableur."""
    return (1.0 * (x.arrets_12_mois >= 3) + 1.0 * (x.week_end_accole & (x.duree <= 7)) + 1.0 * (x.delai_declaration >= 5)
            + 1.5 * (x.distance_medecin_km > 40) + 1.0 * (x.ecart_duree_medecin > 14)).to_numpy(float) + x.montant.to_numpy() / 1e6


def decouper(x: pd.DataFrame):
    """Découpage dans le temps : 2023 et début 2024 pour apprendre, fin 2024 pour régler, 2025 pour juger."""
    t = x.date_debut
    return x[(t >= "2023-04-01") & (t < "2024-07-01")], x[(t >= "2024-07-01") & (t < "2025-01-01")], x[t >= "2025-01-01"]


def entrainer(appr: pd.DataFrame, regl: pd.DataFrame, graine: int = 0) -> dict:
    X, y = appr[VARIABLES], appr.fraude
    logit = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000, class_weight="balanced")).fit(X, y)
    foret = IsolationForest(n_estimators=300, random_state=graine, n_jobs=-1).fit(X)
    essais = []
    for feuilles in (7, 15, 31):
        for pas in (0.03, 0.08):
            m = HistGradientBoostingClassifier(max_leaf_nodes=feuilles, learning_rate=pas, max_iter=250, l2_regularization=2.0,
                                               min_samples_leaf=25, early_stopping=False, random_state=graine).fit(X, y)
            essais.append((average_precision_score(regl.fraude, m.predict_proba(regl[VARIABLES])[:, 1]), feuilles, pas, m))
    essais.sort(key=lambda e: -e[0])
    # Probabilités calibrées sur la période de réglage : indispensables pour raisonner en euros
    calibre = CalibratedClassifierCV(FrozenEstimator(essais[0][3]), method="sigmoid").fit(regl[VARIABLES], regl.fraude)
    return {
        "Règles métier": regles_metier,
        "Détection d'anomalies": lambda x: -foret.score_samples(x[VARIABLES]),
        "Régression logistique": lambda x: logit.predict_proba(x[VARIABLES])[:, 1],
        "Gradient boosting": lambda x: calibre.predict_proba(x[VARIABLES])[:, 1],
        "_logit": logit, "_boosting": essais[0][3], "_reglage": [(round(s, 4), f, p) for s, f, p, _ in essais],
    }


def mesurer(y: np.ndarray, score: np.ndarray, k: int) -> dict:
    haut = np.argsort(-score, kind="stable")[:k]
    return {"pr_auc": average_precision_score(y, score), "roc_auc": roc_auc_score(y, score),
            "precision_k": y[haut].mean(), "rappel_k": y[haut].sum() / y.sum()}


def gain_net(y, montant, score, k: int, cout_controle: float = 45.0, part_recuperee: float = 0.8) -> float:
    haut = np.argsort(-score, kind="stable")[:k]
    return float((y[haut] * montant[haut]).sum() * part_recuperee - cout_controle * k)


def intervalle(y, score, k: int, tirages: int = 400, graine: int = 0) -> tuple[float, float]:
    """Intervalle à 95 % de la précision parmi les k premiers, par rééchantillonnage."""
    rng = np.random.default_rng(graine)
    v = []
    for _ in range(tirages):
        i = rng.integers(0, len(y), len(y))
        v.append(y[i][np.argsort(-score[i], kind="stable")[:k]].mean())
    return tuple(np.percentile(v, [2.5, 97.5]))


def brier(y, p) -> float:
    return brier_score_loss(y, p)
