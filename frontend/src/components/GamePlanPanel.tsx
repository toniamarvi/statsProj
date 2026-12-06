import type { GamePlan } from "../types";

export function GamePlanView({ plan }: { plan: GamePlan }) {
  return (
    <div className="plan">
      <div>
        <h3>Defense</h3>
        <ol>
          {plan.defensive_keys.map((k) => (
            <li key={k}>{k}</li>
          ))}
        </ol>
      </div>
      <div>
        <h3>Offense</h3>
        <ol>
          {plan.offensive_keys.map((k) => (
            <li key={k}>{k}</li>
          ))}
        </ol>
      </div>
      {plan.matchups.length > 0 && (
        <div className="matchups">
          <h3>Matchups</h3>
          <ul>
            {plan.matchups.map((m) => (
              <li key={m.opponent_player}>
                <strong>{m.opponent_player}:</strong> {m.assignment}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export function GamePlanPanel({ plan }: { plan: GamePlan }) {
  return (
    <section className="section">
      <div className="section-head">
        <h2>Game plan</h2>
        <span className="hint">Ask the assistant coach to change it.</span>
      </div>
      <GamePlanView plan={plan} />
    </section>
  );
}
