"""Variables calculées au moment du dépôt : seulement avec ce qui était connu ce jour-là.

C'est le point délicat du projet. Calculer « nombre d'arrêts du médecin » sur toute la période
ferait entrer le futur dans le passé, et les résultats seraient faux.
"""
from __future__ import annotations

from collections import defaultdict, deque

import numpy as np
import pandas as pd

DELAI_CONTROLE = 60  # jours avant de connaître l'issue d'un contrôle

VARIABLES = [
    "age", "anciennete_jours", "indemnite_jour", "duree", "delai_declaration", "prolongation", "teleconsultation",
    "distance_medecin_km", "debut_lundi", "debut_vendredi", "week_end_accole", "arrets_12_mois", "jours_12_mois",
    "jours_depuis_dernier", "arrets_medecin_90j", "duree_moyenne_medecin", "ecart_duree_medecin",
    "fraudes_connues_medecin", "assures_meme_compte", "medecins_meme_compte", "nouveau_medecin", "arrets_employeur_30j",
]


class Fenetre:
    """Compte et somme glissants sur les n derniers jours."""

    def __init__(self, jours: int):
        self.jours, self.file, self.total = jours, deque(), 0.0

    def lire(self, jour: int) -> tuple[int, float]:
        while self.file and self.file[0][0] < jour - self.jours:
            self.total -= self.file.popleft()[1]
        return len(self.file), self.total

    def ajouter(self, jour: int, valeur: float) -> None:
        self.file.append((jour, valeur))
        self.total += valeur


def calculer(d: pd.DataFrame) -> pd.DataFrame:
    assert d.date_debut.is_monotonic_increasing, "Les arrêts doivent être triés par date"
    x = d.copy()
    x["anciennete_jours"] = (x.date_debut - x.date_adhesion).dt.days
    jour_semaine = x.date_debut.dt.dayofweek
    x["debut_lundi"] = (jour_semaine == 0).astype(int)
    x["debut_vendredi"] = (jour_semaine == 4).astype(int)
    dernier = (x.date_debut + pd.to_timedelta(x.duree - 1, "D")).dt.dayofweek
    x["week_end_accole"] = ((jour_semaine == 0) | dernier.isin([4, 5, 6])).astype(int)

    assure = defaultdict(lambda: Fenetre(365))
    medecin = defaultdict(lambda: Fenetre(90))
    employeur = defaultdict(lambda: Fenetre(30))
    dernier_arret: dict[int, int] = {}
    medecins_vus = defaultdict(set)
    compte_assures, compte_medecins = defaultdict(set), defaultdict(set)
    attente: deque = deque()  # fraudes pas encore révélées par un contrôle
    fraudes_medecin = defaultdict(int)
    duree_globale, nb_global = 9.0, 1

    jour0 = x.date_debut.iloc[0]
    jours = (x.date_debut - jour0).dt.days.to_numpy()
    sorties = {k: np.zeros(len(x)) for k in (
        "arrets_12_mois", "jours_12_mois", "jours_depuis_dernier", "arrets_medecin_90j", "duree_moyenne_medecin",
        "fraudes_connues_medecin", "assures_meme_compte", "medecins_meme_compte", "nouveau_medecin", "arrets_employeur_30j")}
    colonnes = zip(jours, x.assure_id, x.medecin_id, x.employeur_id, x.compte_bancaire, x.duree, x.fraude)
    for i, (j, a, m, e, c, duree, fraude) in enumerate(colonnes):
        while attente and attente[0][0] <= j:
            fraudes_medecin[attente.popleft()[1]] += 1
        # 1. Lire le passé
        sorties["arrets_12_mois"][i], sorties["jours_12_mois"][i] = assure[a].lire(j)
        sorties["jours_depuis_dernier"][i] = min(j - dernier_arret[a], 730) if a in dernier_arret else 730
        n, s = medecin[m].lire(j)
        sorties["arrets_medecin_90j"][i] = n
        # Moyenne lissée : un médecin avec deux arrêts ne doit pas sembler extrême
        sorties["duree_moyenne_medecin"][i] = (s + 10 * duree_globale) / (n + 10)
        sorties["fraudes_connues_medecin"][i] = fraudes_medecin[m]
        sorties["assures_meme_compte"][i] = len(compte_assures[c] | {a})
        sorties["medecins_meme_compte"][i] = len(compte_medecins[c] | {m})
        sorties["nouveau_medecin"][i] = float(bool(medecins_vus[a]) and m not in medecins_vus[a])
        sorties["arrets_employeur_30j"][i] = employeur[e].lire(j)[0]
        # 2. Puis seulement ajouter l'arrêt courant
        assure[a].ajouter(j, duree)
        medecin[m].ajouter(j, duree)
        employeur[e].ajouter(j, 1)
        dernier_arret[a] = j
        medecins_vus[a].add(m)
        compte_assures[c].add(a)
        compte_medecins[c].add(m)
        nb_global += 1
        duree_globale += (duree - duree_globale) / nb_global
        if fraude:
            attente.append((j + DELAI_CONTROLE, m))
    for k, v in sorties.items():
        x[k] = v
    x["ecart_duree_medecin"] = x.duree - x.duree_moyenne_medecin
    return x
