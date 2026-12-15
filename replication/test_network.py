from collections import Counter
from itertools import combinations_with_replacement,combinations,product
import unittest
from reconstruct import peel
from displacement import moves


def table(xs):
    return tuple(tuple(sum(x[i]*x[j] for x in xs) for j in range(5)) for i in range(5))


class Checks(unittest.TestCase):
    def test_every_history(self):
        # Exhaust all 3,876 multisets of four binary votes by four members.
        words=[(1,*x) for x in product((0,1),repeat=4)]
        history={}
        for xs in combinations_with_replacement(words,4):
            key=table(xs)
            if key not in history:
                history[key]=Counter(peel(key))
            self.assertFalse(history[key]-Counter(xs))
        parity=[x for x in words if (sum(x[1:4])%2==0 and not x[4])]
        self.assertFalse(history[table(parity)])
        self.assertTrue(any(sum(y.values())==4 for y in history.values()))

    def test_distances(self):
        for keys in ("ABACDDEC","ABBACCDD","AAAAAABB","ABBACBCD","ABCDEFGH"):
            counts=[0]*17
            for trial in combinations(range(8),4):
                def sig(seq):
                    out=[]
                    for name in sorted(set(keys)):
                        k=keys.count(name)
                        j=sum(keys[i]==name for i in seq)
                        out.append((k,j,name if 0<j<k else ''))
                    return sorted(out)
                if sig(trial)==sig(range(4)):
                    counts[sum(i>=4 for i in trial)]+=1
            self.assertEqual(moves(keys),counts)
