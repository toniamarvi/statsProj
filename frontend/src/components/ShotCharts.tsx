import type { ShotChart, ShotZone } from "../types";

/* Half court, 10 units = 1 ft, basket at (250, 52), baseline at the top. */
const B = { x: 250, y: 52 };
const ARC_R = 237.5;
const CORNER_Y = 141.5; // where the corner three meets the arc
const INSIDE_ARC = `M30 0 L30 ${CORNER_Y} A${ARC_R} ${ARC_R} 0 0 0 470 ${CORNER_Y} L470 0 Z`;
const LEFT = `${B.x},${B.y} 165,470 -10,470 -10,-10 ${B.x},-10`;
const CENTER = `${B.x},${B.y} 165,470 335,470`;
const RIGHT = `${B.x},${B.y} 335,470 510,470 510,-10 ${B.x},-10`;

const LABEL_AT: Record<string, [number, number]> = {
  rim: [250, 78],
  paint: [250, 150],
  mid_left: [100, 120],
  mid_center: [250, 245],
  mid_right: [400, 120],
  corner3_left: [6, 172],
  wing3_left: [62, 315],
  top3: [250, 400],
  wing3_right: [438, 315],
  corner3_right: [494, 172],
};

export function ShotCharts({ charts }: { charts: ShotChart[] }) {
  if (!charts.length) return null;
  return (
    <section className="section">
      <div className="section-head">
        <h2>Shot charts</h2>
        <span className="hint">Starters · darker = more shots · % made</span>
      </div>
      <div className="shot-grid">
        {charts.map((c) => (
          <Chart key={c.jersey || c.player} chart={c} />
        ))}
      </div>
    </section>
  );
}

function Chart({ chart }: { chart: ShotChart }) {
  const byZone = new Map(chart.zones.map((z) => [z.zone, z]));
  const most = Math.max(1, ...chart.zones.map((z) => z.attempts));
  const id = `sc-${chart.jersey || chart.player}`.replace(/\W/g, "");
  const zone = (name: string) => byZone.get(name);
  return (
    <figure className="shot-chart">
      <figcaption>
        <strong>{chart.player}</strong>
        <span className="hint">
          {chart.attempts
            ? `${chart.attempts} shot${chart.attempts === 1 ? "" : "s"} · ${pct(chart.made, chart.attempts)} · ${chart.sources.join(" + ")}`
            : "No shots tracked yet"}
        </span>
      </figcaption>
      <svg viewBox="0 0 500 470" role="img" aria-label={`Shot chart for ${chart.player}`}>
        <defs>
          <clipPath id={`${id}-in`}>
            <path d={INSIDE_ARC} />
          </clipPath>
          <clipPath id={`${id}-l`}>
            <polygon points={LEFT} />
          </clipPath>
          <clipPath id={`${id}-c`}>
            <polygon points={CENTER} />
          </clipPath>
          <clipPath id={`${id}-r`}>
            <polygon points={RIGHT} />
          </clipPath>
        </defs>
        <rect width="500" height="470" className="sc-floor" />
        {(["l", "c", "r"] as const).map((side, i) => (
          <rect
            key={side}
            width="500"
            height="470"
            clipPath={`url(#${id}-${side})`}
            {...fill(zone(["wing3_left", "top3", "wing3_right"][i]), most)}
          />
        ))}
        <rect width="30" height={CORNER_Y} {...fill(zone("corner3_left"), most)} />
        <rect x="470" width="30" height={CORNER_Y} {...fill(zone("corner3_right"), most)} />
        <g clipPath={`url(#${id}-in)`}>
          {(["l", "c", "r"] as const).map((side, i) => (
            <rect
              key={side}
              width="500"
              height="470"
              clipPath={`url(#${id}-${side})`}
              {...fill(zone(["mid_left", "mid_center", "mid_right"][i]), most)}
            />
          ))}
        </g>
        <rect x="170" width="160" height="190" {...fill(zone("paint"), most)} />
        <circle cx={B.x} cy={B.y} r="40" {...fill(zone("rim"), most)} />
        <g className="sc-lines">
          <path d={INSIDE_ARC} />
          <rect x="170" width="160" height="190" />
          <circle cx={B.x} cy={B.y} r="40" />
          <circle cx={B.x} cy={B.y} r="7.5" />
          <rect x="1" y="1" width="498" height="468" />
        </g>
        {Object.entries(LABEL_AT).map(([name, [x, y]]) => (
          <ZoneLabel key={name} x={x} y={y} zone={zone(name)} most={most} small={name.startsWith("corner")} />
        ))}
      </svg>
    </figure>
  );
}

function strength(z: ShotZone | undefined, most: number): number {
  return z && z.attempts ? 0.12 + 0.58 * (z.attempts / most) : 0;
}

function fill(z: ShotZone | undefined, most: number) {
  const s = strength(z, most);
  return s ? { className: "sc-zone", fillOpacity: s } : { className: "sc-empty" };
}

function ZoneLabel({ x, y, zone, most, small }: { x: number; y: number; zone?: ShotZone; most: number; small: boolean }) {
  if (!zone || !zone.attempts) return null;
  const dark = !small && strength(zone, most) > 0.42;
  const anchor = small ? (x < 250 ? "start" : "end") : "middle";
  return (
    <text x={x} y={y} className={dark ? "sc-label on-dark" : "sc-label"} fontSize={small ? 26 : 34} textAnchor={anchor}>
      {pct(zone.made, zone.attempts)}
      {!small && (
        <tspan x={x} dy="26" className="sc-sub">
          {zone.made}/{zone.attempts}
        </tspan>
      )}
    </text>
  );
}

function pct(made: number, att: number): string {
  return att ? `${Math.round((made / att) * 100)}%` : "–";
}
