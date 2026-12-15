"""Brute-force checks based on complete allocations and pair totals."""
from collections import Counter
from itertools import combinations, product
from math import comb
import unittest

from agenda_windows import aggregate, compare, strata, ways
from test_vote_windows import bounds
from vote_windows import block


def schedule(keys):
    """Independent reference. Test each subset of roll positions against the rules."""
    half = len(keys)//2
    keys = [k or str(i)+'_unlabeled' for i,k in enumerate(keys)]
    total,early = Counter(keys),Counter(keys[:half])
    cross = {k for k in total if 0 < early[k] < total[k]}
    counts = Counter(total[k] for k in early if k not in cross)
    for a in combinations(range(len(keys)),half):
        left = Counter(keys[i] for i in a)
        if not all(left[k]==early[k] for k in cross):
            continue
        if any(left[k] not in (0,total[k]) for k in total if k not in cross):
            continue
        if counts != Counter(total[k] for k in left if k not in cross):
            continue
        changed = {keys[i] for i in range(len(keys)) if (i in a)!=(i<half)}
        yield a,changed.isdisjoint(cross),changed.issubset(cross)


def rows(xs):
    return [{k:1 if x & k else 6 for k in (1,2,4)} for x in xs]


def width(xs):
    lo,hi=bounds(xs)
    return hi-lo


class AgendaTest(unittest.TestCase):
    def test_direct_enumeration(self):
        for keys in ['aaaabbbb','aaaababb','abcbdeac','abcddcba','aabbccdd',
                     ['']*8,'abbbbabababb','abccdbbeefgh','abbccadddeef']:
            design=list(schedule(keys))
            for xs in [list(range(8))*2,[0,3,5,6,7,0,3,1,4,2,3,4],[0,0,0,7]*3]:
                xs=xs[:len(keys)]
                main=compare(rows(xs),keys)
                sums=[0,0,0]
                for split,w,z in design:
                    a,b=([x for j,x in enumerate(xs) if (j in split)==t] for t in (True,False))
                    val=width(a)+width(b)
                    for j,include in enumerate((w,z,True)):
                        sums[j]+=include*val
                self.assertEqual(main[6:8],(sum(w for _,w,_ in design),sum(z for _,_,z in design)))
                self.assertEqual(main[6]*main[7],len(design))
                self.assertEqual(main[8:],tuple(sums))
                self.assertEqual(main[2],width(xs))
                self.assertEqual(main[3],width(xs[:len(xs)//2])+width(xs[len(xs)//2:]))

    def test_unrestricted_and_fixed(self):
        data=rows(list(range(8))*4)
        for row in data:
            row[5]=row[1]
            row[6]=row[2]
        data[-1][6]=9
        unrestricted=block(data)
        for keys in [['']*32,['same']*32]:
            result=compare(data,keys)
            self.assertEqual(result[:4],(comb(4,3),unrestricted[1],*unrestricted[4:6]))
            self.assertEqual(result[-1],unrestricted[-1])
            self.assertEqual(result[6]*result[7],comb(32,16))
        frozen=compare(data,['a']*16+['b']*15+['c'])
        self.assertEqual(frozen[4:8],(0,0,1,1))
        self.assertEqual(frozen[-3:],(frozen[3],)*3)

    def test_all_label_shapes(self):
        for keys in product('ab ',repeat=6):
            keys=[k.strip() for k in keys]
            self.assertEqual(len(list(schedule(keys))),ways(sum(strata(keys),())))

    def test_per_block_weights(self):
        blocks=[dict(pooled=3,dated=2,ways_whole=k,ways_within=1,
                     whole_sum=k*i,within_sum=2,both_sum=k*i) for k,i in ((1,2),(3,1))]
        self.assertEqual(aggregate(blocks),[6,4,3,4,3])

    def test_invalid_block(self):
        for k in (0,3,34):
            with self.assertRaises(ValueError):
                compare([{}]*k,['']*k)
        with self.assertRaises(ValueError):
            compare([{}]*2,['']*4)
