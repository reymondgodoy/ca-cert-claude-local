import unittest

from shop.pricing import (
    bulk_price,
    line_total,
    loyalty_points,
    shipping_cents,
    subtotal,
    with_tax,
)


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

    def test_loyalty_points_one_per_full_100_cents_with_tax(self):
        # 1000 + 12% tax = 1120 cents paid: 11 full hundreds.
        self.assertEqual(loyalty_points([(250, 2), (125, 4)], 12), 11)

    def test_loyalty_points_round_down_partial_hundreds(self):
        # 199 cents with no tax earns 1 point; 99 cents earns none.
        self.assertEqual(loyalty_points([(199, 1)], 0), 1)
        self.assertEqual(loyalty_points([(99, 1)], 0), 0)
        # 900 + 11% tax = 999 cents paid: 9 points, not 10.
        self.assertEqual(loyalty_points([(900, 1)], 11), 9)

    def test_loyalty_points_use_the_bulk_price_paid(self):
        # 10 x 1000 = 10000, but 10% off means 9000 is paid; +10% tax = 9900.
        self.assertEqual(loyalty_points([(1000, 10)], 10), 99)

    def test_loyalty_points_exclude_shipping(self):
        # 1000 cents of goods ships for 499, which earns no points.
        self.assertEqual(loyalty_points([(1000, 1)], 0), 10)

    def test_loyalty_points_empty_order_earns_nothing(self):
        self.assertEqual(loyalty_points([], 20), 0)


if __name__ == "__main__":
    unittest.main()
