import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from app.utils.validators import validate_coordinate_pair

CANONICAL_FIELDS: List[str] = [
    "source_record_id",
    "accident_date",
    "accident_time",
    "latitude",
    "longitude",
    "location_name",
    "severity",
    "fatalities",
    "injuries",
    "casualties",
    "vehicles_count",
    "weather_condition",
    "road_surface_condition",
    "light_condition",
    "road_type",
    "speed_limit",
    "area_type",
]

COLUMN_SYNONYMS: Dict[str, List[str]] = {
    "source_record_id": [
        "collision_index", "accident_no", "num_acc", "no_seq_coll", "crimeid",
        "acc_id", "objectid", "accident_index", "crash_record_id", "collision_id",
        "report_number", "incident_id", "accident_id", "sl_no", "id",
    ],
    "accident_date": [
        "fir_date", "accident_date", "dt_accdn", "reportdate", "acc_time",
        "devicecode_time_recordedtime_$date", "crash_date", "date", "datetime",
        "crashyear", "accident_year", "crash_date_time", "crash_datetime",
        "accident_datetime", "start_time", "occurred_at",
    ],
    "accident_time": [
        "accident_time", "heure_accdn", "acc_hour", "time_of_accident", "time",
        "crash_time", "hrmn", "hour", "crash_hour",
    ],
    "latitude": ["latitude", "devicecode_location_latitude", "loc_lat", "lat", "y_coord", "lat_dd"],
    "longitude": ["longitude", "devicecode_location_longitude", "loc_long", "long", "lon", "lng", "x_coord", "lon_dd"],
    "location_name": [
        "district_name", "lga_name", "tlaname", "comm_name_en", "devicecode_location_wardname",
        "region", "ward", "rue_accdn", "mrc", "dep_name",
        "nom_com", "com_name", "police_force", "local_authority_ons_district",
        "borough", "municipality", "city", "county", "district", "street_name",
        "on_street_name", "road_name", "location", "accident_location_a", "state",
    ],
    "severity": [
        "collision_severity", "crashseverity", "accident_severity_c",
        "accident_severity", "severity", "crimegroup_name", "devicecode_pyld_alarmtype",
        "gravite", "grav", "most_severe_injury",
        "injury_severity", "acrs_report_type", "crash_severity",
    ],
    "fatalities": [
        "fatality", "fatalcount", "nb_morts", "death_count",
        "number_of_casualties_fatel", "fatalities", "number_of_persons_killed",
        "injuries_fatal", "fatal_count", "deaths", "persons_killed",
    ],
    "injuries": [
        "injuries", "number_of_persons_injured", "injuries_total", "injured_count",
        "persons_injured", "num_injured",
    ],
    "casualties": [
        "number_of_casualties", "nb_victimes_total", "total_persons", "inj_or_fatal",
        "casualties", "total_casualties", "casualty_count",
    ],
    "vehicles_count": [
        "number_of_vehicles", "no_of_vehicles", "nb_veh_impliques_accdn",
        "total_vehicles", "vehicles_count", "num_vehicles", "vehicle_count",
    ],
    "weather_condition": [
        "weather_conditions_h", "weather_conditions", "weather_condition", "weathera",
        "weather", "cd_cond_meteo", "atm", "atmospheric_conditions",
    ],
    "road_surface_condition": [
        "road_surface_conditions", "road_condition_f", "roadsurface", "road_status",
        "cd_etat_surfc", "roadway_surface_cond", "surface_condition", "road_surface",
        "road_condition", "surf",
    ],
    "light_condition": [
        "light_conditions", "light_condition", "lighting_condition", "light",
        "cd_eclrm", "lighting", "lum",
    ],
    "road_type": [
        "road_type", "street_class", "crimehead_name", "road_feature_e", "cd_categ_route", "catr",
        "trafficway_type", "road_class", "highway_type",
    ],
    "speed_limit": [
        "speed_limit", "speedlimit", "speed_zone", "vitesse_autor",
        "posted_speed_limit", "vma", "max_speed",
    ],
    "area_type": [
        "urban_or_rural_area", "urban", "deg_urban_name", "agg",
        "area_type", "urban_rural",
    ],
}

# Official UK Department for Transport (STATS19) code tables
STATS19_SEVERITY = {1: "Fatal", 2: "Serious", 3: "Slight"}
STATS19_WEATHER = {
    1: "Fine no high winds", 2: "Raining no high winds", 3: "Snowing no high winds",
    4: "Fine + high winds", 5: "Raining + high winds", 6: "Snowing + high winds",
    7: "Fog or mist", 8: "Other", 9: "Unknown", -1: "Unknown",
}
STATS19_ROAD_SURFACE = {
    1: "Dry", 2: "Wet or damp", 3: "Snow", 4: "Frost or ice",
    5: "Flood over 3cm. deep", 6: "Oil or diesel", 7: "Mud", 9: "Unknown", -1: "Unknown",
}
STATS19_LIGHT = {
    1: "Daylight", 4: "Darkness - lights lit", 5: "Darkness - lights unlit",
    6: "Darkness - no lighting", 7: "Darkness - lighting unknown", -1: "Unknown",
}
STATS19_ROAD_TYPE = {
    1: "Roundabout", 2: "One way street", 3: "Dual carriageway", 6: "Single carriageway",
    7: "Slip road", 9: "Unknown", 12: "One way street/Slip road", -1: "Unknown",
}
STATS19_AREA = {1: "Urban", 2: "Rural", 3: "Unallocated", -1: "Unknown"}
STATS19_POLICE_FORCE = {
    1: "Metropolitan Police", 3: "Cumbria", 4: "Lancashire", 5: "Merseyside",
    6: "Greater Manchester", 7: "Cheshire", 10: "Northumbria", 11: "Durham",
    12: "North Yorkshire", 13: "West Yorkshire", 14: "South Yorkshire", 16: "Humberside",
    17: "Cleveland", 20: "West Midlands", 21: "Staffordshire", 22: "West Mercia",
    23: "Warwickshire", 30: "Derbyshire", 31: "Nottinghamshire", 32: "Lincolnshire",
    33: "Leicestershire", 34: "Northamptonshire", 35: "Cambridgeshire", 36: "Norfolk",
    37: "Suffolk", 40: "Bedfordshire", 41: "Hertfordshire", 42: "Essex",
    43: "Thames Valley", 44: "Hampshire", 45: "Surrey", 46: "Kent", 47: "Sussex",
    48: "City of London", 50: "Devon & Cornwall", 52: "Avon & Somerset", 53: "Gloucestershire",
    54: "Wiltshire", 55: "Dorset", 60: "North Wales", 61: "Gwent", 62: "South Wales",
    63: "Dyfed-Powys", 99: "Police Scotland",
}

# Indian NHAI / IRC:53 code tables (Zenodo DOI 10.5281/zenodo.7773156)
INDIA_NHAI_SEVERITY = {1: "Fatal", 2: "Serious", 3: "Slight", 4: "Property Damage Only"}
INDIA_NHAI_WEATHER = {
    1: "Fine / Clear", 2: "Rainy", 3: "Fog / Mist", 4: "Cloudy / Overcast",
    5: "Hail / Sleet", 6: "Snow", 7: "Strong Wind", 8: "Dust / Haze",
    9: "Smoke", 10: "Hot / Sunny", 11: "Cold", 12: "Other",
}
INDIA_NHAI_ROAD_COND = {
    1: "Dry / Good", 2: "Wet / Slippery", 3: "Muddy / Loose",
    4: "Rough / Potholed", 5: "Under Repair", 6: "Flooded", 7: "Snow / Ice", 8: "Other",
}
INDIA_NHAI_ROAD_FEAT = {
    1: "Single Lane", 2: "Two Lanes", 3: "Three Lanes+",
    4: "Four Lanes / Divided", 5: "Culvert / Bridge", 9: "Other",
}
INDIA_NHAI_AREA = {1: "Urban Highway", 2: "Rural Highway"}

# Canada Montreal / SAAQ data dictionary codes
SAAQ_WEATHER = {
    11: "Clear", 12: "Overcast / Cloudy", 13: "Fog / Mist", 14: "Rain / Drizzle",
    15: "Heavy Rain", 16: "Strong Wind", 17: "Snow / Hail", 18: "Blowing Snow",
    19: "Freezing Rain", 99: "Other",
}
SAAQ_SURFACE = {
    11: "Dry", 12: "Wet", 13: "Standing Water", 14: "Sand / Gravel",
    15: "Slush", 16: "Snowy", 17: "Hard-Packed Snow", 18: "Icy",
    19: "Muddy", 20: "Oily", 99: "Other",
}
SAAQ_LIGHT = {
    1: "Daylight - Clear",
    2: "Daylight - Twilight",
    3: "Darkness - Lights Lit",
    4: "Darkness - Unlit Road",
}

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Intel/Mobileye Collision Avoidance System (CAS) alert tiers -> severity mapping
BENGALURU_CAS_SEVERITY: Dict[str, Tuple[str, int]] = {
    "PCW": ("Serious", 3),   # Pedestrian Collision Warning (high vulnerability)
    "FCW": ("Serious", 3),   # Forward Collision Warning (imminent rear-end risk)
    "UFCW": ("Slight", 2),   # Urban Forward Collision Warning
    "HMW": ("Slight", 2),    # Headway Monitoring Warning
    "OVERSPEED": ("Property Damage Only", 1),
    "LDWL": ("Property Damage Only", 1),
    "LDWR": ("Property Damage Only", 1),
}


def suggest_column_mapping(columns: List[str]) -> Tuple[Dict[str, Optional[str]], str]:
    """Suggest canonical field mapping from raw CSV column names and detect known schemas."""
    normalized = {col.strip().lower().replace(" ", "_").replace("-", "_"): col for col in columns}
    mapping: Dict[str, Optional[str]] = {}
    for target, candidates in COLUMN_SYNONYMS.items():
        matched: Optional[str] = None
        for cand in candidates:
            if cand in normalized:
                matched = normalized[cand]
                break
        if matched is None and target != "source_record_id":
            long_cands = [c for c in candidates if len(c) >= 5]
            for norm_col, orig_col in normalized.items():
                if any(cand in norm_col for cand in long_cands):
                    matched = orig_col
                    break
        mapping[target] = matched

    cols_lower = set(normalized.keys())
    if {"collision_index", "collision_severity", "light_conditions"}.issubset(cols_lower):
        detected_format = "UK DfT STATS19 Road Safety Data"
    elif {"fir_date", "crimegroup_name", "crimehead_name", "district_name"}.issubset(cols_lower):
        detected_format = "India Karnataka State Police Road Accident FIRs (KSP)"
    elif {"acc_id", "acc_time", "comm_name_en"}.issubset(cols_lower):
        detected_format = "Dubai Police Traffic Incident Reports (UAE)"
    elif {"devicecode_location_latitude", "devicecode_pyld_alarmtype", "devicecode_location_wardname"}.issubset(cols_lower):
        detected_format = "India Bengaluru CAS Road Safety Alerts"
    elif {"accident_severity_c", "weather_conditions_h", "road_condition_f"}.issubset(cols_lower):
        detected_format = "India NHAI Highway Accident Dataset"
    elif {"accident_year", "accident_severity", "road_status"}.issubset(cols_lower):
        detected_format = "Qatar MOI Traffic Accidents (Middle East)"
    elif {"accident_no", "lga_name", "seriousinjury"}.issubset(cols_lower):
        detected_format = "Australia Transport Victoria Road Crash Data"
    elif {"num_acc", "lum", "atm", "grav"}.issubset(cols_lower):
        detected_format = "France BAAC Road Traffic Accidents"
    elif {"crashseverity", "tlaname", "weathera"}.issubset(cols_lower):
        detected_format = "New Zealand NZTA CAS Road Crash Data"
    elif {"no_seq_coll", "dt_accdn", "gravite"}.issubset(cols_lower):
        detected_format = "Canada Montreal SPVM Collisions"
    elif {"crimeid", "reportdate", "ward"}.issubset(cols_lower):
        detected_format = "USA Washington DC Crashes"
    elif {"crash_record_id", "most_severe_injury"}.issubset(cols_lower):
        detected_format = "City of Chicago Traffic Crashes"
    elif {"collision_id", "number_of_persons_injured"}.issubset(cols_lower):
        detected_format = "NYC Motor Vehicle Collisions"
    else:
        detected_format = "Custom Road Accident CSV"

    return mapping, detected_format


def _is_numeric_code_series(series: pd.Series) -> bool:
    non_null = series.dropna()
    if non_null.empty:
        return False
    numeric = pd.to_numeric(non_null, errors="coerce")
    return float(numeric.notna().mean()) > 0.95


def _decode_with_table(
    series: pd.Series, table: Dict[int, str], fallback_prefix: Optional[str] = None
) -> pd.Series:
    if not _is_numeric_code_series(series):
        return (
            series.fillna("Unknown")
            .astype(str)
            .str.strip()
            .replace({"": "Unknown", "nan": "Unknown", "None": "Unknown", "-1": "Unknown"})
        )

    numeric = pd.to_numeric(series, errors="coerce")

    def _map_val(val: float) -> str:
        if pd.isna(val):
            return "Unknown"
        ival = int(val)
        if ival in table:
            return table[ival]
        if fallback_prefix:
            return f"{fallback_prefix} {ival}"
        return "Unknown"

    return numeric.map(_map_val)


def normalize_severity(val: Any) -> Tuple[str, int]:
    """Normalize severity label across UK, India, Qatar, US, Canada, Australia, NZ, France datasets."""
    if pd.isna(val):
        return "Unknown", 0
    s = str(val).strip()
    sl = s.lower()
    if (
        sl in {"1", "fatal", "fatal crash", "fatal accident", "killed", "k", "death injury", "mortel"}
        or "fatal" in sl
        or "death" in sl
        or "mortel" in sl
        or "tué" in sl
    ):
        return "Fatal", 4
    if (
        sl in {"2", "high", "severe", "serious", "serious crash", "serious injury", "serious injury accident", "heavy injury", "incapacitating injury", "grave"}
        or "serious" in sl
        or "heavy" in sl
        or "grievous" in sl
        or "hospitalisé" in sl
        or "grave" in sl
        or "incapacitating" in sl
    ):
        return "Serious", 3
    if (
        sl in {"3", "low", "slight", "minor", "minor crash", "minor injury", "other injury accident", "light injury", "nonincapacitating injury", "léger"}
        or "slight" in sl
        or "minor" in sl
        or "light injury" in sl
        or "other injury" in sl
        or "léger" in sl
        or "nonincapacitating" in sl
    ):
        return "Slight", 2
    if (
        "property damage" in sl
        or "dommages matériels" in sl
        or "no indication" in sl
        or "non injury" in sl
        or "non-injury" in sl
        or "indemne" in sl
        or sl in {"4", "pdo", "uninjured", "simple"}
    ):
        return "Property Damage Only", 1
    return s[:64], 2


def _derive_season(month: Optional[int]) -> Optional[str]:
    if month is None:
        return None
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def _parse_flexible_dates(raw_series: pd.Series) -> pd.Series:
    """Parse ISO dates, DD/MM/YYYY, YYYY/MM/DD, 4-digit years, Excel serials, or epoch ms."""
    num_vals = pd.to_numeric(raw_series, errors="coerce")
    non_null_ratio = float(num_vals.notna().mean()) if len(raw_series) > 0 else 0.0

    # Epoch milliseconds (e.g. USA DC REPORTDATE: 1796061840000)
    if non_null_ratio > 0.9 and (num_vals.between(9e11, 2.5e12).mean() > 0.9):
        parsed = pd.to_datetime(num_vals, unit="ms", errors="coerce")
    # 4-digit years (e.g. Qatar accident_year, NZ crashYear)
    elif non_null_ratio > 0.9 and (num_vals.between(1900, 2100).mean() > 0.9):
        parsed = pd.to_datetime(
            num_vals.dropna().astype(int).astype(str) + "-01-01", errors="coerce"
        ).reindex(raw_series.index)
    # Excel serial dates (e.g. India NHAI dataset: 41518 -> 2013-09-01)
    elif non_null_ratio > 0.9 and (num_vals.between(25000, 80000).mean() > 0.9):
        parsed = pd.to_datetime(num_vals, unit="D", origin="1899-12-30", errors="coerce")
    else:
        s = raw_series.astype(str).str.strip()
        if s.str.match(r"^\d{4}[-/]\d{2}[-/]\d{2}").mean() > 0.7:
            parsed = pd.to_datetime(s, errors="coerce", utc=True)
            if parsed.dt.tz is not None:
                parsed = parsed.dt.tz_convert(None)
        else:
            parsed = pd.to_datetime(s, errors="coerce", dayfirst=True)
            missing = parsed.isna()
            if missing.any():
                parsed.loc[missing] = pd.to_datetime(s[missing], errors="coerce", format="mixed")

    # Clean obviously erroneous future/pre-modern dates without inventing replacements
    valid_mask = parsed.isna() | ((parsed.dt.year >= 1950) & (parsed.dt.year <= 2030))
    return parsed.where(valid_mask, pd.NaT)


def _parse_flexible_hour(time_series: pd.Series, fallback_dt: pd.Series) -> pd.Series:
    """Extract 0..23 hour from HH:MM, ranges ('17:00:00-17:59:00'), 12-hr AM/PM, or integer hour."""
    s = time_series.fillna("").astype(str).str.strip().str.upper()
    # Handle range strings like '17:00:00-17:59:00'
    s_first = s.str.split("-").str[0].str.strip()

    h_24 = pd.to_datetime(s_first, format="%H:%M:%S", errors="coerce").dt.hour
    h_24_short = pd.to_datetime(s_first, format="%H:%M", errors="coerce").dt.hour
    h_12_compact = pd.to_datetime(s_first, format="%I%p", errors="coerce").dt.hour
    h_12_space = pd.to_datetime(s_first, format="%I %p", errors="coerce").dt.hour
    h_num = pd.to_numeric(s_first, errors="coerce")
    h_num = h_num.where((h_num >= 0) & (h_num <= 23))

    return (
        h_24.fillna(h_24_short)
        .fillna(h_12_compact)
        .fillna(h_12_space)
        .fillna(h_num)
        .fillna(fallback_dt.dt.hour)
    )


def _extract_speed_int(val: Any) -> Optional[int]:
    if pd.isna(val):
        return None
    m = re.search(r"(\d+)", str(val))
    if not m:
        return None
    sp = int(m.group(1))
    return sp if 5 <= sp <= 150 else None


def preprocess_dataframe(
    raw_df: pd.DataFrame,
    mapping: Dict[str, Optional[str]],
    is_stats19: bool = False,
    detected_format: str = "",
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Clean, deduplicate, decode, and normalize multi-country accident CSVs without fabricating data."""
    raw_count = int(len(raw_df))
    df = raw_df.copy()

    df = df.drop_duplicates()
    id_col = mapping.get("source_record_id")
    if id_col and id_col in df.columns:
        non_null_ids = df[id_col].notna()
        df_with_id = df[non_null_ids].drop_duplicates(subset=[id_col], keep="first")
        df_without_id = df[~non_null_ids]
        df = pd.concat([df_with_id, df_without_id], ignore_index=True)

    duplicates_removed = raw_count - int(len(df))

    is_india_nhai = "India NHAI" in detected_format or (
        {"Accident_Severity_C", "Weather_Conditions_H"}.issubset(set(df.columns))
    )
    is_qatar = "Qatar" in detected_format or (
        {"accident_year", "accident_severity", "road_status"}.issubset(set(df.columns))
    )
    is_australia = "Australia" in detected_format or (
        {"ACCIDENT_NO", "SERIOUSINJURY"}.issubset(set(df.columns))
    )
    is_nz = "New Zealand" in detected_format or (
        {"crashSeverity", "tlaName"}.issubset(set(df.columns))
    )
    is_montreal = "Montreal" in detected_format or (
        {"NO_SEQ_COLL", "GRAVITE"}.issubset(set(df.columns))
    )
    is_dc = "Washington DC" in detected_format or (
        {"CRIMEID", "REPORTDATE", "WARD"}.issubset(set(df.columns))
    )
    is_dubai = "Dubai" in detected_format or (
        {"Acc_ID", "Acc_Time", "COMM_NAME_EN"}.issubset(set(df.columns))
    )
    is_bengaluru_cas = "Bengaluru" in detected_format or (
        {"deviceCode_location_latitude", "deviceCode_pyld_alarmType", "deviceCode_location_wardName"}.issubset(set(df.columns))
    )
    is_ksp_fir = "Karnataka State Police" in detected_format or (
        {"FIR_DATE", "CrimeGroup_Name", "ActSection"}.issubset(set(df.columns))
    )

    if not is_stats19 and not is_india_nhai and not is_montreal and not is_dubai and not is_bengaluru_cas and not is_ksp_fir:
        sev_col = mapping.get("severity")
        light_col = mapping.get("light_condition")
        if sev_col and sev_col in df.columns and _is_numeric_code_series(df[sev_col]):
            if light_col and light_col in df.columns and _is_numeric_code_series(df[light_col]):
                is_stats19 = True

    out = pd.DataFrame(index=df.index)
    out["source_record_id"] = (
        df[id_col].astype(str).where(df[id_col].notna(), None)
        if id_col and id_col in df.columns
        else None
    )

    # Date & Time parsing
    date_col = mapping.get("accident_date")
    time_col = mapping.get("accident_time")

    is_year_only_date = False
    if not is_bengaluru_cas and date_col and date_col in df.columns and len(df) > 0:
        num_dates = pd.to_numeric(df[date_col], errors="coerce")
        if float(num_dates.notna().mean()) > 0.9 and float(num_dates.between(1900, 2100).mean()) > 0.9:
            is_year_only_date = True

    if is_bengaluru_cas and date_col and date_col in df.columns:
        parsed_dt = (
            pd.to_datetime(df[date_col], errors="coerce", utc=True)
            .dt.tz_convert("Asia/Kolkata")
            .dt.tz_localize(None)
        )
    elif date_col and date_col in df.columns:
        parsed_dt = _parse_flexible_dates(df[date_col])
    else:
        parsed_dt = pd.Series(pd.NaT, index=df.index)

    if is_year_only_date:
        hour_series = pd.Series(pd.NA, index=df.index, dtype="Int64")
    elif time_col and time_col in df.columns:
        hour_series = _parse_flexible_hour(df[time_col], parsed_dt)
    else:
        non_null_dt = parsed_dt.dropna()
        has_clock_time = bool(
            not non_null_dt.empty
            and (
                (non_null_dt.dt.hour != 0)
                | (non_null_dt.dt.minute != 0)
                | (non_null_dt.dt.second != 0)
            ).any()
        )
        hour_series = (
            parsed_dt.dt.hour
            if has_clock_time
            else pd.Series(pd.NA, index=df.index, dtype="Int64")
        )

    out["accident_datetime"] = parsed_dt
    out["accident_date"] = parsed_dt.dt.date
    out["year"] = parsed_dt.dt.year.astype("Int64")
    if is_year_only_date:
        # Year-only feeds (e.g. NZTA CAS) do not contain calendar month/day; avoid fabricating Jan 1 spikes
        out["month"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
        out["day_of_week"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
        out["day_name"] = None
        out["is_weekend"] = None
    else:
        out["month"] = parsed_dt.dt.month.astype("Int64")
        out["day_of_week"] = parsed_dt.dt.day_of_week.astype("Int64")
        out["day_name"] = parsed_dt.dt.day_of_week.map(
            lambda d: DAY_NAMES[int(d)] if pd.notna(d) else None
        )
        out["is_weekend"] = parsed_dt.dt.day_of_week.map(
            lambda d: bool(int(d) >= 5) if pd.notna(d) else None
        )

    out["hour"] = hour_series.astype("Int64")
    out["time_of_day_period"] = out["hour"].map(
        lambda h: ("Daytime" if 6 <= int(h) < 18 else "Nighttime") if pd.notna(h) else "Unknown"
    )
    out["season"] = out["month"].map(
        lambda m: _derive_season(int(m)) if pd.notna(m) else None
    )

    # Coordinates (strictly real coordinates, never fabricated)
    lat_col = mapping.get("latitude")
    lon_col = mapping.get("longitude")
    lats: List[Optional[float]] = []
    lons: List[Optional[float]] = []
    missing_coords_count = 0

    if lat_col and lon_col and lat_col in df.columns and lon_col in df.columns:
        for la, lo in zip(df[lat_col].tolist(), df[lon_col].tolist()):
            vla, vlo = validate_coordinate_pair(la, lo)
            if vla is None or vlo is None:
                missing_coords_count += 1
            lats.append(vla)
            lons.append(vlo)
    else:
        missing_coords_count = len(df)
        lats = [None] * len(df)
        lons = [None] * len(df)

    out["latitude"] = lats
    out["longitude"] = lons

    # Location name
    loc_col = mapping.get("location_name")
    if is_qatar and "city" in df.columns:
        cities = df["city"].fillna(-1).astype(str).str.strip().str.zfill(3)
        zones = df["zone"].fillna(-1).astype(int) if "zone" in df.columns else pd.Series(-1, index=df.index)
        out["location_name"] = [
            f"Qatar City {c} (Zone {z})" if z > 0 else f"Qatar City {c}"
            for c, z in zip(cities.tolist(), zones.tolist())
        ]
    elif is_india_nhai and "Accident_Location_A" in df.columns:
        loc_base = _decode_with_table(df["Accident_Location_A"], INDIA_NHAI_AREA)
        if "Accident_Location_A_Chainage_km_RoadSide" in df.columns:
            side = df["Accident_Location_A_Chainage_km_RoadSide"].fillna("").astype(str).str.strip()
            out["location_name"] = [
                f"{b} ({s})" if s and s != "nan" else b
                for b, s in zip(loc_base.tolist(), side.tolist())
            ]
        else:
            out["location_name"] = loc_base
    elif loc_col and loc_col in df.columns:
        if is_stats19 and "police" in loc_col.lower():
            out["location_name"] = _decode_with_table(
                df[loc_col], STATS19_POLICE_FORCE, fallback_prefix="Force"
            )
        else:
            out["location_name"] = (
                df[loc_col]
                .fillna("Unspecified")
                .astype(str)
                .str.strip()
                .replace({"": "Unspecified", "-1": "Unspecified", "nan": "Unspecified"})
            )
    else:
        out["location_name"] = "Unspecified"

    # Area type, road type, speed limit
    area_col = mapping.get("area_type")
    if is_ksp_fir:
        ch = df.get("CrimeHead_Name", pd.Series("", index=df.index)).fillna("").astype(str)
        dist = df.get("District_Name", pd.Series("", index=df.index)).fillna("").astype(str)
        out["area_type"] = np.where(
            ch.isin(["National Highways", "State Highways"]),
            "Highway Corridor",
            np.where(dist.str.contains("City", case=False, na=False), "Urban", "District / Rural"),
        )
    elif is_india_nhai and "Accident_Location_A" in df.columns:
        out["area_type"] = _decode_with_table(df["Accident_Location_A"], {1: "Urban", 2: "Rural"})
    elif area_col and area_col in df.columns:
        out["area_type"] = _decode_with_table(df[area_col], STATS19_AREA)
    else:
        out["area_type"] = "Unknown"

    road_col = mapping.get("road_type")
    if is_india_nhai and road_col and road_col in df.columns:
        out["road_type"] = _decode_with_table(df[road_col], INDIA_NHAI_ROAD_FEAT)
    elif road_col and road_col in df.columns:
        out["road_type"] = _decode_with_table(df[road_col], STATS19_ROAD_TYPE)
    else:
        out["road_type"] = "Unknown"

    speed_col = mapping.get("speed_limit")
    if speed_col and speed_col in df.columns:
        out["speed_limit"] = df[speed_col].map(_extract_speed_int).astype("Int64")
    else:
        out["speed_limit"] = pd.Series(pd.NA, index=df.index, dtype="Int64")

    # Casualties, fatalities, injuries, and severity
    cas_col = mapping.get("casualties")
    fat_col = mapping.get("fatalities")
    inj_col = mapping.get("injuries")

    if is_dc:
        fat_cols = [c for c in df.columns if c.startswith("FATAL")]
        maj_cols = [c for c in df.columns if c.startswith("MAJORINJURIES")]
        min_cols = [c for c in df.columns if c.startswith("MINORINJURIES")]
        fat_s = df[fat_cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1).clip(lower=0).astype(int)
        maj_s = df[maj_cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1).clip(lower=0).astype(int)
        min_s = df[min_cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1).clip(lower=0).astype(int)
        inj_s = maj_s + min_s
        out["fatalities"] = fat_s
        out["injuries"] = inj_s
        out["casualties"] = fat_s + inj_s
        sev_labels = np.where(
            fat_s > 0, "Fatal",
            np.where(maj_s > 0, "Serious", np.where(min_s > 0, "Slight", "Property Damage Only")),
        )
        norm_pairs = [normalize_severity(v) for v in sev_labels.tolist()]
        out["severity"] = [p[0] for p in norm_pairs]
        out["severity_rank"] = [p[1] for p in norm_pairs]
    elif is_ksp_fir:
        cg = df.get("CrimeGroup_Name", pd.Series("", index=df.index)).fillna("").astype(str).str.upper()
        act = df.get("ActSection", pd.Series("", index=df.index)).fillna("").astype(str).str.upper()
        is_fatal = (
            (cg.str.contains("FATAL", na=False) & ~cg.str.contains("NON-FATAL", na=False))
            | act.str.contains(r"304\(?A\)?", regex=True, na=False)
        )
        has_grievous = act.str.contains(r"\b338\b", regex=True, na=False)
        has_simple = act.str.contains(r"\b337\b", regex=True, na=False)

        sev_labels = np.where(
            is_fatal,
            "Fatal",
            np.where(has_grievous, "Serious", np.where(has_simple, "Slight", "Property Damage Only")),
        )
        norm_pairs = [normalize_severity(v) for v in sev_labels.tolist()]
        out["severity"] = [p[0] for p in norm_pairs]
        out["severity_rank"] = [p[1] for p in norm_pairs]

        victims_sum = (
            pd.to_numeric(df.get("Male", 0), errors="coerce").fillna(0).clip(lower=0)
            + pd.to_numeric(df.get("Female", 0), errors="coerce").fillna(0).clip(lower=0)
            + pd.to_numeric(df.get("Boy", 0), errors="coerce").fillna(0).clip(lower=0)
            + pd.to_numeric(df.get("Girl", 0), errors="coerce").fillna(0).clip(lower=0)
        ).astype(int)
        recorded_vc = pd.to_numeric(df.get("VICTIM COUNT", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
        total_victims = np.maximum(victims_sum, recorded_vc)

        fat_s = np.where(is_fatal, 1, 0)
        inj_s = np.where(
            is_fatal,
            np.maximum(0, total_victims - 1),
            np.maximum(total_victims, np.where(has_grievous | has_simple, 1, 0)),
        )
        out["fatalities"] = fat_s.astype(int)
        out["injuries"] = inj_s.astype(int)
        out["casualties"] = (fat_s + inj_s).astype(int)
    else:
        sev_col = mapping.get("severity")
        if sev_col and sev_col in df.columns:
            if is_bengaluru_cas:
                norm_pairs = [
                    BENGALURU_CAS_SEVERITY.get(str(v).strip().upper(), normalize_severity(v))
                    if pd.notna(v)
                    else ("Unknown", 0)
                    for v in df[sev_col].tolist()
                ]
                out["severity"] = [p[0] for p in norm_pairs]
                out["severity_rank"] = [p[1] for p in norm_pairs]
            else:
                if is_india_nhai and _is_numeric_code_series(df[sev_col]):
                    sev_raw = _decode_with_table(df[sev_col], INDIA_NHAI_SEVERITY)
                elif is_stats19 and _is_numeric_code_series(df[sev_col]):
                    sev_raw = _decode_with_table(df[sev_col], STATS19_SEVERITY)
                else:
                    sev_raw = df[sev_col]
                norm_pairs = [normalize_severity(v) for v in sev_raw.tolist()]
                out["severity"] = [p[0] for p in norm_pairs]
                out["severity_rank"] = [p[1] for p in norm_pairs]
        else:
            out["severity"] = "Unknown"
            out["severity_rank"] = 0

        if is_india_nhai:
            fat_s = pd.to_numeric(df.get("Number_of_Casualties_Fatel", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            griev_s = pd.to_numeric(df.get("Number_of_Casualties_GrievousInjury", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            minor_s = pd.to_numeric(df.get("Number_of_Casualties_MinorInjury", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            inj_s = griev_s + minor_s
            cas_s = pd.to_numeric(df.get("Number_of_Casualties", fat_s + inj_s), errors="coerce").fillna(0).clip(lower=0).astype(int)
            out["fatalities"] = fat_s
            out["injuries"] = inj_s
            out["casualties"] = np.maximum(cas_s, fat_s + inj_s)
        elif is_australia:
            fat_s = pd.to_numeric(df.get("FATALITY", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            ser_s = pd.to_numeric(df.get("SERIOUSINJURY", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            oth_s = pd.to_numeric(df.get("OTHERINJURY", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            out["fatalities"] = fat_s
            out["injuries"] = ser_s + oth_s
            out["casualties"] = fat_s + ser_s + oth_s
        elif is_nz:
            fat_s = pd.to_numeric(df.get("fatalCount", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            ser_s = pd.to_numeric(df.get("seriousInjuryCount", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            min_s = pd.to_numeric(df.get("minorInjuryCount", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            out["fatalities"] = fat_s
            out["injuries"] = ser_s + min_s
            out["casualties"] = fat_s + ser_s + min_s
        elif is_montreal:
            fat_s = pd.to_numeric(df.get("NB_MORTS", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            ser_s = pd.to_numeric(df.get("NB_BLESSES_GRAVES", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            min_s = pd.to_numeric(df.get("NB_BLESSES_LEGERS", 0), errors="coerce").fillna(0).clip(lower=0).astype(int)
            out["fatalities"] = fat_s
            out["injuries"] = ser_s + min_s
            out["casualties"] = fat_s + ser_s + min_s
        elif is_dubai or is_bengaluru_cas:
            # Police feed / CAS telemetry record severity tier without casualty headcounts; never fabricate casualties
            out["fatalities"] = 0
            out["injuries"] = 0
            out["casualties"] = 0
        else:
            casualties_s = (
                pd.to_numeric(df[cas_col], errors="coerce").fillna(0).clip(lower=0).astype(int)
                if cas_col and cas_col in df.columns
                else None
            )
            fatalities_s = (
                pd.to_numeric(df[fat_col], errors="coerce").fillna(0).clip(lower=0).astype(int)
                if fat_col and fat_col in df.columns
                else None
            )
            injuries_s = (
                pd.to_numeric(df[inj_col], errors="coerce").fillna(0).clip(lower=0).astype(int)
                if inj_col and inj_col in df.columns
                else None
            )

            if fatalities_s is not None and injuries_s is not None:
                out["fatalities"] = fatalities_s
                out["injuries"] = injuries_s
                out["casualties"] = casualties_s if casualties_s is not None else (fatalities_s + injuries_s)
            elif fatalities_s is not None:
                out["fatalities"] = fatalities_s
                inj_derived = out["severity"].isin(["Serious", "Slight"]).astype(int)
                out["injuries"] = inj_derived
                out["casualties"] = fatalities_s + inj_derived
            elif casualties_s is not None:
                is_fatal = out["severity"] == "Fatal"
                fat_derived = np.where(is_fatal & (casualties_s >= 1), 1, 0)
                inj_derived = np.maximum(0, casualties_s - fat_derived)
                out["fatalities"] = fat_derived
                out["injuries"] = inj_derived
                out["casualties"] = casualties_s
            else:
                out["fatalities"] = (out["severity"] == "Fatal").astype(int)
                out["injuries"] = injuries_s if injuries_s is not None else out["severity"].isin(["Serious", "Slight"]).astype(int)
                out["casualties"] = out["fatalities"] + out["injuries"]

    veh_col = mapping.get("vehicles_count")
    if veh_col and veh_col in df.columns:
        vh = pd.to_numeric(df[veh_col], errors="coerce").where(lambda x: x >= 0)
        out["vehicles_count"] = vh.astype("Int64")
    else:
        out["vehicles_count"] = pd.Series(pd.NA, index=df.index, dtype="Int64")

    # Environmental conditions
    w_col = mapping.get("weather_condition")
    if is_india_nhai and w_col and w_col in df.columns:
        out["weather_condition"] = _decode_with_table(df[w_col], INDIA_NHAI_WEATHER)
    elif is_montreal and w_col and w_col in df.columns:
        out["weather_condition"] = _decode_with_table(df[w_col], SAAQ_WEATHER)
    elif w_col and w_col in df.columns:
        out["weather_condition"] = _decode_with_table(df[w_col], STATS19_WEATHER)
    else:
        out["weather_condition"] = "Unknown"

    r_col = mapping.get("road_surface_condition")
    if is_india_nhai and r_col and r_col in df.columns:
        out["road_surface_condition"] = _decode_with_table(df[r_col], INDIA_NHAI_ROAD_COND)
    elif is_montreal and r_col and r_col in df.columns:
        out["road_surface_condition"] = _decode_with_table(df[r_col], SAAQ_SURFACE)
    elif r_col and r_col in df.columns:
        out["road_surface_condition"] = _decode_with_table(df[r_col], STATS19_ROAD_SURFACE)
    else:
        out["road_surface_condition"] = "Unknown"

    l_col = mapping.get("light_condition")
    if is_montreal and l_col and l_col in df.columns:
        out["light_condition"] = _decode_with_table(df[l_col], SAAQ_LIGHT)
    elif l_col and l_col in df.columns:
        out["light_condition"] = _decode_with_table(df[l_col], STATS19_LIGHT)
    elif is_qatar and "weather" in df.columns:
        out["light_condition"] = out["time_of_day_period"].map(
            lambda p: "Daylight" if p == "Daytime" else ("Darkness" if p == "Nighttime" else "Unknown")
        )
    else:
        out["light_condition"] = "Unknown"

    stats = {
        "row_count_raw": raw_count,
        "row_count_cleaned": int(len(out)),
        "duplicates_removed": duplicates_removed,
        "missing_coords_count": missing_coords_count,
    }
    return out, stats
