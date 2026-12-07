// Mirrors backend/app/models.py

export type Pace = "slow" | "moderate" | "fast";

export type DefensiveScheme =
  | "man_drop"
  | "man_switch"
  | "man_hedge"
  | "pack_line"
  | "zone_2_3"
  | "zone_1_3_1"
  | "full_court_press"
  | "mixed";

export interface TeamProfileInput {
  team_name: string;
  pace: Pace;
  offensive_style: string;
  defensive_scheme: DefensiveScheme;
  strengths: string[];
  weaknesses: string[];
  notes: string;
}

export interface TeamProfile extends TeamProfileInput {
  updated_at: string | null;
  is_set: boolean;
}

export const PACE_LABELS: Record<Pace, string> = {
  slow: "Slow / half-court",
  moderate: "Moderate",
  fast: "Fast / transition",
};

export const SCHEME_LABELS: Record<DefensiveScheme, string> = {
  man_drop: "Man, drop on ball screens",
  man_switch: "Man, switch screens",
  man_hedge: "Man, hedge ball screens",
  pack_line: "Pack-line man",
  zone_2_3: "2-3 zone",
  zone_1_3_1: "1-3-1 zone",
  full_court_press: "Full-court press",
  mixed: "Mixed defenses",
};

// --- Games -------------------------------------------------------------------

export type Level = "nba" | "g_league" | "eybl" | "high_school" | "aau" | "other";

export const LEVEL_LABELS: Record<Level, string> = {
  nba: "NBA",
  g_league: "G League",
  eybl: "EYBL / Nike AAU",
  high_school: "High school varsity",
  aau: "AAU club",
  other: "Other",
};

/** Levels offered when creating a game; older games may still carry the others. */
export const NEW_GAME_LEVELS: Level[] = ["nba", "high_school"];

export interface GameInput {
  opponent: string;
  level: Level;
  nba_team_id: number | null;
  game_date: string | null;
  notes: string;
}

export interface Game extends GameInput {
  id: number;
  created_at: string;
}

export interface NbaTeam {
  id: number;
  full_name: string;
  abbreviation: string;
  city: string;
  nickname: string;
}

export interface PlayerInput {
  jersey: string;
  name: string;
  position: string;
  is_starter: boolean;
  nba_player_id?: number | null;
}

export interface Player extends PlayerInput {
  id: number;
}

export interface RosterSuggestion {
  players: PlayerInput[];
  source: string;
  message: string;
}

export type ClipStatus = "queued" | "analyzing" | "done" | "failed";
export type JobStatus = "idle" | "running" | "ready" | "failed";

export interface Clip {
  id: number;
  filename: string;
  status: ClipStatus;
  summary: string;
  error: string;
  duration_sec: number | null;
  possessions: number;
  created_at: string;
}

// --- Report --------------------------------------------------------------------

export type CardKind = "team" | "starter" | "bench" | "action";
export type Confidence = "high" | "medium" | "low";

export interface Evidence {
  clip_id: number;
  timestamp_sec: number;
  frame_url: string | null;
  note: string;
}

export interface ActionCardData {
  key: string;
  kind: CardKind;
  title: string;
  player: string | null;
  action: string;
  tendency: string;
  counter: string;
  seen: number | null;
  opportunities: number | null;
  confidence: Confidence;
  sources: string;
  evidence: Evidence[];
  /** Plain-language versions for the card face (empty on older reports). */
  headline?: string;
  simple?: string;
  simple_counter?: string;
  decoys?: string[];
  counter_decoys?: string[];
}

export interface PlayerReport {
  player: string;
  is_starter: boolean;
  role: string;
  favorite_spots: string;
  strong_hand: string;
  shot_profile: string;
  how_to_guard: string;
}

export interface TeamTendencies {
  sets: string[];
  pace: string;
  transition: string;
  defenses: string[];
  other: string[];
}

export interface Matchup {
  opponent_player: string;
  assignment: string;
}

export interface GamePlan {
  defensive_keys: string[];
  offensive_keys: string[];
  matchups: Matchup[];
}

export interface ReportData {
  summary: string;
  cards: ActionCardData[];
  bench_cards: ActionCardData[];
  starter_reports: PlayerReport[];
  bench_reports: PlayerReport[];
  team_tendencies: TeamTendencies;
  matchup_adjustments: string[];
  game_plan: GamePlan;
  clip_count: number;
  used_nba_stats: boolean;
  needs_roster: boolean;
}

export interface ShotZone {
  zone: string;
  made: number;
  attempts: number;
}

export interface ShotChart {
  player: string;
  jersey: string;
  sources: string[];
  made: number;
  attempts: number;
  zones: ShotZone[];
}

export interface SimOption {
  id: string;
  text: string;
  /** Counter options: what happens on the replay if you pick this. */
  result?: string;
}

export type SimPlay = "pick_and_roll" | "isolation" | "spot_up" | "post_up" | "transition" | "off_screen";
export type SimOutcome =
  | "drive_left"
  | "drive_right"
  | "pull_up"
  | "roll"
  | "pop"
  | "kick_out"
  | "shoot"
  | "post_score";

export interface SimScenario {
  key: string;
  card_key: string;
  title: string;
  play: SimPlay;
  outcome: SimOutcome;
  handler: string;
  screener: string | null;
  you_guard: string;
  question: string;
  options: SimOption[];
  answer: string;
  counter_question: string;
  counter_options: SimOption[];
  counter_answer: string;
  why: string;
  confidence: Confidence;
}

export interface Simulation {
  game_id: number;
  opponent: string;
  ready: boolean;
  reason: string;
  starters: string[];
  scenarios: SimScenario[];
}

export interface Dashboard {
  game: Game;
  roster: Player[];
  clips: Clip[];
  report: { status: JobStatus; error: string; updated_at: string | null; data: ReportData | null };
  nba_stats: { status: JobStatus; error: string; fetched_at: string | null; data: unknown } | null;
  clips_required: boolean;
  can_build_report: boolean;
  needs_roster: boolean;
  busy: boolean;
  shot_charts: ShotChart[];
}

// --- Chat & meta ---------------------------------------------------------------

export interface Proposal {
  type: "game_plan" | "team_profile";
  summary: string;
  game_plan?: GamePlan;
  team_profile?: TeamProfileInput;
}

export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  proposal: Proposal | null;
  proposal_status: "pending" | "applied" | "dismissed" | null;
  created_at: string;
}

export interface Meta {
  ai_mode: "gemini" | "demo";
  ai_model: string | null;
  max_clip_seconds: number;
  max_clip_mb: number;
}
