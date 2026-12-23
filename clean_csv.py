import argparse
import sys
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ["Дата", "Сумма"]


def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    try:
        df = pd.read_csv(path, sep=None, engine="python")
    except pd.errors.EmptyDataError:
        raise ValueError("Файл не содержит данных")
    except Exception as exc:
        raise ValueError(f"Не удалось прочитать CSV: {exc}") from exc

    if df.empty:
        raise ValueError("Файл не содержит данных")
    return df


def validate_columns(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"В файле отсутствуют обязательные колонки: {', '.join(missing)}"
        )


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(how="all")
    df = df.drop_duplicates()
    return df


def normalize_dates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Дата"] = pd.to_datetime(df["Дата"], dayfirst=True, errors="coerce")
    df["Дата"] = df["Дата"].dt.strftime("%Y-%m-%d")
    return df


def build_report(df: pd.DataFrame, rows_before: int, report_path: Path) -> None:
    total_sum = pd.to_numeric(df["Сумма"], errors="coerce").sum()
    summary = pd.DataFrame(
        {
            "Показатель": [
                "Строк до очистки",
                "Строк после очистки",
                "Удалено строк",
                "Сумма по колонке «Сумма»",
            ],
            "Значение": [
                rows_before,
                len(df),
                rows_before - len(df),
                float(total_sum),
            ],
        }
    )
    summary.to_excel(report_path, index=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Очистка CSV и Excel-отчёт")
    parser.add_argument("--input", required=True, help="Путь к исходному CSV")
    parser.add_argument("--output", required=True, help="Путь к очищенному CSV")
    parser.add_argument("--report", required=True, help="Путь к Excel-отчёту")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    report_path = Path(args.report)

    try:
        df = load_csv(input_path)
        validate_columns(df)

        rows_before = len(df)
        df = clean_data(df)
        df = normalize_dates(df)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False, sep=";")

        report_path.parent.mkdir(parents=True, exist_ok=True)
        build_report(df, rows_before, report_path)

        print("Готово.")
        print(f"Строк до очистки: {rows_before}")
        print(f"Строк после очистки: {len(df)}")
        print(f"Очищенный CSV: {output_path}")
        print(f"Excel-отчёт: {report_path}")
        return 0
    except Exception as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())