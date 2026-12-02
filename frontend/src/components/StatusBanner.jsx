import { AlertCircle, CheckCircle2, Info } from "lucide-react";

export function StatusBanner({ tone = "info", title, message }) {
  const styles = {
    info: {
      box: "border-blue-200 bg-blue-50/80 text-blue-900 dark:border-blue-900 dark:bg-blue-950/40 dark:text-blue-200",
      Icon: Info,
    },
    warning: {
      box: "border-amber-200 bg-amber-50/80 text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200",
      Icon: AlertCircle,
    },
    error: {
      box: "border-rose-200 bg-rose-50/80 text-rose-900 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-200",
      Icon: AlertCircle,
    },
    success: {
      box: "border-emerald-200 bg-emerald-50/80 text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200",
      Icon: CheckCircle2,
    },
  };

  const { box, Icon } = styles[tone] || styles.info;

  return (
    <div role="status" className={`rounded-xl border px-4 py-3 text-sm flex items-start gap-3 ${box}`}>
      <Icon className="h-5 w-5 shrink-0 mt-0.5" aria-hidden="true" />
      <div>
        {title && <p className="font-semibold">{title}</p>}
        <p className={title ? "mt-0.5 text-xs sm:text-sm opacity-95" : ""}>{message}</p>
      </div>
    </div>
  );
}
