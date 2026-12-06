import type { Confidence } from "../types";

const TIPS: Record<Confidence, string> = {
  high: "Seen repeatedly on film and/or backed by season stats",
  medium: "Seen a few times; worth planning for",
  low: "Thin evidence, e.g. one clip. Treat as a hunch",
};

export function ConfidenceBadge({ level }: { level: Confidence }) {
  return (
    <span className={`confidence ${level}`} title={TIPS[level]}>
      {level} confidence
    </span>
  );
}
