from typing import List

import pandas as pd

from app.analytics.dashboard import DAY_ORDER, MONTH_ABBR, _aggregate_counts
from app.schemas.analytics import LabelCount, TimeAnalysisResponse

SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]


def build_time_analysis(dataset_id: int, df: pd.DataFrame) -> TimeAnalysisResponse:
    """Compute multi-granularity temporal accident patterns and peak identifications."""
    if df.empty:
        return TimeAnalysisResponse(
            dataset_id=dataset_id,
            by_hour=[],
            by_day_of_week=[],
            by_month=[],
            by_year=[],
            weekday_vs_weekend=[],
            daytime_vs_nighttime=[],
            by_season=[],
            peak_hours=[],
            peak_days=[],
            peak_months=[],
            insights=[],
        )

    total = max(len(df), 1)

    # Hourly
    h_df = df.dropna(subset=["hour"]).copy()
    h_map = {}
    if not h_df.empty:
        h_df["h"] = h_df["hour"].astype(int)
        for r in (
            h_df.groupby("h", as_index=False)
            .agg(count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum"))
            .to_dict(orient="records")
        ):
            h_map[int(r["h"])] = r
    by_hour = [
        LabelCount(
            label=f"{h:02d}:00",
            count=int(h_map[h]["count"]) if h in h_map else 0,
            fatalities=int(h_map[h]["fatalities"]) if h in h_map else 0,
            injuries=int(h_map[h]["injuries"]) if h in h_map else 0,
            percentage=round(((int(h_map[h]["count"]) if h in h_map else 0) / total) * 100.0, 2),
        )
        for h in range(24)
    ]

    # Day of week
    dow_map = {item.label: item for item in _aggregate_counts(df, "day_name")}
    by_day = [
        dow_map.get(day, LabelCount(label=day, count=0, fatalities=0, injuries=0, percentage=0.0))
        for day in DAY_ORDER
    ]

    # Month (1..12)
    m_df = df.dropna(subset=["month"]).copy()
    m_map = {}
    if not m_df.empty:
        m_df["m"] = m_df["month"].astype(int)
        for r in (
            m_df.groupby("m", as_index=False)
            .agg(count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum"))
            .to_dict(orient="records")
        ):
            m_map[int(r["m"])] = r
    by_month = [
        LabelCount(
            label=MONTH_ABBR[m],
            count=int(m_map[m]["count"]) if m in m_map else 0,
            fatalities=int(m_map[m]["fatalities"]) if m in m_map else 0,
            injuries=int(m_map[m]["injuries"]) if m in m_map else 0,
            percentage=round(((int(m_map[m]["count"]) if m in m_map else 0) / total) * 100.0, 2),
        )
        for m in range(1, 13)
    ]

    # Year
    y_df = df.dropna(subset=["year"]).copy()
    by_year: List[LabelCount] = []
    if not y_df.empty:
        y_df["y"] = y_df["year"].astype(int).astype(str)
        by_year = sorted(_aggregate_counts(y_df, "y"), key=lambda x: x.label)

    # Weekday vs Weekend
    w_df = df.dropna(subset=["is_weekend"]).copy()
    w_df["day_group"] = w_df["is_weekend"].map(lambda x: "Weekend" if x else "Weekday")
    weekday_vs_weekend = _aggregate_counts(w_df, "day_group")

    # Daytime vs Nighttime
    daytime_vs_nighttime = _aggregate_counts(df, "time_of_day_period")

    # Season
    s_map = {item.label: item for item in _aggregate_counts(df, "season")}
    by_season = [
        s_map.get(s, LabelCount(label=s, count=0, fatalities=0, injuries=0, percentage=0.0))
        for s in SEASON_ORDER
    ]

    peak_hours = [x.label for x in sorted(by_hour, key=lambda i: i.count, reverse=True)[:3] if x.count > 0]
    peak_days = [x.label for x in sorted(by_day, key=lambda i: i.count, reverse=True)[:2] if x.count > 0]
    peak_months = [x.label for x in sorted(by_month, key=lambda i: i.count, reverse=True)[:3] if x.count > 0]

    insights: List[str] = []
    if peak_hours:
        top_h = sorted(by_hour, key=lambda i: i.count, reverse=True)[0]
        insights.append(
            f"Peak collision hour is {top_h.label} with {top_h.count} crashes ({top_h.percentage}% of filtered incidents)."
        )
    if peak_days:
        top_d = sorted(by_day, key=lambda i: i.count, reverse=True)[0]
        insights.append(
            f"{top_d.label} records the highest weekly frequency ({top_d.count} crashes)."
        )
    if peak_months:
        top_m = sorted(by_month, key=lambda i: i.count, reverse=True)[0]
        insights.append(
            f"{top_m.label} shows the highest monthly crash count ({top_m.count} crashes)."
        )
    if daytime_vs_nighttime:
        day_item = next((x for x in daytime_vs_nighttime if x.label == "Daytime"), None)
        night_item = next((x for x in daytime_vs_nighttime if x.label == "Nighttime"), None)
        if day_item and night_item:
            day_fat_rate = round((day_item.fatalities / max(day_item.count, 1)) * 100, 2)
            night_fat_rate = round((night_item.fatalities / max(night_item.count, 1)) * 100, 2)
            insights.append(
                f"Daytime accounts for {day_item.percentage}% of crashes (fatality rate {day_fat_rate}%), "
                f"while Nighttime accounts for {night_item.percentage}% (fatality rate {night_fat_rate}%)."
            )

    return TimeAnalysisResponse(
        dataset_id=dataset_id,
        by_hour=by_hour,
        by_day_of_week=by_day,
        by_month=by_month,
        by_year=by_year,
        weekday_vs_weekend=weekday_vs_weekend,
        daytime_vs_nighttime=daytime_vs_nighttime,
        by_season=by_season,
        peak_hours=peak_hours,
        peak_days=peak_days,
        peak_months=peak_months,
        insights=insights,
    )
