-- CRT SLA dashboard: one row per CRT / social media ticket or chat created in the date range (d0..d1 below).
-- h = business hours from creation to resolution (or to now, if open), skipping weekend days (wk) and holidays (hol).
WITH p AS (
  SELECT @d0 AS d0, @d1 AS d1, @hol AS hol, @wk AS wk,
         CURRENT_DATETIME('Asia/Dubai') AS now
),
tk AS (
  SELECT CAST(t.fd_ticket_id AS STRING) AS id, 'T' AS src,
    IF(t.group_id IN UNNEST(@crtg), 'CRT', 'SM') AS s,
    t.group_name AS g, COALESCE(t.agent_name, 'No agent') AS a, t.dim_country AS c,
    t.fd_ticket_source AS ch, t.fd_category AS st, t.fd_sub_category_type1 AS ty,
    t.fd_sub_category_type2 AS r, t.fd_ticket_priority AS pr,
    t.fd_created_at AS t0, t.fd_resolved_at AS t1, t.fd_first_response_time_diff AS frt
  FROM `justlifebi.dm.freshdesk_ticket` t, p
  WHERE t.master_date BETWEEN p.d0 AND p.d1
    AND t.is_last_row = 1
    AND (t.group_id IN UNNEST(@crtg)
         OR (t.fd_sub_classification = 'Social Media' AND t.fd_operation_escalation_group_type = 'Dashboard Group'))
),
bhw AS (
  SELECT tk.id, COALESCE(SUM(GREATEST(0, DATETIME_DIFF(
           LEAST(COALESCE(tk.t1, p.now), DATETIME(DATE_ADD(d, INTERVAL 1 DAY))),
           GREATEST(tk.t0, DATETIME(d)), SECOND))), 0) / 3600 AS h
  FROM tk CROSS JOIN p
  LEFT JOIN UNNEST(GENERATE_DATE_ARRAY(DATE(tk.t0), DATE(GREATEST(tk.t0, COALESCE(tk.t1, p.now))))) AS d
    ON EXTRACT(DAYOFWEEK FROM d) NOT IN UNNEST(p.wk) AND d NOT IN UNNEST(p.hol)
  GROUP BY tk.id
),
smc AS (
  SELECT f.fc_interaction_raw_id AS id, 'C' AS src, 'SM' AS s,
    f.group_name AS g, COALESCE(f.fc_resolved_agent_name, 'No agent') AS a, f.dim_country AS c,
    'Social chat' AS ch, f.cf_reason_category AS st, CAST(NULL AS STRING) AS ty,
    f.cf_sub_reason_1 AS r, f.fc_priority AS pr,
    f.fc_created_at AS t0, f.fc_resolved_dt AS t1,
    SAFE_DIVIDE(f.fc_first_response_value_second, 60) AS frt,
    f.fc_resolution_value_second / 3600 AS h
  FROM `justlifebi.dm.freshchat` f, p
  WHERE f.created_date BETWEEN p.d0 AND p.d1 AND f.fc_is_social_media = 1
)
SELECT id, src, s, g, a, c, ch, st, ty, r, pr,
  FORMAT_DATETIME('%Y-%m-%dT%H:%M', t0) AS t0,
  IF(t1 IS NULL, NULL, FORMAT_DATETIME('%Y-%m-%dT%H:%M', t1)) AS t1,
  ROUND(h, 2) AS h, CAST(ROUND(frt) AS INT64) AS frt
FROM (
  SELECT tk.*, bhw.h FROM tk JOIN bhw USING (id)
  UNION ALL
  SELECT id, src, s, g, a, c, ch, st, ty, r, pr, t0, t1, frt, h FROM smc
)
