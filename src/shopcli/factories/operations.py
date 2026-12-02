"""Фабрики замыканий для фильтрации и преобразования списка товаров."""

from typing import Callable

Product = dict[str, str | float]
ProductOperation = Callable[[list[Product]], list[Product]]


def create_discount_applier(percent: float) -> ProductOperation:
    """Возвращает функцию, применяющую скидку percent% к цене каждого товара."""
    factor = 1 - percent / 100.0

    def apply_discount(products: list[Product]) -> list[Product]:
        return [
            {**p, "price": round(float(p["price"]) * factor, 2)}
            for p in products
        ]

    return apply_discount


def create_category_filter(category: str) -> ProductOperation:
    """Возвращает функцию, оставляющую только товары заданной категории."""
    def filter_by_category(products: list[Product]) -> list[Product]:
        return [p for p in products if p.get("category") == category]

    return filter_by_category


def create_tax_calculator(rate: float) -> ProductOperation:
    """Возвращает функцию, прибавляющую налог rate (в долях, 0.2 = 20%) к цене."""
    factor = 1 + rate

    def apply_tax(products: list[Product]) -> list[Product]:
        return [
            {**p, "price": round(float(p["price"]) * factor, 2)}
            for p in products
        ]

    return apply_tax


def create_pipeline(operations: list[ProductOperation]) -> ProductOperation:
    """Возвращает функцию, применяющую список операций последовательно."""
    def pipeline(products: list[Product]) -> list[Product]:
        result = products
        for oper in operations:
            result = oper(result)
        return result

    return pipeline