import { BarChart3, Film } from "lucide-react";
import type { Dashboard } from "../types";
import { Banner } from "./Banner";
import { ClipLog } from "./ClipLog";
import { UploadBox } from "./UploadBox";

interface Props {
  data: Dashboard;
  gameId: number;
  onUploaded: () => void;
  onBuildFromStats: () => void;
}

/** Shown before a report exists: choose to build from NBA stats only, or from stats plus clips. */
export function BuildPanel({ data, gameId, onUploaded, onBuildFromStats }: Props) {
  const building = data.report.status === "running";
  const analyzing = data.clips.some((c) => c.status === "queued" || c.status === "analyzing");
  const statsOnly = !data.clips_required;

  if (building) {
    return (
      <section className="section build-panel">
        <Banner>Building the scouting report… This can take a minute.</Banner>
        <ClipLog clips={data.clips} />
      </section>
    );
  }

  return (
    <section className="section build-panel">
      <div className="build-head">
        <h2>Build the scouting report</h2>
        <p className="muted">
          {statsOnly
            ? "Choose what stats.io should use. You can add clips later and rebuild."
            : "Upload clips of the opponent. The report builds as soon as they're analyzed."}
        </p>
      </div>
      {statsOnly ? (
        <div className="build-options">
          <div className="build-option">
            <BarChart3 size={20} />
            <h3>NBA stats only</h3>
            <p className="muted">
              Season stats, play types and lineups pulled from NBA.com. Fastest, but there's no film
              behind the findings.
            </p>
            <button
              className="secondary"
              disabled={!data.can_build_report || analyzing}
              onClick={onBuildFromStats}
            >
              Build from stats
            </button>
            {!data.can_build_report && (
              <p className="hint">
                {data.nba_stats?.status === "failed"
                  ? "NBA stats couldn't be loaded. Use Retry above, or upload clips."
                  : "Available once the NBA stats finish loading."}
              </p>
            )}
          </div>
          <div className="build-option recommended">
            <Film size={20} />
            <h3>
              Stats + film clips <span className="tag">Recommended</span>
            </h3>
            <p className="muted">
              Highly recommended for the most accurate analysis. Every finding comes with frames from
              your clips.
            </p>
            <UploadBox gameId={gameId} optional bare onUploaded={onUploaded} />
          </div>
        </div>
      ) : (
        <UploadBox gameId={gameId} optional={false} onUploaded={onUploaded} />
      )}
      <ClipLog clips={data.clips} />
    </section>
  );
}
