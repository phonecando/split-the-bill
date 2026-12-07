import unittest

from splitbill.split import bill_total, by_items, even, with_extras


class EvenTest(unittest.TestCase):
    def test_splits_evenly(self):
        self.assertEqual(even(90, 3), [3000, 3000, 3000])

    def test_one_person_pays_it_all(self):
        self.assertEqual(even(42.5, 1), [4250])

    def test_tax_and_tip_are_on_the_subtotal(self):
        self.assertEqual(with_extras(10000, 10, 20), 13000)
        self.assertEqual(even(80, 4, 0, 20), [2400] * 4)

    def test_shares_add_up_to_the_bill(self):
        for total, people in [(100, 3), (10, 6), (0.05, 2), (77.77, 7)]:
            with self.subTest(total=total, people=people):
                self.assertEqual(sum(even(total, people)), round(total * 100))

    def test_the_odd_cent_is_paid(self):
        # Issue #1: $100 between 3 used to come out as three times $33.33.
        self.assertEqual(even(100, 3), [3334, 3333, 3333])
        self.assertEqual(even(0.05, 2), [3, 2])

    def test_nobody_pays(self):
        with self.assertRaises(ValueError):
            even(50, 0)


class ItemsTest(unittest.TestCase):
    def test_each_pays_for_their_own(self):
        items = [(12, [0]), (8, [1])]
        self.assertEqual(by_items(items, 2), [1200, 800])

    def test_shared_item(self):
        items = [(30, []), (6, [0])]
        self.assertEqual(by_items(items, 3), [1600, 1000, 1000])

    def test_bill_total(self):
        items = [(30, []), (6, [0])]
        self.assertEqual(bill_total(items, 10, 20), 4680)

    def test_shares_add_up_to_the_bill(self):
        items = [(25, []), (14.99, [0]), (7.5, [1, 2]), (10, [0, 1, 2])]
        for tax, tip in [(0, 0), (8.25, 0), (8.25, 18)]:
            with self.subTest(tax=tax, tip=tip):
                self.assertEqual(sum(by_items(items, 3, tax, tip)), bill_total(items, tax, tip))

    def test_shared_starter_with_tax_and_tip_adds_up(self):
        # Issue #1: a shared starter with tax and tip used to leave the bill short.
        items = [(30, []), (12.5, [0]), (9.99, [1])]
        shares = by_items(items, 3, 8.25, 18)
        self.assertEqual(sum(shares), bill_total(items, 8.25, 18))
        self.assertEqual(shares, [2841, 2524, 1262])

    def test_people_who_had_nothing_pay_nothing(self):
        self.assertEqual(by_items([(30, [0, 1]), (10, [0])], 3, 8.25, 18)[2], 0)

    def test_unknown_eater(self):
        with self.assertRaises(ValueError):
            by_items([(5, [3])], 2)


if __name__ == "__main__":
    unittest.main()
