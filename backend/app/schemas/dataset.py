from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    non_null_count: int
    missing_count: int
    missing_pct: float
    sample_values: List[Any] = Field(default_factory=list)


class DatasetPreviewResponse(BaseModel):
    filename: str
    total_rows: int
    columns: List[ColumnInfo]
    suggested_mapping: Dict[str, Optional[str]]
    preview_rows: List[Dict[str, Any]]
    detected_format: str


class DatasetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source_description: str
    filename: str
    row_count_raw: int
    row_count_cleaned: int
    duplicates_removed: int
    missing_coords_count: int
    column_mapping: Dict[str, Any]
    columns_summary: List[Dict[str, Any]]
    is_sample: bool
    created_at: datetime


class DatasetFilterOptions(BaseModel):
    dataset_id: Optional[int] = None
    total_in_dataset: int = 0
    matching_count: int = 0
    years: List[int] = Field(default_factory=list)
    locations: List[str] = Field(default_factory=list)
    severities: List[str] = Field(default_factory=list)
    weather_conditions: List[str] = Field(default_factory=list)
    road_surfaces: List[str] = Field(default_factory=list)
    min_date: Optional[str] = None
    max_date: Optional[str] = None
