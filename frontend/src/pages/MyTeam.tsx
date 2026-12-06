import { useEffect, useState } from "react";
import { api } from "../api";
import { ListEditor } from "../components/ListEditor";
import {
  PACE_LABELS,
  SCHEME_LABELS,
  type DefensiveScheme,
  type Pace,
  type TeamProfile,
  type TeamProfileInput,
} from "../types";

const EMPTY: TeamProfileInput = {
  team_name: "",
  pace: "moderate",
  offensive_style: "",
  defensive_scheme: "man_switch",
  strengths: [],
  weaknesses: [],
  notes: "",
};

type LoadState = "loading" | "ready" | "error";
type SaveState = "idle" | "saving" | "saved" | "error";

function toInput(p: TeamProfile): TeamProfileInput {
  const { updated_at: _u, is_set: _s, ...input } = p;
  return input;
}

export function MyTeam() {
  const [load, setLoad] = useState<LoadState>("loading");
  const [loadError, setLoadError] = useState("");
  const [form, setForm] = useState<TeamProfileInput>(EMPTY);
  const [saved, setSaved] = useState<TeamProfileInput>(EMPTY);
  const [save, setSave] = useState<SaveState>("idle");
  const [saveError, setSaveError] = useState("");

  const fetchProfile = () => {
    setLoad("loading");
    api
      .getProfile()
      .then((p) => {
        const input = toInput(p);
        setForm(input);
        setSaved(input);
        setLoad("ready");
      })
      .catch((e: Error) => {
        setLoadError(e.message);
        setLoad("error");
      });
  };

  useEffect(fetchProfile, []);

  const dirty = JSON.stringify(form) !== JSON.stringify(saved);
  const set = <K extends keyof TeamProfileInput>(key: K, value: TeamProfileInput[K]) => {
    setForm((f) => ({ ...f, [key]: value }));
    setSave("idle");
  };

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSave("saving");
    try {
      const input = toInput(await api.saveProfile(form));
      setForm(input);
      setSaved(input);
      setSave("saved");
    } catch (err) {
      setSaveError((err as Error).message);
      setSave("error");
    }
  };

  if (load === "loading") return <p className="muted">Loading your team…</p>;
  if (load === "error")
    return (
      <div className="notice error">
        <p>{loadError}</p>
        <button onClick={fetchProfile}>Try again</button>
      </div>
    );

  return (
    <form className="card form" onSubmit={onSubmit}>
      <header>
        <h1>My Team</h1>
        <p className="muted">
          Describe your own team once. This never appears on a dashboard; the AI uses it behind the
          scenes to tailor every scouting report and game plan to how you play.
        </p>
      </header>

      <label className="field">
        <span>Team name</span>
        <input
          value={form.team_name}
          maxLength={120}
          placeholder="e.g. Lincoln High Varsity"
          onChange={(e) => set("team_name", e.target.value)}
        />
      </label>

      <div className="grid2">
        <label className="field">
          <span>Pace</span>
          <select value={form.pace} onChange={(e) => set("pace", e.target.value as Pace)}>
            {Object.entries(PACE_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Main defense</span>
          <select
            value={form.defensive_scheme}
            onChange={(e) => set("defensive_scheme", e.target.value as DefensiveScheme)}
          >
            {Object.entries(SCHEME_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>

      <label className="field">
        <span>Offensive style</span>
        <textarea
          rows={2}
          maxLength={1000}
          value={form.offensive_style}
          placeholder="e.g. 5-out motion, lots of ball screens for our point guard, we hunt corner threes"
          onChange={(e) => set("offensive_style", e.target.value)}
        />
      </label>

      <ListEditor
        label="Strengths"
        hint="What wins you games."
        placeholder="e.g. Perimeter defense"
        items={form.strengths}
        onChange={(v) => set("strengths", v)}
      />
      <ListEditor
        label="Weaknesses"
        hint="What opponents can attack."
        placeholder="e.g. Rim protection"
        items={form.weaknesses}
        onChange={(v) => set("weaknesses", v)}
      />

      <label className="field">
        <span>Anything else the AI should know</span>
        <textarea
          rows={2}
          maxLength={2000}
          value={form.notes}
          placeholder="e.g. Our starting center is out this month"
          onChange={(e) => set("notes", e.target.value)}
        />
      </label>

      <footer className="row">
        <button type="submit" disabled={!dirty || save === "saving"}>
          {save === "saving" ? "Saving…" : "Save"}
        </button>
        {save === "saved" && !dirty && <span className="ok">Saved</span>}
        {save === "error" && <span className="err">{saveError}</span>}
        {dirty && save !== "error" && <span className="muted">Unsaved changes</span>}
      </footer>
    </form>
  );
}
