"""Small exact checks for the Senate archive calculation."""
import unittest
from itertools import combinations, combinations_with_replacement
from math import comb
from vote_windows import member_id, block, cells, minimum_sum, span, split_span


def bounds(xs):
    a, b, c, ab, ac, bc = [sum((x & m) == m for x in xs) for m in (1, 2, 4, 3, 5, 6)]
    return max(0, ab+ac-a, ab+bc-b, ac+bc-c), min(ab, ac, bc, len(xs)+ab+ac+bc-a-b-c)


def parts_of(xs):
    data = [sum(bool(x & m) << j for j, x in enumerate(xs)) for m in (1, 2, 4)]
    return cells(*data, (1 << len(xs))-1)


class ArchiveTest(unittest.TestCase):
    def test_integral_identifiers(self):
        self.assertEqual(member_id("14009.0"),member_id("14009"))
        for x in ("", "14009.5", "1e4", "NaN"):
            with self.assertRaises(ValueError):
                member_id(x)

    def test_all_small_tables(self):
        for xs in combinations_with_replacement(range(8), 6):
            counts = tuple(map(int.bit_count, parts_of(xs)))
            lo, hi = bounds(xs)
            self.assertEqual(span(counts), hi-lo)
            self.assertEqual(xs.count(7)-min(counts[4:]), lo)
            self.assertEqual(xs.count(7)+min(counts[:4]), hi)

    def test_every_balanced_partition(self):
        for xs in [(0,3,5,6)*3, tuple(range(8)), (0,0,1,2,3,4,5,6,7,7)]:
            half = len(xs)//2
            parts = parts_of(xs)
            counts = tuple(map(int.bit_count, parts))
            total = 0
            for sample in combinations(range(len(xs)), half):
                left = [x for i,x in enumerate(xs) if i in sample]
                right = [x for i,x in enumerate(xs) if i not in sample]
                width = sum(hi-lo for lo, hi in (bounds(left), bounds(right)))
                self.assertEqual(width, split_span(parts, counts, sum(1 << i for i in sample)))
                self.assertLessEqual(width, span(counts))
                total += width
            self.assertEqual(total, 2*sum(minimum_sum(side, half) for side in (counts[:4],counts[4:])))

    def test_multiplicity_and_attendance(self):
        rows = [{i: 1 if j & mask else 6 for i,mask in enumerate((1,1,2,4,4,4,4))}
                for j in (0,3,5,6)*2]
        rows[0][6] = 9
        n, amb, _, _, pooled, dated, _, numerator = block(rows)
        self.assertEqual((n, amb, pooled, dated), (comb(6,3),6,12,12))
        self.assertGreater(numerator, 0)

    def test_complete_loss(self):
        rows = [{i: 1 if j & mask else 6 for i,mask in enumerate((1,2,4))}
                for j in (0,3,5,6) for _ in range(8)]
        self.assertEqual(block(rows)[:6], (1,1,1,1,8,0))
