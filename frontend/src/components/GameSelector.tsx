import { useMatch, useNavigate } from "react-router-dom";
import { useGames } from "../hooks/games";
import { formatGameDate } from "../dates";
import { LEVEL_LABELS } from "../types";


/** The "which game am I prepping for" switcher in the top bar. */
export function GameSelector() {
  const { games, status } = useGames();
  const navigate = useNavigate();
  const match = useMatch("/games/:id/*");
  const inSim = useMatch("/games/:id/simulate") !== null;
  const current = match?.params.id ?? "";

  if (status === "loading") {
    return <select className="game-select" disabled aria-label="Select game"><option>Loading…</option></select>;
  }

  return (
    <select
      className="game-select"
      aria-label="Select game"
      value={current && current !== "new" ? current : ""}
      onChange={(e) =>
        navigate(
          e.target.value === "new"
            ? "/games/new"
            : `/games/${e.target.value}${inSim ? "/simulate" : ""}`,
        )
      }
    >
      <option value="" disabled>
        {games.length ? "Select a game…" : "No games yet"}
      </option>
      {games.map((g) => (
        <option key={g.id} value={g.id}>
          {formatGameDate(g.game_date)} · {g.opponent} ({LEVEL_LABELS[g.level]})
        </option>
      ))}
      <option value="new">+ New game</option>
    </select>
  );
}
