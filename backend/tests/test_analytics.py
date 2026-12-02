from tests.conftest import make_csv_file


def _upload_test_dataset(client) -> int:
    res = client.post(
        "/api/datasets/upload",
        files=make_csv_file(),
        data={"name": "Analytics Suite DS"},
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_dashboard_and_analytical_endpoints(client):
    ds_id = _upload_test_dataset(client)

    dash = client.get(f"/api/dashboard/summary?dataset_id={ds_id}")
    assert dash.status_code == 200
    d_json = dash.json()
    assert d_json["kpis"]["total_accidents"] == 91
    assert d_json["kpis"]["records_with_coordinates"] == 90
    assert len(d_json["day_of_week"]) == 7
    assert len(d_json["hourly_distribution"]) == 24

    t_res = client.get(f"/api/analysis/time?dataset_id={ds_id}")
    assert t_res.status_code == 200
    assert len(t_res.json()["by_month"]) == 12
    assert len(t_res.json()["peak_hours"]) > 0

    loc_res = client.get(f"/api/analysis/location?dataset_id={ds_id}")
    assert loc_res.status_code == 200
    loc = loc_res.json()
    assert loc["total_mapped_records"] == 90
    assert loc["excluded_missing_coordinates"] == 1

    sev_res = client.get(f"/api/analysis/severity?dataset_id={ds_id}")
    assert sev_res.status_code == 200
    assert len(sev_res.json()["distribution"]) >= 2

    w_res = client.get(f"/api/analysis/weather?dataset_id={ds_id}")
    assert w_res.status_code == 200
    assert "do not by themselves establish sole causation" in w_res.json()["correlation_disclaimer"].lower()

    acc_res = client.get(f"/api/accidents?dataset_id={ds_id}&page=1&page_size=10")
    assert acc_res.status_code == 200
    assert len(acc_res.json()["items"]) == 10
    assert acc_res.json()["total"] == 91
