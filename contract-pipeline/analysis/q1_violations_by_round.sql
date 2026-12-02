-- T24 (1): loop-check violations per checked schema, by round, type, and direction.
-- Prediction (lead): keys and FKs converge in one round, FDs in two or three, NOT NULL never.
WITH checked AS (
  SELECT run_id, idx AS round, COUNT(*) AS schemas FROM r.rounds
  WHERE run_id IN ('final-c2_f1', 'final-c2_f1r', 'final-c2_f2', 'final-c2_f3') AND ddl IS NOT NULL
  GROUP BY 1, 2
)
SELECT v.run_id, v.round, v.direction, v.constraint_type, COUNT(*) AS n, c.schemas,
       ROUND(COUNT(*) * 1.0 / c.schemas, 3) AS per_schema
FROM r.violations v JOIN checked c USING (run_id, round)
GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 3, 4;
