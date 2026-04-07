<div align="center">

# Design System Skill

<strong>Build brand-inspired UI with real <code>DESIGN.md</code> references, preview catalogs, and extraction tools for AI agents.</strong>

<p>
  <img src="https://img.shields.io/badge/skill-design--system-7c3aed?style=flat-square" alt="Skill Type" />
  <img src="https://img.shields.io/badge/references-58%2B-10b981?style=flat-square" alt="References" />
  <img src="https://img.shields.io/badge/format-DESIGN.md-111827?style=flat-square" alt="Format" />
  <a href="https://stitch.withgoogle.com/docs/design-md/overview/">
    <img src="https://img.shields.io/badge/compatible-Google%20Stitch-2563eb?style=flat-square" alt="Google Stitch" />
  </a>
</p>

</div>

---

## Summary

`design-system-skill` is a reusable skill library for generating production-grade UI from real brand design systems.

It gives you:
- curated `DESIGN.md` references from well-known brands,
- ready-made `preview.html` and `preview-dark.html` catalogs,
- a scraper to generate new design systems from landing pages,
- a preview generator for existing `DESIGN.md` files.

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

## Find / Install

If your setup supports skill discovery, you can try:

```bash
npx skills find design system
npx skills find design-system-skill
```

If you are using this repo locally, keep the folder name as-is and use the skill from:

```text
design-system-skill/SKILL.md
```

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
