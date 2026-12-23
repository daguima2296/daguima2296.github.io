import numpy as np
import pandas as pd
import pytest

from prevoyance.provisions import bootstrap, bornhuetter_ferguson, chain_ladder
from prevoyance.rentabilite import hausse_necessaire

# Triangle de Taylor et Ashe, celui de l'article de Mack (1993) : provision publiée 18 681 milliers, erreur 2 447
TAYLOR_ASHE = [
    [357848, 1124788, 1735330, 2218270, 2745596, 3319994, 3466336, 3606286, 3833515, 3901463],
    [352118, 1236139, 2170033, 3353322, 3799067, 4120063, 4647867, 4914039, 5339085],
    [290507, 1292306, 2218525, 3235179, 3985995, 4132918, 4628910, 4909315],
    [310608, 1418858, 2195047, 3757447, 4029929, 4381982, 4588268],
    [443160, 1136350, 2128333, 2897821, 3402672, 3873311],
    [396132, 1333217, 2180715, 2985752, 3691712],
    [440832, 1288463, 2419861, 3483130],
    [359480, 1421128, 2864498],
    [376686, 1363294],
    [344014]]


@pytest.fixture
def t():
    return pd.DataFrame([l + [np.nan] * (10 - len(l)) for l in TAYLOR_ASHE], dtype=float)


def test_on_retrouve_l_article_de_mack(t):
    r = chain_ladder(t)
    assert r.total / 1000 == pytest.approx(18681, abs=1)
    assert r.erreur_totale / 1000 == pytest.approx(2447, abs=2)
    assert r.erreurs[1] / 1000 == pytest.approx(76, abs=1) and r.erreurs[9] / 1000 == pytest.approx(1363, abs=2)


def test_bootstrap_coherent_avec_chain_ladder(t):
    b = bootstrap(t, 2000)
    assert b.mean() == pytest.approx(18_681_000, rel=.04) and 2_500_000 < b.std() < 3_400_000


def test_annee_la_plus_ancienne_sans_provision(t):
    assert chain_ladder(t).provisions[0] == 0
    assert bornhuetter_ferguson(t, np.full(10, 1e6), .8)[0] == pytest.approx(0)


def test_hausse():
    assert hausse_necessaire(.88, .8) == pytest.approx(.1) and hausse_necessaire(.7, .8) == 0
