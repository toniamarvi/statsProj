/**
 * Play diagrams for the Live Simulation, in court meters.
 * x: sideline to sideline (-7.6 .. 7.6), z: baseline (0) to half court (14.3).
 * "Left"/"right" are the offense's, facing the basket (their left is -x).
 */
import type { SimOutcome, SimPlay, SimScenario } from "../types";

export const APPROACH_SEC = 3.4; // play runs, then freezes on the question
export const OUTCOME_SEC = 2.8; // what really happens
export const RIM: [number, number, number] = [0, 3.05, 1.6];

type XZ = [number, number];
type Key = [number, number, number]; // t, x, z

type BallSeg =
  | { t0: number; t1: number; kind: "hold"; actor: number }
  | { t0: number; t1: number; kind: "pass"; from: number; to: number }
  | { t0: number; t1: number; kind: "shot"; from: number };

export interface Actor {
  jersey: string;
  keys: Key[];
}

export interface Choreo {
  offense: Actor[];
  subject: number; // index of the player you guard
  screener: number; // index of the screener, -1 if none
  ball: BallSeg[];
}

const SPOT: Record<string, XZ> = {
  top: [0, 8.6],
  wingL: [-5.3, 6.4],
  wingR: [5.3, 6.4],
  cornerL: [-6.7, 1.3],
  cornerR: [6.7, 1.3],
  blockL: [-2.1, 2.4],
  blockR: [2.1, 2.4],
  elbowR: [2.2, 5.6],
};

const T1 = APPROACH_SEC;

function still([x, z]: XZ): Key[] {
  return [[0, x, z]];
}

function run(...steps: Array<[number, XZ]>): Key[] {
  return steps.map(([t, [x, z]]) => [t, x, z]);
}

interface Setup {
  subject: Key[];
  screener?: Key[];
  passer?: Key[]; // starts with the ball and passes to the subject
  others: XZ[];
}

// Ball screen: the handler stops at HANDLER_END and you (the camera) stand a step toward the rim.
// The screener walks up from your right and plants at your right shoulder, just ahead of you,
// so it appears beside you the way a real screen does, not out in front.
const HANDLER_END: XZ = [0, 8.8];
const SCREEN_SPOT: XZ = [HANDLER_END[0] - 0.9, HANDLER_END[1] - 0.55];

const SETUPS: Record<SimPlay, Setup> = {
  pick_and_roll: {
    subject: run([0, [0, 13.6]], [T1 - 0.4, HANDLER_END]),
    screener: run([0, [-3.6, 5.6]], [1.0, [-3.6, 5.6]], [T1 - 0.9, [-1.6, 7.2]], [T1 - 0.2, SCREEN_SPOT]),
    others: [SPOT.wingR, SPOT.cornerL, SPOT.cornerR],
  },
  isolation: {
    subject: run([0, [0, 13.6]], [T1 - 0.3, [2.4, 8.3]]),
    others: [SPOT.wingL, SPOT.cornerL, SPOT.cornerR, SPOT.blockL],
  },
  spot_up: {
    subject: run([0, SPOT.cornerL], [T1 - 0.9, SPOT.wingL]),
    passer: run([0, [0, 11]], [1.6, SPOT.top]),
    others: [SPOT.wingR, SPOT.cornerR, SPOT.blockR],
  },
  post_up: {
    subject: run([0, [-2.6, 5]], [T1 - 0.9, [-2.1, 2.7]]),
    passer: run([0, [-5.3, 9]], [1.6, SPOT.wingL]),
    others: [SPOT.top, SPOT.wingR, SPOT.cornerR],
  },
  transition: {
    subject: run([0, [0, 14.2]], [T1 - 0.4, [0, 8.4]]),
    others: [
      [-5.3, 6.4],
      [5.3, 6.4],
      [-6.7, 1.3],
      [2.1, 4.4],
    ],
  },
  off_screen: {
    subject: run([0, [0.6, 1.4]], [1.6, [-2.4, 2.8]], [T1 - 0.6, [-4.6, 6.2]]),
    screener: still([-2.5, 3.7]),
    passer: run([0, [0, 11]], [1.4, SPOT.top]),
    others: [SPOT.wingR, SPOT.cornerR],
  },
};

const TRANSITION_START: XZ[] = [
  [-3, 14],
  [3, 14],
  [-5, 13],
  [1, 14.5],
];

/**
 * Positions and ball path for one rep, approach then outcome.
 * stopped: the replay after a right counter; the play gets cut off and the ball goes back out.
 */
export function buildChoreo(s: SimScenario, starters: string[], stopped = false): Choreo {
  const setup = SETUPS[s.play];
  const pool = starters.filter((j) => j !== s.handler && j !== s.screener);
  const take = () => pool.shift() ?? "";
  const offense: Actor[] = [{ jersey: s.handler, keys: setup.subject }];
  const screener = setup.screener ? offense.push({ jersey: s.screener ?? take(), keys: setup.screener }) - 1 : -1;
  const passer = setup.passer ? offense.push({ jersey: take(), keys: setup.passer }) - 1 : -1;
  setup.others.forEach((spot, i) => {
    const keys = s.play === "transition" ? run([0, TRANSITION_START[i]], [T1, spot]) : still(spot);
    offense.push({ jersey: take(), keys });
  });

  const ball: BallSeg[] =
    passer >= 0
      ? [
          { t0: 0, t1: T1 - 0.7, kind: "hold", actor: passer },
          { t0: T1 - 0.7, t1: T1 - 0.1, kind: "pass", from: passer, to: 0 },
          { t0: T1 - 0.1, t1: T1, kind: "hold", actor: 0 },
        ]
      : [{ t0: 0, t1: T1, kind: "hold", actor: 0 }];

  const end = sample(offense[0].keys, T1);
  const ctx = { offense, ball, end, screener, receiver: kickTarget(offense) };
  if (stopped) addStopped(s.outcome, ctx, outlet(offense, screener));
  else addOutcome(s.outcome, ctx);
  // Screener cards put you on the screener; otherwise you guard the ball.
  const subject = screener >= 0 && s.you_guard === s.screener ? screener : 0;
  return { offense, subject, screener, ball };
}

interface OutcomeCtx {
  offense: Actor[];
  ball: BallSeg[];
  end: XZ;
  screener: number;
  receiver: number;
}

function addOutcome(outcome: SimOutcome, c: OutcomeCtx) {
  const at = (dt: number) => T1 + dt;
  const subject = c.offense[0].keys;
  const [x, z] = c.end;
  const hold = (t0: number, t1: number, actor: number) => c.ball.push({ t0: at(t0), t1: at(t1), kind: "hold", actor });
  const pass = (t0: number, t1: number, from: number, to: number) =>
    c.ball.push({ t0: at(t0), t1: at(t1), kind: "pass", from, to });
  const shot = (t0: number, t1: number, from: number) => c.ball.push({ t0: at(t0), t1: at(t1), kind: "shot", from });
  const screener = c.screener >= 0 ? c.screener : c.receiver;
  subject.push([at(0.05), x, z]); // hold the freeze spot until the reveal starts

  switch (outcome) {
    case "drive_left":
    case "drive_right": {
      const side = outcome === "drive_left" ? -1 : 1;
      subject.push([at(1.0), x + side * 1.7, Math.max(z - 2.8, 3)], [at(1.8), side * 0.6, 2.0]);
      hold(0, 1.9, 0);
      shot(1.9, 2.4, 0);
      break;
    }
    case "pull_up":
      subject.push([at(0.9), x + 0.6, z - 1.4]);
      hold(0, 1.1, 0);
      shot(1.1, 2.2, 0);
      break;
    case "roll":
      c.offense[screener].keys.push([at(0.2), ...sample(c.offense[screener].keys, T1)], [at(1.3), 0.3, 2.8], [at(1.9), 0.2, 2.0]);
      hold(0, 0.9, 0);
      pass(0.9, 1.4, 0, screener);
      hold(1.4, 1.9, screener);
      shot(1.9, 2.4, screener);
      break;
    case "pop":
      c.offense[screener].keys.push([at(0.2), ...sample(c.offense[screener].keys, T1)], [at(1.0), -3.4, 8.3]);
      hold(0, 0.9, 0);
      pass(0.9, 1.4, 0, screener);
      shot(1.6, 2.6, screener);
      break;
    case "kick_out":
      subject.push([at(1.0), x * 0.4, Math.max(z - 3, 3.5)]);
      hold(0, 1.0, 0);
      pass(1.0, 1.5, 0, c.receiver);
      shot(1.7, 2.6, c.receiver);
      break;
    case "shoot":
      hold(0, 0.4, 0);
      shot(0.4, 1.5, 0);
      break;
    case "post_score":
      subject.push([at(1.0), x > 0 ? 1.0 : -1.0, 2.0]);
      hold(0, 1.2, 0);
      shot(1.2, 1.8, 0);
      break;
  }
}

/** The play starts the same way but goes nowhere: a short step, then the ball goes back out. */
function addStopped(outcome: SimOutcome, c: OutcomeCtx, out: number) {
  const at = (dt: number) => T1 + dt;
  const [x, z] = c.end;
  const subject = c.offense[0].keys;
  subject.push([at(0.05), x, z]);
  const side = outcome === "drive_left" ? -0.6 : outcome === "drive_right" ? 0.6 : 0.3;
  subject.push([at(0.7), x + side, z - 0.5], [at(1.4), x + side * 0.5, z + 0.3]);
  if ((outcome === "roll" || outcome === "pop") && c.screener >= 0) {
    const sk = c.offense[c.screener].keys;
    const [sx, sz] = sample(sk, T1);
    sk.push([at(0.2), sx, sz], [at(1.2), sx * 0.5, sz - 1.6]); // goes, but he's covered
  }
  c.ball.push(
    { t0: at(0), t1: at(1.2), kind: "hold", actor: 0 },
    { t0: at(1.2), t1: at(1.7), kind: "pass", from: 0, to: out },
    { t0: at(1.7), t1: at(OUTCOME_SEC), kind: "hold", actor: out },
  );
}

/** Where the ball goes when the play is stopped: the teammate farthest from the basket. */
function outlet(offense: Actor[], screener: number): number {
  let best = 1;
  let far = -Infinity;
  offense.forEach((a, i) => {
    if (i === 0 || i === screener) return;
    const z = sample(a.keys, T1)[1];
    if (z > far) [best, far] = [i, z];
  });
  return best;
}

/** The open shooter for a kick-out: the teammate farthest from the ball, nearest the baseline. */
function kickTarget(offense: Actor[]): number {
  let best = 1;
  let score = -Infinity;
  offense.forEach((a, i) => {
    if (i === 0) return;
    const [x, z] = sample(a.keys, T1);
    const s = Math.abs(x) - z * 0.3;
    if (s > score) [best, score] = [i, s];
  });
  return best;
}

const ease = (u: number) => u * u * (3 - 2 * u);

export function sample(keys: Key[], t: number): XZ {
  if (t <= keys[0][0]) return [keys[0][1], keys[0][2]];
  for (let i = 1; i < keys.length; i++) {
    const [t1, x1, z1] = keys[i];
    if (t <= t1) {
      const [t0, x0, z0] = keys[i - 1];
      const u = ease(t1 === t0 ? 1 : (t - t0) / (t1 - t0));
      return [x0 + (x1 - x0) * u, z0 + (z1 - z0) * u];
    }
  }
  const last = keys[keys.length - 1];
  return [last[1], last[2]];
}

/** Ball position at time t: dribbled, in the air on a pass, or on its way to the rim. */
export function ballAt(c: Choreo, t: number): [number, number, number] {
  const seg = c.ball.find((b) => t >= b.t0 && t <= b.t1) ?? c.ball[c.ball.length - 1];
  const pos = (i: number, at: number) => sample(c.offense[i].keys, at);
  const u = seg.t1 > seg.t0 ? Math.min(1, Math.max(0, (t - seg.t0) / (seg.t1 - seg.t0))) : 1;
  if (seg.kind === "hold") {
    const [x, z] = pos(seg.actor, t);
    const bounce = Math.abs(Math.sin(t * 7));
    return [x + 0.32, 0.15 + bounce * 0.85, z - 0.15];
  }
  if (seg.kind === "pass") {
    const [ax, az] = pos(seg.from, seg.t0);
    const [bx, bz] = pos(seg.to, seg.t1);
    return [ax + (bx - ax) * u, 1.3 + Math.sin(u * Math.PI) * 0.4, az + (bz - az) * u];
  }
  const [sx, sz] = pos(seg.from, seg.t0);
  const peak = 1.8;
  const y = 2.2 + (RIM[1] - 2.2) * u + Math.sin(u * Math.PI) * peak;
  return [sx + (RIM[0] - sx) * u, y, sz + (RIM[2] - sz) * u];
}
