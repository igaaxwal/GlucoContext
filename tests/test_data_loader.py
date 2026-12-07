#test data loader
from datetime import date

import pandas as pd
import pytest

from src.data_loader import (
    cgm_readings, cgm_segments, filter_day, find_participants,
    load_participant, quality_summary,
)


@pytest.fixture
def dataset(tmp_path):
    participant = tmp_path / "001"
    participant.mkdir()
    (participant / "glucose.csv").write_text(
        "date,time,glucose,type\n2026-01-01,23:55:00,5,cgm\n2026-01-02,00:00:00,6,manual\n",
        encoding="utf-8",
    )
    (participant / "food.csv").write_text(
        "datetime,description\n2026:01:01 23:56:00,Meal\n,Undated food\ninvalid,Invalid time\n",
        encoding="utf-8",
    )
    (participant / "insulin.csv").write_text(
        "date,time,fast_insulin,slow_insulin\n2026-01-01,23:50:00,2,\n",
        encoding="utf-8",
    )
    return tmp_path


def test_food_dates_and_missing_times_are_preserved(dataset):
    tables = load_participant(dataset, "001")
    assert tables["food"]["timestamp"].iloc[0] == pd.Timestamp("2026-01-01 23:56:00")
    assert len(tables["food"]) == 3
    assert tables["food"]["timestamp"].isna().sum() == 2
    assert pd.isna(tables["insulin"]["slow_insulin"].iloc[0])
    report = quality_summary(tables).set_index("File")
    assert report.loc["food", "Missing or invalid timestamps"] == 2


def test_date_filter_excludes_next_midnight(dataset):
    tables = load_participant(dataset, "001")
    selected = filter_day(tables["glucose"], date(2026, 1, 1))
    assert len(selected) == 1
    assert selected["timestamp"].iloc[0].day == 1


def test_missing_column_has_clear_error(dataset):
    (dataset / "001" / "food.csv").write_text("description\nMeal\n", encoding="utf-8")
    with pytest.raises(ValueError, match="food.csv is missing columns: datetime"):
        load_participant(dataset, "001")


def test_missing_file_has_clear_error(dataset):
    (dataset / "001" / "insulin.csv").unlink()
    with pytest.raises(ValueError, match="missing insulin.csv"):
        load_participant(dataset, "001")


def test_wrong_dataset_location(tmp_path):
    with pytest.raises(ValueError, match="No numbered participant folders"):
        find_participants(tmp_path)


def test_long_gap_breaks_line_and_manual_readings_are_excluded():
    glucose = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:05", "2026-01-01 10:06", "2026-01-01 11:00"]),
        "type": ["cgm", "cgm", "manual", "cgm"],
        "glucose": [5, 6, 7, 8],
    })
    cgm = cgm_readings(glucose)
    assert len(cgm) == 3
    assert cgm["gap_minutes"].max() == 55
    assert cgm_segments(cgm).tolist() == [0, 0, 1]


def test_missing_glucose_breaks_line():
    glucose = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=3, freq="5min"),
        "type": ["cgm"] * 3,
        "glucose": [5, None, 7],
    })
    cgm = cgm_readings(glucose)
    assert cgm_segments(cgm).nunique() == 3
