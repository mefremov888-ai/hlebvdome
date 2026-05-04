"use client";
import { useCallback, useEffect, useState } from "react";

export function useAsync<T>(fetcher: () => Promise<T>, deps: any[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(() => { setLoading(true); fetcher().then(setData).catch(e => setError(e.message)).finally(() => setLoading(false)); }, deps);
  useEffect(load, [load]);
  return { data, loading, error, refetch: load };
}

export function useDebounce<T>(value: T, delay = 300): T {
  const [d, setD] = useState(value);
  useEffect(() => { const t = setTimeout(() => setD(value), delay); return () => clearTimeout(t); }, [value, delay]);
  return d;
}
