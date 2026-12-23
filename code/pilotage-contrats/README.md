# Pilotage de contrats

**Démo :** https://daguima2296.github.io/projets/pilotage-contrats.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Calculer les dates sans dériver.** Le 31 janvier plus un mois donne le 28 février, jamais le 3 mars. Chaque période repart de la date de début, et un préavis qui tombe un week-end avance au vendredi.
- **Une règle, une fonction.** Préavis, fin de contrat, plafond, sous-traitance, remise, révision : chaque règle se lit seule, se teste seule et produit une action claire.
- **Tenir compte des avenants.** Un avenant ne s'applique qu'à partir de sa signature. L'outil peut donc rejouer n'importe quelle date et montrer ce qu'on savait ce jour-là.
- **Refuser les données fausses.** Un préavis plus long que la période est refusé à la saisie. La base garde une trace des changements de plafond, avec l'ancienne et la nouvelle valeur.

## Fichiers
- `contrats/dates.py` : périodes, reconductions et préavis
- `contrats/alertes.py` : moteur de règles
- `contrats/base.py` : SQLite, contraintes et journal

## Limites
- Les huit clients, les montants et les clauses sont inventés.
- Lire un contrat reste un travail humain : l'outil surveille les clauses, il ne les interprète pas.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
