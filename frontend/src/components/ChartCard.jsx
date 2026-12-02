import { useRef } from "react";
import { Download } from "lucide-react";
import { exportChartAsPng } from "../utils/chartExport";

export function ChartCard({ title, subtitle, exportFilename, children, actions, className = "" }) {
  const containerRef = useRef(null);

  return (
    <section
      ref={containerRef}
      className={`card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 flex flex-col ${className}`}
    >
      <div className="flex flex-wrap items-start justify-between gap-2 mb-3 pb-2.5 border-b border-slate-100 dark:border-slate-800/80">
        <div>
          <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100">{title}</h2>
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
              className="inline-flex items-center gap-1 rounded border border-slate-200 dark:border-slate-700 px-2 py-1 text-[11px] font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
              aria-label={`Export ${title} chart as PNG`}
            >
              <Download className="h-3 w-3" aria-hidden="true" />
              <span>PNG</span>
            </button>
          )}
        </div>
      </div>
      <div className="flex-1 min-h-[250px] w-full">{children}</div>
    </section>
  );
}
