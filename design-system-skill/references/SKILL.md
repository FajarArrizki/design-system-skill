---
name: base-design-system
description: Use real brand design systems to generate production-grade UI. When the user asks to build UI inspired by or matching a specific brand, read the matching `DESIGN.md` from the `references/` folder and use it as the base design system reference.
license: Complete terms in LICENSE
---

This skill gives you access to a curated library of brand design systems extracted from real developer-focused websites. Each one is a plain-text `DESIGN.md` file that defines colors, typography, components, spacing, and more — ready to be used as a base design system reference when generating UI.

## How to Use

1. **Identify the brand** the user wants to match (explicit or closest match).
2. **Read the `DESIGN.md`** from the corresponding folder (relative to this file's location).
3. **Generate UI** that strictly follows the tokens, typography, and component patterns defined in that file.

> Always read the chosen `DESIGN.md` before generating code. Do not guess or approximate — use the exact hex values, font families, and spacing rules from the file. All brand folders are located in the same directory as this `SKILL.md` file.

This `references/` directory serves as the repo’s **base design system library**.

## Available Design Systems

### AI & Machine Learning
| Folder | Brand | Style |
|--------|-------|-------|
| `claude/` | Claude | Warm terracotta, parchment canvas, serif editorial |
| `cohere/` | Cohere | Vibrant gradients, data-rich dashboard |
| `elevenlabs/` | ElevenLabs | Dark cinematic, audio-waveform aesthetic |
| `minimax/` | Minimax | Bold dark, neon accents |
| `mistral.ai/` | Mistral AI | French minimalism, purple-toned |
| `ollama/` | Ollama | Terminal-first, monochrome |
| `opencode.ai/` | OpenCode AI | Developer-centric dark theme |
| `replicate/` | Replicate | Clean white canvas, code-forward |
| `runwayml/` | RunwayML | Cinematic dark, media-rich |
| `together.ai/` | Together AI | Technical, blueprint-style |
| `voltagent/` | VoltAgent | Void-black, emerald accent, terminal-native |
| `x.ai/` | xAI | Stark monochrome, futuristic minimalism |

### Developer Tools & Platforms
| Folder | Brand | Style |
|--------|-------|-------|
| `cursor/` | Cursor | Sleek dark, gradient accents |
| `expo/` | Expo | Dark theme, code-centric |
| `linear.app/` | Linear | Ultra-minimal, purple accent |
| `lovable/` | Lovable | Playful gradients, friendly dev |
| `mintlify/` | Mintlify | Clean, green-accented, reading-optimized |
| `posthog/` | PostHog | Playful, developer-friendly dark UI |
| `raycast/` | Raycast | Sleek dark chrome, vibrant gradients |
| `resend/` | Resend | Minimal dark, monospace accents |
| `sentry/` | Sentry | Dark dashboard, pink-purple accent |
| `supabase/` | Supabase | Dark emerald, code-first |
| `superhuman/` | Superhuman | Premium dark, keyboard-first, purple glow |
| `vercel/` | Vercel | Black & white precision, Geist font |
| `warp/` | Warp | Dark IDE-like, block-based command UI |
| `zapier/` | Zapier | Warm orange, illustration-driven |

### Infrastructure & Cloud
| Folder | Brand | Style |
|--------|-------|-------|
| `clickhouse/` | ClickHouse | Yellow-accented, technical docs |
| `composio/` | Composio | Modern dark, colorful integration icons |
| `hashicorp/` | HashiCorp | Enterprise-clean, black & white |
| `mongodb/` | MongoDB | Green branding, developer documentation |
| `sanity/` | Sanity | Red accent, content-first editorial |
| `stripe/` | Stripe | Purple gradients, weight-300 elegance |

### Design & Productivity
| Folder | Brand | Style |
|--------|-------|-------|
| `airtable/` | Airtable | Colorful, friendly, structured data |
| `cal/` | Cal.com | Clean neutral, developer simplicity |
| `clay/` | Clay | Organic shapes, soft gradients |
| `figma/` | Figma | Vibrant multi-color, playful professional |
| `framer/` | Framer | Bold black & blue, motion-first |
| `intercom/` | Intercom | Friendly blue, conversational UI |
| `miro/` | Miro | Bright yellow, infinite canvas |
| `notion/` | Notion | Warm minimalism, serif headings |
| `pinterest/` | Pinterest | Red accent, masonry grid, image-first |
| `webflow/` | Webflow | Blue-accented, polished marketing |

### Fintech & Crypto
| Folder | Brand | Style |
|--------|-------|-------|
| `coinbase/` | Coinbase | Clean blue, trust-focused, institutional |
| `kraken/` | Kraken | Purple-accented dark, data-dense |
| `revolut/` | Revolut | Sleek dark, gradient cards |
| `wise/` | Wise | Bright green, friendly and clear |

### Enterprise & Consumer
| Folder | Brand | Style |
|--------|-------|-------|
| `airbnb/` | Airbnb | Warm coral, photography-driven, rounded |
| `apple/` | Apple | Premium white space, SF Pro, cinematic |
| `ibm/` | IBM | Carbon design system, structured blue |
| `nvidia/` | NVIDIA | Green-black energy, technical power |
| `spacex/` | SpaceX | Stark black & white, full-bleed, futuristic |
| `spotify/` | Spotify | Vibrant green on dark, bold type |
| `uber/` | Uber | Bold black & white, tight type, urban |

### Car Brands
| Folder | Brand | Style |
|--------|-------|-------|
| `bmw/` | BMW | Dark premium, German engineering |
| `ferrari/` | Ferrari | Chiaroscuro editorial, Ferrari Red, sparse |
| `lamborghini/` | Lamborghini | True black, gold accent, Neo-Grotesk |
| `renault/` | Renault | Aurora gradients, NouvelR typeface |
| `tesla/` | Tesla | Radical subtraction, cinematic photography |

## What Each DESIGN.md Contains

Every file follows the same 9-section format:

| # | Section | What it defines |
|---|---------|----------------|
| 1 | Visual Theme & Atmosphere | Mood, density, design philosophy |
| 2 | Color Palette & Roles | Semantic names + hex values + functional roles |
| 3 | Typography Rules | Font families, size scale, hierarchy |
| 4 | Component Stylings | Buttons, cards, inputs, navigation, states |
| 5 | Layout Principles | Spacing scale, grid system, whitespace |
| 6 | Depth & Elevation | Shadow system, surface hierarchy |
| 7 | Do's and Don'ts | Design guardrails and anti-patterns |
| 8 | Responsive Behavior | Breakpoints, touch targets, collapsing strategy |
| 9 | Agent Prompt Guide | Quick color reference, ready-to-use prompts |
