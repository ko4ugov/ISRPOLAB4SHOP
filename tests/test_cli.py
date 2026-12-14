import unittest
from unittest.mock import patch

from main import handle, main
from shop import Cart


class TestHandle(unittest.TestCase):

    def setUp(self):
        self.cart = Cart()

    def test_quit(self):
        self.assertFalse(handle(self.cart, "quit"))

    def test_exit(self):
        self.assertFalse(handle(self.cart, "exit"))

    def test_help(self):
        with patch("builtins.print") as mocked_print:
            result = handle(self.cart, "help")

        self.assertTrue(result)
        mocked_print.assert_called()

    def test_catalog(self):
        with patch("builtins.print") as mocked_print:
            result = handle(self.cart, "catalog")

        self.assertTrue(result)
        mocked_print.assert_called()

    def test_add_product(self):
        with patch("builtins.print"):
            handle(self.cart, "add PEN-1")

        self.assertEqual(self.cart.items_count, 1)

    def test_add_product_with_quantity(self):
        with patch("builtins.print"):
            handle(self.cart, "add PEN-1 5")

        self.assertEqual(self.cart.items_count, 5)

    def test_add_product_case_insensitive(self):
        with patch("builtins.print"):
            handle(self.cart, "add pen-1 2")

        self.assertEqual(self.cart.items_count, 2)

    def test_set_quantity(self):
        with patch("builtins.print"):
            handle(self.cart, "add PEN-1 2")
            handle(self.cart, "set PEN-1 5")

        self.assertEqual(self.cart.items_count, 5)

    def test_remove_product(self):
        with patch("builtins.print"):
            handle(self.cart, "add PEN-1")
            handle(self.cart, "remove PEN-1")

        self.assertTrue(self.cart.is_empty)

    def test_clear_promo(self):
        with patch("builtins.print"):
            handle(self.cart, "add BAG-1")
            handle(self.cart, "promo SPRING10")
            handle(self.cart, "clear-promo")

        self.assertEqual(self.cart.discount(), 0)

    def test_cart_command(self):
        with patch("builtins.print") as mocked_print:
            handle(self.cart, "add PEN-1")
            handle(self.cart, "cart")

        self.assertTrue(mocked_print.called)

    def test_unknown_command(self):
        with patch("builtins.print") as mocked_print:
            result = handle(self.cart, "unknown")

        self.assertTrue(result)
        mocked_print.assert_called()


class TestMain(unittest.TestCase):

    def test_main_exits_on_quit(self):
        with patch("builtins.input", side_effect=["quit"]), \
             patch("builtins.print"):

            main()

    def test_main_exits_on_eof(self):
        with patch("builtins.input", side_effect=EOFError), \
             patch("builtins.print"):

            main()

    def test_main_handles_invalid_command(self):
        with patch(
            "builtins.input",
            side_effect=["unknown", "quit"]
        ), patch("builtins.print") as mocked_print:

            main()

        output = " ".join(
            str(call) for call in mocked_print.call_args_list
        )

        self.assertIn("Непонятная команда", output)

    def test_main_handles_invalid_product(self):
        with patch(
            "builtins.input",
            side_effect=["add UNKNOWN", "quit"]
        ), patch("builtins.print") as mocked_print:

            main()

        output = " ".join(
            str(call) for call in mocked_print.call_args_list
        )

        self.assertIn("Ошибка:", output)

    def test_main_handles_invalid_quantity(self):
        with patch(
            "builtins.input",
            side_effect=["add PEN-1 abc", "quit"]
        ), patch("builtins.print") as mocked_print:

            main()

        output = " ".join(
            str(call) for call in mocked_print.call_args_list
        )

        self.assertIn("Ошибка:", output)


if __name__ == "__main__":
    unittest.main()
