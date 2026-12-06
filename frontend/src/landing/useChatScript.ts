import { useEffect, useState } from "react";

/** Sample conversation for the hero demo. Not real scouting data. */
export const SCRIPT = {
  intro: "The report for Riverside Prep is ready. Ask me anything about the film.",
  q1: "How do they guard ball screens?",
  a1:
    "They drop. On 5 of 7 ball screens the big stayed at the free-throw line, so your guards " +
    "get the pull-up and the short roll is open.",
  q2: "We're switching to a 2-3 zone this week.",
  a2: "Got it. Here's the change to My Team. The counters update once you apply it.",
} as const;

export type Role = "user" | "assistant";
export type ProposalState = "pending" | "applied";

export interface DemoMessage {
  id: number;
  role: Role;
  text: string;
  proposal?: ProposalState;
}

export interface ChatDemoState {
  messages: DemoMessage[];
  draft: string;
  thinking: boolean;
  focus: "team" | null;
  applied: boolean;
}

const INITIAL: ChatDemoState = {
  messages: [{ id: 0, role: "assistant", text: SCRIPT.intro }],
  draft: "",
  thinking: false,
  focus: null,
  applied: false,
};

const FINAL: ChatDemoState = {
  messages: [
    { id: 0, role: "assistant", text: SCRIPT.intro },
    { id: 1, role: "user", text: SCRIPT.q1 },
    { id: 2, role: "assistant", text: SCRIPT.a1 },
    { id: 3, role: "user", text: SCRIPT.q2 },
    { id: 4, role: "assistant", text: SCRIPT.a2, proposal: "applied" },
  ],
  draft: "",
  thinking: false,
  focus: null,
  applied: true,
};

class Cancelled extends Error {}

/**
 * Plays the scripted conversation on a loop while `active`.
 * With `still` (reduced motion), it shows the finished conversation instead.
 */
export function useChatScript(active: boolean, still: boolean): ChatDemoState {
  const [state, setState] = useState<ChatDemoState>(still ? FINAL : INITIAL);

  useEffect(() => {
    if (still) {
      setState(FINAL);
      return;
    }
    if (!active) return;
    let cancelled = false;
    const wait = (ms: number) =>
      new Promise<void>((resolve, reject) =>
        setTimeout(() => (cancelled ? reject(new Cancelled()) : resolve()), ms),
      );
    const patch = (fn: (s: ChatDemoState) => Partial<ChatDemoState>) =>
      setState((s) => ({ ...s, ...fn(s) }));

    async function type(text: string) {
      for (let i = 1; i <= text.length; i++) {
        patch(() => ({ draft: text.slice(0, i) }));
        await wait(text[i - 1] === " " ? 70 : 34);
      }
      await wait(350);
    }

    async function send(id: number, text: string) {
      await type(text);
      patch((s) => ({ draft: "", messages: [...s.messages, { id, role: "user", text }] }));
      await wait(450);
      patch(() => ({ thinking: true }));
      await wait(1100);
      patch(() => ({ thinking: false }));
    }

    async function stream(id: number, text: string, proposal?: ProposalState) {
      const words = text.split(" ");
      patch((s) => ({ messages: [...s.messages, { id, role: "assistant", text: "" }] }));
      for (let i = 1; i <= words.length; i++) {
        const partial = words.slice(0, i).join(" ");
        patch((s) => ({
          messages: s.messages.map((m) =>
            m.id === id ? { ...m, text: partial, proposal: i === words.length ? proposal : undefined } : m,
          ),
        }));
        await wait(55);
      }
    }

    async function loop() {
      for (;;) {
        setState(INITIAL);
        await wait(1200);
        await send(1, SCRIPT.q1);
        patch(() => ({ focus: "team" }));
        await stream(2, SCRIPT.a1);
        await wait(2200);
        patch(() => ({ focus: null }));
        await send(3, SCRIPT.q2);
        await stream(4, SCRIPT.a2, "pending");
        await wait(1600);
        patch((s) => ({
          applied: true,
          focus: "team",
          messages: s.messages.map((m) => (m.id === 4 ? { ...m, proposal: "applied" } : m)),
        }));
        await wait(4200);
      }
    }

    loop().catch((e) => {
      if (!(e instanceof Cancelled)) throw e;
    });
    return () => {
      cancelled = true;
    };
  }, [active, still]);

  return state;
}
