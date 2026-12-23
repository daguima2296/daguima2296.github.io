# Prédiction de résiliation

**Démo :** https://daguima2296.github.io/projets/prediction-resiliation.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Prévoir quand, pas seulement qui.** Le modèle estime un risque de départ pour chaque mois, sur 294 000 mois-clients. On en tire une courbe complète au lieu d'un simple oui ou non.
- **Compter juste les clients anciens.** Un client déjà présent depuis cinq ans au début des données ne prouve pas que tous restent cinq ans. La courbe de Kaplan-Meier, écrite à la main, en tient compte.
- **Garder le modèle lisible.** Le gradient boosting fait à peine mieux pour classer les clients. J'ai gardé le modèle de survie, dont chaque effet s'explique et qui tourne ici, dans votre navigateur.
- **Aller jusqu'à la décision.** Sur un mois type de 8 907 clients, 135 appels sont rentables. Appeler tout le monde coûterait 85 600 € de plus que ce que cela rapporterait.

## Fichiers
- `resiliation/generer.py` : portefeuille suivi mois par mois
- `resiliation/survie.py` : Kaplan-Meier et modèle de survie à temps discret
- `resiliation/decision.py` : valeur d'un appel, ciblage, calibration

## Limites
- Les départs restent difficiles à prévoir : appeler les 20 % de clients les plus à risque ne repère que 40 % des départs.
- L'effet d'un appel (un client convaincu sur quatre) est une hypothèse. En vrai, il faudrait le mesurer avec un groupe témoin.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
