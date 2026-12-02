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
      description: "Automatically follows your operating system light or dark appearance.",
      icon: Monitor,
    },
    {
      value: "light",
      label: "Light",
      description: "High-contrast light BI canvas optimized for daytime reports.",
      icon: Sun,
    },
    {
      value: "dark",
      label: "Dark",
      description: "Low-glare dark workspace for extended analytical sessions.",
      icon: Moon,
    },
  ];

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Settings &amp; Preferences</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Configure appearance, accessibility preferences, and review system methodology commitments.
        </p>
      </div>

      <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
        <h2 className="text-base font-semibold">Color Scheme Preference</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Currently active theme: <strong className="uppercase">{resolvedTheme}</strong>
        </p>

        <fieldset className="mt-4 space-y-2.5">
          <legend className="visually-hidden">Choose color scheme</legend>
          {options.map((opt) => {
            const Icon = opt.icon;
            const selected = preference === opt.value;
            return (
              <label
                key={opt.value}
                className={`flex items-start gap-3 rounded-xl border p-3.5 cursor-pointer transition-colors ${
                  selected
                    ? "border-blue-600 bg-blue-50/70 dark:bg-blue-950/30"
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
                <Icon className="h-5 w-5 shrink-0 mt-0.5 text-slate-600 dark:text-slate-300" aria-hidden="true" />
                <div>
                  <span className="block text-sm font-semibold">{opt.label}</span>
                  <span className="block text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                    {opt.description}
                  </span>
                </div>
              </label>
            );
          })}
        </fieldset>
      </section>

      <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-2 text-xs text-slate-600 dark:text-slate-300">
        <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
          Analytical &amp; Scientific Integrity Standards
        </h2>
        <p>
          <strong>Authentic Datasets:</strong> Built-in sample data originates from the UK Department for Transport STATS19 2023 collision release (OGL v3.0).
        </p>
        <p>
          <strong>Spatial Accuracy:</strong> Records lacking valid latitude/longitude are explicitly reported and excluded from maps without generating synthetic coordinates.
        </p>
        <p>
          <strong>Leakage-Free ML:</strong> Stratified train/test splitting occurs prior to Scikit-learn imputer, encoder, and scaler fitting, with post-crash casualty attributes excluded.
        </p>
      </section>
    </div>
  );
}
