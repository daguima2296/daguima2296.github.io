"""Quatre modèles, une seule interface : apprendre(historique) puis prevoir(dates futures)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import StandardScaler

from .calendrier import NOMS, descripteurs


class Moyenne:
    """Le strict minimum : prévoir chaque jour la moyenne du passé."""

    def apprendre(self, y: pd.Series):
        self.m = y.mean()
        return self

    def prevoir(self, jours: pd.DatetimeIndex) -> np.ndarray:
        return np.full(len(jours), self.m)


class MemeJourMoisDernier:
    """Le même jour ouvré, compté depuis le début ou la fin du mois précédent."""

    def apprendre(self, y: pd.Series):
        self.y, self.x = y, descripteurs(y.index)
        return self

    def prevoir(self, jours: pd.DatetimeIndex) -> np.ndarray:
        x, sortie, mois = descripteurs(jours), [], self.y.index.to_period("M")
        for d, l in x.iterrows():
            cle, val = ("reste", l.reste) if l.reste < l.rang else ("rang", l.rang)
            passe = self.y[(self.x[cle] == val).to_numpy() & (mois < d.to_period("M"))]
            sortie.append(passe.iloc[-1] if len(passe) else self.y.mean())
        return np.array(sortie)


class Echeancier:
    """Régression ridge sur l'échéancier de l'État : retraites, coupons, impôts, jour de la semaine."""

    def _matrice(self, j: pd.DatetimeIndex) -> np.ndarray:
        x = descripteurs(j)
        c = [x[n] for n in x.columns if n not in ("semaine", "mois", "jour", "rang", "reste")]
        c += [x.semaine == s for s in range(5)] + [x.rang == r for r in range(1, 6)] + [x.reste == r for r in range(4)]
        trimestriel = x.mois.isin([2, 5, 8, 11])  # grandes émissions trimestrielles
        c += [x.obligations_15 * trimestriel, x.obligations_fin * trimestriel, x.taxes_20 * trimestriel, (x.jour > 15) & x.mois.isin([1, 4, 6, 9])]
        c += [x.mois.isin([2, 3]) & (x.semaine == 2)]    # remboursements d'impôt du début d'année
        c += [f(2 * np.pi * j.dayofyear / 365.25) for f in (np.sin, np.cos)]
        return np.column_stack([np.asarray(v, float) for v in c])

    def apprendre(self, y: pd.Series):
        self.e = StandardScaler().fit(self._matrice(y.index))
        self.m = RidgeCV(np.logspace(0, 3, 13)).fit(self.e.transform(self._matrice(y.index)), y)
        return self

    def prevoir(self, jours):
        return self.m.predict(self.e.transform(self._matrice(jours)))


class Boosting:
    def _x(self, j):
        return descripteurs(j).assign(jour_annee=j.dayofyear)

    def apprendre(self, y):
        self.m = HistGradientBoostingRegressor(max_iter=200, learning_rate=.05, max_leaf_nodes=8, min_samples_leaf=10, l2_regularization=5, random_state=0).fit(self._x(y.index), y)
        return self

    def prevoir(self, jours):
        return self.m.predict(self._x(jours))


MODELES = {"Moyenne": Moyenne, "Même jour du mois dernier": MemeJourMoisDernier, "Gradient boosting": Boosting, "Échéancier de l'État": Echeancier}
