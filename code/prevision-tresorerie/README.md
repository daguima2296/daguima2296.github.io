# Prévoir la caisse des États-Unis

**Démo :** https://daguima2296.github.io/projets/prevision-tresorerie.html

Étude sur des **données réelles**, réalisée en 2026 avec l'aide de Claude.

**Résultat :** un modèle fondé sur l'échéancier de l'État réduit l'erreur d'un tiers par rapport à la moyenne, et sa marge à 90 % contient 90 % des jours.

## Source
[Daily Treasury Statement](https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/operating-cash-balance), département du Trésor des États-Unis. L'adresse de téléchargement est dans `tresorerie/lire.py`.

## Choix de méthode
- **Contrôler les comptes d'abord.** Sur les 1 172 jours, le programme vérifie que le solde du matin plus les mouvements donne le solde du soir, et qu'on le retrouve le lendemain. Aucun écart.
- **Écrire l'échéancier de l'État.** Retraites, coupons des emprunts, acomptes d'impôt : les dates sont connues d'avance, mais se décalent si elles tombent un week-end ou un jour férié. Le calendrier du programme retrouve exactement les jours publiés.
- **Se méfier du bon sens.** Reprendre le même jour du mois dernier semble logique. Sur ces données, c'est pire que de prévoir la moyenne, avec 46 % d'erreur en plus.
- **Rejouer le passé.** Depuis janvier 2024, chaque modèle réapprend puis prévoit 21 jours. L'échéancier réduit l'erreur d'un tiers, et un test de Diebold-Mariano écarte le hasard.

## Fichiers
- `tresorerie/lire.py` : lecture et contrôle comptable
- `tresorerie/calendrier.py` : jours fériés et grandes échéances
- `tresorerie/modeles.py` : quatre modèles
- `tresorerie/evaluer.py` : évaluation glissante, marges, test de Diebold-Mariano

## Limites
- L'erreur reste forte, 17 milliards de dollars par jour en moyenne : le modèle ne connaît pas le montant des prochains emprunts, que le Trésor annonce pourtant à l'avance. Ce serait la première amélioration.
- Pour le solde total au bout de 21 jours, le gradient boosting fait un peu mieux. Le bon modèle dépend de la question.

## Lancer
```
pip install -r requirements.txt
python lancer.py releve.csv
pytest
```
