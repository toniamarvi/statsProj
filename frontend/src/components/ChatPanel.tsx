import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { SCHEME_LABELS, PACE_LABELS, type ChatMessage, type Proposal } from "../types";
import { GamePlanView } from "./GamePlanPanel";

interface Props {
  gameId: number;
  enabled: boolean;
  onApplied: () => void;
}

const SUGGESTIONS = [
  "What do they run late in the shot clock?",
  "Who should guard their best scorer?",
  "We're switching to a 2-3 zone this week.",
];

/** The assistant coach. Opens once the dashboard exists; changes need the coach's OK. */
export function ChatPanel({ gameId, enabled, onApplied }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setStatus("loading");
    api.chatHistory(gameId).then(
      (m) => {
        setMessages(m);
        setStatus("ready");
      },
      () => setStatus("error"),
    );
  }, [gameId]);

  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [messages, sending]);

  const send = async (text: string) => {
    const message = text.trim();
    if (!message || sending) return;
    setSending(true);
    setError("");
    setDraft("");
    try {
      const added = await api.sendChat(gameId, message);
      setMessages((m) => [...m, ...added]);
    } catch (e) {
      setError((e as Error).message);
      setDraft(message);
    } finally {
      setSending(false);
    }
  };

  const resolve = async (msg: ChatMessage, apply: boolean) => {
    try {
      const updated = await api.resolveProposal(gameId, msg.id, apply);
      setMessages((m) => m.map((x) => (x.id === updated.id ? updated : x)));
      if (apply) onApplied();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  return (
    <aside className="chat">
      <header>
        <h2>Assistant coach</h2>
        <p className="hint">Ask follow-ups. Changes are only made when you confirm.</p>
      </header>
      <div className="messages">
        {!enabled && <p className="muted">The chat opens once the dashboard is built.</p>}
        {enabled && status === "loading" && <p className="muted">Loading chat…</p>}
        {enabled && status === "error" && <p className="err">Couldn't load the chat history.</p>}
        {enabled && status === "ready" && messages.length === 0 && (
          <div className="suggestions">
            {SUGGESTIONS.map((s) => (
              <button key={s} type="button" className="chip-button" onClick={() => send(s)}>
                {s}
              </button>
            ))}
          </div>
        )}
        {messages.map((m) => (
          <div key={m.id} className={`msg ${m.role}`}>
            <p>{m.content}</p>
            {m.proposal && (
              <ProposalBox
                proposal={m.proposal}
                status={m.proposal_status}
                onApply={() => resolve(m, true)}
                onDismiss={() => resolve(m, false)}
              />
            )}
          </div>
        ))}
        {sending && <div className="msg assistant muted">Thinking…</div>}
        <div ref={end} />
      </div>
      {error && <p className="err">{error}</p>}
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          send(draft);
        }}
      >
        <textarea
          rows={2}
          value={draft}
          disabled={!enabled || sending}
          maxLength={4000}
          placeholder={enabled ? "Ask about this opponent…" : "Available after the dashboard is built"}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send(draft);
            }
          }}
        />
        <button type="submit" disabled={!enabled || sending || !draft.trim()}>
          Send
        </button>
      </form>
    </aside>
  );
}

interface ProposalProps {
  proposal: Proposal;
  status: ChatMessage["proposal_status"];
  onApply: () => void;
  onDismiss: () => void;
}

function ProposalBox({ proposal, status, onApply, onDismiss }: ProposalProps) {
  const label = proposal.type === "game_plan" ? "Proposed game plan" : "Proposed My Team update";
  const p = proposal.team_profile;
  return (
    <div className="proposal">
      <strong>{label}</strong>
      {proposal.summary && <p>{proposal.summary}</p>}
      {proposal.game_plan && (
        <details>
          <summary>See the full plan</summary>
          <GamePlanView plan={proposal.game_plan} />
        </details>
      )}
      {p && (
        <p className="hint">
          Defense: {SCHEME_LABELS[p.defensive_scheme]} · Pace: {PACE_LABELS[p.pace]}
        </p>
      )}
      {status === "pending" ? (
        <div className="row">
          <button type="button" className="small" onClick={onApply}>
            Apply
          </button>
          <button type="button" className="secondary small" onClick={onDismiss}>
            Dismiss
          </button>
        </div>
      ) : (
        <p className={status === "applied" ? "ok" : "muted"}>
          {status === "applied" ? "Applied" : "Dismissed"}
        </p>
      )}
    </div>
  );
}
