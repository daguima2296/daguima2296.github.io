"""Test A/B : écart, incertitude et taille d'échantillon."""
from math import sqrt

from scipy.stats import norm


def comparer(sa: int, na: int, sb: int, nb: int, confiance: float = .95) -> dict:
    pa, pb, p = sa / na, sb / nb, (sa + sb) / (na + nb)
    z = (pb - pa) / sqrt(p * (1 - p) * (1 / na + 1 / nb))
    e = norm.ppf(.5 + confiance / 2) * sqrt(pa * (1 - pa) / na + pb * (1 - pb) / nb)
    return {"a": pa, "b": pb, "ecart": pb - pa, "bas": pb - pa - e, "haut": pb - pa + e, "p_valeur": 2 * norm.sf(abs(z))}


def taille_necessaire(p: float, ecart: float, alpha: float = .05, puissance: float = .8) -> int:
    """Clients par variante pour détecter un écart donné."""
    q = p + ecart
    k = (norm.ppf(1 - alpha / 2) + norm.ppf(puissance)) ** 2
    return int(k * (p * (1 - p) + q * (1 - q)) / ecart ** 2) + 1
