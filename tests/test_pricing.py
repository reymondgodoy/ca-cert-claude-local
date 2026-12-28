import unittest

from shop.pricing import bulk_price, line_total, subtotal, with_tax


class PricingTests(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(line_total(250, 4), 1000)

    def test_negative_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            line_total(100, -1)

    def test_subtotal(self):
        self.assertEqual(subtotal([(250, 2), (125, 4)]), 1000)

    def test_tax_rounds_half_up(self):
        self.assertEqual(with_tax(1000, 12), 1120)
        self.assertEqual(with_tax(125, 10), 138)

    def test_bulk_price_below_threshold_is_line_total(self):
        self.assertEqual(bulk_price(250, 9), 2250)
        self.assertEqual(bulk_price(250, 0), 0)

    def test_bulk_price_takes_ten_percent_off_from_ten_items(self):
        self.assertEqual(bulk_price(250, 10), 2250)
        self.assertEqual(bulk_price(100, 12), 1080)

    def test_bulk_price_rounds_half_up(self):
        # 11 * 5 = 55 cents; 90% is 49.5, which rounds up to 50.
        self.assertEqual(bulk_price(5, 11), 50)
        # 10 * 3 = 30 cents; 90% is exactly 27.
        self.assertEqual(bulk_price(3, 10), 27)
        # 13 * 7 = 91 cents; 90% is 81.9, which rounds to 82.
        self.assertEqual(bulk_price(7, 13), 82)

    def test_bulk_price_refuses_negative_quantity(self):
        with self.assertRaises(ValueError):
            bulk_price(100, -1)
        with self.assertRaises(ValueError):
            bulk_price(100, -10)


if __name__ == "__main__":
    unittest.main()
