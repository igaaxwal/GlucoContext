import pandas as pd
import pytest

from src.food_events import group_food_events


@pytest.mark.parametrize("gap_minutes, expected_counts", [(15, [1, 1, 1, 1]), (30, [3, 1]), (60, [4])])
def test_grouping_threshold_and_sorted_descriptions(gap_minutes, expected_counts):
    food = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2026-01-01 11:31", "2026-01-01 10:30", "2026-01-01 10:00", "2026-01-01 11:00",
        ]),
        "description": ["D", "B", "A", "C"],
    })
    events = group_food_events(food, gap_minutes)
    assert events["entry_count"].tolist() == expected_counts
    if gap_minutes == 30:
        # Consecutive 30-minute gaps form one 60-minute event; 31 minutes starts another.
        assert events["descriptions"].tolist() == ["A | B | C", "D"]
        assert events["duration_minutes"].tolist() == [60, 0]
        assert events["event_id"].tolist() == [1, 2]


def test_undated_entries_are_excluded_but_original_rows_are_preserved():
    food = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01 10:00", None, "2026-01-01 10:05"]),
        "description": ["Toast", "Undated entry", None],
    })
    original = food.copy(deep=True)
    events = group_food_events(food)
    assert events["entry_count"].tolist() == [2]
    assert events["descriptions"].tolist() == ["Toast | No description recorded"]
    pd.testing.assert_frame_equal(food, original)


@pytest.mark.parametrize("timestamps", [[], [pd.NaT]])
def test_empty_or_undated_food_has_no_events(timestamps):
    food = pd.DataFrame({"timestamp": pd.to_datetime(timestamps), "description": ["Food"] * len(timestamps)})
    events = group_food_events(food)
    assert events.empty
    assert events.columns.tolist() == ["event_id", "start", "end", "entry_count", "duration_minutes", "descriptions"]


def test_event_can_cross_midnight():
    food = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01 23:50", "2026-01-02 00:10"]),
        "description": ["Toast", "Tea"],
    })
    events = group_food_events(food)
    assert len(events) == 1
    assert events.loc[0, "start"] == pd.Timestamp("2026-01-01 23:50")
    assert events.loc[0, "end"] == pd.Timestamp("2026-01-02 00:10")
    assert events.loc[0, "duration_minutes"] == 20


def test_duplicate_food_entries_are_retained():
    food = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01 10:00"] * 2),
        "description": ["Toast", "Toast"],
    })
    events = group_food_events(food)
    assert events["entry_count"].tolist() == [2]
    assert events["descriptions"].tolist() == ["Toast | Toast"]