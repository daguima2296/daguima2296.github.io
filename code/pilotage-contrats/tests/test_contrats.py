import sqlite3
from datetime import date

import pytest

from contrats.alertes import analyser, situation
from contrats.base import Base
from contrats.dates import ajouter_mois, fin_de_periode, limite_preavis, terme_en_cours
from contrats.demo import CONTRATS, activite
from contrats.modele import Avenant, Contrat, Mois

D = date


def regles(c, act, jour):
    return {a.regle: a for a in analyser([c], act, jour)}


@pytest.mark.parametrize("d, n, attendu", [(D(2025, 1, 31), 1, D(2025, 2, 28)), (D(2024, 1, 31), 1, D(2024, 2, 29)), (D(2025, 11, 30), 3, D(2026, 2, 28)), (D(2025, 3, 31), -1, D(2025, 2, 28))])
def test_ajouter_mois(d, n, attendu):
    assert ajouter_mois(d, n) == attendu


def test_periodes():
    assert fin_de_periode(D(2025, 1, 1), 12) == D(2025, 12, 31)
    assert terme_en_cours(D(2023, 1, 1), 12, 12, D(2025, 12, 31)) == (D(2025, 12, 31), 2)
    assert terme_en_cours(D(2023, 1, 1), 12, 12, D(2026, 1, 1)) == (D(2026, 12, 31), 3)
    assert terme_en_cours(D(2020, 1, 1), 12, 12, D(2026, 1, 1), 2) == (D(2022, 12, 31), 2)


def test_preavis_avance_au_vendredi():
    assert limite_preavis(D(2026, 5, 31), 3).weekday() <= 4 and limite_preavis(D(2026, 5, 31), 3) == D(2026, 2, 27)


def test_alerte_preavis_le_dernier_jour_puis_plus_rien():
    c = Contrat("X", "X", D(2025, 1, 1), 12, 3, 12)
    limite = limite_preavis(D(2025, 12, 31), 3)
    assert regles(c, [], limite)["Préavis"].priorite == 1
    assert "Préavis" not in regles(c, [], D(2025, 10, 1))


def test_avenant_seulement_apres_signature():
    c = Contrat("X", "X", D(2025, 1, 1), 24, 3, plafond=100, avenants=(Avenant(D(2025, 6, 1), plafond=200, fin=D(2027, 6, 30)),))
    assert (c.en_vigueur(D(2025, 5, 31)).plafond, c.en_vigueur(D(2025, 6, 1)).plafond) == (100, 200)
    assert situation(c, [], D(2025, 5, 1)).fin == D(2026, 12, 31) and situation(c, [], D(2025, 7, 1)).fin == D(2027, 6, 30)


def test_plafond_sous_traitance_et_activite_apres_la_fin():
    c = Contrat("X", "X", D(2025, 1, 1), 12, 3, plafond=100, part_sous_traitance_max=.2)
    r = regles(c, [Mois("X", D(2025, 2, 1), 1, 120, 60, 1)], D(2025, 3, 1))
    assert {"Plafond dépassé", "Sous-traitance"} <= set(r)
    assert "Activité sans contrat" in regles(c, [Mois("X", D(2026, 1, 1), 1, 10, 0, 1)], D(2026, 2, 1))


def test_donnees_invalides_refusees():
    with pytest.raises(ValueError):
        Contrat("X", "X", D(2025, 1, 1), 12, 12)
    b = Base()
    b.enregistrer(CONTRATS[0])
    with pytest.raises(sqlite3.IntegrityError):
        b.enregistrer(CONTRATS[0])


def test_journal_des_modifications():
    b = Base()
    b.enregistrer(CONTRATS[0])
    b.modifier_plafond("C-001", 7_000_000)
    b.modifier_plafond("C-001", 7_000_000)
    assert len(b.journal()) == 1 and b.lire()[0].plafond == 7_000_000


def test_activite_reproductible():
    assert activite() == activite()
