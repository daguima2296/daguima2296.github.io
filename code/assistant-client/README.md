# Assistant pour clients mécontents

**Démo :** https://daguima2296.github.io/projets/assistant-client.html

Nouvelle version d'un chatbot de 2023. Le modèle a appris sur de vrais avis publics ; la boutique, ses commandes et ses règles sont fictives.

## Modèles
- **Vecteurs de mots fastText français** du modèle `fr_core_news_lg` de [spaCy](https://spacy.io/models/fr) : 500 000 mots, appris sur OSCAR (Common Crawl) et Wikipédia, licence CC0. 14 675 mots sont gardés et réduits à 100 dimensions par ACP.
- **TF-IDF** sur les mots, les couples de mots et les morceaux de 3 à 5 lettres.
- **Régression logistique** sur l'ensemble : huit cas (cinq sujets, colère, satisfaction, hors-sujet).

## Choix de méthode
- **Apprendre sans tout étiqueter.** Aucun des 13 217 avis négatifs n'indique son sujet. Des indices étiquettent 7 919 cas clairs et s'abstiennent sur les autres.
- **Parler comme un client.** Un avis raconte, un message de chat demande : 666 phrases courtes complètent les avis (`phrases.json`).
- **Ignorer l'objet.** « Casque » ne doit pas annoncer une panne : des phrases combinées changent l'objet et ajoutent une humeur (`gabarits.json`).
- **Savoir se taire.** Sous 50 % de certitude, l'assistant pose une question.
- **Le modèle comprend, les règles décident.** Les actions suivent `boutique.json` et attendent un « oui ».

## Résultats
- 80 messages jamais vus, dix par cas : 67 réponses, 61 justes.
- 125 vrais avis : 108 réponses, 101 justes (84 si l'on n'accepte que le sujet principal). Les règles seules : 89 réponses, 83 justes.
- 5 000 conversations au hasard : aucune action interdite.

## Limites
- Les messages de contrôle ont été écrits et étiquetés pour ce projet, par une seule lecture. Il reste à l'essayer avec de vrais clients.
- Trois séries de messages ont servi à corriger le modèle ; la note vient d'une quatrième, écrite ensuite et utilisée une seule fois.

## Fichiers
- `assistant/` : étiquetage et lecture, en Python
- `lecteur.js`, `moteur.js` : la même lecture et le dialogue, utilisés par le site
- `evaluer.js` : la note et les conversations au hasard

## Lancer
```
pip install -r requirements.txt
python -m spacy download fr_core_news_lg
node --test tests/moteur.test.js
pytest
python entrainer.py avis.csv controle.csv   # avis non fournis : ils contiennent des noms de clients
```
