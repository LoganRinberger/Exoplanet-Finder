"""Test Ollama's native response adapter via the CLI with no local daemon."""
import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import agent_route as agent


def native_call(name, **arguments):
    return {"function": {"name": name, "arguments": arguments}}


class OllamaTests(unittest.TestCase):
    def replay(self, prompt, *calls, status=200):
        body = {"done": True, "message": {"tool_calls": list(calls)}}
        with patch.object(agent, "HTTPConnection") as local:
            conn = local.return_value
            conn.getresponse.return_value.status = status
            conn.getresponse.return_value.read.return_value = json.dumps(body).encode()
            with patch.dict(os.environ, {}, clear=True):
                with redirect_stdout(io.StringIO()) as output:
                    code = agent.main(["--provider", "ollama", prompt])
            local.assert_called_once_with("127.0.0.1", 11434, timeout=120)
            method, url, payload, headers = conn.request.call_args.args
            self.assertEqual((method, url), ("POST", "/api/chat"))
            self.assertNotIn("Authorization", headers)
            self.assertEqual(json.loads(payload)["model"], agent.OLLAMA_MODEL)
            conn.close.assert_called_once()
        return code, json.loads(output.getvalue())

    def test_lists_five_without_vetting_or_key(self):
        with patch.object(agent, "report", side_effect=AssertionError("don't vet")):
            code, result = self.replay("List KIC 4852528 signals; don't score.",
                                       native_call("catalog_lookup", query="KIC 4852528"))
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "listed")
        self.assertEqual(result["executed_tools"], ["catalog_lookup"])
        self.assertEqual(len(result["matches"]), 5)
        self.assertIsNone(result["score"])

    def test_ambiguous_vet_asks_for_koi_before_fits(self):
        with patch("prepare.target", side_effect=AssertionError("don't read FITS")):
            code, result = self.replay("Vet KIC 4852528.",
                                       native_call("vet_known_signal", query="KIC 4852528"))
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "ambiguous")
        self.assertIn("Which signal", result["detail"])
        self.assertEqual(len(result["matches"]), 5)
        self.assertIsNone(result["score"])

    def test_missing_model_fails_cleanly(self):
        _, result = self.replay("Vet KIC 4852528.", status=404)
        self.assertEqual(result["status"], "router_unavailable")
        self.assertEqual(result["executed_tools"], [])

    def test_multiple_and_zero_tool_calls_do_not_execute(self):
        call = native_call("catalog_lookup", query="KIC 4852528")
        for calls in ([], [call, call]):
            with self.subTest(calls=calls):
                _, result = self.replay("List KIC 4852528", *calls)
                self.assertEqual(result["status"], "invalid_route")
                self.assertEqual(result["executed_tools"], [])

    def test_cloud_tag_is_rejected_before_network(self):
        with patch.object(agent, "HTTPConnection") as local:
            with self.assertRaises(agent.RouterError):
                agent.choose_ollama("List KIC 4852528", "some-model:cloud")
        local.assert_not_called()
