from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_accident_filters
from app.database.session import get_db
from app.schemas.accident import PaginatedAccidentsResponse
from app.schemas.common import AccidentFilters
from app.services.accident_service import get_paginated_accidents

router = APIRouter(prefix="/api/accidents", tags=["Accidents"])


@router.get("", response_model=PaginatedAccidentsResponse)
def list_accidents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=5, le=200),
    sort_by: str = Query(default="accident_date"),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> PaginatedAccidentsResponse:
    """Return paginated, sortable, and filtered accident records."""
    return get_paginated_accidents(
        db=db,
        filters=filters,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )
