import { ArrowUp, Check, ChevronDown, GripVertical } from "lucide-react";
import { AnimatePresence, motion, useInView, useReducedMotion } from "motion/react";
import { useRef } from "react";
import { Logo } from "../components/Logo";
import { useChatScript, type ChatDemoState, type DemoMessage } from "./useChatScript";

const EASE = [0.16, 1, 0.3, 1] as const;

const GAMES = [
  { date: "Sat, Dec 12", name: "Riverside Prep", active: true },
  { date: "Fri, Dec 18", name: "Northgate Hawks" },
  { date: "Tue, Jan 5", name: "Lakeview Academy" },
  { date: "Sat, Jan 9", name: "St. Brendan's" },
];

interface DemoCard {
  key: string;
  kind: string;
  title: string;
  action: string;
  tendency: string;
  counter: string;
  applied?: string;
  seen: string;
  confidence: "high" | "medium";
}

const CARDS: DemoCard[] = [
  {
    key: "team",
    kind: "Team vs. your style",
    title: "Riverside Prep",
    action: "Ball screen at the top",
    tendency: "Big drops to the free-throw line",
    counter: "Pull-up jumpers, hit the short roll",
    applied: "From your 2-3: keep the bigs home, pressure the slot",
    seen: "5 of 7",
    confidence: "high",
  },
  {
    key: "p23",
    kind: "Starter",
    title: "#23 · G",
    action: "Catch and drive left",
    tendency: "Goes left on closeouts",
    counter: "Force right, show early help",
    seen: "4 of 5",
    confidence: "high",
  },
  {
    key: "p11",
    kind: "Starter",
    title: "#11 · F",
    action: "Pick and pop from the slot",
    tendency: "Shoots when the big drops",
    counter: "Switch the 4-5 screen",
    seen: "3 of 6",
    confidence: "medium",
  },
];

/** A stats.io window with sample data, where a scripted chat with the assistant coach plays. */
export function ProductWindow() {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { amount: 0.3 });
  const still = useReducedMotion() ?? false;
  const demo = useChatScript(inView, still);

  return (
    <div className="pw" ref={ref} aria-label="stats.io product preview with sample data" role="img">
      <div className="pw-top">
        <Logo size={16} />
        <span className="pw-select">
          Sat, Dec 12 · Riverside Prep (High school varsity) <ChevronDown size={14} />
        </span>
        <span className="pw-top-links">
          <span>New game</span>
          <span>My Team</span>
        </span>
      </div>
      <div className="pw-body">
        <aside className="pw-side">
          <p className="pw-label">Games</p>
          {GAMES.map((g) => (
            <div key={g.name} className={g.active ? "pw-game active" : "pw-game"}>
              <span>{g.name}</span>
              <span className="pw-date">{g.date}</span>
            </div>
          ))}
        </aside>
        <section className="pw-main">
          <div className="pw-head">
            <h3>Riverside Prep</h3>
            <span className="pw-muted">Sat, Dec 12 · High school varsity · 11 players</span>
          </div>
          <p className="pw-label">Key Analysis</p>
          <div className="pw-cards">
            {CARDS.map((c) => (
              <DemoActionCard key={c.key} card={c} demo={demo} />
            ))}
          </div>
        </section>
        <ChatPane demo={demo} />
      </div>
    </div>
  );
}

function DemoActionCard({ card, demo }: { card: DemoCard; demo: ChatDemoState }) {
  const dim = demo.focus !== null && demo.focus !== card.key;
  const counter = demo.applied && card.applied ? card.applied : card.counter;
  return (
    <motion.article
      className={demo.focus === card.key ? "pw-card focus" : "pw-card"}
      animate={{ opacity: dim ? 0.45 : 1 }}
      transition={{ duration: 0.5, ease: EASE }}
    >
      <header>
        <span className="pw-kind">{card.kind}</span>
        <GripVertical size={14} className="pw-grip" />
      </header>
      <h4>{card.title}</h4>
      <dl>
        <dt>Action</dt>
        <dd>{card.action}</dd>
        <dt>Tendency</dt>
        <dd>{card.tendency}</dd>
        <dt>Counter</dt>
        <dd className="pw-counter">
          <AnimatePresence mode="wait" initial={false}>
            <motion.span
              key={counter}
              initial={{ opacity: 0, filter: "blur(4px)", y: 4 }}
              animate={{ opacity: 1, filter: "blur(0px)", y: 0 }}
              exit={{ opacity: 0, filter: "blur(4px)", y: -4 }}
              transition={{ duration: 0.45, ease: EASE }}
            >
              {counter}
            </motion.span>
          </AnimatePresence>
        </dd>
      </dl>
      <footer>
        <span>Seen in {card.seen}</span>
        <span className={`pw-conf ${card.confidence}`}>{card.confidence}</span>
      </footer>
    </motion.article>
  );
}

function ChatPane({ demo }: { demo: ChatDemoState }) {
  return (
    <aside className="pw-chat">
      <div className="pw-chat-head">
        <strong>Assistant coach</strong>
        <span className="pw-muted">Proposes changes. You decide.</span>
      </div>
      <div className="pw-messages">
        <AnimatePresence initial={false}>
          {demo.messages.map((m) => (
            <Bubble key={m.id} message={m} />
          ))}
          {demo.thinking && (
            <motion.div
              key="thinking"
              className="pw-msg assistant pw-dots"
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.25 }}
            >
              <span />
              <span />
              <span />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
      <div className="pw-composer">
        <span className={demo.draft ? "pw-draft" : "pw-draft empty"}>
          {demo.draft || "Ask about the film…"}
          {demo.draft && <span className="pw-caret" />}
        </span>
        <span className={demo.draft ? "pw-send ready" : "pw-send"}>
          <ArrowUp size={14} />
        </span>
      </div>
    </aside>
  );
}

function Bubble({ message }: { message: DemoMessage }) {
  return (
    <motion.div
      layout="position"
      className={`pw-msg ${message.role}`}
      initial={{ opacity: 0, y: 10, filter: "blur(6px)" }}
      animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
      exit={{ opacity: 0, transition: { duration: 0.2 } }}
      transition={{ duration: 0.5, ease: EASE }}
    >
      {message.text}
      {message.proposal && <Proposal state={message.proposal} />}
    </motion.div>
  );
}

function Proposal({ state }: { state: "pending" | "applied" }) {
  return (
    <motion.div
      className="pw-proposal"
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: EASE }}
    >
      <span className="pw-label">Update My Team</span>
      <span>
        Defense: <s>Man-to-man</s> → 2-3 zone
      </span>
      <div className="pw-proposal-actions">
        <AnimatePresence mode="wait" initial={false}>
          {state === "pending" ? (
            <motion.span key="p" className="pw-btn" exit={{ opacity: 0, scale: 0.96 }}>
              Apply
            </motion.span>
          ) : (
            <motion.span
              key="a"
              className="pw-btn done"
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
            >
              <Check size={12} /> Applied
            </motion.span>
          )}
        </AnimatePresence>
        {state === "pending" && <span className="pw-btn ghost">Dismiss</span>}
      </div>
    </motion.div>
  );
}
