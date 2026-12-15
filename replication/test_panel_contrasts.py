from fractions import Fraction
from itertools import product
from unittest import TestCase

from panel_contrasts import assess, center, corner_prediction, leave_one


class PanelTest(TestCase):
    def test_pair_prediction(self):
        grid=product(range(3),range(2),range(4))
        f={(i,j,k):2*i*j+7*j*k-i*k+8 for i,j,k in grid}
        d,errors=assess(f)
        self.assertFalse(any(d.values()))
        self.assertFalse(any(errors.values()))
        f[1,1,1]+=11
        d,errors=assess(f)
        self.assertEqual(errors[1,1,1],11)
        self.assertEqual(d[1,1,1],Fraction(11,4))
        for axis in range(3):
            other={k[:axis]+k[axis+1:] for k in f}
            for pair in other:
                self.assertEqual(sum(x for k,x in d.items() if k[:axis]+k[axis+1:]==pair),0)

    def test_lean_example(self):
        f={(swap,late):int(swap!=(late==2)) for swap,late in product(range(2),range(3))}
        d,errors=assess(f)
        self.assertEqual(d[0,2],Fraction(2,3))
        self.assertEqual(errors[0,2],2)
        self.assertEqual(corner_prediction(1,2,3,1,1,3),-1)
        for x in (-20,0,100):
            self.assertEqual(corner_prediction(x,2,3,x,x,2+x),-1)

    def test_refuse_incomplete(self):
        with self.assertRaises(ValueError):
            center({(1,1):0,(2,2):1})
        with self.assertRaises(ValueError):
            leave_one({(1,2):1},(1,2))
        with self.assertRaises(ValueError):
            leave_one({(1,2):1},(1,3))
        with self.assertRaises(ValueError):
            corner_prediction(1,1,2,1,2,2)
