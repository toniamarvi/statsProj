import { ArrowRight, Check, RotateCcw, X } from "lucide-react";
import { Component, type ReactNode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Banner } from "../components/Banner";
import { useGames } from "../hooks/games";
import { APPROACH_SEC, buildChoreo, OUTCOME_SEC } from "../sim/choreo";
import { Scene } from "../sim/Scene";
import "../sim/sim.css";
import type { SimOption, SimScenario, Simulation as SimData } from "../types";

// read: frozen, call it. verdict: right or wrong. outcome: what they really do. counter: pick how
// to stop it. replay: the same play again with your counter, which works or doesn't. result: why.
type Phase = "ready" | "approach" | "read" | "verdict" | "outcome" | "counter" | "replay" | "result" | "done";

const VERDICT_SEC = 1.6; // read feedback before the play breaks
const REPLAY_LEAD = 1.2; // the replay starts this long before the freeze
interface RepResult {
  read: boolean;
  counter: boolean;
}

const PLAY_LABEL: Record<SimScenario["play"], string> = {
  pick_and_roll: "Screen for the ball",
  isolation: "One-on-one",
  spot_up: "Open shot",
  post_up: "Near the basket",
  transition: "Fast break",
  off_screen: "Running off a screen",
};

/** Live Simulation: defend the opponent's starters in first person and call the play before it happens. */
export function Simulation() {
  const gameId = Number(useParams().id);
  const { rememberGame } = useGames();
  const [sim, setSim] = useState<SimData | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setError("");
    api.simulation(gameId).then(setSim, (e: Error) => setError(e.message));
  }, [gameId]);

  useEffect(() => {
    setSim(null);
    rememberGame(gameId);
    load();
  }, [gameId, load, rememberGame]);

  if (error) return <Banner tone="error" action={<button onClick={load}>Try again</button>}>{error}</Banner>;
  if (!sim) return <p className="muted">Loading the simulation…</p>;
  if (!sim.ready)
    return (
      <div className="card empty">
        <h1>Live Simulation</h1>
        <p className="muted">{sim.reason} The simulation runs reps from the scouting report for {sim.opponent}.</p>
        <Link className="button" to={`/games/${gameId}`}>
          Go to the dashboard
        </Link>
      </div>
    );
  return <Session key={sim.game_id} sim={sim} />;
}

function Session({ sim }: { sim: SimData }) {
  const [index, setIndex] = useState(0);
  const [phase, setPhase] = useState<Phase>("ready");
  const [picks, setPicks] = useState<{ read?: string; counter?: string }>({});
  const [results, setResults] = useState<RepResult[]>([]);
  const started = useRef(0);
  const rep = sim.scenarios[index];
  const choreo = useMemo(() => buildChoreo(rep, sim.starters), [rep, sim.starters]);
  const stopped = picks.counter === rep.counter_answer;
  const replay = useMemo(() => buildChoreo(rep, sim.starters, stopped), [rep, sim.starters, stopped]);
  const replaying = phase === "replay" || phase === "result";

  const clock = useCallback(() => {
    const secs = (performance.now() - started.current) / 1000;
    if (phase === "approach") return Math.min(secs, APPROACH_SEC);
    if (phase === "outcome") return APPROACH_SEC + Math.min(secs, OUTCOME_SEC);
    if (phase === "replay") return APPROACH_SEC - REPLAY_LEAD + Math.min(secs, REPLAY_LEAD + OUTCOME_SEC);
    if (phase === "counter" || phase === "result") return APPROACH_SEC + OUTCOME_SEC;
    return phase === "read" || phase === "verdict" ? APPROACH_SEC : 0;
  }, [phase]);

  const go = useCallback((next: Phase) => {
    started.current = performance.now();
    setPhase(next);
  }, []);

  useEffect(() => {
    const timed: Partial<Record<Phase, [Phase, number]>> = {
      approach: ["read", APPROACH_SEC],
      verdict: ["outcome", VERDICT_SEC],
      outcome: ["counter", OUTCOME_SEC],
      replay: ["result", REPLAY_LEAD + OUTCOME_SEC],
    };
    const step = timed[phase];
    if (!step) return;
    const id = setTimeout(() => go(step[0]), step[1] * 1000 + 250);
    return () => clearTimeout(id);
  }, [phase, go]);

  const choose = useCallback(
    (id: string) => {
      if (phase === "read") {
        setPicks({ read: id });
        go("verdict");
      } else if (phase === "counter") {
        setPicks((p) => ({ ...p, counter: id }));
        setResults((r) => [...r, { read: picks.read === rep.answer, counter: id === rep.counter_answer }]);
        go("replay");
      }
    },
    [phase, picks.read, rep, go],
  );

  const next = useCallback(() => {
    setPicks({});
    if (index + 1 >= sim.scenarios.length) return go("done");
    setIndex(index + 1);
    go("approach");
  }, [index, sim.scenarios.length, go]);

  const restart = () => {
    setIndex(0);
    setResults([]);
    setPicks({});
    go("approach");
  };

  useKeys(phase, phase === "read" ? rep.options : rep.counter_options, choose, phase === "ready" ? () => go("approach") : next);

  return (
    <div className="sim">
      <div className="sim-head">
        <div>
          <h1>Live Simulation</h1>
          <p className="muted">
            Vs. {sim.opponent} · You're on defense. Guess what they do before it happens.
          </p>
        </div>
        <Score results={results} />
      </div>
      <div className="sim-stage">
        <GLBoundary>
          <Scene choreo={replaying ? replay : choreo} clock={clock} />
        </GLBoundary>
        {phase !== "done" && (
          <div className="sim-chip">
            Rep {index + 1} of {sim.scenarios.length} · {PLAY_LABEL[rep.play]} · {rep.title}
          </div>
        )}
        {phase === "ready" && (
          <Overlay>
            <h2>Defend {sim.opponent}</h2>
            <p>
              {sim.scenarios.length} reps from your scouting report. Each play freezes before it breaks: guess
              what's coming and watch what happens. Then pick how to stop it and see the play again with your
              defense. Use the mouse or keys 1-3.
            </p>
            <button onClick={() => go("approach")}>
              Start <ArrowRight size={16} />
            </button>
          </Overlay>
        )}
        {phase === "read" && <Question title={rep.question} options={rep.options} onPick={choose} />}
        {(phase === "verdict" || phase === "outcome") && <ReadVerdict rep={rep} pick={picks.read} />}
        {phase === "counter" && (
          <Question
            title={`${rep.counter_question} Pick one, then watch the play again.`}
            options={rep.counter_options}
            onPick={choose}
          />
        )}
        {phase === "replay" && (
          <div className="sim-banner">
            Again, with your defense: {rep.counter_options.find((o) => o.id === picks.counter)?.text}
          </div>
        )}
        {phase === "result" && <Result rep={rep} picks={picks} onNext={next} last={index + 1 >= sim.scenarios.length} />}
        {phase === "done" && <Done results={results} onRestart={restart} gameId={sim.game_id} />}
      </div>
    </div>
  );
}

function useKeys(phase: Phase, options: SimOption[], choose: (id: string) => void, advance: () => void) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLElement && ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
      const n = Number(e.key);
      if ((phase === "read" || phase === "counter") && n >= 1 && n <= options.length) choose(options[n - 1].id);
      if ((phase === "result" || phase === "ready") && e.key === "Enter") advance();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [phase, options, choose, advance]);
}

function Overlay({ children }: { children: ReactNode }) {
  return <div className="sim-overlay">{children}</div>;
}

interface QuestionProps {
  title: string;
  options: SimOption[];
  onPick: (id: string) => void;
  note?: string;
  good?: boolean;
}

function Question({ title, options, onPick, note, good }: QuestionProps) {
  return (
    <div className="sim-panel">
      {note && <p className={good ? "sim-note good" : "sim-note bad"}>{good ? <Check size={14} /> : <X size={14} />} {note}</p>}
      <h2>{title}</h2>
      <div className="sim-options">
        {options.map((o, i) => (
          <button key={o.id} className="sim-option" onClick={() => onPick(o.id)}>
            <kbd>{i + 1}</kbd>
            <span>{o.text}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

function ReadVerdict({ rep, pick }: { rep: SimScenario; pick?: string }) {
  const ok = pick === rep.answer;
  const right = rep.options.find((o) => o.id === rep.answer)?.text ?? "";
  return (
    <div className={ok ? "sim-banner good" : "sim-banner bad"} role="status">
      {ok ? <Check size={16} /> : <X size={16} />}
      <span>
        <strong>{ok ? "You got it." : "Not quite."}</strong> {right}
      </span>
    </div>
  );
}

interface ResultProps {
  rep: SimScenario;
  picks: { read?: string; counter?: string };
  onNext: () => void;
  last: boolean;
}

function Result({ rep, picks, onNext, last }: ResultProps) {
  const ok = picks.counter === rep.counter_answer;
  const picked = rep.counter_options.find((o) => o.id === picks.counter);
  const right = rep.counter_options.find((o) => o.id === rep.counter_answer);
  return (
    <div className="sim-panel">
      <div className="sim-marks">
        <Mark ok={picks.read === rep.answer} label="What happens" />
        <Mark ok={ok} label="How to stop it" />
      </div>
      <h2>{ok ? "You stopped it." : "They still scored."}</h2>
      <p>{picked?.result}</p>
      {!ok && right && (
        <dl className="sim-answer">
          <dt>What works</dt>
          <dd className="strong">{right.text}</dd>
          {right.result && (
            <>
              <dt>Then</dt>
              <dd>{right.result}</dd>
            </>
          )}
        </dl>
      )}
      <p className="hint">
        {rep.why} · {rep.confidence} confidence
      </p>
      <button onClick={onNext}>
        {last ? "See results" : "Next rep"} <ArrowRight size={16} />
      </button>
    </div>
  );
}

function Mark({ ok, label }: { ok: boolean; label: string }) {
  return (
    <span className={ok ? "sim-mark good" : "sim-mark bad"}>
      {ok ? <Check size={14} /> : <X size={14} />} {label}
    </span>
  );
}

function Score({ results }: { results: RepResult[] }) {
  const reads = results.filter((r) => r.read).length;
  const counters = results.filter((r) => r.counter).length;
  return (
    <div className="sim-score" aria-live="polite">
      <span>
        <strong>{reads}</strong>/{results.length} reads
      </span>
      <span>
        <strong>{counters}</strong>/{results.length} counters
      </span>
    </div>
  );
}

function Done({ results, onRestart, gameId }: { results: RepResult[]; onRestart: () => void; gameId: number }) {
  const total = results.length * 2;
  const right = results.reduce((n, r) => n + Number(r.read) + Number(r.counter), 0);
  const pct = total ? Math.round((right / total) * 100) : 0;
  return (
    <Overlay>
      <p className="sim-big">{pct}%</p>
      <h2>{pct >= 80 ? "Locked in." : "Run it again."}</h2>
      <p>
        {right} of {total} calls right across {results.length} reps.
      </p>
      <div className="row center">
        <button onClick={onRestart}>
          <RotateCcw size={15} /> Run it again
        </button>
        <Link className="button secondary" to={`/games/${gameId}`}>
          Back to the dashboard
        </Link>
      </div>
    </Overlay>
  );
}

/** If WebGL isn't available, keep the reps working on a blank stage. */
class GLBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <div className="sim-nogl">3D view isn't available in this browser. The reps still work.</div>
    ) : (
      this.props.children
    );
  }
}
