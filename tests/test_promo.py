import unittest
from datetime import date
from decimal import Decimal

from shop.promo import PromoCode, PromoType


class TestPromoCode(unittest.TestCase):

    def test_create_percent_promo(self):
        promo = PromoCode(
            "SPRING10",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.assertEqual(promo.code, "SPRING10")
        self.assertEqual(promo.kind, PromoType.PERCENT)
        self.assertEqual(promo.value, Decimal("10"))

    def test_create_fixed_promo(self):
        promo = PromoCode(
            "MINUS500",
            PromoType.FIXED,
            Decimal("500")
        )

        self.assertEqual(promo.kind, PromoType.FIXED)
        self.assertEqual(promo.value, Decimal("500"))

    def test_code_is_normalized(self):
        promo = PromoCode(
            "  spring10 ",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.assertEqual(promo.code, "SPRING10")

    def test_empty_code(self):
        with self.assertRaises(ValueError):
            PromoCode("", PromoType.PERCENT, Decimal("10"))

    def test_whitespace_code(self):
        with self.assertRaises(ValueError):
            PromoCode("   ", PromoType.PERCENT, Decimal("10"))

    def test_percent_zero(self):
        with self.assertRaises(ValueError):
            PromoCode("TEST", PromoType.PERCENT, Decimal("0"))

    def test_percent_negative(self):
        with self.assertRaises(ValueError):
            PromoCode("TEST", PromoType.PERCENT, Decimal("-10"))

    def test_percent_over_100(self):
        with self.assertRaises(ValueError):
            PromoCode("TEST", PromoType.PERCENT, Decimal("101"))

    def test_percent_100(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("100"))

        self.assertEqual(
            promo.discount_for(Decimal("1000")),
            Decimal("1000.00")
        )

    def test_fixed_zero(self):
        with self.assertRaises(ValueError):
            PromoCode("TEST", PromoType.FIXED, Decimal("0"))

    def test_fixed_negative(self):
        with self.assertRaises(ValueError):
            PromoCode("TEST", PromoType.FIXED, Decimal("-100"))

    def test_negative_min_order(self):
        with self.assertRaises(ValueError):
            PromoCode(
                "TEST",
                PromoType.PERCENT,
                Decimal("10"),
                Decimal("-100")
            )

    def test_default_min_order(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("10"))

        self.assertEqual(promo.min_order, Decimal("0"))

    def test_promo_is_immutable(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("10"))

        with self.assertRaises(AttributeError):
            promo.code = "OTHER"

    # --- Проверка срока действия ---

    def test_promo_without_expiration(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("10"))

        self.assertTrue(promo.is_valid_on(date(2030, 1, 1)))

    def test_promo_valid_before_expiration(self):
        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            expires=date(2025, 12, 31)
        )

        self.assertTrue(promo.is_valid_on(date(2025, 12, 30)))

    def test_promo_valid_on_expiration_day(self):
        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            expires=date(2025, 12, 31)
        )

        self.assertTrue(promo.is_valid_on(date(2025, 12, 31)))

    def test_promo_invalid_after_expiration(self):
        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            expires=date(2025, 12, 31)
        )

        self.assertFalse(promo.is_valid_on(date(2026, 1, 1)))

    # --- Проверка расчёта скидки ---

    def test_percent_discount(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("10"))

        self.assertEqual(
            promo.discount_for(Decimal("1000")),
            Decimal("100.00")
        )

    def test_fixed_discount(self):
        promo = PromoCode("TEST", PromoType.FIXED, Decimal("500"))

        self.assertEqual(
            promo.discount_for(Decimal("2000")),
            Decimal("500.00")
        )

    def test_discount_below_min_order(self):
        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            Decimal("1000")
        )

        self.assertEqual(
            promo.discount_for(Decimal("999")),
            Decimal("0.00")
        )

    def test_discount_at_min_order(self):
        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            Decimal("1000")
        )

        self.assertEqual(
            promo.discount_for(Decimal("1000")),
            Decimal("100.00")
        )

    def test_fixed_discount_cannot_exceed_amount(self):
        promo = PromoCode("TEST", PromoType.FIXED, Decimal("500"))

        self.assertEqual(
            promo.discount_for(Decimal("100")),
            Decimal("100.00")
        )

    def test_percent_discount_rounding(self):
        promo = PromoCode("TEST", PromoType.PERCENT, Decimal("10"))

        self.assertEqual(
            promo.discount_for(Decimal("10.05")),
            Decimal("1.01")
        )

    def test_zero_amount(self):
        promo = PromoCode("TEST", PromoType.FIXED, Decimal("100"))

        self.assertEqual(
            promo.discount_for(Decimal("0")),
            Decimal("0.00")
        )


if __name__ == "__main__":
    unittest.main()