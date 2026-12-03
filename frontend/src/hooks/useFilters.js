import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../services/api";

const INITIAL_FILTERS = {
  dataset_id: "",
  year: "",
  date_from: "",
  date_to: "",
  location: "",
  severity: "",
  weather: "",
  road_surface: "",
};

const EMPTY_OPTIONS = {
  dataset_id: null,
  total_in_dataset: 0,
  matching_count: 0,
  years: [],
  locations: [],
  severities: [],
  weather_conditions: [],
  road_surfaces: [],
  min_date: null,
  max_date: null,
};

export function useFilters() {
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [datasets, setDatasets] = useState([]);
  const [autoNotice, setAutoNotice] = useState("");
  const lastChangedKeyRef = useRef(null);
  const [options, setOptions] = useState(EMPTY_OPTIONS);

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
    let cancelled = false;
    api
      .getFilterOptions(filters)
      .then((opts) => {
        if (cancelled) return;
        setOptions(opts);

        // If changing location/year left an incompatible secondary filter with 0 rows, auto-clear it
        const changedKey = lastChangedKeyRef.current;
        if (
          opts.matching_count === 0 &&
          opts.total_in_dataset > 0 &&
          (changedKey === "location" || changedKey === "year" || changedKey === "date_from" || changedKey === "date_to")
        ) {
          const hasSecondary = Boolean(filters.severity || filters.weather || filters.road_surface);
          if (hasSecondary) {
            lastChangedKeyRef.current = null;
            setAutoNotice(
              "Adjusted incompatible secondary filters (severity/weather/road) for the selected region or period."
            );
            setFilters((prev) => ({
              ...prev,
              severity: "",
              weather: "",
              road_surface: "",
            }));
          }
        }
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [JSON.stringify(filters)]); // eslint-disable-line react-hooks/exhaustive-deps

  const updateFilter = useCallback((key, value) => {
    lastChangedKeyRef.current = key;
    setAutoNotice("");
    if (key === "dataset_id") {
      setOptions(EMPTY_OPTIONS);
    }
    setFilters((prev) => {
      if (key === "dataset_id") {
        return {
          ...INITIAL_FILTERS,
          dataset_id: value,
        };
      }
      if (key === "year") {
        return {
          ...prev,
          year: value,
          date_from: "",
          date_to: "",
        };
      }
      return { ...prev, [key]: value };
    });
  }, []);

  const resetFilters = useCallback(() => {
    lastChangedKeyRef.current = null;
    setAutoNotice("");
    setFilters((prev) => ({ ...INITIAL_FILTERS, dataset_id: prev.dataset_id }));
  }, []);

  return {
    filters,
    datasets,
    options,
    autoNotice,
    updateFilter,
    resetFilters,
    refreshDatasets,
  };
}
