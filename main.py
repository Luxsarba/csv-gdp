import argparse
import csv
import sys
from tabulate import tabulate
from reports import REPORTS


def load_data(file_paths: list[str]) -> list[dict]:
    all_data = []
    for path in file_paths:
        try:
            with open(path, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    all_data.append(row)
        except FileNotFoundError:
            print(f"Файл '{path}' не найден и будет пропущен.", file=sys.stderr)
        except Exception as e:
            print(f"Ошибка при чтении '{path}': {e}", file=sys.stderr)
    return all_data


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--files", nargs="+", required=True, help="Пути к CSV файлам")
    parser.add_argument("--report", required=True, help="Название отчета")
    args = parser.parse_args()

    report_engine = REPORTS.get(args.report)
    if not report_engine:
        print(f"Ошибка: Отчет '{args.report}' не поддерживается.", file=sys.stderr)
        print(f"Доступные отчеты: {', '.join(REPORTS.keys())}", file=sys.stderr)
        sys.exit(1)

    data = load_data(args.files)
    if not data:
        print("Внимание: Нет валидных данных для анализа.", file=sys.stderr)
        sys.exit(1)

    headers, rows = report_engine.generate(data)

    order = range(1, len(rows) + 1)
    print(
        tabulate(
            rows,
            headers=headers,
            tablefmt="psql",
            floatfmt=".2f",
            showindex=order,
        )
    )


if __name__ == "__main__":
    main()
