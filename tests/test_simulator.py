import unittest
from src.simulator import simulate, swap_cost, choose_swaps
from collections import Counter

C = dict(capacity=1, local_ns=100, remote_ns=300, page_bytes=100, bandwidth_GBs=10, fixed_ns=5, epoch=4, horizon=2, margin=1.25, min_gap=1, cooldown=2)

class ModelTests(unittest.TestCase):
    def test_static(self):
        r, _, _ = simulate([0,1,0,1], C, 'static', 2)
        self.assertEqual((r['local_hits'], r['total_ns'], r['swaps']), (2,800,0))
    def test_swap_and_cost(self):
        r, e, h = simulate([1]*8, C, 'count', 2)
        self.assertEqual(swap_cost(C),30)
        self.assertEqual((r['local_hits'],r['swaps'],r['page_moves'],r['migration_bytes']), (4,1,2,200))
        self.assertEqual(r['total_ns'],1630)
        self.assertEqual(r['max_ns'],330)
        self.assertEqual(sum(k*v for k,v in h),1630)
        self.assertEqual(sum(x['accesses'] for x in e),8)
    def test_expensive_rejected(self):
        c = dict(C, page_bytes=1000000)
        r,_,_ = simulate([1]*8, c, 'adaptive', 2)
        self.assertEqual(r['swaps'],0)
    def test_cooldown(self):
        self.assertEqual(choose_swaps({0},Counter({1:4}),{0:0},1,C,'adaptive'),[])
        self.assertEqual(choose_swaps({0},Counter({1:4}),{0:0},2,C,'adaptive'),[(1,0)])
    def test_full_local(self):
        r,_,_ = simulate([0,1]*4,dict(C,capacity=2),'count',2)
        self.assertEqual((r['local_hits'],r['total_ns'],r['swaps']),(8,800,0))
    def test_no_useless_final_migration(self):
        r,_,_ = simulate([1]*4,C,'count',2)
        self.assertEqual(r['swaps'],0)
    def test_adaptive_cheap(self):
        r,_,_ = simulate([1]*8,C,'adaptive',2)
        self.assertEqual(r['swaps'],1)
    def test_tie(self):
        r,_,_ = simulate([0,1]*4,C,'count',2)
        self.assertEqual(r['swaps'],0)

if __name__ == '__main__': unittest.main()
