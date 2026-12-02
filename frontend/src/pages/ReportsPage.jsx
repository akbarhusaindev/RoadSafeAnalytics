import { FileCode2, FileJson, FileSpreadsheet, Printer } from "lucide-react";
import { FilterBar } from "../components/FilterBar";
import { StatusBanner } from "../components/StatusBanner";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { formatDecimal, formatNumber } from "../utils/formatters";

export function ReportsPage({ filters, options, autoNotice, updateFilter, resetFilters }) {
  const ready = Boolean(filters.dataset_id);
  const { data: dashData, error } = useApi(
    () => api.getDashboardSummary(filters),
    [JSON.stringify(filters)],
    ready
  );

  const { data: timeData } = useApi(
    () => api.getTimeAnalysis(filters),
    [JSON.stringify(filters)],
    ready
  );

  const { data: riskData } = useApi(
    () => api.getRiskAssessment(filters),
    [JSON.stringify(filters)],
    ready
  );

  const csvUrl = api.exportReportUrl(filters, "csv");
  const jsonUrl = api.exportReportUrl(filters, "json");
  const mdUrl = api.exportReportUrl(filters, "md");

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4 no-print">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Reports &amp; Data Export</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Download filtered CSV records, JSON/Markdown analytical summaries, or print a PDF briefing.
          </p>
        </div>

        <button
          type="button"
          onClick={() => window.print()}
          className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#121824] px-3 py-1.5 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800"
        >
          <Printer className="h-3.5 w-3.5" aria-hidden="true" />
          <span>Print / Save PDF</span>
        </button>
      </div>

      <FilterBar
        filters={filters}
        options={options}
        autoNotice={autoNotice}
        onChange={updateFilter}
        onReset={resetFilters}
      />

      {error && <StatusBanner tone="error" title="Report Error" message={error} />}

      <div className="no-print grid grid-cols-1 md:grid-cols-3 gap-3.5">
        <a
          href={csvUrl}
          download
          className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 hover:border-blue-600 transition-colors flex items-start gap-3"
        >
          <div className="rounded bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300 p-2">
            <FileSpreadsheet className="h-4 w-4" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-sm font-semibold">Filtered Records (CSV)</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {formatNumber(dashData?.kpis?.total_accidents)} rows with timestamps, GPS, and conditions.
            </p>
          </div>
        </a>

        <a
          href={jsonUrl}
          download
          className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 hover:border-blue-600 transition-colors flex items-start gap-3"
        >
          <div className="rounded bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300 p-2">
            <FileJson className="h-4 w-4" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-sm font-semibold">Analytical Summary (JSON)</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Structured KPIs, temporal peaks, weather shares, and top zones.
            </p>
          </div>
        </a>

        <a
          href={mdUrl}
          download
          className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 hover:border-blue-600 transition-colors flex items-start gap-3"
        >
          <div className="rounded bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 p-2">
            <FileCode2 className="h-4 w-4" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-sm font-semibold">Briefing Report (Markdown)</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Formatted summary tables ready for technical documentation.
            </p>
          </div>
        </a>
      </div>

      {dashData && (
        <article className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-5 space-y-4">
          <div className="border-b border-slate-200 dark:border-slate-800 pb-3">
            <h2 className="text-base font-bold">Crash Analysis Summary</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              <strong>{dashData.dataset_name}</strong> · {dashData.source_description}
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
            <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
              <span className="text-slate-500 block">Total Crashes</span>
              <strong className="text-base tabular-nums">{formatNumber(dashData.kpis.total_accidents)}</strong>
            </div>
            <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
              <span className="text-slate-500 block">Fatalities</span>
              <strong className="text-base tabular-nums">{formatNumber(dashData.kpis.total_fatalities)}</strong>
            </div>
            <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
              <span className="text-slate-500 block">Injuries</span>
              <strong className="text-base tabular-nums">{formatNumber(dashData.kpis.total_injuries)}</strong>
            </div>
            <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
              <span className="text-slate-500 block">Daily Avg</span>
              <strong className="text-base tabular-nums">{formatDecimal(dashData.kpis.avg_accidents_per_day)}</strong>
            </div>
            <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
              <span className="text-slate-500 block">High-Risk Zones</span>
              <strong className="text-base tabular-nums">{formatNumber(dashData.kpis.high_risk_locations)}</strong>
            </div>
          </div>

          {timeData?.insights?.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">Temporal Findings</h3>
              <ul className="mt-1.5 space-y-1 text-xs text-slate-600 dark:text-slate-300 list-disc pl-5">
                {timeData.insights.map((ins, i) => (
                  <li key={i}>{ins}</li>
                ))}
              </ul>
            </div>
          )}

          {riskData?.zones?.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">Top 8 Risk Zones</h3>
              <div className="overflow-x-auto">
                <table className="min-w-full text-xs text-left border border-slate-200 dark:border-slate-800">
                  <thead className="bg-slate-50 dark:bg-slate-950">
                    <tr>
                      <th scope="col" className="px-3 py-2">Location</th>
                      <th scope="col" className="px-3 py-2">Risk Tier</th>
                      <th scope="col" className="px-3 py-2 text-right">Score</th>
                      <th scope="col" className="px-3 py-2 text-right">Crashes</th>
                      <th scope="col" className="px-3 py-2 text-right">Fatalities</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                    {riskData.zones.slice(0, 8).map((z) => (
                      <tr key={z.location_name}>
                        <td className="px-3 py-1.5 font-medium">{z.location_name}</td>
                        <td className="px-3 py-1.5">{z.risk_level}</td>
                        <td className="px-3 py-1.5 text-right tabular-nums">{z.risk_score}</td>
                        <td className="px-3 py-1.5 text-right tabular-nums">{formatNumber(z.accident_count)}</td>
                        <td className="px-3 py-1.5 text-right tabular-nums">{formatNumber(z.fatalities)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </article>
      )}
    </div>
  );
}
