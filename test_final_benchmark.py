import unittest
import numpy as np
from score_final_benchmark import match
class BenchmarkMatchTests(unittest.TestCase):
    def test_matches_and_aliases(self):
        r={'koi_period':'2','koi_time0bk':'100','koi_duration':'3'}
        t=np.linspace(100,380,10000)
        def c(p,e=100,screen='screened_in'):return dict(period_days=p,epoch_bkjd=e,duration_hours=3,screen_status=screen)
        self.assertEqual(match(r,c(2.00001),t),'exact')
        self.assertEqual(match(r,c(1),t),'half_period')
        self.assertEqual(match(r,c(4),t),'double_period')
        self.assertEqual(match(r,c(2,100.8),t),'no_match')
        self.assertEqual(match(r,c(2.01),t),'no_match')
        self.assertEqual(match(r,c(2,screen='below_screen'),t),'below_screen')
    def test_no_short_baseline_claim(self):
        r={'koi_period':'12','koi_time0bk':'100','koi_duration':'3'}
        c=dict(period_days=12,epoch_bkjd=100,duration_hours=3,screen_status='screened_in')
        self.assertEqual(match(r,c,[100,110]),'no_match')
if __name__=='__main__':unittest.main()
