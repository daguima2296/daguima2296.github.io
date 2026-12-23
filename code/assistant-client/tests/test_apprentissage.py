import json
import subprocess

from assistant.lecteur import mots
from assistant.sujets import etiqueter
from entrainer import varier

lire = lambda f: json.load(open(f, encoding="utf-8"))


def node(code: str, donnees):
    r = subprocess.run(["node", "-e", code, json.dumps(donnees)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def test_une_etiquette_seulement_si_le_sujet_est_clair():
    assert etiqueter("Colis jamais reçu, livreur introuvable") == "livraison"
    assert etiqueter("Je déteste ce site") is None


def test_python_et_javascript_decoupent_pareil():
    textes = ["J'ai commandé une cafetière à 64,90€ !!", "REMBOURSEMENT refusé…", "où est-ce qu'il est ?", "Noël œuvre 12"]
    assert node("const {decouperMots:d}=require('./lecteur.js');console.log(JSON.stringify(JSON.parse(process.argv[1]).map(d)))", textes) == [mots(t) for t in textes]


def test_python_et_javascript_comprennent_pareil():
    temoins = lire("tests/temoins.json")
    js = node("const L=require('./lecteur.js'),l=L.creerLecteur(L.creerVecteurs(require('./vecteurs.json')),require('./modele.json'));console.log(JSON.stringify(JSON.parse(process.argv[1]).map(t=>Object.values(l(t,false).probas))))", [t for t, _ in temoins])
    for (_, py), p in zip(temoins, js):
        assert max(abs(a - b) for a, b in zip(py, p)) < .005


def test_les_messages_de_controle_ne_servent_pas_a_apprendre():
    phrases = lire("phrases.json")
    appris = {p for l in phrases.values() for p in l} | {p for p, _ in varier(phrases, lire("gabarits.json"))}
    assert not appris & {c["texte"] for c in lire("controle_chat.json")}
