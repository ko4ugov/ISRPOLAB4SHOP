import unittest
from decimal import Decimal

from shop.models import Product


class TestProduct(unittest.TestCase):

    def test_create_product(self):
        product = Product("PEN-1", "Ручка", Decimal("49.90"), 100)

        self.assertEqual(product.sku, "PEN-1")
        self.assertEqual(product.name, "Ручка")
        self.assertEqual(product.price, Decimal("40.90"))
        self.assertEqual(product.stock, 100)

    def test_price_converted_to_decimal(self):
        product = Product("PEN-1", "Ручка", 49.90, 100)

        self.assertIsInstance(product.price, Decimal)

    def test_empty_sku(self):
        with self.assertRaises(ValueError):
            Product("", "Ручка", Decimal("49.90"), 100)

    def test_whitespace_sku(self):
        with self.assertRaises(ValueError):
            Product("   ", "Ручка", Decimal("49.90"), 100)

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            Product("PEN-1", "", Decimal("49.90"), 100)

    def test_whitespace_name(self):
        with self.assertRaises(ValueError):
            Product("PEN-1", "   ", Decimal("49.90"), 100)

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            Product("PEN-1", "Ручка", Decimal("-1"), 100)

    def test_zero_price(self):
        product = Product("PEN-1", "Ручка", Decimal("0"), 100)

        self.assertEqual(product.price, Decimal("0"))

    def test_negative_stock(self):
        with self.assertRaises(ValueError):
            Product("PEN-1", "Ручка", Decimal("49.90"), -1)

    def test_float_stock(self):
        with self.assertRaises(ValueError):
            Product("PEN-1", "Ручка", Decimal("49.90"), 1.5)

    def test_zero_stock(self):
        product = Product("PEN-1", "Ручка", Decimal("49.90"), 0)

        self.assertEqual(product.stock, 0)

    def test_product_is_immutable(self):
        product = Product("PEN-1", "Ручка", Decimal("49.90"), 100)

        with self.assertRaises(AttributeError):
            product.name = "Карандаш"


if __name__ == "__main__":
    unittest.main()
