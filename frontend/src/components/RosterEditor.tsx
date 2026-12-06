import { X } from "lucide-react";
import type { PlayerInput } from "../types";

interface Props {
  players: PlayerInput[];
  onChange: (players: PlayerInput[]) => void;
}

export const MAX_STARTERS = 5;

const EMPTY: PlayerInput = { jersey: "", name: "", position: "", is_starter: false };

/** Editable roster table: jersey, name, position, starter checkbox. */
export function RosterEditor({ players, onChange }: Props) {
  const update = (i: number, patch: Partial<PlayerInput>) =>
    onChange(players.map((p, j) => (j === i ? { ...p, ...patch } : p)));
  const starters = players.filter((p) => p.is_starter).length;
  // Once 5 starters are checked, the other boxes lock until one is unchecked.
  const startersFull = starters >= MAX_STARTERS;

  return (
    <div className="roster">
      <table>
        <thead>
          <tr>
            <th className="num">#</th>
            <th>Name</th>
            <th className="pos">Pos</th>
            <th className="starter">Starter</th>
            <th aria-label="Remove" />
          </tr>
        </thead>
        <tbody>
          {players.map((p, i) => (
            <tr key={i}>
              <td>
                <input
                  aria-label="Jersey number"
                  inputMode="numeric"
                  maxLength={4}
                  value={p.jersey}
                  onChange={(e) => update(i, { jersey: e.target.value.replace(/\D/g, "") })}
                />
              </td>
              <td>
                <input
                  aria-label="Name"
                  maxLength={80}
                  value={p.name}
                  placeholder="Player name"
                  onChange={(e) => update(i, { name: e.target.value })}
                />
              </td>
              <td>
                <input
                  aria-label="Position"
                  maxLength={20}
                  value={p.position}
                  onChange={(e) => update(i, { position: e.target.value })}
                />
              </td>
              <td className="starter">
                <input
                  type="checkbox"
                  aria-label={`${p.name || "Player"} is a starter`}
                  checked={p.is_starter}
                  disabled={!p.is_starter && startersFull}
                  title={
                    !p.is_starter && startersFull
                      ? `Only ${MAX_STARTERS} starters. Uncheck one first.`
                      : undefined
                  }
                  onChange={(e) => update(i, { is_starter: e.target.checked })}
                />
              </td>
              <td>
                <button
                  type="button"
                  className="icon"
                  aria-label={`Remove ${p.name || "player"}`}
                  onClick={() => onChange(players.filter((_, j) => j !== i))}
                >
                  <X size={15} />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="row space">
        <button
          type="button"
          className="secondary small"
          disabled={players.length >= 30}
          onClick={() => onChange([...players, { ...EMPTY }])}
        >
          + Add player
        </button>
        {starters > MAX_STARTERS ? (
          <span className="err">
            {starters} starters marked. Uncheck {starters - MAX_STARTERS} to save.
          </span>
        ) : (
          <span className={starters === MAX_STARTERS ? "ok" : "muted"}>
            {starters} of {MAX_STARTERS} starters marked
          </span>
        )}
      </div>
    </div>
  );
}
