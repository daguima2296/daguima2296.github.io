"""Portefeuille fictif de contrats d'assurance, suivi mois par mois jusqu'à la résiliation ou la fin d'observation."""
from __future__ import annotations

import numpy as np
import pandas as pd

MOIS = 48


def generer(nb_clients: int = 12_000, graine: int = 11) -> pd.DataFrame:
    """Une ligne par client et par mois observé (format « personne-période »)."""
    rng = np.random.default_rng(graine)
    entree = rng.integers(0, 36, nb_clients)
    anciennete0 = np.where(rng.random(nb_clients) < 0.45, 0, rng.integers(1, 120, nb_clients))
    age = np.clip(rng.normal(46, 14, nb_clients), 18, 85).round()
    contrats = 1 + rng.binomial(3, 0.28, nb_clients)
    web = rng.random(nb_clients) < 0.38
    prime = np.clip(rng.lognormal(3.7, 0.4, nb_clients), 12, 220)
    sensibilite = rng.normal(0, 0.55, nb_clients)  # ce que l'entreprise n'observe jamais
    actif = np.ones(nb_clients, bool)
    hausse, reclam, sinistre = np.zeros(nb_clients), np.zeros((nb_clients, 6)), np.zeros((nb_clients, 12))
    contact = rng.integers(0, 24, nb_clients).astype(float)
    morceaux = []
    for t in range(MOIS):
        ici = np.flatnonzero(actif & (entree <= t))
        anc = anciennete0[ici] + t - entree[ici]
        anniversaire = (anc % 12 == 0) & (anc > 0)
        hausse[ici] = np.where(anniversaire, np.clip(rng.normal(0.045, 0.045, len(ici)), -0.05, 0.25), hausse[ici])
        prime[ici] *= np.where(anniversaire, 1 + hausse[ici], 1)
        reclam[ici] = np.roll(reclam[ici], 1, axis=1)
        reclam[ici, 0] = rng.random(len(ici)) < 0.022
        sinistre[ici] = np.roll(sinistre[ici], 1, axis=1)
        sinistre[ici, 0] = rng.random(len(ici)) < 0.012
        contact[ici] = np.where(rng.random(len(ici)) < 0.07, 0, contact[ici] + 1)
        nr, ns = reclam[ici].sum(1), sinistre[ici].sum(1)
        depuis_echeance = anc % 12
        z = (-5.25 + 1.05 * np.exp(-anc / 14) + 0.75 * (depuis_echeance <= 2) * (anc >= 12) + 9.0 * np.maximum(hausse[ici], 0) * (depuis_echeance <= 3)
             + 0.85 * nr + 0.35 * (nr > 0) * (hausse[ici] > 0.08) - 0.42 * (contrats[ici] - 1) + 0.28 * web[ici]
             - 0.012 * (age[ici] - 46) + 0.02 * np.minimum(contact[ici], 24) - 0.25 * (ns > 0) + sensibilite[ici])
        depart = rng.random(len(ici)) < 1 / (1 + np.exp(-z))
        morceaux.append(pd.DataFrame({
            "client_id": ici, "mois": t, "anciennete": anc, "age": age[ici], "nb_contrats": contrats[ici], "souscrit_web": web[ici].astype(int),
            "prime": prime[ici].round(2), "hausse_prime": hausse[ici].round(4), "mois_depuis_echeance": depuis_echeance,
            "reclamations_6m": nr.astype(int), "sinistre_12m": (ns > 0).astype(int), "mois_sans_contact": contact[ici], "resilie": depart.astype(int)}))
        actif[ici[depart]] = False
    return pd.concat(morceaux, ignore_index=True)
