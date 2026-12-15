"""Deterministic unit checks of the numerical pipeline (not science evidence)."""
import unittest
import numpy as np
from prepare import fold, bin_view, preprocess, select_rows

class PipelineTests(unittest.TestCase):
    def test_fold_repeats_and_centers(self):
        np.testing.assert_allclose(fold(np.array([1.5,3.5,5.5,6.0]),2,1.5),[0,0,0,.5])
        with self.assertRaises(ValueError):fold(np.array([1.0]),0,1)
    def test_binning_rejects_missing_coverage(self):
        with self.assertRaisesRegex(ValueError,'coverage'):
            bin_view(np.zeros(50),np.ones(50),-.5,.5,11)
    def test_windows_preserve_a_centered_dip(self):
        t=np.linspace(0,28,5000)
        pretty=np.where(abs(fold(t,2,1))<.05, .998, 1.)
        g,l,n,_,_=preprocess(t,pretty,2,1,.1)
        self.assertEqual((g.size,l.size),(101,41))
        self.assertAlmostEqual(l[20],-.002)
        self.assertAlmostEqual(l[0],0)
        self.assertGreater(n,0)
    def test_reserve_and_dedupe_hosts(self):
        rows=[{'kepid':k,'kepoi_name':f'{k}.01','koi_period':2,'koi_time0bk':1,
               'koi_duration':1,'koi_disposition':'CONFIRMED' if k%2 else 'FALSE POSITIVE'} for k in range(20)]
        result=select_rows(rows+rows, {0,1}, 20)
        self.assertEqual(len(result),8)
        self.assertEqual(len(result),len({r['kepid'] for r in result}))
        self.assertTrue({0,1}.isdisjoint({r['kepid'] for r in result}))

class CNNTests(unittest.TestCase):
    def test_gradients(self):
        from numpy_cnn import TinyCNN,bce
        rng=np.random.default_rng(42)
        g,l=rng.normal(size=(4,101)),rng.normal(size=(4,41))
        y=np.array([1,0,1,0]); w=np.ones(4)
        net=TinyCNN()
        analytical=net.gradients(g,l,y,w)
        eps=1e-6
        for k,idx in [('wg',(1,3)),('wl',(2,1)),('dense',(0,3)),('out',(1,)),('bo',(0,))]:
            x=net.params[k]; original=x[idx]
            x[idx]=original+eps
            up=bce(net.forward(g,l),y,w)
            x[idx]=original-eps
            down=bce(net.forward(g,l),y,w)
            x[idx]=original
            self.assertAlmostEqual((up-down)/(2*eps),analytical[k][idx],places=6)

if __name__=='__main__':
    unittest.main()
