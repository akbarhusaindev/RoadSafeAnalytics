import { useEffect, useState } from "react";
import { Check, X } from "lucide-react";

const FIELD_LABELS = {
  source_record_id: "Record ID",
  accident_date: "Accident Date / Timestamp",
  accident_time: "Accident Time / Hour",
  latitude: "Latitude",
  longitude: "Longitude",
  location_name: "Location / Region / Street",
  severity: "Severity",
  fatalities: "Fatalities Count",
  injuries: "Injuries Count",
  casualties: "Total Casualties",
  vehicles_count: "Vehicles Involved",
  weather_condition: "Weather Condition",
  road_surface_condition: "Road Surface Condition",
  light_condition: "Lighting / Visibility",
  road_type: "Road Type",
  speed_limit: "Speed Limit",
  area_type: "Urban / Rural Area",
};

export function ColumnMapperModal({
  preview,
  onCancel,
  onConfirmUpload,
  uploading,
}) {
  const [datasetName, setDatasetName] = useState("");
  const [sourceDesc, setSourceDesc] = useState("");
  const [mapping, setMapping] = useState({});

  useEffect(() => {
    if (preview) {
      setDatasetName(preview.filename.replace(/\.csv$/i, ""));
      setSourceDesc(preview.detected_format || "");
      setMapping(preview.suggested_mapping || {});
    }
  }, [preview]);

  if (!preview) return null;

  const csvColumns = preview.columns.map((c) => c.name);

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="mapper-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm"
    >
      <div className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-2xl">
        <div className="flex items-start justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
          <div>
            <h2 id="mapper-dialog-title" className="text-lg font-bold text-slate-900 dark:text-slate-100">
              Dataset Preview &amp; Column Mapping
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Detected format: <strong>{preview.detected_format}</strong> · {preview.total_rows.toLocaleString()} rows · {preview.columns.length} columns
            </p>
          </div>
          <button
            type="button"
            onClick={onCancel}
            aria-label="Close column mapping dialog"
            className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="upload-ds-name" className="block text-xs font-medium text-slate-600 dark:text-slate-300 mb-1">
              Dataset Name
            </label>
            <input
              id="upload-ds-name"
              type="text"
              value={datasetName}
              onChange={(e) => setDatasetName(e.target.value)}
              className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label htmlFor="upload-ds-source" className="block text-xs font-medium text-slate-600 dark:text-slate-300 mb-1">
              Source Attribution
            </label>
            <input
              id="upload-ds-source"
              type="text"
              value={sourceDesc}
              onChange={(e) => setSourceDesc(e.target.value)}
              className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <h3 className="mt-6 text-sm font-semibold text-slate-900 dark:text-slate-100">
          Map CSV Columns to RoadSafe Canonical Fields
        </h3>
        <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {Object.entries(FIELD_LABELS).map(([field, label]) => (
            <div key={field}>
              <label htmlFor={`map-${field}`} className="block text-xs font-medium text-slate-600 dark:text-slate-300 mb-1">
                {label}
              </label>
              <select
                id={`map-${field}`}
                value={mapping[field] || ""}
                onChange={(e) =>
                  setMapping((prev) => ({ ...prev, [field]: e.target.value || null }))
                }
                className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 px-2.5 py-1.5 text-xs"
              >
                <option value="">— Not Mapped —</option>
                {csvColumns.map((col) => (
                  <option key={col} value={col}>
                    {col}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </div>

        <h3 className="mt-6 text-sm font-semibold text-slate-900 dark:text-slate-100">
          Column Missing-Value Audit
        </h3>
        <div className="mt-2 max-h-44 overflow-y-auto rounded-lg border border-slate-200 dark:border-slate-800">
          <table className="min-w-full text-xs text-left">
            <thead className="bg-slate-50 dark:bg-slate-950 sticky top-0">
              <tr>
                <th scope="col" className="px-3 py-2 font-semibold">Column</th>
                <th scope="col" className="px-3 py-2 font-semibold">Type</th>
                <th scope="col" className="px-3 py-2 font-semibold">Missing</th>
                <th scope="col" className="px-3 py-2 font-semibold">Sample Values</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {preview.columns.map((c) => (
                <tr key={c.name}>
                  <td className="px-3 py-1.5 font-mono">{c.name}</td>
                  <td className="px-3 py-1.5 text-slate-500">{c.dtype}</td>
                  <td className="px-3 py-1.5">
                    {c.missing_count} ({c.missing_pct}%)
                  </td>
                  <td className="px-3 py-1.5 text-slate-500 truncate max-w-[240px]">
                    {c.sample_values.join(", ")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-6 flex items-center justify-end gap-3 border-t border-slate-200 dark:border-slate-800 pt-4">
          <button
            type="button"
            onClick={onCancel}
            className="rounded-lg border border-slate-300 dark:border-slate-700 px-4 py-2 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            Cancel
          </button>
          <button
            type="button"
            disabled={uploading}
            onClick={() =>
              onConfirmUpload({
                name: datasetName,
                sourceDescription: sourceDesc,
                columnMapping: mapping,
              })
            }
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
          >
            <Check className="h-4 w-4" aria-hidden="true" />
            <span>{uploading ? "Cleaning & Ingesting..." : "Clean & Import to PostgreSQL"}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
