-- Un marché : son montant de départ, son dernier montant connu, son nombre d'avenants
CREATE OR REPLACE TABLE marches AS
WITH derniere AS (
  SELECT uid, arg_max(montant, version) AS montant_final, arg_max(duree, version) AS duree_finale, count(*) AS avenants
  FROM versions WHERE version > 0 GROUP BY uid)
SELECT i.*, coalesce(d.avenants, 0) AS avenants, coalesce(d.montant_final, i.montant) AS montant_final, coalesce(d.duree_finale, i.duree) AS duree_finale
FROM versions i LEFT JOIN derniere d USING (uid) WHERE i.version = 0;

-- Champ de l'étude : montants plausibles, au moins trois ans de recul,
-- et acheteurs qui publient vraiment leurs avenants (sinon « aucun avenant » ne veut rien dire)
CREATE OR REPLACE VIEW etude AS
-- Arrondi volontaire : 100 * (1.15 - 1) vaut 14,999999999999991 pour un ordinateur, et 42 marchés à 15 % pile
-- passaient du mauvais côté du seuil
SELECT *, CASE WHEN avenants > 0 THEN round(100 * (montant_final / montant - 1), 6) ELSE 0 END AS hausse
FROM marches
WHERE montant BETWEEN 25000 AND 50000000 AND NOT montant_douteux AND NOT accord_cadre
  AND notifie_le BETWEEN DATE '2020-01-01' AND DATE '2023-12-31' AND type IN ('Travaux', 'Services', 'Fournitures')
  AND acheteur_id IN (SELECT acheteur_id FROM marches GROUP BY acheteur_id HAVING count(*) FILTER (avenants > 0) >= 5);
