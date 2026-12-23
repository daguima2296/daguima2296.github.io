from datetime import date

import numpy as np
import pandas as pd
import pytest

from tresorerie.calendrier import descripteurs, feries, n_ieme, ouvre, rendez_vous
from tresorerie.evaluer import intervalles_conformes, rejouer
from tresorerie.lire import controler
from tresorerie.modeles import MODELES


def serie(debut="2022-04-18", fin="2024-06-28"):
    j = pd.DatetimeIndex([d for d in pd.bdate_range(debut, fin) if ouvre(d.date())])
    return pd.Series(np.random.default_rng(0).normal(0, 30, len(j)), index=j)


def test_jours_feries_2025():
    attendus = {(1, 1), (1, 20), (2, 17), (5, 26), (6, 19), (7, 4), (9, 1), (10, 13), (11, 11), (11, 27), (12, 25)}
    assert {(d.month, d.day) for d in feries(2025)} == attendus


def test_n_ieme_jour():
    assert n_ieme(2025, 5, 0, -1) == date(2025, 5, 26) and n_ieme(2025, 12, 2, 2) == date(2025, 12, 10)


def test_echeances_decalees():
    r = rendez_vous(2025)
    assert "prestations_1er" in r[date(2025, 1, 31)]     # 1er février 2025 : un samedi, versé la veille
    assert "acompte_impot" in r[date(2025, 6, 16)]       # 15 juin 2025 : un dimanche, encaissé le lundi
    assert "obligations_15" in r[date(2025, 2, 18)]      # 15 février : samedi, puis lundi férié


def test_prestations_du_1er_janvier_comptees_en_decembre():
    x = descripteurs(pd.DatetimeIndex(["2024-12-31"]))
    assert x.prestations_1er.iloc[0] == 1 and x.obligations_fin.iloc[0] == 1


@pytest.mark.parametrize("nom", MODELES)
def test_le_futur_ne_change_rien(nom):
    y = serie()
    faux = y.copy()
    faux.iloc[500:] = 9999
    futur = y.index[500:510]
    assert np.allclose(MODELES[nom]().apprendre(y.iloc[:500]).prevoir(futur), MODELES[nom]().apprendre(faux.iloc[:500]).prevoir(futur))


def test_marge_calculee_sur_le_passe():
    r = pd.DataFrame({"origine": np.repeat(range(8), 5), "reel": 0.0, "prevu": np.repeat([1, 1, 1, 1, 1, 1, 50, 1], 5)})
    assert intervalles_conformes(r).query("origine == 6").marge.iloc[0] == 1


def test_le_controle_voit_un_solde_faux():
    t = pd.DataFrame({"ouverture": [10., 12.], "entrees": [5., 1.], "sorties": [3., 1.], "cloture": [12., 12.]})
    t["net"] = t.entrees - t.sorties
    assert controler(t)["soldes_faux"] == 0
    t.loc[1, "cloture"] = 13
    assert controler(t)["soldes_faux"] == 1
