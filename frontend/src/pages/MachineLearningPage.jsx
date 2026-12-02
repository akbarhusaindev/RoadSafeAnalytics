import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Award, Play, Sparkles } from "lucide-react";
import { ChartCard } from "../components/ChartCard";
import { StatusBanner } from "../components/StatusBanner";
import { api } from "../services/api";
import { formatPercent } from "../utils/formatters";

const AVAILABLE_FEATURES = [
  { key: "hour", label: "Hour of Day" },
  { key: "day_of_week", label: "Day of Week" },
  { key: "month", label: "Month" },
  { key: "speed_limit", label: "Speed Limit" },
  { key: "vehicles_count", label: "Vehicles Count" },
  { key: "weather_condition", label: "Weather Condition" },
  { key: "road_surface_condition", label: "Road Surface" },
  { key: "light_condition", label: "Lighting Condition" },
  { key: "road_type", label: "Road Type" },
  { key: "area_type", label: "Urban / Rural" },
];

export function MachineLearningPage({ filters, options }) {
  const [evaluation, setEvaluation] = useState(null);
  const [selectedFeatures, setSelectedFeatures] = useState(AVAILABLE_FEATURES.map((f) => f.key));
  const [testSize, setTestSize] = useState(0.2);
  const [nClusters, setNClusters] = useState(8);
  const [training, setTraining] = useState(false);
  const [error, setError] = useState(null);

  const [predForm, setPredForm] = useState({
    hour: 18,
    day_of_week: 4,
    month: 11,
    speed_limit: 40,
    vehicles_count: 2,
    weather_condition: "Unknown",
    road_surface_condition: "Unknown",
    light_condition: "Daylight",
    road_type: "Single carriageway",
    area_type: "Urban",
  });
  const [prediction, setPrediction] = useState(null);
  const [predicting, setPredicting] = useState(false);

  const dsId = filters.dataset_id ? Number(filters.dataset_id) : undefined;

  useEffect(() => {
    if (!dsId) return;
    setError(null);
    setPrediction(null);
    api
      .getMlEvaluation(dsId)
      .then(setEvaluation)
      .catch((err) => setError(err.message));
  }, [dsId]);

  useEffect(() => {
    setPredForm((prev) => ({
      ...prev,
      weather_condition: options.weather_conditions?.includes(prev.weather_condition)
        ? prev.weather_condition
        : options.weather_conditions?.[0] || "Unknown",
      road_surface_condition: options.road_surfaces?.includes(prev.road_surface_condition)
        ? prev.road_surface_condition
        : options.road_surfaces?.[0] || "Unknown",
    }));
  }, [options.dataset_id, options.weather_conditions, options.road_surfaces]);

  const handleTrain = async () => {
    setTraining(true);
    setError(null);
    try {
      const res = await api.trainModels({
        dataset_id: dsId,
        test_size: testSize,
        n_clusters: nClusters,
        selected_features: selectedFeatures,
      });
      setEvaluation(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setTraining(false);
    }
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setPredicting(true);
    setError(null);
    try {
      const res = await api.predictSeverity({
        dataset_id: dsId,
        ...predForm,
      });
      setPrediction(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setPredicting(false);
    }
  };

  const toggleFeature = (key) => {
    setSelectedFeatures((prev) =>
      prev.includes(key) ? prev.filter((x) => x !== key) : [...prev, key]
    );
  };

  const sevModels = evaluation?.severity_models || [];
  const bestModel = sevModels.find((m) => m.is_best) || sevModels[0];

  const comparisonChartData = sevModels.map((m) => ({
    name: m.model_name.replace("Classifier", ""),
    Accuracy: Number(((m.metrics.accuracy || 0) * 100).toFixed(2)),
    WeightedF1: Number(((m.metrics.f1_weighted || 0) * 100).toFixed(2)),
    MacroF1: Number(((m.metrics.f1_macro || 0) * 100).toFixed(2)),
  }));

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Severity Classification &amp; Clustering</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Scikit-learn pipelines trained on pre-crash features with stratified holdout splits.
          </p>
        </div>

        <button
          type="button"
          disabled={training || selectedFeatures.length === 0}
          onClick={handleTrain}
          className="inline-flex items-center gap-2 rounded-md bg-blue-700 px-3.5 py-2 text-xs font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5" aria-hidden="true" />
          <span>{training ? "Training..." : "Train & Evaluate Models"}</span>
        </button>
      </div>

      {error && <StatusBanner tone="error" title="Training Error" message={error} />}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <section className="lg:col-span-2 card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
          <h2 className="text-sm font-semibold">Feature Selection &amp; Split</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Outcome fields (fatalities, injuries, casualties) are excluded to avoid target leakage.
          </p>

          <div className="mt-3 flex flex-wrap gap-1.5">
            {AVAILABLE_FEATURES.map((f) => {
              const active = selectedFeatures.includes(f.key);
              return (
                <button
                  key={f.key}
                  type="button"
                  onClick={() => toggleFeature(f.key)}
                  aria-pressed={active}
                  className={`rounded border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? "border-blue-600 bg-blue-50 text-blue-700 dark:bg-blue-950/50 dark:text-blue-300"
                      : "border-slate-200 dark:border-slate-700 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
                  }`}
                >
                  {f.label}
                </button>
              );
            })}
          </div>

          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label htmlFor="ml-test-size" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
                Holdout Test Ratio
              </label>
              <select
                id="ml-test-size"
                value={testSize}
                onChange={(e) => setTestSize(Number(e.target.value))}
                className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs"
              >
                <option value={0.15}>85% Train / 15% Test</option>
                <option value={0.2}>80% Train / 20% Test</option>
                <option value={0.25}>75% Train / 25% Test</option>
                <option value={0.3}>70% Train / 30% Test</option>
              </select>
            </div>

            <div>
              <label htmlFor="ml-k" className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
                K-Means Clusters (k)
              </label>
              <input
                id="ml-k"
                type="number"
                min={3}
                max={25}
                value={nClusters}
                onChange={(e) => setNClusters(Number(e.target.value))}
                className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs"
              />
            </div>
          </div>
        </section>

        <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
          <h2 className="text-sm font-semibold">Pipeline Design Notes</h2>
          <ul className="mt-2 space-y-1.5 text-xs text-slate-600 dark:text-slate-300 list-disc pl-4">
            {(evaluation?.leakage_prevention_notes || []).map((note, idx) => (
              <li key={idx}>{note}</li>
            ))}
          </ul>
          {evaluation?.historical_vs_prediction_note && (
            <p className="mt-2.5 rounded bg-slate-100 dark:bg-slate-800/80 p-2 text-[11px] text-slate-600 dark:text-slate-300">
              {evaluation.historical_vs_prediction_note}
            </p>
          )}
        </section>
      </div>

      {sevModels.length > 0 ? (
        <>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {sevModels.map((m) => (
              <div
                key={m.id}
                className={`card-surface rounded-lg border p-4 ${
                  m.is_best
                    ? "border-blue-600 bg-blue-50/30 dark:bg-blue-950/20"
                    : "border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-bold">{m.model_name}</h3>
                  {m.is_best && (
                    <span className="inline-flex items-center gap-1 rounded bg-blue-700 px-2 py-0.5 text-[10px] font-semibold text-white">
                      <Award className="h-3 w-3" aria-hidden="true" /> Best Macro-F1
                    </span>
                  )}
                </div>
                <dl className="mt-3 grid grid-cols-2 gap-y-1.5 text-xs">
                  <dt className="text-slate-500">Accuracy</dt>
                  <dd className="font-semibold text-right tabular-nums">{formatPercent((m.metrics.accuracy || 0) * 100)}</dd>
                  <dt className="text-slate-500">Weighted Precision</dt>
                  <dd className="font-semibold text-right tabular-nums">{formatPercent((m.metrics.precision_weighted || 0) * 100)}</dd>
                  <dt className="text-slate-500">Weighted Recall</dt>
                  <dd className="font-semibold text-right tabular-nums">{formatPercent((m.metrics.recall_weighted || 0) * 100)}</dd>
                  <dt className="text-slate-500">Weighted F1</dt>
                  <dd className="font-semibold text-right tabular-nums">{formatPercent((m.metrics.f1_weighted || 0) * 100)}</dd>
                  <dt className="text-slate-500">Macro F1</dt>
                  <dd className="font-semibold text-right tabular-nums">{formatPercent((m.metrics.f1_macro || 0) * 100)}</dd>
                  <dt className="text-slate-500">Train / Test</dt>
                  <dd className="font-mono text-right">{m.metrics.train_size} / {m.metrics.test_size}</dd>
                </dl>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <ChartCard
              title="Classifier Metrics Comparison (%)"
              subtitle="Accuracy, Weighted F1, and Macro F1 on holdout test split"
              exportFilename="ml-model-comparison.png"
            >
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={comparisonChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="Accuracy" fill="#1d4ed8" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="WeightedF1" name="Weighted F1" fill="#0f766e" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="MacroF1" name="Macro F1" fill="#4f46e5" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard
              title={`Feature Importances (${bestModel?.model_name || "Best Model"})`}
              subtitle="Top predictive variables in the selected pipeline"
              exportFilename="ml-feature-importance.png"
            >
              <ResponsiveContainer width="100%" height={260}>
                <BarChart
                  data={(bestModel?.metrics?.feature_importances || []).slice(0, 8)}
                  layout="vertical"
                  margin={{ left: 30 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" strokeOpacity={0.2} />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis dataKey="feature" type="category" width={150} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="importance" name="Importance" fill="#d97706" radius={[0, 3, 3, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {bestModel?.metrics?.confusion_matrix && (
              <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
                <h2 className="text-sm font-semibold">
                  Confusion Matrix — {bestModel.model_name}
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Rows = Actual · Columns = Predicted
                </p>
                <div className="mt-3 overflow-x-auto">
                  <table className="min-w-full text-xs border border-slate-200 dark:border-slate-800">
                    <thead>
                      <tr className="bg-slate-50 dark:bg-slate-950">
                        <th scope="col" className="px-3 py-2 text-left">Actual \ Predicted</th>
                        {bestModel.metrics.class_labels.map((lbl) => (
                          <th key={lbl} scope="col" className="px-3 py-2 text-right font-semibold">
                            {lbl}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                      {bestModel.metrics.confusion_matrix.map((rowVals, i) => (
                        <tr key={bestModel.metrics.class_labels[i]}>
                          <th scope="row" className="px-3 py-2 text-left font-semibold bg-slate-50/50 dark:bg-slate-950/50">
                            {bestModel.metrics.class_labels[i]}
                          </th>
                          {rowVals.map((cellVal, j) => (
                            <td
                              key={j}
                              className={`px-3 py-2 text-right font-mono ${
                                i === j ? "font-bold text-blue-700 dark:text-blue-400" : ""
                              }`}
                            >
                              {cellVal}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            )}

            <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-blue-700 dark:text-blue-400" aria-hidden="true" />
                <h2 className="text-sm font-semibold">Scenario Severity Predictor</h2>
              </div>
              <form onSubmit={handlePredict} className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
                <div>
                  <label htmlFor="pred-hour" className="block font-medium mb-1">Hour (0–23)</label>
                  <input
                    id="pred-hour"
                    type="number"
                    min={0}
                    max={23}
                    value={predForm.hour}
                    onChange={(e) => setPredForm((p) => ({ ...p, hour: Number(e.target.value) }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  />
                </div>
                <div>
                  <label htmlFor="pred-dow" className="block font-medium mb-1">Day of Week</label>
                  <select
                    id="pred-dow"
                    value={predForm.day_of_week}
                    onChange={(e) => setPredForm((p) => ({ ...p, day_of_week: Number(e.target.value) }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  >
                    {["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].map((d, idx) => (
                      <option key={d} value={idx}>{d}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="pred-speed" className="block font-medium mb-1">Speed Limit</label>
                  <input
                    id="pred-speed"
                    type="number"
                    min={5}
                    max={130}
                    value={predForm.speed_limit}
                    onChange={(e) => setPredForm((p) => ({ ...p, speed_limit: Number(e.target.value) }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  />
                </div>
                <div>
                  <label htmlFor="pred-vehicles" className="block font-medium mb-1">Vehicles Involved</label>
                  <input
                    id="pred-vehicles"
                    type="number"
                    min={1}
                    max={50}
                    value={predForm.vehicles_count}
                    onChange={(e) => setPredForm((p) => ({ ...p, vehicles_count: Number(e.target.value) }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  />
                </div>
                <div>
                  <label htmlFor="pred-weather" className="block font-medium mb-1">Weather Condition</label>
                  <select
                    id="pred-weather"
                    value={predForm.weather_condition}
                    onChange={(e) => setPredForm((p) => ({ ...p, weather_condition: e.target.value }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  >
                    {(options.weather_conditions?.length ? options.weather_conditions : ["Unknown"]).map((w) => (
                      <option key={w} value={w}>{w}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="pred-road" className="block font-medium mb-1">Road Surface</label>
                  <select
                    id="pred-road"
                    value={predForm.road_surface_condition}
                    onChange={(e) => setPredForm((p) => ({ ...p, road_surface_condition: e.target.value }))}
                    className="w-full rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5"
                  >
                    {(options.road_surfaces?.length ? options.road_surfaces : ["Unknown"]).map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
                </div>
                <div className="sm:col-span-2 flex justify-end pt-1">
                  <button
                    type="submit"
                    disabled={predicting}
                    className="rounded-md bg-blue-700 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
                  >
                    {predicting ? "Predicting..." : "Run Prediction"}
                  </button>
                </div>
              </form>

              {prediction && (
                <div className="mt-3 rounded border border-blue-200 dark:border-blue-900 bg-blue-50/70 dark:bg-blue-950/30 p-3 text-xs space-y-1">
                  <p>
                    <strong>Model:</strong> {prediction.model_used} ·{" "}
                    <strong>Predicted:</strong>{" "}
                    <span className="font-bold text-blue-700 dark:text-blue-300">
                      {prediction.predicted_severity}
                    </span>
                  </p>
                  <div className="flex flex-wrap gap-3 font-mono">
                    {Object.entries(prediction.class_probabilities || {}).map(([cls, prob]) => (
                      <span key={cls}>
                        {cls}: {(prob * 100).toFixed(1)}%
                      </span>
                    ))}
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400">{prediction.disclaimer}</p>
                </div>
              )}
            </section>
          </div>

          {evaluation?.hotspot_clustering && (
            <section className="card-surface rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] p-4">
              <h2 className="text-sm font-semibold">K-Means Spatial Clustering Run</h2>
              <div className="mt-3 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
                  <span className="text-slate-500 block">Clusters (k)</span>
                  <strong className="text-sm">{evaluation.hotspot_clustering.metrics?.n_clusters ?? 0}</strong>
                </div>
                <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
                  <span className="text-slate-500 block">Silhouette Score</span>
                  <strong className="text-sm">{evaluation.hotspot_clustering.metrics?.silhouette_score ?? "—"}</strong>
                </div>
                <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
                  <span className="text-slate-500 block">Clustered Coordinates</span>
                  <strong className="text-sm">{(evaluation.hotspot_clustering.metrics?.total_clustered_records ?? 0).toLocaleString()}</strong>
                </div>
                <div className="rounded border border-slate-200 dark:border-slate-800 p-2.5">
                  <span className="text-slate-500 block">Top Hotspot Region</span>
                  <strong className="text-sm">{evaluation.hotspot_clustering.metrics?.top_hotspot_location || "—"}</strong>
                </div>
              </div>
            </section>
          )}
        </>
      ) : (
        <StatusBanner
          tone="info"
          title="No Saved Training Run"
          message="Click 'Train & Evaluate Models' to fit Random Forest, Decision Tree, Logistic Regression, and K-Means on this dataset."
        />
      )}
    </div>
  );
}
