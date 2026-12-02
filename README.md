# shop-cli

Консольная утилита (CLI) для фильтрации, расчёта скидок и налогов, а также анализа корзины товаров.
Репозиторий проекта: https://github.com/Ba1bez/shop-cli.git

## Вариант и предметная область

* **Вариант ЛР № 8:** Вариант 6 (`Closure_6`)
* **Предметная область:** Товары / корзина покупок (`list[dict]`)

## Обоснование формата входных данных

Для входных данных выбран формат **`.json`**, так как каждый товар представляет собой структурированную запись с несколькими разнотипными полями (`name`, `price`, `category`).

## Структура проекта

```text
shop-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   └── input.json
├── examples/
│   └── demo_usage.sh
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── src/
    └── shopcli/
        ├── __init__.py
        ├── factories/
        ├── decorators/
        ├── analyzers/
        └── pipeline/