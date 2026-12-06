import { useState } from "react";
import type { PlayerReport, ReportData } from "../types";
import { ActionCard } from "./ActionCard";

function PlayerReportCard({ report }: { report: PlayerReport }) {
  const rows: [string, string][] = [
    ["Role", report.role],
    ["Favorite spots", report.favorite_spots],
    ["Strong hand", report.strong_hand],
    ["Shot profile", report.shot_profile],
    ["How to guard", report.how_to_guard],
  ];
  return (
    <article className="player-report">
      <h4>{report.player}</h4>
      <dl>
        {rows
          .filter(([, v]) => v)
          .map(([k, v]) => (
            <div key={k}>
              <dt>{k}</dt>
              <dd>{v}</dd>
            </div>
          ))}
      </dl>
    </article>
  );
}

function List({ title, items }: { title: string; items: string[] }) {
  if (!items.length) return null;
  return (
    <div>
      <h4>{title}</h4>
      <ul className="bullets">
        {items.map((i) => (
          <li key={i}>{i}</li>
        ))}
      </ul>
    </div>
  );
}

/** Deeper dive, collapsed by default. Bench players stay hidden until the coach asks. */
export function DetailedAnalysis({ data }: { data: ReportData }) {
  const [open, setOpen] = useState(false);
  const [showBench, setShowBench] = useState(false);
  const benchCount = new Set([
    ...data.bench_cards.map((c) => c.player),
    ...data.bench_reports.map((r) => r.player),
  ]).size;
  const t = data.team_tendencies;

  return (
    <section className="section">
      <div className="section-head">
        <h2>Detailed analysis</h2>
        <button type="button" className="secondary small" onClick={() => setOpen(!open)}>
          {open ? "Hide" : "Show detailed analysis"}
        </button>
      </div>
      {open && (
        <div className="detailed">
          {data.starter_reports.length > 0 && (
            <>
              <h3>Starters</h3>
              <div className="report-grid">
                {data.starter_reports.map((r) => (
                  <PlayerReportCard key={r.player} report={r} />
                ))}
              </div>
            </>
          )}

          <h3>Team tendencies</h3>
          <div className="tendencies">
            <List title="Sets" items={t.sets} />
            <List title="Defenses they play" items={t.defenses} />
            {t.pace && (
              <div>
                <h4>Pace</h4>
                <p>{t.pace}</p>
              </div>
            )}
            {t.transition && (
              <div>
                <h4>Transition</h4>
                <p>{t.transition}</p>
              </div>
            )}
            <List title="Other" items={t.other} />
          </div>

          {data.matchup_adjustments.length > 0 && (
            <>
              <h3>How they'll adjust to you</h3>
              <ul className="bullets">
                {data.matchup_adjustments.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            </>
          )}

          {benchCount > 0 && !showBench && (
            <div className="bench-prompt">
              <p>
                The AI also found tendencies for {benchCount} bench player
                {benchCount === 1 ? "" : "s"}. Show them?
              </p>
              <button type="button" className="secondary small" onClick={() => setShowBench(true)}>
                Show bench players
              </button>
            </div>
          )}
          {showBench && (
            <>
              <h3>Bench and rotation</h3>
              <div className="card-grid">
                {data.bench_cards.map((c) => (
                  <ActionCard key={c.key} card={c} />
                ))}
              </div>
              <div className="report-grid">
                {data.bench_reports.map((r) => (
                  <PlayerReportCard key={r.player} report={r} />
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </section>
  );
}
