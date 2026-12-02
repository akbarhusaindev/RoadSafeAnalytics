from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class AccidentFilters(BaseModel):
    """Shared filter parameters across dashboard, analytics, map, and export endpoints."""

    dataset_id: Optional[int] = Field(default=None, description="Target dataset ID; defaults to latest dataset")
    year: Optional[int] = Field(default=None, description="Filter by calendar year")
    date_from: Optional[date] = Field(default=None, description="Inclusive start date (YYYY-MM-DD)")
    date_to: Optional[date] = Field(default=None, description="Inclusive end date (YYYY-MM-DD)")
    location: Optional[str] = Field(default=None, description="Filter by location / region name")
    severity: Optional[str] = Field(default=None, description="Filter by accident severity label")
    weather: Optional[str] = Field(default=None, description="Filter by weather condition")
    road_surface: Optional[str] = Field(default=None, description="Filter by road surface condition")
