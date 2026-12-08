import pandas as pd


def group_food_events(food: pd.DataFrame, gap_minutes: int = 30) -> pd.DataFrame:
    """Group dated food entries by the gap from the previous entry."""
    columns = ["event_id", "start", "end", "entry_count", "duration_minutes", "descriptions"]
    dated = food.loc[food["timestamp"].notna()].sort_values("timestamp", kind="stable").copy()
    if dated.empty:
        return pd.DataFrame(columns=columns)

    # A gap exactly equal to the threshold stays in the same event.
    gaps = dated["timestamp"].diff().dt.total_seconds() / 60
    dated["event_id"] = (gaps.isna() | gaps.gt(gap_minutes)).cumsum()
    dated["description"] = dated["description"].fillna("No description recorded").astype(str)

    events = dated.groupby("event_id", sort=True).agg(
        start=("timestamp", "min"),
        end=("timestamp", "max"),
        entry_count=("timestamp", "size"),
        descriptions=("description", lambda values: " | ".join(values)),
    ).reset_index()
    events["duration_minutes"] = (events["end"] - events["start"]).dt.total_seconds() / 60
    return events[columns]