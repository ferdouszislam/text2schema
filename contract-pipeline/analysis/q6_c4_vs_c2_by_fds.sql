-- T24 (6): gold pass rate (without NOT NULL) of C2-F2, C4, and C4+, split by the number of
-- FDs in the LLM contract. C4 uses the FDs for synthesis; C2 uses them only in the check.
SELECT run_id,
       CASE WHEN llm_fds = 0 THEN '0' WHEN llm_fds <= 2 THEN '1-2' WHEN llm_fds <= 5 THEN '3-5'
            ELSE '6+' END AS fds,
       COUNT(*) AS items, ROUND(AVG(gold_pass_no_nn), 3) AS pass_rate
FROM scores WHERE run_id IN ('final-c2_f2', 'full-c4', 'full-c4plus') AND llm_fds IS NOT NULL
GROUP BY 1, 2 ORDER BY 2, 1;
