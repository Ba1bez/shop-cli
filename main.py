"""CLI-утилита для обработки, анализа и расчёта стоимости корзины товаров."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# Добавляем src в sys.path, чтобы утилита запускалась без pip install -e .
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from shopcli import CheckoutPipeline, ShoppingCart, __version__  # noqa: E402
from shopcli.decorators import log_calls  # noqa: E402
from shopcli.factories import (  # noqa: E402
    create_category_filter,
    create_discount_applier,
    create_tax_calculator,
)

LOG_PATH = Path("data") / "app.log"


def write_log(level: str, message: str) -> None:
    """Дописывает строку лога в data/app.log в формате [YYYY-MM-DD HH:MM:SS] [LEVEL] msg."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}\n"
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(line)


def load_data(path: Path) -> list[dict[str, Any]]:
    """Читает и валидирует JSON-список товаров из входного файла."""
    if not path.exists():
        raise FileNotFoundError(f"Входной файл не найден: {path}")
    if path.is_dir():
        raise IsADirectoryError(f"Указанный путь является директорией, а не файлом: {path}")

    raw_text = path.read_text(encoding="utf-8")
    if not raw_text.strip():
        print(f"Предупреждение: файл '{path}' пуст. Работаем с пустым списком товаров.")
        write_log("WARNING", f"Файл пуст: {path} (0 записей)")
        return []

    data = json.loads(raw_text)
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise ValueError("Ожидался JSON-массив объектов (товаров)")

    write_log("INFO", f"Загружен файл: {path} ({len(data)} товаров)")
    return data


def save_data(path: Path, data: list[dict[str, Any]]) -> None:
    """Сохраняет результирующий список товаров в JSON-файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, ensure_ascii=False, indent=2)
    path.write_text(serialized, encoding="utf-8")
    write_log("INFO", f"Результат сохранён в файл: {path} ({len(data)} товаров)")


def build_operations(args: argparse.Namespace) -> list[Any]:
    """Собирает список операций из фабрик ЛР 8 на основе аргументов CLI."""
    operations: list[Any] = []

    if args.category is not None:
        op = create_category_filter(args.category)
        operations.append(log_calls(op) if args.verbose else op)

    if args.discount is not None:
        op = create_discount_applier(args.discount)
        operations.append(log_calls(op) if args.verbose else op)

    if args.tax is not None:
        op = create_tax_calculator(args.tax)
        operations.append(log_calls(op) if args.verbose else op)

    return operations


def mode_process(data: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    """Режим process: прогоняет товары через конвейер CheckoutPipeline."""
    operations = build_operations(args)
    if not operations:
        print("Предупреждение: фильтры и преобразования не заданы, возвращаю исходные данные.")
        write_log("WARNING", "Операции не заданы — данные оставлены без изменений")
        return data

    pipeline = CheckoutPipeline(operations)
    result = pipeline.process(data, verbose=args.verbose)
    write_log(
        "INFO",
        f"Выполнен конвейер из {len(pipeline)} операций; осталось {len(result)} товаров",
    )
    return result


def mode_analyze(data: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    """Режим analyze: применяет операции через ShoppingCart и выводит историю."""
    operations = build_operations(args)
    cart = ShoppingCart(data)

    if not operations:
        print("Предупреждение: операции не заданы.")
        write_log("WARNING", "Режим analyze запущен без операций")
    else:
        for op in operations:
            cart(op)
            write_log("INFO", f"Применена операция '{op.__name__}', в корзине {len(cart)} товаров")

    print(cart)
    print(f"История операций: {cart.history()}")
    print(f"Количество позиций: {len(cart)}")
    return cart.items


def mode_stats(data: list[dict[str, Any]]) -> None:
    """Режим stats: выводит сводную статистику по товарам."""
    cart = ShoppingCart(data)
    total_count = len(cart)

    if total_count == 0:
        print("Статистика: корзина пуста (0 товаров).")
        write_log("INFO", "Статистика рассчитана для пустого списка")
        return

    prices = [float(item.get("price", 0.0)) for item in data]
    categories = sorted({str(item.get("category", "unknown")) for item in data})
    total_sum = round(sum(prices), 2)
    avg_price = round(total_sum / total_count, 2)

    print("=== Сводная статистика по товарам ===")
    print(f"Количество товаров:   {total_count}")
    print(f"Общая стоимость:      {total_sum}")
    print(f"Диапазон цен:         {min(prices)} — {max(prices)}")
    print(f"Средняя цена:         {avg_price}")
    print(f"Уникальные категории: {', '.join(categories)} ({len(categories)} шт.)")
    write_log("INFO", f"Выведена статистика по {total_count} товарам (сумма {total_sum})")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="shop-cli",
        description="CLI-утилита для фильтрации, расчёта скидок/налогов и анализа корзины товаров.",
        epilog=(
            "Примеры запуска:\n"
            "  python main.py -i data/input.json -o data/output.json --category electronics --discount 10 --tax 0.2 -v\n"
            "  python main.py -i data/input.json --mode analyze --discount 15\n"
            "  python main.py -i data/input.json --mode stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input",
        required=True,
        type=str,
        help="Путь к входному JSON-файлу со списком товаров (обязательный).",
    )
    parser.add_argument(
        "-o", "--output",
        default="data/output.json",
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).",
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        type=str,
        help="Режим работы утилиты: process, analyze или stats (по умолчанию: process).",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Включить подробный вывод шагов выполнения и вызовов функций.",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Фильтр: оставить только товары указанной категории (например, electronics).",
    )
    parser.add_argument(
        "--discount",
        type=float,
        default=None,
        help="Преобразование: применить скидку в процентах (например, 10 для 10%%).",
    )
    parser.add_argument(
        "--tax",
        type=float,
        default=None,
        help="Преобразование: начислить налог в долях (например, 0.2 для 20%%).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Главная функция приложения. Возвращает код возврата процесса."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск shop-cli v{__version__} с аргументами: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        data = load_data(input_path)
    except FileNotFoundError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except IsADirectoryError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except PermissionError:
        msg = f"Нет прав на чтение файла: {input_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 1
    except (json.JSONDecodeError, ValueError) as exc:
        msg = f"Некорректный формат JSON в файле '{input_path}': {exc}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 3

    if args.mode == "stats":
        mode_stats(data)
        write_log("INFO", "Работа успешно завершена (код 0)")
        return 0

    if args.mode == "analyze":
        result = mode_analyze(data, args)
    else:
        result = mode_process(data, args)

    try:
        save_data(output_path, result)
    except PermissionError:
        msg = f"Нет прав на запись выходного файла: {output_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2
    except OSError as exc:
        msg = f"Ошибка ввода-вывода при сохранении '{output_path}': {exc}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2

    print(f"Готово! Обработано товаров: {len(result)}. Результат сохранён в {output_path}")
    write_log("INFO", "Работа успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())