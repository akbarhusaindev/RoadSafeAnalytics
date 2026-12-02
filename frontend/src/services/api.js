import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL || "";

export const apiClient = axios.create({
  baseURL,
  timeout: 60000,
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail =
      error?.response?.data?.detail ||
      error?.message ||
      "An unexpected API error occurred.";
    return Promise.reject(new Error(typeof detail === "string" ? detail : JSON.stringify(detail)));
  }
);

function cleanParams(params = {}) {
  const cleaned = {};
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") {
      cleaned[k] = v;
    }
  });
  return cleaned;
}

export const api = {
  // Datasets
  listDatasets: () => apiClient.get("/api/datasets").then((r) => r.data),
  listSampleCatalog: () => apiClient.get("/api/datasets/samples").then((r) => r.data),
  getFilterOptions: (filtersOrId) => {
    const params =
      typeof filtersOrId === "object" && filtersOrId !== null
        ? filtersOrId
        : { dataset_id: filtersOrId };
    return apiClient
      .get("/api/datasets/filters", { params: cleanParams(params) })
      .then((r) => r.data);
  },
  previewDataset: (file) => {
    const form = new FormData();
    form.append("file", file);
    return apiClient.post("/api/datasets/preview", form).then((r) => r.data);
  },
  uploadDataset: ({ file, name, sourceDescription, columnMapping }) => {
    const form = new FormData();
    form.append("file", file);
    if (name) form.append("name", name);
    if (sourceDescription) form.append("source_description", sourceDescription);
    if (columnMapping) form.append("column_mapping", JSON.stringify(columnMapping));
    return apiClient.post("/api/datasets/upload", form).then((r) => r.data);
  },
  loadSampleDataset: (country = "all") =>
    apiClient
      .post("/api/datasets/load-sample", null, { params: cleanParams({ country }) })
      .then((r) => r.data),
  deleteDataset: (id) => apiClient.delete(`/api/datasets/${id}`),

  // Dashboard & Records
  getDashboardSummary: (filters) =>
    apiClient.get("/api/dashboard/summary", { params: cleanParams(filters) }).then((r) => r.data),
  getAccidents: (params) =>
    apiClient.get("/api/accidents", { params: cleanParams(params) }).then((r) => r.data),

  // Analytical endpoints
  getTimeAnalysis: (filters) =>
    apiClient.get("/api/analysis/time", { params: cleanParams(filters) }).then((r) => r.data),
  getLocationAnalysis: (filters) =>
    apiClient.get("/api/analysis/location", { params: cleanParams(filters) }).then((r) => r.data),
  getSeverityAnalysis: (filters) =>
    apiClient.get("/api/analysis/severity", { params: cleanParams(filters) }).then((r) => r.data),
  getWeatherAnalysis: (filters) =>
    apiClient.get("/api/analysis/weather", { params: cleanParams(filters) }).then((r) => r.data),

  // Hotspots & Risk
  getHotspots: (params) =>
    apiClient.get("/api/hotspots", { params: cleanParams(params) }).then((r) => r.data),
  getRiskAssessment: (filters) =>
    apiClient.get("/api/risk-assessment", { params: cleanParams(filters) }).then((r) => r.data),

  // Machine Learning
  trainModels: (payload) => apiClient.post("/api/ml/train", payload).then((r) => r.data),
  getMlEvaluation: (datasetId) =>
    apiClient
      .get("/api/ml/evaluation", { params: cleanParams({ dataset_id: datasetId }) })
      .then((r) => r.data),
  predictSeverity: (payload) => apiClient.post("/api/ml/predict", payload).then((r) => r.data),

  // Reports
  exportReportUrl: (filters, format = "csv") => {
    const params = new URLSearchParams(cleanParams({ ...filters, format }));
    return `${baseURL}/api/reports/export?${params.toString()}`;
  },
};
