import { ChevronDown } from "lucide-react";
import { useState } from "react";
import type { ActionCardData } from "../types";
import { ConfidenceBadge } from "./ConfidenceBadge";

const KIND_LABEL: Record<ActionCardData["kind"], string> = {
  team: "Vs. your style",
  starter: "Starter",
  bench: "Bench",
  action: "Team action",
};

const METER_MAX = 12;

function formatTime(sec: number): string {
  const s = Math.max(0, Math.round(sec));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

interface Props {
  card: ActionCardData;
  dragHandle?: React.ReactNode;
}

/**
 * The play and the counter up front, how often as a bar, evidence as frames.
 * The tendency and sources sit behind "Details" so the dashboard stays light.
 */
export function ActionCard({ card, dragHandle }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <article className={`action-card ${card.kind}`}>
      <header>
        <div>
          <span className="kind">{KIND_LABEL[card.kind]}</span>
          <h3>{card.title}</h3>
        </div>
        {dragHandle}
      </header>
      <p className="card-action">{card.action}</p>
      <div className="card-counter">
        <span>Counter</span>
        <p>{card.counter}</p>
      </div>
      <div className="card-meter">
        <Meter seen={card.seen} of={card.opportunities} />
        <ConfidenceBadge level={card.confidence} />
      </div>
      {card.evidence.some((e) => e.frame_url) && (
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
      <button
        type="button"
        className={open ? "card-more open" : "card-more"}
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        Details <ChevronDown size={14} />
      </button>
      {open && (
        <dl className="card-details">
          <dt>Tendency</dt>
          <dd>{card.tendency}</dd>
          {card.sources && (
            <>
              <dt>Evidence</dt>
              <dd>{card.sources}</dd>
            </>
          )}
        </dl>
      )}
    </article>
  );
}

/** "Seen 4 of 6" as filled ticks. */
function Meter({ seen, of }: { seen: number | null; of: number | null }) {
  if (seen == null || !of) return <span className="meter-label">Not counted</span>;
  const ticks = Math.min(of, METER_MAX);
  const filled = Math.round((seen / of) * ticks);
  return (
    <>
      <span className="meter" role="img" aria-label={`Seen in ${seen} of ${of} possessions`}>
        {Array.from({ length: ticks }, (_, i) => (
          <i key={i} className={i < filled ? "on" : ""} />
        ))}
      </span>
      <span className="meter-label">
        {seen}/{of}
      </span>
    </>
  );
}
