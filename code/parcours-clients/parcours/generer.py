"""Journal fictif d'événements marketing d'une banque : contacts, étapes de souscription, test A/B."""
import numpy as np
import pandas as pd

CANAUX = ["Publicité", "Recherche", "E-mail", "Agence", "Comparateur"]
COUTS = {"Publicité": 1.9, "Recherche": 1.2, "E-mail": 0.08, "Agence": 9.0, "Comparateur": 3.2}
ETAPES = ["visite", "simulation", "dossier", "signature"]
# Effet réel de chaque canal sur l'envie de souscrire : connu ici parce que les données sont fictives
EFFET = {"Publicité": .30, "Recherche": .22, "E-mail": .12, "Agence": .95, "Comparateur": .45}


def generer(n: int = 40_000, graine: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    depart = np.array([.42, .24, .10, .06, .18])
    suite = np.array([[.22, .36, .16, .06, .20], [.10, .38, .22, .12, .18], [.05, .34, .36, .17, .08], [.03, .25, .30, .36, .06], [.08, .30, .20, .14, .28]])
    segments = np.array(["Jeunes", "Familles", "Seniors"])
    lignes = []
    for c in range(n):
        seg, variante = segments[rng.choice(3, p=[.32, .45, .23])], "AB"[rng.integers(2)]
        t = pd.Timestamp("2025-01-01").value // 10**9 + int(rng.integers(0, 330 * 86400))
        canal, envie = rng.choice(5, p=depart), -3.35 + .25 * (seg == "Familles") - .1 * (seg == "Jeunes")
        for _ in range(1 + rng.poisson(1.7)):
            nom = CANAUX[canal]
            envie += EFFET[nom]
            lignes.append((c, t, "visite", nom, seg, variante))
            if rng.random() < 1 / (1 + np.exp(-(envie + 1.7))):
                t += int(rng.integers(60, 900))
                lignes.append((c, t, "simulation", nom, seg, variante))
                # La variante B simplifie le dossier. Elle aide surtout sur ce passage.
                if rng.random() < 1 / (1 + np.exp(-(envie + 2.25 + .22 * (variante == "B")))):
                    t += int(rng.integers(300, 86400 * 3))
                    lignes.append((c, t, "dossier", nom, seg, variante))
                    if rng.random() < .58:
                        lignes.append((c, t + int(rng.integers(3600, 86400 * 9)), "signature", nom, seg, variante))
                        break
            t += int(rng.exponential(86400 * 5)) + 3600
            canal = rng.choice(5, p=suite[canal])
    d = pd.DataFrame(lignes, columns=["client_id", "ts", "etape", "canal", "segment", "variante"])
    d["ts"] = pd.to_datetime(d.ts, unit="s")
    return d.sort_values(["client_id", "ts"], kind="stable").reset_index(drop=True)
