"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "./api";

export function useApi(path) {
  const [state, setState] = useState({ path: null, data: undefined, error: null });
  const [version, setVersion] = useState(0);

  useEffect(() => {
    if (!path) return;
    let cancelled = false;
    api(path).then(
      (data) => !cancelled && setState({ path, data, error: null }),
      (error) => !cancelled && setState({ path, data: undefined, error }),
    );
    return () => {
      cancelled = true;
    };
  }, [path, version]);

  const reload = useCallback(() => setVersion((v) => v + 1), []);
  const current = state.path === path;
  return {
    data: current ? state.data : undefined,
    error: current ? state.error : null,
    loading: Boolean(path) && !current,
    reload,
  };
}
