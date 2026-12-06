import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { TeamSearch } from "../components/TeamSearch";
import { useGames } from "../hooks/games";
import { LEVEL_LABELS, type Level, type NbaTeam } from "../types";

export function NewGame() {
  const navigate = useNavigate();
  const { refresh, rememberGame } = useGames();
  const [level, setLevel] = useState<Level>("nba");
  const [team, setTeam] = useState<NbaTeam | null>(null);
  const [opponent, setOpponent] = useState("");
  const [date, setDate] = useState("");
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const isNba = level === "nba";
  const ready = (isNba ? team !== null : opponent.trim().length > 0) && date !== "";

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      const game = await api.createGame({
        opponent: isNba ? (team?.full_name ?? "") : opponent.trim(),
        level,
        nba_team_id: isNba ? (team?.id ?? null) : null,
        game_date: date,
        notes,
      });
      await refresh();
      rememberGame(game.id);
      navigate(`/games/${game.id}/roster`);
    } catch (err) {
      setError((err as Error).message);
      setSaving(false);
    }
  };

  return (
    <form className="card form narrow" onSubmit={onSubmit}>
      <header>
        <h1>New game</h1>
        <p className="muted">One game per opponent you're preparing for.</p>
      </header>

      <label className="field">
        <span>Level</span>
        <select value={level} onChange={(e) => setLevel(e.target.value as Level)}>
          {Object.entries(LEVEL_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>

      {isNba ? (
        <div className="field">
          <span>Opponent</span>
          <TeamSearch value={team} onChange={setTeam} />
          <p className="hint">
            We'll pull their roster, probable starters and season stats from NBA.com.
          </p>
        </div>
      ) : (
        <label className="field">
          <span>Opponent</span>
          <input
            value={opponent}
            maxLength={120}
            placeholder="e.g. Central High, Team Elite 17U"
            onChange={(e) => setOpponent(e.target.value)}
          />
        </label>
      )}

      <label className="field">
        <span>Game date</span>
        <input type="date" required value={date} onChange={(e) => setDate(e.target.value)} />
      </label>

      <label className="field">
        <span>Notes (optional)</span>
        <textarea
          rows={2}
          maxLength={2000}
          value={notes}
          placeholder="e.g. Away game, they beat us by 12 in December"
          onChange={(e) => setNotes(e.target.value)}
        />
      </label>

      <footer className="row">
        <button type="submit" disabled={!ready || saving}>
          {saving ? "Creating…" : "Create game"}
        </button>
        {error && <span className="err">{error}</span>}
      </footer>
    </form>
  );
}
