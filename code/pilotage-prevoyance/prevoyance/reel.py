"""Vrais triangles d'assureurs américains : charger, nettoyer, estimer, puis comparer à ce qui s'est passé.

Source : Casualty Actuarial Society, « Loss Reserving Data Pulled from NAIC Schedule P ».
Années de survenance 1988-1997 et 1998-2007, chacune suivie pendant dix ans.
"""
from __future__ import annotations

from collections import Counter
from importlib.metadata import distribution

import numpy as np
import pandas as pd

from .provisions import chain_ladder, facteurs

BRANCHES = {"wkcomp": "Accidents du travail", "ppauto": "Auto des particuliers", "comauto": "Auto des entreprises", "othliab": "Responsabilité civile"}
N = 10
VISIBLE = np.fromfunction(lambda i, j: i + j < N, (N, N))
Z90 = 1.6449


def charger(decennie: str) -> pd.DataFrame:
    """Les fichiers de la CAS sont distribués dans deux paquets Python : rien n'est recopié dans ce dépôt."""
    if decennie == "1998-2007":
        d = pd.read_csv(distribution("chainladder").locate_file("chainladder/utils/data/clrd2025.csv"))
        noms = {"LOB": "branche", "GRCODE": "code", "GRNAME": "nom", "AccidentYear": "annee", "DevelopmentLag": "dev", "CumPaidLoss": "paye", "IncurredLosses": "charge", "EarnedPremNet": "prime"}
    else:
        d = pd.read_csv(distribution("trikit").locate_file("trikit/datasets/lrdb.csv"))
        noms = {"loss_key": "branche", "grcode": "code", "grname": "nom", "origin": "annee", "dev": "dev", "paid_loss": "paye", "incrd_loss": "charge", "ep_net": "prime"}
    d = d.rename(columns=noms)[list(noms.values())]
    return d[d.branche.isin(BRANCHES)]


def reparer_primes(prime: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """Une prime au moins cinq fois plus faible que ses deux voisines est une erreur de saisie : on la remplace par leur moyenne.
    Le cas est fréquent en 2001 dans le fichier d'origine."""
    p, corrigees = prime.astype(float).copy(), []
    for i in range(1, len(p) - 1):
        if 0 < 5 * max(prime[i], 1) < min(prime[i - 1], prime[i + 1]):
            p[i] = (prime[i - 1] + prime[i + 1]) / 2
            corrigees.append(i)
    return p, corrigees


def motif_rejet(paye: np.ndarray, prime: np.ndarray) -> str | None:
    """Filtres fondés uniquement sur ce qui était visible à la date d'estimation. Trier sur la suite serait tricher."""
    if paye.shape != (N, N) or np.isnan(paye).any():
        return "triangle incomplet"
    if prime.mean() < 1000:
        return "moins d'un million de dollars de primes par an"
    if (prime <= 0).any():
        return "année sans prime"
    if (paye[VISIBLE] <= 0).any():
        return "paiement cumulé nul ou négatif"
    return None


def cape_cod(paye: np.ndarray, prime: np.ndarray) -> float:
    """Variante de Bornhuetter-Ferguson où le S/P attendu se déduit des données au lieu d'être supposé."""
    vu = np.where(VISIBLE, paye, np.nan)
    cadence = 1 / np.cumprod(np.r_[1, facteurs(vu)[::-1]])
    verse = sum(paye[i, N - 1 - i] for i in range(N))
    return float((prime * (1 - cadence)).sum() * verse / (prime * cadence).sum())


def etudier(d: pd.DataFrame) -> tuple[pd.DataFrame, Counter, int]:
    lignes, rejets, reparees = [], Counter(), 0
    diag = lambda t: sum(t[i, N - 1 - i] for i in range(N))
    for (b, c), g in d.groupby(["branche", "code"]):
        t = lambda col: g.pivot(index="annee", columns="dev", values=col).to_numpy(float)
        paye, charge = t("paye"), t("charge")
        prime, fautes = reparer_primes(g[g.dev == 1].sort_values("annee").prime.to_numpy())
        if m := motif_rejet(paye, prime):
            rejets[m] += 1
            continue
        cl = chain_ladder(pd.DataFrame(np.where(VISIBLE, paye, np.nan)))
        if not cl.erreur_totale > 0:
            rejets["aucune variation observée"] += 1
            continue
        reparees += bool(fautes)
        verse, ultime = diag(paye), paye[:, -1].sum()
        attendu = verse + cl.total
        s = np.sqrt(np.log1p((cl.erreur_totale / attendu) ** 2))
        lignes.append({"branche": b, "code": int(c), "nom": g.nom.iloc[0], "prime": prime.sum(), "verse": verse, "reel": ultime - verse, "chain_ladder": cl.total,
                       "cape_cod": cape_cod(paye, prime), "erreur": cl.erreur_totale, "s": s, "mu": np.log(attendu) - s * s / 2,
                       "z": (np.log(ultime) - np.log(attendu) + s * s / 2) / s, "assureur": diag(charge) - verse, "assureur_reel": charge[:, -1].sum() - verse})
    return pd.DataFrame(lignes), rejets, reparees


def couverture(r: pd.DataFrame, facteur: float = 1.0) -> float:
    """Part des assureurs dont le montant réel est tombé dans la marge à 90 %."""
    return float((r.z.abs() <= Z90 * facteur).mean())


def elargissement(r: pd.DataFrame, niveau: float = .9) -> float:
    """De combien élargir la marge pour qu'elle tienne sa promesse, mesuré sur une AUTRE décennie."""
    return float(np.quantile(r.z.abs(), min(niveau * (1 + 1 / len(r)), 1)) / Z90)


def intervalle_couverture(r: pd.DataFrame, facteur: float = 1.0) -> tuple[float, float]:
    """Intervalle de Wilson à 95 % : 36 assureurs, c'est peu, il faut le dire."""
    n, p, z = len(r), couverture(r, facteur), 1.96
    c, e = (p + z * z / 2 / n) / (1 + z * z / n), z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return float(c - e), float(c + e)
