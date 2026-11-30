from contextlib import redirect_stderr, redirect_stdout
import csv
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from base_pipeline.batch import run_batch
from pipeline.llm import LLMClient, LLMError, LLMResponse
import run_pipeline as launcher


EDITION_SQL = '''CREATE TABLE "Édition; Catalog" (
    Id INTEGER PRIMARY KEY,
    Name TEXT DEFAULT 'Notes; catalogue'
);'''
BRANCH_SQL = "CREATE TABLE Branch (Id INTEGER PRIMARY KEY);"


class BasePipelineTests(unittest.TestCase):
    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.source = directory / "specs.jsonl"
        self.output = directory / "report" / "results.csv"

    def write_input(self, *records):
        lines = [record if isinstance(record, str) else json.dumps(record) for record in records]
        self.source.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def read_results(self):
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])
        with self.output.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def assert_queries(self, row, *statements):
        queries = json.loads(row["create_queries"])
        self.assertEqual(
            [query.rstrip(";") for query in queries],
            [statement.rstrip(";") for statement in statements],
        )

    def assert_single_prompt(self, messages, specification):
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["role"], "user")
        instructions, heading, sent_specification = messages[0]["content"].partition("\n\nDatabase specification\n")
        self.assertTrue(heading)
        self.assertEqual(sent_specification, specification)
        self.assertIn("CREATE TABLE", instructions)
        self.assertNotIn("example", instructions.casefold())

    def test_submits_each_specification_once_and_records_direct_sql(self):
        first_spec = '  Catalog "Éditions" by integer ID.\nRecord branches by ID too.  '
        second_spec = "A branch has a unique integer ID."
        self.write_input({"id": "catalog", "question": first_spec}, "", {"id": 17, "question": second_spec})
        raw = f"  ```sql\n{EDITION_SQL}\n\n{BRANCH_SQL}\n```\n"
        llm = Mock(spec=lambda messages: None, side_effect=[LLMResponse(raw, 31, 24, 55), BRANCH_SQL])

        counts = run_batch(self.source, self.output, llm)

        self.assertEqual(counts, {"records": 2, "generated": 2, "errors": 0})
        self.assertEqual(llm.call_count, 2)
        rows = self.read_results()
        for row, call, specification in zip(rows, llm.call_args_list, (first_spec, second_spec), strict=True):
            messages = call.args[0]
            self.assert_single_prompt(messages, specification)
            self.assertEqual(json.loads(row["prompt"]), messages)
            self.assertEqual(row["database_specification"], specification)
            self.assertEqual((row["stage"], row["iteration"], row["status"]), ("schema", "1", "generated"))
            self.assertLessEqual(0, float(row["llm_seconds"]))
            self.assertLessEqual(float(row["llm_seconds"]), float(row["elapsed_seconds"]))
        edition_row, branch_row = rows
        self.assertEqual((edition_row["spec_id"], edition_row["input_line"]), ("catalog", "1"))
        self.assertEqual((branch_row["spec_id"], branch_row["input_line"]), ("17", "3"))
        self.assertEqual(edition_row["model_response"], raw)
        self.assertEqual(branch_row["model_response"], BRANCH_SQL)
        self.assertEqual([edition_row[key] for key in ("input_tokens", "output_tokens", "total_tokens")],
                         ["31", "24", "55"])
        self.assert_queries(edition_row, EDITION_SQL, BRANCH_SQL)
        self.assert_queries(branch_row, BRANCH_SQL)

    def test_input_errors_do_not_issue_model_requests(self):
        specification = "Each branch has a unique integer ID."
        self.write_input("{malformed", {"id": "missing-spec", "question": "  "}, {"question": specification})
        llm = Mock(spec=lambda messages: None, return_value=BRANCH_SQL)

        counts = run_batch(self.source, self.output, llm)

        self.assertEqual(counts, {"records": 3, "generated": 1, "errors": 2})
        self.assertEqual(llm.call_count, 1)
        self.assert_single_prompt(llm.call_args.args[0], specification)
        malformed, missing_spec, valid = self.read_results()
        self.assertEqual([row["spec_id"] for row in (malformed, missing_spec, valid)],
                         ["line-1", "missing-spec", "line-3"])
        for row in (malformed, missing_spec):
            self.assertEqual((row["stage"], row["iteration"], row["status"]), ("input", "", "error"))
            self.assertTrue(row["feedback"])
            self.assertEqual(row["prompt"], "")
        self.assert_queries(valid, BRANCH_SQL)

    def test_model_errors_are_reported_without_a_second_prompt(self):
        self.write_input({"question": "A catalog records editions."}, {"question": "Record branches."})
        raw = "I am unable to supply the requested SQL."
        llm = Mock(spec=lambda messages: None, side_effect=[LLMResponse(raw, 20, 10, 30), LLMError("Offline")])

        counts = run_batch(self.source, self.output, llm)

        self.assertEqual(counts, {"records": 2, "generated": 0, "errors": 2})
        self.assertEqual(llm.call_count, 2)
        invalid_reply, request_failure = self.read_results()
        for row in (invalid_reply, request_failure):
            self.assertEqual((row["stage"], row["iteration"], row["status"]), ("schema", "1", "error"))
            self.assertTrue(row["feedback"])
        self.assertEqual(invalid_reply["model_response"], raw)
        self.assertEqual(invalid_reply["total_tokens"], "30")
        self.assertIn("Offline", request_failure["feedback"])

    def test_provider_batch_maps_out_of_order_responses_to_input_lines(self):
        first_spec = "Only a catalog of editions is required."
        second_spec = "Only a table of branches is required."
        self.write_input({"id": "same-id", "question": first_spec}, "{malformed",
                         {"id": "same-id", "question": second_spec})
        llm = LLMClient("openai/mock-model")

        def complete_batch(requests):
            self.assertEqual(len(requests), 2)
            responses = {}
            for key, messages in reversed(list(requests.items())):
                if first_spec in messages[0]["content"]:
                    self.assert_single_prompt(messages, first_spec)
                    responses[key] = LLMResponse(EDITION_SQL, 31, 24, 55)
                else:
                    self.assert_single_prompt(messages, second_spec)
                    responses[key] = LLMResponse(BRANCH_SQL, 31, 18, 49)
            return responses

        with (
            patch.object(llm, "batch_completion", return_value=Mock(side_effect=complete_batch)) as batch_method,
            patch.object(llm, "complete", side_effect=AssertionError("Caught a synchronous model request")),
        ):
            counts = run_batch(self.source, self.output, llm)

        batch_method.assert_called_once_with()
        batch_method.return_value.assert_called_once()
        self.assertEqual(counts, {"records": 3, "generated": 2, "errors": 1})
        edition_row, invalid_row, branch_row = self.read_results()
        self.assertEqual([(row["input_line"], row["status"]) for row in (edition_row, invalid_row, branch_row)],
                         [("1", "generated"), ("2", "error"), ("3", "generated")])
        self.assert_queries(edition_row, EDITION_SQL)
        self.assert_queries(branch_row, BRANCH_SQL)
        self.assertEqual((edition_row["total_tokens"], branch_row["total_tokens"]), ("55", "49"))

    def test_cli_uses_only_base_settings_and_writes_a_range_report(self):
        directory = self.source.parent
        script = directory / "run_pipeline.py"
        script.write_bytes(Path(launcher.__file__).read_bytes())
        (directory / ".env").write_text(
            "PIPELINE_INPUT_JSONL=specs.jsonl\n"
            "PIPELINE_SPEC_FIELD=requirements\n"
            "PIPELINE_ID_FIELD=record_id\n"
            "PIPELINE_BACKEND=ollama\n"
            "PIPELINE_MODEL=qwen3:8b\n"
            "PIPELINE_QWEN_THINKING=true\n"
            "PIPELINE_TIMEOUT_SECONDS=10\n"
            "PIPELINE_BASE_PROMPT=sql_prompt.txt\n",
            encoding="utf-8",
        )
        prompt = "Write only the SQLite CREATE TABLE statements."
        (directory / "sql_prompt.txt").write_text(prompt, encoding="utf-8")
        specification = "Record a branch ID."
        self.write_input(
            {"record_id": "skip", "requirements": "A catalog of editions."},
            "",
            {"record_id": "branch", "requirements": specification},
        )
        self.output = directory / "base-pipeline" / "results" / "qwen3-8b-te-2_2" / "results.csv"
        # Deliberately incomplete SQL demonstrates that the launcher only
        # saves the response and performs no SQL validation.
        sql = "CREATE TABLE Branch ("
        args = [str(script), "--pipeline", "base", "--start-index", "2", "--end-index", "2"]
        with (patch.object(sys, "argv", args), patch.object(LLMClient, "complete", return_value=LLMResponse(sql)) as complete,
              redirect_stdout(StringIO()), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exited):
            runpy.run_path(str(script), run_name="__main__")

        self.assertEqual(exited.exception.code, 0)
        complete.assert_called_once_with([{
            "role": "user", "content": f"{prompt}\n\nDatabase specification\n{specification}",
        }])
        row, = self.read_results()
        self.assertEqual((row["spec_id"], row["input_line"], row["status"]), ("branch", "3", "generated"))
        self.assert_queries(row, sql)


if __name__ == "__main__":
    unittest.main()
