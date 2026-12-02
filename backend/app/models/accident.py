from datetime import date, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Dataset(Base):
    """Metadata and cleaning audit summary for an uploaded or sample accident dataset."""

    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    row_count_raw: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    row_count_cleaned: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duplicates_removed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    missing_coords_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    column_mapping: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    columns_summary: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    is_sample: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    records: Mapped[List["AccidentRecord"]] = relationship(
        "AccidentRecord", back_populates="dataset", cascade="all, delete-orphan"
    )
    ml_runs: Mapped[List["MLModelRun"]] = relationship(
        "MLModelRun", back_populates="dataset", cascade="all, delete-orphan"
    )


class AccidentRecord(Base):
    """Normalized road accident record stored in PostgreSQL."""

    __tablename__ = "accident_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    dataset_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_record_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)

    accident_datetime: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, index=True)
    accident_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    hour: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True, index=True)
    day_of_week: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    day_name: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    month: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    year: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True, index=True)
    is_weekend: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    time_of_day_period: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    season: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)

    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True, index=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True, index=True)
    location_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    area_type: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    road_type: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    speed_limit: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    severity: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    severity_rank: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    fatalities: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    injuries: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    casualties: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    vehicles_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    weather_condition: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    road_surface_condition: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    light_condition: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    raw_attributes: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="records")

    __table_args__ = (
        Index("ix_accidents_dataset_date", "dataset_id", "accident_date"),
        Index("ix_accidents_dataset_severity", "dataset_id", "severity"),
        Index("ix_accidents_dataset_location", "dataset_id", "location_name"),
    )


class MLModelRun(Base):
    """Persisted training run and evaluation metrics for Scikit-learn models."""

    __tablename__ = "ml_model_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    dataset_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    task_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    target_column: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    feature_columns: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    artifact_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    is_best: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="ml_runs")
