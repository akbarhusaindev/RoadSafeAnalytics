from typing import List

import pandas as pd

from app.analytics.location_analysis import compute_location_zones
from app.models.accident import Dataset
from app.schemas.analytics import DashboardKPIs, DashboardSummaryResponse, LabelCount

MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _aggregate_counts(df: pd.DataFrame, col: str, limit: int | None = None) -> List[LabelCount]:
    if df.empty or col not in df.columns:
        return []
    total = max(len(df), 1)
    work = df.copy()
    work[col] = work[col].fillna("Unknown").astype(str)
    grouped = (
        work.groupby(col, as_index=False)
        .agg(count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum"))
        .sort_values("count", ascending=False)
    )
    if limit:
        grouped = grouped.head(limit)
    return [
        LabelCount(
            label=str(r[col]),
            count=int(r["count"]),
            fatalities=int(r["fatalities"]),
            injuries=int(r["injuries"]),
            percentage=round((int(r["count"]) / total) * 100.0, 2),
        )
        for r in grouped.to_dict(orient="records")
    ]


def build_dashboard_summary(dataset: Dataset, df: pd.DataFrame) -> DashboardSummaryResponse:
    """Compute all Dashboard KPIs and chart series from filtered database records."""
    if df.empty:
        return DashboardSummaryResponse(
            dataset_id=dataset.id,
            dataset_name=dataset.name,
            source_description=dataset.source_description,
            kpis=DashboardKPIs(
                total_accidents=0,
                total_fatalities=0,
                total_injuries=0,
                avg_accidents_per_day=0.0,
                high_risk_locations=0,
                date_span_days=0,
                records_with_coordinates=0,
            ),
            monthly_trends=[],
            day_of_week=[],
            hourly_distribution=[],
            severity_distribution=[],
            weather_stats=[],
            road_condition_stats=[],
        )

    total_accidents = int(len(df))
    total_fatalities = int(df["fatalities"].sum())
    total_injuries = int(df["injuries"].sum())
    records_with_coords = int(df[["latitude", "longitude"]].dropna().shape[0])

    valid_dates = pd.to_datetime(df["accident_date"], errors="coerce").dropna()
    if not valid_dates.empty:
        span_days = int((valid_dates.max() - valid_dates.min()).days) + 1
        avg_per_day = round(total_accidents / max(span_days, 1), 2)
    else:
        span_days = 0
        avg_per_day = 0.0

    zones = compute_location_zones(df)
    high_risk_count = sum(1 for z in zones if z.risk_level == "High Risk")

    # Monthly trend sorted chronologically (YYYY-MM)
    monthly_trends: List[LabelCount] = []
    if not valid_dates.empty:
        m_df = df.copy()
        m_df["ym"] = pd.to_datetime(m_df["accident_date"], errors="coerce").dt.to_period("M").astype(str)
        m_df = m_df[m_df["ym"] != "NaT"]
        m_grp = (
            m_df.groupby("ym", as_index=False)
            .agg(count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum"))
            .sort_values("ym")
        )
        monthly_trends = [
            LabelCount(
                label=str(r["ym"]),
                count=int(r["count"]),
                fatalities=int(r["fatalities"]),
                injuries=int(r["injuries"]),
                percentage=round((int(r["count"]) / total_accidents) * 100.0, 2),
            )
            for r in m_grp.to_dict(orient="records")
        ]

    # Day of week ordered Monday -> Sunday
    dow_map = {item.label: item for item in _aggregate_counts(df, "day_name")}
    day_of_week = [
        dow_map.get(day, LabelCount(label=day, count=0, fatalities=0, injuries=0, percentage=0.0))
        for day in DAY_ORDER
    ]

    # Hourly distribution 00 -> 23
    h_df = df.dropna(subset=["hour"]).copy()
    h_map = {}
    if not h_df.empty:
        h_df["hour_int"] = h_df["hour"].astype(int)
        h_grp = h_df.groupby("hour_int", as_index=False).agg(
            count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum")
        )
        for r in h_grp.to_dict(orient="records"):
            h_map[int(r["hour_int"])] = r
    hourly_distribution = [
        LabelCount(
            label=f"{h:02d}:00",
            count=int(h_map[h]["count"]) if h in h_map else 0,
            fatalities=int(h_map[h]["fatalities"]) if h in h_map else 0,
            injuries=int(h_map[h]["injuries"]) if h in h_map else 0,
            percentage=round(((int(h_map[h]["count"]) if h in h_map else 0) / total_accidents) * 100.0, 2),
        )
        for h in range(24)
    ]

    return DashboardSummaryResponse(
        dataset_id=dataset.id,
        dataset_name=dataset.name,
        source_description=dataset.source_description,
        kpis=DashboardKPIs(
            total_accidents=total_accidents,
            total_fatalities=total_fatalities,
            total_injuries=total_injuries,
            avg_accidents_per_day=avg_per_day,
            high_risk_locations=high_risk_count,
            date_span_days=span_days,
            records_with_coordinates=records_with_coords,
        ),
        monthly_trends=monthly_trends,
        day_of_week=day_of_week,
        hourly_distribution=hourly_distribution,
        severity_distribution=_aggregate_counts(df, "severity"),
        weather_stats=_aggregate_counts(df, "weather_condition", limit=10),
        road_condition_stats=_aggregate_counts(df, "road_surface_condition", limit=10),
    )
