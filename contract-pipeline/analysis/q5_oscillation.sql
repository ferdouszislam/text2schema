-- T24 (5): oscillating constraints. A loop-check violation that is gone in a later checked
-- round and then comes back. Counted per run, constraint type, and direction.
WITH v AS (
  SELECT DISTINCT run_id, item_id, round, direction, constraint_type, constraint_json
  FROM r.violations WHERE run_id IN ('final-c2_f1', 'final-c2_f1r', 'final-c2_f2', 'final-c2_f3')
), ch AS (
  SELECT run_id, item_id, idx AS round FROM r.rounds
  WHERE run_id IN ('final-c2_f1', 'final-c2_f1r', 'final-c2_f2', 'final-c2_f3') AND ddl IS NOT NULL
), osc AS (
  SELECT DISTINCT a.run_id, a.item_id, a.direction, a.constraint_type, a.constraint_json
  FROM v a JOIN ch c ON c.run_id = a.run_id AND c.item_id = a.item_id AND c.round > a.round
  WHERE NOT EXISTS (SELECT 1 FROM v b WHERE b.run_id = a.run_id AND b.item_id = a.item_id
                      AND b.direction = a.direction AND b.constraint_json = a.constraint_json
                      AND b.round = c.round)
    AND EXISTS (SELECT 1 FROM v d WHERE d.run_id = a.run_id AND d.item_id = a.item_id
                  AND d.direction = a.direction AND d.constraint_json = a.constraint_json
                  AND d.round > c.round)
)
SELECT run_id, constraint_type, direction, COUNT(*) AS constraints, COUNT(DISTINCT item_id) AS items
FROM osc GROUP BY 1, 2, 3 ORDER BY 1, 2, 3;
