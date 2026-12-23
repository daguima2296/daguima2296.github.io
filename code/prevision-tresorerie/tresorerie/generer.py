"""Flux net quotidien fictif d'une banque régionale, en millions d'euros."""
import numpy as np
import pandas as pd

from .calendrier import descripteurs, jours_ouvres


def generer(debut="2021-01-01", fin="2025-12-31", graine=5) -> pd.Series:
    rng = np.random.default_rng(graine)
    j = jours_ouvres(debut, fin)
    x, t = descripteurs(j), np.arange(len(j))
    y = 6 + 0.004 * t + 5 * np.sin(2 * np.pi * j.dayofyear / 365.25 + .8)
    y = y + 38 * (x.reste == 1) + 24 * (x.reste == 0) + 11 * (x.reste == 2)          # salaires
    y = y - 27 * (x.rang == 3) - 15 * (x.rang == 4) - 9 * x.rang.isin([5, 6])           # loyers et prélèvements
    y = y - 33 * (x.mois.isin([3, 6, 9, 12]) & x.rang.isin([10])) + 7 * (x.ecart_veille > 1) - 4 * (x.semaine == 4)
    y = y - 14 * ((x.mois == 12) & x.rang.between(8, 15)) - 6 * (x.mois == 8)
    y = y + 10 * (j >= "2024-02-01") * (x.reste == 1)                                   # rupture : un gros employeur arrive
    bruit = np.zeros(len(j))
    for i in range(1, len(j)):
        bruit[i] = .45 * bruit[i - 1] + rng.normal(0, 4.2)
    chocs = (rng.random(len(j)) < .012) * rng.normal(0, 26, len(j))
    return pd.Series((y + bruit + chocs).round(3), index=j, name="flux_net")
