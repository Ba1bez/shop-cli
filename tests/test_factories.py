import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from shopcli.factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)


class TestFactories(unittest.TestCase):
    def setUp(self) -> None:
        self.items = [
            {"name": "Ноутбук", "price": 1000.0, "category": "electronics"},
            {"name": "Футболка", "price": 50.0, "category": "clothes"},
        ]

    def test_discount(self) -> None:
        res = create_discount_applier(10)(self.items)
        self.assertEqual(res[0]["price"], 900.0)
        self.assertEqual(self.items[0]["price"], 1000.0)  # не мутирует исходник

    def test_category_filter(self) -> None:
        res = create_category_filter("clothes")(self.items)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "Футболка")

    def test_tax_and_pipeline(self) -> None:
        pipe = create_pipeline([
            create_category_filter("electronics"),
            create_discount_applier(10),
            create_tax_calculator(0.2),
        ])
        res = pipe(self.items)
        self.assertEqual(res[0]["price"], 1080.0)