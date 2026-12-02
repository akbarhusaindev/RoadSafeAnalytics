import { useState } from "react";
import { AccidentMap } from "../components/AccidentMap";
import { DataTable } from "../components/DataTable";
import { FilterBar } from "../components/FilterBar";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber, riskBadgeClass } from "../utils/formatters";

export function LocationAnalysisPage({ filters, datasets, options, updateFilter, resetFilters }) {
  const [showMarkers, setShowMarkers] = useState(true);
  const [showHeatmap, setShowHeatmap] = useState(true);

  const { data, loading, error } = useApi(
    () => api.getLocationAnalysis(filters),
    [JSON.stringify(filters)],
    Boolean(filters.dataset_id)
  );

  const columns = [
    { key: "location_name", label: "Location / Region" },
    { key: "accident_count", label: "Accidents" },
    { key: "fatal_count", label: "Fatal" },
    { key: "serious_count", label: "Serious" },
    { key: "fatalities", label: "Fatalities" },
    { key: "injuries", label: "Injuries" },
    { key: "risk_score", label: "Risk Score (0–100)" },
    {
      key: "risk_level",
      label: "Classification",
      render: (r) => (
        <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${riskBadgeClass(r.risk_level)}`}>
          {r.risk_level}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Geographical Accident &amp; Heatmap Analysis</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Interactive OpenStreetMap crash markers and severity-weighted density heatmap using authentic coordinates.
          </p>
        </div>

        <div className="flex items-center gap-4 text-sm">
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={showMarkers}
              onChange={(e) => setShowMarkers(e.target.checked)}
              className="rounded border-slate-300"
            />
            <span>Accident Markers</span>
          </label>
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={showHeatmap}
              onChange={(e) => setShowHeatmap(e.target.checked)}
              className="rounded border-slate-300"
            />
            <span>Density Heatmap</span>
          </label>
        </div>
      </div>

      <FilterBar
        filters={filters}
        datasets={datasets}
        options={options}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {error && <StatusBanner tone="error" title="Map Error" message={error} />}

      {data && (
        <StatusBanner
          tone={data.total_mapped_records === 0 ? "warning" : "info"}
          message={
            data.total_mapped_records === 0
              ? `This dataset contains ${formatNumber(data.excluded_missing_coordinates)} records without WGS84 latitude/longitude coordinates (e.g., highway chainage or municipal zone codes). Coordinates are never fabricated; switch to United Kingdom, Australia, or France in the top selector to view interactive GPS maps.`
              : `Mapped ${formatNumber(data.total_mapped_records)} records with valid WGS84 coordinates (showing up to ${formatNumber(data.markers?.length)} prioritized markers). ${formatNumber(data.excluded_missing_coordinates)} records without valid coordinates were excluded rather than fabricated.`
          }
        />
      )}

      <div className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        {loading && !data ? (
          <div className="h-[500px] flex items-center justify-center text-sm text-slate-500">
            Loading spatial coordinates...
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
        <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500 dark:text-slate-400">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-rose-600" /> Fatal
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-amber-600" /> Serious
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-sky-600" /> Slight / Minor
          </span>
          <span>Click any marker to inspect incident date, weather, road condition, and casualties.</span>
        </div>
      </div>

      <div className="space-y-3">
        <h2 className="text-lg font-semibold">Accident-Prone Regions &amp; Locations</h2>
        <DataTable
          caption="Top accident-prone locations"
          columns={columns}
          rows={data?.top_locations || []}
        />
      </div>
    </div>
  );
}
