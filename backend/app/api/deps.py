from datetime import date
from typing import Optional

from fastapi import Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.common import AccidentFilters


def _parse_optional_date(val: Optional[str], field_name: str) -> Optional[date]:
    if not val or not val.strip():
        return None
    try:
        parsed = date.fromisoformat(val.strip())
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name} '{val}'. Expected YYYY-MM-DD.",
        ) from exc
    if not (1900 <= parsed.year <= 2200):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} year must be between 1900 and 2200.",
        )
    return parsed


def get_accident_filters(
    dataset_id: Optional[int] = Query(default=None, description="Dataset ID (defaults to latest)"),
    year: Optional[int] = Query(default=None, ge=1900, le=2200, description="Calendar year"),
    date_from: Optional[str] = Query(default=None, description="Start date YYYY-MM-DD"),
    date_to: Optional[str] = Query(default=None, description="End date YYYY-MM-DD"),
    location: Optional[str] = Query(default=None, description="Location / region name"),
    severity: Optional[str] = Query(default=None, description="Severity label"),
    weather: Optional[str] = Query(default=None, description="Weather condition"),
    road_surface: Optional[str] = Query(default=None, description="Road surface condition"),
) -> AccidentFilters:
    """Shared dependency parsing query filters consistently across analytical endpoints."""
    d_from = _parse_optional_date(date_from, "date_from")
    d_to = _parse_optional_date(date_to, "date_to")
    if d_from and d_to and d_from > d_to:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="date_from cannot be after date_to.",
        )
    return AccidentFilters(
        dataset_id=dataset_id,
        year=year,
        date_from=d_from,
        date_to=d_to,
        location=location or None,
        severity=severity or None,
        weather=weather or None,
        road_surface=road_surface or None,
    )


DBSession = Depends(get_db)
