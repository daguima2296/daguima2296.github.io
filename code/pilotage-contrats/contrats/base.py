"""Stockage SQLite, avec contraintes en base et journal de toutes les modifications."""
import sqlite3
from datetime import date

from .modele import Contrat

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS client (id INTEGER PRIMARY KEY, nom TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS contrat (
  reference TEXT PRIMARY KEY, client_id INTEGER NOT NULL REFERENCES client(id), debut TEXT NOT NULL,
  duree_mois INTEGER NOT NULL CHECK (duree_mois > 0), preavis_mois INTEGER NOT NULL CHECK (preavis_mois >= 0),
  reconduction_mois INTEGER NOT NULL DEFAULT 0, plafond REAL CHECK (plafond > 0));
CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY, quand TEXT DEFAULT CURRENT_TIMESTAMP, reference TEXT, champ TEXT, avant TEXT, apres TEXT);
CREATE TRIGGER IF NOT EXISTS suivi_plafond AFTER UPDATE OF plafond ON contrat WHEN OLD.plafond IS NOT NEW.plafond
BEGIN INSERT INTO journal (reference, champ, avant, apres) VALUES (OLD.reference, 'plafond', OLD.plafond, NEW.plafond); END;
"""


class Base:
    def __init__(self, chemin: str = ":memory:"):
        self.cx = sqlite3.connect(chemin)
        self.cx.executescript(SCHEMA)

    def enregistrer(self, c: Contrat) -> None:
        with self.cx:  # tout ou rien
            self.cx.execute("INSERT OR IGNORE INTO client (nom) VALUES (?)", (c.client,))
            self.cx.execute("INSERT INTO contrat SELECT ?, id, ?, ?, ?, ?, ? FROM client WHERE nom = ?",
                            (c.reference, c.debut.isoformat(), c.duree_mois, c.preavis_mois, c.reconduction_mois, c.plafond, c.client))

    def modifier_plafond(self, reference: str, montant: float) -> None:
        with self.cx:
            if self.cx.execute("UPDATE contrat SET plafond = ? WHERE reference = ?", (montant, reference)).rowcount == 0:
                raise KeyError(reference)

    def lire(self) -> list[Contrat]:
        q = "SELECT reference, nom, debut, duree_mois, preavis_mois, reconduction_mois, plafond FROM contrat JOIN client ON client.id = client_id ORDER BY reference"
        return [Contrat(r, n, date.fromisoformat(d), *reste[:3], plafond=reste[3]) for r, n, d, *reste in self.cx.execute(q)]

    def journal(self) -> list[tuple]:
        return self.cx.execute("SELECT reference, champ, avant, apres FROM journal ORDER BY id").fetchall()
