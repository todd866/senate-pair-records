import unittest
from itertools import combinations_with_replacement,combinations
from pair_audit import audit,compare,witness


def margins(xs):
    return (len(xs),*(sum((r&m)==m for r in xs) for m in (1,2,4,3,5,6)))


class PairAudit(unittest.TestCase):
    def test_exact(self):
        totals={}
        for xs in combinations_with_replacement(range(8),6):
            totals.setdefault(margins(xs),set()).add(xs.count(7))
        for x,values in totals.items():
            lo,hi=audit(*x)[0]
            self.assertEqual(set(range(lo,hi+1)),values)
        with self.assertRaises(ValueError):
            audit(2,1,1,1,1,1,0)

    def test_witness(self):
        for xs in combinations_with_replacement(range(16),5):
            obs=tuple(sum((r&m)==m for r in xs) for m in (8,9,10,12))
            result=witness(margins(xs),obs)
            if result is not None:
                self.assertEqual(result,sum((x&7)==7 for x in xs))
        self.assertEqual(witness((32,13,13,13,11,11,11),(11,11,9,11)),9)

    def test_criterion(self):
        small=[margins(xs) for xs in combinations_with_replacement(range(8),3)]
        for x,y in combinations(small,2):
            d=compare(x,y)
            self.assertEqual(d["separate"]==d["pooled"],bool(d["common_odd"] and d["common_even"]))
