from tests.conftest import make_csv_file


def test_ml_training_evaluation_prediction_and_exports(client):
    up = client.post("/api/datasets/upload", files=make_csv_file(), data={"name": "ML Test DS"})
    assert up.status_code == 201
    ds_id = up.json()["id"]

    # Train models
    train = client.post(
        "/api/ml/train",
        json={"dataset_id": ds_id, "test_size": 0.2, "n_clusters": 4},
    )
    assert train.status_code == 200
    ev = train.json()
    assert len(ev["severity_models"]) == 3
    model_names = {m["model_name"] for m in ev["severity_models"]}
    assert model_names == {"RandomForestClassifier", "DecisionTreeClassifier", "LogisticRegression"}
    assert ev["hotspot_clustering"]["model_name"] == "KMeans"
    assert sum(1 for m in ev["severity_models"] if m["is_best"]) == 1

    # Persisted evaluation fetch
    ev_get = client.get(f"/api/ml/evaluation?dataset_id={ds_id}")
    assert ev_get.status_code == 200
    assert len(ev_get.json()["severity_models"]) == 3

    # Hotspots & risk assessment
    hs = client.get(f"/api/hotspots?dataset_id={ds_id}&n_clusters=4")
    assert hs.status_code == 200
    assert len(hs.json()["hotspots"]) == 4

    risk = client.get(f"/api/risk-assessment?dataset_id={ds_id}")
    assert risk.status_code == 200
    assert len(risk.json()["zones"]) >= 1

    # Predict severity
    pred = client.post(
        "/api/ml/predict",
        json={
            "dataset_id": ds_id,
            "hour": 22,
            "day_of_week": 5,
            "month": 11,
            "speed_limit": 60,
            "vehicles_count": 2,
            "weather_condition": "Raining no high winds",
            "road_surface_condition": "Wet or damp",
            "light_condition": "Darkness - lights lit",
            "road_type": "Single carriageway",
            "area_type": "Urban",
        },
    )
    assert pred.status_code == 200
    assert pred.json()["predicted_severity"] in {"Fatal", "Serious", "Slight"}

    # Exports (CSV, JSON, MD)
    for fmt in ("csv", "json", "md"):
        exp = client.get(f"/api/reports/export?dataset_id={ds_id}&format={fmt}")
        assert exp.status_code == 200
        assert len(exp.text) > 50
