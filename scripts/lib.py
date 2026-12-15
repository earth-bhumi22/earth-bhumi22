"""Shared design system for the profile cards: palette, fonts, text helpers.

Only uses the Python standard library so it can run inside GitHub Actions
without installing anything.
"""
import base64
import json
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
ROOT = os.path.dirname(HERE)

# ── palette ────────────────────────────────────────────────────────────────
NAVY_DEEP = "#0A1224"
NAVY = "#0F1A33"
NAVY_SOFT = "#16223F"
NAVY_LINE = "#25345A"
WINE = "#5C1A2B"
WINE_2 = "#7B2238"
CHERRY = "#C41E3A"
CHERRY_HI = "#E4475F"
OLIVE = "#6B7B2C"
OLIVE_HI = "#A9B95A"
YELLOW = "#F2C14E"
CREAM = "#F4ECE1"
MUTED = "#A3ACC4"
DIM = "#66729A"

# ── fonts ──────────────────────────────────────────────────────────────────
FONTS = {
    # key: (family, weight, style)
    "pf700": ("PF", 700, "normal"),
    "pf600": ("PF", 600, "normal"),
    "pf500i": ("PF", 500, "italic"),
    "in400": ("IN", 400, "normal"),
    "in500": ("IN", 500, "normal"),
    "in600": ("IN", 600, "normal"),
    "jb400": ("JB", 400, "normal"),
    "jb600": ("JB", 600, "normal"),
}
FALLBACK = {
    "PF": "'Playfair Display', Georgia, 'Times New Roman', serif",
    "IN": "Inter, 'Segoe UI', Helvetica, Arial, sans-serif",
    "JB": "'JetBrains Mono', Consolas, Menlo, monospace",
}

with open(os.path.join(FONT_DIR, "metrics.json"), encoding="utf-8") as fh:
    _METRICS = json.load(fh)


def font_css(keys):
    """@font-face rules (fonts embedded as base64) for the given font keys."""
    out = []
    for k in keys:
        fam, wt, st = FONTS[k]
        with open(os.path.join(FONT_DIR, k + ".woff2"), "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        out.append(
            f"@font-face{{font-family:{fam};font-weight:{wt};font-style:{st};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(out)


def text_width(s, key, size, tracking=0.0):
    m = _METRICS[key]
    return sum(m.get(ch, 0.6) for ch in s) * size + tracking * max(len(s) - 1, 0)


def t(x, y, s, key="in400", size=16, fill=CREAM, anchor="start", tracking=0, extra=""):
    """A <text> element in one of the embedded fonts."""
    fam, wt, st = FONTS[key]
    ls = f' letter-spacing="{tracking}"' if tracking else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FALLBACK[fam].replace(chr(39), "&apos;")}" '
        f'style="font-family:{fam},{FALLBACK[fam]}" font-weight="{wt}" font-style="{st}" '
        f'font-size="{size}" fill="{fill}" text-anchor="{anchor}"{ls} {extra}>{escape(s)}</text>'
    )


def wrap(s, key, size, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if text_width(test, key, size) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def svg(w, h, body, fonts, title="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
        f"<defs><style>text{{font-variant-numeric:lining-nums;font-kerning:normal}}\n{font_css(fonts)}</style>{defs}</defs>\n{body}\n</svg>\n"
    )


def frame(w, h, r=18, glow=True, uid="f"):
    """Card background: deep navy, faint grid, wine glow, hairline border."""
    defs = (
        f'<radialGradient id="{uid}g" cx="85%" cy="0%" r="70%">'
        f'<stop offset="0" stop-color="{WINE_2}" stop-opacity=".55"/>'
        f'<stop offset=".55" stop-color="{WINE}" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="{NAVY_DEEP}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="{uid}p" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28 0H0V28" fill="none" stroke="{NAVY_LINE}" stroke-width=".6" opacity=".45"/></pattern>'
        f'<clipPath id="{uid}c"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
    )
    body = (
        f'<g clip-path="url(#{uid}c)"><rect width="{w}" height="{h}" fill="{NAVY_DEEP}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{uid}p)"/>'
        + (f'<rect width="{w}" height="{h}" fill="url(#{uid}g)"/>' if glow else "")
        + "</g>"
        f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="none" '
        f'stroke="{NAVY_LINE}" stroke-width="1.5"/>'
    )
    return defs, body


def chip(x, y, label, color=CREAM, border=NAVY_LINE, fill=NAVY_SOFT, size=12):
    w = text_width(label, "jb400", size) + 22
    return (
        f'<rect x="{x}" y="{y}" width="{w:.1f}" height="26" rx="13" fill="{fill}" stroke="{border}"/>'
        + t(x + 11, y + 17.5, label, "jb400", size, color)
    ), w


def write(name, content, sub=""):
    path = os.path.join(ROOT, "assets", sub, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    return path
