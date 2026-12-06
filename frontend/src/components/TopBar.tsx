import { Plus } from "lucide-react";
import { Link, NavLink } from "react-router-dom";
import { useGames } from "../hooks/games";
import { Logo } from "./Logo";
import { GameSelector } from "./GameSelector";

export function TopBar() {
  const { meta } = useGames();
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
        <NavLink to="/my-team" className="button secondary small">
          My Team
        </NavLink>
        <NavLink to="/games/new" className="button small">
          <Plus size={15} /> New game
        </NavLink>
      </nav>
    </header>
  );
}
