import json
import subprocess

from assistant.sujets import etiqueter
from assistant.texte import mots


def test_une_etiquette_seulement_si_le_sujet_est_clair():
    assert etiqueter("Colis jamais reçu, livreur introuvable") == "livraison"
    assert etiqueter("Je déteste ce site") is None


def test_python_et_javascript_decoupent_pareil():
    textes = ["J'ai commandé une cafetière à 64,90€ !!", "REMBOURSEMENT refusé…", "où est-ce qu'il est ?", "Noël œuvre 12"]
    js = subprocess.run(["node", "-e", "const {decouperMots:d}=require('./moteur.js');console.log(JSON.stringify(JSON.parse(process.argv[1]).map(d)))", json.dumps(textes)], capture_output=True, text=True, check=True)
    assert json.loads(js.stdout) == [mots(t) for t in textes]


def test_les_phrases_de_controle_ne_servent_pas_a_apprendre():
    appris = {p for l in json.load(open("phrases.json")).values() for p in l}
    assert not appris & {c["texte"] for c in json.load(open("controle_chat.json"))}
