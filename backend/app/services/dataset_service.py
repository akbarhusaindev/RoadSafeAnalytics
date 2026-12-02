import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database.config import BASE_DIR
from app.models.accident import AccidentRecord, Dataset
from app.schemas.common import AccidentFilters
from app.schemas.dataset import ColumnInfo, DatasetFilterOptions, DatasetPreviewResponse
from app.utils.column_mapper import preprocess_dataframe, suggest_column_mapping

SAMPLE_DATASETS_CATALOG: Dict[str, Dict[str, str]] = {
    "uk": {
        "country": "United Kingdom",
        "name": "UK — DfT Road Safety Collisions (2023)",
        "filename": "sample_uk_dft_collisions_2023.csv",
        "source_description": (
            "UK Department for Transport STATS19 2023 Road Safety Data "
            "(6,000 real collision records, Open Government Licence v3.0)."
        ),
    },
    "india": {
        "country": "India",
        "name": "India — NHAI Highway Accidents (NH-9 & NH-2)",
        "filename": "sample_india_nhai_highways.csv",
        "source_description": (
            "National Highways Authority of India (NHAI) Pune–Solapur NH-9 & "
            "Barwa-Adda–Panagarh NH-2 (Zenodo DOI 10.5281/zenodo.7773156)."
        ),
    },
    "qatar": {
        "country": "Qatar (Middle East)",
        "name": "Middle East (Qatar) — MOI Traffic Accidents",
        "filename": "sample_qatar_traffic_accidents.csv",
        "source_description": (
            "Qatar Ministry of Interior / Open Data Portal MOI-OD-C0-00001 "
            "(data.gov.qa, 3,940 real records 2020–2025)."
        ),
    },
    "australia": {
        "country": "Australia",
        "name": "Australia — Victoria Road Crash Data",
        "filename": "sample_australia_victoria_crashes.csv",
        "source_description": (
            "Transport Victoria / DataVic Official Victorian Road Crash Data "
            "(5,000 real records, CC-BY 4.0)."
        ),
    },
    "france": {
        "country": "France",
        "name": "France — BAAC Road Traffic Accidents",
        "filename": "sample_france_baac_accidents.csv",
        "source_description": (
            "French Ministry of the Interior BAAC via Opendatasoft "
            "(4,000 real geolocated records, Licence Ouverte)."
        ),
    },
}


def summarize_columns(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Compute column statistics, missing value counts, and sample values."""
    total = max(len(df), 1)
    summary: List[Dict[str, Any]] = []
    for col in df.columns:
        missing = int(df[col].isna().sum())
        non_null = int(len(df) - missing)
        samples = [
            (v.item() if hasattr(v, "item") else str(v))
            for v in df[col].dropna().head(3).tolist()
        ]
        summary.append(
            {
                "name": str(col),
                "dtype": str(df[col].dtype),
                "non_null_count": non_null,
                "missing_count": missing,
                "missing_pct": round((missing / total) * 100.0, 2),
                "sample_values": samples,
            }
        )
    return summary


def build_preview_response(df: pd.DataFrame, filename: str) -> DatasetPreviewResponse:
    """Return column inspection, missing value audit, suggested mapping, and 10 preview rows."""
    columns = [ColumnInfo(**c) for c in summarize_columns(df)]
    suggested_mapping, detected_format = suggest_column_mapping([str(c) for c in df.columns])
    preview_df = df.head(10).where(pd.notna(df.head(10)), None)
    preview_rows = json.loads(preview_df.to_json(orient="records", date_format="iso"))
    return DatasetPreviewResponse(
        filename=filename,
        total_rows=int(len(df)),
        columns=columns,
        suggested_mapping=suggested_mapping,
        preview_rows=preview_rows,
        detected_format=detected_format,
    )


def _to_py_int(val: Any) -> Optional[int]:
    if val is None or pd.isna(val):
        return None
    return int(val)


def _to_py_bool(val: Any) -> Optional[bool]:
    if val is None or pd.isna(val):
        return None
    return bool(val)


def ingest_dataframe_as_dataset(
    db: Session,
    raw_df: pd.DataFrame,
    name: str,
    filename: str,
    source_description: str = "",
    mapping: Optional[Dict[str, Optional[str]]] = None,
    is_sample: bool = False,
) -> Dataset:
    """Clean a raw CSV DataFrame, persist Dataset metadata and AccidentRecords to PostgreSQL."""
    auto_mapping, detected_format = suggest_column_mapping([str(c) for c in raw_df.columns])
    effective_mapping = {**auto_mapping, **(mapping or {})}
    columns_summary = summarize_columns(raw_df)

    cleaned_df, clean_stats = preprocess_dataframe(
        raw_df,
        effective_mapping,
        is_stats19=("STATS19" in detected_format),
        detected_format=detected_format,
    )

    dataset = Dataset(
        name=name.strip() or filename,
        source_description=source_description.strip() or detected_format,
        filename=filename,
        row_count_raw=clean_stats["row_count_raw"],
        row_count_cleaned=clean_stats["row_count_cleaned"],
        duplicates_removed=clean_stats["duplicates_removed"],
        missing_coords_count=clean_stats["missing_coords_count"],
        column_mapping=effective_mapping,
        columns_summary=columns_summary,
        is_sample=is_sample,
    )
    db.add(dataset)
    db.flush()

    records_payload: List[Dict[str, Any]] = []
    for row in cleaned_df.to_dict(orient="records"):
        dt_val = row.get("accident_datetime")
        d_val = row.get("accident_date")
        records_payload.append(
            {
                "dataset_id": dataset.id,
                "source_record_id": row.get("source_record_id"),
                "accident_datetime": dt_val.to_pydatetime() if pd.notna(dt_val) else None,
                "accident_date": d_val if d_val is not None and not pd.isna(d_val) else None,
                "hour": _to_py_int(row.get("hour")),
                "day_of_week": _to_py_int(row.get("day_of_week")),
                "day_name": row.get("day_name"),
                "month": _to_py_int(row.get("month")),
                "year": _to_py_int(row.get("year")),
                "is_weekend": _to_py_bool(row.get("is_weekend")),
                "time_of_day_period": row.get("time_of_day_period"),
                "season": row.get("season"),
                "latitude": float(row["latitude"]) if row.get("latitude") is not None else None,
                "longitude": float(row["longitude"]) if row.get("longitude") is not None else None,
                "location_name": row.get("location_name"),
                "area_type": row.get("area_type"),
                "road_type": row.get("road_type"),
                "speed_limit": _to_py_int(row.get("speed_limit")),
                "severity": row.get("severity"),
                "severity_rank": _to_py_int(row.get("severity_rank")),
                "fatalities": int(row.get("fatalities") or 0),
                "injuries": int(row.get("injuries") or 0),
                "casualties": int(row.get("casualties") or 0),
                "vehicles_count": _to_py_int(row.get("vehicles_count")),
                "weather_condition": row.get("weather_condition"),
                "road_surface_condition": row.get("road_surface_condition"),
                "light_condition": row.get("light_condition"),
            }
        )

    batch_size = 2000
    for i in range(0, len(records_payload), batch_size):
        db.bulk_insert_mappings(AccidentRecord, records_payload[i : i + batch_size])

    db.commit()
    db.refresh(dataset)
    return dataset


def load_sample_country_dataset(db: Session, country_key: str) -> Dataset:
    """Load a specific country's authentic sample CSV into PostgreSQL if not already loaded."""
    if country_key not in SAMPLE_DATASETS_CATALOG:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown sample country '{country_key}'. Available: {list(SAMPLE_DATASETS_CATALOG.keys())}",
        )
    meta = SAMPLE_DATASETS_CATALOG[country_key]
    existing = db.query(Dataset).filter(Dataset.filename == meta["filename"]).first()
    if existing:
        return existing

    csv_path: Path = BASE_DIR / "data" / meta["filename"]
    if not csv_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sample CSV '{meta['filename']}' not found on server.",
        )

    raw_df = pd.read_csv(csv_path, low_memory=False)
    return ingest_dataframe_as_dataset(
        db=db,
        raw_df=raw_df,
        name=meta["name"],
        filename=meta["filename"],
        source_description=meta["source_description"],
        is_sample=True,
    )


def ensure_sample_dataset_loaded(db: Session) -> Optional[Dataset]:
    """Ensure all built-in multi-country authentic sample datasets are loaded in PostgreSQL."""
    loaded_datasets: List[Dataset] = []
    for key, meta in SAMPLE_DATASETS_CATALOG.items():
        csv_path = BASE_DIR / "data" / meta["filename"]
        if not csv_path.exists():
            continue
        existing = db.query(Dataset).filter(Dataset.filename == meta["filename"]).first()
        if existing:
            loaded_datasets.append(existing)
        else:
            loaded_datasets.append(load_sample_country_dataset(db, key))

    if loaded_datasets:
        return loaded_datasets[0]
    return db.query(Dataset).order_by(desc(Dataset.id)).first()


def resolve_dataset(db: Session, dataset_id: Optional[int]) -> Dataset:
    """Resolve explicit dataset_id or return the first/most recent dataset."""
    if dataset_id is not None:
        ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not ds:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset {dataset_id} not found.",
            )
        return ds

    ds = db.query(Dataset).order_by(desc(Dataset.id)).first()
    if not ds:
        ds = ensure_sample_dataset_loaded(db)
    if not ds:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No datasets available. Upload a CSV dataset or load a sample dataset.",
        )
    return ds


def get_filter_options(db: Session, filters: Optional[AccidentFilters] = None) -> DatasetFilterOptions:
    """Fetch faceted filter options, date bounds, total rows, and current matching count."""
    f = filters or AccidentFilters()
    ds = resolve_dataset(db, f.dataset_id)
    base = db.query(AccidentRecord).filter(AccidentRecord.dataset_id == ds.id)

    def _apply_except(exclude_field: str):
        q = base
        if f.date_from is not None:
            q = q.filter(AccidentRecord.accident_date >= f.date_from)
        if f.date_to is not None:
            q = q.filter(AccidentRecord.accident_date <= f.date_to)
        if exclude_field != "location" and f.location:
            q = q.filter(AccidentRecord.location_name == f.location)
        if exclude_field != "severity" and f.severity:
            q = q.filter(AccidentRecord.severity == f.severity)
        if exclude_field != "weather" and f.weather:
            q = q.filter(AccidentRecord.weather_condition == f.weather)
        if exclude_field != "road_surface" and f.road_surface:
            q = q.filter(AccidentRecord.road_surface_condition == f.road_surface)
        return q

    locations = sorted(
        {r[0] for r in _apply_except("location").with_entities(AccidentRecord.location_name).distinct().all() if r[0]}
        | ({f.location} if f.location else set())
    )
    severities = sorted(
        {r[0] for r in _apply_except("severity").with_entities(AccidentRecord.severity).distinct().all() if r[0]}
        | ({f.severity} if f.severity else set())
    )
    weather = sorted(
        {r[0] for r in _apply_except("weather").with_entities(AccidentRecord.weather_condition).distinct().all() if r[0]}
        | ({f.weather} if f.weather else set())
    )
    roads = sorted(
        {r[0] for r in _apply_except("road_surface").with_entities(AccidentRecord.road_surface_condition).distinct().all() if r[0]}
        | ({f.road_surface} if f.road_surface else set())
    )

    matching_count = _apply_except("__none__").count()

    min_d = (
        base.with_entities(AccidentRecord.accident_date)
        .filter(AccidentRecord.accident_date.isnot(None))
        .order_by(AccidentRecord.accident_date.asc())
        .first()
    )
    max_d = (
        base.with_entities(AccidentRecord.accident_date)
        .filter(AccidentRecord.accident_date.isnot(None))
        .order_by(AccidentRecord.accident_date.desc())
        .first()
    )

    return DatasetFilterOptions(
        dataset_id=ds.id,
        total_in_dataset=ds.row_count_cleaned,
        matching_count=matching_count,
        locations=locations,
        severities=severities,
        weather_conditions=weather,
        road_surfaces=roads,
        min_date=min_d[0].isoformat() if min_d and min_d[0] else None,
        max_date=max_d[0].isoformat() if max_d and max_d[0] else None,
    )
