from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class AccidentRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    source_record_id: Optional[str] = None
    accident_datetime: Optional[datetime] = None
    accident_date: Optional[date] = None
    hour: Optional[int] = None
    day_name: Optional[str] = None
    month: Optional[int] = None
    year: Optional[int] = None
    is_weekend: Optional[bool] = None
    time_of_day_period: Optional[str] = None
    season: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = None
    area_type: Optional[str] = None
    road_type: Optional[str] = None
    speed_limit: Optional[int] = None
    severity: Optional[str] = None
    fatalities: int
    injuries: int
    casualties: int
    vehicles_count: Optional[int] = None
    weather_condition: Optional[str] = None
    road_surface_condition: Optional[str] = None
    light_condition: Optional[str] = None


class PaginatedAccidentsResponse(BaseModel):
    items: List[AccidentRecordOut]
    total: int
    page: int
    page_size: int
    total_pages: int
