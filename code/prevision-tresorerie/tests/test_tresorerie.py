from datetime import date

import numpy as np
import pandas as pd
import pytest

from tresorerie.calendrier import descripteurs, feries, jours_ouvres, paques
from tresorerie.evaluer import intervalles_conformes, rejouer
from tresorerie.generer import generer
from tresorerie.modeles import MODELES


@pytest.mark.parametrize("d", [date(2021, 4, 4), date(2024, 3, 31), date(2025, 4, 20), date(2026, 4, 5)])
def test_paques(d):
    assert paques(d.year) == d


def test_onze_feries():
    assert len(feries(2025)) == 11 and date(2025, 5, 29) in feries(2025)


def test_position_dans_le_mois():
    x = descripteurs(jours_ouvres("2025-05-01", "2025-05-31"))
    assert x.index[0] == pd.Timestamp("2025-05-02") and x["rang"].iloc[0] == 0 and x["reste"].iloc[-1] == 0


@pytest.mark.parametrize("nom", MODELES)
def test_le_futur_ne_change_rien(nom):
    y = generer("2022-01-01", "2024-03-31")
    o = y.index.searchsorted(pd.Timestamp("2024-02-01"))
    faux = y.copy()
    faux.iloc[o:] = 9999
    futur = y.index[o:o + 10]
    assert np.allclose(MODELES[nom]().apprendre(y.iloc[:o]).prevoir(futur), MODELES[nom]().apprendre(faux.iloc[:o]).prevoir(futur))


def test_marge_calculee_sur_le_passe():
    r = pd.DataFrame({"origine": np.repeat(range(8), 5), "reel": 0.0, "prevu": np.repeat([1, 1, 1, 1, 1, 1, 50, 1], 5)})
    assert intervalles_conformes(r).query("origine == 6").marge.iloc[0] == 1
