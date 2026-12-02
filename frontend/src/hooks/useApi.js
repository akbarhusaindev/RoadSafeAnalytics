import { useCallback, useEffect, useRef, useState } from "react";

export function useApi(fetcher, deps = [], immediate = true) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(immediate);
  const [error, setError] = useState(null);
  const requestIdRef = useRef(0);

  const execute = useCallback(async (...args) => {
    const reqId = ++requestIdRef.current;
    setLoading(true);
    setError(null);
    try {
      const result = await fetcher(...args);
      if (reqId === requestIdRef.current) {
        setData(result);
      }
      return result;
    } catch (err) {
      if (reqId === requestIdRef.current) {
        setError(err?.message || "Failed to load data");
      }
      return null;
    } finally {
      if (reqId === requestIdRef.current) {
        setLoading(false);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    if (immediate) {
      execute();
    }
  }, [execute, immediate]);

  return { data, loading, error, refetch: execute, setData };
}
