import { Link, Navigate } from "react-router-dom";
import { Banner } from "../components/Banner";
import { useGames } from "../hooks/games";

/** Opens the last game you looked at, or explains how to start. */
export function Home() {
  const { games, status, error, lastGameId, refresh } = useGames();

  if (status === "loading") return <p className="muted">Loading…</p>;
  if (status === "error")
    return (
      <Banner tone="error" action={<button onClick={refresh}>Try again</button>}>
        {error}
      </Banner>
    );
  const last = games.find((g) => g.id === lastGameId) ?? games[0];
  if (last) return <Navigate to={`/games/${last.id}`} replace />;

  return (
    <div className="card empty">
      <h1>Scout your next opponent</h1>
      <p className="muted">
        Create a game for the team you're playing, upload some film, and the AI builds a scouting
        report and game plan.
      </p>
      <div className="row">
        <Link className="button" to="/games/new">
          New game
        </Link>
        <Link className="button secondary" to="/my-team">
          Set up My Team
        </Link>
      </div>
    </div>
  );
}
