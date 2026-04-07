---
name: design-system-skill
description: Build production-grade UI using real brand design systems. Use this skill when the user wants to create interfaces inspired by a specific brand, extract design tokens from a site, or generate design system previews. Provides a large curated `references/` library plus helper scripts for extraction and preview generation.
license: Complete terms in LICENSE
---

This skill gives you two core capabilities:
1. **Use existing design systems** from `references/` — a large set of ready-to-use brand references
2. **Extract new design systems** from landing page URLs using the scripts in `Function/`

---

## Disclaimers

> **Playwright required** — The extraction scripts (`extract.py`) require Playwright and Chromium to be installed.
> If not installed, run:
> ```bash
> pip install playwright beautifulsoup4
> python -m playwright install chromium
> ```

> **Landing pages only** — The extractor works best on marketing/landing pages that use CSS custom properties (`--var`) in `:root`.
> It does **not** work well on:
> - Apps using CSS-in-JS (Discord, Slack, Linear app)
> - Tailwind-based sites (no CSS vars, utility classes only)
> - Figma/Framer exports (inline styles)
>
> For those, use the existing `references/` collection or write `DESIGN.md` manually.

---

## Folder Structure

```
design-system-skill/
├── SKILL.md                 ← main `design-system-skill` definition
├── Function/
│   ├── extract.py           ← scrape URL → generate all 4 files
│   └── generate_preview.py  ← generate previews from existing DESIGN.md
└── references/
    └── <brand>/
        ├── DESIGN.md
        ├── README.md
        ├── preview.html
        └── preview-dark.html
```

---

## What You Can Do

### 1. Use an existing design system

Read the `DESIGN.md` from any folder in `references/` and use it as your design reference when generating UI.

```
references/stripe/DESIGN.md     → Purple gradients, weight-300 elegance
references/vercel/DESIGN.md     → Black & white precision, Geist font
references/notion/DESIGN.md     → Warm minimalism, serif headings
references/claude/DESIGN.md     → Warm terracotta, parchment canvas
```

See `references/SKILL.md` for the full list of 58 brands.

### 2. Extract a new design system from a URL

Run `Function/extract.py` with a URL and folder name. It will automatically generate all 4 files:

```bash
cd design-system-skill
python Function/extract.py https://stripe.com stripe-new
python Function/extract.py https://resend.com resend-new
```

Output:
```
references/<folder>/
  DESIGN.md         ← 9-section design system doc
  README.md         ← brand overview
  preview.html      ← light mode token catalog
  preview-dark.html ← dark mode token catalog
```

### 3. Generate previews from an existing DESIGN.md

If you already have a `DESIGN.md` and just need to regenerate the preview files:

```bash
# Single folder
python Function/generate_preview.py references/mybrand

# All folders at once
python Function/generate_preview.py all
```

---

## Post-Generation Checklist

After running `extract.py`, **always verify the generated DESIGN.md** before using it. The scraper may miss tokens on JS-heavy sites.

Go through each section and confirm:

| # | Section | What to check |
|---|---------|---------------|
| 1 | Visual Theme | Does the description match the actual site feel? |
| 2 | Color Palette | Are there enough colors (aim for 8+)? Are accent/bg/text correct? |
| 3 | Typography | Is the font family name correct? Does the scale make sense? |
| 4 | Components | Are button/card/input styles filled in or just generic placeholders? |
| 5 | Layout | Is the spacing scale present? |
| 6 | Elevation | Are shadows populated or defaulted to generic values? |
| 7 | Do's & Don'ts | Are they specific to this brand or generic? |
| 8 | Responsive | Are breakpoints present? |
| 9 | Agent Prompt Guide | Does the quick reference match the actual palette? |

**If colors extracted are fewer than 5** — the site likely uses CSS-in-JS. Edit `DESIGN.md` manually using the site's public design docs or visual inspection.

**If font is wrong or generic** — inspect the site manually (`F12 → Computed → font-family`) and update section 3.

---

## How to Use a DESIGN.md (for AI agents)

1. Pick a brand from `references/` that matches the desired style
2. Read its `DESIGN.md`
3. Use the exact hex values, font families, spacing, and component patterns when generating UI
4. Do not guess or approximate — follow the tokens exactly

This root skill now acts as the repo’s **design system skill** entrypoint for brand-guided UI generation.

---

## Available Brands (58 total)

| Category | Brands |
|----------|--------|
| AI & ML | claude, cohere, elevenlabs, minimax, mistral.ai, ollama, opencode.ai, replicate, runwayml, together.ai, voltagent, x.ai |
| Dev Tools | cursor, expo, linear.app, lovable, mintlify, posthog, raycast, resend, sentry, supabase, superhuman, vercel, warp, zapier |
| Infrastructure | clickhouse, composio, hashicorp, mongodb, sanity, stripe |
| Design & Productivity | airtable, cal, clay, figma, framer, intercom, miro, notion, pinterest, webflow |
| Fintech | coinbase, kraken, revolut, wise |
| Enterprise | airbnb, apple, ibm, nvidia, spacex, spotify, uber |
| Car Brands | bmw, ferrari, lamborghini, renault, tesla |
