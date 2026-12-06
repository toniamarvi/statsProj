import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { Banner } from "../components/Banner";
import { MAX_STARTERS, RosterEditor } from "../components/RosterEditor";
import type { Game, PlayerInput } from "../types";

type Status = "loading" | "ready" | "error";

export function RosterPage() {
  const gameId = Number(useParams().id);
  const navigate = useNavigate();
  const fileInput = useRef<HTMLInputElement>(null);
  const [game, setGame] = useState<Game | null>(null);
  const [players, setPlayers] = useState<PlayerInput[]>([]);
  const [status, setStatus] = useState<Status>("loading");
  const [loadError, setLoadError] = useState("");
  const [notice, setNotice] = useState<{ tone: "info" | "warn" | "error"; text: string } | null>(
    null,
  );
  const [busy, setBusy] = useState("");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const dash = await api.dashboard(gameId);
        if (cancelled) return;
        setGame(dash.game);
        setPlayers(dash.roster);
        setStatus("ready");
        if (dash.game.level === "nba" && dash.roster.length === 0) loadNba();
      } catch (e) {
        if (!cancelled) {
          setLoadError((e as Error).message);
          setStatus("error");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gameId]);

  async function loadNba() {
    setBusy("Loading the roster from NBA.com…");
    setNotice(null);
    try {
      const res = await api.nbaRoster(gameId);
      setPlayers(res.players);
      setNotice({ tone: "info", text: res.message });
    } catch (e) {
      setNotice({ tone: "warn", text: (e as Error).message });
    } finally {
      setBusy("");
    }
  }

  async function importFile(file: File) {
    setBusy(`Reading ${file.name}…`);
    setNotice(null);
    try {
      const res = await api.parseRoster(gameId, file);
      setPlayers(res.players);
      setNotice({
        tone: "info",
        text: res.message || `Imported ${res.players.length} players. Check them, then save.`,
      });
    } catch (e) {
      setNotice({ tone: "error", text: (e as Error).message });
    } finally {
      setBusy("");
    }
  }

  async function save() {
    setBusy("Saving…");
    try {
      await api.saveRoster(gameId, players);
      navigate(`/games/${gameId}`);
    } catch (e) {
      setNotice({ tone: "error", text: (e as Error).message });
      setBusy("");
    }
  }

  // An imported roster (CSV, photo, PDF) can mark more than 5; saving waits until it's fixed.
  const tooManyStarters = players.filter((p) => p.is_starter).length > MAX_STARTERS;

  if (status === "loading") return <p className="muted">Loading roster…</p>;
  if (status === "error" || !game)
    return <Banner tone="error">{loadError || "Couldn't load this game."}</Banner>;

  return (
    <div className="card form">
      <header>
        <h1>{game.opponent} roster</h1>
        <p className="muted">
          Mark the 5 starters: the AI builds one card per starter and tells players apart by jersey
          number. Bench players are optional but help the detailed analysis.
        </p>
      </header>

      <div className="row wrap">
        {game.level === "nba" && (
          <button type="button" className="secondary" disabled={!!busy} onClick={loadNba}>
            Load from NBA.com
          </button>
        )}
        <button
          type="button"
          className="secondary"
          disabled={!!busy}
          onClick={() => fileInput.current?.click()}
        >
          Upload roster (CSV, photo or PDF)
        </button>
        <input
          ref={fileInput}
          type="file"
          hidden
          accept=".csv,.txt,image/png,image/jpeg,image/webp,application/pdf"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) importFile(f);
            e.target.value = "";
          }}
        />
      </div>
      <p className="hint">
        CSV columns: jersey, name, position, starter (yes/no). Photos and PDFs are read by the AI,
        so double-check the result.
      </p>

      {busy && <p className="muted">{busy}</p>}
      {notice && <Banner tone={notice.tone}>{notice.text}</Banner>}

      <RosterEditor players={players} onChange={setPlayers} />

      <footer className="row">
        <button type="button" disabled={!!busy || tooManyStarters} onClick={save}>
          Save roster
        </button>
        <Link to={`/games/${gameId}`} className="muted">
          Skip for now
        </Link>
      </footer>
    </div>
  );
}
