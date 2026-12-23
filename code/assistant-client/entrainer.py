"""Entraîne la compréhension de l'assistant et l'exporte pour le navigateur.

    python -m spacy download fr_core_news_lg
    python entrainer.py avis.csv controle.csv

avis.csv : note, commentaire. controle.csv : original (avis réservés à la note, jamais appris).
"""
import json
import sys

import numpy as np
import pandas as pd

from assistant.lecteur import Lecteur, Vecteurs, mots
from assistant.sujets import SUJETS, etiqueter

POIDS_AVIS, POIDS_PHRASES, POIDS_VARIES = .15, 4, .6  # un avis raconte, un message de chat demande : les phrases de chat comptent plus


def charger_spacy():
    import spacy
    v = spacy.load("fr_core_news_lg", exclude=["parser", "ner", "tagger", "morphologizer", "lemmatizer", "attribute_ruler"]).vocab
    cles = [(v.strings[k], r) for k, r in v.vectors.key2row.items()]
    return [m for m, _ in cles], v.vectors.data[[r for _, r in cles]]


def varier(phrases: dict, gabarits: dict, n: int = 2500, graine: int = 0) -> list[tuple[str, str]]:
    """Des phrases combinées : le même problème avec d'autres objets, ou précédé d'une humeur.

    Sans cela, le modèle croit que « casque » annonce une panne. L'objet ne doit rien dire du sujet.
    """
    alea, sortie = np.random.default_rng(graine), []
    modeles = [(m, s) for s, l in gabarits["modeles"].items() for m in l]
    problemes = [(p, s) for s, l in phrases.items() if s in SUJETS for p in l]
    for _ in range(n):
        if alea.random() < .6:
            m, s = modeles[alea.integers(len(modeles))]
            t = m.replace("{o}", str(alea.choice(gabarits["objets"])))
        else:
            t, s = problemes[alea.integers(len(problemes))]
        if s in SUJETS and alea.random() < .35:
            t = str(alea.choice(gabarits["humeurs"])) + ", " + t
        sortie.append((t, s))
    return sorted(set(sortie))


def donnees(avis: pd.DataFrame, phrases: dict[str, list[str]], gabarits: dict):
    """Les avis négatifs au sujet évident, de courts avis satisfaits, et les phrases de chat écrites à la main."""
    neg = avis[avis.note <= 2].copy()
    neg["sujet"] = neg.commentaire.map(etiqueter)
    clairs = neg.dropna(subset=["sujet"])
    contents = avis[(avis.note == 5) & (avis.commentaire.str.split().str.len() < 25)].sample(1500, random_state=0)
    chat = [(p, s) for s, l in phrases.items() for p in l]
    varies = varier(phrases, gabarits)
    textes = [*clairs.commentaire, *contents.commentaire, *(p for p, _ in chat), *(p for p, _ in varies)]
    cibles = [*clairs.sujet, *["satisfait"] * len(contents), *(s for _, s in chat), *(s for _, s in varies)]
    poids = np.r_[np.full(len(clairs) + len(contents), POIDS_AVIS), np.full(len(chat), POIDS_PHRASES), np.full(len(varies), POIDS_VARIES)]
    return textes, cibles, poids, chat, len(neg), len(clairs)


if __name__ == "__main__":
    avis = pd.read_csv(sys.argv[1]).dropna(subset=["commentaire"]).drop_duplicates("commentaire")
    avis = avis[~avis.commentaire.isin(set(pd.read_csv(sys.argv[2]).original))]
    phrases = json.load(open("phrases.json", encoding="utf-8"))
    textes, cibles, poids, chat, n, c = donnees(avis, phrases, json.load(open("gabarits.json", encoding="utf-8")))
    v = Vecteurs(list(avis.commentaire), {m for p in textes[-len(chat) - 2500:] for m in mots(p)}, *charger_spacy())
    lecteur = Lecteur(v).apprendre(textes, cibles, poids, textes + [p for p, _ in chat] * 2)
    for nom, objet in (("vecteurs", v), ("modele", lecteur)):
        json.dump(objet.exporter(), open(nom + ".json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    temoins = ["je suis énervée", "Colis jamais reçu, 3 mails !!", "rembourcement svp", "J'ai cassé l'œuf"]
    json.dump([[t, [round(float(x), 6) for x in p]] for t, p in zip(temoins, lecteur.probas(temoins))], open("tests/temoins.json", "w"), ensure_ascii=False)
    print(len(v.voc), "mots,", c, "avis clairs sur", n, "négatifs,", len(chat), "phrases de chat")
