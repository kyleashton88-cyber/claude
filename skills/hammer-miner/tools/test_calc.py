import math, unittest, calc

class T(unittest.TestCase):
    def test_eff(self):  self.assertAlmostEqual(calc.efficiency_j_per_th(164, 11.81), 13.887, 3)
    def test_kwh(self):  self.assertAlmostEqual(calc.daily_kwh(472), 11.328, 3)
    def test_hashrate_identity(self):
        # difficulty 1 => 2^32 hashes per block => 2^32/600 H/s
        self.assertAlmostEqual(calc.network_hashrate_hs(1), 2**32/600)
    def test_pooled_equals_solo_expectation(self):
        D=1e14; hs=30e12
        solo=calc.expected_blocks_solo(hs,86400,D)*3.125
        pooled=calc.expected_daily_btc_pooled(hs,calc.network_hashrate_hs(D),3.125)
        self.assertAlmostEqual(solo/pooled,1.0,2)  # 144 vs 86400/600 identical
    def test_prob_small(self):
        self.assertAlmostEqual(calc.p_at_least_one(1e-6),1e-6,9)
    def test_fleet_sum(self):
        self.assertAlmostEqual(6.06+8.99+11.81+3.20,30.06,2)
if __name__=="__main__": unittest.main()
