-- T24 (4): per-item moves against gold between consecutive rounds, per feedback level.
-- Gold violations without NOT NULL, from T22 (gold_rounds). A regression is a round with more
-- gold violations than the round before.
WITH per AS (
  SELECT run, item, round,
         SUM(CASE WHEN kind <> '_checked' AND kind NOT LIKE '%NotNull' THEN n ELSE 0 END) AS v
  FROM gold_rounds GROUP BY 1, 2, 3
), moves AS (
  SELECT run, item, v - LAG(v) OVER (PARTITION BY run, item ORDER BY round) AS d FROM per
)
SELECT run, COUNT(d) AS revisions,
       SUM(d < 0) AS toward, SUM(d > 0) AS away, SUM(d = 0) AS same,
       COUNT(DISTINCT CASE WHEN d > 0 THEN item END) AS items_with_regression,
       COUNT(DISTINCT CASE WHEN d IS NOT NULL THEN item END) AS items_revised
FROM moves GROUP BY run ORDER BY run;
