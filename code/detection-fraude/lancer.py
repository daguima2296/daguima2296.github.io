"""Chaîne complète : données, variables, modèles, évaluation, export pour le site."""
import json
from pathlib import Path

import numpy as np

from fraude.expliquer import raisons
from fraude.generer import generer
from fraude.modeles import brier, decouper, entrainer, gain_net, intervalle, mesurer
from fraude.variables import calculer

x = calculer(generer())
appr, regl, test = decouper(x)
print(f"{len(x):,} arrêts, {x.fraude.mean():.1%} de fraude | apprentissage {len(appr):,}, réglage {len(regl):,}, test {len(test):,}")
m = entrainer(appr, regl)
print("Réglage (PR-AUC, feuilles, pas) :", m["_reglage"])

y, montant, k = test.fraude.to_numpy(), test.montant.to_numpy(), 300
scores = {n: f(test) for n, f in m.items() if not n.startswith("_")}
bilan = {}
for nom, s in scores.items():
    r = mesurer(y, s, k)
    r["gain"], r["ic"] = gain_net(y, montant, s, k), intervalle(y, s, k)
    bilan[nom] = r
    print(f"{nom:24s} PR-AUC {r['pr_auc']:.3f}  précision@{k} {r['precision_k']:.1%} [{r['ic'][0]:.0%} ; {r['ic'][1]:.0%}]"
          f"  rappel {r['rappel_k']:.1%}  gain {r['gain']:,.0f} €")
p = scores["Gradient boosting"]
print(f"Score de Brier {brier(y, p):.4f} | fraude prévue {p.mean():.2%}, observée {y.mean():.2%}")

pas = list(range(0, 1501, 25))
courbes = {}
for nom, s in scores.items():
    o = np.argsort(-s, kind="stable")
    cf, cm = np.r_[0, np.cumsum(y[o])], np.r_[0, np.cumsum(y[o] * montant[o])]
    courbes[nom] = {"fraudes": [int(cf[i]) for i in pas], "montant": [round(float(cm[i])) for i in pas]}
haut = test.iloc[np.argsort(-p, kind="stable")[:12]]
cas = [{"p": round(float(v), 2), "montant": round(float(a)), "raisons": q, "fraude": int(f)} for v, a, q, f in
       zip(np.sort(p)[::-1], haut.montant, raisons(m["_boosting"], haut, appr), haut.fraude)]
sortie = {"n": len(test), "fraudes": int(y.sum()), "montant_moyen": round(float(montant[y == 1].mean())), "pas": pas, "courbes": courbes, "cas": cas,
          "bilan": {n: {c: (round(v, 4) if not isinstance(v, tuple) else [round(float(z), 3) for z in v]) for c, v in r.items()} for n, r in bilan.items()}}
Path("resultats.json").write_text(json.dumps(sortie, ensure_ascii=False), encoding="utf-8")
