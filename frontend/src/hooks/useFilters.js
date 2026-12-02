import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";

const INITIAL_FILTERS = {
  dataset_id: "",
  date_from: "",
  date_to: "",
  location: "",
  severity: "",
  weather: "",
  road_surface: "",
};

export function useFilters() {
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [datasets, setDatasets] = useState([]);
  const [options, setOptions] = useState({
    dataset_id: null,
    total_in_dataset: 0,
    matching_count: 0,
    locations: [],
    severities: [],
    weather_conditions: [],
    road_surfaces: [],
    min_date: null,
    max_date: null,
  });

  const refreshDatasets = useCallback(async () => {
    const list = await api.listDatasets();
    setDatasets(list);
    if (list.length > 0) {
      setFilters((prev) => {
        const exists = list.some((d) => String(d.id) === String(prev.dataset_id));
        return exists ? prev : { ...prev, dataset_id: String(list[0].id) };
      });
    }
    return list;
  }, []);

  useEffect(() => {
    refreshDatasets().catch(() => {});
  }, [refreshDatasets]);

  useEffect(() => {
    if (!filters.dataset_id) return;
    api
      .getFilterOptions(filters)
      .then((opts) => {
        setOptions(opts);
      })
      .catch(() => {});
  }, [JSON.stringify(filters)]); // eslint-disable-line react-hooks/exhaustive-deps

  const updateFilter = useCallback((key, value) => {
    setFilters((prev) => {
      if (key === "dataset_id") {
        return {
          ...INITIAL_FILTERS,
          dataset_id: value,
        };
      }
      return { ...prev, [key]: value };
    });
  }, []);

  const resetFilters = useCallback(() => {
    setFilters((prev) => ({ ...INITIAL_FILTERS, dataset_id: prev.dataset_id }));
  }, []);

  return {
    filters,
    datasets,
    options,
    updateFilter,
    resetFilters,
    refreshDatasets,
  };
}
