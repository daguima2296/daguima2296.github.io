-- Retour des visiteurs par mois d'arrivée ; une session s'arrête après 30 minutes sans activité
WITH marque AS (
  SELECT client_id, ts, CASE WHEN ts - lag(ts) OVER w <= INTERVAL 30 MINUTE THEN 0 ELSE 1 END AS nouvelle
  FROM evenements WINDOW w AS (PARTITION BY client_id ORDER BY ts)),
sessions AS (SELECT client_id, ts, sum(nouvelle) OVER (PARTITION BY client_id ORDER BY ts ROWS UNBOUNDED PRECEDING) AS session FROM marque),
clients AS (SELECT client_id, date_trunc('month', min(ts)) AS cohorte, max(session) AS nb_sessions, date_diff('day', min(ts), max(ts)) AS duree FROM sessions GROUP BY client_id)
SELECT cohorte, count(*) AS clients, round(avg(nb_sessions), 2) AS sessions_par_client,
       round(avg((duree >= 7)::INT), 3) AS revenus_apres_7_jours
FROM clients GROUP BY cohorte ORDER BY cohorte;
