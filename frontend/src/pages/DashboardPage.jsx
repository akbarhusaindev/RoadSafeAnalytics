import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Activity, AlertTriangle, CalendarRange, HeartPulse, ShieldAlert } from "lucide-react";
import { ChartCard } from "../components/ChartCard";
import { FilterBar } from "../components/FilterBar";
import { KpiCard } from "../components/KpiCard";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatDecimal, formatNumber } from "../utils/formatters";

const SEVERITY_COLORS = {
  Fatal: "#e11d48",
  Serious: "#f59e0b",
  Slight: "#0284c7",
  "Property Damage Only": "#64748b",
  Unknown: "#94a3b8",
};

export function DashboardPage({ filters, datasets, options, updateFilter, resetFilters }) {
  const { data, loading, error } = useApi(
    () => api.getDashboardSummary(filters),
    [JSON.stringify(filters)],
    Boolean(filters.dataset_id)
  );

  const kpis = data?.kpis;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Executive Safety Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Real-time statistical overview computed dynamically from PostgreSQL accident records.
          </p>
        </div>
        {data?.source_description && (
          <span className="inline-flex items-center rounded-full border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-1 text-xs font-medium text-slate-600 dark:text-slate-300">
            Source: {data.source_description}
          </span>
        )}
      </div>

      <FilterBar
        filters={filters}
        datasets={datasets}
        options={options}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {error && <StatusBanner tone="error" title="Dashboard Error" message={error} />}

      {/* 5 KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <KpiCard
          title="Total Accidents"
          value={loading ? "..." : formatNumber(kpis?.total_accidents)}
          subtitle={`${formatNumber(kpis?.records_with_coordinates)} with valid GPS`}
          icon={Activity}
          tone="blue"
        />
        <KpiCard
          title="Total Fatalities"
          value={loading ? "..." : formatNumber(kpis?.total_fatalities)}
          subtitle="Confirmed fatal casualties"
          icon={AlertTriangle}
          tone="rose"
        />
        <KpiCard
          title="Total Injuries"
          value={loading ? "..." : formatNumber(kpis?.total_injuries)}
          subtitle="Non-fatal injured casualties"
          icon={HeartPulse}
          tone="amber"
        />
        <KpiCard
          title="Avg Accidents / Day"
          value={loading ? "..." : formatDecimal(kpis?.avg_accidents_per_day, 2)}
          subtitle={`Across ${formatNumber(kpis?.date_span_days)} calendar days`}
          icon={CalendarRange}
          tone="emerald"
        />
        <KpiCard
          title="High-Risk Locations"
          value={loading ? "..." : formatNumber(kpis?.high_risk_locations)}
          subtitle="Zones exceeding risk threshold"
          icon={ShieldAlert}
          tone="rose"
        />
      </div>

      {/* 6 Required Dashboard Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Monthly Accident Trends"
          subtitle="Chronological crash & casualty volume by month"
          exportFilename="monthly-accident-trends.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <AreaChart data={data?.monthly_trends || []}>
              <defs>
                <linearGradient id="trendGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2563eb" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#2563eb" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Area
                type="monotone"
                dataKey="count"
                name="Accidents"
                stroke="#2563eb"
                fill="url(#trendGrad)"
                strokeWidth={2}
              />
              <Area
                type="monotone"
                dataKey="fatalities"
                name="Fatalities"
                stroke="#e11d48"
                fill="transparent"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Accidents by Day of Week"
          subtitle="Weekly distribution from Monday to Sunday"
          exportFilename="accidents-by-day-of-week.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <BarChart data={data?.day_of_week || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} tickFormatter={(v) => v.slice(0, 3)} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" name="Accidents" fill="#0284c7" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Accidents by Hour of Day"
          subtitle="24-hour collision distribution (00:00 – 23:00)"
          exportFilename="accidents-by-hour.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <AreaChart data={data?.hourly_distribution || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 10 }} interval={2} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Area
                type="monotone"
                dataKey="count"
                name="Accidents"
                stroke="#7c3aed"
                fill="#7c3aed"
                fillOpacity={0.18}
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Accident Severity Distribution"
          subtitle="Proportional breakdown across dataset severity classes"
          exportFilename="severity-distribution.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <PieChart>
              <Pie
                data={data?.severity_distribution || []}
                dataKey="count"
                nameKey="label"
                cx="50%"
                cy="50%"
                innerRadius={62}
                outerRadius={96}
                paddingAngle={3}
              >
                {(data?.severity_distribution || []).map((entry) => (
                  <Cell
                    key={entry.label}
                    fill={SEVERITY_COLORS[entry.label] || "#3b82f6"}
                  />
                ))}
              </Pie>
              <Tooltip formatter={(val, name) => [`${formatNumber(val)} crashes`, name]} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Weather-Related Accident Statistics"
          subtitle="Top reported atmospheric conditions at crash sites"
          exportFilename="weather-statistics.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <BarChart
              data={(data?.weather_stats || []).slice(0, 7)}
              layout="vertical"
              margin={{ left: 20 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis type="number" tick={{ fontSize: 11 }} />
              <YAxis dataKey="label" type="category" width={135} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" name="Accidents" fill="#0d9488" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Road-Condition Accident Statistics"
          subtitle="Collision counts across road surface conditions"
          exportFilename="road-condition-statistics.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <BarChart data={(data?.road_condition_stats || []).slice(0, 7)}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" name="Accidents" fill="#d97706" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  );
}
