export function KpiCard({ title, value, subtitle, icon: Icon, tone = "blue" }) {
  const accentBorder = {
    blue: "border-t-blue-600 dark:border-t-blue-500",
    rose: "border-t-rose-600 dark:border-t-rose-500",
    amber: "border-t-amber-600 dark:border-t-amber-500",
    emerald: "border-t-emerald-600 dark:border-t-emerald-500",
    slate: "border-t-slate-500",
  };

  return (
    <div
      className={`card-surface rounded-lg border border-slate-200 dark:border-slate-800 border-t-2 ${
        accentBorder[tone] || accentBorder.blue
      } bg-white dark:bg-[#121824] px-4 py-3.5`}
    >
      <div className="flex items-center justify-between gap-2">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
          {title}
        </p>
        {Icon && <Icon className="h-4 w-4 text-slate-400 dark:text-slate-500 shrink-0" aria-hidden="true" />}
      </div>
      <p className="mt-1.5 text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-50 tabular-nums">
        {value}
      </p>
      {subtitle && (
        <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400 truncate">
          {subtitle}
        </p>
      )}
    </div>
  );
}
