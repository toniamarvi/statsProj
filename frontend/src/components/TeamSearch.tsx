import { useEffect, useState } from "react";
import { api } from "../api";
import type { NbaTeam } from "../types";

interface Props {
  value: NbaTeam | null;
  onChange: (team: NbaTeam | null) => void;
}

/** Type-ahead over the 30 NBA teams (works offline; the list ships with the backend). */
export function TeamSearch({ value, onChange }: Props) {
  const [query, setQuery] = useState("");
  const [teams, setTeams] = useState<NbaTeam[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const t = window.setTimeout(() => {
      api.nbaTeams(query).then(
        (r) => {
          setTeams(r);
          setError("");
        },
        (e: Error) => setError(e.message),
      );
    }, 150);
    return () => window.clearTimeout(t);
  }, [query]);

  if (value) {
    return (
      <div className="row">
        <strong>{value.full_name}</strong>
        <button type="button" className="secondary small" onClick={() => onChange(null)}>
          Change
        </button>
      </div>
    );
  }

  return (
    <div className="team-search">
      <input
        autoFocus
        value={query}
        placeholder="Search: Cavaliers, Warriors, BOS…"
        onChange={(e) => setQuery(e.target.value)}
      />
      {error && <p className="err">{error}</p>}
      <ul className="team-list" role="listbox">
        {teams.slice(0, 8).map((t) => (
          <li key={t.id}>
            <button type="button" className="link" onClick={() => onChange(t)}>
              {t.full_name} <span className="muted">{t.abbreviation}</span>
            </button>
          </li>
        ))}
        {!teams.length && !error && <li className="muted">No team matches “{query}”.</li>}
      </ul>
    </div>
  );
}
