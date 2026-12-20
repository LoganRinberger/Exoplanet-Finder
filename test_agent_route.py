"""Offline tool execution tests; mocked provider output is not an LLM evaluation."""
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import agent_route as agent
from vet_signal import report


def call(tool, **arguments):
    return {"type": "function_call", "name": tool, "arguments": json.dumps(arguments)}


def replay(prompt, tool, **arguments):
    return agent.run(prompt, lambda _: [call(tool, **arguments)])


class RouterTests(unittest.TestCase):
    def test_lookup_only_returns_five_without_accessing_vetter(self):
        with patch("agent_route.report", side_effect=AssertionError("no scoring")):
            result = replay("List KIC 4852528 signals; don't score.",
                            "catalog_lookup", query="KIC 4852528")
        self.assertEqual(result["status"], "listed")
        self.assertEqual(len(result["matches"]), 5)
        self.assertEqual(result["executed_tools"], ["catalog_lookup"])
        self.assertIsNone(result["score"])
        self.assertEqual(report("KIC 4852528")["status"], "ambiguous")

    def test_ambiguous_vetting_asks_without_touching_fits(self):
        with patch("prepare.target", side_effect=AssertionError("no FITS reads")):
            result = replay("Vet KIC 4852528.", "vet_known_signal", query="KIC 4852528")
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["matches"]), 5)
        self.assertIn("Which signal", result["detail"])
        self.assertIsNone(result["score"])

    def test_eclipse_score_and_archive_label_are_preserved(self):
        result = replay("Vet K01177.01.", "vet_known_signal", query="K01177.01")
        self.assertEqual(result["status"], "scored")
        self.assertEqual(result["archive"]["disposition"], "FALSE POSITIVE")
        self.assertIs(result["archive"]["stellar_eclipse_flag"], True)
        self.assertAlmostEqual(result["score"], 0.635397, places=5)
        self.assertEqual(result["score"], report("K01177.01")["score"])

    def test_offline_cache_miss_does_not_download(self):
        with patch("prepare.urlopen", side_effect=AssertionError("no downloads")):
            result = replay("Vet K00831.01.", "vet_known_signal", query="K00831.01")
        self.assertEqual(result["status"], "missing_local_fits")
        self.assertIsNone(result["score"])

    def test_unsupported_search_runs_no_tool(self):
        result = replay("Search blindly for new planets.", "no_action", reason="unsupported")
        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(result["executed_tools"], [])

    def test_cli_flag_blocks_wrong_model_choice(self):
        with patch("agent_route.report", side_effect=AssertionError("no scoring")):
            with redirect_stdout(io.StringIO()) as out:
                status = agent.main(["List KIC 4852528", "--lookup-only"],
                                    lambda _: [call("vet_known_signal", query="KIC 4852528")])
        self.assertEqual(status, 2)
        result = json.loads(out.getvalue())
        self.assertEqual(result["status"], "blocked_by_lookup_only")
        self.assertEqual(result["executed_tools"], [])

    def test_rejects_unknown_malformed_invented_and_multiple_actions(self):
        cases = [
            [call("shell", query="K01177.01")],
            [{"name": "catalog_lookup", "arguments": "{"}],
            [call("catalog_lookup", query="K01177")],
            [call("catalog_lookup", query="K00831.01")],
            [call("catalog_lookup", query="K01177.01")] * 2,
        ]
        for calls in cases:
            with self.subTest(calls=calls):
                result = agent.run("List K01177.01", lambda _: calls)
                self.assertEqual(result["status"], "invalid_route")
                self.assertEqual(result["executed_tools"], [])

    def test_provider_outage_runs_no_tool(self):
        def unavailable(_):
            raise agent.RouterError("unavailable")
        result = agent.run("Vet K01177.01", unavailable)
        self.assertEqual(result["status"], "router_unavailable")
        self.assertEqual(result["executed_tools"], [])

    def test_responses_api_shape_through_cli(self):
        choice = call("catalog_lookup", query="KIC 4852528")
        fixture = {"status": "completed", "output": [{"type": "reasoning"}, choice]}
        with patch.dict("os.environ", {"OPENAI_API_KEY": "fixture"}):
            with patch("agent_route.urlopen", return_value=io.StringIO(json.dumps(fixture))) as api:
                with redirect_stdout(io.StringIO()) as out:
                    code = agent.main(["List KIC 4852528 signals; don't score.",
                                       "--model", "test-model"])
        request = api.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(request.full_url, agent.ENDPOINT)
        self.assertEqual(payload["model"], "test-model")
        self.assertFalse(payload["store"])
        self.assertFalse(payload["parallel_tool_calls"])
        self.assertEqual(len(payload["tools"]), 3)
        result = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "listed")
        self.assertEqual(len(result["matches"]), 5)
