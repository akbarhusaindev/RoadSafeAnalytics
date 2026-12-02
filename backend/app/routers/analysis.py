from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.analytics.location_analysis import build_location_analysis
from app.analytics.severity_analysis import build_severity_analysis
from app.analytics.time_analysis import build_time_analysis
from app.analytics.weather_analysis import build_weather_analysis
from app.api.deps import get_accident_filters
from app.database.session import get_db
from app.schemas.analytics import (
    LocationAnalysisResponse,
    SeverityAnalysisResponse,
    TimeAnalysisResponse,
    WeatherAnalysisResponse,
)
from app.schemas.common import AccidentFilters
from app.services.accident_service import load_filtered_dataframe

router = APIRouter(prefix="/api/analysis", tags=["Analytics"])


@router.get("/time", response_model=TimeAnalysisResponse)
def analyze_time(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> TimeAnalysisResponse:
    """Analyze accident patterns by hour, day of week, month, year, weekday/weekend, day/night, and season."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_time_analysis(dataset.id, df)


@router.get("/location", response_model=LocationAnalysisResponse)
def analyze_location(
    max_markers: int = Query(default=1200, ge=50, le=5000),
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> LocationAnalysisResponse:
    """Return real-coordinate map markers, heatmap density points, and regional risk summaries."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_location_analysis(dataset.id, df, max_markers=max_markers)


@router.get("/severity", response_model=SeverityAnalysisResponse)
def analyze_severity(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> SeverityAnalysisResponse:
    """Analyze severity distribution, fatality trends, injury counts, and location/time cross-tabs."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_severity_analysis(dataset.id, df)


@router.get("/weather", response_model=WeatherAnalysisResponse)
def analyze_weather(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> WeatherAnalysisResponse:
    """Analyze correlations between weather, road surface, light conditions, and crash severity."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_weather_analysis(dataset.id, df)
