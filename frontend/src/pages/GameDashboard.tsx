import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Banner } from "../components/Banner";
import { CardGrid } from "../components/CardGrid";
import { ChatPanel } from "../components/ChatPanel";
import { ClipLog } from "../components/ClipLog";
import { DetailedAnalysis } from "../components/DetailedAnalysis";
import { GameDateEditor } from "../components/GameDateEditor";
import { GamePlanPanel } from "../components/GamePlanPanel";
import { UploadBox } from "../components/UploadBox";
import { useGames } from "../hooks/games";
import { useDashboard } from "../hooks/useDashboard";
import { LEVEL_LABELS, type ActionCardData, type Dashboard } from "../types";

export function GameDashboard() {
  const gameId = Number(useParams().id);
  const { rememberGame, refresh } = useGames();
  const { data, setData, error, reload } = useDashboard(gameId);
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    rememberGame(gameId);
  }, [gameId, rememberGame]);

  if (!data && error) return <Banner tone="error" action={<button onClick={reload}>Try again</button>}>{error}</Banner>;
  if (!data) return <p className="muted">Loading dashboard…</p>;

  const report = data.report.data;
  const building = data.report.status === "running";
  const analyzing = data.clips.some((c) => c.status === "queued" || c.status === "analyzing");

  const run = async (fn: () => Promise<unknown>) => {
    setActionError("");
    try {
      await fn();
      await reload();
    } catch (e) {
      setActionError((e as Error).message);
    }
  };

  const reorder = async (cards: ActionCardData[]) => {
    if (!report) return;
    const previous = data;
    setData({ ...data, report: { ...data.report, data: { ...report, cards } } });
    try {
      await api.saveCardOrder(gameId, cards.map((c) => c.key));
    } catch (e) {
      setData(previous); // roll back
      setActionError((e as Error).message);
    }
  };

  return (
    <div className="dashboard">
      <div className="main-col">
        <Header
          data={data}
          onRebuild={() => run(() => api.rebuildReport(gameId))}
          onGameSaved={async () => {
            await Promise.all([refresh(), reload()]);
          }}
        />
        {error && <Banner tone="warn">Lost connection to the server. Retrying…</Banner>}
        {actionError && <Banner tone="error">{actionError}</Banner>}
        <StatusBanners data={data} gameId={gameId} run={run} />

        {!report && (
          <section className="section">
            {building ? (
              <Banner>Building the scouting report… This can take a minute.</Banner>
            ) : (
              <>
                <UploadBox
                  gameId={gameId}
                  optional={!data.clips_required}
                  onUploaded={reload}
                />
                {!data.clips_required && data.can_build_report && !analyzing && (
                  <div className="row center">
                    <span className="muted">or</span>
                    <button onClick={() => run(() => api.rebuildReport(gameId))}>
                      Build report from NBA stats only
                    </button>
                  </div>
                )}
              </>
            )}
            <ClipLog clips={data.clips} />
          </section>
        )}

        {report && (
          <>
            {report.summary && <p className="summary">{report.summary}</p>}
            <section className="section">
              <div className="section-head">
                <h2>Key analysis</h2>
                <span className="hint">Drag cards to put the most important first.</span>
              </div>
              {report.cards.length ? (
                <CardGrid cards={report.cards} onReorder={reorder} />
              ) : (
                <p className="muted">No key cards yet. Add clips or rebuild the report.</p>
              )}
            </section>
            <DetailedAnalysis data={report} />
            <GamePlanPanel plan={report.game_plan} />
            <section className="section">
              <div className="section-head">
                <h2>Film</h2>
                <span className="hint">
                  {report.clip_count} clip{report.clip_count === 1 ? "" : "s"} analyzed
                  {report.used_nba_stats ? " + NBA season stats" : ""}
                </span>
              </div>
              <UploadBox gameId={gameId} optional={!data.clips_required} compact onUploaded={reload} />
              <ClipLog clips={data.clips} />
            </section>
          </>
        )}
      </div>
      <ChatPanel gameId={gameId} enabled={!!report} onApplied={reload} />
    </div>
  );
}

interface HeaderProps {
  data: Dashboard;
  onRebuild: () => void;
  onGameSaved: () => Promise<void>;
}

function Header({ data, onRebuild, onGameSaved }: HeaderProps) {
  const g = data.game;
  const busy = data.report.status === "running";
  return (
    <header className="game-header">
      <div>
        <h1>{g.opponent}</h1>
        <p className="muted">
          <GameDateEditor key={g.id} game={g} onSaved={onGameSaved} />
          {` · ${LEVEL_LABELS[g.level]} · ${data.roster.length} players on roster`}
        </p>
      </div>
      <div className="row">
        <Link className="button secondary small" to={`/games/${g.id}/roster`}>
          Edit roster
        </Link>
        {data.report.data && (
          <button
            className="secondary small"
            disabled={busy || !data.can_build_report}
            onClick={onRebuild}
            title="Rebuild using all clips, stats, the roster and your My Team profile"
          >
            {busy ? "Rebuilding…" : "Rebuild report"}
          </button>
        )}
      </div>
    </header>
  );
}

interface BannerProps {
  data: Dashboard;
  gameId: number;
  run: (fn: () => Promise<unknown>) => void;
}

function StatusBanners({ data, gameId, run }: BannerProps) {
  const stats = data.nba_stats;
  const analyzing = data.clips.filter((c) => c.status === "queued" || c.status === "analyzing");
  return (
    <>
      {data.needs_roster && (
        <Banner
          tone="warn"
          action={
            <Link className="button small" to={`/games/${gameId}/roster`}>
              Add roster
            </Link>
          }
        >
          No starters are marked. Upload or enter the roster and mark the 5 starters so the AI can
          build a card for each one.
        </Banner>
      )}
      {stats?.status === "running" && <Banner>Loading season stats from NBA.com…</Banner>}
      {stats?.status === "failed" && (
        <Banner
          tone="warn"
          action={
            <button className="small" onClick={() => run(() => api.refreshNbaStats(gameId))}>
              Retry
            </button>
          }
        >
          {stats.error} Clips still work without them.
        </Banner>
      )}
      {analyzing.length > 0 && (
        <Banner>
          Analyzing {analyzing.length} clip{analyzing.length === 1 ? "" : "s"}… The report updates
          when they're done.
        </Banner>
      )}
      {data.report.status === "running" && data.report.data && (
        <Banner>Updating the scouting report…</Banner>
      )}
      {data.report.status === "failed" && (
        <Banner tone="error">
          Couldn't build the report: {data.report.error}
          {data.report.data ? " Showing the previous version." : ""}
        </Banner>
      )}
    </>
  );
}
