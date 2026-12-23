import pandas as pd
import pytest

from clean_csv import clean_data, normalize_dates, validate_columns


def test_clean_removes_empty_and_duplicates():
    df = pd.DataFrame(
        {
            "Дата": ["2024-01-01", "2024-01-01", None, "2024-01-02"],
            "Сумма": [100, 100, None, 200],
            "Клиент": ["Иванов", "Иванов", None, "Петров"],
        }
    )
    cleaned = clean_data(df)
    assert len(cleaned) == 2
    assert cleaned["Сумма"].sum() == 300


def test_normalize_dates():
    df = pd.DataFrame(
        {"Дата": ["01.02.2024", "2024-03-05"], "Сумма": [150, 250]}
    )
    normalized = normalize_dates(df)
    assert normalized["Дата"].tolist() == ["2024-02-01", "2024-03-05"]


def test_missing_required_column():
    df = pd.DataFrame({"Дата": ["2024-01-01"], "Клиент": ["Иванов"]})
    with pytest.raises(ValueError, match="отсутствуют обязательные колонки"):
        validate_columns(df)


def test_empty_file_raises(tmp_path):
    empty = tmp_path / "empty.csv"
    empty.write_text("", encoding="utf-8")

    from clean_csv import load_csv

    with pytest.raises(ValueError, match="Файл не содержит данных"):
        load_csv(empty)