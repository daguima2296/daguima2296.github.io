"""Prépare la base DuckDB à partir du fichier public (Licence Ouverte 2.0)."""
from pathlib import Path

import duckdb

SQL = Path(__file__).parent.parent / "sql"
SOURCE = "https://www.data.gouv.fr/datasets/608c055b35eb4e6ee20eb325"


def preparer(source: str) -> duckdb.DuckDBPyConnection:
    cx = duckdb.connect()
    cx.execute(f"CREATE VIEW decp AS SELECT * FROM read_parquet('{source}')")
    for f in ("01_nettoyage.sql", "02_avenants.sql"):
        cx.execute((SQL / f).read_text(encoding="utf-8"))
    return cx


def echeances(cx, departement: str, jour: str):
    return cx.execute((SQL / "03_echeances.sql").read_text(encoding="utf-8"), {"departement": departement, "jour": jour}).df()
