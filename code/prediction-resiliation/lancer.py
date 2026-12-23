import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

from resiliation.decision import calibration, cible_trois_mois, courbe_ciblage, valeur_attendue
from resiliation.generer import generer
from resiliation.survie import coefficients, kaplan_meier, modele_risque

x = generer()
x["cible"] = cible_trois_mois(x)
print(f"{x.client_id.nunique():,} clients, {len(x):,} mois-clients, {x.resilie.mean():.2%} de départs par mois")

# 1. Survie observée
km = kaplan_meier(x.anciennete.to_numpy(), x.resilie.to_numpy())
km_contrats = {str(n): kaplan_meier(g.anciennete.to_numpy(), g.resilie.to_numpy()).survie.round(4).tolist() for n, g in x.groupby(x.nb_contrats.clip(upper=3))}
print("Encore clients après 12, 24, 48 mois :", km.survie[[12, 24, 48]].round(3).tolist())

# 2. Apprentissage sur le passé. On laisse trois mois de vide : la cible d'un mois regarde les trois suivants.
appr, test = x[x.mois < 33], x[(x.mois >= 36) & x.cible.notna()]
risque = modele_risque().fit(appr, appr.resilie)
p1 = risque.predict_proba(test)[:, 1]
p_survie = 1 - (1 - p1) ** 3
VAR = ["anciennete", "age", "nb_contrats", "souscrit_web", "prime", "hausse_prime", "mois_depuis_echeance", "reclamations_6m", "sinistre_12m", "mois_sans_contact"]
boost = HistGradientBoostingClassifier(max_leaf_nodes=15, learning_rate=0.05, max_iter=200, min_samples_leaf=200, random_state=0)
p_boost = boost.fit(appr[VAR], appr.cible).predict_proba(test[VAR])[:, 1]
y = test.cible.to_numpy()
regle = test.reclamations_6m + (test.hausse_prime > .08) * (test.mois_depuis_echeance <= 3)
bilan = {}
for nom, s in {"Règle simple": regle.to_numpy(float), "Gradient boosting": p_boost, "Modèle de survie": p_survie}.items():
    bilan[nom] = {"auc": round(roc_auc_score(y, s), 4), "pr_auc": round(average_precision_score(y, s), 4), "ciblage": courbe_ciblage(y, s)}
    print(f"{nom:20s} AUC {bilan[nom]['auc']:.3f}  PR-AUC {bilan[nom]['pr_auc']:.3f}  départs dans les 20 % les plus à risque : {bilan[nom]['ciblage'][4]:.1%}")
print(f"Départs à trois mois : {y.mean():.2%} observés, {p_survie.mean():.2%} prévus")

# 3. Décision, sur un mois de test
mois = test[test.mois == 40]
v = valeur_attendue(1 - (1 - risque.predict_proba(mois)[:, 1]) ** 3, mois.prime.to_numpy())
print(f"Un mois type : {len(mois):,} clients, {(v > 0).sum()} appels rentables, gain espéré {v[v > 0].sum():,.0f} € ; tous appelés : {v.sum():,.0f} €")

c = coefficients(risque)
print("Coefficients :", {k: round(b, 3) for k, b in c.items()})
exemples = test.sample(5, random_state=1)
Path("resultats.json").write_text(json.dumps({
    "km": km[["survie", "bas", "haut"]].round(4).to_dict("list"), "km_contrats": km_contrats, "bilan": bilan, "coef": c,
    "calibration": calibration(y, p_survie), "taux": round(float(y.mean()), 4), "appels": {"clients": len(mois), "rentables": int((v > 0).sum()), "gain": round(float(v[v > 0].sum())), "tous": round(float(v.sum()))},
    "controle": [{**{k: float(l[k]) for k in VAR}, "p": float(q)} for (_, l), q in zip(exemples.iterrows(), risque.predict_proba(exemples)[:, 1])],
}, ensure_ascii=False), encoding="utf-8")
