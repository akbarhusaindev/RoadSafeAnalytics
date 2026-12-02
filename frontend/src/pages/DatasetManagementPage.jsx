import { useEffect, useRef, useState } from "react";
import { Database, Globe2, RefreshCw, Trash2, UploadCloud } from "lucide-react";
import { ColumnMapperModal } from "../components/ColumnMapperModal";
import { StatusBanner } from "../components/StatusBanner";
import { api } from "../services/api";
import { formatNumber } from "../utils/formatters";

export function DatasetManagementPage({
  datasets,
  refreshDatasets,
  updateFilter,
}) {
  const fileInputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [sampleCatalog, setSampleCatalog] = useState([]);
  const [loadingCountry, setLoadingCountry] = useState(null);
  const [loadingPreview, setLoadingPreview] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [statusMsg, setStatusMsg] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.listSampleCatalog().then(setSampleCatalog).catch(() => {});
  }, []);

  const handleFilePicked = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    setStatusMsg(null);
    setSelectedFile(file);
    setLoadingPreview(true);
    try {
      const prev = await api.previewDataset(file);
      setPreview(prev);
    } catch (err) {
      setError(err.message);
      setSelectedFile(null);
    } finally {
      setLoadingPreview(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleConfirmUpload = async ({ name, sourceDescription, columnMapping }) => {
    if (!selectedFile) return;
    setUploading(true);
    setError(null);
    try {
      const ds = await api.uploadDataset({
        file: selectedFile,
        name,
        sourceDescription,
        columnMapping,
      });
      await refreshDatasets();
      updateFilter("dataset_id", String(ds.id));
      setPreview(null);
      setSelectedFile(null);
      setStatusMsg(
        `Imported "${ds.name}": ${formatNumber(ds.row_count_cleaned)} cleaned records stored in PostgreSQL (${ds.duplicates_removed} duplicates removed, ${ds.missing_coords_count} records without valid GPS).`
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleLoadSample = async (country = "all") => {
    setError(null);
    setLoadingCountry(country);
    try {
      const loaded = await api.loadSampleDataset(country);
      await refreshDatasets();
      if (loaded?.length > 0) {
        updateFilter("dataset_id", String(loaded[0].id));
        setStatusMsg(
          country === "all"
            ? `Verified all ${loaded.length} country datasets in PostgreSQL.`
            : `Loaded "${loaded[0].name}" (${formatNumber(loaded[0].row_count_cleaned)} records).`
        );
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingCountry(null);
    }
  };

  const handleDelete = async (id, name) => {
    setError(null);
    try {
      await api.deleteDataset(id);
      await refreshDatasets();
      setStatusMsg(`Deleted dataset "${name}".`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dataset Management &amp; Preprocessing</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Upload public road accident CSV datasets, inspect missing values, map flexible columns, and clean records.
          </p>
        </div>

        <button
          type="button"
          disabled={loadingCountry !== null}
          onClick={() => handleLoadSample("all")}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-2 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 disabled:opacity-50"
        >
          <RefreshCw className="h-4 w-4" aria-hidden="true" />
          <span>{loadingCountry === "all" ? "Loading All Countries..." : "Load All Country Datasets"}</span>
        </button>
      </div>

      {statusMsg && <StatusBanner tone="success" message={statusMsg} />}
      {error && <StatusBanner tone="error" title="Dataset Operation Error" message={error} />}

      {/* Multi-Country Authentic Sample Catalog */}
      {sampleCatalog.length > 0 && (
        <section className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-3">
            <Globe2 className="h-4 w-4 text-blue-600 dark:text-blue-400" aria-hidden="true" />
            <h2 className="text-base font-semibold">Authentic Public Country Datasets</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {sampleCatalog.map((item) => {
              const existing = datasets.find((d) => d.filename === item.filename);
              return (
                <div
                  key={item.key}
                  className="rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-3.5 flex flex-col justify-between gap-2"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-blue-400">
                        {item.country}
                      </span>
                      {existing && (
                        <span className="text-[11px] font-medium text-emerald-600 dark:text-emerald-400">
                          Loaded ({formatNumber(existing.row_count_cleaned)})
                        </span>
                      )}
                    </div>
                    <p className="text-sm font-semibold mt-1">{item.name}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{item.source_description}</p>
                  </div>
                  <div className="pt-1 flex justify-end">
                    {existing ? (
                      <button
                        type="button"
                        onClick={() => updateFilter("dataset_id", String(existing.id))}
                        className="text-xs font-semibold text-blue-600 dark:text-blue-400 hover:underline"
                      >
                        Analyze Now →
                      </button>
                    ) : (
                      <button
                        type="button"
                        disabled={loadingCountry !== null}
                        onClick={() => handleLoadSample(item.key)}
                        className="rounded-md bg-blue-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
                      >
                        {loadingCountry === item.key ? "Loading..." : `Load ${item.country}`}
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Upload Dropzone Card */}
      <section className="card-surface rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-8 text-center shadow-sm">
        <UploadCloud className="mx-auto h-10 w-10 text-blue-600 dark:text-blue-400" aria-hidden="true" />
        <h2 className="mt-3 text-base font-semibold">Upload Public Road Accident CSV</h2>
        <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 max-w-xl mx-auto">
          Supports UK DfT STATS19, Chicago Traffic Crashes, Montgomery County Crash Reporting, NYC Motor Vehicle Collisions, and custom CSV schemas (max 50 MB). Missing coordinates are never fabricated.
        </p>
        <div className="mt-5">
          <input
            ref={fileInputRef}
            id="csv-upload-input"
            type="file"
            accept=".csv,text/csv"
            onChange={handleFilePicked}
            className="visually-hidden"
          />
          <label
            htmlFor="csv-upload-input"
            className="inline-flex cursor-pointer items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <UploadCloud className="h-4 w-4" aria-hidden="true" />
            <span>{loadingPreview ? "Inspecting CSV..." : "Select CSV File to Preview & Map"}</span>
          </label>
        </div>
      </section>

      {/* Registered Datasets */}
      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Stored PostgreSQL Datasets</h2>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {datasets.map((ds) => (
            <article
              key={ds.id}
              className="card-surface rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm flex flex-col justify-between gap-4"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Database className="h-4 w-4 text-blue-600 dark:text-blue-400 shrink-0" aria-hidden="true" />
                    <h3 className="font-bold text-base">{ds.name}</h3>
                  </div>
                  {ds.is_sample && (
                    <span className="rounded-full bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300 px-2.5 py-0.5 text-[11px] font-semibold">
                      Official Sample
                    </span>
                  )}
                </div>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {ds.source_description || ds.filename}
                </p>

                <dl className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="rounded-lg bg-slate-50 dark:bg-slate-950 p-2.5">
                    <dt className="text-slate-500">Raw Rows</dt>
                    <dd className="mt-0.5 font-bold">{formatNumber(ds.row_count_raw)}</dd>
                  </div>
                  <div className="rounded-lg bg-slate-50 dark:bg-slate-950 p-2.5">
                    <dt className="text-slate-500">Cleaned Rows</dt>
                    <dd className="mt-0.5 font-bold">{formatNumber(ds.row_count_cleaned)}</dd>
                  </div>
                  <div className="rounded-lg bg-slate-50 dark:bg-slate-950 p-2.5">
                    <dt className="text-slate-500">Duplicates Dropped</dt>
                    <dd className="mt-0.5 font-bold">{formatNumber(ds.duplicates_removed)}</dd>
                  </div>
                  <div className="rounded-lg bg-slate-50 dark:bg-slate-950 p-2.5">
                    <dt className="text-slate-500">Missing GPS</dt>
                    <dd className="mt-0.5 font-bold">{formatNumber(ds.missing_coords_count)}</dd>
                  </div>
                </dl>
              </div>

              <div className="flex items-center justify-between gap-2 border-t border-slate-200 dark:border-slate-800 pt-3">
                <button
                  type="button"
                  onClick={() => updateFilter("dataset_id", String(ds.id))}
                  className="text-xs font-semibold text-blue-600 dark:text-blue-400 hover:underline"
                >
                  Set as Active Dataset
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(ds.id, ds.name)}
                  className="inline-flex items-center gap-1 rounded-lg border border-rose-200 dark:border-rose-900 px-2.5 py-1 text-xs font-medium text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                >
                  <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Delete</span>
                </button>
              </div>
            </article>
          ))}
        </div>
      </section>

      <ColumnMapperModal
        preview={preview}
        onCancel={() => {
          setPreview(null);
          setSelectedFile(null);
        }}
        onConfirmUpload={handleConfirmUpload}
        uploading={uploading}
      />
    </div>
  );
}
