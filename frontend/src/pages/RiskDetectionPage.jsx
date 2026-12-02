import { useState } from "react";
import { AlertOctagon, CheckCircle, Flame, ShieldAlert } from "lucide-react";
import { AccidentMap } from "../components/AccidentMap";
import { DataTable } from "../components/DataTable";
import { FilterBar } from "../components/FilterBar";
import { KpiCard } from "../components/KpiCard";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber, riskBadgeClass } from "../utils/formatters";

export function RiskDetectionPage({ filters, options, autoNotice, updateFilter, resetFilters }) {
  const [nClusters, setNClusters] = useState(8);

  const ready = Boolean(filters.dataset_id);
  const { data: riskData, error: riskError } = useApi(
    () => api.getRiskAssessment(filters),
    [JSON.stringify(filters)],
    ready
  );

  const { data: hotspotData, error: hotspotError } = useApi(
    () => api.getHotspots({ ...filters, n_clusters: nClusters }),
    [JSON.stringify(filters), nClusters],
    ready
  );

  const zoneColumns = [
    { key: "location_name", label: "Zone / Region" },
    {
      key: "risk_level",
      label: "Tier",
      render: (r) => (
        <span className={`inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-semibold ${riskBadgeClass(r.risk_level)}`}>
          {r.risk_level}
        </span>
      ),
    },
    { key: "risk_score", label: "Score" },
    { key: "accident_count", label: "Crashes" },
    { key: "fatal_count", label: "Fatal" },
    { key: "serious_count", label: "Serious" },
    { key: "fatalities", label: "Fatalities" },
  ];

  const hotspotColumns = [
    {
      key: "cluster_id",
      label: "Cluster",
      render: (r) => `#${r.cluster_id + 1}`,
    },
    { key: "dominant_location", label: "Primary Area" },
    {
      key: "risk_level",
      label: "Risk Tier",
      render: (r) => (
        <span className={`inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-semibold ${riskBadgeClass(r.risk_level)}`}>
          {r.risk_level}
        </span>
      ),
    },
    { key: "risk_score", label: "Score" },
    { key: "accident_count", label: "Crashes" },
    { key: "fatal_count", label: "Fatal" },
    {
      key: "centroid_lat",
      label: "Centroid (Lat, Lon)",
      render: (r) => `${r.centroid_lat.toFixed(4)}, ${r.centroid_lon.toFixed(4)}`,
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Risk Zones &amp; Spatial Hotspots</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Severity-weighted zone classification and K-Means spatial hotspot clustering.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <label htmlFor="cluster-k" className="text-xs font-medium text-slate-600 dark:text-slate-300">
            Clusters (k):
          </label>
          <select
            id="cluster-k"
            value={nClusters}
            onChange={(e) => setNClusters(Number(e.target.value))}
            className="rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs"
          >
            {[4, 6, 8, 10, 12, 15].map((k) => (
              <option key={k} value={k}>
                {k} Hotspots
              </option>
            ))}
          </select>
        </div>
      </div>

      <FilterBar
        filters={filters}
        options={options}
        autoNotice={autoNotice}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {(riskError || hotspotError) && (
        <StatusBanner tone="error" title="Risk Query Error" message={riskError || hotspotError} />
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        <KpiCard
          title="High-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["High Risk"] ?? 0)}
          subtitle="Top severity-burden tier"
          icon={AlertOctagon}
          tone="rose"
        />
        <KpiCard
          title="Medium-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["Medium Risk"] ?? 0)}
          subtitle="Moderate burden tier"
          icon={ShieldAlert}
          tone="amber"
        />
        <KpiCard
          title="Low-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["Low Risk"] ?? 0)}
          subtitle="Below composite threshold"
          icon={CheckCircle}
          tone="emerald"
        />
        <KpiCard
          title="Silhouette Score"
          value={hotspotData?.silhouette_score ?? "—"}
          subtitle={`${formatNumber(hotspotData?.total_clustered_records)} coordinates clustered`}
          icon={Flame}
          tone="blue"
        />
      </div>

      {riskData && (
        <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 space-y-2">
          <h2 className="text-sm font-semibold">Scoring Formula &amp; Criteria</h2>
          <p className="text-xs text-slate-600 dark:text-slate-300">{riskData.methodology}</p>
          <p className="text-[11px] text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900 rounded px-2.5 py-1.5">
            {riskData.distinction_note}
          </p>
        </section>
      )}

      <div className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-3.5 space-y-3">
        <h2 className="text-sm font-semibold">Spatial K-Means Hotspot Clusters</h2>
        {hotspotData && hotspotData.total_clustered_records < 10 && (
          <StatusBanner
            tone="warning"
            message={`Spatial clustering requires at least 10 geocoded records (currently ${hotspotData.total_clustered_records}). Regional Risk Classification below remains active.`}
          />
        )}
        <AccidentMap
          hotspots={hotspotData?.hotspots || []}
          showMarkers={false}
          showHeatmap={false}
          showHotspots={true}
          heightClass="h-[400px]"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        <div className="space-y-2.5">
          <h2 className="text-sm font-semibold">Spatial Hotspot Clusters</h2>
          <DataTable
            caption="K-Means spatial hotspot clusters"
            columns={hotspotColumns}
            rows={hotspotData?.hotspots || []}
          />
        </div>
        <div className="space-y-2.5">
          <h2 className="text-sm font-semibold">Regional Risk Classification</h2>
          <DataTable
            caption="Regional risk zone classification"
            columns={zoneColumns}
            rows={riskData?.zones || []}
          />
        </div>
      </div>
    </div>
  );
}
