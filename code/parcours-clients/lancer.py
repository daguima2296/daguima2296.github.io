import json
from pathlib import Path

import duckdb

from parcours.attribution import dernier_contact, markov, premier_contact, shapley
from parcours.generer import CANAUX, COUTS, ETAPES, generer
from parcours.test_ab import comparer, taille_necessaire

evenements = generer()
con = duckdb.connect()
con.register("evenements", evenements)
sql = lambda n: con.execute(Path("sql", n).read_text(encoding="utf-8")).df()

e = sql("01_entonnoir.sql")
total = e[ETAPES].sum()
print("Entonnoir :", total.to_dict())
assert total.is_monotonic_decreasing

ch = sql("02_chemins.sql")
chemins = [(tuple(c.split(" > ")), bool(s)) for c, s in zip(ch.chemin, ch.signe)]
visites = evenements[evenements.etape == "visite"].canal.value_counts()
methodes = {"Premier contact": premier_contact(chemins), "Dernier contact": dernier_contact(chemins), "Chaîne de Markov": markov(chemins, CANAUX), "Valeur de Shapley": shapley(chemins, CANAUX)}
for n, m in methodes.items():
    assert abs(sum(m.values()) - sum(s for _, s in chemins)) < 1e-6, n
    print(f"{n:18s}", {c: round(m.get(c, 0)) for c in CANAUX})

g = e.groupby("variante")[ETAPES].sum()
ab = {f: comparer(int(g.loc["A", b]), int(g.loc["A", a]), int(g.loc["B", b]), int(g.loc["B", a]))
      for f, a, b in [("Simulation vers dossier", "simulation", "dossier"), ("Visite vers signature", "visite", "signature")]}
for n, r in ab.items():
    print(n, {k: round(v, 4) for k, v in r.items()})
base = ab["Visite vers signature"]["a"]
print("Clients par variante pour voir +0,5 point :", taille_necessaire(base, .005))
print(sql("03_sessions_cohortes.sql").head(4).to_string(index=False))

Path("resultats.json").write_text(json.dumps({
    "canaux": CANAUX, "couts": COUTS, "visites": {c: int(visites[c]) for c in CANAUX},
    "attribution": {n: {c: round(float(m.get(c, 0)), 1) for c in CANAUX} for n, m in methodes.items()},
    "entonnoir": [{"segment": r.segment, "variante": r.variante, **{k: int(r[k]) for k in ETAPES}} for _, r in e.iterrows()], "ab": ab}, ensure_ascii=False), encoding="utf-8")
