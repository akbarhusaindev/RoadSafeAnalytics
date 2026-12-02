from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MLTrainRequest(BaseModel):
    dataset_id: Optional[int] = None
    test_size: float = Field(default=0.2, ge=0.1, le=0.4)
    n_clusters: int = Field(default=8, ge=3, le=25)
    selected_features: Optional[List[str]] = None
    random_state: int = 42


class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float


class ModelEvaluationItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    task_type: str
    model_name: str
    target_column: Optional[str] = None
    feature_columns: List[str]
    metrics: Dict[str, Any]
    is_best: bool
    created_at: datetime


class MLEvaluationResponse(BaseModel):
    dataset_id: int
    severity_models: List[ModelEvaluationItem]
    hotspot_clustering: Optional[ModelEvaluationItem] = None
    leakage_prevention_notes: List[str]
    historical_vs_prediction_note: str


class SeverityPredictRequest(BaseModel):
    dataset_id: Optional[int] = None
    model_name: Optional[str] = None
    hour: int = Field(default=17, ge=0, le=23)
    day_of_week: int = Field(default=4, ge=0, le=6)
    month: int = Field(default=11, ge=1, le=12)
    speed_limit: int = Field(default=30, ge=5, le=130)
    vehicles_count: int = Field(default=2, ge=1, le=50)
    weather_condition: str = "Fine no high winds"
    road_surface_condition: str = "Dry"
    light_condition: str = "Daylight"
    road_type: str = "Single carriageway"
    area_type: str = "Urban"


class SeverityPredictResponse(BaseModel):
    model_used: str
    predicted_severity: str
    class_probabilities: Dict[str, float]
    disclaimer: str
