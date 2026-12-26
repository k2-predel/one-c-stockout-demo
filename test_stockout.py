import unittest
from fractions import Fraction
from stockout import compare


class TestStockout(unittest.TestCase):
    def test_base(self):
        a, b = compare()
        self.assertEqual((a.daily, a.need, a.balance, a.first_short), (Fraction(48, 7), 42, 12, None))
        self.assertEqual((b.daily, b.need, b.shortage, b.first_short), (12, 72, 18, 5))

    def test_delay(self):
        self.assertEqual(compare(delay=2)[1].shortage, 42)
        self.assertEqual(compare(delay=1)[0].need, 48)

    def test_exact(self):
        self.assertIsNone(compare(72, 0)[1].first_short)
        self.assertEqual(compare(72, 0, delay=1)[1].first_short, 7)

    def test_zero_sales_kept(self):
        a, b = compare(sales=(11, 13, 10, 14, 0, 0, 0))
        self.assertEqual(a, b)
        self.assertEqual(compare(sales=(0, 0, None, None, None, None, None))[1].need, 0)

    def test_no_stock(self):
        self.assertEqual(compare(6, 6)[1].first_short, 1)
        self.assertIsNone(compare(0, 0, 0)[1].first_short)

    def test_invalid(self):
        for kwargs in (dict(on_hand=4), dict(delay=-1), dict(sales=[None]*7),
                       dict(sales=[0]*6), dict(sales=[1]*6+[-1])):
            with self.assertRaises(ValueError):
                compare(**kwargs)


if __name__ == "__main__":
    unittest.main()
