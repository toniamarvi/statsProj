# Design

stats.io uses a Linear-inspired light theme (pinned by the team): black ink on white and very light gray,
dark grays for secondary text, hairline borders, no accent color.

## Tokens (`frontend/src/styles.css` `:root`)

| Token | Value | Use |
| --- | --- | --- |
| `--ink` / `--text` | `#08090a` | Text, primary buttons, user chat bubbles, focus rings |
| `--text-2` | `#3c3f44` | Secondary body text (dark gray) |
| `--muted` | `#62666d` | Labels, hints, meta |
| `--surface` | `#ffffff` | Cards, panels, landing page |
| `--subtle` / `--bg` | `#f7f8f8` | App background, tiles, assistant bubbles (very light gray) |
| `--line` / `--line-strong` | `#e6e7e9` / `#d0d3d8` | Hairline borders / input and secondary-button borders |
| `--ok`, `--warn`, `--err` (+ `-soft`) | green, amber, red | Only for confidence chips, statuses, and errors |

## Type

Inter Variable, self-hosted (`@fontsource-variable/inter`), with `cv11` and `ss03`. Headings are weight
600-620, tracked -0.012em to -0.035em by size. Hero: `clamp(2.6rem, 6vw, 4.5rem)`. Numbers in tables
and prices use tabular figures.

## Components

- Buttons: 8px radius. Primary is black with white text; secondary is white with a `--line-strong` border.
  Landing buttons (`.lbtn`) are 44px tall.
- Cards and tiles: 1px `--line` border, 12-14px radius, no colored edges. Card kind is a small dot plus a label.
- Icons: lucide-react at 12-16px. No unicode glyphs as icons.
- Logo: `components/Logo.tsx`, a black rounded square with a half-court arc and key, plus the "stats.io" wordmark.

## Motion (Motion, `motion/react`)

- Ease `[0.16, 1, 0.3, 1]`, 0.4-1.4s.
- Entrances un-blur and rise (`blur(6-10px)`, 12-24px).
- The hero product window tilts from `rotateX(22deg)` to flat.
- Signature moment: the scripted assistant-coach chat in the hero (`landing/useChatScript.ts`). It types,
  streams the answer, and applies a proposal that updates a card's counter.
- `MotionConfig reducedMotion="user"`. With reduced motion, the demo shows the finished conversation.

## Surfaces

- `/`: the landing page (`frontend/src/landing/`). All copy, pricing, and the team list live in `landing/content.ts`.
- `/app` and the game routes: the product, using the same tokens.
