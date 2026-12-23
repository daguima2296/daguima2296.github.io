"""Trois modèles, une seule interface : apprendre(historique) puis prevoir(dates futures)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV

from .calendrier import descripteurs


class MemeJourMoisDernier:
    """Référence naïve mais sérieuse : le même jour ouvré, compté depuis la fin ou le début du mois précédent."""

    def apprendre(self, y: pd.Series):
        self.y, self.x = y, descripteurs(y.index)
        return self

    def prevoir(self, jours: pd.DatetimeIndex) -> np.ndarray:
        x, sortie = descripteurs(jours), []
        for d, l in x.iterrows():
            cle, val = ("reste", l.reste) if l.reste < l.rang else ("rang", l.rang)
            passe = self.y[(self.x[cle] == val) & (self.y.index.to_period("M") < d.to_period("M"))]
            sortie.append(passe.iloc[-1] if len(passe) else self.y.iloc[-60:].mean())
        return np.array(sortie)


class RegressionCalendaire:
    """Régression ridge : tendance, saison de Fourier et effets de position dans le mois."""

    def __init__(self, demi_vie: int = 500):
        self.demi_vie = demi_vie

    def _matrice(self, j: pd.DatetimeIndex) -> np.ndarray:
        x = descripteurs(j)
        t = (j - self.origine).days.to_numpy() / 365.25
        c = [t] + [f(2 * np.pi * k * j.dayofyear / 365.25) for k in (1, 2, 3) for f in (np.sin, np.cos)]
        c += [(x.reste == r) for r in range(5)] + [(x.rang == r) for r in range(12)] + [(x.semaine == s) for s in range(5)]
        trimestre = x.mois.isin([3, 6, 9, 12])
        c += [x.ecart_veille > 1] + [trimestre & (x.rang == r) for r in range(8, 13)] + [(x.mois == m) for m in range(1, 13)]
        c += [(x.mois == 12) & x.rang.between(8, 15)]
        return np.column_stack([np.asarray(v, float) for v in c])

    def apprendre(self, y: pd.Series):
        self.origine = y.index[0]
        poids = .5 ** (np.arange(len(y))[::-1] / self.demi_vie)  # le passé récent compte plus
        borne = np.clip(y, *np.percentile(y, [.5, 99.5]))          # un choc isolé ne doit pas tout déplacer
        self.m = RidgeCV(np.logspace(-2, 2, 9)).fit(self._matrice(y.index), borne, sample_weight=poids)
        return self

    def prevoir(self, jours):
        return self.m.predict(self._matrice(jours))


class Boosting:
    def _x(self, j):
        x = descripteurs(j)
        return x.assign(jour_annee=j.dayofyear, t=(j - self.origine).days)

    def apprendre(self, y):
        self.origine = y.index[0]
        self.m = HistGradientBoostingRegressor(max_iter=250, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=8, random_state=0).fit(self._x(y.index), y)
        return self

    def prevoir(self, jours):
        return self.m.predict(self._x(jours))


MODELES = {"Même jour du mois dernier": MemeJourMoisDernier, "Gradient boosting": Boosting, "Régression calendaire": RegressionCalendaire}
