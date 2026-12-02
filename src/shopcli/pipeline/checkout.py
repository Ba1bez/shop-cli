"""Класс-конвейер для последовательной обработки списка товаров."""

from typing import Any, Callable, Iterator


class CheckoutPipeline:
    """Принимает список операций и применяет их к товарам последовательно."""

    def __init__(
        self,
        operations: list[Callable[[list[dict[str, Any]]], list[dict[str, Any]]]] | None = None,
    ) -> None:
        self._operations = list(operations) if operations else []

    def process(self, items: list[dict[str, Any]], verbose: bool = True) -> list[dict[str, Any]]:
        """Применяет все операции по порядку и возвращает финальный результат."""
        result = items
        for i, op in enumerate(self._operations, start=1):
            before = len(result)
            result = op(result)
            if verbose:
                name = getattr(op, "__name__", repr(op))
                print(
                    f"[{i}/{len(self._operations)}] {name}: "
                    f"{before} -> {len(result)} товаров, "
                    f"сумма {round(self._total(result), 2)}"
                )
        return result

    def __len__(self) -> int:
        """Возвращает количество операций в конвейере."""
        return len(self._operations)

    def __iter__(self) -> Iterator[Callable[[list[dict[str, Any]]], list[dict[str, Any]]]]:
        """Итерирует по операциям конвейера."""
        return iter(self._operations)

    @staticmethod
    def _total(items: list[dict[str, Any]]) -> float:
        return sum(float(p.get("price", 0.0)) for p in items)