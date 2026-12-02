# RoadSafe Analytics — System Architecture & Project Structure

## 1. System Architecture

RoadSafe Analytics follows a clean, layered **3-tier RESTful architecture** separating presentation, business/ML computation, and persistent relational storage:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Frontend (React 19 + Vite + Tailwind)                │
│  Layouts · Pages · Reusable Charts (Recharts) · Maps (Leaflet + OSM)    │
│  Axios API Client · Theme Context (Light/Dark/System) · CSV/Print Export│
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │ REST / JSON + Multipart CSV (HTTP)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI + Python 3.14)                       │
│  ┌─────────────┐  ┌──────────────────┐  ┌────────────────────────────┐  │
│  │  Routers    │─▶│  Services Layer  │─▶│ Analytics & ML Engines     │  │
│  │  /api/...   │  │  (CRUD, Upload,  │  │ - Pandas/NumPy Aggregation │  │
│  │  Pydantic   │  │   Validation,    │  │ - Scikit-learn Classifiers │  │
│  │  Validation │  │   Column Mapping)│  │ - K-Means Geo Hotspots     │  │
│  └─────────────┘  └────────┬─────────┘  └─────────────┬──────────────┘  │
└────────────────────────────┼──────────────────────────┼─────────────────┘
                             │ SQLAlchemy ORM           │
                             ▼                          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        PostgreSQL 14 Database                           │
│  datasets · accident_records · ml_models · risk_zones                   │
└─────────────────────────────────────────────────────────────────────────┘
```

### Key Architectural Principles
1. **Strict Separation of Concerns**:
   - **Routers (`backend/app/routers/`)** handle only HTTP request parsing, query/body validation via Pydantic schemas, status codes, and response serialization.
   - **Services (`backend/app/services/`)** orchestrate database queries, CSV ingestion, flexible column mapping, deduplication, and dataset lifecycle management.
   - **Analytics (`backend/app/analytics/`)** perform deterministic SQL + Pandas/NumPy aggregations across time, geography, severity, weather/road conditions, and location risk scoring.
   - **Machine Learning (`backend/app/machine_learning/`)** encapsulate leakage-free preprocessing (`ColumnTransformer`, `SimpleImputer`, `OneHotEncoder`, `StandardScaler`), stratified train/test splitting, model training (Random Forest, Decision Tree, Logistic Regression), K-Means spatial clustering, and persisted model evaluation metrics.
2. **Data Integrity & No-Fabrication Guarantee**:
   - Only real latitude/longitude values from uploaded or official public sample datasets are mapped; records without valid coordinates are excluded from spatial plots rather than synthesized.
   - Weather and road-surface analyses explicitly distinguish statistical correlation/association from causation.
   - Machine learning workflows strictly separate historical frequency risk indices from predictive severity modeling, and split training/test sets prior to fitting imputers/encoders/scalers to prevent data leakage.
3. **Security & Performance**:
   - File extension, MIME/header, and file-size limits (configurable via environment variables) on CSV uploads.
   - Database connection pooling and environment-based `DATABASE_URL` (never exposed to the frontend).
   - Server-side pagination for large accident record tables (`page`, `page_size`) and indexed PostgreSQL columns (`dataset_id`, `accident_datetime`, `severity`, `latitude`, `longitude`).

---

## 2. Complete Project Folder Structure

```text
com3 project/
├── ARCHITECTURE.md
├── README.md
├── backend/
│   ├── .env.example
│   ├── .env
│   ├── requirements.txt
│   ├── data/
│   │   ├── DATASET_SOURCES.md
│   │   └── (authentic public CSV datasets)
│   ├── artifacts/
│   │   └── ml_models/                  # Persisted joblib model bundles & metadata
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_datasets.py
│   │   ├── test_analytics.py
│   │   └── test_ml_and_reports.py
│   └── app/
│       ├── __init__.py
│       ├── main.py                     # FastAPI app factory, CORS, lifespan
│       ├── api/
│       │   ├── __init__.py
│       │   └── deps.py                 # DB session & shared filter dependencies
│       ├── database/
│       │   ├── __init__.py
│       │   ├── config.py               # Pydantic Settings (.env)
│       │   └── session.py              # SQLAlchemy engine, SessionLocal, Base
│       ├── models/
│       │   ├── __init__.py
│       │   └── accident.py             # Dataset, AccidentRecord, MLModelRun
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── common.py
│       │   ├── dataset.py
│       │   ├── accident.py
│       │   ├── analytics.py
│       │   └── ml.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── dataset_service.py      # Upload, column mapping, cleaning, stats
│       │   ├── accident_service.py     # Filtered query & pagination
│       │   └── report_service.py       # CSV & JSON/HTML report generation
│       ├── analytics/
│       │   ├── __init__.py
│       │   ├── dashboard.py            # KPIs + dashboard chart series
│       │   ├── time_analysis.py        # Hour, DOW, Month, Year, Day/Night, Season
│       │   ├── location_analysis.py    # Spatial markers, heatmap density, risk zones
│       │   ├── severity_analysis.py    # Severity breakdown, trends, cross-tabs
│       │   └── weather_analysis.py     # Weather, road surface, light correlations
│       ├── machine_learning/
│       │   ├── __init__.py
│       │   ├── preprocessing.py        # Leakage-free sklearn Pipeline builder
│       │   ├── severity_models.py      # RF, Decision Tree, Logistic Regression
│       │   └── hotspot_clustering.py   # K-Means spatial clustering & silhouette
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── datasets.py
│       │   ├── dashboard.py
│       │   ├── accidents.py
│       │   ├── analysis.py
│       │   ├── risk.py
│       │   ├── ml.py
│       │   └── reports.py
│       └── utils/
│           ├── __init__.py
│           ├── column_mapper.py        # Flexible schema detection & normalization
│           └── validators.py           # File upload & coordinate validation
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        ├── utils/
        │   ├── formatters.js
        │   ├── chartExport.js
        │   └── theme.js
        ├── hooks/
        │   ├── useTheme.js
        │   ├── useFilters.js
        │   └── useApi.js
        ├── services/
        │   └── api.js                  # Axios client & typed endpoint wrappers
        ├── layouts/
        │   └── DashboardLayout.jsx     # Responsive sidebar + top bar + skip link
        ├── components/
        │   ├── KpiCard.jsx
        │   ├── FilterBar.jsx
        │   ├── ChartCard.jsx
        │   ├── DataTable.jsx           # Accessible sortable/paginated table
        │   ├── AccidentMap.jsx         # Leaflet + OSM markers + Heatmap layer
        │   ├── ColumnMapperModal.jsx
        │   └── StatusBanner.jsx
        └── pages/
            ├── DashboardPage.jsx
            ├── AccidentAnalysisPage.jsx
            ├── TimeAnalysisPage.jsx
            ├── LocationAnalysisPage.jsx
            ├── RiskDetectionPage.jsx
            ├── MachineLearningPage.jsx
            ├── DatasetManagementPage.jsx
            ├── ReportsPage.jsx
            └── SettingsPage.jsx
```
