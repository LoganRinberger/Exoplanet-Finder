import csv,hashlib,json,unittest
from pathlib import Path
import numpy as np
from train_consistent import load_net,stack
ROOT=Path(__file__).resolve().parent
class ConsistentTests(unittest.TestCase):
    def test_frozen_cohort_disjoint(self):
        p=ROOT/'results/consistent_cohort.csv'; self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),(p.parent/'consistent_cohort.sha256').read_text().split()[0])
        def read(file):
            with (ROOT/file).open() as f:return list(csv.DictReader(f))
        rows=read('results/consistent_cohort.csv'); ids={int(r['kepid']) for r in rows};self.assertEqual(len(ids),244)
        old={int(r['kepid']):r['split'] for r in read('results/split_manifest.csv')}
        prior={int(r['kepid']):r['split'] for r in read('results/multiquarter_cohort.csv')}
        reserved={int(r['kepid']) for r in read('results/blind_frozen_targets.csv')}|{11904151,3547091,11442793}
        self.assertEqual(ids&reserved,{3547091})
        self.assertEqual(next(r for r in rows if int(r["kepid"])==3547091)["partition"],"train")
        self.assertFalse({int(r["kepid"]) for r in rows if r["origin"]=="fresh"}&reserved)
        for r in rows:
            k=int(r['kepid'])
            if k in old:self.assertEqual((old[k],r['partition']),('train','train'))
            if k in prior:self.assertEqual((prior[k],r['partition']),('train','train'))
        fresh=[r for r in rows if r['origin']=='fresh']
        self.assertEqual({s:sum(r['partition']==s for r in fresh) for s in ('train','validation','test')},{'train':48,'validation':16,'test':32})
    def test_frozen_audit_subset(self):
        p=ROOT/'results/consistent_blind_audit.csv'; self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),(p.parent/'consistent_blind_audit.sha256').read_text().split()[0])
        with p.open() as f:r=list(csv.DictReader(f))
        self.assertEqual(len(r),8);self.assertTrue(all(x['partition']=='test' and x['origin']=='fresh' for x in r))
    def test_weight_and_preparation_hashes(self):
        p=ROOT/'results/consistent_cnn.npz'
        freeze=json.loads((p.parent/'consistent_weights_freeze.json').read_text())
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),freeze['weights_sha256'])
        with np.load(p.parent/'consistent_dataset.npz',allow_pickle=False) as d:
            split=d['split'];self.assertFalse(set(d['kepid'][split=='test'])&(set(freeze['train_hosts'])|set(freeze['validation_hosts'])))
            self.assertEqual(len(set(d['kepid'])),len(d['kepid']))
            self.assertTrue(np.all(np.isfinite(d['local_curve'])))
            self.assertEqual(d['global_curve'].shape[1],101);self.assertEqual(d['local_curve'].shape[1],41)
        load_net(p)
    def test_corrected_training_excludes_diagnostic(self):
        p=ROOT/"results/consistent_corrected_cnn.npz"
        freeze=json.loads((p.parent/"consistent_corrected_freeze.json").read_text())
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),freeze["weights_sha256"])
        self.assertFalse(set(freeze["train_hosts"])&{11904151,3547091,11442793})
        self.assertEqual(len(freeze["train_hosts"]),183)
        load_net(p)
