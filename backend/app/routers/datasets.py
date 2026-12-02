import json
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_accident_filters
from app.database.config import get_settings
from app.database.session import get_db
from app.models.accident import Dataset
from app.schemas.common import AccidentFilters
from app.schemas.dataset import (
    DatasetFilterOptions,
    DatasetPreviewResponse,
    DatasetResponse,
)
from app.services.dataset_service import (
    SAMPLE_DATASETS_CATALOG,
    build_preview_response,
    ensure_sample_dataset_loaded,
    get_filter_options,
    ingest_dataframe_as_dataset,
    load_sample_country_dataset,
)
from app.utils.validators import validate_csv_upload

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


@router.get("", response_model=List[DatasetResponse])
def list_datasets(db: Session = Depends(get_db)) -> List[DatasetResponse]:
    """List all uploaded and sample datasets stored in PostgreSQL."""
    datasets = db.query(Dataset).order_by(desc(Dataset.id)).all()
    if not datasets:
        ensure_sample_dataset_loaded(db)
        datasets = db.query(Dataset).order_by(desc(Dataset.id)).all()
    return [DatasetResponse.model_validate(ds) for ds in datasets]


@router.get("/samples")
def list_sample_catalog() -> List[Dict[str, object]]:
    """List all built-in authentic country sample datasets with publisher & license URLs."""
    return [{"key": k, **v} for k, v in SAMPLE_DATASETS_CATALOG.items()]


@router.post("/preview", response_model=DatasetPreviewResponse)
async def preview_dataset(file: UploadFile = File(...)) -> DatasetPreviewResponse:
    """Validate and inspect a CSV file before ingestion (columns, missing values, suggested mapping)."""
    settings = get_settings()
    content = await file.read()
    df = validate_csv_upload(file, content, settings.max_upload_bytes)
    return build_preview_response(df, file.filename or "dataset.csv")


@router.post("/upload", response_model=DatasetResponse, status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    file: UploadFile = File(...),
    name: Optional[str] = Form(default=None),
    source_description: Optional[str] = Form(default=""),
    column_mapping: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
) -> DatasetResponse:
    """Upload, validate, clean, deduplicate, and ingest a CSV road accident dataset."""
    settings = get_settings()
    content = await file.read()
    df = validate_csv_upload(file, content, settings.max_upload_bytes)

    parsed_mapping: Optional[Dict[str, Optional[str]]] = None
    if column_mapping:
        try:
            raw_map = json.loads(column_mapping)
            if not isinstance(raw_map, dict):
                raise ValueError("column_mapping must be a JSON object")
            parsed_mapping = {str(k): (str(v) if v else None) for k, v in raw_map.items()}
        except (json.JSONDecodeError, ValueError) as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid column_mapping JSON: {exc}",
            ) from exc

    dataset = ingest_dataframe_as_dataset(
        db=db,
        raw_df=df,
        name=name or (file.filename or "Uploaded Dataset"),
        filename=file.filename or "uploaded.csv",
        source_description=source_description or "",
        mapping=parsed_mapping,
        is_sample=False,
    )
    return DatasetResponse.model_validate(dataset)


@router.post("/load-sample", response_model=List[DatasetResponse])
def load_sample_dataset(
    country: Optional[str] = Query(
        default=None,
        description="uk, india, uae, usa, canada, australia, new_zealand, france, or all",
    ),
    db: Session = Depends(get_db),
) -> List[DatasetResponse]:
    """Load a specific country's authentic sample dataset or all available country samples."""
    if country and country != "all":
        ds = load_sample_country_dataset(db, country)
        return [DatasetResponse.model_validate(ds)]

    ensure_sample_dataset_loaded(db)
    datasets = db.query(Dataset).filter(Dataset.is_sample.is_(True)).order_by(desc(Dataset.id)).all()
    return [DatasetResponse.model_validate(ds) for ds in datasets]


@router.get("/filters", response_model=DatasetFilterOptions)
def dataset_filter_options(
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> DatasetFilterOptions:
    """Return faceted available filter values, matching count, and date bounds."""
    return get_filter_options(db, filters)


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a dataset and all its associated records and ML runs."""
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset {dataset_id} not found.",
        )
    db.delete(ds)
    db.commit()
