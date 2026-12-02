import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


from shopcli.analyzers import ShoppingCart
from shopcli.factories import create_discount_applier


class TestShoppingCart(unittest.TestCase):
    def test_cart_operations_and_history(self) -> None:
        cart = ShoppingCart([{"name": "Мышь", "price": 100.0, "category": "electronics"}])
        cart(create_discount_applier(20))
        self.assertEqual(len(cart), 1)
        self.assertEqual(cart.items[0]["price"], 80.0)
        self.assertEqual(cart.history(), ["apply_discount"])
        self.assertIn("Мышь", str(cart))