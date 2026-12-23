"""Entraîne les deux modèles de l'assistant (sujet, satisfaction) et les exporte pour le navigateur.

    python entrainer.py avis.csv controle.csv

    avis.csv : note, commentaire. controle.csv : original (avis réservés à la note, jamais appris).
"""
import json
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_selection import chi2
from sklearn.linear_model import LogisticRegression

from assistant.sujets import SUJETS, etiqueter
from assistant.texte import traits

TAILLE = 2200
POIDS = 12
DOUTE = 8


def amortir(x):
    """Ramène les messages à la même longueur, sauf les très courts : un seul mot connu ne rend pas sûr de soi."""
    n = np.sqrt(np.asarray(x.multiply(x).sum(axis=1)).ravel() + DOUTE ** 2)
    return x.multiply(1 / n[:, None]).tocsr()


def entrainer(avis: pd.DataFrame, exclus: set[str], phrases: dict[str, list[str]], taille: int = TAILLE) -> dict:
    avis = avis.drop_duplicates("commentaire").dropna(subset=["commentaire"])
    avis = avis[~avis.commentaire.isin(exclus)]
    negatifs = avis[avis.note <= 2].copy()
    negatifs["sujet"] = negatifs.commentaire.map(etiqueter)
    clairs = negatifs.dropna(subset=["sujet"])
    tranches = avis[avis.note != 3]
    # Un avis raconte, un message de chat demande. Quelques phrases courtes, écrites à la main, pèsent plus lourd.
    courtes = pd.DataFrame([(p, s) for s, l in phrases.items() for p in l], columns=["commentaire", "sujet"])
    appris, poids = pd.concat([clairs, courtes]), np.r_[np.ones(len(clairs)), np.full(len(courtes), POIDS)]

    # Un vocabulaire commun aux deux modèles : les mots utiles pour l'un ou pour l'autre.
    v = TfidfVectorizer(analyzer=traits, min_df=12, sublinear_tf=True).fit(avis.commentaire)
    des_phrases = {t for p in courtes.commentaire for t in traits(p)}
    a, b = chi2(v.transform(clairs.commentaire), clairs.sujet)[0], chi2(v.transform(tranches.commentaire), tranches.note > 3)[0]
    garde = np.union1d(np.argsort(-np.nan_to_num(a))[: int(taille * .7)], np.argsort(-np.nan_to_num(b))[: int(taille * .4)])
    noms = v.get_feature_names_out()
    vocab = sorted(set(noms[garde]) | (des_phrases & set(noms)))
    v = TfidfVectorizer(analyzer=traits, vocabulary=vocab, sublinear_tf=True, norm=None).fit(avis.commentaire)

    sujet = LogisticRegression(C=2, max_iter=2000, class_weight="balanced").fit(amortir(v.transform(appris.commentaire)), appris.sujet, sample_weight=poids)
    content = LogisticRegression(C=2, max_iter=2000, class_weight="balanced").fit(amortir(v.transform(tranches.commentaire)), tranches.note > 3)
    ordre = [list(sujet.classes_).index(s) for s in SUJETS]
    return {
        "sujets": SUJETS, "doute": DOUTE, "n_avis": len(avis), "n_negatifs": len(negatifs), "n_clairs": len(clairs),
        "biais": [round(float(x), 4) for x in sujet.intercept_[ordre]] + [round(float(content.intercept_[0]), 4)],
        "mots": {m: [round(float(v.idf_[i]), 2)] + [round(float(x), 2) for x in sujet.coef_[ordre, i]] + [round(float(content.coef_[0, i]), 2)] for i, m in enumerate(vocab)},
    }


if __name__ == "__main__":
    avis = pd.read_csv(sys.argv[1])
    controle = pd.read_csv(sys.argv[2])
    m = entrainer(avis, set(controle.original), json.load(open("phrases.json")))
    json.dump(m, open("modele.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(m["mots"]), "mots,", m["n_clairs"], "messages clairs sur", m["n_negatifs"])
