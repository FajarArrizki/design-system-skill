# Design System Skill

**Build brand-inspired UI with real `DESIGN.md` references, preview catalogs, and extraction tools for AI agents. Use this skill to guide UI generation with proven brand tokens instead of vague visual guesses.**

<p>
  <img src="https://img.shields.io/badge/skill-design--system-7c3aed?style=flat-square" alt="Skill Type" />
  <img src="https://img.shields.io/badge/references-58%2B-10b981?style=flat-square" alt="References" />
  <img src="https://img.shields.io/badge/format-DESIGN.md-111827?style=flat-square" alt="Format" />
  <a href="https://stitch.withgoogle.com/docs/design-md/overview/">
    <img src="https://img.shields.io/badge/compatible-Google%20Stitch-2563eb?style=flat-square" alt="Google Stitch" />
  </a>
</p>

---

## Summary

`design-system-skill` is a reusable skill library for generating production-grade UI from real brand design systems. Instead of asking an AI agent to "make it look modern" or "make it feel like Stripe," this skill gives the agent structured references it can actually follow.

It helps with:
- curated `DESIGN.md` references from well-known brands,
- ready-made `preview.html` and `preview-dark.html` catalogs,
- a scraper to generate new design systems from landing pages,
- a preview generator for existing `DESIGN.md` files,
- brand-guided prompting for more consistent landing pages and product UI.

This is especially useful for designers, frontend developers, and AI workflow builders who want **repeatable visual direction** across pages, components, and experiments.

> In this repo, the actual skill lives inside the `design-system-skill/` folder.

---

## Quick Reference

| Item | Path | Purpose |
|------|------|---------|
| Main skill | `design-system-skill/SKILL.md` | Entrypoint for the design-system skill |
| Reference library | `design-system-skill/references/` | Ready-to-use brand design systems |
| Extractor | `design-system-skill/Function/extract.py` | Scrape a landing page and generate a new design system |
| Preview generator | `design-system-skill/Function/generate_preview.py` | Regenerate preview files from a `DESIGN.md` |

---

## Install / Setup

### Option 1 — Install from GitHub with `skills` CLI

These commands were verified with the repo:

```bash
npx skills find "design system"
npx skills add FajarArrizki/design-system-skill -g --all -y
npx skills ls -g
```

If installed globally, the skill will appear in a path like:

```text
~/.agents/skills/design-system-skill
```

### Option 2 — Use it directly from this repo

If you are working locally in this repository, keep the folder name as-is and reference:

```text
design-system-skill/SKILL.md
```

### Optional maintenance commands

```bash
npx skills init design-system-skill
npx skills update
```

- `init` is useful when authoring or scaffolding a skill.
- `update` checks for updates across installed skills.

---

## How to Use

### 1) Use an existing brand reference
Pick a brand from `design-system-skill/references/`, then use its `DESIGN.md` as your source of truth.

Examples:
- `design-system-skill/references/stripe/DESIGN.md`
- `design-system-skill/references/vercel/DESIGN.md`
- `design-system-skill/references/notion/DESIGN.md`
- `design-system-skill/references/claude/DESIGN.md`

### 2) Extract a new design system from a URL

```bash
cd design-system-skill
pip install playwright beautifulsoup4
python -m playwright install chromium
python Function/extract.py https://stripe.com stripe-new
```

This generates:

```text
references/stripe-new/
  DESIGN.md
  README.md
  preview.html
  preview-dark.html
```

### 3) Regenerate previews from an existing `DESIGN.md`

```bash
cd design-system-skill
python Function/generate_preview.py references/stripe
python Function/generate_preview.py all
```

## Example Prompts

Use prompts like these with your agent:

- `Use design-system-skill and create a SaaS landing page inspired by Vercel.`
- `Read references/stripe/DESIGN.md and build a fintech pricing section with the same visual tone.`
- `Use the Claude reference and design a warm editorial AI landing page with serif headings.`
- `Extract a design system from https://example.com and generate DESIGN.md plus preview files.`
- `Create a dashboard inspired by Linear using the closest reference in design-system-skill.`
- `Read references/notion/DESIGN.md and build a minimal docs homepage with soft surfaces.`
- `Generate a hero section, feature grid, and CTA banner using the Supabase-inspired design language.`
- `Compare Vercel, Stripe, and Framer references and recommend the best one for a developer tool homepage.`

---

## What Each Reference Includes

Each brand folder usually contains:

| File | Purpose |
|------|---------|
| `DESIGN.md` | Main design system reference for agents |
| `README.md` | Short brand summary |
| `preview.html` | Light-mode preview catalog |
| `preview-dark.html` | Dark-mode preview catalog |

Every `DESIGN.md` follows a 9-part structure:

1. Visual Theme & Atmosphere  
2. Color Palette & Roles  
3. Typography Rules  
4. Component Stylings  
5. Layout Principles  
6. Depth & Elevation  
7. Do’s and Don’ts  
8. Responsive Behavior  
9. Agent Prompt Guide

---

## Example Reference Categories

| Category | Sample Brands |
|----------|---------------|
| AI & ML | `claude`, `cohere`, `ollama`, `runwayml` |
| Dev Tools | `cursor`, `expo`, `linear.app`, `vercel`, `warp` |
| Design & Productivity | `figma`, `framer`, `notion`, `webflow` |
| Fintech | `stripe`, `coinbase`, `kraken`, `wise` |
| Enterprise | `airbnb`, `apple`, `ibm`, `spotify`, `uber` |
| Automotive | `bmw`, `ferrari`, `lamborghini`, `tesla` |

---

## Repo Structure

```text
.
├── README.md
└── design-system-skill/
    ├── SKILL.md
    ├── Function/
    │   ├── extract.py
    │   └── generate_preview.py
    └── references/
        └── <brand>/
            ├── DESIGN.md
            ├── README.md
            ├── preview.html
            └── preview-dark.html
```

---

## Best For

- brand-inspired landing pages,
- marketing sites and product pages,
- AI-assisted UI generation,
- fast visual prototyping with consistent tokens.

## Limitations

The extractor works best on marketing pages that expose usable CSS variables. It is less reliable on:
- heavy CSS-in-JS apps,
- Tailwind-only sites,
- highly dynamic app dashboards,
- exports with mostly inline styles.

If extraction quality is weak, use the existing `references/` library or refine the generated `DESIGN.md` manually.

---

## License

MIT License — see `LICENSE`.

This repository is intended to help agents generate consistent UI from publicly visible design cues. Use it for inspiration and structured implementation guidance, not for 1:1 cloning of proprietary brand work.
