"""Usage : python lancer.py decp.parquet"""
import json
import sys
from pathlib import Path

import numpy as np

from marches.base import echeances, preparer
from marches.seuil import bootstrap, exces, rapport

PAS = .25
JOUR, DEPARTEMENT = "2026-12-23", "33"
DOMAINES = {"45": "Travaux", "71": "Architecture et ingénierie", "79": "Services aux entreprises", "50": "Entretien et réparation", "90": "Propreté et environnement", "72": "Informatique", "48": "Informatique", "30": "Informatique",
            "34": "Transport", "60": "Transport", "66": "Assurance et finance", "15": "Alimentation", "55": "Alimentation", "33": "Santé", "85": "Santé", "80": "Formation"}
cx = preparer(sys.argv[1])
lignes, total = cx.execute("SELECT (SELECT count(*) FROM decp), count(*) FROM marches").fetchone()
d = cx.execute("SELECT type, hausse, acheteur_id, montant, montant_final, avenants FROM etude").df()
print(f"{lignes:,} lignes, {total:,} marchés, {len(d):,} étudiés chez {d.acheteur_id.nunique():,} acheteurs")
types = {}
for t, seuil in [("Travaux", 15), ("Services", 10), ("Fournitures", 10)]:
    g = d[d.type == t]
    h = g.hausse.to_numpy(float)
    e = exces(h, seuil)
    ic = bootstrap(h, g.acheteur_id.to_numpy(), seuil)
    temoins = {str(s): round(rapport(h, s), 2) for s in range(5, 26)}
    g2 = g[g.hausse < 100]
    types[t] = {"seuil": seuil, "n": len(g), "augmentes": round(float((h > .5).mean()), 4), "sup5": round(float((h > 5).mean()), 4), "surcout": round(float(g2.montant_final.sum() / g2.montant.sum() - 1), 4),
                "juste_avant": int(((h >= seuil - PAS) & (h < seuil)).sum()), "juste_apres": int(((h >= seuil) & (h < seuil + PAS)).sum()),
                "exces": round(e["exces"]), "attendus": round(e["attendus"]), "observes": e["observes"], "ic": [round(v) for v in ic], "temoins": temoins, "x": e["x"].tolist(), "h": e["n"].tolist(), "lisse": e["lisse"].round(1).tolist()}
    print(t, {k: v for k, v in types[t].items() if k not in ("x", "h", "lisse")})
f = echeances(cx, DEPARTEMENT, JOUR)
f["domaine"] = f.domaine.map(DOMAINES).fillna("Autres")
print(len(f), "marchés à échéance", f.domaine.value_counts().to_dict(), f"{f.montant.sum()/1e6:,.0f} M€")
propre = lambda s, n: (lambda t: t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…")(" ".join(str(s).split()))
gros = f.sort_values("montant", ascending=False).groupby("domaine").head(90).sort_values(["fin", "montant"], ascending=[True, False])
Path("resultats.json").write_text(json.dumps({"lignes": lignes, "marches": total, "etudies": len(d), "acheteurs": int(d.acheteur_id.nunique()), "types": types, "jour": JOUR, "nb_echeances": len(f), "total_echeances": round(float(f.montant.sum())),
    "par_domaine": f.domaine.value_counts().to_dict(), "echeances": [[propre(r.acheteur, 60), propre(r.objet, 150), r.domaine, round(r.montant), str(r.fin)[:10], int(r.duree), int(r.accord_cadre)] for r in gros.itertuples()]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
