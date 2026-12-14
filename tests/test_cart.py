import unittest
from datetime import date
from decimal import Decimal

from shop.cart import Cart, CartItem
from shop.models import Product
from shop.promo import PromoCode, PromoType
from shop.errors import (
    EmptyCartError,
    ItemNotFoundError,
    OutOfStockError,
    PromoError
)


class TestCartItem(unittest.TestCase):

    def test_line_total_without_discount(self):
        product = Product("PEN-1", "Ручка", Decimal("50"), 5)
        item = CartItem(product, 2)

        self.assertEqual(item.line_total, Decimal("100.00"))

    def test_bulk_discount_applied(self):
        product = Product("PEN-1", "Ручка", Decimal("100"), 20)
        item = CartItem(product, 10)

        self.assertEqual(item.line_total, Decimal("900.00"))

    def test_bulk_discount_not_applied_for_nine(self):
        product = Product("PEN-1", "Ручка", Decimal("100"), 20)
        item = CartItem(product, 9)

        self.assertEqual(item.line_total, Decimal("900.00"))

    def test_bulk_discount_applied_for_more_than_ten(self):
        product = Product("PEN-1", "Ручка", Decimal("100"), 20)
        item = CartItem(product, 11)

        self.assertEqual(item.line_total, Decimal("990.00"))


class TestCart(unittest.TestCase):

    def setUp(self):
        self.cart = Cart()

        self.pen = Product(
            "PEN-1", "Ручка", Decimal("50"), 100
        )

        self.notebook = Product(
            "NB-1", "Блокнот", Decimal("200"), 20
        )

        self.bag = Product(
            "BAG-1", "Рюкзак", Decimal("3500"), 3
        )

    # --- Создание и состояние корзины ---

    def test_cart_is_empty_initially(self):
        self.assertTrue(self.cart.is_empty)

    def test_items_count_initially_zero(self):
        self.assertEqual(self.cart.items_count, 0)

    def test_add_product(self):
        self.cart.add(self.pen)

        self.assertFalse(self.cart.is_empty)
        self.assertEqual(self.cart.items_count, 1)

    def test_add_multiple_products(self):
        self.cart.add(self.pen, 2)
        self.cart.add(self.notebook, 3)

        self.assertEqual(self.cart.items_count, 5)

    def test_add_same_product_twice(self):
        self.cart.add(self.pen, 2)
        self.cart.add(self.pen, 3)

        self.assertEqual(self.cart.items_count, 5)

    def test_add_default_quantity(self):
        self.cart.add(self.pen)

        self.assertEqual(self.cart.items_count, 1)

    # --- Проверка количества при добавлении ---

    def test_add_zero_quantity(self):
        with self.assertRaises(ValueError):
            self.cart.add(self.pen, 0)

    def test_add_negative_quantity(self):
        with self.assertRaises(ValueError):
            self.cart.add(self.pen, -1)

    def test_add_float_quantity(self):
        with self.assertRaises(ValueError):
            self.cart.add(self.pen, 1.5)

    def test_add_more_than_stock(self):
        with self.assertRaises(OutOfStockError):
            self.cart.add(self.pen, 101)

    def test_add_over_stock_after_previous_add(self):
        self.cart.add(self.pen, 60)

        with self.assertRaises(OutOfStockError):
            self.cart.add(self.pen, 50)

    def test_failed_add_does_not_change_cart(self):
        self.cart.add(self.pen, 10)
        previous_count = self.cart.items_count
        previous_subtotal = self.cart.subtotal()

        with self.assertRaises(OutOfStockError):
            self.cart.add(self.pen, 100)

        self.assertEqual(self.cart.items_count, previous_count)
        self.assertEqual(self.cart.subtotal(), previous_subtotal)

    # --- Удаление ---

    def test_remove_product(self):
        self.cart.add(self.pen)
        self.cart.remove("PEN-1")

        self.assertTrue(self.cart.is_empty)

    def test_remove_missing_product(self):
        with self.assertRaises(ItemNotFoundError):
            self.cart.remove("UNKNOWN")

    # --- Изменение количества ---

    def test_set_quantity(self):
        self.cart.add(self.pen, 2)
        self.cart.set_quantity("PEN-1", 5)

        self.assertEqual(self.cart.items_count, 5)

    def test_set_quantity_zero_removes_product(self):
        self.cart.add(self.pen, 2)
        self.cart.set_quantity("PEN-1", 0)

        self.assertTrue(self.cart.is_empty)

    def test_set_quantity_negative(self):
        self.cart.add(self.pen)

        with self.assertRaises(ValueError):
            self.cart.set_quantity("PEN-1", -1)

    def test_set_quantity_float(self):
        self.cart.add(self.pen)

        with self.assertRaises(ValueError):
            self.cart.set_quantity("PEN-1", 1.5)

    def test_set_quantity_more_than_stock(self):
        self.cart.add(self.pen)

        with self.assertRaises(OutOfStockError):
            self.cart.set_quantity("PEN-1", 101)

    def test_set_quantity_missing_product(self):
        with self.assertRaises(ItemNotFoundError):
            self.cart.set_quantity("UNKNOWN", 5)

    def test_failed_set_quantity_does_not_change_cart(self):
        self.cart.add(self.pen, 5)

        with self.assertRaises(OutOfStockError):
            self.cart.set_quantity("PEN-1", 101)

        self.assertEqual(self.cart.items_count, 5)

    # --- Подсчёт стоимости ---

    def test_subtotal_empty_cart(self):
        self.assertEqual(self.cart.subtotal(), Decimal("0.00"))

    def test_subtotal_one_product(self):
        self.cart.add(self.pen, 2)

        self.assertEqual(self.cart.subtotal(), Decimal("100.00"))

    def test_subtotal_multiple_products(self):
        self.cart.add(self.pen, 2)
        self.cart.add(self.notebook, 3)

        self.assertEqual(self.cart.subtotal(), Decimal("700.00"))

    def test_subtotal_with_bulk_discount(self):
        self.cart.add(self.pen, 10)

        self.assertEqual(self.cart.subtotal(), Decimal("450.00"))

    def test_bulk_discount_is_per_product(self):
        self.cart.add(self.pen, 5)
        self.cart.add(self.notebook, 5)

        # Ни одна позиция не достигла 10 штук.
        self.assertEqual(self.cart.subtotal(), Decimal("1250.00"))

    # --- Промокоды ---

    def test_apply_percent_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "SPRING10",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)

        self.assertEqual(self.cart.discount(), Decimal("350.00"))

    def test_apply_fixed_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "MINUS500",
            PromoType.FIXED,
            Decimal("500")
        )

        self.cart.apply_promo(promo)

        self.assertEqual(self.cart.discount(), Decimal("500.00"))

    def test_apply_promo_below_min_order(self):
        self.cart.add(self.pen)

        promo = PromoCode(
            "SPRING10",
            PromoType.PERCENT,
            Decimal("10"),
            Decimal("1000")
        )

        with self.assertRaises(PromoError):
            self.cart.apply_promo(promo)

    def test_apply_expired_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "OLD",
            PromoType.PERCENT,
            Decimal("50"),
            expires=date(2020, 12, 31)
        )

        with self.assertRaises(PromoError):
            self.cart.apply_promo(promo, date(2021, 1, 1))

    def test_apply_promo_on_expiration_day(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "OLD",
            PromoType.PERCENT,
            Decimal("50"),
            expires=date(2020, 12, 31)
        )

        self.cart.apply_promo(promo, date(2020, 12, 31))

        self.assertEqual(self.cart.discount(), Decimal("1750.00"))

    def test_apply_promo_with_explicit_date(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10"),
            expires=date(2030, 1, 1)
        )

        self.cart.apply_promo(promo, date(2025, 1, 1))

        self.assertEqual(self.cart.discount(), Decimal("350.00"))

    def test_discount_without_promo(self):
        self.cart.add(self.bag)

        self.assertEqual(self.cart.discount(), Decimal("0.00"))

    def test_clear_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "TEST",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)
        self.cart.clear_promo()

        self.assertEqual(self.cart.discount(), Decimal("0.00"))

    # --- Доставка ---

    def test_shipping_for_empty_cart(self):
        self.assertEqual(self.cart.shipping(), Decimal("0.00"))

    def test_shipping_below_threshold(self):
        self.cart.add(self.bag)

        self.assertEqual(self.cart.shipping(), Decimal("300.00"))

    def test_free_shipping_at_threshold(self):
        product = Product("EXP", "Товар", Decimal("1000"), 10)
        self.cart.add(product, 5)

        self.assertEqual(self.cart.shipping(), Decimal("0.00"))

    def test_shipping_after_promo(self):
        product = Product("EXP", "Товар", Decimal("1100"), 10)
        self.cart.add(product, 5)

        promo = PromoCode(
            "TEN",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)

        # 5500 - 550 = 4950, поэтому доставка платная.
        self.assertEqual(self.cart.shipping(), Decimal("300.00"))

    def test_free_shipping_after_promo(self):
        self.cart.add(self.bag, 2)

        promo = PromoCode(
            "TEN",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)

        # 7000 - 700 = 6300, доставка бесплатная.
        self.assertEqual(self.cart.shipping(), Decimal("0.00"))

    # --- Итоговая стоимость ---

    def test_total_without_promo(self):
        self.cart.add(self.bag)

        self.assertEqual(self.cart.total(), Decimal("3800.00"))

    def test_total_with_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "TEN",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)

        self.assertEqual(self.cart.total(), Decimal("3450.00"))

    def test_total_with_free_shipping(self):
        self.cart.add(self.bag, 2)

        self.assertEqual(self.cart.total(), Decimal("7000.00"))

    # --- Чек ---

    def test_receipt_empty_cart(self):
        with self.assertRaises(EmptyCartError):
            self.cart.receipt()

    def test_receipt_contains_product_name(self):
        self.cart.add(self.pen)

        receipt = self.cart.receipt()

        self.assertIn("Ручка", receipt)

    def test_receipt_contains_quantity(self):
        self.cart.add(self.pen, 3)

        receipt = self.cart.receipt()

        self.assertIn("x3", receipt)

    def test_receipt_contains_subtotal(self):
        self.cart.add(self.pen, 2)

        receipt = self.cart.receipt()

        self.assertIn("Товары: 100.00 ₽", receipt)

    def test_receipt_contains_shipping(self):
        self.cart.add(self.pen)

        receipt = self.cart.receipt()

        self.assertIn("Доставка: 300.00 ₽", receipt)

    def test_receipt_contains_total(self):
        self.cart.add(self.pen)

        receipt = self.cart.receipt()

        self.assertIn("ИТОГО: 350.00 ₽", receipt)

    def test_receipt_contains_promo(self):
        self.cart.add(self.bag)

        promo = PromoCode(
            "TEN",
            PromoType.PERCENT,
            Decimal("10")
        )

        self.cart.apply_promo(promo)

        receipt = self.cart.receipt()

        self.assertIn("Промокод TEN", receipt)


if __name__ == "__main__":
    unittest.main()
