from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.config import get_settings
from app.database.session import SessionLocal, init_db
from app.routers import accidents, analysis, dashboard, datasets, ml, reports, risk
from app.services.dataset_service import ensure_sample_dataset_loaded


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize PostgreSQL schema and preload the authentic sample dataset if empty."""
    init_db()
    db = SessionLocal()
    try:
        ensure_sample_dataset_loaded(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "RoadSafe Analytics REST API for road accident analysis, spatial hotspot detection, "
            "environmental correlation analysis, and leakage-free machine learning."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(datasets.router)
    app.include_router(dashboard.router)
    app.include_router(accidents.router)
    app.include_router(analysis.router)
    app.include_router(risk.router)
    app.include_router(ml.router)
    app.include_router(reports.router)

    @app.get("/api/health", tags=["Health"])
    def health_check():
        return {"status": "ok", "service": settings.app_name, "version": settings.app_version}

    return app


app = create_app()
