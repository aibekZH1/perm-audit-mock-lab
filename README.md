# IOC CLI — Auto-testing Lab (Python + Git)

Эта лаба учит тестировать **скрипт как программу**:
- аргументы командной строки (CLI)
- чтение входных файлов
- генерация CSV
- коды возврата (exit codes)
- автотесты через pytest + subprocess

## Быстрый старт
1) Инициализировать Git:
```bash
git init
```

2) Установить pytest (если можно):
```bash
python -m pip install --user pytest
```

3) Запуск тестов (самый надёжный способ):
```bash
python -m pytest -q
```

## Структура
- `src/ioc.py` — библиотека извлечения IOC
- `src/ioc_cli.py` — CLI-скрипт (его нужно довести до требований)
- `tests/test_cli.py` — автотесты для CLI
- `TASK.md` — пошаговое задание на 90 минут
- `REPORT.md` — отчёт студента
