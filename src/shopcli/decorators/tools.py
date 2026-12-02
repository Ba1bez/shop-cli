"""Декораторы для логирования, подсчёта вызовов и повторных попыток."""

from functools import wraps
from typing import Any, Callable


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Выводит в консоль имя функции, аргументы и результат каждого вызова."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{key}={value!r}" for key, value in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)

        print(f"-Вызов {func.__name__} ({signature})")
        try:
            result = func(*args, **kwargs)
            print(f"-{func.__name__} вернула {result!r}")
            return result
        except Exception as e:
            print(f"-{func.__name__} выбросила {type(e).__name__}: {e}")
            raise

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает количество вызовов декорированной функции в атрибуте call_count."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Фабрика декораторов: при исключении повторяет вызов до times раз."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    print(
                        f"! {func.__name__}: попытка {attempt}/{times}, "
                        f"упала ({type(e).__name__}: {e})"
                    )
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator