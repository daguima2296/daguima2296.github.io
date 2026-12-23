# Provisions d'assurance : la marge d'erreur tient-elle sa promesse ?

**Démo :** https://daguima2296.github.io/projets/pilotage-prevoyance.html

Étude sur des **données réelles** : les triangles de paiements de 277 portefeuilles d'assureurs américains, de 1998 à 2007, comparés à ce qui a été payé jusqu'en 2016. Projet réalisé en 2026 avec l'aide de Claude.

**Résultat :** la marge à 90 % de la formule de Mack ne contient la réalité que 71 % du temps. Élargie d'un facteur 1,84 appris sur 1988-1997, elle atteint 90 %.

## Source
[Loss Reserving Data Pulled from NAIC Schedule P](https://www.casact.org/publications-research/research/research-resources/loss-reserving-data-pulled-naic-schedule-p), Casualty Actuarial Society (CAS). La version 1998-2007 a été compilée pour la CAS par S&P. Les fichiers sont lus dans les paquets Python `chainladder` et `trikit`, sans copie dans ce dépôt.

## Choix de méthode
- **Se placer vraiment en 2007.** Le programme n'utilise que les paiements connus à cette date, y compris pour choisir les assureurs étudiés. Un test triple les paiements futurs et vérifie que l'estimation ne change pas.
- **Trouver une erreur dans le fichier.** Pour 2001, beaucoup de primes sont presque nulles : 2 M$ entre 205 et 293 M$ chez un assureur. J'ai réparé 35 portefeuilles, sans toucher aux vraies baisses.
- **Vérifier les formules.** Le calcul de Chain Ladder et de sa marge retrouve la provision et l'erreur publiées par Mack en 1993. Le problème ne vient donc pas du code.
- **Corriger, puis tester ailleurs.** Les années 1988 à 1997 montrent qu'il faut élargir la marge de 1,84 fois. Appliquée à la décennie suivante, jamais utilisée pour ce réglage, elle contient la réalité 90 fois sur 100.

## Fichiers
- `prevoyance/provisions.py` : Chain Ladder, erreur de Mack, Bornhuetter-Ferguson, bootstrap
- `prevoyance/reel.py` : lecture, réparation des primes, filtres, comparaison à la réalité
- `tests/` : dont le calcul publié par Mack en 1993

## Limites
- Sur 668 portefeuilles, 277 sont étudiés : les autres sont trop petits ou incomplets. Le fichier d'origine ne garde que les assureurs suivis pendant dix ans, donc plutôt les plus solides.
- En accidents du travail, la marge élargie ne contient la réalité que 84 % du temps. Et ces données sont américaines : le facteur ne se transpose pas tel quel en France.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
