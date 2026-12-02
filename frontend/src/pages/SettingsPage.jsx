import { Monitor, Moon, Sun } from "lucide-react";

export function SettingsPage({ preference, resolvedTheme, setPreference }) {
  const systemTheme =
    typeof window !== "undefined" &&
    window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";

  const options = [
    {
      value: "system",
      label: `System (Currently ${systemTheme})`,
      description: "Follows your OS light or dark appearance preference.",
      icon: Monitor,
    },
    {
      value: "light",
      label: "Light",
      description: "High-contrast daylight workspace.",
      icon: Sun,
    },
    {
      value: "dark",
      label: "Dark",
      description: "Low-glare dark workspace.",
      icon: Moon,
    },
  ];

  return (
    <div className="space-y-5 max-w-2xl">
      <div>
        <h1 className="text-xl font-bold tracking-tight">Workspace Settings</h1>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Display theme and methodology reference.
        </p>
      </div>

      <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
        <h2 className="text-sm font-semibold">Color Scheme</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Active theme: <strong className="uppercase">{resolvedTheme}</strong>
        </p>

        <fieldset className="mt-3 space-y-2">
          <legend className="visually-hidden">Choose color scheme</legend>
          {options.map((opt) => {
            const Icon = opt.icon;
            const selected = preference === opt.value;
            return (
              <label
                key={opt.value}
                className={`flex items-start gap-3 rounded-md border p-3 cursor-pointer transition-colors ${
                  selected
                    ? "border-blue-600 bg-blue-50/60 dark:bg-blue-950/30"
                    : "border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/40"
                }`}
              >
                <input
                  type="radio"
                  name="color-scheme"
                  value={opt.value}
                  checked={selected}
                  onChange={() => setPreference(opt.value)}
                  className="mt-1"
                />
                <Icon className="h-4 w-4 shrink-0 mt-0.5 text-slate-600 dark:text-slate-300" aria-hidden="true" />
                <div>
                  <span className="block text-xs font-semibold">{opt.label}</span>
                  <span className="block text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                    {opt.description}
                  </span>
                </div>
              </label>
            );
          })}
        </fieldset>
      </section>

      <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 space-y-1.5 text-xs text-slate-600 dark:text-slate-300">
        <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
          Processing Rules
        </h2>
        <p>
          <strong>Coordinate Handling:</strong> Missing or zeroed GPS coordinates are excluded from spatial plots and never interpolated or generated.
        </p>
        <p>
          <strong>ML Pipeline Isolation:</strong> Stratified train/test splitting runs before preprocessing fit; post-crash casualty totals are excluded from severity classification features.
        </p>
      </section>
    </div>
  );
}
