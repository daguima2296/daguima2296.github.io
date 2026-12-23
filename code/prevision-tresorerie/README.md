# Prévision de trésorerie

**Démo :** https://daguima2296.github.io/projets/prevision-tresorerie.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Compter en jours ouvrés.** Les salaires tombent deux jours ouvrés avant la fin du mois, pas le 29. Le programme calcule donc le calendrier bancaire français, jusqu'à la date de Pâques.
- **Rejouer le passé.** À chaque période, les modèles réapprennent avec le passé seulement, puis prévoient 21 jours. L'erreur affichée est celle qu'on aurait vraiment subie.
- **Donner une marge honnête.** La marge vient des erreurs déjà commises, sans supposer une loi normale. Elle vise 90 % des jours, et en contient 92 %.
- **Vérifier que l'écart est réel.** Un test de Diebold-Mariano confirme que l'avance sur la référence ne vient pas du hasard. Ici, la régression bat aussi le gradient boosting.

## Fichiers
- `tresorerie/calendrier.py` : jours ouvrés et fériés français
- `tresorerie/modeles.py` : référence naïve, régression, gradient boosting
- `tresorerie/evaluer.py` : évaluation glissante, marges, test de Diebold-Mariano

## Limites
- Les flux sont fictifs et leur calendrier est régulier. Une vraie trésorerie réserve plus de surprises.
- Les chocs isolés restent imprévisibles : ce sont les points rouges. La marge les signale, elle ne les évite pas.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
