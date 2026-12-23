"""Raisons d'une alerte : on remplace chaque variable par sa valeur habituelle et on mesure la baisse du score."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .variables import VARIABLES

PHRASES = {
    "assures_meme_compte": lambda v: f"{int(v)} assurés sur le même compte bancaire",
    "fraudes_connues_medecin": lambda v: f"{int(v)} fraudes déjà confirmées chez ce prescripteur",
    "distance_medecin_km": lambda v: f"médecin à {v:.0f} km",
    "delai_declaration": lambda v: f"déclaré après {int(v)} jours",
    "duree": lambda v: f"arrêt de {int(v)} jours",
    "ecart_duree_medecin": lambda v: f"{v:+.0f} jours par rapport à l'habitude du médecin",
    "duree_moyenne_medecin": lambda v: f"médecin qui prescrit {v:.0f} jours en moyenne",
    "arrets_12_mois": lambda v: f"{int(v)} arrêts en 12 mois",
    "jours_12_mois": lambda v: f"{int(v)} jours d'arrêt en 12 mois",
    "teleconsultation": lambda v: "prescrit en téléconsultation" if v else "prescrit au cabinet",
    "week_end_accole": lambda v: "accolé à un week-end" if v else "sans week-end accolé",
    "debut_lundi": lambda v: "commence un lundi" if v else "ne commence pas un lundi",
    "debut_vendredi": lambda v: "commence un vendredi" if v else "ne commence pas un vendredi",
    "arrets_medecin_90j": lambda v: f"{int(v)} arrêts du médecin en 90 jours",
    "jours_depuis_dernier": lambda v: f"dernier arrêt il y a {int(v)} jours" if v < 730 else "aucun arrêt récent",
    "medecins_meme_compte": lambda v: f"{int(v)} médecins liés au même compte",
}


def raisons(modele, x: pd.DataFrame, reference: pd.DataFrame, n: int = 3) -> list[list[str]]:
    base = np.log(np.clip(modele.predict_proba(x[VARIABLES])[:, 1], 1e-6, 1 - 1e-6))
    mediane = reference[VARIABLES].median()
    effets = {}
    for v in PHRASES:
        z = x[VARIABLES].copy()
        z[v] = float(mediane[v])
        effets[v] = base - np.log(np.clip(modele.predict_proba(z)[:, 1], 1e-6, 1))
    e = pd.DataFrame(effets, index=x.index)
    return [[PHRASES[v](x.at[i, v]) for v in e.loc[i].sort_values(ascending=False).index[:n] if e.at[i, v] > 0.02] for i in x.index]
