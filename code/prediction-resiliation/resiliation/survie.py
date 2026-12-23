"""Analyse de survie écrite à la main : Kaplan-Meier avec entrées tardives, puis risque mensuel."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


def kaplan_meier(ages: np.ndarray, evenement: np.ndarray, maximum: int = 60) -> pd.DataFrame:
    """Survie selon l'ancienneté. Chaque client ne compte que pendant les mois où on l'observe vraiment :
    un client présent depuis cinq ans à son arrivée dans les données n'est pas la preuve qu'on survit cinq ans."""
    t = np.arange(maximum + 1)
    risque = np.array([(ages == k).sum() for k in t])
    departs = np.array([evenement[ages == k].sum() for k in t])
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(risque > 0, departs / risque, 0)
        greenwood = np.cumsum(np.where(risque > departs, departs / (risque * (risque - departs)), 0))
    s = np.cumprod(1 - h)
    e = 1.96 * s * np.sqrt(greenwood)
    return pd.DataFrame({"mois": t, "a_risque": risque, "departs": departs, "survie": s, "bas": np.clip(s - e, 0, 1), "haut": np.clip(s + e, 0, 1)})


NOMS = ["client_recent", "log_anciennete", "juste_apres_echeance", "hausse_recente", "reclamations", "reclamation_et_hausse",
        "contrats_en_plus", "souscrit_web", "age", "sans_contact", "sinistre"]


def preparer(x: pd.DataFrame) -> np.ndarray:
    anc, ech, h, r = (x[c].to_numpy(float) for c in ("anciennete", "mois_depuis_echeance", "hausse_prime", "reclamations_6m"))
    return np.column_stack([
        np.exp(-anc / 14), np.log1p(anc), (ech <= 2) * (anc >= 12), np.maximum(h, 0) * (ech <= 3) * 100, r, (r > 0) * np.maximum(h, 0) * 100,
        x.nb_contrats - 1, x.souscrit_web, (x.age - 46) / 10, np.minimum(x.mois_sans_contact, 24) / 12, x.sinistre_12m]).astype(float)


def modele_risque() -> Pipeline:
    """Régression logistique sur des mois-clients : c'est un modèle de survie à temps discret."""
    return make_pipeline(FunctionTransformer(preparer), StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))


def coefficients(m: Pipeline) -> dict:
    """Coefficients dans l'unité d'origine, pour les expliquer et les porter dans le navigateur."""
    e, r = m[1], m[2]
    b = r.coef_[0] / e.scale_
    return {"constante": float(r.intercept_[0] - (b * e.mean_).sum()), **{n: float(v) for n, v in zip(NOMS, b)}}
