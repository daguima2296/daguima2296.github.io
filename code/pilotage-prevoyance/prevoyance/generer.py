"""Portefeuille prévoyance fictif : contrats, primes, sinistres et paiements échelonnés dans le temps."""
import numpy as np
import pandas as pd

ANNEES = list(range(2016, 2026))
SECTEURS = {"Bureaux": (.030, 1.0), "Commerce": (.042, 1.0), "Transport": (.058, 1.15), "Bâtiment": (.071, 1.3)}
TAILLES = {"Moins de 20": (420, 9), "20 à 99": (170, 45), "100 et plus": (46, 210)}
CADENCE = np.array([.34, .27, .15, .09, .055, .035, .025, .017, .011, .007])


def generer(graine: int = 8) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(graine)
    contrats, paiements, sinistre = [], [], 0
    # La vitesse de paiement change un peu d'une année à l'autre, comme dans la réalité
    cadence = {a: CADENCE * np.exp(rng.normal(0, .13, 10)) for a in ANNEES}
    for s, (freq, gravite) in SECTEURS.items():
        for t, (nb, eff) in TAILLES.items():
            for a in ANNEES:
                n = int(nb * (1 + .025 * (a - 2016)))
                salaries = np.maximum(rng.poisson(eff, n), 1).sum()
                derive = 1 + .022 * (a - 2016) + .10 * (a >= 2022) * (s in ("Transport", "Bâtiment"))
                prime = salaries * {"Bureaux": 236, "Commerce": 318, "Transport": 455, "Bâtiment": 610}[s] * (1 + .012 * (a - 2016)) * {"Moins de 20": 1.06, "20 à 99": 1.0, "100 et plus": .9}[t]
                contrats.append((s, t, a, n, int(salaries), round(prime)))
                k = rng.poisson(salaries * freq * derive)
                cout = rng.gamma(1.4, 4300 * gravite * (1 + .02 * (a - 2016)) / 1.4, k)
                part = rng.dirichlet(cadence[a] / cadence[a].sum() * 14, k) if k else np.empty((0, 10))
                for dev in range(10):
                    if a + dev <= ANNEES[-1]:  # le futur n'est pas encore connu
                        m = cout * part[:, dev]
                        paiements.append(pd.DataFrame({"sinistre_id": np.arange(sinistre, sinistre + k), "secteur": s, "taille": t, "survenance": a, "developpement": dev, "montant": m.round(2)}))
                sinistre += k
    return pd.DataFrame(contrats, columns=["secteur", "taille", "annee", "contrats", "salaries", "prime"]), pd.concat(paiements, ignore_index=True)
