"""Replay the two bundled observations and a logged offline cache miss."""
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_signal import report


class WorkflowTests(unittest.TestCase):
    def test_kepler10_alias_replays_known_signal(self):
        result = report("Kepler-10 b")
        self.assertEqual(result["status"], "scored")
        self.assertEqual(result["archive"]["kepid"], 11904151)
        self.assertEqual(result["archive"]["disposition"], "CONFIRMED")
        self.assertAlmostEqual(result["score"], 0.615, places=3)
        self.assertIn("archive.stsci.edu", result["evidence"]["mast"])
        self.assertEqual(len(result["weights_sha256"]), 64)

    def test_eclipse_catalog_label_is_separate(self):
        result = report("K01177.01")
        self.assertEqual(result["status"], "scored")
        self.assertEqual(result["archive"]["disposition"], "FALSE POSITIVE")
        self.assertIs(result["archive"]["stellar_eclipse_flag"], True)
        self.assertIn("uncalibrated", result["scope"])

    def test_real_cache_miss_stops_before_scoring_without_network(self):
        with patch("prepare.urlopen", side_effect=AssertionError("no network allowed")):
            result = report("K00831.01")
        self.assertEqual(result["status"], "missing_local_fits")
        self.assertIsNone(result["score"])
        self.assertNotIn("evidence", result)

    def test_unknown_query_never_scores(self):
        result = report("not a catalog target")
        self.assertEqual(result["status"], "not_in_snapshot")
        self.assertIsNone(result["score"])

    def test_missing_weights_does_not_change_archive_disposition(self):
        result = report("Kepler-10 b", weights=Path("results/no-such-model.npz"))
        self.assertEqual(result["status"], "model_unavailable")
        self.assertIsNone(result["score"])
        self.assertEqual(result["archive"]["disposition"], "CONFIRMED")

    def test_ambiguous_match_stops_before_analysis(self):
        result = report("KIC 4852528")
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["matches"]), 5)
        self.assertIsNone(result["score"])


if __name__ == "__main__":
    unittest.main()
