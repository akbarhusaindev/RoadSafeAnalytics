from typing import List, Tuple

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ALLOWED_NUMERIC_FEATURES = ["hour", "day_of_week", "month", "speed_limit", "vehicles_count"]
ALLOWED_CATEGORICAL_FEATURES = [
    "weather_condition",
    "road_surface_condition",
    "light_condition",
    "road_type",
    "area_type",
]
ALL_SAFE_FEATURES = ALLOWED_NUMERIC_FEATURES + ALLOWED_CATEGORICAL_FEATURES

# Post-crash outcome columns excluded to prevent target leakage
LEAKAGE_COLUMNS = {"fatalities", "injuries", "casualties", "severity_rank", "severity"}


def select_safe_features(
    df: pd.DataFrame, requested_features: List[str] | None = None
) -> Tuple[List[str], List[str]]:
    """Filter candidate features to pre-crash attributes with sufficient non-null coverage."""
    candidates = requested_features if requested_features else ALL_SAFE_FEATURES
    safe_candidates = [c for c in candidates if c in ALL_SAFE_FEATURES and c not in LEAKAGE_COLUMNS]

    num_cols: List[str] = []
    cat_cols: List[str] = []

    for col in safe_candidates:
        if col not in df.columns:
            continue
        non_null_ratio = float(df[col].notna().mean())
        if non_null_ratio < 0.05:
            continue
        if col in ALLOWED_NUMERIC_FEATURES:
            num_cols.append(col)
        else:
            cat_cols.append(col)

    return num_cols, cat_cols


def build_preprocessor(numeric_cols: List[str], categorical_cols: List[str]) -> ColumnTransformer:
    """Create a leakage-free ColumnTransformer (fit only on training split via Pipeline)."""
    transformers = []
    if numeric_cols:
        num_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("num", num_pipe, numeric_cols))

    if categorical_cols:
        cat_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
                ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", cat_pipe, categorical_cols))

    return ColumnTransformer(transformers=transformers, remainder="drop")
