import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api";
import type { Dashboard } from "../types";

const POLL_MS = 2500;

/** Loads a game's dashboard and keeps polling while clips, stats or the report are in progress. */
export function useDashboard(gameId: number) {
  const [data, setData] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");
  const timer = useRef<number | undefined>(undefined);

  const load = useCallback(async () => {
    window.clearTimeout(timer.current);
    try {
      const dash = await api.dashboard(gameId);
      setData(dash);
      setError("");
      if (dash.busy) timer.current = window.setTimeout(load, POLL_MS);
    } catch (e) {
      setError((e as Error).message);
      // keep the last good dashboard on screen and retry quietly
      timer.current = window.setTimeout(load, POLL_MS * 4);
    }
  }, [gameId]);

  useEffect(() => {
    setData(null);
    load();
    return () => window.clearTimeout(timer.current);
  }, [load]);

  return { data, setData, error, reload: load };
}
