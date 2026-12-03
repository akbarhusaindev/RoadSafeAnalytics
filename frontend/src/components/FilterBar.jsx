import { useEffect, useState } from "react";
import { AlertTriangle, RotateCcw, SlidersHorizontal } from "lucide-react";

function isCompleteValidDate(str) {
  if (!str) return true;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(str)) return false;
  const year = Number(str.slice(0, 4));
  if (year < 1900 || year > 2200) return false;
  const dt = new Date(`${str}T00:00:00Z`);
  return !Number.isNaN(dt.getTime()) && dt.toISOString().slice(0, 10) === str;
}

export function FilterBar({
  filters,
  options,
  autoNotice,
  onChange,
  onReset,
  showWeatherAndRoad = true,
}) {
  const [dateFromDraft, setDateFromDraft] = useState(filters.date_from || "");
  const [dateToDraft, setDateToDraft] = useState(filters.date_to || "");
  const [dateWarning, setDateWarning] = useState("");
  const [dateClampNote, setDateClampNote] = useState("");

  const optionsReady =
    Boolean(options.dataset_id) && String(options.dataset_id) === String(filters.dataset_id);

  useEffect(() => {
    setDateFromDraft(filters.date_from || "");
    setDateToDraft(filters.date_to || "");
  }, [filters.date_from, filters.date_to]);

  useEffect(() => {
    setDateWarning("");
    setDateClampNote("");
  }, [filters.dataset_id, filters.year]);

  const commitDate = (key, rawVal) => {
    if (!rawVal) {
      setDateWarning("");
      setDateClampNote("");
      onChange(key, "");
      return;
    }
    if (!isCompleteValidDate(rawVal)) {
      setDateWarning("Enter a valid date (YYYY-MM-DD, year 1900–2100).");
      return;
    }

    let normalized = rawVal;
    let clampMsg = "";
    if (optionsReady && options.min_date && normalized < options.min_date) {
      normalized = options.min_date;
      clampMsg = `Adjusted to dataset earliest date (${options.min_date}).`;
    } else if (optionsReady && options.max_date && normalized > options.max_date) {
      normalized = options.max_date;
      clampMsg = `Adjusted to dataset latest date (${options.max_date}).`;
    }

    setDateWarning("");
    setDateClampNote(clampMsg);

    if (key === "date_from") {
      setDateFromDraft(normalized);
      onChange("date_from", normalized);
      const currentTo = filters.date_to || dateToDraft;
      if (currentTo && normalized > currentTo) {
        setDateToDraft(normalized);
        onChange("date_to", normalized);
      }
    } else {
      setDateToDraft(normalized);
      onChange("date_to", normalized);
      const currentFrom = filters.date_from || dateFromDraft;
      if (currentFrom && normalized < currentFrom) {
        setDateFromDraft(normalized);
        onChange("date_from", normalized);
      }
    }
  };

  const hasActiveFilters = Boolean(
    filters.year ||
      filters.date_from ||
      filters.date_to ||
      filters.location ||
      filters.severity ||
      filters.weather ||
      filters.road_surface
  );

  return (
    <section
      aria-label="Analytical filters"
      className="no-print card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] px-4 py-3.5 space-y-3"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3 text-xs">
          <span className="inline-flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-200">
            <SlidersHorizontal className="h-3.5 w-3.5 text-slate-500" aria-hidden="true" />
            Filters
          </span>
          {options.total_in_dataset > 0 && (
            <span className="rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-slate-700 dark:text-slate-300">
              {options.matching_count.toLocaleString()} / {options.total_in_dataset.toLocaleString()} rows
            </span>
          )}
          {options.min_date && options.max_date && (
            <span className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
              {options.min_date} .. {options.max_date}
            </span>
          )}
        </div>

        {hasActiveFilters && (
          <button
            type="button"
            onClick={() => {
              setDateWarning("");
              onReset();
            }}
            className="inline-flex items-center gap-1 rounded border border-slate-300 dark:border-slate-700 px-2.5 py-1 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <RotateCcw className="h-3 w-3" aria-hidden="true" />
            <span>Reset</span>
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7 gap-2.5">
        <div>
          <label htmlFor="filter-year" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
            Year
          </label>
          <select
            id="filter-year"
            value={filters.year}
            onChange={(e) => onChange("year", e.target.value)}
            className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
          >
            <option value="">All Years ({options.years?.length || 0})</option>
            {(options.years || []).map((y) => (
              <option key={y} value={y}>
                {y}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="filter-date-from" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
            Date From
          </label>
          <input
            id="filter-date-from"
            type="date"
            value={dateFromDraft}
            min={options.min_date || undefined}
            max={options.max_date || undefined}
            onChange={(e) => {
              const val = e.target.value;
              setDateFromDraft(val);
              if (val === "" || isCompleteValidDate(val)) {
                commitDate("date_from", val);
              }
            }}
            onBlur={(e) => commitDate("date_from", e.target.value)}
            className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
          />
        </div>

        <div>
          <label htmlFor="filter-date-to" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
            Date To
          </label>
          <input
            id="filter-date-to"
            type="date"
            value={dateToDraft}
            min={options.min_date || undefined}
            max={options.max_date || undefined}
            onChange={(e) => {
              const val = e.target.value;
              setDateToDraft(val);
              if (val === "" || isCompleteValidDate(val)) {
                commitDate("date_to", val);
              }
            }}
            onBlur={(e) => commitDate("date_to", e.target.value)}
            className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
          />
        </div>

        <div>
          <label htmlFor="filter-location" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
            Location / Region
          </label>
          <select
            id="filter-location"
            value={filters.location}
            onChange={(e) => onChange("location", e.target.value)}
            className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
          >
            <option value="">All Locations ({options.locations.length})</option>
            {options.locations.map((loc) => (
              <option key={loc} value={loc}>
                {loc}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="filter-severity" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
            Severity
          </label>
          <select
            id="filter-severity"
            value={filters.severity}
            onChange={(e) => onChange("severity", e.target.value)}
            className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
          >
            <option value="">All Severities ({options.severities.length})</option>
            {options.severities.map((sev) => (
              <option key={sev} value={sev}>
                {sev}
              </option>
            ))}
          </select>
        </div>

        {showWeatherAndRoad && (
          <>
            <div>
              <label htmlFor="filter-weather" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
                Weather
              </label>
              <select
                id="filter-weather"
                value={filters.weather}
                onChange={(e) => onChange("weather", e.target.value)}
                className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
              >
                <option value="">All Weather ({options.weather_conditions.length})</option>
                {options.weather_conditions.map((w) => (
                  <option key={w} value={w}>
                    {w}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="filter-road" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
                Road Surface
              </label>
              <select
                id="filter-road"
                value={filters.road_surface}
                onChange={(e) => onChange("road_surface", e.target.value)}
                className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs text-slate-900 dark:text-slate-100"
              >
                <option value="">All Surfaces ({options.road_surfaces.length})</option>
                {options.road_surfaces.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
            </div>
          </>
        )}
      </div>

      {(autoNotice || dateClampNote) && (
        <div className="rounded border border-blue-200 dark:border-blue-900 bg-blue-50/70 dark:bg-blue-950/30 px-3 py-1.5 text-xs text-blue-800 dark:text-blue-200">
          {dateClampNote || autoNotice}
        </div>
      )}

      {(dateWarning || (optionsReady && hasActiveFilters && options.total_in_dataset > 0 && options.matching_count === 0)) && (
        <div className="rounded border border-amber-200 dark:border-amber-900 bg-amber-50 dark:bg-amber-950/40 px-3 py-2 text-xs text-amber-800 dark:text-amber-200 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
            <span>
              {dateWarning || "No accident records match this exact filter combination."}
            </span>
          </div>
          <button
            type="button"
            onClick={() => {
              setDateWarning("");
              setDateClampNote("");
              onReset();
            }}
            className="font-semibold underline hover:no-underline"
          >
            Clear Filters
          </button>
        </div>
      )}
    </section>
  );
}
