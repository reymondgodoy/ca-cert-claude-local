import unittest

from shop.pricing import (
    bulk_price,
    line_total,
    loyalty_points,
    pallet_price,
    shipping_cents,
    staff_price,
    subtotal,
    tiered_price,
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

    def test_subtotal_charges_wholesale_lines_their_tiered_price(self):
        # 60 x 1999 = 119940; 85% is 101949, the 15% wholesale tier.
        self.assertEqual(subtotal([(1999, 60), (250, 3)]), 101949 + 750)

    def test_subtotal_charges_pallet_lines_their_pallet_price(self):
        # 250 x 1999 = 499750; 80% is 399800, the 20% pallet tier.
        self.assertEqual(subtotal([(1999, 250), (250, 3)]), 399800 + 750)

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

    def test_tiered_price_below_ten_is_line_total(self):
        self.assertEqual(tiered_price(250, 9), 2250)
        self.assertEqual(tiered_price(250, 1), 250)
        self.assertEqual(tiered_price(250, 0), 0)

    def test_tiered_price_ten_to_forty_nine_is_ten_percent_off(self):
        self.assertEqual(tiered_price(250, 10), 2250)
        self.assertEqual(tiered_price(100, 49), 4410)

    def test_tiered_price_fifty_or_more_is_fifteen_percent_off(self):
        self.assertEqual(tiered_price(100, 50), 4250)
        self.assertEqual(tiered_price(200, 100), 17000)

    def test_tiered_price_rounds_half_up(self):
        # 50 x 1 = 50; 85% is 42.5, which rounds up to 43.
        self.assertEqual(tiered_price(1, 50), 43)
        # 51 x 3 = 153; 85% is 130.05, which rounds to 130.
        self.assertEqual(tiered_price(3, 51), 130)
        # 53 x 7 = 371; 85% is 315.35, which rounds to 315.
        self.assertEqual(tiered_price(7, 53), 315)
        # 15 x 7 = 105; 90% is 94.5, which rounds up to 95.
        self.assertEqual(tiered_price(7, 15), 95)

    def test_tiered_price_negative_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            tiered_price(100, -1)

    def test_pallet_price_ninety_nine_is_tiered_price(self):
        # 99 x 100 = 9900; the 15% tier gives 8415.
        self.assertEqual(pallet_price(100, 99), 8415)
        self.assertEqual(pallet_price(100, 99), tiered_price(100, 99))

    def test_pallet_price_below_one_hundred_is_tiered_price(self):
        self.assertEqual(pallet_price(250, 9), 2250)
        self.assertEqual(pallet_price(250, 10), 2250)
        self.assertEqual(pallet_price(100, 50), 4250)
        self.assertEqual(pallet_price(250, 0), 0)

    def test_pallet_price_one_hundred_is_twenty_percent_off(self):
        # 100 x 100 = 10000; 80% is 8000.
        self.assertEqual(pallet_price(100, 100), 8000)
        # 250 x 200 = 50000; 80% is 40000.
        self.assertEqual(pallet_price(200, 250), 40000)

    def test_pallet_price_rounds_half_up(self):
        # 101 x 3 = 303; 80% is 242.4, which rounds to 242.
        self.assertEqual(pallet_price(3, 101), 242)
        # 101 x 7 = 707; 80% is 565.6, which rounds to 566.
        self.assertEqual(pallet_price(7, 101), 566)
        # 100 x 1 = 100; 80% is exactly 80.
        self.assertEqual(pallet_price(1, 100), 80)

    def test_pallet_price_negative_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            pallet_price(100, -1)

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

    def test_staff_price_is_twelve_and_a_half_percent_off(self):
        self.assertEqual(staff_price(1000), 875)
        self.assertEqual(staff_price(800), 700)
        self.assertEqual(staff_price(0), 0)

    def test_staff_price_rounds_half_up(self):
        # 87.5% of 4 is 3.5, which rounds up to 4.
        self.assertEqual(staff_price(4), 4)
        # 87.5% of 12 is 10.5, which rounds up to 11.
        self.assertEqual(staff_price(12), 11)

    def test_staff_price_rounds_to_nearest_cent(self):
        # 87.5% of 1 is 0.875, which rounds to 1.
        self.assertEqual(staff_price(1), 1)
        # 87.5% of 5 is 4.375, which rounds to 4.
        self.assertEqual(staff_price(5), 4)
        # 87.5% of 999 is 874.125, which rounds to 874.
        self.assertEqual(staff_price(999), 874)


if __name__ == "__main__":
    unittest.main()
