import { useState } from "react";
import { AccidentMap } from "../components/AccidentMap";
import { DataTable } from "../components/DataTable";
import { FilterBar } from "../components/FilterBar";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber, riskBadgeClass } from "../utils/formatters";

export function LocationAnalysisPage({ filters, datasets, options, autoNotice, updateFilter, resetFilters }) {
  const [showMarkers, setShowMarkers] = useState(true);
  const [showHeatmap, setShowHeatmap] = useState(true);

  const { data, loading, error } = useApi(
    () => api.getLocationAnalysis(filters),
    [JSON.stringify(filters)],
    Boolean(filters.dataset_id)
  );

  const gpsDatasets = datasets.filter(
    (d) => d.row_count_cleaned - d.missing_coords_count > 0
  );

  const columns = [
    { key: "location_name", label: "Location / Region" },
    { key: "accident_count", label: "Crashes" },
    { key: "fatal_count", label: "Fatal" },
    { key: "serious_count", label: "Serious" },
    { key: "fatalities", label: "Fatalities" },
    { key: "injuries", label: "Injuries" },
    { key: "risk_score", label: "Risk Score (0–100)" },
    {
      key: "risk_level",
      label: "Tier",
      render: (r) => (
        <span className={`inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-semibold ${riskBadgeClass(r.risk_level)}`}>
          {r.risk_level}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Geospatial Map &amp; Density</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            OpenStreetMap crash locations and severity-weighted heatmap from recorded WGS84 coordinates.
          </p>
        </div>

        <div className="flex items-center gap-4 text-xs font-medium">
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={showMarkers}
              onChange={(e) => setShowMarkers(e.target.checked)}
              className="rounded border-slate-300"
            />
            <span>Markers</span>
          </label>
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={showHeatmap}
              onChange={(e) => setShowHeatmap(e.target.checked)}
              className="rounded border-slate-300"
            />
            <span>Heatmap</span>
          </label>
        </div>
      </div>

      <FilterBar
        filters={filters}
        options={options}
        autoNotice={autoNotice}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {error && <StatusBanner tone="error" title="Map Error" message={error} />}

      {data && (
        <div className="space-y-2">
          <StatusBanner
            tone={data.total_mapped_records === 0 ? "warning" : "info"}
            message={
              data.total_mapped_records === 0
                ? `0 records have WGS84 GPS coordinates in this view (${formatNumber(data.excluded_missing_coordinates)} unmapped — highway chainage or zone codes only). Coordinates are never synthesized.`
                : `Plotting ${formatNumber(data.total_mapped_records)} geocoded crashes (top ${formatNumber(data.markers?.length)} markers shown; ${formatNumber(data.excluded_missing_coordinates)} missing coordinates excluded).`
            }
          />
          {data.total_mapped_records === 0 && gpsDatasets.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="text-slate-500 dark:text-slate-400">Switch to a geocoded country:</span>
              {gpsDatasets.map((d) => (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => updateFilter("dataset_id", String(d.id))}
                  className="rounded border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#121824] px-2.5 py-1 font-medium hover:border-blue-600"
                >
                  {d.name.split("—")[0].trim()}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-3.5">
        {loading && !data ? (
          <div className="h-[500px] flex items-center justify-center text-xs text-slate-500">
            Loading coordinates...
          </div>
        ) : (
          <AccidentMap
            markers={data?.markers || []}
            heatmapPoints={data?.heatmap_points || []}
            bounds={data?.bounds}
            showMarkers={showMarkers}
            showHeatmap={showHeatmap}
            showHotspots={false}
            heightClass="h-[500px]"
          />
        )}
        <div className="mt-2.5 flex flex-wrap items-center gap-4 text-[11px] text-slate-500 dark:text-slate-400">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-rose-700" /> Fatal
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-amber-600" /> Serious
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-sky-600" /> Slight / Minor
          </span>
          <span>Click any marker for incident attributes.</span>
        </div>
      </div>

      <div className="space-y-2.5">
        <h2 className="text-sm font-semibold">High-Frequency Regions</h2>
        <DataTable
          caption="Top accident-prone locations"
          columns={columns}
          rows={data?.top_locations || []}
        />
      </div>
    </div>
  );
}
