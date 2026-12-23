import pytest

from parcours.attribution import dernier_contact, markov, matrice_transition, proba_signature, shapley
from parcours.test_ab import comparer, taille_necessaire

C = [(("A", "B"), True), (("A",), False), (("B",), True), (("A",), False)]


def test_markov_a_la_main():
    m, pos = matrice_transition(C, ["A", "B"])
    # DEBUT vers A 3/4, vers B 1/4 ; A vers B 1/3 ; B vers SIGNE 1
    assert proba_signature(m, pos) == pytest.approx(3 / 4 / 3 + 1 / 4)
    assert proba_signature(m, pos, "B") == 0
    assert proba_signature(m, pos, "A") == pytest.approx(1 / 4)


def test_toutes_les_signatures_sont_reparties():
    for f in (markov, shapley):
        assert sum(f(C, ["A", "B"]).values()) == pytest.approx(2)
    assert dernier_contact(C) == {"B": 2}


def test_shapley_ignore_un_canal_inutile():
    assert shapley(C, ["A", "B", "Z"])["Z"] == 0


def test_ab():
    r = comparer(100, 1000, 100, 1000)
    assert r["ecart"] == 0 and r["p_valeur"] == pytest.approx(1)
    assert comparer(100, 1000, 160, 1000)["p_valeur"] < .001
    assert taille_necessaire(.1, .02) == pytest.approx(3841, abs=5)
