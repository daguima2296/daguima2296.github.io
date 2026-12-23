import numpy as np
import pandas as pd
import pytest

from resiliation.decision import cible_trois_mois, courbe_ciblage, valeur_attendue
from resiliation.generer import generer
from resiliation.survie import NOMS, coefficients, kaplan_meier, modele_risque, preparer


def test_kaplan_meier_a_la_main():
    # 4 clients : départ au mois 1, départ au mois 2, deux encore présents au mois 2
    ages = np.array([0, 1, 0, 1, 2, 0, 1, 2, 0, 1, 2])
    ev = np.array([0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0])
    assert kaplan_meier(ages, ev, 2).survie.tolist() == pytest.approx([1, .75, .75 * 2 / 3])


def test_cible_regarde_trois_mois():
    x = pd.DataFrame({"client_id": 0, "mois": range(8), "resilie": [0] * 6 + [0, 0]})
    x.loc[5, "resilie"] = 1
    assert cible_trois_mois(x).iloc[:6].tolist() == [0, 0, 0, 1, 1, 1] and np.isnan(cible_trois_mois(x).iloc[7])


def test_coefficients_redonnent_le_modele():
    x = generer(1500)
    m = modele_risque().fit(x, x.resilie)
    c = coefficients(m)
    z = c["constante"] + preparer(x) @ np.array([c[n] for n in NOMS])
    assert np.allclose(1 / (1 + np.exp(-z)), m.predict_proba(x)[:, 1])


def test_personne_ne_revient():
    x = generer(800)
    assert (x.groupby("client_id").resilie.sum() <= 1).all()
    assert (x[x.resilie == 1].set_index("client_id").mois == x.groupby("client_id").mois.max().loc[x[x.resilie == 1].client_id]).all()


def test_decision():
    assert valeur_attendue(np.array([0.0]), np.array([50.0]))[0] == -12
    assert courbe_ciblage(np.array([1, 0]), np.array([.9, .1]), [0, .5, 1]) == [0, 1, 1]
