import type { ActionCardData } from "../types";
import { ConfidenceBadge } from "./ConfidenceBadge";

const KIND_LABEL: Record<ActionCardData["kind"], string> = {
  team: "Vs. your style",
  starter: "Starter",
  bench: "Bench",
  action: "Team action",
};

function formatTime(sec: number): string {
  const s = Math.max(0, Math.round(sec));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

interface Props {
  card: ActionCardData;
  dragHandle?: React.ReactNode;
}

/** Action → Tendency → Counter → Evidence. Reused for key, starter and bench cards. */
export function ActionCard({ card, dragHandle }: Props) {
  return (
    <article className={`action-card ${card.kind}`}>
      <header>
        <div>
          <span className="kind">{KIND_LABEL[card.kind]}</span>
          <h3>{card.title}</h3>
        </div>
        {dragHandle}
      </header>
      <dl>
        <dt>Action</dt>
        <dd>{card.action}</dd>
        <dt>Tendency</dt>
        <dd>{card.tendency}</dd>
        <dt>Counter</dt>
        <dd className="counter">{card.counter}</dd>
      </dl>
      <footer>
        <div className="meta">
          {card.seen != null && card.opportunities != null && (
            <span className="seen">
              Seen in {card.seen} of {card.opportunities} possessions
            </span>
          )}
          <ConfidenceBadge level={card.confidence} />
        </div>
        {card.sources && <p className="hint">Evidence: {card.sources}</p>}
        {card.evidence.length > 0 && (
          <div className="frames">
            {card.evidence.map((e, i) =>
              e.frame_url ? (
                <a key={i} href={e.frame_url} target="_blank" rel="noreferrer" title={e.note}>
                  <img src={e.frame_url} alt={e.note || "Evidence frame"} loading="lazy" />
                  <span>
                    Clip {e.clip_id} · {formatTime(e.timestamp_sec)}
                  </span>
                </a>
              ) : null,
            )}
          </div>
        )}
      </footer>
    </article>
  );
}
