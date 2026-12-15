"""Check the two-sided results against complete small fibers."""
from collections import defaultdict
from itertools import combinations_with_replacement
import unittest

from certificates import alternative, classify, gram, integer_span


class CertificateTests(unittest.TestCase):
    def test_small_fibers(self):
        fibers = defaultdict(list)
        for history in combinations_with_replacement(range(16), 4):
            fibers[tuple(map(tuple, gram(history, 4)))].append(history)
        seen = set()
        for histories in fibers.values():
            for xs in histories:
                result, _, _ = classify(xs, 4)
                seen.add(result)
                if result in ('integer', 'removal', 'combined'):
                    self.assertEqual(len(histories), 1)
                if result == 'ambiguous':
                    self.assertGreater(len(histories), 1)
                if len(histories) > 1:
                    self.assertFalse(integer_span(xs, 4))
        self.assertTrue({'ambiguous', 'removal'} <= seen)

    def test_parity_and_duplicate(self):
        old, new = alternative([0, 3, 5, 6, 6])
        self.assertEqual(sorted(old), [0, 3, 5, 6])
        self.assertEqual(sorted(new), [1, 2, 4, 7])
        self.assertIsNone(alternative([0, 1, 2, 3]))
        self.assertFalse(integer_span([0, 3, 5, 6], 3))
        self.assertTrue(integer_span([0, 0, 1, 2, 4], 3))

    def test_integer_adds_information(self):
        words = [0, 1, 2, 12, 20, 31]
        self.assertEqual(classify(words,5), ('integer',0,1))
