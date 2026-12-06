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
