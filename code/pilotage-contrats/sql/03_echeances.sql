-- Marchés d'un département dont la fin estimée tombe dans les 12 mois.
-- Le fichier ne donne pas la date de fin : on l'estime par notification initiale + dernière durée connue.
-- DISTINCT : certains acheteurs publient deux fois le même marché sous deux identifiants.
SELECT DISTINCT acheteur, objet, type, left(cpv, 2) AS domaine, montant_final AS montant, accord_cadre, duree_finale AS duree, avenants,
       CAST(notifie_le + to_months(CAST(duree_finale AS INTEGER)) AS DATE) AS fin
FROM marches
WHERE departement = $departement AND duree_finale BETWEEN 6 AND 120 AND notifie_le >= DATE '2017-01-01'
  AND montant_final BETWEEN 90000 AND 50000000 AND NOT montant_douteux
  AND notifie_le + to_months(CAST(duree_finale AS INTEGER)) BETWEEN CAST($jour AS DATE) AND CAST($jour AS DATE) + INTERVAL 12 MONTH
ORDER BY fin, montant DESC;
