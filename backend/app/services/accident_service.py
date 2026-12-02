import math
from typing import Tuple

import pandas as pd
from sqlalchemy import asc, desc
from sqlalchemy.orm import Query, Session

from app.models.accident import AccidentRecord, Dataset
from app.schemas.accident import AccidentRecordOut, PaginatedAccidentsResponse
from app.schemas.common import AccidentFilters
from app.services.dataset_service import resolve_dataset

SORTABLE_COLUMNS = {
    "accident_date": AccidentRecord.accident_date,
    "hour": AccidentRecord.hour,
    "severity": AccidentRecord.severity_rank,
    "location_name": AccidentRecord.location_name,
    "fatalities": AccidentRecord.fatalities,
    "injuries": AccidentRecord.injuries,
    "casualties": AccidentRecord.casualties,
    "speed_limit": AccidentRecord.speed_limit,
}


def apply_accident_filters(query: Query, dataset_id: int, filters: AccidentFilters) -> Query:
    """Apply standardized filter predicates to an AccidentRecord SQLAlchemy query."""
    query = query.filter(AccidentRecord.dataset_id == dataset_id)
    if filters.year is not None:
        query = query.filter(AccidentRecord.year == filters.year)
    if filters.date_from is not None:
        query = query.filter(AccidentRecord.accident_date >= filters.date_from)
    if filters.date_to is not None:
        query = query.filter(AccidentRecord.accident_date <= filters.date_to)
    if filters.location:
        query = query.filter(AccidentRecord.location_name == filters.location)
    if filters.severity:
        query = query.filter(AccidentRecord.severity == filters.severity)
    if filters.weather:
        query = query.filter(AccidentRecord.weather_condition == filters.weather)
    if filters.road_surface:
        query = query.filter(AccidentRecord.road_surface_condition == filters.road_surface)
    return query


def load_filtered_dataframe(db: Session, filters: AccidentFilters) -> Tuple[Dataset, pd.DataFrame]:
    """Resolve target dataset and return filtered records as a Pandas DataFrame."""
    dataset = resolve_dataset(db, filters.dataset_id)
    query = apply_accident_filters(db.query(AccidentRecord), dataset.id, filters)
    rows = query.with_entities(
        AccidentRecord.id,
        AccidentRecord.source_record_id,
        AccidentRecord.accident_datetime,
        AccidentRecord.accident_date,
        AccidentRecord.hour,
        AccidentRecord.day_of_week,
        AccidentRecord.day_name,
        AccidentRecord.month,
        AccidentRecord.year,
        AccidentRecord.is_weekend,
        AccidentRecord.time_of_day_period,
        AccidentRecord.season,
        AccidentRecord.latitude,
        AccidentRecord.longitude,
        AccidentRecord.location_name,
        AccidentRecord.area_type,
        AccidentRecord.road_type,
        AccidentRecord.speed_limit,
        AccidentRecord.severity,
        AccidentRecord.severity_rank,
        AccidentRecord.fatalities,
        AccidentRecord.injuries,
        AccidentRecord.casualties,
        AccidentRecord.vehicles_count,
        AccidentRecord.weather_condition,
        AccidentRecord.road_surface_condition,
        AccidentRecord.light_condition,
    ).all()

    columns = [
        "id",
        "source_record_id",
        "accident_datetime",
        "accident_date",
        "hour",
        "day_of_week",
        "day_name",
        "month",
        "year",
        "is_weekend",
        "time_of_day_period",
        "season",
        "latitude",
        "longitude",
        "location_name",
        "area_type",
        "road_type",
        "speed_limit",
        "severity",
        "severity_rank",
        "fatalities",
        "injuries",
        "casualties",
        "vehicles_count",
        "weather_condition",
        "road_surface_condition",
        "light_condition",
    ]
    df = pd.DataFrame(rows, columns=columns)
    return dataset, df


def get_paginated_accidents(
    db: Session,
    filters: AccidentFilters,
    page: int = 1,
    page_size: int = 25,
    sort_by: str = "accident_date",
    sort_dir: str = "desc",
) -> PaginatedAccidentsResponse:
    """Return paginated and sorted accident records for table views."""
    dataset = resolve_dataset(db, filters.dataset_id)
    query = apply_accident_filters(db.query(AccidentRecord), dataset.id, filters)
    total = query.count()

    sort_col = SORTABLE_COLUMNS.get(sort_by, AccidentRecord.accident_date)
    order_expr = desc(sort_col) if sort_dir.lower() == "desc" else asc(sort_col)

    offset = (page - 1) * page_size
    items = (
        query.order_by(order_expr, AccidentRecord.id.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1

    return PaginatedAccidentsResponse(
        items=[AccidentRecordOut.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
