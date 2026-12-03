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


def test_usa_dc_and_nz_and_year_filter(client):
    dc_csv = (
        "CRIMEID,REPORTDATE,ADDRESS,WARD,LATITUDE,LONGITUDE,TOTAL_VEHICLES,"
        "FATAL_DRIVER,MAJORINJURIES_DRIVER,MINORINJURIES_DRIVER\n"
        "101,1735689600000,100 MAIN ST,Ward 1,38.90,-77.03,2,1,0,0\n"
        "102,1704067200000,200 OAK ST,Ward 2,38.91,-77.04,1,0,0,2\n"
    )
    r_dc = client.post("/api/datasets/upload", files=make_csv_file(dc_csv, "dc.csv"), data={"name": "DC"})
    assert r_dc.status_code == 201
    ds_dc = r_dc.json()["id"]
    d_dc = client.get(f"/api/dashboard/summary?dataset_id={ds_dc}").json()
    assert d_dc["kpis"]["total_fatalities"] == 1
    assert d_dc["kpis"]["total_injuries"] == 2

    nz_csv = (
        "OBJECTID,crashYear,crashSeverity,fatalCount,seriousInjuryCount,minorInjuryCount,"
        "region,tlaName,weatherA,roadSurface,light,speedLimit,urban,latitude,longitude\n"
        "1,2023,Fatal Crash,1,0,0,Auckland Region,Auckland,Fine,Sealed,Dark,50,Urban,-36.85,174.76\n"
        "2,2024,Minor Crash,0,0,1,Canterbury Region,Christchurch,Light rain,Sealed,Bright sun,60,Urban,-43.53,172.63\n"
    )
    r_nz = client.post("/api/datasets/upload", files=make_csv_file(nz_csv, "nz.csv"), data={"name": "NZ"})
    assert r_nz.status_code == 201
    ds_nz = r_nz.json()["id"]
    y_res = client.get(f"/api/dashboard/summary?dataset_id={ds_nz}&year=2024").json()
    assert y_res["kpis"]["total_accidents"] == 1
    assert y_res["kpis"]["total_injuries"] == 1
    acc_nz = client.get(f"/api/accidents?dataset_id={ds_nz}").json()
    assert all(item["month"] is None and item["hour"] is None for item in acc_nz["items"])


def test_dubai_uae_and_bengaluru_india_gps_hotspots(client):
    dubai_csv = (
        "OBJECTID,Acc_ID,Acc_Time,Category,Severity,Type,Latitude,Longitude,COMM_NAME_EN,Street_Name,Street_Class,Acc_Day,Acc_Hour\n"
        "1,6209945908,1738824615000,Traffic Accidents,High,Two Vehicles Collision,25.1941,55.2666,BUSINESS BAY,Al Mustaqbal St,Collector Road,Thursday,6\n"
        "2,6209942016,1738824534000,Traffic Accidents,Low,Collision with Pole,25.2705,55.3297,AL MUTEENA,108 Road,Arterial Road,Thursday,6\n"
        "3,6209920238,1738824062000,Traffic Accidents,Low,Collision with Barrier,25.0750,55.1400,MARSA DUBAI,Marina Walk,Local Road,Thursday,6\n"
        "4,6209879633,1738823136000,Traffic Accidents,High,Run Over,25.1972,55.2744,BURJ KHALIFA,Sheikh Mohammed Blvd,Collector Road,Thursday,6\n"
    )
    prev_db = client.post("/api/datasets/preview", files=make_csv_file(dubai_csv, "dubai.csv"))
    assert prev_db.status_code == 200
    assert prev_db.json()["detected_format"] == "Dubai Police Traffic Incident Reports (UAE)"

    res_db = client.post("/api/datasets/upload", files=make_csv_file(dubai_csv, "dubai.csv"), data={"name": "Dubai Mini"})
    assert res_db.status_code == 201
    ds_db = res_db.json()
    assert ds_db["row_count_cleaned"] == 4
    assert ds_db["missing_coords_count"] == 0

    loc_db = client.get(f"/api/analysis/location?dataset_id={ds_db['id']}").json()
    assert loc_db["total_mapped_records"] == 4
    dash_db = client.get(f"/api/dashboard/summary?dataset_id={ds_db['id']}").json()
    assert dash_db["kpis"]["total_fatalities"] == 0
    assert dash_db["kpis"]["total_injuries"] == 0

    blr_csv = (
        "deviceCode_deviceCode,deviceCode_location_latitude,deviceCode_location_longitude,"
        "deviceCode_location_wardName,deviceCode_pyld_alarmType,deviceCode_pyld_speed,deviceCode_time_recordedTime_$date\n"
        "864504031502210,12.9890,77.7272,Hudi,Overspeed,14,2018-02-01T02:05:54.000Z\n"
        "864504031502210,12.9895,77.7280,Hudi,UFCW,20,2018-02-01T02:15:54.000Z\n"
        "864504031502210,12.9901,77.7285,Hudi,PCW,24,2018-02-01T02:25:54.000Z\n"
        "864504031502210,12.9905,77.7291,Hudi,FCW,28,2018-02-01T02:35:54.000Z\n"
        "864504031502210,12.9912,77.7298,Hudi,HMW,19,2018-02-01T02:45:54.000Z\n"
        "864504031502210,12.9787,77.7421,Kadugodi,PCW,25,2018-02-02T03:12:02.000Z\n"
        "864504031502210,12.9791,77.7426,Kadugodi,FCW,29,2018-02-02T03:22:02.000Z\n"
        "864504031502210,12.9795,77.7430,Kadugodi,UFCW,21,2018-02-02T03:32:02.000Z\n"
        "864504031502210,12.9799,77.7435,Kadugodi,HMW,17,2018-02-02T03:42:02.000Z\n"
        "864504031502210,12.9803,77.7440,Kadugodi,LDWL,23,2018-02-02T03:52:02.000Z\n"
        "864504031502210,12.9352,77.6245,Koramangala,UFCW,22,2018-02-04T05:20:00.000Z\n"
        "864504031502210,12.9356,77.6250,Koramangala,FCW,31,2018-02-04T05:30:00.000Z\n"
        "864504031502210,12.9360,77.6255,Koramangala,PCW,27,2018-02-04T05:40:00.000Z\n"
        "864504031502210,12.9364,77.6260,Koramangala,HMW,16,2018-02-04T05:50:00.000Z\n"
        "864504031502210,12.9368,77.6265,Koramangala,LDWR,18,2018-02-04T06:00:00.000Z\n"
    )
    prev_in = client.post("/api/datasets/preview", files=make_csv_file(blr_csv, "blr.csv"))
    assert prev_in.status_code == 200
    assert prev_in.json()["detected_format"] == "India Bengaluru CAS Road Safety Alerts"
    assert prev_in.json()["suggested_mapping"]["source_record_id"] is None

    res_in = client.post("/api/datasets/upload", files=make_csv_file(blr_csv, "blr.csv"), data={"name": "Bengaluru Mini"})
    assert res_in.status_code == 201
    ds_in = res_in.json()
    # Must NOT collapse rows by deviceCode_deviceCode
    assert ds_in["row_count_cleaned"] == 15
    assert ds_in["missing_coords_count"] == 0

    loc_in = client.get(f"/api/analysis/location?dataset_id={ds_in['id']}").json()
    assert loc_in["total_mapped_records"] == 15
    hot_in = client.get(f"/api/hotspots?dataset_id={ds_in['id']}&n_clusters=3").json()
    assert hot_in["total_clustered_records"] == 15
    assert len(hot_in["hotspots"]) == 3
    # Verify honest zero casualties + IST hour (02:05Z -> 07:35 IST -> hour 7)
    acc_in = client.get(f"/api/accidents?dataset_id={ds_in['id']}&page_size=20").json()
    hours = {item["hour"] for item in acc_in["items"]}
    assert 7 in hours
    dash_in = client.get(f"/api/dashboard/summary?dataset_id={ds_in['id']}").json()
    assert dash_in["kpis"]["total_fatalities"] == 0
    assert dash_in["kpis"]["total_injuries"] == 0


def test_india_ksp_multiyear_fir_schema(client):
    ksp_csv = (
        "District_Name,UnitName,FIR_YEAR,FIR_MONTH,FIR_Day,FIR Type,CrimeGroup_Name,CrimeHead_Name,"
        "Latitude,Longitude,ActSection,Male,Female,Boy,Girl,VICTIM COUNT,Unit_ID,FIR_DATE\n"
        "Bengaluru City,Halasur Traffic PS,2018,1,1,Heinous,MOTOR VEHICLE ACCIDENTS FATAL,Other Roads,12.9784,77.6288,\"IPC 1860 U/s: 279,304(A)\",1,0,0,0,0,1775,2018-01-01\n"
        "Bengaluru City,Madivala Traffic PS,2020,6,15,Non Heinous,MOTOR VEHICLE ACCIDENTS NON-FATAL,National Highways,12.9117,77.6260,\"IPC 1860 U/s: 279,338\",0,2,0,0,0,1763,2020-06-15\n"
        "Mysuru City,Devaraja Traffic PS,2022,9,10,Non Heinous,MOTOR VEHICLE ACCIDENTS NON-FATAL,State Highways,12.3051,76.6551,\"IPC 1860 U/s: 279,337\",1,0,0,0,0,1801,2022-09-10\n"
        "Bengaluru City,Devanahalli Traffic PS,2024,2,20,Non Heinous,MOTOR VEHICLE ACCIDENTS NON-FATAL,Other Roads,13.0730,77.6436,\"IPC 1860 U/s: 279\",0,0,0,0,0,1899,2024-02-20\n"
    )
    prev = client.post("/api/datasets/preview", files=make_csv_file(ksp_csv, "ksp.csv"))
    assert prev.status_code == 200
    assert prev.json()["detected_format"] == "India Karnataka State Police Road Accident FIRs (KSP)"

    res = client.post("/api/datasets/upload", files=make_csv_file(ksp_csv, "ksp.csv"), data={"name": "KSP Mini"})
    assert res.status_code == 201
    ds = res.json()
    assert ds["row_count_cleaned"] == 4
    assert ds["missing_coords_count"] == 0

    f_opts = client.get(f"/api/datasets/filters?dataset_id={ds['id']}").json()
    assert f_opts["years"] == [2024, 2022, 2020, 2018]
    assert set(f_opts["severities"]) == {"Fatal", "Serious", "Slight", "Property Damage Only"}

    dash = client.get(f"/api/dashboard/summary?dataset_id={ds['id']}").json()
    assert dash["kpis"]["total_fatalities"] == 1
    assert dash["kpis"]["total_injuries"] == 3

    acc = client.get(f"/api/accidents?dataset_id={ds['id']}&page_size=10").json()
    # Date-only FIRs must leave hour unassigned rather than falsely assuming midnight 00:00
    assert all(item["hour"] is None for item in acc["items"])
