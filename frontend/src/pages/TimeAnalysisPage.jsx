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
import { Calendar, Clock, MoonStar, Sun } from "lucide-react";
import { ChartCard } from "../components/ChartCard";
import { FilterBar } from "../components/FilterBar";
import { KpiCard } from "../components/KpiCard";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";

const PIE_COLORS = ["#2563eb", "#0d9488", "#f59e0b", "#64748b"];

export function TimeAnalysisPage({ filters, datasets, options, updateFilter, resetFilters }) {
  const { data, loading, error } = useApi(
    () => api.getTimeAnalysis(filters),
    [JSON.stringify(filters)],
    Boolean(filters.dataset_id)
  );

  const dayItem = data?.daytime_vs_nighttime?.find((x) => x.label === "Daytime");
  const nightItem = data?.daytime_vs_nighttime?.find((x) => x.label === "Nighttime");

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Time-Based Accident Analysis</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Hourly, daily, monthly, seasonal, weekday/weekend, and daytime/nighttime collision patterns.
        </p>
      </div>

      <FilterBar
        filters={filters}
        datasets={datasets}
        options={options}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {error && <StatusBanner tone="error" title="Time Analysis Error" message={error} />}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="Peak Hours"
          value={loading ? "..." : data?.peak_hours?.slice(0, 2).join(", ") || "—"}
          subtitle="Highest hourly accident frequency"
          icon={Clock}
          tone="blue"
        />
        <KpiCard
          title="Peak Days"
          value={loading ? "..." : data?.peak_days?.join(", ") || "—"}
          subtitle="Highest weekly volume days"
          icon={Calendar}
          tone="amber"
        />
        <KpiCard
          title="Peak Months"
          value={loading ? "..." : data?.peak_months?.join(", ") || "—"}
          subtitle="Months with elevated frequency"
          icon={Sun}
          tone="emerald"
        />
        <KpiCard
          title="Day vs Night Split"
          value={
            loading
              ? "..."
              : `${dayItem?.percentage ?? 0}% / ${nightItem?.percentage ?? 0}%`
          }
          subtitle={
            data?.daytime_vs_nighttime?.map((x) => `${x.label}: ${x.count}`).join(" · ") || "—"
          }
          icon={MoonStar}
          tone="slate"
        />
      </div>

      {data?.insights?.length > 0 && (
        <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <h2 className="text-base font-semibold">Identified Temporal Patterns</h2>
          <ul className="mt-2 space-y-1.5 text-sm text-slate-600 dark:text-slate-300 list-disc pl-5">
            {data.insights.map((ins, i) => (
              <li key={i}>{ins}</li>
            ))}
          </ul>
        </section>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Hourly Frequency Profile"
          subtitle="24-hour collision & injury profile"
          exportFilename="time-hourly.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <AreaChart data={data?.by_hour || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 10 }} interval={2} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Area type="monotone" dataKey="count" name="Accidents" stroke="#2563eb" fill="#2563eb" fillOpacity={0.2} />
              <Area type="monotone" dataKey="injuries" name="Injuries" stroke="#f59e0b" fill="transparent" />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Monthly & Seasonal Volume"
          subtitle="Calendar month distribution (Jan – Dec)"
          exportFilename="time-monthly.png"
        >
          <ResponsiveContainer width="100%" height={270}>
            <BarChart data={data?.by_month || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" name="Accidents" fill="#0d9488" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Seasonal Patterns"
          subtitle="Winter, Spring, Summer, and Autumn comparisons"
          exportFilename="time-seasonal.png"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={data?.by_season || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Bar dataKey="count" name="Accidents" fill="#7c3aed" radius={[6, 6, 0, 0]} />
              <Bar dataKey="fatalities" name="Fatalities" fill="#e11d48" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Weekday vs Weekend & Day vs Night"
          subtitle="Comparison of commuter vs off-peak windows"
          exportFilename="time-weekday-daytime.png"
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.weekday_vs_weekend || []}
                  dataKey="count"
                  nameKey="label"
                  cx="50%"
                  cy="48%"
                  innerRadius={42}
                  outerRadius={72}
                >
                  {(data?.weekday_vs_weekend || []).map((entry, idx) => (
                    <Cell key={entry.label} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.daytime_vs_nighttime || []}
                  dataKey="count"
                  nameKey="label"
                  cx="50%"
                  cy="48%"
                  innerRadius={42}
                  outerRadius={72}
                >
                  {(data?.daytime_vs_nighttime || []).map((entry, idx) => (
                    <Cell key={entry.label} fill={PIE_COLORS[(idx + 2) % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>
    </div>
  );
}
