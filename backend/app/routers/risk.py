from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.analytics.location_analysis import build_risk_assessment
from app.api.deps import get_accident_filters
from app.database.session import get_db
from app.machine_learning.hotspot_clustering import run_hotspot_kmeans
from app.schemas.analytics import HotspotsResponse, RiskAssessmentResponse
from app.schemas.common import AccidentFilters
from app.services.accident_service import load_filtered_dataframe

router = APIRouter(prefix="/api", tags=["Hotspots & Risk"])


@router.get("/hotspots", response_model=HotspotsResponse)
def get_hotspots(
    n_clusters: int = Query(default=8, ge=2, le=25),
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> HotspotsResponse:
    """Identify geographical accident hotspots using K-Means clustering on valid coordinates."""
    dataset, df = load_filtered_dataframe(db, filters)
    resp, _ = run_hotspot_kmeans(dataset_id=dataset.id, df=df, n_clusters=n_clusters)
    return resp


@router.get("/risk-assessment", response_model=RiskAssessmentResponse)
def get_risk_assessment(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> RiskAssessmentResponse:
    """Classify zones into Low, Medium, and High Risk based on historical severity-weighted burden."""
    dataset, df = load_filtered_dataframe(db, filters)
    return build_risk_assessment(dataset.id, df)
