-- Une ligne par client : suite de ses contacts avant signature, sans répétition immédiate, et résultat
WITH signature AS (SELECT client_id, min(ts) AS fin FROM evenements WHERE etape = 'signature' GROUP BY client_id),
visites AS (
  SELECT e.client_id, e.ts, e.canal, s.fin IS NOT NULL AS signe,
         lag(e.canal) OVER (PARTITION BY e.client_id ORDER BY e.ts) AS precedent
  FROM evenements e LEFT JOIN signature s USING (client_id)
  WHERE e.etape = 'visite' AND (s.fin IS NULL OR e.ts <= s.fin))
SELECT client_id, string_agg(canal, ' > ' ORDER BY ts) AS chemin, bool_or(signe) AS signe
FROM visites WHERE precedent IS DISTINCT FROM canal GROUP BY client_id;
