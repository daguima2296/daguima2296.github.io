import numpy as np
import pandas as pd
import pytest

from prevoyance.reel import N, VISIBLE, cape_cod, charger, couverture, elargissement, etudier, motif_rejet, reparer_primes


@pytest.mark.parametrize("decennie", ["1988-1997", "1998-2007"])
def test_fichiers_complets(decennie):
    d = charger(decennie)
    assert not d.duplicated(["branche", "code", "annee", "dev"]).any()
    assert (d.groupby(["branche", "code"]).size() == N * N).mean() > .85


def test_prime_aberrante_reparee_mais_pas_une_vraie_baisse():
    assert reparer_primes(np.array([200, 3, 300]))[0].tolist() == [200, 250, 300]
    assert reparer_primes(np.array([200, 90, 80, 85]))[1] == []


def test_le_tri_ignore_la_suite():
    paye = np.cumsum(np.ones((N, N)) * 1000, axis=1)
    futur_faux = np.where(VISIBLE, paye, -5)
    prime = np.full(N, 5000.0)
    assert motif_rejet(paye, prime) is None and motif_rejet(futur_faux, prime) is None
    assert cape_cod(paye, prime) == pytest.approx(cape_cod(futur_faux, prime))


def test_l_estimation_ne_voit_pas_la_suite():
    d = charger("1998-2007").query("branche == 'wkcomp'")
    tronque = d.copy()
    futur = (tronque.annee - 1998) + (tronque.dev - 1) >= N
    tronque.loc[futur, "paye"] *= 3
    a, b = etudier(d)[0], etudier(tronque)[0]
    assert a.code.tolist() == b.code.tolist()
    assert np.allclose(a.chain_ladder, b.chain_ladder) and np.allclose(a.erreur, b.erreur) and not np.allclose(a.reel, b.reel)


def test_elargissement():
    r = pd.DataFrame({"z": np.linspace(-4, 4, 401)})
    assert couverture(r) < .5 and couverture(r, elargissement(r)) == pytest.approx(.9, abs=.01)
