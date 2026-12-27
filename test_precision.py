import csv,hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from precision_features import event_differences,odd_even,measure
from precision_policy import cutoff_policy,decision,summarize
from precision_search import search
from dashboard import analyze
ROOT=Path(__file__).resolve().parent
class PrecisionTests(unittest.TestCase):
    def test_frozen_independent_hosts(self):
        p=ROOT/'results/precision_cohort.csv'
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),(p.parent/'precision_cohort.sha256').read_text().split()[0])
        def read(name):
            with (ROOT/name).open() as f:return list(csv.DictReader(f))
        r=read('results/precision_cohort.csv')
        prior=set()
        for f in ('results/split_manifest.csv','results/multiquarter_cohort.csv','results/consistent_cohort.csv','results/blind_frozen_targets.csv','cache/showcase.csv','results/exclusions.csv','results/first_fetch_exclusions.csv'):prior.update(int(x['kepid']) for x in read(f))
        ids={int(x['kepid']) for x in r}
        self.assertEqual(len(ids),144);self.assertFalse(ids&(prior|{11904151,3547091,11442793}))
        self.assertEqual({s:sum(x['split']==s for x in r) for s in ('train','calibration','test')},{'train':72,'calibration':36,'test':36})
    def test_depth_and_odd_even(self):
        # Numeric unit-test fixture, never used as training or scientific evaluation.
        t=np.arange(0,20,.02);q=np.full(len(t),14);p=1.;d=.12
        cyc=np.rint(t/p).astype(int);phase=(t+.5)%1-.5
        y=np.zeros_like(t);y[np.abs(phase)<=d/2]=-np.where(cyc[np.abs(phase)<=d/2]%2,.03,.01)
        events=event_differences(t,y,q,p,0,d)
        self.assertGreater(len(events),10);self.assertGreater(odd_even(events),5.)
    def test_cutoff_calibration_and_review(self):
        s=[.1,.2,.3,.8,.9,.95];l=[0,0,1,0,1,1];eligible=[True]*6
        p=cutoff_policy(s,l,eligible)
        self.assertEqual(decision(.8,p),'needs_review')
        self.assertEqual(decision(.95,p),'promising_candidate')
        self.assertEqual(decision(.95,p,eligible=False),'needs_review')
        self.assertEqual(decision(.1,p),'likely_false_positive')
        self.assertEqual(decision(None,p),'needs_review')
        blocked=cutoff_policy(s,l,[False]*6);self.assertIsNone(blocked['high'])
    def test_missing_local_data_never_classified(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=measure(11904151,Path(tmp),.83749,170.,1.5/24)
        self.assertEqual(r['status'],'insufficient_quarters')
    def test_real_demo_feature_contract(self):
        r=measure(11904151,ROOT/'cache',.8374944540797806,170.123,1.5/24)
        self.assertEqual(r['status'],'measured');self.assertEqual(len(r['features']),12)
        self.assertGreaterEqual(len(r['centroid_checks']),2)
    def test_model_and_cutoffs_frozen_no_overlap(self):
        p=ROOT/'results/precision_vetter.json'
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),(p.parent/'precision_model.sha256').read_text().split()[0])
        m=json.loads(p.read_text());r=json.loads((p.parent/'precision_evaluation.json').read_text())
        tests={x['kepid'] for x in r['test']['rows']}
        self.assertFalse(tests&(set(m['training_hosts'])|set(m['calibration_hosts'])))
        self.assertFalse(set(m['training_hosts'])&set(m['calibration_hosts']))
        for key in ('cnn_calibrated','hybrid_calibrated'):
            rows=r['calibration']['rows']
            self.assertFalse(any(x['label']==0 and x[key]=='promising_candidate' for x in rows))
            self.assertFalse(any(x['label']==1 and x[key]=='likely_false_positive' for x in rows))
    def test_dashboard_precision_is_opt_in(self):
        with patch('dashboard.select_signal',side_effect=AssertionError('no catalog')),patch('precision_search.search',return_value={'status':'searched'}) as mock:
            self.assertEqual(analyze('precision','11904151')['status'],'searched');self.assertTrue(mock.call_args.kwargs['include_series'])
    def test_search_missing_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=search(11904151,Path(tmp))
        self.assertEqual(r['status'],'missing_local_fits');self.assertEqual(r['candidates'],[])
