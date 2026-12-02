from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_accident_filters
from app.database.session import get_db
from app.schemas.common import AccidentFilters
from app.services.accident_service import load_filtered_dataframe
from app.services.report_service import (
    build_analytical_report_markdown,
    build_analytical_summary_json,
    export_records_csv,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/export")
def export_report(
    format: str = Query(default="csv", pattern="^(csv|json|md)$"),
    filters: AccidentFilters = Depends(get_accident_filters),
    db: Session = Depends(get_db),
) -> Response:
    """Export filtered accident records (csv) or analytical summaries (json/md)."""
    dataset, df = load_filtered_dataframe(db, filters)

    if format == "csv":
        content = export_records_csv(df)
        return Response(
            content=content,
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="roadsafe_accidents_ds{dataset.id}.csv"'
            },
        )
    if format == "json":
        content = build_analytical_summary_json(dataset, df)
        return Response(
            content=content,
            media_type="application/json; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="roadsafe_summary_ds{dataset.id}.json"'
            },
        )
    content = build_analytical_report_markdown(dataset, df)
    return Response(
        content=content,
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="roadsafe_report_ds{dataset.id}.md"'
        },
    )
