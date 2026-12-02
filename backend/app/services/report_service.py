import io
import json
from datetime import datetime, timezone

import pandas as pd

from app.analytics.dashboard import build_dashboard_summary
from app.analytics.location_analysis import build_risk_assessment
from app.analytics.time_analysis import build_time_analysis
from app.analytics.weather_analysis import build_weather_analysis
from app.models.accident import Dataset


def export_records_csv(df: pd.DataFrame) -> str:
    """Serialize filtered accident records DataFrame to CSV string."""
    export_cols = [
        "id",
        "source_record_id",
        "accident_date",
        "hour",
        "day_name",
        "time_of_day_period",
        "season",
        "location_name",
        "area_type",
        "road_type",
        "speed_limit",
        "severity",
        "fatalities",
        "injuries",
        "casualties",
        "vehicles_count",
        "weather_condition",
        "road_surface_condition",
        "light_condition",
        "latitude",
        "longitude",
    ]
    available = [c for c in export_cols if c in df.columns]
    buf = io.StringIO()
    df[available].to_csv(buf, index=False)
    return buf.getvalue()


def build_analytical_summary_json(dataset: Dataset, df: pd.DataFrame) -> str:
    """Generate a comprehensive structured analytical report JSON."""
    dash = build_dashboard_summary(dataset, df)
    time_rep = build_time_analysis(dataset.id, df)
    weather_rep = build_weather_analysis(dataset.id, df)
    risk_rep = build_risk_assessment(dataset.id, df)

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "id": dataset.id,
            "name": dataset.name,
            "filename": dataset.filename,
            "source_description": dataset.source_description,
            "row_count_raw": dataset.row_count_raw,
            "row_count_cleaned": dataset.row_count_cleaned,
            "duplicates_removed": dataset.duplicates_removed,
            "missing_coords_count": dataset.missing_coords_count,
        },
        "kpis": dash.kpis.model_dump(),
        "severity_distribution": [s.model_dump() for s in dash.severity_distribution],
        "time_insights": {
            "peak_hours": time_rep.peak_hours,
            "peak_days": time_rep.peak_days,
            "peak_months": time_rep.peak_months,
            "insights": time_rep.insights,
        },
        "weather_and_road": {
            "correlation_disclaimer": weather_rep.correlation_disclaimer,
            "patterns": weather_rep.patterns,
            "top_weather": [w.model_dump() for w in weather_rep.by_weather[:5]],
            "top_road_surface": [r.model_dump() for r in weather_rep.by_road_surface[:5]],
        },
        "risk_assessment": {
            "methodology": risk_rep.methodology,
            "distinction_note": risk_rep.distinction_note,
            "summary_counts": risk_rep.summary_counts,
            "top_10_zones": [z.model_dump() for z in risk_rep.zones[:10]],
        },
    }
    return json.dumps(payload, indent=2)


def build_analytical_report_markdown(dataset: Dataset, df: pd.DataFrame) -> str:
    """Generate a clean Markdown accident analysis report suitable for download/documentation."""
    dash = build_dashboard_summary(dataset, df)
    time_rep = build_time_analysis(dataset.id, df)
    weather_rep = build_weather_analysis(dataset.id, df)
    risk_rep = build_risk_assessment(dataset.id, df)

    lines = [
        f"# RoadSafe Analytics — Road Accident Analysis Report",
        f"",
        f"- **Generated (UTC)**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"- **Dataset**: {dataset.name} (`{dataset.filename}`)",
        f"- **Source**: {dataset.source_description}",
        f"- **Data Quality**: {dataset.row_count_raw} raw rows → {dataset.row_count_cleaned} cleaned rows ({dataset.duplicates_removed} duplicates removed, {dataset.missing_coords_count} records missing coordinates)",
        f"",
        f"## 1. Key Performance Indicators (Filtered Scope)",
        f"| Metric | Value |",
        f"| --- | ---: |",
        f"| Total Accidents | {dash.kpis.total_accidents:,} |",
        f"| Total Fatalities | {dash.kpis.total_fatalities:,} |",
        f"| Total Injuries | {dash.kpis.total_injuries:,} |",
        f"| Average Accidents / Day | {dash.kpis.avg_accidents_per_day:.2f} |",
        f"| High-Risk Zones | {dash.kpis.high_risk_locations} |",
        f"| Records with Valid Coordinates | {dash.kpis.records_with_coordinates:,} |",
        f"",
        f"## 2. Severity Distribution",
        f"| Severity | Accidents | Share (%) | Fatalities | Injuries |",
        f"| --- | ---: | ---: | ---: | ---: |",
    ]
    for item in dash.severity_distribution:
        lines.append(
            f"| {item.label} | {item.count:,} | {item.percentage:.2f}% | {item.fatalities:,} | {item.injuries:,} |"
        )

    lines.extend(["", "## 3. Temporal Patterns"])
    for ins in time_rep.insights:
        lines.append(f"- {ins}")

    lines.extend(["", "## 4. Weather & Road Surface Observations", f"> {weather_rep.correlation_disclaimer}", ""])
    for pat in weather_rep.patterns:
        lines.append(f"- {pat}")

    lines.extend(
        [
            "",
            "## 5. Top High-Risk Locations",
            f"> {risk_rep.distinction_note}",
            "",
            "| Location | Risk Level | Risk Score | Accidents | Fatal | Serious | Fatalities |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for z in risk_rep.zones[:15]:
        lines.append(
            f"| {z.location_name} | {z.risk_level} | {z.risk_score:.2f} | {z.accident_count:,} | {z.fatal_count} | {z.serious_count} | {z.fatalities} |"
        )

    return "\n".join(lines) + "\n"
