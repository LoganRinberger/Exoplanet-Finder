import csv, hashlib, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from multiquarter import flatten_segments,read_quarters,search
from dashboard import analyze
ROOT=Path(__file__).resolve().parent
class MultiQuarterTests(unittest.TestCase):
    def test_local_median_leaves_negative_dip_and_gap(self):
        t=np.r_[np.linspace(0,8,401),np.linspace(20,28,401)]
        y=np.r_[np.ones(401),np.full(401,2.)]
        y[200]=.99
        f=flatten_segments(t,y)
        self.assertAlmostEqual(f[200],-.01)
        self.assertAlmostEqual(f[400],0)
        self.assertAlmostEqual(f[401],0)
    def test_three_real_quarters_catalog_not_needed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for p in (ROOT/'cache').glob('kplr011904151-*_llc.fits'):
                shutil.copyfile(p,d/p.name)
            data,src,missing=read_quarters(11904151,d)
            self.assertEqual([x['quarter'] for x in src],[13,14,15])
            self.assertFalse(missing);self.assertGreater(np.ptp(data[0]),250)
            self.assertTrue(np.all(np.diff(data[0])>0))
            self.assertGreater(len(data[0]),10000)
            r=search(11904151,d,ROOT/'results/multiquarter_cnn.npz',count=1)
            self.assertEqual(r['status'],'searched')
            self.assertAlmostEqual(r['candidates'][0]['period_days'],.83749,places=4)
            self.assertEqual(len(r['candidates'][0]['quarter_checks']),3)
    def test_no_silent_single_quarter_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=ROOT/'cache/kplr011904151-2012277125453_llc.fits';shutil.copyfile(p,Path(tmp)/p.name)
            r=search(11904151,Path(tmp))
            self.assertEqual(r['status'],'insufficient_quarters')
            self.assertEqual(r['quarters_used'],[14]);self.assertEqual(r['candidates'],[])
    def test_missing_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=search(11904151,Path(tmp))
            self.assertEqual(r['status'],'missing_local_fits')
            self.assertEqual(len(r['missing_quarters']),3)
    def test_cohort_frozen_and_disjoint(self):
        p=ROOT/'results/multiquarter_cohort.csv'
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),(p.parent/'multiquarter_cohort.sha256').read_text().split()[0])
        with p.open() as f: rows=list(csv.DictReader(f))
        with (ROOT/'results/split_manifest.csv').open() as f: used={int(r['kepid']) for r in csv.DictReader(f)}
        with (ROOT/'results/blind_frozen_targets.csv').open() as f: used|={int(r['kepid']) for r in csv.DictReader(f)}
        ids={int(r['kepid']) for r in rows}
        self.assertEqual(len(ids),48);self.assertFalse(ids&(used|{11904151,3547091,11442793}))
        self.assertEqual({s:sum(r['split']==s for r in rows) for s in ['train','validation','test']},{'train':24,'validation':8,'test':16})
    def test_dashboard_multi_bypasses_catalog(self):
        with patch('dashboard.select_signal',side_effect=AssertionError('no catalog')),patch('multiquarter.search',return_value={'status':'searched'}) as mocked:
            self.assertEqual(analyze('multi','11904151')['status'],'searched')
            self.assertTrue(mocked.call_args.kwargs['include_series'])
