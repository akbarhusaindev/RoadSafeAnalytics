from typing import Dict, List

import numpy as np
import pandas as pd

from app.schemas.analytics import (
    HeatPoint,
    LocationAnalysisResponse,
    LocationZoneSummary,
    MapPoint,
    RiskAssessmentResponse,
)

RISK_METHODOLOGY = (
    "Historical Zone Risk Index is computed per road/police region using a severity-weighted "
    "composite formula: Raw Weight = (5 × Fatal Crashes) + (3 × Serious Crashes) + (1 × Slight/PDO Crashes), "
    "normalized to a 0–100 scale against the highest-burden zone in the filtered dataset. "
    "Classification thresholds follow empirical quantiles across observed zones: "
    "High Risk (score >= 66.7 or top 25% of zones with >= 5 crashes), "
    "Medium Risk (score between 33.3 and 66.7), and Low Risk (score < 33.3)."
)

RISK_DISTINCTION_NOTE = (
    "Important: Risk levels classify historical accident concentration and severity burden "
    "observed in past records. They are descriptive prioritization indicators for road-safety "
    "audits and do not predict the probability of a future collision at a specific date."
)


def compute_location_zones(df: pd.DataFrame) -> List[LocationZoneSummary]:
    """Aggregate filtered records by location_name and compute deterministic risk scores."""
    if df.empty:
        return []

    work = df.copy()
    work["location_name"] = work["location_name"].fillna("Unspecified")
    work["is_fatal"] = (work["severity"] == "Fatal").astype(int)
    work["is_serious"] = (work["severity"] == "Serious").astype(int)

    grouped = (
        work.groupby("location_name", as_index=False)
        .agg(
            accident_count=("id", "count"),
            fatal_count=("is_fatal", "sum"),
            serious_count=("is_serious", "sum"),
            fatalities=("fatalities", "sum"),
            injuries=("injuries", "sum"),
            avg_latitude=("latitude", "mean"),
            avg_longitude=("longitude", "mean"),
        )
    )

    other_count = (
        grouped["accident_count"] - grouped["fatal_count"] - grouped["serious_count"]
    ).clip(lower=0)
    raw_weight = (
        grouped["fatal_count"] * 5.0
        + grouped["serious_count"] * 3.0
        + other_count * 1.0
    )
    max_weight = float(raw_weight.max()) if len(raw_weight) > 0 and raw_weight.max() > 0 else 1.0
    grouped["risk_score"] = ((raw_weight / max_weight) * 100.0).round(2)

    q75 = float(np.percentile(grouped["risk_score"], 75)) if len(grouped) >= 4 else 66.7
    high_cutoff = min(66.7, max(45.0, q75))

    def _classify(row: pd.Series) -> str:
        score = float(row["risk_score"])
        count = int(row["accident_count"])
        if count >= 5 and (score >= high_cutoff or int(row["fatal_count"]) >= 3):
            return "High Risk"
        if score >= 33.3 or count >= 10:
            return "Medium Risk"
        return "Low Risk"

    grouped["risk_level"] = grouped.apply(_classify, axis=1)
    grouped = grouped.sort_values(["risk_score", "accident_count"], ascending=[False, False])

    zones: List[LocationZoneSummary] = []
    for row in grouped.to_dict(orient="records"):
        avg_lat = row.get("avg_latitude")
        avg_lon = row.get("avg_longitude")
        zones.append(
            LocationZoneSummary(
                location_name=str(row["location_name"]),
                accident_count=int(row["accident_count"]),
                fatal_count=int(row["fatal_count"]),
                serious_count=int(row["serious_count"]),
                fatalities=int(row["fatalities"]),
                injuries=int(row["injuries"]),
                avg_latitude=round(float(avg_lat), 6) if pd.notna(avg_lat) else None,
                avg_longitude=round(float(avg_lon), 6) if pd.notna(avg_lon) else None,
                risk_score=float(row["risk_score"]),
                risk_level=str(row["risk_level"]),
            )
        )
    return zones


def build_location_analysis(
    dataset_id: int, df: pd.DataFrame, max_markers: int = 1200
) -> LocationAnalysisResponse:
    """Build real-coordinate map markers, heatmap density points, and top risky zones."""
    zones = compute_location_zones(df)
    if df.empty:
        return LocationAnalysisResponse(
            dataset_id=dataset_id,
            total_mapped_records=0,
            excluded_missing_coordinates=0,
            bounds=None,
            markers=[],
            heatmap_points=[],
            top_locations=[],
        )

    valid_geo = df.dropna(subset=["latitude", "longitude"]).copy()
    excluded = int(len(df) - len(valid_geo))
    total_mapped = int(len(valid_geo))

    bounds = None
    if total_mapped > 0:
        bounds = {
            "min_lat": float(valid_geo["latitude"].min()),
            "max_lat": float(valid_geo["latitude"].max()),
            "min_lon": float(valid_geo["longitude"].min()),
            "max_lon": float(valid_geo["longitude"].max()),
            "center_lat": float(valid_geo["latitude"].mean()),
            "center_lon": float(valid_geo["longitude"].mean()),
        }

    # Prioritize fatal & serious points first when capping markers for Leaflet performance
    marker_df = valid_geo.sort_values(
        ["severity_rank", "accident_date"], ascending=[False, False]
    ).head(max_markers)

    markers: List[MapPoint] = []
    for row in marker_df.to_dict(orient="records"):
        d_val = row.get("accident_date")
        markers.append(
            MapPoint(
                id=int(row["id"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                severity=row.get("severity"),
                location_name=row.get("location_name"),
                accident_date=d_val.isoformat() if d_val is not None and pd.notna(d_val) else None,
                hour=int(row["hour"]) if pd.notna(row.get("hour")) else None,
                weather_condition=row.get("weather_condition"),
                road_surface_condition=row.get("road_surface_condition"),
                fatalities=int(row.get("fatalities") or 0),
                injuries=int(row.get("injuries") or 0),
                casualties=int(row.get("casualties") or 0),
                speed_limit=int(row["speed_limit"]) if pd.notna(row.get("speed_limit")) else None,
            )
        )

    heat_df = valid_geo.head(4000)
    heatmap_points: List[HeatPoint] = []
    for row in heat_df.to_dict(orient="records"):
        rank = int(row.get("severity_rank") or 1)
        intensity = min(1.0, 0.35 + (rank - 1) * 0.22)
        heatmap_points.append(
            HeatPoint(
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                intensity=round(intensity, 2),
            )
        )

    return LocationAnalysisResponse(
        dataset_id=dataset_id,
        total_mapped_records=total_mapped,
        excluded_missing_coordinates=excluded,
        bounds=bounds,
        markers=markers,
        heatmap_points=heatmap_points,
        top_locations=zones[:25],
    )


def build_risk_assessment(dataset_id: int, df: pd.DataFrame) -> RiskAssessmentResponse:
    """Return full risk zone classification and methodology explanation."""
    zones = compute_location_zones(df)
    summary_counts: Dict[str, int] = {"High Risk": 0, "Medium Risk": 0, "Low Risk": 0}
    for z in zones:
        summary_counts[z.risk_level] = summary_counts.get(z.risk_level, 0) + 1

    return RiskAssessmentResponse(
        dataset_id=dataset_id,
        methodology=RISK_METHODOLOGY,
        thresholds={
            "High Risk": "Normalized severity-weighted score >= empirical 75th percentile (capped at 66.7) with >= 5 accidents, or >= 3 fatal crashes",
            "Medium Risk": "Normalized score >= 33.3 or >= 10 accidents without meeting High Risk threshold",
            "Low Risk": "Normalized score < 33.3 and < 10 accidents",
        },
        distinction_note=RISK_DISTINCTION_NOTE,
        summary_counts=summary_counts,
        zones=zones,
    )
