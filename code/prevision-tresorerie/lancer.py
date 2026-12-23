"""Usage : python lancer.py releve.csv (adresse de téléchargement dans tresorerie/lire.py)"""
import json
import sys
from pathlib import Path

import numpy as np

from tresorerie.calendrier import descripteurs
from tresorerie.evaluer import diebold_mariano, erreurs, intervalles_conformes, rejouer
from tresorerie.lire import controler, lire
from tresorerie.modeles import MODELES

t = lire(sys.argv[1])
c = controler(t)
assert c["trous"] == c["soldes_faux"] == c["reprises_fausses"] == 0, c
print("Contrôle comptable :", c)
y = t.net
r = {n: rejouer(y, f, "2024-01-02") for n, f in MODELES.items()}
ref = r["Moyenne"]
sortie = {"debut": str(y.index[0])[:10], "fin": str(y.index[-1])[:10], "jours": len(y), "modeles": {}}
for n, x in r.items():
    i = intervalles_conformes(x)
    e = erreurs(x, ref) | {"couverture": round(float(i.dedans.mean()), 3)}
    # Solde au bout de 21 jours : les erreurs s'additionnent ou se compensent
    fin = (x.reel - x.prevu).groupby(x.origine).sum().abs()
    e["solde"] = round(float(fin.mean()), 1)
    if x is not ref:
        e["dm"] = round(diebold_mariano(ref, x), 2)
    print(f"{n:28s}", e)
    v = i[i.marge.notna()]
    sortie["modeles"][n] = {"erreurs": e, "origines": [{"dates": g.date.dt.strftime("%d/%m/%y").tolist(), "reel": g.reel.round(1).tolist(), "prevu": g.prevu.round(1).tolist(),
                            "marge": round(float(g.marge.iloc[0]), 1), "depart": round(float(t.ouverture.loc[g.date.iloc[0]]), 1)} for _, g in v.groupby("origine")]}
x = descripteurs(y.index)
LIBELLES = {"acompte_impot": "Acomptes d'impôt trimestriels", "obligations_15": "Emprunts d'État, le 15", "obligations_fin": "Emprunts d'État, fin de mois",
            "retraites_mercredi": "Retraites, 2e au 4e mercredi", "retraites_3": "Retraites, le 3", "prestations_1er": "Pensions et aides, le 1er"}
sortie["echeances"] = [[l, round(float(y[x[k] == 1].mean()), 1), int(x[k].sum())] for k, l in LIBELLES.items()]
print(sortie["echeances"])
Path("resultats.json").write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
