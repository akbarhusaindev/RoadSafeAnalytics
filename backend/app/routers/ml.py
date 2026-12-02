from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.machine_learning.severity_models import (
    get_ml_evaluation,
    predict_severity,
    train_and_evaluate_models,
)
from app.schemas.common import AccidentFilters
from app.schemas.ml import (
    MLEvaluationResponse,
    MLTrainRequest,
    SeverityPredictRequest,
    SeverityPredictResponse,
)
from app.services.accident_service import load_filtered_dataframe
from app.services.dataset_service import resolve_dataset

router = APIRouter(prefix="/api/ml", tags=["Machine Learning"])


@router.post("/train", response_model=MLEvaluationResponse)
def train_ml_models(
    req: MLTrainRequest,
    db: Session = Depends(get_db),
) -> MLEvaluationResponse:
    """Train Random Forest, Decision Tree, Logistic Regression, and K-Means without data leakage."""
    dataset, df = load_filtered_dataframe(db, AccidentFilters(dataset_id=req.dataset_id))
    return train_and_evaluate_models(db=db, dataset_id=dataset.id, df=df, req=req)


@router.get("/evaluation", response_model=MLEvaluationResponse)
def get_evaluation(
    dataset_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
) -> MLEvaluationResponse:
    """Retrieve persisted evaluation metrics, confusion matrices, and feature importances."""
    dataset = resolve_dataset(db, dataset_id)
    return get_ml_evaluation(db, dataset.id)


@router.post("/predict", response_model=SeverityPredictResponse)
def predict_accident_severity(
    req: SeverityPredictRequest,
    db: Session = Depends(get_db),
) -> SeverityPredictResponse:
    """Predict conditional accident severity class from pre-crash roadway/weather parameters."""
    dataset = resolve_dataset(db, req.dataset_id)
    return predict_severity(db=db, dataset_id=dataset.id, req=req)
