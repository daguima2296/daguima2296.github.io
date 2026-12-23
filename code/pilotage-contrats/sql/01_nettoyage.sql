-- Une ligne par marché et par version. Le fichier d'origine répète un marché pour chaque titulaire :
-- sans cette étape, un marché confié à trois entreprises compterait trois fois.
CREATE OR REPLACE TABLE versions AS
SELECT uid, modification_id AS version,
       any_value(acheteur_id) AS acheteur_id, any_value(acheteur_nom) AS acheteur, any_value(acheteur_departement_code) AS departement,
       any_value(type) AS type, any_value(codeCPV) AS cpv, any_value(objet) AS objet,
       max(montant) AS montant, max(dureeMois) AS duree, min(dateNotification) AS notifie_le,
       -- « Accord-cadre » apparaît tantôt dans la nature, tantôt dans la technique, avec ou sans majuscules
       bool_or(coalesce(techniques, '') ILIKE '%accord-cadre%' OR coalesce(upper(nature), '') = 'ACCORD-CADRE') AS accord_cadre,
       bool_or(coalesce(montant_anomalie, '') <> '') AS montant_douteux
FROM decp GROUP BY uid, modification_id;
