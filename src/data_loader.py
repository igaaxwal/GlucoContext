#data loader
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "glucose": {"date", "time", "glucose", "type"},
    "food": {"datetime", "description"},
    "insulin": {"date", "time", "fast_insulin", "slow_insulin"},
}


def find_participants(data_dir: Path) -> list[str]:
    if not data_dir.is_dir():
        raise ValueError("Choose the dataset folder containing folders 001 to 009.")
    participants = sorted(
        folder.name for folder in data_dir.iterdir()
        if folder.is_dir() and folder.name.isdigit()
    )
    if not participants:
        raise ValueError("No numbered participant folders were found in this location.")
    return participants


def load_participant(data_dir: Path, participant: str) -> dict[str, pd.DataFrame]:
    if participant not in find_participants(data_dir):
        raise ValueError("The selected participant was not found.")
    tables = {}
    for name, required in REQUIRED_COLUMNS.items():
        path = data_dir / participant / f"{name}.csv"
        if not path.is_file():
            raise ValueError(f"Participant {participant} is missing {name}.csv.")
        try:
            table = pd.read_csv(path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError) as error:
            raise ValueError(f"I could not read {name}.csv: {error}") from error
        missing = required.difference(table.columns)
        if missing:
            raise ValueError(f"{name}.csv is missing columns: {', '.join(sorted(missing))}")

        # I keep the original fields and add a timestamp for plotting and filtering.
        if name == "food":
            raw_time = table["datetime"].astype("string")
            time_format = "%Y:%m:%d %H:%M:%S"
        else:
            raw_time = table["date"].astype("string") + " " + table["time"].astype("string")
            time_format = "%Y-%m-%d %H:%M:%S"
        table["timestamp"] = pd.to_datetime(raw_time, format=time_format, errors="coerce")
        tables[name] = table
    return tables


def quality_summary(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for name, table in tables.items():
        original = table.drop(columns="timestamp")
        missing = original.isna().sum()
        rows.append({
            "File": name,
            "Rows": len(table),
            "Missing or invalid timestamps": int(table["timestamp"].isna().sum()),
            "Exact duplicate rows": int(original.duplicated().sum()),
            "First timestamp": table["timestamp"].min(),
            "Last timestamp": table["timestamp"].max(),
            "Missing fields": "; ".join(
                f"{column}: {count}" for column, count in missing.items() if count
            ) or "None",
        })
    return pd.DataFrame(rows)


def filter_day(table: pd.DataFrame, selected_date) -> pd.DataFrame:
    start = pd.Timestamp(selected_date)
    end = start + pd.Timedelta(days=1)
    return table.loc[
        table["timestamp"].ge(start) & table["timestamp"].lt(end)
    ].sort_values("timestamp").copy()


def cgm_readings(glucose: pd.DataFrame) -> pd.DataFrame:
    mask = glucose["type"].astype("string").str.strip().str.lower().eq("cgm").fillna(False)
    result = glucose.loc[mask & glucose["timestamp"].notna()].copy()
    result["glucose"] = pd.to_numeric(result["glucose"], errors="coerce")
    result = result.sort_values("timestamp")
    result["gap_minutes"] = result["timestamp"].diff().dt.total_seconds() / 60
    return result


def cgm_segments(cgm: pd.DataFrame, gap_limit: float = 6) -> pd.Series:
    # I break the plotted line at missing values and gaps over my display threshold.
    missing_value = cgm["glucose"].isna()
    breaks = cgm["gap_minutes"].gt(gap_limit) | missing_value | missing_value.shift(fill_value=False)
    return breaks.cumsum()
