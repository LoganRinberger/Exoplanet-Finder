"""Dashboard reads only local inputs and keeps score and archive label separate."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from dashboard import analyze, export_replay
from vet_signal import report


class DashboardTests(unittest.TestCase):
    def test_list_never_calls_vetter(self):
        with patch("dashboard.report", side_effect=AssertionError("vet not allowed")):
            r = analyze("list", "KIC 4852528")
        self.assertEqual(len(r["matches"]), 5)
        self.assertIsNone(r["score"])

    def test_ambiguous_does_not_read_fits(self):
        with patch("prepare.target", side_effect=AssertionError("FITS not allowed")):
            r = analyze("vet", "KIC 4852528")
        self.assertEqual(r["status"], "ambiguous")
        self.assertNotIn("curves", r)

    def test_both_cached_observations_and_cache_miss_need_no_network(self):
        with patch("prepare.urlopen", side_effect=AssertionError("network not allowed")):
            planet = analyze("vet", "Kepler-10 b")
            eclipse = analyze("vet", "K01177.01")
            missing = analyze("vet", "K00831.01")
        self.assertAlmostEqual(planet["score"], .615, places=3)
        self.assertAlmostEqual(eclipse["score"], .635, places=3)
        self.assertTrue(eclipse["archive"]["stellar_eclipse_flag"])
        self.assertEqual(len(planet["curves"]["global"]), 101)
        self.assertEqual(len(planet["curves"]["local"]), 41)
        self.assertEqual(missing["status"], "missing_local_fits")
        self.assertIsNone(missing["score"])

    def test_curves_are_opt_in_for_existing_cli(self):
        self.assertNotIn("curves", report("Kepler-10 b"))

    def test_replay_export_has_saved_results(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "replay.html"
            with patch('dashboard.SEARCH_EXAMPLES', ()):
                export_replay(path)
            content = path.read_text(encoding="utf-8")
        self.assertIn('"status": "scored"', content)
        self.assertIn('"status": "ambiguous"', content)

    def test_invalid_input(self):
        for action, query in (("list", " "), ("invalid", "Kepler-10 b"), ("vet", "x"*101)):
            with self.subTest(action=action, query=query), self.assertRaises(ValueError):
                analyze(action, query)
