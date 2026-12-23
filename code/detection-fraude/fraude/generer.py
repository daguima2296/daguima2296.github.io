"""Fabrique un portefeuille fictif d'arrêts de travail, avec trois mécanismes de fraude cachés.

Aucune donnée réelle. Les fraudes sont volontairement imparfaites et une partie des cas honnêtes
leur ressemble, sinon n'importe quel modèle atteindrait 100 %.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Reglages:
    nb_assures: int = 9_000
    nb_medecins: int = 420
    nb_employeurs: int = 600
    nb_arrets: int = 42_000
    debut: str = "2023-01-01"
    fin: str = "2025-12-31"
    medecins_complices: int = 7
    part_opportunistes: float = 0.012
    reseaux: int = 14
    graine: int = 42


def _assures(r: Reglages, rng: np.random.Generator) -> pd.DataFrame:
    a = pd.DataFrame({
        "assure_id": np.arange(r.nb_assures),
        "age": np.clip(rng.normal(42, 11, r.nb_assures), 18, 66).round().astype(int),
        "employeur_id": rng.integers(0, r.nb_employeurs, r.nb_assures),
        "medecin_habituel": rng.integers(0, r.nb_medecins, r.nb_assures),
        "indemnite_jour": np.clip(rng.lognormal(3.9, 0.35, r.nb_assures), 22, 160).round(2),
        "date_adhesion": pd.Timestamp("2015-01-01") + pd.to_timedelta(rng.integers(0, 3000, r.nb_assures), "D"),
        "fragilite": rng.gamma(1.6, 0.6, r.nb_assures),
    })
    a["compte_bancaire"] = a.assure_id  # un compte par personne au départ
    a["profil"] = "honnete"
    opportunistes = rng.choice(r.nb_assures, int(r.nb_assures * r.part_opportunistes), replace=False)
    a.loc[opportunistes, "profil"] = "opportuniste"

    # Réseaux : 4 à 8 assurés partagent un compte et consultent un médecin complice
    libres = rng.permutation(np.setdiff1d(a.assure_id, opportunistes))
    curseur = 0
    for k in range(r.reseaux):
        taille = int(rng.integers(4, 9))
        membres = libres[curseur:curseur + taille]
        curseur += taille
        a.loc[membres, "profil"] = "reseau"
        a.loc[membres, "medecin_habituel"] = k % r.medecins_complices
        # Le partage de compte n'est pas systématique : certains membres sont plus prudents
        prudents = rng.random(taille) < 0.6
        a.loc[membres[~prudents], "compte_bancaire"] = membres[0]

    # Couples honnêtes avec compte joint : de faux signaux nécessaires
    couples = libres[curseur:curseur + 900].reshape(-1, 2)
    a.loc[couples[:, 1], "compte_bancaire"] = couples[:, 0]
    return a


def generer(r: Reglages = Reglages()) -> pd.DataFrame:
    rng = np.random.default_rng(r.graine)
    a = _assures(r, rng)
    poids = a.fragilite.to_numpy() * np.where(a.profil == "honnete", 1.0, 2.6)
    qui = rng.choice(r.nb_assures, r.nb_arrets, p=poids / poids.sum())
    d = a.iloc[qui].reset_index(drop=True)

    jours = pd.date_range(r.debut, r.fin)
    saison = 1 + 0.35 * np.cos((jours.dayofyear.to_numpy() - 20) / 365 * 2 * np.pi)
    semaine = np.array([1.9, 1.2, 1.0, 0.9, 0.8, 0.25, 0.2])[jours.dayofweek]
    p = saison * semaine
    d["date_debut"] = jours[rng.choice(len(jours), len(d), p=p / p.sum())]
    d["duree"] = np.clip(rng.lognormal(1.85, 0.85, len(d)), 1, 180).round().astype(int)
    d["delai_declaration"] = rng.poisson(2.2, len(d))
    change = rng.random(len(d)) < 0.18
    d["medecin_id"] = np.where(change, rng.integers(0, r.nb_medecins, len(d)), d.medecin_habituel)
    d["prolongation"] = (rng.random(len(d)) < 0.14).astype(int)
    d["teleconsultation"] = (rng.random(len(d)) < 0.12).astype(int)
    d["distance_medecin_km"] = np.clip(rng.lognormal(1.8, 0.9, len(d)), 0.2, 400).round(1)

    # Passage à l'acte : un fraudeur dépose aussi de vrais arrêts
    opp = (d.profil == "opportuniste") & (rng.random(len(d)) < 0.45)
    res = (d.profil == "reseau") & (rng.random(len(d)) < 0.5)
    n = int(opp.sum())
    d.loc[opp, "duree"] = rng.choice([3, 4, 5, 7, 14], n, p=[.22, .22, .26, .2, .1])
    lundi = d.date_debut - pd.to_timedelta(d.date_debut.dt.dayofweek, "D")
    colle = opp & (rng.random(len(d)) < 0.55)
    d.loc[colle, "date_debut"] = lundi[colle] + pd.to_timedelta(rng.choice([0, 4], int(colle.sum())), "D")
    d.loc[opp, "teleconsultation"] = (rng.random(n) < 0.35).astype(int)
    d.loc[opp, "delai_declaration"] = rng.poisson(3.4, n)
    m = int(res.sum())
    d.loc[res, "duree"] = np.clip(rng.normal(16, 8, m), 4, 60).round().astype(int)
    d.loc[res, "distance_medecin_km"] = np.clip(rng.lognormal(2.7, 0.9, m), 1, 400).round(1)
    d.loc[res, "prolongation"] = (rng.random(m) < 0.4).astype(int)
    d["fraude"] = (opp | res).astype(int)

    d["montant"] = (d.duree.clip(lower=0) * d.indemnite_jour).round(2)
    d = d.sort_values(["date_debut", "assure_id"], kind="stable").reset_index(drop=True)
    d.insert(0, "arret_id", np.arange(len(d)))
    return d.drop(columns=["fragilite", "medecin_habituel"])
