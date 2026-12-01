import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import saved_runs
from schema_matches import score_schema_pairs


class SavedRunTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))

    def write_results(self, *rows):
        with (self.folder / "results.csv").open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(
                output,
                fieldnames=(
                    "spec_id", "input_line", "stage", "iteration", "status", "create_queries",
                    "input_tokens", "output_tokens", "elapsed_seconds", "llm_seconds",
                ),
            )
            writer.writeheader()
            writer.writerows(
                {"stage": "schema", "iteration": 1, "status": "generated", **row}
                for row in rows
            )

    def test_generated_schema_parse_failure_keeps_record_and_resources(self):
        target = {"Locations": ("LocationID",)}
        valid_ddl = "CREATE TABLE Locations (LocationID INTEGER);"
        self.write_results(
            {
                "spec_id": "broken", "input_line": 17,
                "create_queries": json.dumps([valid_ddl, "CREATE TABLE Vehicles (VehicleID INTEGER;"]),
                "input_tokens": 40, "output_tokens": 10, "elapsed_seconds": 2, "llm_seconds": 1.5,
            },
            {"spec_id": "valid", "input_line": 18, "create_queries": json.dumps([valid_ddl])},
        )

        with self.assertLogs(saved_runs.__name__, "WARNING") as warnings:
            malformed, valid = saved_runs.read_run(self.folder, {"broken": target, "valid": target})

        self.assertEqual(len(warnings.records), 1)
        self.assertIn("broken", warnings.output[0])
        self.assertIn("input line 17", warnings.output[0])
        self.assertEqual(malformed["status"], "generated")
        self.assertEqual(malformed["generated_schema"], {})
        self.assertEqual(malformed["target_schema"], target)
        self.assertEqual(malformed["tokens"], {"input": 40, "output": 10, "total": 50})
        self.assertEqual(malformed["seconds"], {"total": 2.0, "python": 0.5, "llm": 1.5})
        self.assertEqual(valid["generated_schema"], target)

        scores = score_schema_pairs([
            (record["generated_schema"], record["target_schema"])
            for record in (malformed, valid)
        ])
        for score, expected in zip(scores, (0.0, 100.0), strict=True):
            self.assertEqual(score["tables"]["exact_pct"], expected)
            self.assertEqual(score["columns"]["exact_pct"], expected)

    def test_invalid_create_queries_data_stops_evaluation(self):
        for payload, error in (
            ("[", "Expecting value"),
            ('["CREATE TABLE Locations (LocationID INTEGER);", 1]', "Expected create_queries"),
        ):
            with self.subTest(payload=payload):
                self.write_results({"spec_id": "broken", "input_line": 17, "create_queries": payload})
                with self.assertRaisesRegex(ValueError, f"input line 17.*broken.*{error}"):
                    saved_runs.read_run(self.folder, {"broken": {"Locations": ("LocationID",)}})

    def test_malformed_verifier_schema_stops_evaluation(self):
        self.write_results({
            "spec_id": "broken", "input_line": 17, "status": "verified",
            "create_queries": json.dumps(["CREATE TABLE Locations (LocationID INTEGER;"]),
        })

        with self.assertRaisesRegex(ValueError, "input line 17.*broken.*Unclosed SQL"):
            saved_runs.read_run(self.folder, {"broken": {"Locations": ("LocationID",)}})
