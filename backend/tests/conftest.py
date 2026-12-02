import io
import os
import tempfile
from pathlib import Path

_fd, _db_path = tempfile.mkstemp(suffix=".db")
os.close(_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as app_main  # noqa: E402
from app.database.session import Base, engine, get_db  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Path(_db_path).unlink(missing_ok=True)


@pytest.fixture()
def client(monkeypatch):
    # Prevent auto-loading the 6,000-row sample CSV during fast unit tests
    monkeypatch.setattr(app_main, "ensure_sample_dataset_loaded", lambda db: None)
    app = create_app()
    with TestClient(app) as c:
        yield c


SAMPLE_MINI_CSV = (
    "collision_index,date,time,latitude,longitude,police_force,collision_severity,"
    "number_of_vehicles,number_of_casualties,weather_conditions,road_surface_conditions,"
    "light_conditions,road_type,speed_limit,urban_or_rural_area\n"
    + "\n".join(
        [
            f"ID_{i},{(i%28)+1:02d}/{(i%12)+1:02d}/2023,{(i%24):02d}:15,"
            f"{51.5 + (i % 10) * 0.01:.6f},{-0.12 - (i % 10) * 0.01:.6f},"
            f"{1 if i % 3 == 0 else (13 if i % 3 == 1 else 20)},"
            f"{1 if i % 15 == 0 else (2 if i % 4 == 0 else 3)},"
            f"{1 + (i % 3)},{1 + (i % 2)},"
            f"{1 if i % 3 != 0 else 2},{1 if i % 3 != 0 else 2},"
            f"{1 if (i % 24) in range(6, 18) else 4},6,{30 if i % 2 == 0 else 60},1"
            for i in range(1, 91)
        ]
    )
    + "\nID_1,02/02/2023,02:15,51.510000,-0.130000,1,3,2,1,1,1,4,6,30,1\n"
    + "ID_NOCOORD,05/05/2023,14:00,,,1,2,1,1,1,1,1,6,30,1\n"
)


def make_csv_file(content: str = SAMPLE_MINI_CSV, filename: str = "test_crashes.csv"):
    return {"file": (filename, io.BytesIO(content.encode("utf-8")), "text/csv")}
