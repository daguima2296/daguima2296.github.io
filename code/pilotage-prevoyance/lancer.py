import json
from pathlib import Path

import numpy as np

from prevoyance.generer import ANNEES, generer
from prevoyance.provisions import bootstrap, bornhuetter_ferguson, chain_ladder, triangle
from prevoyance.rentabilite import credibilite, hausse_necessaire, sp_par_segment

contrats, paiements = generer()
t = triangle(paiements)
cl = chain_ladder(t)
primes = contrats.groupby("annee").prime.sum().loc[ANNEES].to_numpy(float)
sp = cl.complet[:, -1] / primes
bf = bornhuetter_ferguson(t, primes, float(sp[-5:-1].mean()))
boot = bootstrap(t)
print(f"{paiements.sinistre_id.nunique():,} sinistres | facteurs {cl.facteurs.round(3)}")
print(f"Provision Chain Ladder {cl.total/1e6:.1f} M€, erreur de Mack {cl.erreur_totale/1e6:.2f} M€ ({cl.erreur_totale/cl.total:.1%}) | Bornhuetter-Ferguson {bf.sum()/1e6:.1f} M€")
print(f"Bootstrap : moyenne {boot.mean()/1e6:.1f}, écart-type {boot.std()/1e6:.2f}, 99,5 % {np.percentile(boot, 99.5)/1e6:.1f} M€")
seg = sp_par_segment(contrats, paiements, [2023, 2024, 2025])
nb = paiements[paiements.survenance >= 2023].groupby(["secteur", "taille"]).sinistre_id.nunique()
seg["sinistres"] = [int(nb[(a, b)]) for a, b in zip(seg.secteur, seg.taille)]
seg["sp_credible"] = credibilite(seg, seg.sinistres)
seg["hausse"] = [hausse_necessaire(s, .80) for s in seg.sp_credible]
print(seg.round(3).to_string(index=False))
q = np.percentile(boot, np.arange(0, 100.5, .5))
h, b = np.histogram(boot, 40)
Path("resultats.json").write_text(json.dumps({
    "annees": ANNEES, "triangle": [[None if np.isnan(v) else round(v / 1e6, 3) for v in l] for l in t.to_numpy()], "complet": (cl.complet / 1e6).round(3).tolist(),
    "facteurs": cl.facteurs.round(4).tolist(), "provisions": (cl.provisions / 1e6).round(2).tolist(), "erreurs": (cl.erreurs / 1e6).round(2).tolist(),
    "total": round(cl.total / 1e6, 2), "mack": round(cl.erreur_totale / 1e6, 2), "bf": round(float(bf.sum()) / 1e6, 2), "quantiles": (q / 1e6).round(2).tolist(),
    "histo": {"n": h.tolist(), "bornes": (b / 1e6).round(2).tolist()}, "sp_annees": sp.round(3).tolist(),
    "segments": seg.round(4).to_dict("records")}, ensure_ascii=False), encoding="utf-8")
