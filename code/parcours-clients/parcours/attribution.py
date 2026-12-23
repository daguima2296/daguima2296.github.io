"""À quel canal doit-on une signature ? Quatre réponses, de la plus naïve à la plus juste."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from math import factorial

import numpy as np


def dernier_contact(chemins):
    return dict(Counter(c[-1] for c, s in chemins if s))


def premier_contact(chemins):
    return dict(Counter(c[0] for c, s in chemins if s))


def matrice_transition(chemins, canaux):
    etats = ["DEBUT", *canaux, "SIGNE", "PERDU"]
    pos, m = {e: i for i, e in enumerate(etats)}, np.zeros((len(etats),) * 2)
    for c, s in chemins:
        suite = ["DEBUT", *c, "SIGNE" if s else "PERDU"]
        for a, b in zip(suite, suite[1:]):
            m[pos[a], pos[b]] += 1
    m[pos["SIGNE"], pos["SIGNE"]] = m[pos["PERDU"], pos["PERDU"]] = 1
    return m / np.maximum(m.sum(1, keepdims=True), 1), pos


def proba_signature(m, pos, retire=None) -> float:
    """Chaîne de Markov absorbante : on résout (I - Q) x = R au lieu de simuler des parcours."""
    m = m.copy()
    if retire:
        i = pos[retire]
        m[:, pos["PERDU"]] += m[:, i]
        m[:, i] = 0
        m[i] = 0
        m[i, pos["PERDU"]] = 1
    t = [i for e, i in pos.items() if e not in ("SIGNE", "PERDU")]
    return float(np.linalg.solve(np.eye(len(t)) - m[np.ix_(t, t)], m[t, pos["SIGNE"]])[0])


def markov(chemins, canaux):
    m, pos = matrice_transition(chemins, canaux)
    base = proba_signature(m, pos)
    effet = {c: 1 - proba_signature(m, pos, c) / base for c in canaux}
    total, signes = sum(effet.values()), sum(s for _, s in chemins)
    return {c: signes * e / total for c, e in effet.items()}


def shapley(chemins, canaux):
    """Partage équitable : contribution moyenne d'un canal à toutes les combinaisons des autres."""
    vus, signes = defaultdict(int), defaultdict(int)
    for c, s in chemins:
        vus[frozenset(c)] += 1
        signes[frozenset(c)] += s
    taux = {k: signes[k] / vus[k] for k in vus}

    def valeur(coalition):  # signatures obtenues si seuls ces canaux existaient
        return sum(taux[k] * vus[k] for k in vus if k <= coalition)
    n, credit = len(canaux), {}
    for c in canaux:
        autres = [a for a in canaux if a != c]
        credit[c] = sum(factorial(r) * factorial(n - r - 1) / factorial(n) * (valeur(frozenset(g) | {c}) - valeur(frozenset(g)))
                        for r in range(n) for g in combinations(autres, r))
    return credit
