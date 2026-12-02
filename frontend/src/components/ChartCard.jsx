import { useRef } from "react";
import { Download } from "lucide-react";
import { exportChartAsPng } from "../utils/chartExport";

export function ChartCard({ title, subtitle, exportFilename, children, actions, className = "" }) {
  const containerRef = useRef(null);

  return (
    <section
      ref={containerRef}
      className={`card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm flex flex-col ${className}`}
    >
      <div className="flex flex-wrap items-start justify-between gap-2 mb-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">{title}</h2>
          {subtitle && (
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{subtitle}</p>
          )}
        </div>
        <div className="flex items-center gap-2 no-print">
          {actions}
          {exportFilename && (
            <button
              type="button"
              onClick={() => exportChartAsPng(containerRef.current, exportFilename)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
              aria-label={`Export ${title} chart as PNG`}
            >
              <Download className="h-3.5 w-3.5" aria-hidden="true" />
              <span>PNG</span>
            </button>
          )}
        </div>
      </div>
      <div className="flex-1 min-h-[260px] w-full">{children}</div>
    </section>
  );
}
