"""Пакет shopcli для фильтрации, анализа и расчёта стоимости корзины товаров."""

__version__ = "1.0.0"

from .analyzers import ShoppingCart
from .pipeline import CheckoutPipeline

__all__ = ["ShoppingCart", "CheckoutPipeline", "__version__"]