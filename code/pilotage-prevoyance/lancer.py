import json
from pathlib import Path

import numpy as np

from prevoyance.reel import BRANCHES, N, VISIBLE, Z90, charger, couverture, elargissement, etudier, intervalle_couverture, reparer_primes

avant, _, _ = etudier(charger("1988-1997"))
brut = charger("1998-2007")
r, rejets, reparees = etudier(brut)
k = elargissement(avant)
print(f"1988-1997 : {len(avant)} portefeuilles, couverture {couverture(avant):.0%}, élargissement x{k:.2f}")
print(f"1998-2007 : {len(r)} portefeuilles gardés, {sum(rejets.values())} écartés {dict(rejets)}, {reparees} avec une prime réparée")
print(f"Marge à 90 % : {couverture(r):.0%} {intervalle_couverture(r)} -> {couverture(r, k):.0%} {intervalle_couverture(r, k)} une fois élargie")
bilan = {}
for b, g in [("tous", r), *r.groupby("branche")]:
    e = lambda c, v="reel": float(g[c].sum() / g[v].sum() - 1)
    a = lambda c: float(((g[c] - g.reel).abs() / g.reel.abs()).median())
    bilan[b] = {"n": len(g), "couv": round(couverture(g), 3), "couv_large": round(couverture(g, k), 3), "ic": [round(v, 3) for v in intervalle_couverture(g)], "cl": round(e("chain_ladder"), 3), "cc": round(e("cape_cod"), 3),
                "assureur": round(e("assureur", "assureur_reel"), 3), "med_cl": round(a("chain_ladder"), 3), "med_cc": round(a("cape_cod"), 3), "hist": np.histogram(np.clip(g.z, -5.99, 5.99), np.arange(-6, 6.5, 1))[0].tolist()}
    print(b, bilan[b])

# Pour le site : les vingt plus gros portefeuilles de chaque branche
gros = r.sort_values("prime", ascending=False).groupby("branche").head(20)
assureurs = []
for l in gros.itertuples():
    g = brut[(brut.branche == l.branche) & (brut.code == l.code)]
    p = g.pivot(index="annee", columns="dev", values="paye").to_numpy(float) / 1000
    prime, _ = reparer_primes(g[g.dev == 1].sort_values("annee").prime.to_numpy())
    f = [p[:N - j - 1, j + 1].sum() / p[:N - j - 1, j].sum() for j in range(N - 1)]
    est = np.where(VISIBLE, p, 0.0)
    for i in range(1, N):
        for j in range(N - i, N):
            est[i, j] = est[i, j - 1] * f[j - 1]
    borne = lambda q, x: round(float(np.exp(l.mu + q * Z90 * l.s * x) - l.verse) / 1000, 2)
    arr = lambda t: [[float(f"{v:.4g}") for v in ligne] for ligne in t]
    assureurs.append({"b": l.branche, "nom": l.nom, "reel": round(l.reel / 1000, 2), "cl": round(l.chain_ladder / 1000, 2), "cc": round(l.cape_cod / 1000, 2), "m": [borne(-1, 1), borne(1, 1)], "l": [borne(-1, k), borne(1, k)], "vrai": arr(p), "est": arr(est)})
Path("resultats.json").write_text(json.dumps({"branches": BRANCHES, "k": round(k, 2), "n_avant": len(avant), "couv_avant": round(couverture(avant), 3), "rejets": dict(rejets), "reparees": reparees, "bilan": bilan, "assureurs": assureurs}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
