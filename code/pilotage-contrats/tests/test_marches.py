import numpy as np
import pandas as pd
import pytest

from marches.base import echeances, preparer
from marches.seuil import bootstrap, exces, rapport


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    commun = dict(acheteur_nom="Ville", acheteur_departement_code="33", type="Travaux", codeCPV="45000000", objet="École", techniques=None, nature="Marché", montant_anomalie=None)
    l = []
    for k in range(6):  # six marchés avec avenant : la ville publie bien ses avenants
        for titulaire in ("A", "B"):  # deux titulaires, donc deux lignes identiques
            l.append(dict(commun, uid=f"m{k}", modification_id=0, acheteur_id="1", titulaire_id=titulaire, montant=100_000., dureeMois=24, dateNotification=pd.Timestamp("2023-01-31")))
        l.append(dict(commun, uid=f"m{k}", modification_id=1, acheteur_id="1", titulaire_id="A", montant=110_000., dureeMois=48, dateNotification=pd.Timestamp("2024-06-01")))
        l.append(dict(commun, uid=f"m{k}", modification_id=2, acheteur_id="1", titulaire_id="A", montant=114_000., dureeMois=49, dateNotification=pd.Timestamp("2025-06-01")))
    l.append(dict(commun, uid="muet", modification_id=0, acheteur_id="2", titulaire_id="A", montant=100_000., dureeMois=24, dateNotification=pd.Timestamp("2023-01-31")))
    l.append(dict(commun, uid="cadre", modification_id=0, acheteur_id="1", titulaire_id="A", montant=100_000., dureeMois=24, dateNotification=pd.Timestamp("2023-01-31"), nature="ACCORD-CADRE"))
    l.append(dict(commun, uid="faux", modification_id=0, acheteur_id="1", titulaire_id="A", montant=100_000., dureeMois=24, dateNotification=pd.Timestamp("2023-01-31"), montant_anomalie="aberrant"))
    f = tmp_path_factory.mktemp("d") / "decp.parquet"
    d = pd.DataFrame(l)
    d["dateNotification"] = d.dateNotification.dt.date
    d.to_parquet(f)
    return preparer(str(f))


def test_un_marche_compte_une_fois(base):
    assert base.execute("SELECT count(*), max(avenants) FROM marches").fetchone() == (9, 2)


def test_hausse_cumulee_depuis_le_montant_initial(base):
    assert base.execute("SELECT DISTINCT round(hausse, 6) FROM etude").fetchall() == [(14.0,)]


def test_champ_de_l_etude(base):
    assert base.execute("SELECT count(*) FROM etude").fetchone()[0] == 6  # ni acheteur muet, ni accord-cadre, ni montant aberrant


def test_fin_estimee_et_doublons_retires(base):
    f = echeances(base, "33", "2026-12-23")
    # six marchés publiés à l'identique n'en font qu'un
    assert len(f) == 1 and set(f.fin.astype(str).str[:10]) == {"2027-02-28"}


def test_pas_d_exces_sans_seuil_et_exces_retrouve():
    rng = np.random.default_rng(1)
    lisse = rng.exponential(9, 60_000)
    assert abs(exces(lisse, 15)["exces"]) < 120
    ajout = rng.uniform(14, 15, 800)
    assert exces(np.r_[lisse, ajout], 15)["exces"] == pytest.approx(800, rel=.15)
    assert rapport(np.r_[lisse, ajout], 15) > 1.2 and rapport(lisse, 15) == pytest.approx(1.05, abs=.12)


def test_bootstrap_contient_l_exces():
    rng = np.random.default_rng(2)
    h, a = np.r_[rng.exponential(9, 20_000), rng.uniform(14, 15, 400)], rng.integers(0, 500, 20_400)
    bas, haut = bootstrap(h, a, 15, 60)
    assert bas < exces(h, 15)["exces"] < haut


def test_quinze_pour_cent_pile_n_est_pas_avant_le_seuil(base):
    base.execute("UPDATE marches SET montant = 117000, montant_final = 117000 * 1.15 WHERE uid = 'm0'")
    assert base.execute("SELECT hausse FROM etude WHERE uid = 'm0'").fetchone()[0] == 15
