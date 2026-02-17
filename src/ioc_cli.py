# src/ioc_cli.py
import argparse
import csv
from pathlib import Path
from collections import Counter
from src.ioc import extract_all  # Убедитесь, что этот импорт работает в вашем окружении

def iter_text_files(input_path: Path):
    """Генератор для поиска текстовых файлов."""
    if input_path.is_file():
        yield input_path
        return
    
    # Рекурсивный поиск всех файлов
    for p in input_path.rglob("*"):
        if p.is_file():
            yield p

def main() -> int:
    parser = argparse.ArgumentParser(description="IOC extract or CLI")
    parser.add_argument("--input", required=True, help="Input file or directory")
    parser.add_argument("--out", required=True, help="Output directory")
    
    args = parser.parse_args()

    inp = Path(args.input)
    out = Path(args.out)

    if not inp.exists():
        print(f"ERROR: input not found: {inp}")
        return 2

    # Создаем директорию для вывода, если её нет
    out.mkdir(parents=True, exist_ok=True)

    counter = Counter()

    for f in iter_text_files(inp):
        try:
            # Читаем текст, игнорируя ошибки кодировки
            text = f.read_text(encoding="utf-8", errors="ignore")
            
            # Извлекаем IOC и считаем их
            for finding in extract_all(text):
                # Группируем по типу и значению (в нижнем регистре для уникальности)
                counter[(finding.ioc_type, finding.value.lower())] += 1
                
        except Exception as e:
            print(f"ERROR: cannot read {f}: {e}")
            # В зависимости от требований можно вернуть 2 или продолжить
            continue 

    # Путь к результирующему файлу
    out_csv = out / "iocs_summary.csv"
    
    try:
        with out_csv.open("w", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp)
            # Записываем заголовок
            writer.writerow(["ioc_type", "value", "count"])
            
            # Сортировка: сначала по количеству (убывание), затем по типу и значению
            sorted_items = sorted(
                counter.items(), 
                key=lambda x: (-x[1], x[0][0], x[0][1])
            )
            
            for (t, v), c in sorted_items:
                writer.writerow([t, v, c])
                
        print(f"OK: wrote {out_csv}")
        return 0
    except Exception as e:
        print(f"ERROR: failed to write {out_csv}: {e}")
        return 2

if __name__ == "__main__":
    # Правильный способ запуска main с кодом возврата
    import sys
    sys.exit(main())