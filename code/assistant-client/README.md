# Assistant pour clients mécontents

**Démo :** https://daguima2296.github.io/projets/assistant-client.html

Nouvelle version d'un chatbot de 2023, réalisée en 2026 avec l'aide de Claude. Le modèle a appris sur de vrais avis publics ; la boutique, ses commandes et ses règles sont fictives.

## Choix de méthode
- **Apprendre sans tout étiqueter.** Aucun des 13 217 avis négatifs n'indique son sujet. Des indices étiquettent 7 919 cas clairs et s'abstiennent sur les autres. S'y ajoutent des phrases courtes écrites à la main (`phrases.json`), car un avis raconte et un message de chat demande.
- **Savoir se taire.** Sous 50 % de certitude, l'assistant pose une question.
- **Le modèle comprend, les règles décident.** Le modèle choisit un sujet. Les actions suivent `boutique.json` et attendent un « oui ».
- **Un seul moteur.** `moteur.js` tourne à l'identique sur le site et dans les tests.

## Résultats
- 50 phrases courtes jamais vues : 39 réponses, 37 justes. Sur 10 phrases hors sujet, 9 fois il demande une précision.
- 125 vrais avis : 104 réponses, 97 justes (78 si l'on n'accepte que le sujet principal). Les règles seules : 89 réponses, 83 justes. Sur 25 avis sans sujet reconnaissable, il s'abstient 17 fois.
- La correction des fautes de frappe ne change presque rien sur les avis.
- 5 000 conversations au hasard : aucune action interdite.

## Limites
- Les sujets des messages de contrôle ont été étiquetés avec l'aide de Claude, par une seule lecture.
- Une première série de 48 phrases a servi à corriger le modèle ; la note vient d'une seconde série, écrite ensuite et utilisée une seule fois.
- Il reste à l'essayer avec de vrais clients.

## Lancer
```
pip install -r requirements.txt
node --test tests/moteur.test.js
pytest
python entrainer.py avis.csv controle.csv   # avis non fournis : ils contiennent des noms de clients
```
