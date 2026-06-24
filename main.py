# report_generator.py
import argparse
import csv
import sys

def get_filtered_data(file_paths):
    """Считывает файлы, фильтрует и сортирует данные."""
    combined_data = []

    for path in file_paths:
        try:
            with open(path, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f, delimiter=",")

                if reader.fieldnames:
                    reader.fieldnames = [
                        field.strip() for field in reader.fieldnames
                    ]

                required_fields = {"title", "ctr", "retention_rate"}
                if not required_fields.issubset(set(reader.fieldnames or [])):
                    print(
                        f"Ошибка: В файле {path} отсутствуют нужные заголовки.",
                        file=sys.stderr,
                    )
                    continue

                for row in reader:
                    title_val = row.get("title", "").strip()

                    # Безопасно переводим CTR во float, если ошибка — пропускаем строку
                    try:
                        ctr_val = float(row.get("ctr", 0).strip())
                    except ValueError:
                        continue  # Строка с некорректным CTR не идет в отчет

                    # Безопасно переводим retention_rate в int, если ошибка — пропускаем
                    try:
                        retention_val = int(row.get("retention_rate", 0).strip())
                    except ValueError:
                        continue  # Строка с некорректным Retention не идет в отчет

                    # Условие: CTR > 15 и Retention < 40
                    if ctr_val > 15.0 and retention_val < 40:
                        combined_data.append(
                            {
                                "title": title_val,
                                "ctr": ctr_val,
                                "retention_rate": retention_val,
                            }
                        )
        except FileNotFoundError:
            print(f"Ошибка: Файл {path} не найден.", file=sys.stderr)

    # Сортировка по убыванию CTR
    combined_data.sort(key=lambda x: x["ctr"], reverse=True)
    return combined_data



def generate_report(file_paths, report_filter):
    """Отвечает только за вывод отчета на экран."""
    combined_data = get_filtered_data(file_paths)

    if not combined_data:
        print(
            f"Нет данных, соответствующих условиям отчета '{report_filter}' (CTR > 15 и Retention < 40)."
        )
        return

    print(f"\nОТЧЁТ: {report_filter.upper()}")
    row_template = "{title:<50} | {ctr:<10} | {retention_rate:<15}"

    print("=" * 83)
    print(
        row_template.format(
            title="TITLE", ctr="CTR", retention_rate="RETENTION_RATE"
        )
    )
    print("=" * 83)

    for item in combined_data:
        print(
            row_template.format(
                title=item["title"][:48],
                ctr=f"{item['ctr']:.1f}",
                retention_rate=f"{item['retention_rate']}%",
            )
        )
    print("=" * 83 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Генератор отчетов из CSV файлов."
    )
    parser.add_argument(
        "--files", nargs="+", required=True, help="Пути к CSV файлам через пробел"
    )
    parser.add_argument(
        "--report", required=True, help="Название отчета"
    )

    args = parser.parse_args()
    generate_report(args.files, args.report)
