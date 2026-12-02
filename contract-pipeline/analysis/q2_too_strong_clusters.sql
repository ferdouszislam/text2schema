-- T24 (2): round-0 too-strong constraints (the schema enforces a rule the contract lacks),
-- by constraint kind and column-name pattern. Round 0 is the same in every C2 run, so F2 only.
-- Prediction (lead): mostly LLM conventions, NOT NULL on non-key columns and UNIQUE on names.
WITH v AS (
  SELECT CASE WHEN constraint_type = 'Key' AND json_extract(constraint_json, '$.primary')
              THEN 'PRIMARY KEY' WHEN constraint_type = 'Key' THEN 'UNIQUE'
              ELSE constraint_type END AS kind,
         lower(COALESCE(json_extract(constraint_json, '$.attr'),
                        json_extract(constraint_json, '$.attrs[0]'),
                        json_extract(constraint_json, '$.from_attrs[0]'))) AS col
  FROM r.violations WHERE run_id = 'final-c2_f2' AND round = 0 AND direction = 'too_strong'
)
SELECT kind,
       CASE WHEN col LIKE '%id' THEN 'id'
            WHEN col LIKE '%name%' OR col LIKE '%title%' THEN 'name/title'
            WHEN col LIKE '%email%' THEN 'email'
            WHEN col LIKE '%phone%' OR col LIKE '%contact%' OR col LIKE '%number%' THEN 'phone/number'
            WHEN col LIKE '%date%' OR col LIKE '%time%' THEN 'date/time'
            WHEN col LIKE '%status%' OR col LIKE '%type%' THEN 'status/type'
            WHEN col LIKE '%price%' OR col LIKE '%amount%' OR col LIKE '%quantity%' THEN 'amount'
            ELSE 'other' END AS pattern,
       COUNT(*) AS n, ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM v GROUP BY 1, 2 ORDER BY n DESC;
