import json
from pathlib import Path

from tresorerie.evaluer import diebold_mariano, erreurs, intervalles_conformes, rejouer
from tresorerie.generer import generer
from tresorerie.modeles import MODELES

y = generer()
r = {n: rejouer(y, f, "2024-01-02") for n, f in MODELES.items()}
ref = r["Même jour du mois dernier"]
sortie = {"modeles": {}}
for n, x in r.items():
    i = intervalles_conformes(x)
    e = erreurs(x, ref) | {"couverture": round(float(i.dedans.mean()), 3), "marge": round(float(i.marge.dropna().iloc[-1]), 1)}
    if x is not ref:
        e["dm"] = round(diebold_mariano(ref, x), 2)
    print(f"{n:28s}", e)
    v = i[i.marge.notna()]
    sortie["modeles"][n] = {"erreurs": e, "origines": [{"dates": g.date.dt.strftime("%d/%m/%y").tolist(), "reel": g.reel.round(1).tolist(),
                            "prevu": g.prevu.round(1).tolist(), "marge": round(float(g.marge.iloc[0]), 1)} for _, g in v.groupby("origine")]}
Path("resultats.json").write_text(json.dumps(sortie, ensure_ascii=False), encoding="utf-8")
