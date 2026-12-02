import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from shopcli.decorators import count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self) -> None:
        @count_calls
        def add(a: int, b: int) -> int:
            return a + b

        add(1, 2)
        add(3, 4)
        self.assertEqual(add.call_count, 2)

    def test_retry_success(self) -> None:
        state = {"tries": 0}

        @retry(times=3)
        def flaky() -> str:
            state["tries"] += 1
            if state["tries"] < 2:
                raise RuntimeError("fail")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(state["tries"], 2)