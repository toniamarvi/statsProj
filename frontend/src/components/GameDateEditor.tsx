import { useState } from "react";
import { api } from "../api";
import { formatGameDate } from "../dates";
import type { Game } from "../types";

interface Props {
  game: Game;
  onSaved: () => void | Promise<void>;
}

/** Shows the game date, with an inline editor to set or change it. */
export function GameDateEditor({ game, onSaved }: Props) {
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState(game.game_date ?? "");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function save() {
    setSaving(true);
    setError(null);
    try {
      const { opponent, level, nba_team_id, notes } = game;
      await api.updateGame(game.id, { opponent, level, nba_team_id, notes, game_date: value });
      setEditing(false);
      await onSaved();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save the date.");
    } finally {
      setSaving(false);
    }
  }

  if (!editing) {
    return (
      <span className="game-date">
        <strong>{formatGameDate(game.game_date)}</strong>{" "}
        <button
          className="link"
          onClick={() => {
            setValue(game.game_date ?? "");
            setEditing(true);
          }}
        >
          {game.game_date ? "Change" : "Set date"}
        </button>
      </span>
    );
  }
  return (
    <span className="game-date">
      <input type="date" value={value} autoFocus onChange={(e) => setValue(e.target.value)} />
      <button className="small" disabled={!value || saving} onClick={save}>
        {saving ? "Saving…" : "Save"}
      </button>
      <button className="small secondary" disabled={saving} onClick={() => setEditing(false)}>
        Cancel
      </button>
      {error && <span className="error-text">{error}</span>}
    </span>
  );
}
