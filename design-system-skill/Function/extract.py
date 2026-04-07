#!/usr/bin/env python3
"""
extract.py — Scrape a website and generate DESIGN.md + preview.html + preview-dark.html

Usage:
  python extract.py <url> <folder-name>
  python extract.py https://slack.com slack
  python extract.py https://linear.app linear
"""

import re
import sys
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

# Import generators from generate_preview.py
sys.path.insert(0, str(Path(__file__).parent))
from generate_preview import parse_design_md, generate_light_html, generate_dark_html, generate_readme


# ─── Scraper ──────────────────────────────────────────────────────────────────

def scrape(url: str) -> dict:
    print(f"  Launching browser...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"  Fetching {url} ...")
        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(3000)

        data = page.evaluate("""() => {
            const result = { title: document.title, css_vars: {}, fonts: [], colors: [] };

            // CSS vars from :root inline style only (fast)
            try {
                const rootStyle = getComputedStyle(document.documentElement);
                // Read from first stylesheet that has :root rules (max 3 sheets, max 200 rules)
                let count = 0;
                for (const sheet of [...document.styleSheets].slice(0, 10)) {
                    try {
                        for (const rule of [...(sheet.cssRules || [])].slice(0, 300)) {
                            if (rule.selectorText === ':root' && rule.style) {
                                for (const prop of rule.style) {
                                    if (prop.startsWith('--')) {
                                        const val = rule.style.getPropertyValue(prop).trim();
                                        if (val) { result.css_vars[prop] = val; count++; }
                                    }
                                }
                            }
                            if (count > 200) break;
                        }
                    } catch(e) {}
                    if (count > 200) break;
                }
            } catch(e) {}

            // Fonts from key elements
            try {
                const fontSet = new Set();
                for (const el of document.querySelectorAll('body,h1,h2,p,button,a')) {
                    const ff = getComputedStyle(el).fontFamily;
                    if (ff) fontSet.add(ff.split(',')[0].replace(/['"]/g,'').trim());
                }
                result.fonts = [...fontSet].filter(f => f && f !== 'inherit').slice(0, 5);
            } catch(e) {}

            // Colors from key elements
            try {
                const colorSet = new Set();
                for (const sel of ['h1','h2','p','a','button','nav','header','footer','[class*="btn"]']) {
                    const el = document.querySelector(sel);
                    if (!el) continue;
                    const cs = getComputedStyle(el);
                    for (const prop of ['color','background-color','border-color']) {
                        const val = cs[prop];
                        if (val && val !== 'rgba(0, 0, 0, 0)' && val !== 'transparent') colorSet.add(val);
                    }
                }
                result.colors = [...colorSet].slice(0, 30);
            } catch(e) {}

            return result;
        }""")

        browser.close()
        return data


# ─── Token Extractor ──────────────────────────────────────────────────────────

def rgb_to_hex(rgb: str) -> str | None:
    """Convert rgb(r,g,b) or rgba(r,g,b,a) to #hex."""
    m = re.match(r"rgba?\((\d+),\s*(\d+),\s*(\d+)", rgb)
    if m:
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"#{r:02x}{g:02x}{b:02x}"
    return None


def is_hex(val: str) -> bool:
    return bool(re.match(r"^#[0-9a-fA-F]{3,8}$", val.strip()))


def extract_tokens(data: dict, url: str) -> dict:
    css_vars = data.get("css_vars", {})
    sampled_colors = data.get("colors", [])
    fonts = data.get("fonts", [])

    tokens = {
        "brand": url.split("//")[-1].split("/")[0].replace("www.", "").split(".")[0].capitalize(),
        "url": url,
        "title": data.get("title", ""),
        "colors": {},       # name -> hex
        "font_primary": fonts[0] if fonts else "system-ui",
        "font_all": fonts,
        "bg": "#ffffff",
        "text": "#111111",
        "accent": None,
        "dark_bg": None,
        "shadows": [],
        "radii": [],
    }

    # ── From CSS variables ────────────────────────────────────────────────────
    color_keywords = ["color", "bg", "background", "fill", "text", "foreground", "accent", "brand", "primary", "surface"]
    shadow_keywords = ["shadow", "elevation"]
    radius_keywords = ["radius", "rounded", "corner"]

    for prop, val in css_vars.items():
        val = val.strip()
        prop_lower = prop.lower()

        # Color vars
        if any(k in prop_lower for k in color_keywords):
            if is_hex(val):
                label = prop.lstrip("-").replace("-", " ").strip().title()
                tokens["colors"][label] = val
            elif val.startswith("rgb"):
                h = rgb_to_hex(val)
                if h:
                    label = prop.lstrip("-").replace("-", " ").strip().title()
                    tokens["colors"][label] = h

        # Shadow vars
        if any(k in prop_lower for k in shadow_keywords) and ("px" in val or "rgba" in val):
            tokens["shadows"].append({"name": prop, "value": val})

        # Radius vars
        if any(k in prop_lower for k in radius_keywords) and "px" in val:
            tokens["radii"].append({"name": prop, "value": val})

    # ── From sampled computed colors ─────────────────────────────────────────
    seen = set(tokens["colors"].values())
    for raw in sampled_colors:
        h = rgb_to_hex(raw) if raw.startswith("rgb") else (raw if is_hex(raw) else None)
        if h and h not in seen and h not in ("#000000", "#ffffff", "#00000000"):
            seen.add(h)
            tokens["colors"][f"Color {h}"] = h

    # ── Infer semantic roles ──────────────────────────────────────────────────
    all_hex = list(tokens["colors"].values())

    def luminance(h):
        try:
            h = h.lstrip("#")
            if len(h) == 3: h = "".join(c*2 for c in h)
            r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
            return 0.299*r + 0.587*g + 0.114*b
        except: return 128

    # Background: lightest or near-white
    light = [h for h in all_hex if luminance(h) > 220]
    if light: tokens["bg"] = light[0]

    # Dark bg
    dark = [h for h in all_hex if luminance(h) < 25]
    if dark: tokens["dark_bg"] = dark[0]

    # Text: very dark
    very_dark = [h for h in all_hex if 20 < luminance(h) < 80]
    if very_dark: tokens["text"] = very_dark[0]

    # Accent: colorful (not gray/white/black)
    def is_colorful(h):
        try:
            h = h.lstrip("#")
            if len(h) == 3: h = "".join(c*2 for c in h)
            r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
            mx, mn = max(r,g,b), min(r,g,b)
            return (mx - mn) > 40 and 30 < luminance(f"#{h}") < 220
        except: return False

    colorful = [h for h in all_hex if is_colorful(h)]
    if colorful: tokens["accent"] = colorful[0]
    elif all_hex: tokens["accent"] = all_hex[0]

    return tokens


# ─── DESIGN.md Generator ──────────────────────────────────────────────────────

def build_design_md(tokens: dict) -> str:
    brand = tokens["brand"]
    url = tokens["url"]
    accent = tokens["accent"] or "#000000"
    bg = tokens["bg"]
    text = tokens["text"]
    font = tokens["font_primary"]

    # Build color list
    color_lines = ""
    roles = {
        tokens["bg"]: "Page background",
        tokens["text"]: "Primary text",
        tokens["accent"]: "Brand accent / Primary CTA",
        tokens.get("dark_bg"): "Dark surface",
    }
    for name, hex_val in list(tokens["colors"].items())[:24]:
        role = roles.get(hex_val, "")
        color_lines += f"- **{name}** (`{hex_val}`): {role}\n"

    # Build shadow list
    shadow_lines = ""
    for s in tokens["shadows"][:4]:
        shadow_lines += f"- `{s['name']}`: `{s['value']}`\n"
    if not shadow_lines:
        shadow_lines = f"- Card shadow: `0 2px 8px rgba(0,0,0,0.08)`\n"

    # Build radius list
    radius_lines = ""
    for r in tokens["radii"][:6]:
        radius_lines += f"- `{r['name']}`: `{r['value']}`\n"
    if not radius_lines:
        radius_lines = "- Standard: `8px` (buttons), `12px` (cards)\n"

    # Font list
    font_list = ", ".join(f"`{f}`" for f in tokens["font_all"][:4]) or f"`{font}`"

    return f"""# Design System Inspiration of {brand}

## 1. Visual Theme & Atmosphere

Extracted from [{url}]({url}). This document captures the visual design tokens
observed from the live website including colors, typography, spacing, and component patterns.

**Key Characteristics:**
- Primary background: `{bg}`
- Primary text: `{text}`
- Brand accent: `{accent}`
- Font family: {font_list}

## 2. Color Palette & Roles

{color_lines}
## 3. Typography Rules

### Font Family
- **Primary**: `{font}`, fallbacks: `{", ".join(tokens["font_all"][1:3]) or "system-ui, sans-serif"}`

### Hierarchy

| Role | Size | Weight | Line Height |
|------|------|--------|-------------|
| Display | 48px | 700 | 1.1 |
| Heading 1 | 36px | 700 | 1.2 |
| Heading 2 | 28px | 600 | 1.3 |
| Heading 3 | 22px | 600 | 1.4 |
| UI / Body Large | 16px | 500 | 1.5 |
| Body | 14px | 400 | 1.6 |
| Caption | 12px | 400 | 1.5 |
| Label | 11px | 700 | 1.4 |

## 4. Component Stylings

### Buttons
- **Primary**: background `{accent}`, text `#ffffff`, radius `8px`, padding `10px 22px`
- **Outline**: border `1.5px solid`, background transparent, radius `8px`
- **Ghost**: text color `{accent}`, no border/background

### Cards
- Background: `{bg}`
- Border: `1px solid` border color
- Radius: `12px`
- Shadow: `0 2px 8px rgba(0,0,0,0.06)`

### Inputs
- Background: `{bg}`, border `1.5px solid`, radius `8px`
- Focus: accent-colored border + subtle ring

### Navigation
- Sticky header, background `{bg}`, bottom border separator

## 5. Layout Principles

### Spacing Scale
- Base unit: 4px
- Scale: 4, 8, 12, 16, 24, 32, 48, 64, 96px

### Grid
- Max content width: ~1100px, centered
- Gutters: 24px (desktop), 16px (mobile)

## 6. Depth & Elevation

{shadow_lines}
## 7. Do's and Don'ts

### Do
- Use `{accent}` for primary CTAs only
- Use `{text}` for primary text — avoid pure `#000000`
- Apply consistent border-radius throughout
- Use the spacing scale — avoid arbitrary values

### Don't
- Don't mix unrelated colors outside the palette
- Don't use font weights below 400 for UI text
- Don't skip focus states on interactive elements

## 8. Responsive Behavior

### Breakpoints
| Name | Width |
|------|-------|
| Mobile | < 768px |
| Tablet | 768px – 1024px |
| Desktop | > 1024px |

### Collapsing Strategy
- Navigation: full → hamburger menu
- Grid: multi-column → single column
- Font sizes: scale down ~10–15% on mobile

## 9. Agent Prompt Guide

### Quick Reference
- Background: `{bg}`
- Text: `{text}`
- Accent: `{accent}`
- Font: `{font}`

### Prompts
- "Build a landing page using `{accent}` as the primary CTA color, `{bg}` background, `{font}` font."
- "Create a card component: `{bg}` background, 12px radius, subtle shadow, `{font}` typography."
- "Design a navbar: sticky, `{bg}` background, `{accent}` active state, `{font}` font."
"""


# ─── Pipeline ─────────────────────────────────────────────────────────────────

def run(url: str, folder_name: str):
    base = Path(__file__).parent / "references"
    folder = base / folder_name
    folder.mkdir(parents=True, exist_ok=True)

    print(f"\n[1/4] Scraping {url}...")
    try:
        data = scrape(url)
    except Exception as e:
        print(f"  Error scraping: {e}")
        sys.exit(1)

    print(f"[2/4] Extracting tokens...")
    tokens = extract_tokens(data, url)
    print(f"  Brand  : {tokens['brand']}")
    print(f"  Colors : {len(tokens['colors'])}")
    print(f"  Font   : {tokens['font_primary']}")
    print(f"  Accent : {tokens['accent']}")

    print(f"[3/4] Writing DESIGN.md...")
    design_md = build_design_md(tokens)
    (folder / "DESIGN.md").write_text(design_md, encoding="utf-8")

    print(f"[4/4] Generating previews and README...")
    parsed = parse_design_md(design_md)
    (folder / "preview.html").write_text(generate_light_html(parsed), encoding="utf-8")
    (folder / "preview-dark.html").write_text(generate_dark_html(parsed), encoding="utf-8")
    (folder / "README.md").write_text(generate_readme(tokens["brand"], url), encoding="utf-8")

    print(f"\nDone. Files saved to: {folder}")
    print(f"  references/{folder_name}/DESIGN.md")
    print(f"  references/{folder_name}/README.md")
    print(f"  references/{folder_name}/preview.html")
    print(f"  references/{folder_name}/preview-dark.html")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 3:
        print("Usage: python extract.py <url> <folder-name>")
        print("  e.g. python extract.py https://slack.com slack")
        print("  e.g. python extract.py https://linear.app linear")
        sys.exit(1)

    url = sys.argv[1]
    folder_name = sys.argv[2].lower().replace(" ", "-")

    if not url.startswith("http"):
        url = "https://" + url

    run(url, folder_name)


if __name__ == "__main__":
    main()
