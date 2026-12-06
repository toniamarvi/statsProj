import { useMatch, useNavigate } from "react-router-dom";
import { useGames } from "../hooks/games";
import { LEVEL_LABELS } from "../types";

function formatDate(iso: string | null): string {
  if (!iso) return "";
  return new Date(`${iso}T00:00:00`).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}

/** The "which game am I prepping for" switcher in the top bar. */
export function GameSelector() {
  const { games, status } = useGames();
  const navigate = useNavigate();
  const match = useMatch("/games/:id/*");
  const current = match?.params.id ?? "";

  if (status === "loading") {
    return <select className="game-select" disabled aria-label="Select game"><option>Loading…</option></select>;
  }

  return (
    <select
      className="game-select"
      aria-label="Select game"
      value={current && current !== "new" ? current : ""}
      onChange={(e) => navigate(e.target.value === "new" ? "/games/new" : `/games/${e.target.value}`)}
    >
      <option value="" disabled>
        {games.length ? "Select a game…" : "No games yet"}
      </option>
      {games.map((g) => (
        <option key={g.id} value={g.id}>
          {g.opponent}
          {g.game_date ? ` · ${formatDate(g.game_date)}` : ""} ({LEVEL_LABELS[g.level]})
        </option>
      ))}
      <option value="new">+ New game</option>
    </select>
  );
}
