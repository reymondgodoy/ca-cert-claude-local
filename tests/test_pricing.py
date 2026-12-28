import unittest

from shop.pricing import bulk_price, line_total, shipping_cents, subtotal, with_tax


class PricingTests(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(line_total(250, 4), 1000)

    def test_negative_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            line_total(100, -1)

    def test_subtotal(self):
        self.assertEqual(subtotal([(250, 2), (125, 4)]), 1000)

    def test_subtotal_charges_bulk_lines_their_bulk_price(self):
        # 11 x 1111 = 12221; 90% is 10998.9, which rounds to 10999.
        self.assertEqual(subtotal([(1111, 11), (250, 3)]), 10999 + 750)

    def test_tax_rounds_half_up(self):
        self.assertEqual(with_tax(1000, 12), 1120)
        self.assertEqual(with_tax(125, 10), 138)

    def test_bulk_price_below_ten_is_line_total(self):
        self.assertEqual(bulk_price(250, 9), 2250)
        self.assertEqual(bulk_price(250, 1), 250)

    def test_bulk_price_ten_or_more_is_ten_percent_off(self):
        self.assertEqual(bulk_price(250, 10), 2250)
        self.assertEqual(bulk_price(100, 12), 1080)

    def test_bulk_price_rounds_half_up(self):
        # 15 x 7 = 105; 90% is 94.5, which rounds up to 95.
        self.assertEqual(bulk_price(7, 15), 95)
        # 11 x 3 = 33; 90% is 29.7, which rounds to 30.
        self.assertEqual(bulk_price(3, 11), 30)
        # 10 x 1 = 10; 90% is exactly 9.
        self.assertEqual(bulk_price(1, 10), 9)

    def test_bulk_price_negative_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            bulk_price(100, -1)

    def test_shipping_is_free_from_5000(self):
        self.assertEqual(shipping_cents(5000), 0)
        self.assertEqual(shipping_cents(12345), 0)

    def test_shipping_below_5000_is_flat_499(self):
        self.assertEqual(shipping_cents(4999), 499)
        self.assertEqual(shipping_cents(1000), 499)
        self.assertEqual(shipping_cents(0), 499)


if __name__ == "__main__":
    unittest.main()
