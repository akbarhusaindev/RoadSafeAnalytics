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

export function RiskDetectionPage({ filters, datasets, options, updateFilter, resetFilters }) {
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
      label: "Risk Tier",
      render: (r) => (
        <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${riskBadgeClass(r.risk_level)}`}>
          {r.risk_level}
        </span>
      ),
    },
    { key: "risk_score", label: "Composite Score" },
    { key: "accident_count", label: "Accidents" },
    { key: "fatal_count", label: "Fatal Crashes" },
    { key: "serious_count", label: "Serious Crashes" },
    { key: "fatalities", label: "Fatalities" },
  ];

  const hotspotColumns = [
    {
      key: "cluster_id",
      label: "Cluster",
      render: (r) => `Cluster #${r.cluster_id + 1}`,
    },
    { key: "dominant_location", label: "Dominant Area" },
    {
      key: "risk_level",
      label: "Cluster Risk",
      render: (r) => (
        <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${riskBadgeClass(r.risk_level)}`}>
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
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">High-Risk Zone &amp; Hotspot Detection</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Severity-weighted zone risk classification combined with K-Means spatial hotspot clustering.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <label htmlFor="cluster-k" className="text-xs font-medium text-slate-600 dark:text-slate-300">
            K-Means Clusters:
          </label>
          <select
            id="cluster-k"
            value={nClusters}
            onChange={(e) => setNClusters(Number(e.target.value))}
            className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 px-2.5 py-1.5 text-sm"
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
        datasets={datasets}
        options={options}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {(riskError || hotspotError) && (
        <StatusBanner tone="error" title="Risk Detection Error" message={riskError || hotspotError} />
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="High-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["High Risk"] ?? 0)}
          subtitle="Immediate engineering audit priority"
          icon={AlertOctagon}
          tone="rose"
        />
        <KpiCard
          title="Medium-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["Medium Risk"] ?? 0)}
          subtitle="Targeted enforcement / monitoring"
          icon={ShieldAlert}
          tone="amber"
        />
        <KpiCard
          title="Low-Risk Zones"
          value={formatNumber(riskData?.summary_counts?.["Low Risk"] ?? 0)}
          subtitle="Below composite severity threshold"
          icon={CheckCircle}
          tone="emerald"
        />
        <KpiCard
          title="Clustering Silhouette"
          value={hotspotData?.silhouette_score ?? "—"}
          subtitle={`${formatNumber(hotspotData?.total_clustered_records)} coordinates clustered`}
          icon={Flame}
          tone="blue"
        />
      </div>

      {riskData && (
        <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-2">
          <h2 className="text-base font-semibold">Risk Classification Criteria &amp; Methodology</h2>
          <p className="text-sm text-slate-600 dark:text-slate-300">{riskData.methodology}</p>
          <p className="text-xs font-medium text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900 rounded-lg px-3 py-2">
            {riskData.distinction_note}
          </p>
        </section>
      )}

      <div className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm space-y-3">
        <h2 className="text-base font-semibold">Spatial K-Means Hotspot Clusters</h2>
        {hotspotData && hotspotData.total_clustered_records < 10 && (
          <StatusBanner
            tone="warning"
            message={`Spatial clustering requires at least 10 records with valid GPS coordinates (currently ${hotspotData.total_clustered_records}). Regional Risk Classification below remains active using location labels.`}
          />
        )}
        <AccidentMap
          hotspots={hotspotData?.hotspots || []}
          showMarkers={false}
          showHeatmap={false}
          showHotspots={true}
          heightClass="h-[420px]"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="space-y-3">
          <h2 className="text-lg font-semibold">Spatial Hotspot Clusters</h2>
          <DataTable
            caption="K-Means spatial hotspot clusters"
            columns={hotspotColumns}
            rows={hotspotData?.hotspots || []}
          />
        </div>
        <div className="space-y-3">
          <h2 className="text-lg font-semibold">Regional Risk Classification</h2>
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
