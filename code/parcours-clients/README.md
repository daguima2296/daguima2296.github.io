# Parcours clients et attribution

**Démo :** https://daguima2296.github.io/projets/parcours-clients.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Reconstruire les parcours en SQL.** Des fonctions de fenêtrage remettent les événements dans l'ordre, découpent les visites après 30 minutes d'inactivité et ne comptent une étape que si la précédente a eu lieu avant.
- **Retirer un canal pour mesurer son poids.** Une chaîne de Markov calcule combien de signatures disparaîtraient sans ce canal. La valeur de Shapley, issue de la théorie des jeux, sert de deuxième avis.
- **Croiser avec le coût.** Un canal qui signe beaucoup n'est pas forcément rentable. Le coût par signature change le classement.
- **Lire un test A/B sans se mentir.** Le formulaire améliore une étape, c'est solide. Mais l'effet sur les signatures n'est pas prouvé. Pour voir un écart de 0,5 point, il faudrait environ 104 000 clients par version.

## Fichiers
- `sql/` : entonnoir ordonné, chemins, sessions et cohortes
- `parcours/attribution.py` : premier et dernier contact, Markov, Shapley
- `parcours/test_ab.py` : écart, marge et taille d'échantillon

## Limites
- Les 40 000 parcours et les coûts sont fictifs.
- L'attribution répartit les signatures observées, elle ne prouve pas la cause. Seul un test, canal coupé ou non, le ferait.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
