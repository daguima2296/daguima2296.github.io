# Provisions et rentabilité en prévoyance

**Démo :** https://daguima2296.github.io/projets/pilotage-prevoyance.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Compléter le triangle.** La méthode Chain Ladder observe à quelle vitesse les années passées ont été payées et l'applique aux récentes. Une deuxième méthode, Bornhuetter-Ferguson, sert de contrôle.
- **Mesurer l'incertitude.** La formule de Mack donne la marge d'erreur, et un bootstrap simule 3 000 avenirs possibles. On choisit ensuite son niveau de prudence.
- **Vérifier avec une étude publiée.** Un test automatique refait le calcul sur les données de Taylor et Ashe et retrouve la provision et l'erreur publiées par Mack en 1993.
- **Ne pas surréagir aux petits segments.** Un segment avec peu de sinistres est rapproché de la moyenne, selon la théorie de la crédibilité. Une mauvaise année ne suffit pas à justifier une hausse.

## Fichiers
- `prevoyance/provisions.py` : Chain Ladder, Mack, Bornhuetter-Ferguson, bootstrap
- `prevoyance/rentabilite.py` : rentabilité par segment et crédibilité

## Limites
- Le portefeuille est fictif, avec 53 000 sinistres sur dix ans.
- Chain Ladder suppose que le futur ressemble au passé. Un changement de règles ou de gestion fausserait l'estimation.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
