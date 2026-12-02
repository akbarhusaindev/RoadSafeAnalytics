from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from fastapi import HTTPException, status
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sqlalchemy.orm import Session

from app.database.config import get_settings
from app.machine_learning.hotspot_clustering import run_hotspot_kmeans
from app.machine_learning.preprocessing import build_preprocessor, select_safe_features
from app.models.accident import MLModelRun
from app.schemas.ml import (
    MLEvaluationResponse,
    MLTrainRequest,
    ModelEvaluationItem,
    SeverityPredictRequest,
    SeverityPredictResponse,
)

LEAKAGE_PREVENTION_NOTES = [
    "Post-crash outcome attributes (fatalities, injuries, casualties, severity_rank) are strictly excluded from the feature matrix.",
    "Train/test split is performed via stratified sampling BEFORE fitting any imputer, encoder, or scaler.",
    "All preprocessing transformers are encapsulated inside Scikit-learn Pipelines fit exclusively on training folds.",
    "Class weighting (class_weight='balanced') is used to counter severe-crash class imbalance without synthesizing fake records.",
]

HISTORICAL_VS_PREDICTION_NOTE = (
    "Historical frequency/risk zones summarize past recorded accidents by location, whereas "
    "supervised ML classifiers estimate the conditional severity category given pre-crash "
    "environmental and roadway conditions."
)


def _extract_feature_importances(pipeline: Pipeline, top_k: int = 10) -> List[Dict[str, Any]]:
    preprocessor = pipeline.named_steps["preprocessor"]
    clf = pipeline.named_steps["classifier"]
    try:
        feature_names = list(preprocessor.get_feature_names_out())
    except Exception:
        return []

    importances: Optional[np.ndarray] = None
    if hasattr(clf, "feature_importances_"):
        importances = clf.feature_importances_
    elif hasattr(clf, "coef_"):
        importances = np.mean(np.abs(clf.coef_), axis=0)

    if importances is None or len(importances) != len(feature_names):
        return []

    pairs = sorted(zip(feature_names, importances.tolist()), key=lambda x: x[1], reverse=True)[:top_k]
    return [
        {"feature": name.replace("num__", "").replace("cat__", ""), "importance": round(float(val), 4)}
        for name, val in pairs
    ]


def train_and_evaluate_models(
    db: Session, dataset_id: int, df: pd.DataFrame, req: MLTrainRequest
) -> MLEvaluationResponse:
    """Train Random Forest, Decision Tree, Logistic Regression, and K-Means on the dataset."""
    if df.empty or "severity" not in df.columns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dataset has no records or lacks a severity column for ML training.",
        )

    labeled = df[df["severity"].notna() & (df["severity"] != "Unknown")].copy()
    class_counts = labeled["severity"].value_counts()
    valid_classes = class_counts[class_counts >= 5].index.tolist()
    labeled = labeled[labeled["severity"].isin(valid_classes)].copy()

    if len(labeled) < 40 or len(valid_classes) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least 40 labeled records across >= 2 severity classes (min 5 per class) are required.",
        )

    num_cols, cat_cols = select_safe_features(labeled, req.selected_features)
    feature_cols = num_cols + cat_cols
    if not feature_cols:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No eligible pre-crash feature columns found for training.",
        )

    X = labeled[feature_cols].copy()
    for nc in num_cols:
        X[nc] = pd.to_numeric(X[nc], errors="coerce")
    for cc in cat_cols:
        X[cc] = X[cc].fillna("Unknown").astype(str)
    y = labeled["severity"].astype(str)

    # Stratified split BEFORE any preprocessing fitting to prevent data leakage
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=req.test_size,
        random_state=req.random_state,
        stratify=y,
    )

    models_spec: List[Tuple[str, Any]] = [
        (
            "RandomForestClassifier",
            RandomForestClassifier(
                n_estimators=150,
                max_depth=14,
                min_samples_leaf=3,
                class_weight="balanced",
                random_state=req.random_state,
                n_jobs=-1,
            ),
        ),
        (
            "DecisionTreeClassifier",
            DecisionTreeClassifier(
                max_depth=10,
                min_samples_leaf=5,
                class_weight="balanced",
                random_state=req.random_state,
            ),
        ),
        (
            "LogisticRegression",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=req.random_state,
            ),
        ),
    ]

    # Clear previous ML runs for this dataset so evaluation view reflects latest experiment
    db.query(MLModelRun).filter(MLModelRun.dataset_id == dataset_id).delete()
    db.flush()

    settings = get_settings()
    artifacts_dir: Path = settings.ml_artifacts_path
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    labels_sorted = sorted(valid_classes)
    saved_runs: List[MLModelRun] = []

    for model_name, estimator in models_spec:
        preprocessor = build_preprocessor(num_cols, cat_cols)
        pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", estimator)])
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        cm = confusion_matrix(y_test, y_pred, labels=labels_sorted).tolist()
        metrics = {
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "precision_weighted": round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0)), 4),
            "recall_weighted": round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0)), 4),
            "f1_weighted": round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)), 4),
            "f1_macro": round(float(f1_score(y_test, y_pred, average="macro", zero_division=0)), 4),
            "train_size": int(len(X_train)),
            "test_size": int(len(X_test)),
            "class_labels": labels_sorted,
            "confusion_matrix": cm,
            "feature_importances": _extract_feature_importances(pipeline),
        }

        artifact_path = artifacts_dir / f"dataset_{dataset_id}_{model_name}.joblib"
        joblib.dump(
            {
                "pipeline": pipeline,
                "feature_columns": feature_cols,
                "numeric_columns": num_cols,
                "categorical_columns": cat_cols,
                "class_labels": labels_sorted,
            },
            artifact_path,
        )

        run = MLModelRun(
            dataset_id=dataset_id,
            task_type="severity_classification",
            model_name=model_name,
            target_column="severity",
            feature_columns=feature_cols,
            metrics=metrics,
            artifact_path=str(artifact_path),
            is_best=False,
        )
        db.add(run)
        saved_runs.append(run)

    # Mark highest macro-F1 (or weighted-F1 tiebreaker) model as best
    best_run = max(
        saved_runs,
        key=lambda r: (r.metrics.get("f1_macro", 0.0), r.metrics.get("f1_weighted", 0.0)),
    )
    best_run.is_best = True

    # Run K-Means spatial clustering on coordinates
    _, cluster_metrics = run_hotspot_kmeans(
        dataset_id=dataset_id, df=df, n_clusters=req.n_clusters, random_state=req.random_state
    )
    cluster_run = MLModelRun(
        dataset_id=dataset_id,
        task_type="hotspot_clustering",
        model_name="KMeans",
        target_column=None,
        feature_columns=["latitude", "longitude"],
        metrics=cluster_metrics,
        artifact_path=None,
        is_best=True,
    )
    db.add(cluster_run)
    db.commit()

    return get_ml_evaluation(db, dataset_id)


def get_ml_evaluation(db: Session, dataset_id: int) -> MLEvaluationResponse:
    """Retrieve persisted ML model evaluation metrics for a dataset."""
    runs = (
        db.query(MLModelRun)
        .filter(MLModelRun.dataset_id == dataset_id)
        .order_by(MLModelRun.id.asc())
        .all()
    )
    sev_runs = [
        ModelEvaluationItem.model_validate(r)
        for r in runs
        if r.task_type == "severity_classification"
    ]
    cluster_run = next(
        (ModelEvaluationItem.model_validate(r) for r in runs if r.task_type == "hotspot_clustering"),
        None,
    )
    return MLEvaluationResponse(
        dataset_id=dataset_id,
        severity_models=sev_runs,
        hotspot_clustering=cluster_run,
        leakage_prevention_notes=LEAKAGE_PREVENTION_NOTES,
        historical_vs_prediction_note=HISTORICAL_VS_PREDICTION_NOTE,
    )


def predict_severity(
    db: Session, dataset_id: int, req: SeverityPredictRequest
) -> SeverityPredictResponse:
    """Run severity prediction using a persisted trained Scikit-learn pipeline."""
    query = db.query(MLModelRun).filter(
        MLModelRun.dataset_id == dataset_id,
        MLModelRun.task_type == "severity_classification",
    )
    if req.model_name:
        run = query.filter(MLModelRun.model_name == req.model_name).first()
    else:
        run = query.filter(MLModelRun.is_best.is_(True)).first() or query.first()

    if not run or not run.artifact_path or not Path(run.artifact_path).exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No trained model artifact found for this dataset. Train models first via POST /api/ml/train.",
        )

    bundle = joblib.load(run.artifact_path)
    pipeline: Pipeline = bundle["pipeline"]
    feature_columns: List[str] = bundle["feature_columns"]

    input_dict = {
        "hour": req.hour,
        "day_of_week": req.day_of_week,
        "month": req.month,
        "speed_limit": req.speed_limit,
        "vehicles_count": req.vehicles_count,
        "weather_condition": req.weather_condition,
        "road_surface_condition": req.road_surface_condition,
        "light_condition": req.light_condition,
        "road_type": req.road_type,
        "area_type": req.area_type,
    }
    row_df = pd.DataFrame([{col: input_dict.get(col) for col in feature_columns}])

    pred = str(pipeline.predict(row_df)[0])
    probs_dict: Dict[str, float] = {}
    if hasattr(pipeline, "predict_proba"):
        probs = pipeline.predict_proba(row_df)[0]
        classes = list(pipeline.classes_)
        probs_dict = {str(c): round(float(p), 4) for c, p in zip(classes, probs)}

    return SeverityPredictResponse(
        model_used=run.model_name,
        predicted_severity=pred,
        class_probabilities=probs_dict,
        disclaimer=(
            "Prediction estimates conditional severity category given historical pre-crash "
            "patterns in the trained dataset; it is for decision-support research only."
        ),
    )
