from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from app.schemas.analytics import HotspotCluster, HotspotsResponse


def run_hotspot_kmeans(
    dataset_id: int,
    df: pd.DataFrame,
    n_clusters: int = 8,
    random_state: int = 42,
) -> Tuple[HotspotsResponse, Dict[str, Any]]:
    """Identify geographical accident concentration hotspots using K-Means clustering on real coordinates."""
    geo_df = df.dropna(subset=["latitude", "longitude"]).copy()
    if len(geo_df) < 10:
        resp = HotspotsResponse(
            dataset_id=dataset_id,
            method="K-Means Spatial Clustering (WGS84 Latitude/Longitude)",
            silhouette_score=None,
            total_clustered_records=int(len(geo_df)),
            hotspots=[],
        )
        return resp, {"n_clusters": 0, "silhouette_score": None, "total_clustered_records": int(len(geo_df))}

    effective_k = min(max(2, n_clusters), max(2, len(geo_df) // 5))
    coords = geo_df[["latitude", "longitude"]].astype(float).to_numpy()
    scaler = StandardScaler()
    coords_scaled = scaler.fit_transform(coords)

    kmeans = KMeans(n_clusters=effective_k, random_state=random_state, n_init=10)
    labels = kmeans.fit_predict(coords_scaled)
    geo_df["cluster_id"] = labels

    # Sample up to 2500 points for silhouette evaluation speed
    if len(coords_scaled) > 2500:
        rng = np.random.default_rng(random_state)
        idx = rng.choice(len(coords_scaled), size=2500, replace=False)
        sil = float(silhouette_score(coords_scaled[idx], labels[idx]))
    else:
        sil = float(silhouette_score(coords_scaled, labels))

    geo_df["is_fatal"] = (geo_df["severity"] == "Fatal").astype(int)
    geo_df["is_serious"] = (geo_df["severity"] == "Serious").astype(int)

    grouped = geo_df.groupby("cluster_id", as_index=False).agg(
        centroid_lat=("latitude", "mean"),
        centroid_lon=("longitude", "mean"),
        accident_count=("id", "count"),
        fatal_count=("is_fatal", "sum"),
        serious_count=("is_serious", "sum"),
        fatalities=("fatalities", "sum"),
        injuries=("injuries", "sum"),
        dominant_location=("location_name", lambda s: s.mode().iloc[0] if not s.mode().empty else "Unspecified"),
    )

    other_cnt = (
        grouped["accident_count"] - grouped["fatal_count"] - grouped["serious_count"]
    ).clip(lower=0)
    raw_weight = grouped["fatal_count"] * 5.0 + grouped["serious_count"] * 3.0 + other_cnt
    max_w = float(raw_weight.max()) if raw_weight.max() > 0 else 1.0
    grouped["risk_score"] = ((raw_weight / max_w) * 100.0).round(2)

    hotspots: List[HotspotCluster] = []
    for row in grouped.sort_values("risk_score", ascending=False).to_dict(orient="records"):
        score = float(row["risk_score"])
        level = "High Risk" if score >= 66.7 else ("Medium Risk" if score >= 33.3 else "Low Risk")
        hotspots.append(
            HotspotCluster(
                cluster_id=int(row["cluster_id"]),
                centroid_lat=round(float(row["centroid_lat"]), 6),
                centroid_lon=round(float(row["centroid_lon"]), 6),
                accident_count=int(row["accident_count"]),
                fatal_count=int(row["fatal_count"]),
                serious_count=int(row["serious_count"]),
                fatalities=int(row["fatalities"]),
                injuries=int(row["injuries"]),
                dominant_location=str(row["dominant_location"]),
                risk_score=score,
                risk_level=level,
            )
        )

    resp = HotspotsResponse(
        dataset_id=dataset_id,
        method="K-Means Spatial Clustering (Standardized Latitude/Longitude)",
        silhouette_score=round(sil, 4),
        total_clustered_records=int(len(geo_df)),
        hotspots=hotspots,
    )
    metrics_dict = {
        "n_clusters": effective_k,
        "silhouette_score": round(sil, 4),
        "inertia": round(float(kmeans.inertia_), 2),
        "total_clustered_records": int(len(geo_df)),
        "top_hotspot_location": hotspots[0].dominant_location if hotspots else None,
    }
    return resp, metrics_dict
