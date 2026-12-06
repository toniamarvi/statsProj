import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api } from "../api";
import type { Game, Meta } from "../types";

const LAST_GAME_KEY = "statsproj:lastGame";

interface GamesState {
  games: Game[];
  status: "loading" | "ready" | "error";
  error: string;
  meta: Meta | null;
  refresh: () => Promise<void>;
  lastGameId: number | null;
  rememberGame: (id: number) => void;
}

const GamesContext = createContext<GamesState | null>(null);

export function GamesProvider({ children }: { children: ReactNode }) {
  const [games, setGames] = useState<Game[]>([]);
  const [status, setStatus] = useState<GamesState["status"]>("loading");
  const [error, setError] = useState("");
  const [meta, setMeta] = useState<Meta | null>(null);
  const [lastGameId, setLastGameId] = useState<number | null>(() => {
    const saved = Number(localStorage.getItem(LAST_GAME_KEY));
    return Number.isFinite(saved) && saved > 0 ? saved : null;
  });

  const refresh = useCallback(async () => {
    try {
      setGames(await api.listGames());
      setStatus("ready");
      setError("");
    } catch (e) {
      setError((e as Error).message);
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    refresh();
    api.meta().then(setMeta, () => setMeta(null));
  }, [refresh]);

  const rememberGame = useCallback((id: number) => {
    localStorage.setItem(LAST_GAME_KEY, String(id));
    setLastGameId(id);
  }, []);

  return (
    <GamesContext.Provider
      value={{ games, status, error, meta, refresh, lastGameId, rememberGame }}
    >
      {children}
    </GamesContext.Provider>
  );
}

export function useGames(): GamesState {
  const ctx = useContext(GamesContext);
  if (!ctx) throw new Error("useGames must be used inside GamesProvider");
  return ctx;
}
