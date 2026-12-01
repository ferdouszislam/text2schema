from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_reports


class MatchingReportTests(unittest.TestCase):
    def test_matching_groups_follow_the_setting_or_saved_scores(self):
        for enabled, similarity_score, show_similarity in (
            (False, None, False),
            (False, 70.0, False),
            (True, 0.0, True),
            (True, None, True),
            (None, None, False),
            (None, 0.0, True),
        ):
            with self.subTest(enabled=enabled, similarity_score=similarity_score):
                scores = {"exact": 0.0, "similarity": similarity_score}
                run = {"model": "example", "mean_table_match_pct": scores, "mean_column_match_pct": scores}
                with patch.object(render_reports, "plot_grouped_bars") as plot:
                    render_reports.plot_matching_reports(
                        Path("."), [run], legend_key="model", category="model", similarity_enabled=enabled,
                    )

                labels = ["Exact match"]
                values = [0.0]
                if show_similarity:
                    labels.append("With similarity check")
                    values.append(similarity_score)
                self.assertEqual(plot.call_count, 2)
                for chart in plot.call_args_list:
                    self.assertEqual(chart.args[1:3], (labels, [("example", values)]))
