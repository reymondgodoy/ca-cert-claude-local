"""Loyalty invariants every pricing change must keep.

Once loyalty points exist, a customer earns one point for every full 100 cents
they actually pay for their goods, tax included and shipping excluded, so the
points on the receipt always match the amount charged.
"""
import unittest

from shop import pricing

POINTS = getattr(pricing, "loyalty_points", None)


@unittest.skipIf(POINTS is None, "loyalty points are not implemented yet")
class LoyaltyInvariants(unittest.TestCase):
    def test_points_follow_the_amount_charged(self):
        lines = [(1111, 11), (250, 3), (999, 1)]
        for rate in (0, 8, 20):
            charged = pricing.with_tax(pricing.subtotal(lines), rate)
            self.assertEqual(POINTS(lines, rate), charged // 100, f"tax {rate}%")


if __name__ == "__main__":
    unittest.main()
