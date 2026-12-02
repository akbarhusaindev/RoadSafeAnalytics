import { useEffect, useRef, useState } from "react";
import { Database, ExternalLink, Globe2, RefreshCw, Trash2, UploadCloud } from "lucide-react";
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
        `Imported "${ds.name}": ${formatNumber(ds.row_count_cleaned)} cleaned records stored (${ds.duplicates_removed} duplicates removed, ${ds.missing_coords_count} unmapped).`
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
            ? `Synced ${loaded.length} country datasets in PostgreSQL.`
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
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Datasets &amp; Official Sources</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Upload custom CSV datasets, map schema columns, and inspect original government data sources.
          </p>
        </div>

        <button
          type="button"
          disabled={loadingCountry !== null}
          onClick={() => handleLoadSample("all")}
          className="inline-flex items-center gap-2 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#121824] px-3 py-1.5 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 disabled:opacity-50"
        >
          <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
          <span>{loadingCountry === "all" ? "Syncing..." : "Sync All 8 Country Datasets"}</span>
        </button>
      </div>

      {statusMsg && <StatusBanner tone="success" message={statusMsg} />}
      {error && <StatusBanner tone="error" title="Dataset Error" message={error} />}

      {/* Official Source Attribution Table */}
      {sampleCatalog.length > 0 && (
        <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200 dark:border-slate-800 flex items-center gap-2">
            <Globe2 className="h-4 w-4 text-blue-700 dark:text-blue-400" aria-hidden="true" />
            <h2 className="text-sm font-semibold">Official Public Dataset Sources (8 Countries)</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full text-xs text-left border-collapse">
              <thead className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500">
                <tr>
                  <th scope="col" className="px-4 py-2.5">Country / Region</th>
                  <th scope="col" className="px-4 py-2.5">Publisher &amp; License</th>
                  <th scope="col" className="px-4 py-2.5">GPS Coords</th>
                  <th scope="col" className="px-4 py-2.5">Source Link</th>
                  <th scope="col" className="px-4 py-2.5 text-right">Status / Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {sampleCatalog.map((item) => {
                  const existing = datasets.find((d) => d.filename === item.filename);
                  return (
                    <tr key={item.key} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30">
                      <td className="px-4 py-2.5">
                        <span className="font-semibold text-slate-900 dark:text-slate-100 block">{item.country}</span>
                        <span className="text-[11px] text-slate-500">{item.region}</span>
                      </td>
                      <td className="px-4 py-2.5">
                        <span className="block text-slate-700 dark:text-slate-200">{item.publisher}</span>
                        <span className="text-[11px] text-slate-500">{item.license}</span>
                      </td>
                      <td className="px-4 py-2.5">
                        {item.has_gps ? (
                          <span className="inline-flex rounded bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300 px-2 py-0.5 text-[11px] font-medium">
                            WGS84 GPS
                          </span>
                        ) : (
                          <span className="inline-flex rounded bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300 px-2 py-0.5 text-[11px] font-medium">
                            Chainage / Zone
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-2.5">
                        <a
                          href={item.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-blue-700 dark:text-blue-400 hover:underline font-medium"
                        >
                          <span>Official Portal</span>
                          <ExternalLink className="h-3 w-3" aria-hidden="true" />
                        </a>
                      </td>
                      <td className="px-4 py-2.5 text-right whitespace-nowrap">
                        {existing ? (
                          <button
                            type="button"
                            onClick={() => updateFilter("dataset_id", String(existing.id))}
                            className="text-xs font-semibold text-blue-700 dark:text-blue-400 hover:underline"
                          >
                            Select ({formatNumber(existing.row_count_cleaned)})
                          </button>
                        ) : (
                          <button
                            type="button"
                            disabled={loadingCountry !== null}
                            onClick={() => handleLoadSample(item.key)}
                            className="rounded bg-blue-700 px-2.5 py-1 text-[11px] font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
                          >
                            {loadingCountry === item.key ? "Loading..." : "Load"}
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Upload CSV */}
      <section className="card-surface rounded-lg border border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-[#121824] p-6 text-center">
        <UploadCloud className="mx-auto h-8 w-8 text-slate-500 dark:text-slate-400" aria-hidden="true" />
        <h2 className="mt-2 text-sm font-semibold">Upload Additional CSV Dataset</h2>
        <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 max-w-xl mx-auto">
          Supports comma, semicolon, or tab-delimited CSVs (max 50 MB) with automatic column detection and interactive field mapping.
        </p>
        <div className="mt-4">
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
            className="inline-flex cursor-pointer items-center gap-2 rounded-md bg-blue-700 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-800"
          >
            <UploadCloud className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{loadingPreview ? "Inspecting CSV..." : "Select CSV File"}</span>
          </label>
        </div>
      </section>

      {/* Registered PostgreSQL Datasets */}
      <section className="space-y-2.5">
        <h2 className="text-sm font-semibold">Stored PostgreSQL Datasets</h2>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
          {datasets.map((ds) => (
            <article
              key={ds.id}
              className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4 flex flex-col justify-between gap-3"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Database className="h-4 w-4 text-slate-500 shrink-0" aria-hidden="true" />
                    <h3 className="font-semibold text-sm">{ds.name}</h3>
                  </div>
                  {ds.is_sample && (
                    <span className="rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-medium text-slate-600 dark:text-slate-300">
                      Official Source
                    </span>
                  )}
                </div>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {ds.source_description || ds.filename}
                </p>

                <dl className="mt-3 grid grid-cols-4 gap-2 text-xs">
                  <div className="rounded border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-[#0b0f17] p-2">
                    <dt className="text-[10px] text-slate-500">Raw</dt>
                    <dd className="font-semibold tabular-nums">{formatNumber(ds.row_count_raw)}</dd>
                  </div>
                  <div className="rounded border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-[#0b0f17] p-2">
                    <dt className="text-[10px] text-slate-500">Cleaned</dt>
                    <dd className="font-semibold tabular-nums">{formatNumber(ds.row_count_cleaned)}</dd>
                  </div>
                  <div className="rounded border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-[#0b0f17] p-2">
                    <dt className="text-[10px] text-slate-500">Deduped</dt>
                    <dd className="font-semibold tabular-nums">{formatNumber(ds.duplicates_removed)}</dd>
                  </div>
                  <div className="rounded border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-[#0b0f17] p-2">
                    <dt className="text-[10px] text-slate-500">No GPS</dt>
                    <dd className="font-semibold tabular-nums">{formatNumber(ds.missing_coords_count)}</dd>
                  </div>
                </dl>
              </div>

              <div className="flex items-center justify-between gap-2 border-t border-slate-100 dark:border-slate-800 pt-2.5">
                <button
                  type="button"
                  onClick={() => updateFilter("dataset_id", String(ds.id))}
                  className="text-xs font-semibold text-blue-700 dark:text-blue-400 hover:underline"
                >
                  Set Active
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(ds.id, ds.name)}
                  className="inline-flex items-center gap-1 rounded border border-rose-200 dark:border-rose-900 px-2 py-1 text-[11px] font-medium text-rose-700 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                >
                  <Trash2 className="h-3 w-3" aria-hidden="true" />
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
