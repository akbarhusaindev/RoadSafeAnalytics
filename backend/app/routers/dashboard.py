from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.analytics.dashboard import build_dashboard_summary
from app.api.deps import get_accident_filters
from app.database.session import get_db
from app.schemas.analytics import DashboardSummaryResponse
from app.schemas.common import AccidentFilters
from app.services.accident_service import load_filtered_dataframe

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    """Return dynamic KPI cards and summary chart series computed from database records."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_dashboard_summary(dataset, df)
