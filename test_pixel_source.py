"""Tests of arithmetic and real saved replay, not classifier training."""
import json
import unittest
from pathlib import Path
import numpy as np
from pixel_source import compare_frames, analyze_tpf
from dashboard import page_with_pixels

ROOT=Path(__file__).resolve().parent

class PixelTests(unittest.TestCase):
    def fixture(self,events=8):
        period,epoch,duration=2.,0.,2.4
        t=(np.arange(events)[:,None]*period+np.arange(-.195,.2,.015)[None,:]).ravel()
        phase=(t-epoch-np.rint(t/period)*period)
        f=np.ones((len(t),2,3))*100+2*t[:,None,None]
        f[np.abs(phase)<=.05,0,2]-=8
        q=np.zeros(len(t),int)
        mask=np.array([[1,1,1],[1,0,1]],bool)
        return t,f,q,period,epoch,duration,mask

    def test_dip_recovers_pixel_and_linear_baseline(self):
        r=compare_frames(*self.fixture())
        self.assertEqual(r['events'],8)
        self.assertEqual((r['peak']['x'],r['peak']['y']),(2,0))
        self.assertAlmostEqual(r['difference'][0][2],8)
        self.assertAlmostEqual(r['difference'][0][0],0)
        self.assertIsNone(r['before'][1][1])

    def test_bad_quality_excludes_entire_cadences(self):
        t,f,q,p,e,d,m=self.fixture()
        q[np.abs(t-2*np.rint(t/2))<.06]=1
        r=compare_frames(t,f,q,p,e,d,m)
        self.assertEqual(r['status'],'insufficient_data')
        self.assertEqual(r['events'],0)

    def test_fewer_than_five_events_do_not_render(self):
        r=compare_frames(*self.fixture(4))
        self.assertEqual(r['status'],'insufficient_data')
        self.assertNotIn('difference',r)

    def test_overlap_and_nonfinite_rejected(self):
        t,f,q,p,e,d,m=self.fixture()
        for invalid in [float('nan'),-1,30]:
            with self.assertRaises(ValueError):
                compare_frames(t,f,q,p,e,invalid,m)

    def test_all_missing_pixels_rejected(self):
        t,f,q,p,e,d,m=self.fixture()
        with self.assertRaises(ValueError):
            compare_frames(t,f,q,p,e,d,np.zeros_like(m))

    def test_real_archive_source_and_numeric_replay(self):
        s=json.loads((ROOT/'results/pixel_replay.json').read_text())
        d=s['7120108']['quarters']['15']
        self.assertEqual(d['events'],73)
        self.assertLess(d['peak']['distance_pixels'],.2)
        other=s['3124598']['quarters']['15']
        self.assertGreater(other['peak']['distance_pixels'],2)
        self.assertTrue(s['4757331']['quarters']['14']['status']=='unavailable')
        for group in s.values():
            for r in group['quarters'].values():
                if r['status']=='measured':
                    self.assertEqual(len(r['sha256']),64)
                    self.assertEqual(r['shape'],[len(r['difference']),len(r['difference'][0])])
                    self.assertEqual(len(r['hdu_checksum_results']),3)
                    source=ROOT/'tpf'/r['filename']
                    if source.exists():
                        rebuilt=analyze_tpf(source,r['period_days'],r['epoch_bkjd'],r['duration_hours'])
                        self.assertEqual(rebuilt['sha256'],r['sha256'])
                        self.assertEqual(rebuilt['difference'],r['difference'])
                        self.assertEqual(rebuilt['peak'],r['peak'])

    def test_snapshot_embedded_no_provider(self):
        s=page_with_pixels()
        self.assertIn('id="pixel-replay" type="application/json">{"',s)
        self.assertIn('Source verification',s)
        self.assertIn('openPixelCandidate',s)
        self.assertIn('drawPixelMap(r,key,key==="difference"?-dmax:min,key==="difference"?dmax:max,readout)',s)

if __name__=='__main__':
    unittest.main()
