import { Link } from "react-router-dom";

/** Placeholder until feature 2 (Games) lands. */
export function Dashboard() {
  return (
    <div className="card empty">
      <h1>No games yet</h1>
      <p className="muted">
        Games, clip upload and the scouting dashboard are coming next. Start by describing your own
        team so the AI can tailor its analysis.
      </p>
      <Link className="button" to="/my-team">
        Set up My Team
      </Link>
    </div>
  );
}
