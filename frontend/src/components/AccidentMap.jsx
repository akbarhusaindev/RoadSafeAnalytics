import { useEffect, useRef } from "react";
import L from "../utils/leafletSetup";
import "leaflet.heat";

function getMarkerColor(severity) {
  const s = String(severity || "").toLowerCase();
  if (s.includes("fatal")) return "#be123c";
  if (s.includes("serious")) return "#d97706";
  if (s.includes("slight") || s.includes("minor")) return "#0284c7";
  return "#64748b";
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

export function AccidentMap({
  markers = [],
  heatmapPoints = [],
  hotspots = [],
  bounds = null,
  showMarkers = true,
  showHeatmap = true,
  showHotspots = true,
  heightClass = "h-[480px]",
}) {
  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const layersRef = useRef({
    markersLayer: null,
    heatLayer: null,
    hotspotLayer: null,
  });

  useEffect(() => {
    const container = mapContainerRef.current;
    if (!container || mapInstanceRef.current) return;

    const map = L.map(container, {
      center: [25.0, 10.0],
      zoom: 2,
      preferCanvas: true,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      maxZoom: 18,
    }).addTo(map);

    layersRef.current.markersLayer = L.layerGroup().addTo(map);
    layersRef.current.hotspotLayer = L.layerGroup().addTo(map);
    mapInstanceRef.current = map;

    const ro = new ResizeObserver(() => {
      map.invalidateSize({ animate: false });
    });
    ro.observe(container);

    return () => {
      ro.disconnect();
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    const frame = requestAnimationFrame(() => {
      map.invalidateSize({ animate: false });

      const { markersLayer, hotspotLayer, heatLayer } = layersRef.current;
      if (markersLayer) markersLayer.clearLayers();
      if (hotspotLayer) hotspotLayer.clearLayers();
      if (heatLayer && map.hasLayer(heatLayer)) {
        map.removeLayer(heatLayer);
        layersRef.current.heatLayer = null;
      }

      if (bounds && bounds.min_lat !== undefined && bounds.max_lat !== undefined) {
        const latSpan = Math.abs(bounds.max_lat - bounds.min_lat);
        const lonSpan = Math.abs(bounds.max_lon - bounds.min_lon);
        if (latSpan < 1e-4 && lonSpan < 1e-4) {
          map.setView([bounds.center_lat, bounds.center_lon], 14, { animate: false });
        } else {
          try {
            map.fitBounds(
              [
                [bounds.min_lat, bounds.min_lon],
                [bounds.max_lat, bounds.max_lon],
              ],
              { padding: [24, 24], maxZoom: 13, animate: false }
            );
          } catch {
            // ignore invalid bounds
          }
        }
      } else if (hotspots.length > 0) {
        const latLngs = hotspots.map((h) => [h.centroid_lat, h.centroid_lon]);
        if (latLngs.length === 1) {
          map.setView(latLngs[0], 11, { animate: false });
        } else {
          map.fitBounds(latLngs, { padding: [30, 30], maxZoom: 11, animate: false });
        }
      }

      const size = map.getSize();
      if (
        showHeatmap &&
        heatmapPoints.length > 0 &&
        size.x > 0 &&
        size.y > 0 &&
        typeof L.heatLayer === "function"
      ) {
        try {
          const heatData = heatmapPoints.map((p) => [p.latitude, p.longitude, p.intensity || 0.5]);
          const layer = L.heatLayer(heatData, {
            radius: 18,
            blur: 22,
            maxZoom: 14,
            gradient: { 0.2: "#38bdf8", 0.5: "#facc15", 0.8: "#f97316", 1.0: "#be123c" },
          }).addTo(map);
          layersRef.current.heatLayer = layer;
        } catch {
          // ignore transient canvas size edge cases
        }
      }

      if (showMarkers && markersLayer && markers.length > 0) {
        markers.forEach((pt) => {
          const color = getMarkerColor(pt.severity);
          const circle = L.circleMarker([pt.latitude, pt.longitude], {
            radius: pt.severity === "Fatal" ? 6 : pt.severity === "Serious" ? 4.5 : 3.5,
            fillColor: color,
            color: "#ffffff",
            weight: 1,
            opacity: 0.9,
            fillOpacity: 0.82,
          });

          circle.bindPopup(
            `<div style="min-width:200px;font-size:12px;line-height:1.45;">
              <div style="font-weight:700;margin-bottom:4px;color:${color};">${escapeHtml(pt.severity || "Unknown")} Collision</div>
              <div><strong>Location:</strong> ${escapeHtml(pt.location_name || "Unspecified")}</div>
              <div><strong>Date:</strong> ${escapeHtml(pt.accident_date || "—")} ${pt.hour !== null && pt.hour !== undefined ? `(${String(pt.hour).padStart(2, "0")}:00)` : ""}</div>
              <div><strong>Weather:</strong> ${escapeHtml(pt.weather_condition || "Unknown")}</div>
              <div><strong>Road:</strong> ${escapeHtml(pt.road_surface_condition || "Unknown")}</div>
              <div><strong>Casualties:</strong> ${pt.casualties ?? 0} (Fatalities: ${pt.fatalities ?? 0}, Injuries: ${pt.injuries ?? 0})</div>
              <div><strong>Coords:</strong> ${pt.latitude.toFixed(4)}, ${pt.longitude.toFixed(4)}</div>
            </div>`
          );
          circle.addTo(markersLayer);
        });
      }

      if (showHotspots && hotspotLayer && hotspots.length > 0) {
        hotspots.forEach((hs) => {
          const stroke =
            hs.risk_level === "High Risk"
              ? "#be123c"
              : hs.risk_level === "Medium Risk"
              ? "#d97706"
              : "#059669";
          const ring = L.circleMarker([hs.centroid_lat, hs.centroid_lon], {
            radius: Math.min(26, Math.max(10, Math.sqrt(hs.accident_count) * 0.8)),
            color: stroke,
            fillColor: stroke,
            weight: 2.5,
            fillOpacity: 0.18,
          });
          ring.bindPopup(
            `<div style="min-width:200px;font-size:12px;line-height:1.45;">
              <div style="font-weight:700;margin-bottom:4px;color:${stroke};">Cluster #${hs.cluster_id + 1} · ${escapeHtml(hs.risk_level)}</div>
              <div><strong>Dominant Area:</strong> ${escapeHtml(hs.dominant_location)}</div>
              <div><strong>Risk Score:</strong> ${hs.risk_score} / 100</div>
              <div><strong>Accidents:</strong> ${hs.accident_count.toLocaleString()}</div>
              <div><strong>Fatal / Serious:</strong> ${hs.fatal_count} / ${hs.serious_count}</div>
            </div>`
          );
          ring.addTo(hotspotLayer);
        });
      }
    });

    return () => cancelAnimationFrame(frame);
  }, [markers, heatmapPoints, hotspots, bounds, showMarkers, showHeatmap, showHotspots]);

  const hasAnyGeo = markers.length > 0 || heatmapPoints.length > 0 || hotspots.length > 0;

  return (
    <div className={`relative w-full ${heightClass} rounded-lg border border-slate-200 dark:border-slate-800 overflow-hidden bg-slate-100 dark:bg-slate-950`}>
      <div
        ref={mapContainerRef}
        className="w-full h-full"
        aria-label="Interactive OpenStreetMap accident map"
      />
      {!hasAnyGeo && (
        <div className="pointer-events-none absolute inset-0 z-10 flex items-center justify-center bg-slate-950/35 backdrop-blur-[1px] p-4">
          <div className="rounded-lg bg-white/95 dark:bg-slate-900/95 border border-slate-200 dark:border-slate-700 px-4 py-3 text-center text-xs shadow max-w-sm">
            <p className="font-semibold text-slate-900 dark:text-slate-100">No Plottable GPS Coordinates</p>
            <p className="mt-1 text-slate-600 dark:text-slate-300">
              Active filters matched 0 geocoded records or this dataset reports location codes without WGS84 coordinates.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
