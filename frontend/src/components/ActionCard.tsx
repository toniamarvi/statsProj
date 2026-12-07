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

/** Older reports have no plain fields: at least drop stat asides like "(13.1 APG)". */
function dropStats(text: string): string {
  return text.replace(/\s*\([^)]*\d[^)]*\)/g, "").trim();
}

function formatTime(sec: number): string {
  const s = Math.max(0, Math.round(sec));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

interface Props {
  card: ActionCardData;
  dragHandle?: React.ReactNode;
}

/**
 * The face says who and the plain conclusion ("Ward drives left"), then how to stop it.
 * Every number, the coach's detailed read and the sources sit behind "Details".
 */
export function ActionCard({ card, dragHandle }: Props) {
  const [open, setOpen] = useState(false);
  const isPlayer = card.kind === "starter" || card.kind === "bench";
  const name = isPlayer && card.player ? card.player : card.title;
  const headline = card.headline || card.simple || dropStats(card.tendency || card.action);
  const tendencies = card.key_tendencies?.length ? card.key_tendencies : [];
  const counter = card.simple_counter || card.counter;
  const plain = headline !== card.action || counter !== card.counter;
  return (
    <article className={`action-card ${card.kind}`}>
      <header>
        <div>
          <span className="kind">{KIND_LABEL[card.kind]}</span>
          <h3>{name}</h3>
        </div>
        {dragHandle}
      </header>
      <p className="card-headline">{headline}</p>
      {tendencies.length > 0 && (
        <ul className="card-tendencies">
          {tendencies.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
      )}
      <div className="card-counter">
        <span>How to stop it</span>
        <p>{counter}</p>
      </div>
      <div className="card-meter">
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
          <dt>How often</dt>
          <dd className="card-often">
            <Meter seen={card.seen} of={card.opportunities} />
          </dd>
          {isPlayer && !name.includes(card.title) && (
            <>
              <dt>Role</dt>
              <dd>{card.title}</dd>
            </>
          )}
          {plain && (
            <>
              <dt>The play</dt>
              <dd>{card.action}</dd>
            </>
          )}
          {card.tendency && (
            <>
              <dt>Tendency</dt>
              <dd>{card.tendency}</dd>
            </>
          )}
          {plain && (
            <>
              <dt>Coach's counter</dt>
              <dd>{card.counter}</dd>
            </>
          )}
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
        Seen in {seen} of {of} possessions
      </span>
    </>
  );
}
