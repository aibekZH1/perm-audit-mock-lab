import argparse
import csv
from collections import Counter
from pathlib import Path

from src.ioc import extract_all


def iter_text_files(input_path: Path):
    """Если input_path — файл -> вернуть его.
    Если папка -> вернуть все файлы внутри рекурсивно.
    """
    if input_path.is_file():
        yield input_path
        return
    for p in input_path.rglob("*"):
        if p.is_file():
            yield p


def main() -> int:
    parser = argparse.ArgumentParser(description="IOC extractor CLI")
    parser.add_argument("--input", required=True, help="Input file or directory")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    inp = Path(args.input)
    out = Path(args.out)

    # TODO: Требование лабы: если input не существует -> вернуть 2 (а не 1)
    if not inp.exists():
        print(f"ERROR: input not found: {inp}")
        return 1

    out.mkdir(parents=True, exist_ok=True)

    counter = Counter()
    files = 0

    for f in iter_text_files(inp):
        files += 1
        text = f.read_text(encoding="utf-8", errors="ignore")
        for finding in extract_all(text):
            counter[(finding.ioc_type, finding.value)] += 1

    out_csv = out / "iocs_summary.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        # TODO: Требование лабы: header должен быть ioc_type,value,count (сейчас специально неверно)
        w.writerow(["type", "value", "count"])
        for (t, v), c in sorted(counter.items(), key=lambda x: (-x[1], x[0][0], x[0][1])):
            w.writerow([t, v, c])

    print(f"OK: files={files} unique_iocs={len(counter)} wrote={out_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
