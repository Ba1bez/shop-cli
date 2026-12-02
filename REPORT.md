# Отчёт по лабораторной работе № 10

* **Репозиторий:** https://github.com/<ТВОЙ_ЛОГИН>/shop-cli
* **Вариант ЛР № 8:** Вариант 6 (`Closure_6`)
* **Предметная область:** Товары / корзина покупок (`list[dict]`)

## 1. Обоснование формата входных данных

Для входных данных выбран формат **`.json`**, поскольку каждый товар представляет собой структурированную сущность с несколькими разнотипными полями: строковыми (`name`, `category`) и числовыми (`price`). Формат JSON входит в стандартную библиотеку Python (`json`) и позволяет однозначно сохранять и восстанавливать типы данных без потерь.

## 2. Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
|---|---|---|---|---|---|
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` | Нет | `process` | Режим работы (`process`, `analyze`, `stats`) |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный вывод шагов и вызовов |
| `--category` | — | `str` | Нет | `None` | Фильтр товаров по категории |
| `--discount` | — | `float` | Нет | `None` | Скидка на товары в процентах |
| `--tax` | — | `float` | Нет | `None` | Налог на товары в долях (`0.2` = 20%) |

## 3. История коммитов и веток (`git log --graph --oneline --all`)

```text
* 83d1180 (HEAD -> main, origin/main) docs: обновление README
* 2b17573 test: добавление кроссплатформенной настройки sys.path в тесты
* b99f742 docs: обновление в .gitignore
* 459f93f docs: обновление в README
* 41b28ab docs: обновление в README
* 5b609e9 docs: добавление README с примерами использования и описанием аргументов
*   564ade5 chore: слияние ветки feature/cli в main
|\  
| * 02a0b36 (feature/cli) chore: добавление тестовых входных данных и примеров запуска
| * 28fd963 feat: реализация CLI-интерфейса с argparse и обработкой ошибок
|/  
*   ef92027 chore: слияние ветки feature/refactoring в main
|\  
| * e498335 (feature/refactoring) test: добавление дымовых тестов для фабрик, декораторов и конвейера
| * 406a6f1 refactor: разбиение кода ЛР 8 на модульный пакет
|/  
* 31edc8e chore: инициализация проекта, добавлены gitignore и лицензия
```

## 4. Вывод тестов (`python -m unittest discover tests -v`)

```text
test_cart_operations_and_history (test_analyzers.TestShoppingCart.test_cart_operations_and_history) ... ok
test_count_calls (test_decorators.TestDecorators.test_count_calls) ... ok
test_retry_success (test_decorators.TestDecorators.test_retry_success) ... ! flaky: попытка 1/3, упала (RuntimeError: fail)
ok
test_category_filter (test_factories.TestFactories.test_category_filter) ... ok
test_discount (test_factories.TestFactories.test_discount) ... ok
test_tax_and_pipeline (test_factories.TestFactories.test_tax_and_pipeline) ... ok
test_pipeline_len_iter_process (test_pipeline.TestCheckoutPipeline.test_pipeline_len_iter_process) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.001s

OK
```

## 5. Проверка негативных сценариев и кодов выхода

```text
python main.py -i data/missing.json; echo "Exit code: $LASTEXITCODE"
Ошибка: Входной файл не найден: data\missing.json
Exit code: 1

python main.py -i data/; echo "Exit code: $LASTEXITCODE"
Ошибка: Указанный путь является директорией, а не файлом: data
Exit code: 1

New-Item -Path data/empty.json -ItemType File -Force | Out-Null
python main.py -i data/empty.json; echo "Exit code: $LASTEXITCODE"
Предупреждение: файл 'data\empty.json' пуст. Работаем с пустым списком товаров.
Предупреждение: фильтры и преобразования не заданы, возвращаю исходные данные.
Готово! Обработано товаров: 0. Результат сохранён в data\output.json
Exit code: 0

"{ invalid json" | Out-File -FilePath data/broken.json -Encoding utf8
python main.py -i data/broken.json; echo "Exit code: $LASTEXITCODE"
Ошибка: Некорректный формат JSON в файле 'data\broken.json': Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)
Exit code: 3


python main.py -i data/input.json -o Z:\nonexistent_drive\out.json; echo "Exit code: $LASTEXITCODE"
Предупреждение: фильтры и преобразования не заданы, возвращаю исходные данные.
Ошибка: Ошибка ввода-вывода при сохранении 'Z:\nonexistent_drive\out.json': [WinError 3] Системе не удается найти указанный путь: 'Z:\\'
Exit code: 2

Remove-Item data/empty.json, data/broken.json -Force
```

## 6. Пример содержимого журнала (`data/app.log`)

```text
[2026-12-02 22:56:32] [WARNING] Файл пуст: data\empty.json (0 записей)
[2026-12-02 22:56:32] [WARNING] Операции не заданы — данные оставлены без изменений
[2026-12-02 22:56:32] [INFO] Результат сохранён в файл: data\output.json (0 товаров)
[2026-12-02 22:56:32] [INFO] Работа успешно завершена (код 0)
[2026-12-02 22:58:32] [INFO] Запуск shop-cli v1.0.0 с аргументами: {'input': 'data/broken.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'category': None, 'discount': None, 'tax': None}
[2026-12-02 22:58:32] [ERROR] Некорректный формат JSON в файле 'data\broken.json': Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)
[2026-12-02 22:59:15] [INFO] Запуск shop-cli v1.0.0 с аргументами: {'input': 'data/input.json', 'output': 'Z:\\nonexistent_drive\\out.json', 'mode': 'process', 'verbose': False, 'category': None, 'discount': None, 'tax': None}
[2026-12-02 22:59:15] [INFO] Загружен файл: data\input.json (4 товаров)
[2026-12-02 22:59:15] [WARNING] Операции не заданы — данные оставлены без изменений
[2026-12-02 22:59:15] [ERROR] Ошибка ввода-вывода при сохранении 'Z:\nonexistent_drive\out.json': [WinError 3] Системе не удается найти указанный путь: 'Z:\\'
```

## Команды для демонстрации

```text
python3 main.py --help


# Режим process со всеми фильтрами и подробным выводом
не красивый
python3 main.py -i data/input.json -o data/output.json --mode process --category electronics --discount 10 --tax 0.2 -v
красивый
python3 main.py -i data/input.json -o data/output.json --mode process --category electronics --discount 10 --tax 0.2 

# Режим analyze (корзина с историей операций)
python3 main.py -i data/input.json --mode analyze --discount 15

# Режим stats (сводная статистика без перезаписи файла)
python3 main.py -i data/input.json --mode stats


# Сценарий 1: несуществующий файл 
python3 main.py -i data/missing.json; echo "Exit code: $?"

# Сценарий 2: директория а не файл
python main.py -i data/; echo "Exit code: $LASTEXITCODE"


```