"""Lit le relevé quotidien du Trésor américain et contrôle ses comptes avant de l'utiliser."""
from pathlib import Path

import pandas as pd

ADRESSE = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance"
           "?fields=record_date,account_type,open_today_bal&filter=record_date:gte:2022-04-18&sort=record_date&format=csv&page[size]=10000")
LIGNES = {"Treasury General Account (TGA) Opening Balance": "ouverture", "Total TGA Deposits (Table II)": "entrees",
          "Total TGA Withdrawals (Table II) (-)": "sorties", "Treasury General Account (TGA) Closing Balance": "cloture"}


def lire(chemin: str | Path) -> pd.DataFrame:
    """Montants en milliards de dollars. Malgré son nom, la colonne open_today_bal porte la valeur de chaque ligne."""
    d = pd.read_csv(chemin, parse_dates=["record_date"])
    t = d.pivot(index="record_date", columns="account_type", values="open_today_bal").rename(columns=LIGNES)[list(LIGNES.values())].astype(float) / 1000
    t["net"] = t.entrees - t.sorties
    return t


def controler(t: pd.DataFrame, tolerance: float = .0035) -> dict:
    """Le solde de fin doit être égal au solde de départ plus les mouvements, et se retrouver le lendemain."""
    ecart = (t.ouverture + t.net - t.cloture).abs()
    reprise = (t.cloture.shift(1) - t.ouverture).abs().iloc[1:]
    return {"jours": len(t), "trous": int(t.isna().any(axis=1).sum()), "soldes_faux": int((ecart > tolerance).sum()), "reprises_fausses": int((reprise > tolerance).sum()), "pire_reprise": float(reprise.max())}
