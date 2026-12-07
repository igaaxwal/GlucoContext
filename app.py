#app
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import (
    cgm_readings, cgm_segments, filter_day, find_participants,
    load_participant, quality_summary,
)


st.set_page_config(page_title="GlucoContext", layout="wide")
st.title("GlucoContext")
st.caption("Explore recorded glucose, food and insulin data from D1NAMO.")

# I support the existing folder layout and a configurable dataset location.
project_dir = Path(__file__).resolve().parent
dataset_name = "diabetes_subset_pictures-glucose-food-insulin"
default_dir = project_dir.parent / "D1NAMO" / dataset_name / dataset_name
configured_dir = os.environ.get("GLUCOCONTEXT_DATA_DIR", str(default_dir))
dataset_location = st.sidebar.text_input("Dataset folder", value=configured_dir)
data_dir = Path(dataset_location.strip().strip('"')).expanduser()

try:
    participants = find_participants(data_dir)
except (ValueError, OSError) as error:
    st.info(str(error))
    st.stop()

participant = st.sidebar.selectbox("Participant", participants)
try:
    tables = load_participant(data_dir, participant)
except (ValueError, OSError) as error:
    st.error(str(error))
    st.stop()

# I include dates from all three files so unmatched food or insulin days remain visible.
all_times = pd.concat([table["timestamp"] for table in tables.values()]).dropna()
dates = sorted(all_times.dt.date.unique())
if not dates:
    st.warning("This participant has no usable timestamps in the three files.")
    st.dataframe(quality_summary(tables), hide_index=True)
    st.stop()
selected_date = st.sidebar.selectbox("Date", dates, format_func=lambda value: value.strftime("%d %B %Y"))
st.sidebar.caption("Academic prototype. No diagnosis or treatment recommendations.")

glucose_day = filter_day(tables["glucose"], selected_date)
food_day = filter_day(tables["food"], selected_date)
insulin_day = filter_day(tables["insulin"], selected_date)
cgm = cgm_readings(tables["glucose"])
cgm_day = filter_day(cgm, selected_date)

st.subheader(f"Participant {participant} · {selected_date:%d %B %Y}")
left, middle, right = st.columns(3)
left.metric("CGM readings today", len(cgm_day))
middle.metric("Food entries today", len(food_day))
right.metric("Insulin records today", len(insulin_day))

timeline_tab, records_tab, quality_tab = st.tabs(["Timeline", "Recorded entries", "Data quality"])
with timeline_tab:
    if cgm_day["glucose"].notna().any():
        chart = go.Figure()
        # I plot separate segments instead of joining readings across long gaps.
        for position, (_, segment) in enumerate(cgm_day.groupby(cgm_segments(cgm_day))):
            chart.add_trace(go.Scatter(
                x=segment["timestamp"], y=segment["glucose"],
                mode="lines+markers", marker={"size": 3},
                line={"color": "#147D92"}, name="CGM", legendgroup="CGM",
                showlegend=position == 0, connectgaps=False,
            ))
        for timestamp in food_day["timestamp"]:
            chart.add_vline(x=timestamp.to_pydatetime(), line_dash="dot", line_color="#D97706", opacity=0.6)
        start = pd.Timestamp(selected_date)
        chart.update_layout(
            xaxis_title="Time", yaxis_title="Glucose (recorded value)",
            xaxis_range=[start, start + pd.Timedelta(days=1)], height=420,
            margin={"l": 30, "r": 20, "t": 20, "b": 30},
        )
        st.plotly_chart(chart)
        st.caption("Orange lines mark food entries. CGM lines break at gaps over six minutes or missing values. Manual readings appear in the records tab.")
    else:
        st.info("No usable CGM readings for this date. Check the records and data-quality tabs.")

    st.subheader("Recorded insulin")
    insulin_chart = go.Figure()
    for column, label, symbol in [
        ("fast_insulin", "Fast insulin", "circle"),
        ("slow_insulin", "Slow insulin", "triangle-up"),
    ]:
        values = pd.to_numeric(insulin_day[column], errors="coerce")
        valid = values.notna()
        if valid.any():
            insulin_chart.add_trace(go.Scatter(
                x=insulin_day.loc[valid, "timestamp"], y=values.loc[valid],
                mode="markers", name=label, marker={"symbol": symbol, "size": 10},
            ))
    if insulin_chart.data:
        insulin_chart.update_layout(
            yaxis_title="Insulin (recorded value)", xaxis_title="Time", height=260,
            xaxis_range=[pd.Timestamp(selected_date), pd.Timestamp(selected_date) + pd.Timedelta(days=1)],
        )
        st.plotly_chart(insulin_chart)
    else:
        st.info("No numeric insulin entries for this date. This does not establish that no insulin was taken.")
    st.caption("Values are shown as recorded; units still need verification against the source documentation. This view does not establish causes of glucose changes.")

with records_tab:
    for label, table in [("Food entries", food_day), ("Insulin records", insulin_day), ("Glucose records", glucose_day)]:
        st.subheader(label)
        if table.empty:
            st.info("No entries with a valid timestamp on this date.")
        else:
            st.dataframe(table, hide_index=True)

with quality_tab:
    st.write("These checks cover all records for the selected participant, not just the selected date.")
    quality = quality_summary(tables)
    st.dataframe(quality, hide_index=True)
    bad_times = int(quality["Missing or invalid timestamps"].sum())
    if bad_times:
        st.warning(f"{bad_times} records have missing or invalid timestamps and cannot appear in the dated timeline.")
    st.write(f"Repeated CGM timestamps: {int(cgm['timestamp'].duplicated().sum())}")
    st.write(f"Missing or nonnumeric CGM values: {int(cgm['glucose'].isna().sum())}")
    if cgm["gap_minutes"].notna().any():
        st.write(f"Largest interval between CGM readings: {cgm['gap_minutes'].max():.2f} minutes")
    else:
        st.info("There are too few timestamped CGM readings to calculate intervals.")
    st.caption("Missing comments or insulin fields are retained. Food entries are not yet labelled as confirmed meals.")
    for name, table in tables.items():
        undated = table.loc[table["timestamp"].isna()]
        if not undated.empty:
            with st.expander(f"Review undated {name} records ({len(undated)})"):
                st.dataframe(undated, hide_index=True)
