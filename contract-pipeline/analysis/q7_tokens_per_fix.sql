-- T24 (7): revision tokens (in + out, rounds 1 and later) per gold violation removed between
-- round 0 and the last round, per feedback level. Gold violations without NOT NULL (T22).
WITH per AS (
  SELECT run, item, round,
         SUM(CASE WHEN kind <> '_checked' AND kind NOT LIKE '%NotNull' THEN n ELSE 0 END) AS v
  FROM gold_rounds GROUP BY 1, 2, 3
), ends AS (
  SELECT run, item,
         MAX(CASE WHEN round = 0 THEN v END) AS v0,
         MAX(CASE WHEN round = (SELECT MAX(round) FROM per p WHERE p.run = per.run
                                AND p.item = per.item) THEN v END) AS vlast
  FROM per GROUP BY 1, 2
), runs(run, run_id) AS (VALUES ('C2-F1', 'final-c2_f1'), ('C2-F2', 'final-c2_f2'),
                                ('C2-F3', 'final-c2_f3'), ('C2-F1R', 'final-c2_f1r')),
tok AS (
  SELECT run_id, SUM(tokens_in + tokens_out) AS tokens FROM r.rounds WHERE idx >= 1 GROUP BY 1
)
SELECT runs.run, t.tokens AS revision_tokens, SUM(e.v0) AS gold_v_round0,
       SUM(e.vlast) AS gold_v_last, SUM(e.v0) - SUM(e.vlast) AS removed,
       CASE WHEN SUM(e.v0) > SUM(e.vlast)
            THEN ROUND(t.tokens * 1.0 / (SUM(e.v0) - SUM(e.vlast))) END AS tokens_per_removed
FROM runs JOIN ends e ON e.run = runs.run JOIN tok t ON t.run_id = runs.run_id
GROUP BY runs.run ORDER BY runs.run;
