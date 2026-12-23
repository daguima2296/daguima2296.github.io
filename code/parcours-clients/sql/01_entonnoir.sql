-- Entonnoir ordonné : une étape ne compte que si la précédente a eu lieu AVANT
WITH premiers AS (
  SELECT client_id, any_value(segment) AS segment, any_value(variante) AS variante,
         min(ts) FILTER (WHERE etape = 'visite')     AS t_visite,
         min(ts) FILTER (WHERE etape = 'simulation') AS t_simulation,
         min(ts) FILTER (WHERE etape = 'dossier')    AS t_dossier,
         min(ts) FILTER (WHERE etape = 'signature')  AS t_signature
  FROM evenements GROUP BY client_id)
SELECT segment, variante, count(*) AS visite,
       count(*) FILTER (WHERE t_simulation >= t_visite) AS simulation,
       count(*) FILTER (WHERE t_dossier >= t_simulation) AS dossier,
       count(*) FILTER (WHERE t_signature >= t_dossier) AS signature,
       median(date_diff('hour', t_visite, t_signature)) / 24.0 AS jours_median
FROM premiers GROUP BY ALL ORDER BY ALL;
