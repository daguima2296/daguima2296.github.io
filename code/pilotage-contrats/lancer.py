import json
from datetime import date
from pathlib import Path

from contrats.alertes import analyser, situation
from contrats.base import Base
from contrats.dates import ajouter_mois
from contrats.demo import CONTRATS, activite

base = Base()
for c in CONTRATS:
    base.enregistrer(c)
print(len(base.lire()), "contrats enregistrés")
act, vues = activite(), []
for k in range(12):
    jour = ajouter_mois(date(2026, 1, 15), k)
    alertes = analyser(CONTRATS, act, jour)
    lignes = []
    for c in CONTRATS:
        s = situation(c, act, jour)
        an = [m for m in s.activite if m.mois.year == jour.year]
        jours = sum(m.jours for m in an)
        lignes.append({"ref": c.reference, "client": c.client, "debut": c.debut.isoformat(), "fin": s.fin.isoformat(), "ca": sum(m.ca for m in an), "etp": an[-1].etp if an else 0, "jours": jours,
                       "sst": sum(m.ca_sous_traite for m in an), "consomme": round(s.ca / s.contrat.plafond, 3) if s.contrat.plafond else None})
    vues.append({"jour": jour.isoformat(), "contrats": lignes, "alertes": [{"p": a.priorite, "date": a.echeance.isoformat(), "ref": a.reference, "client": a.client, "regle": a.regle, "action": a.action} for a in alertes]})
    print(jour, len(alertes), "alertes :", ", ".join(sorted({f"{a.reference} {a.regle}" for a in alertes})))
Path("resultats.json").write_text(json.dumps(vues, ensure_ascii=False), encoding="utf-8")
