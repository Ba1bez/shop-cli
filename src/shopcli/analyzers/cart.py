"""Класс-корзина покупок для анализа и пошагового преобразования товаров."""

from typing import Any, Callable


class ShoppingCart:
    """Хранит список товаров, применяет к ним операции и ведёт историю."""

    def __init__(self, items: list[dict[str, Any]] | None = None) -> None:
        self._items: list[dict[str, Any]] = list(items) if items else []
        self._history: list[str] = []

    @property
    def items(self) -> list[dict[str, Any]]:
        """Возвращает копию текущего списка товаров."""
        return list(self._items)

    def __call__(self, operation: Callable[[list[dict[str, Any]]], list[dict[str, Any]]]) -> "ShoppingCart":
        """Применяет операцию к товарам, мутирует корзину и записывает в историю."""
        self._items = operation(self._items)
        self._history.append(operation.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает количество товаров в корзине."""
        return len(self._items)

    def __str__(self) -> str:
        """Возвращает строковое представление корзины (первые 3 товара и итог)."""
        if not self._items:
            return "ShoppingCart: пусто"

        head = self._items[:3]
        lines = [
            f"  $ {p.get('name', '?')} - {p.get('price', 0.0)} "
            f"[{p.get('category', '-')}]"
            for p in head
        ]
        total = sum(float(p.get("price", 0.0)) for p in self._items)
        tail = f"\n  … ещё {len(self._items) - 3} шт." if len(self._items) > 3 else ""

        body = "\n".join(lines)
        summary = f"\nИтого: {len(self._items)} поз., сумма {round(total, 2)}"
        return f"ShoppingCart:\n{body}{tail}{summary}"

    def history(self) -> list[str]:
        """Возвращает копию списка имён применённых операций."""
        return list(self._history)