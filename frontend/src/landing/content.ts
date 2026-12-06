/**
 * All landing-page copy lives here so it can be edited in one place.
 * Product demo data on the page is sample data, not a real team.
 */

export const NAV_LINKS = [
  { label: "Product", href: "#product" },
  { label: "Pricing", href: "#pricing" },
  { label: "About", href: "#about" },
] as const;

export const HERO = {
  title: "Film study, taken off your plate",
  sub:
    "stats.io watches the opponent's film for you, finds what they do and how often, and hands " +
    "your staff counters and game plan advice built for your team.",
  primary: "Try the product",
  secondary: "See pricing",
} as const;

export interface Tier {
  id: string;
  name: string;
  levels: string;
  price: string;
  period: string;
  features: string[];
  cta: string;
  featured?: boolean;
}

export const PRICING: Tier[] = [
  {
    id: "free",
    name: "Free",
    levels: "Test it out",
    price: "$0",
    period: "",
    features: [
      "Scout an opponent end to end",
      "Key Analysis, Detailed Analysis and Game Plan",
      "Assistant coach chat",
    ],
    cta: "Start free",
  },
  {
    id: "type1",
    name: "Type 1 Membership",
    levels: "High School and Club",
    price: "$1,000",
    period: "per year",
    features: ["5 accounts", "30 analyses", "$100 per extra analysis beyond 30"],
    cta: "Get started",
  },
  {
    id: "type2",
    name: "Type 2 Membership",
    levels: "College and Professional",
    price: "$5,000",
    period: "per year",
    features: ["10 accounts", "Unlimited analysis"],
    cta: "Get started",
  },
];

export const ABOUT = {
  title: "Why we built stats.io",
  paragraphs: [
    "It started with coaches. In interview after interview, they described the same thing: hours of " +
      "film every week just to learn what the next opponent likes to do, and too little time left to " +
      "plan how to stop it.",
    "We wanted to know if that was the whole picture, so we ran our own customer discovery with " +
      "coaches and analysts across levels. They confirmed it. The film is there; the time to study it " +
      "is not.",
    "Then we did the statistical analysis, to check which patterns actually hold up across " +
      "possessions. That is why every finding in stats.io says how often it was seen and how " +
      "confident it is, instead of a bare claim.",
  ],
  team: ["Oluwatoni Amarvi", "Reid Berry", "Kushal Mul", "Ethan Matz"],
} as const;

export const CLOSE = {
  title: "Your next opponent is already on film.",
  sub: "Upload a few clips and see the scouting report build itself.",
} as const;
