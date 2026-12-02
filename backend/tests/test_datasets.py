import json

from tests.conftest import make_csv_file


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_preview_and_upload_validation(client):
    # Reject non-CSV upload
    bad = client.post(
        "/api/datasets/preview",
        files={"file": ("notes.txt", b"hello,world\n1,2\n", "text/plain")},
    )
    assert bad.status_code == 400

    # Preview valid CSV
    prev = client.post("/api/datasets/preview", files=make_csv_file())
    assert prev.status_code == 200
    body = prev.json()
    assert body["total_rows"] == 92
    assert body["detected_format"] == "UK DfT STATS19 Road Safety Data"
    assert body["suggested_mapping"]["latitude"] == "latitude"

    # Upload with deduplication and coordinate audit
    up = client.post(
        "/api/datasets/upload",
        files=make_csv_file(),
        data={
            "name": "Test Mini STATS19",
            "source_description": "Pytest unit dataset",
            "column_mapping": json.dumps(body["suggested_mapping"]),
        },
    )
    assert up.status_code == 201
    ds = up.json()
    assert ds["row_count_raw"] == 92
    assert ds["duplicates_removed"] == 1
    assert ds["row_count_cleaned"] == 91
    assert ds["missing_coords_count"] == 1


def test_multi_country_india_and_qatar_normalization(client):
    india_csv = (
        "Sl No,Accident_Index,Date,Day_of_Week,Time_of_Accident,Accident_Location_A,"
        "Accident_Location_A_Chainage_km_RoadSide,Accident_Severity_C,Road_Feature_E,"
        "Road_Condition_F,Weather_Conditions_H,Number_of_Vehicles,Number_of_Casualties_Fatel,"
        "Number_of_Casualties_GrievousInjury,Number_of_Casualties_MinorInjury,Number_of_Casualties\n"
        "1,201300001,41518,7,13:00,2,RHS,1,2,1,1,2,1,0,1,2\n"
        "2,201300002,41521,3,22:30,1,LHS,2,4,2,2,1,0,1,0,1\n"
    )
    res_in = client.post(
        "/api/datasets/upload",
        files=make_csv_file(india_csv, "india_test.csv"),
        data={"name": "India NHAI Mini"},
    )
    assert res_in.status_code == 201
    ds_in = res_in.json()
    assert ds_in["row_count_cleaned"] == 2
    dash_in = client.get(f"/api/dashboard/summary?dataset_id={ds_in['id']}").json()
    assert dash_in["kpis"]["total_fatalities"] == 1
    assert dash_in["kpis"]["total_injuries"] == 2

    qatar_csv = (
        "accident_year,accident_time,weather,road_status,road_type,accident_severity,death_count,city,zone\n"
        "2024,8AM,HOT SUNNY,WIDE,INTERNAL,SIMPLE,0,1,45\n"
        "2024,11PM,RAINY,WET,EXTERNAL,DEATH INJURY,1,9,52\n"
    )
    res_qa = client.post(
        "/api/datasets/upload",
        files=make_csv_file(qatar_csv, "qatar_test.csv"),
        data={"name": "Qatar MOI Mini"},
    )
    assert res_qa.status_code == 201
    ds_qa = res_qa.json()
    dash_qa = client.get(f"/api/dashboard/summary?dataset_id={ds_qa['id']}").json()
    assert dash_qa["kpis"]["total_fatalities"] == 1
    assert dash_qa["kpis"]["total_accidents"] == 2

    # Verify faceted filter options & matching_count + invalid date handling
    f_all = client.get(f"/api/datasets/filters?dataset_id={ds_qa['id']}")
    assert f_all.status_code == 200
    assert f_all.json()["total_in_dataset"] == 2
    assert f_all.json()["matching_count"] == 2

    f_sev = client.get(f"/api/datasets/filters?dataset_id={ds_qa['id']}&severity=Fatal")
    assert f_sev.status_code == 200
    assert f_sev.json()["matching_count"] == 1
    assert f_sev.json()["weather_conditions"] == ["RAINY"]

    bad_date = client.get(f"/api/dashboard/summary?dataset_id={ds_qa['id']}&date_from=22024-10-10")
    assert bad_date.status_code == 400

    # Verify semicolon-delimited CSV auto-detection
    semi_csv = "date;latitude;longitude;severity;weather\n2024-02-01;48.8566;2.3522;Serious;Pluie\n"
    semi_res = client.post(
        "/api/datasets/preview",
        files=make_csv_file(semi_csv, "french_semi.csv"),
    )
    assert semi_res.status_code == 200
    assert len(semi_res.json()["columns"]) == 5
