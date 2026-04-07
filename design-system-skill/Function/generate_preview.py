#!/usr/bin/env python3
"""
generate_preview.py — Generate preview.html and preview-dark.html from DESIGN.md

Usage:
  python generate_preview.py references/slack       # single folder
  python generate_preview.py references/slack/DESIGN.md  # direct file
  python generate_preview.py all                    # all folders in references/
  python generate_preview.py                        # same as 'all'
"""

import re
import sys
from pathlib import Path


# ─── Parser ───────────────────────────────────────────────────────────────────

def parse_design_md(content: str) -> dict:
    tokens = {
        "brand_name": "",
        "colors": [],
        "font_family": "",
        "font_google": "",
        "bg_color": "#ffffff",
        "text_color": "#111111",
        "accent_color": "#0070f3",
        "dark_bg": "#0f0f0f",
    }

    # Brand name
    m = re.search(r"# Design System Inspiration of (.+)", content)
    if m:
        tokens["brand_name"] = m.group(1).strip()

    # Colors: **Name** (`#hex`): role
    for name, hex_val, role in re.findall(
        r"\*\*([^*]+)\*\*\s*\(`(#[0-9a-fA-F]{3,8})`\)[:\s]*([^\n]*)", content
    ):
        tokens["colors"].append({
            "name": name.strip(),
            "hex": hex_val.strip(),
            "role": role.strip()[:60],
        })

    # Font family — first match after "Primary" or "Font Family"
    m = re.search(
        r"(?:\*\*Primary\*\*|Font(?:\s+Family)?)[^`\n]*[:`]\s*[`\"]?([A-Za-z][A-Za-z0-9 \-]+)",
        content, re.IGNORECASE,
    )
    if m:
        tokens["font_family"] = m.group(1).strip().rstrip(",")

    # Try to detect Google Fonts
    m = re.search(r"fonts\.googleapis\.com/css2\?family=([A-Za-z+]+)", content)
    if m:
        tokens["font_google"] = m.group(1).replace("+", " ")

    # Classify colors into roles
    for c in tokens["colors"]:
        rl = (c["role"] + " " + c["name"]).lower()
        hx = c["hex"]
        if any(k in rl for k in ["background", "canvas", "page bg", "white", "surface bg"]):
            if tokens["bg_color"] == "#ffffff":
                tokens["bg_color"] = hx
        if any(k in rl for k in ["primary text", "text color", "near black", "foreground", "body text"]):
            if tokens["text_color"] == "#111111":
                tokens["text_color"] = hx
        if any(k in rl for k in ["primary cta", "brand accent", "brand color", "cta", "primary button", "accent"]):
            if tokens["accent_color"] == "#0070f3":
                tokens["accent_color"] = hx

    # Fallback accent — first non-neutral color
    if tokens["accent_color"] == "#0070f3" and tokens["colors"]:
        tokens["accent_color"] = tokens["colors"][0]["hex"]

    # Fallback text — darkest color
    if tokens["text_color"] == "#111111" and tokens["colors"]:
        darkest = min(tokens["colors"], key=lambda c: _luminance(c["hex"]))
        if _luminance(darkest["hex"]) < 80:
            tokens["text_color"] = darkest["hex"]

    # Dark bg — look for void/dark surface values
    m = re.search(
        r"(?:void|dark[- ]?bg|dark[- ]?surface|near[- ]?black)[^\n]*`(#[0-9a-fA-F]{6})`",
        content, re.IGNORECASE,
    )
    if m:
        tokens["dark_bg"] = m.group(1)
    else:
        # Pick darkest color as dark bg
        dark_candidates = [c for c in tokens["colors"] if _luminance(c["hex"]) < 30]
        if dark_candidates:
            tokens["dark_bg"] = dark_candidates[0]["hex"]

    return tokens


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _luminance(hex_color: str) -> float:
    try:
        h = hex_color.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return 0.299 * r + 0.587 * g + 0.114 * b
    except Exception:
        return 128


def _is_dark(hex_color: str) -> bool:
    return _luminance(hex_color) < 128


def _adjust(hex_color: str, amount: int) -> str:
    try:
        h = hex_color.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r = max(0, min(255, int(h[0:2], 16) + amount))
        g = max(0, min(255, int(h[2:4], 16) + amount))
        b = max(0, min(255, int(h[4:6], 16) + amount))
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return "#1a1a1a"


def _color_swatches(colors: list) -> str:
    html = ""
    for c in colors[:18]:
        html += (
            f'<div class="color-swatch">'
            f'<div class="color-swatch-block" style="background:{c["hex"]}"></div>'
            f'<div class="color-swatch-info">'
            f'<div class="color-swatch-name">{c["name"]}</div>'
            f'<div class="color-swatch-hex">{c["hex"]}</div>'
            f'<div class="color-swatch-role">{c["role"]}</div>'
            f"</div></div>\n"
        )
    return html


def _google_font_link(tokens: dict) -> str:
    name = tokens.get("font_google") or tokens.get("font_family", "")
    if not name or any(x in name.lower() for x in ["system", "-apple", "arial", "helvetica", "custom", "proprietary"]):
        return ""
    fname = name.strip().replace(" ", "+")
    return (
        f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'<link href="https://fonts.googleapis.com/css2?family={fname}:wght@400;500;600;700&display=swap" rel="stylesheet">'
    )


# ─── HTML Templates ───────────────────────────────────────────────────────────

_SHARED_COMPONENTS = """
<nav class="nav">
  <a class="nav-brand" href="#">{brand}</a>
  <ul class="nav-links">
    <li><a href="#colors">Colors</a></li>
    <li><a href="#type">Type</a></li>
    <li><a href="#buttons">Buttons</a></li>
    <li><a href="#cards">Cards</a></li>
    <li><a href="#forms">Forms</a></li>
  </ul>
</nav>

<section class="hero">
  <h1>Design System: <span class="accent">{brand}</span></h1>
  <p>Token catalog from DESIGN.md — colors, typography, components, spacing.</p>
  <div class="hero-btns">
    <a class="btn btn-primary" href="#">Get Started</a>
    <a class="btn btn-outline" href="#">Learn More</a>
  </div>
</section>
<hr class="divider">

<section class="section" id="colors">
  <div class="label">01 / Colors</div>
  <h2 class="title">Color Palette</h2>
  <div class="color-grid">{swatches}</div>
</section>
<hr class="divider">

<section class="section" id="type">
  <div class="label">02 / Typography</div>
  <h2 class="title">Type Scale</h2>
  <div class="type-sample"><div style="font-size:36px;font-weight:700;line-height:1.1">Display</div><div class="meta">36px / 700</div></div>
  <div class="type-sample"><div style="font-size:28px;font-weight:700;line-height:1.2">Heading 1</div><div class="meta">28px / 700</div></div>
  <div class="type-sample"><div style="font-size:22px;font-weight:600;line-height:1.3">Heading 2</div><div class="meta">22px / 600</div></div>
  <div class="type-sample"><div style="font-size:18px;font-weight:600;line-height:1.4">Heading 3</div><div class="meta">18px / 600</div></div>
  <div class="type-sample"><div style="font-size:16px;font-weight:500">UI — The quick brown fox jumps over the lazy dog.</div><div class="meta">16px / 500 · {font}</div></div>
  <div class="type-sample"><div style="font-size:14px;font-weight:400;opacity:.7">Body — Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</div><div class="meta">14px / 400</div></div>
  <div class="type-sample"><div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.8px;opacity:.6">LABEL / CAPTION</div><div class="meta">11px / 700 / uppercase</div></div>
</section>
<hr class="divider">

<section class="section" id="buttons">
  <div class="label">03 / Buttons</div>
  <h2 class="title">Button Variants</h2>
  <div class="btn-row">
    <div class="btn-item"><a class="btn btn-primary" href="#">Primary</a><div class="meta">Primary</div></div>
    <div class="btn-item"><a class="btn btn-outline" href="#">Outline</a><div class="meta">Outline</div></div>
    <div class="btn-item"><button class="btn btn-ghost">Ghost</button><div class="meta">Ghost</div></div>
    <div class="btn-item"><button class="btn btn-icon">+</button><div class="meta">Icon</div></div>
    <div class="btn-item"><button class="btn btn-pill">Pill</button><div class="meta">Pill</div></div>
  </div>
</section>
<hr class="divider">

<section class="section" id="cards">
  <div class="label">04 / Cards</div>
  <h2 class="title">Card Examples</h2>
  <div class="card-grid">
    <div class="card"><div class="card-img">Image</div><div class="card-body"><h3>Card Title</h3><p>Supporting description text for this card.</p></div></div>
    <div class="card"><div class="card-img">Image</div><div class="card-body"><h3>Card Title</h3><p>Supporting description text for this card.</p></div></div>
    <div class="card"><div class="card-img">Image</div><div class="card-body"><h3>Card Title</h3><p>Supporting description text for this card.</p></div></div>
  </div>
</section>
<hr class="divider">

<section class="section" id="forms">
  <div class="label">05 / Forms</div>
  <h2 class="title">Form Elements</h2>
  <div class="form-group"><label class="form-label">Default</label><input class="input" type="text" placeholder="Placeholder text"></div>
  <div class="form-group"><label class="form-label">Focused</label><input class="input input-focus" type="text" value="Input value"></div>
  <div class="form-group"><label class="form-label">Textarea</label><textarea class="input" style="min-height:80px;resize:vertical" placeholder="Type something..."></textarea></div>
</section>
<hr class="divider">

<section class="section">
  <div class="label">06 / Spacing</div>
  <h2 class="title">Spacing Scale</h2>
  <div class="spacing-row">
    <div class="sp-item"><div class="sp-block" style="width:4px"></div><div class="meta">4</div></div>
    <div class="sp-item"><div class="sp-block" style="width:8px"></div><div class="meta">8</div></div>
    <div class="sp-item"><div class="sp-block" style="width:12px"></div><div class="meta">12</div></div>
    <div class="sp-item"><div class="sp-block" style="width:16px"></div><div class="meta">16</div></div>
    <div class="sp-item"><div class="sp-block" style="width:24px"></div><div class="meta">24</div></div>
    <div class="sp-item"><div class="sp-block" style="width:32px"></div><div class="meta">32</div></div>
    <div class="sp-item"><div class="sp-block" style="width:48px"></div><div class="meta">48</div></div>
    <div class="sp-item"><div class="sp-block" style="width:64px"></div><div class="meta">64</div></div>
  </div>
</section>

<footer class="footer">Generated from <strong>{brand}</strong> DESIGN.md — design-system-skill</footer>
"""


def generate_light_html(tokens: dict) -> str:
    brand = tokens["brand_name"]
    accent = tokens["accent_color"]
    text = tokens["text_color"]
    bg = tokens["bg_color"]
    font = tokens["font_family"] or "system-ui, sans-serif"

    body = _SHARED_COMPONENTS.format(
        brand=brand,
        swatches=_color_swatches(tokens["colors"]),
        font=font,
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{brand} Design System — Light</title>
{_google_font_link(tokens)}
<style>
  :root {{
    --bg: {bg};
    --surface: {_adjust(bg, -8) if bg != '#ffffff' else '#f5f5f5'};
    --border: {_adjust(bg, -20) if bg != '#ffffff' else '#e5e5e5'};
    --text: {text};
    --muted: #888;
    --accent: {accent};
    --font: '{font}', system-ui, sans-serif;
  }}
  {_base_css()}
  .color-swatch-info {{ background: var(--bg); }}
</style>
</head>
<body>
{body}
</body>
</html>"""


def generate_dark_html(tokens: dict) -> str:
    brand = tokens["brand_name"]
    accent = tokens["accent_color"]
    dark_bg = tokens["dark_bg"]
    font = tokens["font_family"] or "system-ui, sans-serif"

    surface = _adjust(dark_bg, 12)
    border = _adjust(dark_bg, 22)

    body = _SHARED_COMPONENTS.format(
        brand=brand,
        swatches=_color_swatches(tokens["colors"]),
        font=font,
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{brand} Design System — Dark</title>
{_google_font_link(tokens)}
<style>
  :root {{
    --bg: {dark_bg};
    --surface: {surface};
    --border: {border};
    --text: #f0f0f0;
    --muted: #777;
    --accent: {accent};
    --font: '{font}', system-ui, sans-serif;
  }}
  {_base_css()}
  .color-swatch-info {{ background: var(--surface); }}
  .card {{ background: var(--surface); }}
  .input {{ background: var(--surface); }}
</style>
</head>
<body>
{body}
</body>
</html>"""


def _base_css() -> str:
    return """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { background:var(--bg); color:var(--text); font-family:var(--font); font-size:14px; line-height:1.5; -webkit-font-smoothing:antialiased; }

  .nav { position:sticky; top:0; z-index:100; display:flex; align-items:center; justify-content:space-between; padding:14px 24px; background:var(--bg); border-bottom:1px solid var(--border); }
  .nav-brand { font-size:15px; font-weight:700; color:var(--text); text-decoration:none; }
  .nav-links { display:flex; gap:20px; list-style:none; }
  .nav-links a { font-size:13px; font-weight:500; color:var(--muted); text-decoration:none; }
  .nav-links a:hover { color:var(--text); }

  .hero { padding:64px 24px; text-align:center; }
  .hero h1 { font-size:32px; font-weight:700; line-height:1.2; margin-bottom:12px; }
  .accent { color:var(--accent); }
  .hero p { font-size:16px; color:var(--muted); max-width:480px; margin:0 auto 28px; }
  .hero-btns { display:flex; gap:12px; justify-content:center; flex-wrap:wrap; }

  .btn { display:inline-flex; align-items:center; justify-content:center; font-family:var(--font); font-size:14px; font-weight:600; text-decoration:none; cursor:pointer; border:none; transition:opacity .15s; }
  .btn:hover { opacity:.85; }
  .btn-primary { background:var(--accent); color:#fff; padding:10px 22px; border-radius:8px; }
  .btn-outline { background:transparent; color:var(--text); padding:10px 22px; border-radius:8px; border:1.5px solid var(--border); }
  .btn-ghost { background:transparent; color:var(--accent); padding:10px 22px; border-radius:8px; }
  .btn-icon { background:var(--surface); color:var(--text); width:40px; height:40px; border-radius:50%; font-size:18px; border:1px solid var(--border); }
  .btn-pill { background:var(--accent); color:#fff; padding:8px 18px; border-radius:20px; font-size:13px; }

  .divider { border:none; border-top:1px solid var(--border); }
  .section { padding:48px 24px; max-width:1100px; margin:0 auto; }
  .label { font-size:11px; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.8px; margin-bottom:8px; }
  .title { font-size:22px; font-weight:700; margin-bottom:24px; }
  .meta { font-size:10px; color:var(--muted); margin-top:4px; font-family:monospace; }

  .color-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(140px,1fr)); gap:10px; }
  .color-swatch { border-radius:12px; overflow:hidden; border:1px solid var(--border); }
  .color-swatch-block { height:64px; width:100%; }
  .color-swatch-info { padding:10px; }
  .color-swatch-name { font-size:11px; font-weight:600; margin-bottom:2px; color:var(--text); }
  .color-swatch-hex { font-size:10px; color:var(--muted); font-family:monospace; }
  .color-swatch-role { font-size:9px; color:var(--muted); margin-top:2px; }

  .type-sample { margin-bottom:20px; padding-bottom:16px; border-bottom:1px solid var(--border); }
  .type-sample:last-child { border-bottom:none; }

  .btn-row { display:flex; gap:16px; flex-wrap:wrap; align-items:center; }
  .btn-item { text-align:center; }

  .card-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:16px; }
  .card { background:var(--bg); border-radius:12px; overflow:hidden; border:1px solid var(--border); box-shadow:0 2px 8px rgba(0,0,0,.06); }
  .card-img { height:140px; background:var(--surface); display:flex; align-items:center; justify-content:center; color:var(--muted); font-size:12px; }
  .card-body { padding:16px; }
  .card h3 { font-size:15px; font-weight:600; margin-bottom:4px; }
  .card p { font-size:13px; color:var(--muted); }

  .form-group { margin-bottom:16px; max-width:400px; }
  .form-label { display:block; font-size:12px; font-weight:600; margin-bottom:6px; }
  .input { width:100%; background:var(--bg); color:var(--text); border:1.5px solid var(--border); padding:10px 14px; border-radius:8px; font-family:var(--font); font-size:14px; outline:none; }
  .input-focus { border-color:var(--accent); box-shadow:0 0 0 3px color-mix(in srgb, var(--accent) 18%, transparent); }

  .spacing-row { display:flex; align-items:flex-end; gap:8px; flex-wrap:wrap; }
  .sp-item { text-align:center; }
  .sp-block { background:var(--accent); border-radius:3px; margin-bottom:4px; height:24px; opacity:.7; }

  .footer { padding:24px; text-align:center; border-top:1px solid var(--border); font-size:12px; color:var(--muted); }

  @media (max-width:768px) { .nav-links { display:none; } .section { padding:32px 16px; } }
"""


# ─── Main ─────────────────────────────────────────────────────────────────────

def generate_readme(brand: str, url: str = "") -> str:
    site_url = url or f"https://{brand.lower()}.com"
    return f"""# {brand} Inspired Design System

DESIGN.md extracted from the public [{brand}]({site_url}) website. This is not the official design system. Colors, fonts, and spacing may not be 100% accurate. But it's a good starting point for building something similar.

## Files

| File | Description |
|------|-------------|
| `DESIGN.md` | Complete design system documentation (9 sections) |
| `preview.html` | Interactive design token catalog (light) |
| `preview-dark.html` | Interactive design token catalog (dark) |

Use `DESIGN.md` as a reference for AI agents (Claude, Cursor, Stitch) to generate UI that looks like the {brand} design language.

## Preview

A sample landing page built with DESIGN.md. It shows the actual colors, typography, buttons, cards, spacing, and elevation, all in one page.

### Light Mode
Open `preview.html` in your browser.

### Dark Mode
Open `preview-dark.html` in your browser.
"""


def process(path: Path) -> bool:
    folder = path if path.is_dir() else path.parent
    design_file = folder / "DESIGN.md"

    if not design_file.exists():
        print(f"  skip — no DESIGN.md in {folder}")
        return False

    content = design_file.read_text(encoding="utf-8")
    tokens = parse_design_md(content)

    (folder / "preview.html").write_text(generate_light_html(tokens), encoding="utf-8")
    (folder / "preview-dark.html").write_text(generate_dark_html(tokens), encoding="utf-8")
    (folder / "README.md").write_text(generate_readme(tokens["brand_name"]), encoding="utf-8")

    print(f"  OK {tokens['brand_name']:20s}  accent={tokens['accent_color']}  colors={len(tokens['colors'])}")
    return True


def main():
    args = sys.argv[1:]
    base = Path(__file__).parent.parent / "references"

    if not args or args[0] == "all":
        if not base.exists():
            print("No references/ folder found. Run from design-system-skill/.")
            sys.exit(1)
        folders = sorted(f for f in base.iterdir() if f.is_dir())
        print(f"Processing {len(folders)} folders...\n")
        ok = sum(process(f) for f in folders)
        print(f"\nDone: {ok}/{len(folders)} previews generated.")
    else:
        target = Path(args[0])
        if not target.is_absolute():
            target = Path(__file__).parent / target
        process(target)


if __name__ == "__main__":
    main()
