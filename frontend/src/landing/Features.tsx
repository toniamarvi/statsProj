import { Check, GripVertical, LoaderCircle } from "lucide-react";
import { motion, useInView, useReducedMotion } from "motion/react";
import { type RefObject, useEffect, useRef, useState } from "react";
import { Reveal } from "./Reveal";

const EASE = [0.16, 1, 0.3, 1] as const;

/** Core product features, each with a small live piece of the product (sample data). */
export function Features() {
  return (
    <section className="section-l" id="product">
      <Reveal className="section-intro">
        <h2>From film to game plan</h2>
        <p>
          One dashboard per opponent. Everything your staff needs to prepare, in the order you choose.
        </p>
      </Reveal>
      <div className="bento">
        <Reveal className="tile wide">
          <div className="tile-copy">
            <h3>Key Analysis</h3>
            <p>
              Every card is an action, the tendency behind it, your counter, and the frames that prove
              it. Drag them into the order your staff will read them; the order is saved per game.
            </p>
          </div>
          <ReorderStack />
        </Reveal>
        <Reveal className="tile" delay={0.08}>
          <div className="tile-copy">
            <h3>Clips in, evidence out</h3>
            <p>
              Upload short clips, about a minute each. The video is deleted after analysis; still
              frames stay as evidence.
            </p>
          </div>
          <ClipLogDemo />
        </Reveal>
        <Reveal className="tile half">
          <div className="tile-copy">
            <h3>Rosters that load themselves</h3>
            <p>
              Search an NBA team and the roster and probable starters fill in. For other levels, upload
              a CSV, a photo of the roster, or type it in.
            </p>
          </div>
          <RosterDemo />
        </Reveal>
        <Reveal className="tile half" delay={0.08}>
          <div className="tile-copy">
            <h3>Game plan advice, not a stat sheet</h3>
            <p>
              stats.io suggests a plan around your team's style. You make the calls: adjust it
              through the chat, and nothing applies until you confirm.
            </p>
          </div>
          <PlanDemo />
        </Reveal>
      </div>
      <p className="sample-note">Product previews use sample data.</p>
    </section>
  );
}

const STACK = [
  { id: "team", label: "Team vs. your style", meta: "Seen in 5 of 7" },
  { id: "p23", label: "#23 · Catch and drive left", meta: "Seen in 4 of 5" },
  { id: "p11", label: "#11 · Pick and pop", meta: "Seen in 3 of 6" },
  { id: "p4", label: "#4 · Corner three off a stagger", meta: "Seen in 2 of 4" },
];

function useLoop(ref: RefObject<Element | null>, ms: number) {
  const inView = useInView(ref, { amount: 0.4 });
  const still = useReducedMotion() ?? false;
  const [tick, setTick] = useState(0);
  useEffect(() => {
    if (!inView || still) return;
    const id = setInterval(() => setTick((t) => t + 1), ms);
    return () => clearInterval(id);
  }, [inView, still, ms]);
  return tick;
}

function ReorderStack() {
  const ref = useRef<HTMLDivElement>(null);
  const tick = useLoop(ref, 2400);
  const order = [...STACK];
  const moving = tick % STACK.length;
  const [item] = order.splice(moving, 1);
  order.splice((moving + 2) % STACK.length, 0, item);
  return (
    <div className="stack" ref={ref}>
      {order.map((s) => (
        <motion.div
          layout
          key={s.id}
          className={s.id === item.id && tick > 0 ? "stack-row lifted" : "stack-row"}
          transition={{ duration: 0.7, ease: EASE }}
        >
          <GripVertical size={15} className="muted-icon" />
          <span className="stack-label">{s.label}</span>
          <span className="stack-meta">{s.meta}</span>
        </motion.div>
      ))}
    </div>
  );
}

const CLIPS = ["ATO sideline out of bounds", "Half-court sets, 2nd quarter", "Transition after makes"];
const STATUSES = ["Queued", "Analyzing", "Done"] as const;

function ClipLogDemo() {
  const ref = useRef<HTMLUListElement>(null);
  const tick = useLoop(ref, 900);
  return (
    <ul className="cliplog" ref={ref}>
      {CLIPS.map((name, i) => {
        const step = Math.max(0, Math.min(2, (tick % 12) - i * 2));
        const status = STATUSES[step];
        return (
          <li key={name}>
            <span className="clip-name">{name}</span>
            <span className={`clip-status s${step}`}>
              {step === 1 && <LoaderCircle size={12} className="spin" />}
              {step === 2 && <Check size={12} />}
              {status}
            </span>
          </li>
        );
      })}
    </ul>
  );
}

const ROSTER = [
  ["0", "G", true],
  ["3", "G", true],
  ["8", "F", true],
  ["21", "F", true],
  ["34", "C", true],
  ["12", "G", false],
] as const;

function RosterDemo() {
  return (
    <table className="mini-roster">
      <thead>
        <tr>
          <th>#</th>
          <th>Pos</th>
          <th>Starter</th>
        </tr>
      </thead>
      <tbody>
        {ROSTER.map(([num, pos, starter], i) => (
          <motion.tr
            key={num}
            initial={{ opacity: 0, x: -8 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.15 + i * 0.07, ease: EASE }}
          >
            <td>{num}</td>
            <td>{pos}</td>
            <td>{starter ? <Check size={14} /> : <span className="muted-dash">–</span>}</td>
          </motion.tr>
        ))}
      </tbody>
    </table>
  );
}

const PLAN = [
  ["Defense", "Ice side ball screens; make #23 go right"],
  ["Offense", "Attack the drop with pull-ups and short rolls"],
  ["Matchups", "Our best on-ball defender on #23"],
] as const;

function PlanDemo() {
  return (
    <dl className="mini-plan">
      {PLAN.map(([k, v]) => (
        <div key={k}>
          <dt>{k}</dt>
          <dd>{v}</dd>
        </div>
      ))}
    </dl>
  );
}
