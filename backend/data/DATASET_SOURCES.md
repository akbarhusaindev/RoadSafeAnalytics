# Authentic Public Dataset Sources

RoadSafe Analytics uses authentic, publicly available government and peer-reviewed road safety datasets and never fabricates accident statistics or geographical coordinates.

## Included Multi-Country Sample Datasets

| Country / Region | Dataset File | Official Source & License | Records | GPS Coordinates |
| :--- | :--- | :--- | ---: | :--- |
| **United Kingdom** | `sample_uk_dft_collisions_2023.csv` | UK Department for Transport (DfT) STATS19 2023 Collisions ([data.dft.gov.uk](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv), OGL v3.0) | 6,000 | Yes (5,998 valid WGS84) |
| **India** | `sample_india_nhai_highways.csv` | National Highways Authority of India (NHAI) Pune–Solapur NH-9 & Barwa-Adda–Panagarh NH-2 ([Zenodo DOI 10.5281/zenodo.7773156](https://zenodo.org/records/7773156), CC-BY 4.0) | 3,253 | Chainage km only (no WGS84 lat/lon) |
| **Middle East (Qatar)** | `sample_qatar_traffic_accidents.csv` | Qatar Ministry of Interior / Open Data Portal `MOI-OD-C0-00001` ([data.gov.qa](https://www.data.gov.qa/explore/dataset/accident/)) | 3,940 | City/Zone/Street codes only (no WGS84 lat/lon) |
| **Australia (Victoria)** | `sample_australia_victoria_crashes.csv` | Transport Victoria / DataVic Victorian Road Crash Data ([opendata.transport.vic.gov.au](https://opendata.transport.vic.gov.au/), CC-BY 4.0) | 5,000 | Yes (WGS84) |
| **France** | `sample_france_baac_accidents.csv` | French Ministry of the Interior BAAC via Opendatasoft ([public.opendatasoft.com](https://public.opendatasoft.com/explore/dataset/accidents-corporels-de-la-circulation-millesime/), Licence Ouverte) | 4,000 | Yes (WGS84) |

## Transparency Note on Coordinates & Dates
- Datasets without per-row WGS84 latitude/longitude (India NHAI highway chainage & Qatar MOI sector/zone codes) preserve `latitude = null, longitude = null` and are transparently flagged as unmapped rather than synthesized.
- The Qatar MOI dataset reports `accident_year` and `accident_time` without calendar month/day; records are indexed on `YYYY-01-01` for year-level filtering while preserving exact hourly distributions.

## Supported External Public Uploads
Users can upload any additional public CSV road-accident dataset (e.g., US Chicago/NYC/Montgomery County, UK DfT, Australian states, Indian highway/municipal CSVs) using the interactive column mapper.
