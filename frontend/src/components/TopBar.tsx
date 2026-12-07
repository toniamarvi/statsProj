import { Plus } from "lucide-react";
import { Link, NavLink, useMatch } from "react-router-dom";
import { useGames } from "../hooks/games";
import { Logo } from "./Logo";
import { GameSelector } from "./GameSelector";

export function TopBar() {
  const { meta, games, lastGameId } = useGames();
  const match = useMatch("/games/:id/*");
  const routeId = match && match.params.id !== "new" ? Number(match.params.id) : null;
  const simGame = routeId ?? games.find((g) => g.id === lastGameId)?.id ?? games[0]?.id;
  return (
    <header className="topbar">
      <Link to="/app" className="brand" aria-label="stats.io home">
        <Logo />
      </Link>
      <GameSelector />
      {meta?.ai_mode === "demo" && (
        <span
          className="pill warn"
          title="No GEMINI_API_KEY is set, so the AI returns sample analysis. Add a key in backend/.env."
        >
          Demo mode
        </span>
      )}
      <nav>
        {simGame != null && (
          <NavLink to={`/games/${simGame}/simulate`} className="button small">
            Live Simulation
          </NavLink>
        )}
        <NavLink to="/my-team" className="button small">
          My Team
        </NavLink>
        <NavLink to="/games/new" className="button small">
          <Plus size={15} /> New game
        </NavLink>
      </nav>
    </header>
  );
}
