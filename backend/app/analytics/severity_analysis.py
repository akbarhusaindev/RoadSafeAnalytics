from typing import Dict, List

import pandas as pd

from app.analytics.dashboard import _aggregate_counts
from app.schemas.analytics import LabelCount, SeverityAnalysisResponse, SeverityCrossItem


def _cross_tab_severity(df: pd.DataFrame, group_col: str, limit: int = 12) -> List[SeverityCrossItem]:
    if df.empty or group_col not in df.columns:
        return []
    work = df.copy()
    work[group_col] = work[group_col].fillna("Unknown").astype(str)
    work["severity"] = work["severity"].fillna("Unknown").astype(str)

    top_cats = (
        work.groupby(group_col)["id"]
        .count()
        .sort_values(ascending=False)
        .head(limit)
        .index.tolist()
    )
    sub = work[work[group_col].isin(top_cats)]
    ct = pd.crosstab(sub[group_col], sub["severity"])

    items: List[SeverityCrossItem] = []
    for cat in top_cats:
        if cat not in ct.index:
            continue
        row = ct.loc[cat]
        counts = {str(k): int(v) for k, v in row.items() if int(v) > 0}
        items.append(
            SeverityCrossItem(
                category=str(cat),
                counts=counts,
                total=int(sum(counts.values())),
            )
        )
    return items


def _hour_bucket(hour: object) -> str:
    if pd.isna(hour):
        return "Unknown"
    h = int(hour)
    if 6 <= h < 10:
        return "Morning Rush (06-09)"
    if 10 <= h < 16:
        return "Midday (10-15)"
    if 16 <= h < 20:
        return "Evening Rush (16-19)"
    return "Night / Late (20-05)"


def build_severity_analysis(dataset_id: int, df: pd.DataFrame) -> SeverityAnalysisResponse:
    """Analyze accident severity distribution, fatality trends, and time/location cross-tabs."""
    if df.empty:
        return SeverityAnalysisResponse(
            dataset_id=dataset_id,
            distribution=[],
            fatality_trends=[],
            injury_totals={"fatalities": 0, "injuries": 0, "casualties": 0},
            by_location=[],
            by_time_period=[],
            by_hour_group=[],
        )

    distribution = _aggregate_counts(df, "severity")

    valid_dates = pd.to_datetime(df["accident_date"], errors="coerce")
    m_df = df[valid_dates.notna()].copy()
    fatality_trends: List[LabelCount] = []
    if not m_df.empty:
        m_df["ym"] = valid_dates[valid_dates.notna()].dt.to_period("M").astype(str)
        m_grp = (
            m_df.groupby("ym", as_index=False)
            .agg(count=("id", "count"), fatalities=("fatalities", "sum"), injuries=("injuries", "sum"))
            .sort_values("ym")
        )
        total_f = max(int(df["fatalities"].sum()), 1)
        fatality_trends = [
            LabelCount(
                label=str(r["ym"]),
                count=int(r["fatalities"]),
                fatalities=int(r["fatalities"]),
                injuries=int(r["injuries"]),
                percentage=round((int(r["fatalities"]) / total_f) * 100.0, 2),
            )
            for r in m_grp.to_dict(orient="records")
        ]

    injury_totals: Dict[str, int] = {
        "fatalities": int(df["fatalities"].sum()),
        "injuries": int(df["injuries"].sum()),
        "casualties": int(df["casualties"].sum()),
    }

    h_df = df.copy()
    h_df["hour_group"] = h_df["hour"].map(_hour_bucket)

    return SeverityAnalysisResponse(
        dataset_id=dataset_id,
        distribution=distribution,
        fatality_trends=fatality_trends,
        injury_totals=injury_totals,
        by_location=_cross_tab_severity(df, "location_name", limit=10),
        by_time_period=_cross_tab_severity(df, "time_of_day_period", limit=5),
        by_hour_group=_cross_tab_severity(h_df, "hour_group", limit=5),
    )
