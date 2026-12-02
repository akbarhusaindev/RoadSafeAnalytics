from typing import Any, Dict, List

import pandas as pd

from app.schemas.analytics import ConditionSeverityStat, WeatherAnalysisResponse

CORRELATION_DISCLAIMER = (
    "Correlation Notice: Weather, lighting, and road-surface statistics represent observed "
    "co-occurrence in historical accident reports. Environmental conditions correlate with crash "
    "severity and volume but do not by themselves establish sole causation (driver behavior, "
    "traffic exposure, and speed also contribute)."
)


def _condition_stats(df: pd.DataFrame, col: str, limit: int = 12) -> List[ConditionSeverityStat]:
    if df.empty or col not in df.columns:
        return []
    work = df.copy()
    work[col] = work[col].fillna("Unknown").astype(str)
    work["is_severe"] = work["severity"].isin(["Fatal", "Serious"]).astype(int)

    grouped = (
        work.groupby(col, as_index=False)
        .agg(
            total_accidents=("id", "count"),
            fatal_or_serious_count=("is_severe", "sum"),
            total_fatalities=("fatalities", "sum"),
            total_injuries=("injuries", "sum"),
        )
        .sort_values("total_accidents", ascending=False)
        .head(limit)
    )

    stats: List[ConditionSeverityStat] = []
    for r in grouped.to_dict(orient="records"):
        tot = int(r["total_accidents"])
        sev = int(r["fatal_or_serious_count"])
        stats.append(
            ConditionSeverityStat(
                condition=str(r[col]),
                total_accidents=tot,
                fatal_or_serious_count=sev,
                fatal_or_serious_rate_pct=round((sev / max(tot, 1)) * 100.0, 2),
                total_fatalities=int(r["total_fatalities"]),
                total_injuries=int(r["total_injuries"]),
            )
        )
    return stats


def build_weather_analysis(dataset_id: int, df: pd.DataFrame) -> WeatherAnalysisResponse:
    """Analyze accident distributions and severity rates across weather, road surface, and light."""
    if df.empty:
        return WeatherAnalysisResponse(
            dataset_id=dataset_id,
            correlation_disclaimer=CORRELATION_DISCLAIMER,
            by_weather=[],
            by_road_surface=[],
            by_light_condition=[],
            weather_road_matrix=[],
            patterns=[],
        )

    by_weather = _condition_stats(df, "weather_condition")
    by_road = _condition_stats(df, "road_surface_condition")
    by_light = _condition_stats(df, "light_condition")

    # Top weather x road surface matrix
    work = df.copy()
    work["weather_condition"] = work["weather_condition"].fillna("Unknown")
    work["road_surface_condition"] = work["road_surface_condition"].fillna("Unknown")
    matrix_df = (
        work.groupby(["weather_condition", "road_surface_condition"], as_index=False)
        .agg(count=("id", "count"))
        .sort_values("count", ascending=False)
        .head(15)
    )
    weather_road_matrix: List[Dict[str, Any]] = [
        {
            "weather": str(r["weather_condition"]),
            "road_surface": str(r["road_surface_condition"]),
            "count": int(r["count"]),
        }
        for r in matrix_df.to_dict(orient="records")
    ]

    patterns: List[str] = []
    if by_weather:
        top_w = by_weather[0]
        patterns.append(
            f"Most crashes occurred under '{top_w.condition}' ({top_w.total_accidents} crashes; "
            f"{top_w.fatal_or_serious_rate_pct}% Fatal/Serious)."
        )
        known_w = [w for w in by_weather if w.total_accidents >= 15 and w.condition != "Unknown"]
        if known_w:
            highest_sev_w = max(known_w, key=lambda x: x.fatal_or_serious_rate_pct)
            patterns.append(
                f"Among conditions with >=15 crashes, '{highest_sev_w.condition}' shows the highest "
                f"Fatal/Serious proportion at {highest_sev_w.fatal_or_serious_rate_pct}%."
            )
    if by_road:
        known_r = [r for r in by_road if r.total_accidents >= 15 and r.condition != "Unknown"]
        if known_r:
            highest_sev_r = max(known_r, key=lambda x: x.fatal_or_serious_rate_pct)
            patterns.append(
                f"Road surface '{highest_sev_r.condition}' exhibits a {highest_sev_r.fatal_or_serious_rate_pct}% "
                f"Fatal/Serious rate across {highest_sev_r.total_accidents} incidents."
            )
    if by_light:
        known_l = [l for l in by_light if l.total_accidents >= 15 and l.condition != "Unknown"]
        if known_l:
            highest_sev_l = max(known_l, key=lambda x: x.fatal_or_serious_rate_pct)
            patterns.append(
                f"Lighting '{highest_sev_l.condition}' shows a {highest_sev_l.fatal_or_serious_rate_pct}% "
                f"Fatal/Serious rate ({highest_sev_l.total_accidents} crashes)."
            )

    return WeatherAnalysisResponse(
        dataset_id=dataset_id,
        correlation_disclaimer=CORRELATION_DISCLAIMER,
        by_weather=by_weather,
        by_road_surface=by_road,
        by_light_condition=by_light,
        weather_road_matrix=weather_road_matrix,
        patterns=patterns,
    )
