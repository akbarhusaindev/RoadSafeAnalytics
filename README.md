# RoadSafe Analytics — Road Accident Analysis & High-Risk Zone Identification System

A full-stack Business Intelligence & Machine Learning platform for analyzing road accident datasets, identifying spatial hotspots, evaluating environmental correlations, and supporting road-safety planning.

## Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, React Router DOM, Axios, Recharts, Leaflet + `leaflet.heat` (OpenStreetMap), Lucide React
- **Backend**: Python 3.14, FastAPI, Pydantic v2, SQLAlchemy 2, Pandas, NumPy, Scikit-learn, Joblib
- **Database**: PostgreSQL 14 (`roadsafe_analytics`)

## Authentic Public Dataset Attribution

The included starter dataset (`backend/data/sample_uk_dft_collisions_2023.csv`) consists of the first 6,000 real collision records from the **UK Department for Transport (DfT) Road Safety Data — STATS19 2023 Collisions** release (Open Government Licence v3.0). See [DATASET_SOURCES.md](backend/data/DATASET_SOURCES.md).

## Running the Application

### 1. Database Setup
Ensure PostgreSQL is running and create the database:
```bash
createdb roadsafe_analytics
```
Configure `backend/.env` (see `backend/.env.example`).

### 2. Backend (FastAPI)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Running Tests
```bash
cd backend
.venv/bin/python -m pytest -v
```
And verify the frontend production bundle:
```bash
cd frontend
npm run build
```
