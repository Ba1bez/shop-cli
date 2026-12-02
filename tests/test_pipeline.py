import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from shopcli.factories import create_category_filter, create_discount_applier
from shopcli.pipeline import CheckoutPipeline


class TestCheckoutPipeline(unittest.TestCase):
    def test_pipeline_len_iter_process(self) -> None:
        ops = [create_category_filter("electronics"), create_discount_applier(50)]
        pipe = CheckoutPipeline(ops)
        self.assertEqual(len(pipe), 2)
        self.assertEqual(len(list(pipe)), 2)

        items = [
            {"name": "Мышь", "price": 100.0, "category": "electronics"},
            {"name": "Шарф", "price": 40.0, "category": "clothes"},
        ]
        res = pipe.process(items, verbose=False)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["price"], 50.0)