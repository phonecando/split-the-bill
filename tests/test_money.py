import unittest

from splitbill.money import dollars, percent_of, to_cents


class MoneyTest(unittest.TestCase):
    def test_to_cents(self):
        self.assertEqual(to_cents(12.5), 1250)
        self.assertEqual(to_cents("0.1"), 10)
        self.assertEqual(to_cents(100), 10000)

    def test_to_cents_has_no_float_drift(self):
        self.assertEqual(to_cents(0.1 + 0.2), 30)
        self.assertEqual(to_cents(1.005), 101)

    def test_percent_of(self):
        self.assertEqual(percent_of(10000, 20), 2000)
        self.assertEqual(percent_of(1000, 8.25), 83)

    def test_percent_of_rounds_half_up(self):
        self.assertEqual(percent_of(50, 5), 3)

    def test_dollars(self):
        self.assertEqual(dollars(3334), "$33.34")
        self.assertEqual(dollars(5), "$0.05")
        self.assertEqual(dollars(-250), "-$2.50")


if __name__ == "__main__":
    unittest.main()
