"""Tests for the timing-blind search, including real downloaded Kepler series."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from search_transits import (search, parse_kic, detrend, frequency_grid, read_star,
                             scan, MIN_SNR)
from dashboard import analyze

class BlindSearchTests(unittest.TestCase):
    def test_star_id_input(self):
        self.assertEqual(parse_kic("KIC 11904151"),11904151)
        for bad in ("Kepler-10 b","../file","-1",""):
            with self.assertRaises(ValueError): parse_kic(bad)

    def test_missing_cache_stops_without_download(self):
        with tempfile.TemporaryDirectory() as tmp, patch("search_transits.fetch",side_effect=AssertionError("no network")):
            r=search("11904151",Path(tmp))
        self.assertEqual(r["status"],"missing_local_fits")
        self.assertEqual(r["candidates"],[])

    def test_dashboard_search_bypasses_catalog(self):
        with patch("dashboard.select_signal",side_effect=AssertionError("no catalog")), patch("search_transits.search",return_value={"status":"searched"}) as mock:
            self.assertEqual(analyze("search","11904151")["status"],"searched")
            self.assertTrue(mock.call_args.kwargs["include_series"])
            self.assertNotIn("download",mock.call_args.kwargs)

    def test_real_known_planet_without_catalog_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache=Path(tmp)
            # Copy only the original FITS. No CSV files are present.
            source=Path("cache/kplr011904151-2012277125453_llc.fits")
            (cache/source.name).write_bytes(source.read_bytes())
            with patch("search_transits.fetch",side_effect=AssertionError("no network")):
                r=search(11904151,cache,Path("results/transit_cnn.npz"),count=1,include_series=True)
        self.assertEqual(r["status"],"searched")
        c=r["candidates"][0]
        self.assertAlmostEqual(c["period_days"],.83749,places=3)
        self.assertEqual(c["screen_status"],"screened_in")
        self.assertEqual(c["cnn_status"],"scored")
        self.assertEqual(len(c["curves"]["local"]),41)
        self.assertEqual(len(r["series"]["time_bkjd"]),r["samples"])

    def test_detrend_constant_and_frequency_grid(self):
        t=np.linspace(0,90,1000)
        np.testing.assert_allclose(detrend(t,np.ones_like(t)),0)
        periods=frequency_grid(.4,1.,90)
        self.assertAlmostEqual(min(periods),.4)
        self.assertAlmostEqual(max(periods),1.)

    def test_frozen_targets_disjoint_and_real(self):
        chosen=[int(r["kepid"]) for r in csv.DictReader(open("results/blind_frozen_targets.csv"))]
        used={int(r["kepid"]) for r in csv.DictReader(open("results/split_manifest.csv"))}
        self.assertEqual(len(set(chosen)),6)
        self.assertFalse(set(chosen)&(used|{11904151,3547091,11442793}))
        for kic in chosen:
            t, y, url, sha=read_star(kic,Path("cache"))
            self.assertGreater(len(t),500)
            self.assertIn("archive.stsci.edu",url)
            self.assertEqual(len(sha),64)

    def test_low_strength_has_no_cnn_score(self):
        t=np.linspace(0,90,1000);y=np.ones_like(t)
        trial={"period":2.,"transit_time":3.,"duration":.1,"depth":1e-7,"depth_snr":MIN_SNR-1}
        with patch("search_transits.strongest",return_value=trial), patch("search_transits.cnn_score",side_effect=AssertionError("no CNN")):
            _,out=scan(t,y,Path("weights"))
        self.assertEqual(out[0]["screen_status"],"below_screen")
        self.assertIsNone(out[0]["cnn_score"])
