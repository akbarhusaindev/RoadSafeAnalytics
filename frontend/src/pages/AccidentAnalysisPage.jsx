import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ChartCard } from "../components/ChartCard";
import { DataTable } from "../components/DataTable";
import { FilterBar } from "../components/FilterBar";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatNumber, severityBadgeClass } from "../utils/formatters";

const SEV_STACK_COLORS = {
  Fatal: "#e11d48",
  Serious: "#f59e0b",
  Slight: "#0284c7",
  "Property Damage Only": "#64748b",
  Unknown: "#94a3b8",
};

export function AccidentAnalysisPage({ filters, datasets, options, updateFilter, resetFilters }) {
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState("accident_date");
  const [sortDir, setSortDir] = useState("desc");

  useEffect(() => {
    setPage(1);
  }, [JSON.stringify(filters)]); // eslint-disable-line react-hooks/exhaustive-deps

  const ready = Boolean(filters.dataset_id);
  const { data: sevData, error: sevError } = useApi(
    () => api.getSeverityAnalysis(filters),
    [JSON.stringify(filters)],
    ready
  );
  const { data: weatherData } = useApi(
    () => api.getWeatherAnalysis(filters),
    [JSON.stringify(filters)],
    ready
  );
  const { data: tableData, error: tableError } = useApi(
    () => api.getAccidents({ ...filters, page, page_size: 15, sort_by: sortBy, sort_dir: sortDir }),
    [JSON.stringify(filters), page, sortBy, sortDir],
    ready
  );

  const handleSort = (colKey) => {
    if (sortBy === colKey) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(colKey);
      setSortDir("desc");
    }
    setPage(1);
  };

  const severityKeys = Array.from(
    new Set([
      ...(sevData?.by_location || []).flatMap((item) => Object.keys(item.counts || {})),
      ...(sevData?.by_hour_group || []).flatMap((item) => Object.keys(item.counts || {})),
    ])
  );

  const locationChartData = (sevData?.by_location || []).map((item) => ({
    category: item.category,
    ...item.counts,
  }));

  const timeChartData = (sevData?.by_hour_group || []).map((item) => ({
    category: item.category,
    ...item.counts,
  }));

  const columns = [
    { key: "accident_date", label: "Date", sortable: true },
    {
      key: "hour",
      label: "Hour",
      sortable: true,
      render: (r) => (r.hour !== null && r.hour !== undefined ? `${String(r.hour).padStart(2, "0")}:00` : "—"),
    },
    { key: "location_name", label: "Location", sortable: true },
    {
      key: "severity",
      label: "Severity",
      sortable: true,
      render: (r) => (
        <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${severityBadgeClass(r.severity)}`}>
          {r.severity || "Unknown"}
        </span>
      ),
    },
    { key: "fatalities", label: "Fatalities", sortable: true },
    { key: "injuries", label: "Injuries", sortable: true },
    { key: "weather_condition", label: "Weather" },
    { key: "road_surface_condition", label: "Road Surface" },
    { key: "speed_limit", label: "Speed Limit", sortable: true },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Accident Severity &amp; Environmental Analysis</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Severity cross-tabulations by location and time alongside weather and road-surface correlations.
        </p>
      </div>

      <FilterBar
        filters={filters}
        datasets={datasets}
        options={options}
        onChange={(k, v) => {
          setPage(1);
          updateFilter(k, v);
        }}
        onReset={() => {
          setPage(1);
          resetFilters();
        }}
      />

      {(sevError || tableError) && (
        <StatusBanner tone="error" title="Analysis Error" message={sevError || tableError} />
      )}

      {weatherData?.correlation_disclaimer && (
        <StatusBanner
          tone="warning"
          title="Statistical Interpretation Guardrail"
          message={weatherData.correlation_disclaimer}
        />
      )}

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Severity Comparison by Location (Top 10)"
          subtitle="Stacked breakdown of Fatal, Serious, and Slight crashes"
          exportFilename="severity-by-location.png"
        >
          <ResponsiveContainer width="100%" height={290}>
            <BarChart data={locationChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="category" tick={{ fontSize: 10 }} angle={-18} textAnchor="end" height={60} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              {severityKeys.map((sk) => (
                <Bar key={sk} dataKey={sk} stackId="a" fill={SEV_STACK_COLORS[sk] || "#3b82f6"} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Monthly Fatality Trends"
          subtitle="Confirmed fatalities by month across filtered scope"
          exportFilename="fatality-trends.png"
        >
          <ResponsiveContainer width="100%" height={290}>
            <LineChart data={sevData?.fatality_trends || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="fatalities"
                name="Fatalities"
                stroke="#e11d48"
                strokeWidth={2.5}
                dot={{ r: 3 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Severity by Time-of-Day Window"
          subtitle="Comparing rush hours, midday, and late-night severity"
          exportFilename="severity-by-time.png"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={timeChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="category" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              {severityKeys.map((sk) => (
                <Bar key={sk} dataKey={sk} stackId="a" fill={SEV_STACK_COLORS[sk] || "#3b82f6"} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Weather & Road Fatal/Serious Rate (%)"
          subtitle="Proportion of severe crashes per environmental condition"
          exportFilename="weather-severity-rate.png"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={(weatherData?.by_weather || []).slice(0, 7)}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="condition" tick={{ fontSize: 10 }} angle={-15} textAnchor="end" height={55} />
              <YAxis tick={{ fontSize: 11 }} unit="%" />
              <Tooltip formatter={(v) => [`${v}%`, "Fatal/Serious Rate"]} />
              <Bar dataKey="fatal_or_serious_rate_pct" name="Fatal/Serious %" fill="#7c3aed" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* Environmental Findings */}
      {weatherData?.patterns?.length > 0 && (
        <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <h2 className="text-base font-semibold">Observed Environmental Patterns</h2>
          <ul className="mt-3 space-y-1.5 text-sm text-slate-600 dark:text-slate-300 list-disc pl-5">
            {weatherData.patterns.map((p, idx) => (
              <li key={idx}>{p}</li>
            ))}
          </ul>
          <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
            Total casualties in current scope: <strong>{formatNumber(sevData?.injury_totals?.casualties)}</strong>{" "}
            ({formatNumber(sevData?.injury_totals?.fatalities)} fatalities,{" "}
            {formatNumber(sevData?.injury_totals?.injuries)} injuries).
          </p>
        </section>
      )}

      {/* Paginated Accident Records Table */}
      <div className="space-y-3">
        <h2 className="text-lg font-semibold">Filtered Accident Records</h2>
        <DataTable
          caption="Filtered accident records table"
          columns={columns}
          rows={tableData?.items || []}
          sortBy={sortBy}
          sortDir={sortDir}
          onSort={handleSort}
          page={tableData?.page || 1}
          totalPages={tableData?.total_pages || 1}
          totalItems={tableData?.total || 0}
          onPageChange={setPage}
        />
      </div>
    </div>
  );
}
