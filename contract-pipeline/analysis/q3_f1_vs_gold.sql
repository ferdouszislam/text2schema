-- T24 (3): C2-F2 items where attribute F1 and the gold verdict disagree: 10 with high
-- attribute F1 (>= 0.9) that fail gold, and 10 with low attribute F1 (< 0.7) that pass.
-- For a human read (Tanzim, Ferdous). Gold verdict without NOT NULL.
SELECT * FROM (
  SELECT 'high_f1_fails_gold' AS grp, item_id, ROUND(attr_f1, 3) AS attr_f1, n_gold_no_nn, gold_viol
  FROM scores WHERE run_id = 'final-c2_f2' AND attr_f1 >= 0.9 AND NOT gold_pass_no_nn
  ORDER BY attr_f1 DESC, item_id LIMIT 10)
UNION ALL SELECT * FROM (
  SELECT 'low_f1_passes_gold', item_id, ROUND(attr_f1, 3), n_gold_no_nn, gold_viol
  FROM scores WHERE run_id = 'final-c2_f2' AND attr_f1 < 0.7 AND gold_pass_no_nn
  ORDER BY attr_f1, item_id LIMIT 10)
UNION ALL
SELECT 'count_' || CASE WHEN attr_f1 >= 0.9 THEN 'high_f1' WHEN attr_f1 < 0.7 THEN 'low_f1'
                        ELSE 'mid_f1' END || CASE WHEN gold_pass_no_nn THEN '_pass' ELSE '_fail' END,
       NULL, NULL, COUNT(*), NULL
FROM scores WHERE run_id = 'final-c2_f2' GROUP BY 1;
