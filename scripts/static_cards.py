"""Builds the hand-designed cards: header, section titles, about, toolbox,
skill radar, project cards and footer. Edit the text here and re-run:

    python3 scripts/static_cards.py
"""
import math
import random

from lib import (CHERRY, CHERRY_HI, CREAM, DIM, MUTED, NAVY, NAVY_DEEP, NAVY_LINE,
                 NAVY_SOFT, OLIVE, OLIVE_HI, WINE, WINE_2, YELLOW, chip, frame, svg,
                 t, text_width, wrap, write)

W = 1000

# ════════════════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════════════════
PHRASES = [
    "building the backend for RELIC-X",
    "teaching a voice agent to ask before it clicks",
    "writing Verilog and waiting on synthesis",
    "simulating how a rumour spreads across campus",
]


def typing(x, y, size=18):
    """Self-contained typewriter effect using SMIL (no external service)."""
    key = "jb400"
    slot, per_char, hold, erase = 5.0, 0.055, 1.7, 0.012
    total = slot * len(PHRASES)
    out, defs = [], []
    for i, p in enumerate(PHRASES):
        s0 = i * slot
        widths = [text_width(p[:k], key, size) for k in range(len(p) + 1)]
        pts = [(0.0, 0.0)] if s0 > 0 else []
        pts.append((s0, 0.0))
        for k in range(1, len(p) + 1):
            pts.append((s0 + k * per_char, widths[k]))
        tt = s0 + len(p) * per_char + hold
        for k in range(len(p) - 1, -1, -1):
            tt += erase
            pts.append((tt, widths[k]))
        pts.append((total, 0.0))
        kt = ";".join(f"{a / total:.5f}" for a, _ in pts)
        vals = ";".join(f"{b:.2f}" for _, b in pts)
        xvals = ";".join(f"{x + b + 2:.2f}" for _, b in pts)
        cid = f"ty{i}"
        defs.append(
            f'<clipPath id="{cid}"><rect x="{x}" y="{y - size}" width="0" height="{size * 1.6}">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vals}"/></rect></clipPath>'
        )
        out.append(f'<g clip-path="url(#{cid})">' + t(x, y, p, key, size, CREAM) + "</g>")
        vis_end = (s0 + slot) / total
        vis = (f"0;{s0 / total:.5f};{min(vis_end, 1):.5f};1" if s0 > 0 else f"0;{vis_end:.5f};1")
        vv = "0;1;0;0" if s0 > 0 else "1;0;0"
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{vis}" values="{vv}"/>'
            f'<rect x="{x}" y="{y - size * 0.82}" width="{size * 0.55:.1f}" height="{size * 1.05:.1f}" fill="{YELLOW}">'
            f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{kt}" values="{xvals}"/>'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/>'
            f"</rect></g>"
        )
    return "".join(defs), "".join(out)


def mosaic(x0, y0, cols=9, rows=7, cell=20, gap=7):
    rnd = random.Random(22)
    palette = [NAVY_SOFT] * 6 + [WINE] * 4 + [WINE_2] * 3 + [CHERRY] * 3 + [CHERRY_HI] + [OLIVE] * 2 + [OLIVE_HI, YELLOW]
    out = []
    for r in range(rows):
        for c in range(cols):
            # fade the mosaic out towards its left edge
            if rnd.random() < (cols - c) / (cols * 2.2):
                continue
            col = rnd.choice(palette)
            x, y = x0 + c * (cell + gap), y0 + r * (cell + gap)
            anim = ""
            if col != NAVY_SOFT and rnd.random() < 0.45:
                d = rnd.uniform(3.5, 7)
                b = rnd.uniform(0, 5)
                anim = (f'<animate attributeName="opacity" values="1;.25;1" dur="{d:.1f}s" '
                        f'begin="{b:.1f}s" repeatCount="indefinite"/>')
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{col}">{anim}</rect>')
    return "".join(out)


def hero():
    H = 430
    fdefs, fbody = frame(W, H, uid="h")
    tdefs, tbody = typing(88, 306)
    b = [fbody]
    # window chrome
    for i, c in enumerate([CHERRY, YELLOW, OLIVE_HI]):
        b.append(f'<circle cx="{36 + i * 18}" cy="34" r="5.5" fill="{c}"/>')
    b.append(t(100, 38.5, "~/earth-bhumi22/README.md", "jb400", 12.5, DIM))
    b.append(t(W - 36, 38.5, "DELHI, IN  ·  28.61°N  77.21°E", "jb400", 12.5, DIM, "end", 0.5))
    b.append(f'<line x1="0" y1="62" x2="{W}" y2="62" stroke="{NAVY_LINE}"/>')
    b.append(mosaic(752, 96, cols=8))
    # title block
    b.append(t(64, 118, "01 — B.TECH CSE  ·  FACULTY OF TECHNOLOGY, UNIVERSITY OF DELHI", "jb600", 12.5, YELLOW, tracking=1.2))
    b.append(t(60, 205, "Bhumi Kansal", "pf700", 82, CREAM, tracking=-1))
    nx = 60 + text_width("Bhumi Kansal", "pf700", 82) - 11
    b.append(t(nx, 205, ".", "pf700", 82, CHERRY_HI))
    b.append(t(64, 246, "Second-year CS student who likes knowing how things work underneath —",
               "in400", 18.5, MUTED))
    b.append(t(64, 272, "from C and Verilog all the way up to the web.", "in400", 18.5, MUTED))
    b.append(t(64, 306, "$", "jb600", 18, OLIVE_HI))
    b.append(tbody)
    # footer meta row
    b.append(f'<line x1="0" y1="352" x2="{W}" y2="352" stroke="{NAVY_LINE}"/>')
    meta = [("NOW", "RELIC-X backend + Boot-to-Browser"), ("YEAR", "2nd · Sem III"),
            ("FOCUS", "backend · algorithms · digital design")]
    x = 64
    for i, (k, v) in enumerate(meta):
        b.append(t(x, 386, k, "jb600", 11.5, CHERRY_HI, tracking=1.5))
        kx = x + text_width(k, "jb600", 11.5, 1.5) + 12
        if i == 0:
            b.append(f'<circle cx="{kx + 4}" cy="382" r="4" fill="{OLIVE_HI}">'
                     f'<animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>')
            kx += 16
        b.append(t(kx, 386, v, "in500", 14, CREAM))
        x = kx + text_width(v, "in500", 14) + 46
    return svg(W, H, "\n".join(b), ["pf700", "in400", "in500", "jb400", "jb600"],
               "Bhumi Kansal — B.Tech CSE, Faculty of Technology, University of Delhi",
               fdefs + tdefs)


# ════════════════════════════════════════════════════════════════════════════
# SECTION TITLES
# ════════════════════════════════════════════════════════════════════════════
def section(num, path, title):
    H = 92
    gid = f"s{num}"
    defs = (f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{CHERRY}"/>'
            f'<stop offset=".45" stop-color="{WINE_2}" stop-opacity=".6"/>'
            f'<stop offset="1" stop-color="{NAVY_LINE}" stop-opacity="0"/></linearGradient>')
    fdefs, fbody = frame(W, H, r=14, uid=gid + "f")
    defs += fdefs
    b = [fbody, t(32, 34, f"{num}  /  {path}", "jb600", 12.5, YELLOW, tracking=1.5),
         t(30, 74, title, "pf500i", 34, CREAM, tracking=-0.3)]
    tw = 30 + text_width(title, "pf500i", 34)
    b.append(f'<rect x="{tw + 26}" y="64" width="{W - tw - 58}" height="2" fill="url(#{gid})"/>')
    b.append(f'<rect x="{tw + 16}" y="60" width="10" height="10" rx="2" fill="{CHERRY}" transform="rotate(45 {tw + 21} 65)"/>')
    return svg(W, H, "".join(b), ["pf500i", "jb600"], title, defs)


# ════════════════════════════════════════════════════════════════════════════
# ABOUT (terminal)
# ════════════════════════════════════════════════════════════════════════════
ABOUT = (
    "Hi, I'm Bhumi. I'm in my second year of B.Tech CSE at the Faculty of Technology, "
    "University of Delhi. I started out with C and I still like knowing what is happening "
    "under the hood, which is probably why backends, algorithms and Verilog ended up being "
    "the parts of college I enjoy most. These days I'm splitting my time between RELIC-X, "
    "where I handle the backend and DevOps, and Boot-to-Browser, a voice co-pilot for "
    "visually impaired users that my team is taking to ACM-W India NariYukti."
)
NOW = [
    ("building", "RELIC-X backend: FastAPI + string-matching algorithms"),
    ("shipping", "the voice pipeline and safety gate for Boot-to-Browser"),
    ("learning", "React and Node.js, one side project at a time"),
    ("fun fact", "“Bhumi” means earth, hence earth-bhumi22"),
]


def about():
    lines = wrap(ABOUT, "in400", 16.5, W - 110)
    H = 150 + len(lines) * 27 + 52 + len(NOW) * 30 + 40
    fdefs, fbody = frame(W, H, uid="a", glow=False)
    b = [fbody]
    b.append(f'<rect x="0" y="0" width="{W}" height="46" rx="18" fill="{NAVY}"/>'
             f'<rect x="0" y="28" width="{W}" height="18" fill="{NAVY}"/>'
             f'<line x1="0" y1="46" x2="{W}" y2="46" stroke="{NAVY_LINE}"/>')
    for i, c in enumerate([CHERRY, YELLOW, OLIVE_HI]):
        b.append(f'<circle cx="{28 + i * 18}" cy="23" r="5.5" fill="{c}"/>')
    b.append(t(W / 2, 28, "bhumi@fot-du: ~", "jb400", 12.5, DIM, "middle"))
    y = 92
    b.append(t(40, y, "$", "jb600", 15, OLIVE_HI) + t(60, y, "whoami", "jb400", 15, CREAM))
    y += 28
    b.append(t(60, y, "bhumi kansal — cse undergrad, faculty of technology, du", "jb400", 15, MUTED))
    y += 44
    b.append(t(40, y, "$", "jb600", 15, OLIVE_HI) + t(60, y, "cat about.txt", "jb400", 15, CREAM))
    y += 34
    for ln in lines:
        b.append(t(60, y, ln, "in400", 16.5, CREAM))
        y += 27
    y += 22
    b.append(t(40, y, "$", "jb600", 15, OLIVE_HI) + t(60, y, "ls ./right-now", "jb400", 15, CREAM))
    y += 34
    for k, v in NOW:
        b.append(t(60, y, "→", "jb600", 15, CHERRY_HI))
        b.append(t(86, y, k, "jb600", 14.5, YELLOW))
        b.append(t(196, y, v, "in400", 16, CREAM))
        y += 30
    b.append(t(40, y + 8, "$", "jb600", 15, OLIVE_HI))
    b.append(f'<rect x="60" y="{y - 5}" width="9" height="17" fill="{YELLOW}">'
             f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    return svg(W, H, "\n".join(b), ["in400", "jb400", "jb600"], "About Bhumi", fdefs)


# ════════════════════════════════════════════════════════════════════════════
# TOOLBOX
# ════════════════════════════════════════════════════════════════════════════
TOOLS = [
    ("LANGUAGES", ["C", "Python", "TypeScript", "JavaScript"]),
    ("FRONTEND", ["React", "HTML", "CSS", "jQuery"]),
    ("BACKEND & DATA", ["Node.js", "FastAPI", "SQL", "SQLite"]),
    ("HARDWARE & SIMULATION", ["Verilog", "Vivado", "NetLogo"]),
    ("CS CORE", ["DSA", "Algorithm design", "DBMS", "Probability & stats"]),
    ("TOOLING", ["Git & GitHub", "GitHub Actions", "Docker", "VS Code"]),
]


def tools():
    cols, gap, pad = 3, 18, 0
    bw = (W - gap * (cols - 1)) / cols
    bh = 156
    H = bh * 2 + gap
    defs = (f'<linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{CHERRY}"/>'
            f'<stop offset="1" stop-color="{WINE}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="tr" cx="100%" cy="0%" r="90%"><stop offset="0" stop-color="{WINE_2}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{NAVY_DEEP}" stop-opacity="0"/></radialGradient>')
    b = []
    for i, (lab, items) in enumerate(TOOLS):
        x = (i % cols) * (bw + gap)
        y = (i // cols) * (bh + gap)
        b.append(f'<rect x="{x + .75}" y="{y + .75}" width="{bw - 1.5}" height="{bh - 1.5}" rx="14" fill="{NAVY_DEEP}" stroke="{NAVY_LINE}" stroke-width="1.5"/>')
        b.append(f'<rect x="{x + .75}" y="{y + .75}" width="{bw - 1.5}" height="{bh - 1.5}" rx="14" fill="url(#tr)"/>')
        b.append(f'<rect x="{x + 22}" y="{y + 22}" width="{bw * .45:.0f}" height="2" fill="url(#tg)"/>')
        b.append(t(x + 22, y + 48, f"0{i + 1}  /  {lab}", "jb600", 11.5, YELLOW, tracking=1.2))
        b.append(t(x + 22, y + 92, items[0], "pf700", 30, CREAM))
        rest = items[1:]
        yy = y + 124
        line = ""
        for it in rest:
            test = (line + "  ·  " + it) if line else it
            if text_width(test, "in500", 15.5) > bw - 44:
                b.append(t(x + 22, yy, line, "in500", 15.5, MUTED))
                yy += 25
                line = it
            else:
                line = test
        if line:
            b.append(t(x + 22, yy, line, "in500", 15.5, MUTED))
    return svg(W, H, "\n".join(b), ["pf700", "in500", "jb600"], "The tools I reach for", defs)


# ════════════════════════════════════════════════════════════════════════════
# SKILL RADAR  (values are self-ratings out of 100 — change them freely)
# ════════════════════════════════════════════════════════════════════════════
RADAR = [("Backend", 80), ("Algorithms", 78), ("Digital design", 70),
         ("Databases", 68), ("Simulation", 64), ("Frontend", 62)]


def radar():
    Wc, H = 490, 430
    fdefs, fbody = frame(Wc, H, uid="r")
    cx, cy, R = Wc / 2, 238, 112
    n = len(RADAR)
    b = [fbody, t(28, 44, "SKILL RADAR", "jb600", 12, YELLOW, tracking=1.5),
         t(Wc - 28, 44, "self-rated", "jb400", 12, DIM, "end")]

    def pt(i, r):
        a = -math.pi / 2 + i * 2 * math.pi / n
        return cx + r * math.cos(a), cy + r * math.sin(a)

    for lvl in (0.25, 0.5, 0.75, 1):
        ps = " ".join(f"{pt(i, R * lvl)[0]:.1f},{pt(i, R * lvl)[1]:.1f}" for i in range(n))
        b.append(f'<polygon points="{ps}" fill="none" stroke="{NAVY_LINE}" stroke-width="1"/>')
    for i in range(n):
        x, y = pt(i, R)
        b.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{NAVY_LINE}"/>')
    full = " ".join(f"{pt(i, R * v / 100)[0]:.1f},{pt(i, R * v / 100)[1]:.1f}" for i, (_, v) in enumerate(RADAR))
    zero = " ".join(f"{cx:.1f},{cy:.1f}" for _ in RADAR)
    b.append(f'<defs><radialGradient id="rf"><stop offset="0" stop-color="{CHERRY}" stop-opacity=".25"/>'
             f'<stop offset="1" stop-color="{CHERRY}" stop-opacity=".55"/></radialGradient></defs>')
    b.append(f'<polygon points="{full}" fill="url(#rf)" stroke="{CHERRY_HI}" stroke-width="2" stroke-linejoin="round">'
             f'<animate attributeName="points" from="{zero}" to="{full}" dur="1.4s" fill="freeze" '
             f'calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></polygon>')
    for i, (lab, v) in enumerate(RADAR):
        x, y = pt(i, R * v / 100)
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{YELLOW}" stroke="{NAVY_DEEP}" stroke-width="2" opacity="0">'
                 f'<animate attributeName="opacity" from="0" to="1" begin="1.2s" dur=".4s" fill="freeze"/></circle>')
        lx, ly = pt(i, R + 30)
        anc = "middle" if abs(lx - cx) < 5 else ("start" if lx > cx else "end")
        b.append(t(lx, ly + 2, lab, "in600", 14, CREAM, anc))
        b.append(t(lx, ly + 20, str(v), "jb400", 11.5, MUTED, anc))
    return svg(Wc, H, "\n".join(b), ["in600", "jb400", "jb600"], "Skill radar", fdefs)


# ════════════════════════════════════════════════════════════════════════════
# PROJECT CARDS
# ════════════════════════════════════════════════════════════════════════════
PROJECTS = [
    dict(
        file="project-relicx.svg", art="relic",
        kicker="01  ·  ADA PROJECT  ·  ALGORITHMS  ·  FULL-STACK",
        title="RELIC-X",
        desc=("An algorithm lab that pieces broken 2-D artifact fragments back together "
              "and explains why every piece landed where it did."),
        role="Backend & DevOps  ·  Strings & Matching slice",
        stats=[("4", "solvers"), ("5", "match scores"), ("5", "export formats")],
        chips=["FastAPI", "React", "TypeScript", "PostgreSQL", "Docker"],
    ),
    dict(
        file="project-boot2browser.svg", art="voice",
        kicker="02  ·  HACKATHON  ·  ACM-W INDIA NARIYUKTI  ·  CODE DIVAS",
        title="Boot-to-Browser",
        desc=("A voice-controlled desktop agent that helps blind and visually impaired users "
              "get things done on real websites, one spoken step at a time."),
        role="Voice pipeline, safety gate & testing",
        stats=[("77", "automated tests"), ("F9", "push-to-talk"), ("Yes", "before risky clicks")],
        chips=["Python", "Faster-Whisper", "OpenCV", "Gemini", "LangGraph"],
    ),
    dict(
        file="project-adoptra.svg", art="curve",
        kicker="03  ·  MARKET RESEARCH  ·  AGENT-BASED SIMULATION",
        title="Adoptra",
        desc=("Describe a business, review the market evidence, simulate how a product "
              "might spread, then export the whole thing as a report."),
        role="Contributor  ·  frontend, New Analysis flow",
        stats=[("3", "growth scenarios"), ("4", "strategies compared"), ("Live", "on Render")],
        chips=["TypeScript", "Node.js", "Express", "SQLite", "Vite"],
    ),
]


def art_relic(x0, y0, w, h):
    """Fragments drifting in and locking into a 4x4 tile grid."""
    rnd = random.Random(7)
    cell, gap = 46, 6
    gw = 4 * cell + 3 * gap
    gx, gy = x0 + (w - gw) / 2, y0 + (h - gw) / 2
    cols = [WINE, WINE_2, CHERRY, CHERRY_HI, OLIVE, OLIVE_HI, YELLOW, NAVY_LINE]
    out = [f'<rect x="{gx - 12}" y="{gy - 12}" width="{gw + 24}" height="{gw + 24}" rx="12" fill="none" '
           f'stroke="{NAVY_LINE}" stroke-dasharray="4 6"/>']
    for r in range(4):
        for c in range(4):
            tx, ty = gx + c * (cell + gap), gy + r * (cell + gap)
            dx, dy = rnd.uniform(-70, 70), rnd.uniform(-60, 60)
            rot = rnd.choice([90, 180, 270, -90])
            col = rnd.choice(cols)
            d0 = rnd.uniform(0, 1.2)
            T = 7
            k1, k2 = (0.08 + d0 / T), (0.08 + d0 / T + 0.18)
            cxr, cyr = tx + cell / 2, ty + cell / 2
            notch = (f'<path d="M{tx + cell * .55} {ty} l{cell * .2} {cell * .22} l{cell * .25} -{cell * .22}" '
                     f'fill="none" stroke="{NAVY_DEEP}" stroke-width="2" opacity=".6"/>')
            out.append(
                f'<g><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" '
                f'keyTimes="0;{k1:.3f};{k2:.3f};.86;1" values="{dx:.0f} {dy:.0f};{dx:.0f} {dy:.0f};0 0;0 0;{dx:.0f} {dy:.0f}" '
                f'calcMode="spline" keySplines="0 0 1 1;.3 .9 .2 1;0 0 1 1;.6 0 .8 .4"/>'
                f'<g><animateTransform attributeName="transform" type="rotate" dur="{T}s" repeatCount="indefinite" '
                f'keyTimes="0;{k1:.3f};{k2:.3f};.86;1" values="{rot} {cxr} {cyr};{rot} {cxr} {cyr};0 {cxr} {cyr};0 {cxr} {cyr};{rot} {cxr} {cyr}" '
                f'calcMode="spline" keySplines="0 0 1 1;.3 .9 .2 1;0 0 1 1;.6 0 .8 .4"/>'
                f'<rect x="{tx}" y="{ty}" width="{cell}" height="{cell}" rx="6" fill="{col}"/>{notch}</g></g>'
            )
    return "".join(out)


def art_voice(x0, y0, w, h):
    """A mini screen with numbered targets and a live voice waveform."""
    out = []
    sx, sy, sw, sh = x0 + 14, y0 + 14, w - 28, 176
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" fill="{NAVY}" stroke="{NAVY_LINE}"/>')
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="22" rx="10" fill="{NAVY_SOFT}"/>')
    boxes = [(22, 42, 130, 24), (22, 80, 200, 24), (22, 124, 96, 28), (sw - 74, 124, 54, 28)]
    for i, (bx, by, bw, bh) in enumerate(boxes):
        X, Y = sx + bx, sy + by
        col = CHERRY_HI if i == 2 else NAVY_LINE
        out.append(f'<rect x="{X}" y="{Y}" width="{bw}" height="{bh}" rx="5" fill="{NAVY_DEEP}" stroke="{col}" stroke-width="1.5">'
                   + (f'<animate attributeName="stroke" values="{NAVY_LINE};{CHERRY_HI};{CHERRY_HI};{NAVY_LINE}" '
                      f'keyTimes="0;.3;.8;1" dur="3s" repeatCount="indefinite"/>' if i == 2 else "") + "</rect>")
        out.append(f'<circle cx="{X}" cy="{Y}" r="9" fill="{YELLOW}"/>' + t(X, Y + 4, str(i + 1), "jb600", 11, NAVY_DEEP, "middle"))
    # waveform
    bars, bw_, gp = 26, 5, 4
    total = bars * (bw_ + gp)
    wx = x0 + (w - total) / 2
    base = y0 + h - 44
    rnd = random.Random(3)
    for i in range(bars):
        env = math.sin(math.pi * (i + .5) / bars)
        a, b2 = 6 + 34 * env * rnd.uniform(.3, 1), 6 + 34 * env * rnd.uniform(.3, 1)
        d = rnd.uniform(.7, 1.3)
        col = [CHERRY, CHERRY_HI, YELLOW, OLIVE_HI][i % 4]
        X = wx + i * (bw_ + gp)
        out.append(f'<rect x="{X:.1f}" y="{base - a / 2:.1f}" width="{bw_}" height="{a:.1f}" rx="2.5" fill="{col}">'
                   f'<animate attributeName="height" values="{a:.1f};{b2:.1f};{a:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y" values="{base - a / 2:.1f};{base - b2 / 2:.1f};{base - a / 2:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/></rect>')
    out.append(t(x0 + w / 2, y0 + h - 6, "“click 3”   →   say yes to confirm", "jb400", 11.5, MUTED, "middle"))
    return "".join(out)


def art_curve(x0, y0, w, h):
    """Three adoption S-curves (slower / baseline / faster) drawing themselves."""
    px, py, pw, ph = x0 + 30, y0 + 16, w - 50, h - 64
    out = []
    for i in range(5):
        yy = py + ph * i / 4
        out.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{NAVY_LINE}" stroke-dasharray="3 5"/>')
    out.append(f'<line x1="{px}" y1="{py + ph}" x2="{px + pw}" y2="{py + ph}" stroke="{MUTED}" stroke-opacity=".5"/>')
    curves = [(0.62, 11, OLIVE_HI, "slower"), (0.48, 12, YELLOW, "baseline"), (0.34, 13, CHERRY_HI, "faster")]
    for j, (mid, k, col, lab) in enumerate(curves):
        pts = []
        for s in range(61):
            u = s / 60
            v = 1 / (1 + math.exp(-k * (u - mid)))
            pts.append(f"{px + u * pw:.1f},{py + ph - v * ph * .92:.1f}")
        d = "M" + " L".join(pts)
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round" '
                   f'pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">'
                   f'<animate attributeName="stroke-dashoffset" values="100;0;0;100" keyTimes="0;.45;.9;1" '
                   f'dur="6s" begin="{j * .35:.2f}s" repeatCount="indefinite"/></path>')
        lx = px + j * (pw / 3)
        out.append(f'<rect x="{lx}" y="{y0 + h - 26}" width="12" height="4" rx="2" fill="{col}"/>'
                   + t(lx + 18, y0 + h - 20, lab, "jb400", 11.5, MUTED))
    return "".join(out)


ARTS = {"relic": art_relic, "voice": art_voice, "curve": art_curve}


def project(p):
    H = 360
    fdefs, fbody = frame(W, H, uid="p")
    b = [fbody]
    lx, lw = 44, 560
    b.append(t(lx, 52, p["kicker"], "jb600", 12, CHERRY_HI, tracking=1.3))
    b.append(t(lx - 2, 112, p["title"], "pf700", 54, CREAM, tracking=-0.5))
    y = 148
    for ln in wrap(p["desc"], "in400", 16.5, lw):
        b.append(t(lx, y, ln, "in400", 16.5, MUTED))
        y += 25
    y += 12
    b.append(t(lx, y, "MY PART", "jb600", 11.5, YELLOW, tracking=1.5))
    b.append(t(lx + 76, y, p["role"], "in600", 15, CREAM))
    # stats
    y += 52
    sx = lx
    for num, lab in p["stats"]:
        b.append(t(sx, y, num, "pf700", 34, CREAM))
        nw = text_width(num, "pf700", 34)
        b.append(t(sx + nw + 8, y - 4, lab, "jb400", 12, MUTED))
        sx += nw + 8 + text_width(lab, "jb400", 12) + 34
    # chips
    cx = lx
    for c in p["chips"]:
        s, w = chip(cx, H - 56, c)
        b.append(s)
        cx += w + 8
    # art panel
    ax, ay, aw, ah = 660, 30, 300, H - 60
    b.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="14" fill="{NAVY}" fill-opacity=".7" stroke="{NAVY_LINE}"/>')
    b.append(ARTS[p["art"]](ax, ay, aw, ah))
    return svg(W, H, "\n".join(b), ["pf700", "in400", "in600", "jb400", "jb600"], p["title"], fdefs)


# ════════════════════════════════════════════════════════════════════════════
# FOOTER
# ════════════════════════════════════════════════════════════════════════════
def footer():
    H = 170
    defs = (f'<linearGradient id="fw" x1="0" x2="1"><stop offset="0" stop-color="{WINE}"/>'
            f'<stop offset=".5" stop-color="{CHERRY}"/><stop offset="1" stop-color="{WINE_2}"/></linearGradient>')

    def wave(amp, off, yb):
        pts = []
        for i in range(0, W + 1, 20):
            pts.append(f"{i},{yb + amp * math.sin((i / W) * 2 * math.pi * 1.5 + off):.1f}")
        return "M0," + str(H) + " L" + " L".join(pts) + f" L{W},{H} Z"

    fdefs, fbody = frame(W, H, uid="ft")
    defs += fdefs
    b = [fbody, '<g clip-path="url(#ftc)">']
    for j, (amp, yb, col, op) in enumerate([(14, 92, NAVY_SOFT, 1), (12, 108, "url(#fw)", .55), (10, 124, "url(#fw)", 1)]):
        d1, d2 = wave(amp, j, yb), wave(amp, j + math.pi, yb)
        b.append(f'<path d="{d1}" fill="{col}" opacity="{op}"><animate attributeName="d" values="{d1};{d2};{d1}" '
                 f'dur="{7 + j * 2}s" repeatCount="indefinite"/></path>')
    b.append("</g>")
    b.append(t(W / 2, 48, "Thanks for stopping by. Back to the terminal.", "pf500i", 24, CREAM, "middle"))
    b.append(t(W / 2, 74, "EARTH-BHUMI22  ·  FACULTY OF TECHNOLOGY, DU  ·  DELHI", "jb400", 11.5, DIM, "middle", 1.5))
    return svg(W, H, "\n".join(b), ["pf500i", "jb400"], "Thanks for stopping by", defs)


if __name__ == "__main__":
    write("header.svg", hero())
    for num, path, title in [("02", "~/whoami", "A little about me."),
                             ("03", "~/toolbox", "The tools I reach for."),
                             ("04", "~/projects", "Things I've built."),
                             ("05", "~/stats", "A year of building.")]:
        write(f"section-{num}.svg", section(num, path, title))
    write("about.svg", about())
    write("toolbox.svg", tools())
    write("skill-radar.svg", radar())
    for p in PROJECTS:
        write(p["file"], project(p))
    write("footer.svg", footer())
    print("static cards written")
