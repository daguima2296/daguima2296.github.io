import numpy as np
import pandas as pd
import pytest

from fraude.generer import Reglages, generer
from fraude.modeles import decouper, gain_net, mesurer
from fraude.variables import VARIABLES, Fenetre, calculer


@pytest.fixture(scope="module")
def donnees():
    return generer(Reglages(nb_assures=1500, nb_arrets=5000))


def test_pas_de_fuite_du_futur(donnees):
    """Effacer le futur ne doit changer aucune variable du passé."""
    complet, tronque = calculer(donnees), calculer(donnees.iloc[:2500])
    pd.testing.assert_frame_equal(complet.iloc[:2500][VARIABLES], tronque[VARIABLES])


def test_la_fraude_du_jour_reste_inconnue(donnees):
    """Changer l'étiquette d'un arrêt ne change pas ses propres variables."""
    autre = donnees.copy()
    autre.loc[4000, "fraude"] = 1 - autre.loc[4000, "fraude"]
    pd.testing.assert_series_equal(calculer(donnees).loc[4000, VARIABLES], calculer(autre).loc[4000, VARIABLES])


def test_fenetre_glissante():
    f = Fenetre(10)
    f.ajouter(0, 5), f.ajouter(8, 2)
    assert f.lire(9) == (2, 7) and f.lire(15) == (1, 2)


def test_decoupage_dans_l_ordre(donnees):
    a, b, c = decouper(calculer(donnees))
    assert a.date_debut.max() < b.date_debut.min() <= b.date_debut.max() < c.date_debut.min()


def test_mesures():
    y, s = np.array([1, 0, 1, 0]), np.array([.9, .8, .7, .1])
    assert mesurer(y, s, 2)["precision_k"] == .5
    assert gain_net(y, np.array([100., 0, 0, 0]), s, 1, cout_controle=10) == 70
