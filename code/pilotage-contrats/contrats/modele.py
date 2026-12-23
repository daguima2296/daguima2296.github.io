"""Objets du domaine, validés à la création : une donnée fausse ne doit pas entrer dans l'outil."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Avenant:
    signature: date
    plafond: float | None = None
    fin: date | None = None
    objet: str = ""


@dataclass(frozen=True)
class Contrat:
    reference: str
    client: str
    debut: date
    duree_mois: int
    preavis_mois: int = 3
    reconduction_mois: int = 0      # 0 : pas de reconduction tacite
    reconductions_max: int | None = None
    plafond: float | None = None    # chiffre d'affaires maximal prévu au contrat
    part_sous_traitance_max: float = 1.0
    remise_seuil: float | None = None
    remise_taux: float = 0.0
    revision_annuelle: bool = False
    avenants: tuple[Avenant, ...] = field(default_factory=tuple)

    def __post_init__(self):
        if self.duree_mois <= 0:
            raise ValueError(f"{self.reference} : durée invalide")
        if self.preavis_mois >= (self.reconduction_mois or self.duree_mois):
            raise ValueError(f"{self.reference} : le préavis dépasse la période")
        if not 0 <= self.part_sous_traitance_max <= 1 or not 0 <= self.remise_taux < 1:
            raise ValueError(f"{self.reference} : un taux doit être entre 0 et 1")
        if any(a.signature < self.debut for a in self.avenants):
            raise ValueError(f"{self.reference} : avenant signé avant le contrat")

    def en_vigueur(self, jour: date) -> Contrat:
        """Contrat tel qu'il s'applique ce jour-là, une fois les avenants signés pris en compte."""
        plafond = self.plafond
        for a in sorted(self.avenants, key=lambda a: a.signature):
            if a.signature <= jour and a.plafond is not None:
                plafond = a.plafond
        return self if plafond == self.plafond else Contrat(**{**self.__dict__, "plafond": plafond})

    def fin_avenant(self, jour: date) -> date | None:
        fins = [a.fin for a in sorted(self.avenants, key=lambda a: a.signature) if a.signature <= jour and a.fin]
        return fins[-1] if fins else None


@dataclass(frozen=True)
class Mois:
    """Activité facturée sur un contrat pendant un mois."""
    reference: str
    mois: date
    jours: float
    ca: float
    ca_sous_traite: float
    etp: float
