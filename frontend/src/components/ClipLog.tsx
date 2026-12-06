import type { Clip } from "../types";

const STATUS_LABEL: Record<Clip["status"], string> = {
  queued: "Waiting",
  analyzing: "Analyzing…",
  done: "Done",
  failed: "Failed",
};

export function ClipLog({ clips }: { clips: Clip[] }) {
  if (!clips.length) return null;
  return (
    <ul className="clip-log">
      {clips.map((c) => (
        <li key={c.id}>
          <span className={`status ${c.status}`}>{STATUS_LABEL[c.status]}</span>
          <div>
            <strong>{c.filename}</strong>
            {c.duration_sec != null && (
              <span className="muted"> · {Math.round(c.duration_sec)}s</span>
            )}
            {c.status === "done" && <p className="muted">{c.summary}</p>}
            {c.status === "failed" && <p className="err">{c.error}</p>}
          </div>
        </li>
      ))}
    </ul>
  );
}
