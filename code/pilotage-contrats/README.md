# Marchés publics : la trace du seuil de 15 %

**Démo :** https://daguima2296.github.io/projets/pilotage-contrats.html

Étude sur des **données réelles**, réalisée en 2026 avec l'aide de Claude.

**Résultat :** 507 marchés de travaux s'arrêtent dans le dernier quart de point avant 15 % de hausse, contre 204 dans le quart suivant. Le surplus est estimé à 439 marchés (marge à 95 % : 345 à 553).

## Source
[Données essentielles de la commande publique consolidées](https://www.data.gouv.fr/datasets/608c055b35eb4e6ee20eb325), Colin Maudry, Licence Ouverte 2.0. Fichier Parquet du 23 décembre 2026, 3,4 millions de lignes, non recopié ici.

## Choix de méthode
- **Compter chaque marché une seule fois.** Le fichier répète un marché pour chaque entreprise et chaque avenant : 3,4 millions de lignes pour 1,9 million de marchés. Le nettoyage se fait en SQL avec DuckDB, en quelques secondes.
- **Choisir un champ honnête.** Beaucoup d'acheteurs ne publient pas leurs avenants. Je garde ceux qui le font, trois ans de recul et des montants plausibles : 410 757 marchés.
- **Douter du résultat.** Une hausse de 15 % pile vaut 14,999999999999991 pour un ordinateur, et tombait du mauvais côté. Une fois corrigé, l'effet demeure, et aucun autre pourcentage ne montre un tel saut pour les travaux.
- **Mesurer le surplus.** On compare à une courbe lissée, ajustée sans la zone du seuil. La marge d'erreur vient de tirages par acheteur, car les marchés d'une même mairie se ressemblent.

## Fichiers
- `sql/` : nettoyage, avenants, échéances
- `marches/seuil.py` : méthode d'accumulation, contre-épreuves, tirages par acheteur
- `marches/base.py` : préparation avec DuckDB

## Limites
- S'arrêter sous 15 % est légal, si la hausse reste aussi sous les seuils européens. Les données montrent que la règle influence les montants, pas qu'il y a une fraude. D'autres motifs autorisent aussi des hausses plus fortes.
- Une fin de marché est estimée à partir de la durée déclarée. Reconductions et erreurs de saisie existent : à vérifier auprès de l'acheteur avant de se lancer.

## Lancer
```
pip install -r requirements.txt
python lancer.py decp.parquet
pytest
```
