from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class LabelCount(BaseModel):
    label: str
    count: int
    fatalities: int = 0
    injuries: int = 0
    percentage: float = 0.0


class DashboardKPIs(BaseModel):
    total_accidents: int
    total_fatalities: int
    total_injuries: int
    avg_accidents_per_day: float
    high_risk_locations: int
    date_span_days: int
    records_with_coordinates: int


class DashboardSummaryResponse(BaseModel):
    dataset_id: int
    dataset_name: str
    source_description: str
    kpis: DashboardKPIs
    monthly_trends: List[LabelCount]
    day_of_week: List[LabelCount]
    hourly_distribution: List[LabelCount]
    severity_distribution: List[LabelCount]
    weather_stats: List[LabelCount]
    road_condition_stats: List[LabelCount]


class TimeAnalysisResponse(BaseModel):
    dataset_id: int
    by_hour: List[LabelCount]
    by_day_of_week: List[LabelCount]
    by_month: List[LabelCount]
    by_year: List[LabelCount]
    weekday_vs_weekend: List[LabelCount]
    daytime_vs_nighttime: List[LabelCount]
    by_season: List[LabelCount]
    peak_hours: List[str]
    peak_days: List[str]
    peak_months: List[str]
    insights: List[str]


class MapPoint(BaseModel):
    id: int
    latitude: float
    longitude: float
    severity: Optional[str] = None
    location_name: Optional[str] = None
    accident_date: Optional[str] = None
    hour: Optional[int] = None
    weather_condition: Optional[str] = None
    road_surface_condition: Optional[str] = None
    fatalities: int = 0
    injuries: int = 0
    casualties: int = 0
    speed_limit: Optional[int] = None


class HeatPoint(BaseModel):
    latitude: float
    longitude: float
    intensity: float


class LocationZoneSummary(BaseModel):
    location_name: str
    accident_count: int
    fatal_count: int
    serious_count: int
    fatalities: int
    injuries: int
    avg_latitude: Optional[float] = None
    avg_longitude: Optional[float] = None
    risk_score: float
    risk_level: str


class LocationAnalysisResponse(BaseModel):
    dataset_id: int
    total_mapped_records: int
    excluded_missing_coordinates: int
    bounds: Optional[Dict[str, float]] = None
    markers: List[MapPoint]
    heatmap_points: List[HeatPoint]
    top_locations: List[LocationZoneSummary]


class SeverityCrossItem(BaseModel):
    category: str
    counts: Dict[str, int]
    total: int


class SeverityAnalysisResponse(BaseModel):
    dataset_id: int
    distribution: List[LabelCount]
    fatality_trends: List[LabelCount]
    injury_totals: Dict[str, int]
    by_location: List[SeverityCrossItem]
    by_time_period: List[SeverityCrossItem]
    by_hour_group: List[SeverityCrossItem]


class ConditionSeverityStat(BaseModel):
    condition: str
    total_accidents: int
    fatal_or_serious_count: int
    fatal_or_serious_rate_pct: float
    total_fatalities: int
    total_injuries: int


class WeatherAnalysisResponse(BaseModel):
    dataset_id: int
    correlation_disclaimer: str
    by_weather: List[ConditionSeverityStat]
    by_road_surface: List[ConditionSeverityStat]
    by_light_condition: List[ConditionSeverityStat]
    weather_road_matrix: List[Dict[str, Any]]
    patterns: List[str]


class HotspotCluster(BaseModel):
    cluster_id: int
    centroid_lat: float
    centroid_lon: float
    accident_count: int
    fatal_count: int
    serious_count: int
    fatalities: int
    injuries: int
    dominant_location: str
    risk_score: float
    risk_level: str


class HotspotsResponse(BaseModel):
    dataset_id: int
    method: str
    silhouette_score: Optional[float] = None
    total_clustered_records: int
    hotspots: List[HotspotCluster]


class RiskAssessmentResponse(BaseModel):
    dataset_id: int
    methodology: str
    thresholds: Dict[str, str]
    distinction_note: str
    summary_counts: Dict[str, int]
    zones: List[LocationZoneSummary]
