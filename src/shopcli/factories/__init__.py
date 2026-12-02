"""Пакет фабрик операций над товарами."""

from .operations import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)

__all__ = [
    "create_discount_applier",
    "create_category_filter",
    "create_tax_calculator",
    "create_pipeline",
]