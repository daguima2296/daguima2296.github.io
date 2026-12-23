"""Moteur de règles : chaque règle est une fonction courte, testable seule, qui dit quoi faire."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import date

from .dates import ajouter_mois, limite_preavis, terme_en_cours
from .modele import Contrat, Mois


@dataclass(frozen=True, order=True)
class Alerte:
    priorite: int  # 1 : agir cette semaine, 2 : à préparer, 3 : à surveiller
    echeance: date
    reference: str
    client: str
    regle: str
    action: str


@dataclass
class Situation:
    contrat: Contrat
    jour: date
    fin: date
    activite: list[Mois]

    @property
    def ca(self) -> float:
        return sum(m.ca for m in self.activite)

    def rythme(self, n: int = 3) -> float:
        dernier = sorted(self.activite, key=lambda m: m.mois)[-n:]
        return sum(m.ca for m in dernier) / len(dernier) if dernier else 0.0


Regle = Callable[[Situation], Iterator[Alerte]]
REGLES: list[Regle] = []


def regle(f: Regle) -> Regle:
    REGLES.append(f)
    return f


def _alerte(s: Situation, p: int, d: date, nom: str, action: str) -> Alerte:
    return Alerte(p, d, s.contrat.reference, s.contrat.client, nom, action)


@regle
def preavis(s: Situation):
    c = s.contrat
    if not c.reconduction_mois or c.fin_avenant(s.jour):
        return
    limite = limite_preavis(s.fin, c.preavis_mois)
    reste = (limite - s.jour).days
    if 0 <= reste <= 90:
        yield _alerte(s, 1 if reste <= 15 else 2, limite, "Préavis", "Décider : dénoncer, renégocier ou laisser reconduire")


@regle
def fin_sans_suite(s: Situation):
    if s.contrat.reconduction_mois and not s.contrat.fin_avenant(s.jour):
        return
    reste = (s.fin - s.jour).days
    if 0 <= reste <= 120:
        yield _alerte(s, 1 if reste <= 30 else 2, s.fin, "Fin de contrat", "Préparer le renouvellement : aucune reconduction automatique")
    elif reste < 0 and any(m.mois > s.fin for m in s.activite):
        yield _alerte(s, 1, s.fin, "Activité sans contrat", "Régulariser : des jours sont facturés après la fin")


@regle
def plafond(s: Situation):
    if not s.contrat.plafond:
        return
    part, rythme = s.ca / s.contrat.plafond, s.rythme()
    if part >= 1:
        yield _alerte(s, 1, s.jour, "Plafond dépassé", f"Signer un avenant : {part * 100:.0f} % du plafond consommé")
    elif rythme:
        mois = int((s.contrat.plafond - s.ca) / rythme)
        atteint = ajouter_mois(s.jour, mois)
        if atteint < s.fin and mois <= 4:
            yield _alerte(s, 1 if mois <= 1 else 2, atteint, "Plafond bientôt atteint", f"Prévoir un avenant : {part * 100:.0f} % consommé, épuisé dans {mois} mois à ce rythme")


@regle
def sous_traitance(s: Situation):
    if s.ca and (part := sum(m.ca_sous_traite for m in s.activite) / s.ca) > s.contrat.part_sous_traitance_max:
        yield _alerte(s, 1, s.jour, "Sous-traitance", f"Réduire : {part * 100:.0f} % pour {s.contrat.part_sous_traitance_max * 100:.0f} % autorisés")


@regle
def remise(s: Situation):
    c = s.contrat
    if not c.remise_seuil:
        return
    annee = [m for m in s.activite if m.mois.year == s.jour.year]
    ca, rythme = sum(m.ca for m in annee), s.rythme()
    projete = ca + rythme * (12 - s.jour.month)
    if ca < c.remise_seuil <= projete:
        yield _alerte(s, 3, date(s.jour.year, 12, 31), "Remise de fin d'année", f"Provisionner {projete * c.remise_taux:,.0f} € : le seuil sera franchi".replace(",", " "))


@regle
def revision(s: Situation):
    if s.contrat.revision_annuelle:
        n = (s.jour.year - s.contrat.debut.year) * 12 + s.jour.month - s.contrat.debut.month
        prochaine = ajouter_mois(s.contrat.debut, (n // 12 + (n % 12 > 0 or s.jour.day > s.contrat.debut.day)) * 12)
        if prochaine > s.contrat.debut and 0 <= (prochaine - s.jour).days <= 60:
            yield _alerte(s, 2, prochaine, "Révision des prix", "Envoyer la demande de révision avant la date anniversaire")


def situation(c: Contrat, activite: list[Mois], jour: date) -> Situation:
    fin = c.fin_avenant(jour) or terme_en_cours(c.debut, c.duree_mois, c.reconduction_mois, jour, c.reconductions_max)[0]
    return Situation(c.en_vigueur(jour), jour, fin, [m for m in activite if m.reference == c.reference and m.mois <= jour])


def analyser(contrats: list[Contrat], activite: list[Mois], jour: date) -> list[Alerte]:
    par_ref = defaultdict(list)
    for m in activite:
        par_ref[m.reference].append(m)
    return sorted(a for c in contrats if c.debut <= jour for r in REGLES for a in r(situation(c, par_ref[c.reference], jour)))
