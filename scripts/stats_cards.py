"""Builds the live cards from real GitHub data: numbers, streak, top languages,
trophies and the contribution calendar. Runs daily in GitHub Actions.

    GITHUB_TOKEN=... python3 scripts/stats_cards.py earth-bhumi22
    python3 scripts/stats_cards.py earth-bhumi22 --mock      # offline preview
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request

from lib import (CHERRY, CHERRY_HI, CREAM, DIM, MUTED, NAVY_DEEP, NAVY_LINE, NAVY_SOFT,
                 OLIVE, OLIVE_HI, WINE, WINE_2, YELLOW, frame, svg, t, text_width, write)

API = "https://api.github.com/graphql"


# ── data ───────────────────────────────────────────────────────────────────
def gql(query, token, variables=None):
    req = urllib.request.Request(
        API, data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]


LANG_FRAG = "languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }"


def fetch(login, token):
    base = gql(f"""
    query($login: String!) {{
      user(login: $login) {{
        createdAt
        followers {{ totalCount }}
        pullRequests {{ totalCount }}
        merged: pullRequests(states: MERGED) {{ totalCount }}
        issues {{ totalCount }}
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {{
          totalCount
          nodes {{ nameWithOwner stargazerCount {LANG_FRAG} }}
        }}
        contributionsCollection {{
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {{
            totalContributions
            weeks {{ contributionDays {{ date contributionCount contributionLevel weekday }} }}
          }}
        }}
      }}
    }}""", token, {"login": login})["user"]

    try:
        contrib = gql(f"""query($login: String!) {{ user(login: $login) {{
            repositoriesContributedTo(first: 50, includeUserRepositories: false,
                contributionTypes: [COMMIT, PULL_REQUEST]) {{
              totalCount nodes {{ nameWithOwner {LANG_FRAG} }} }} }} }}""",
                      token, {"login": login})["user"]["repositoriesContributedTo"]
    except Exception as e:  # keep going with what we have
        print("warning: could not read collaborations:", e)
        contrib = {"totalCount": 0, "nodes": []}

    # every year since the account was created, for all-time totals + streaks
    start_year = int(base["createdAt"][:4])
    now = dt.datetime.now(dt.timezone.utc)
    days, commits_all = {}, 0
    for y in range(start_year, now.year + 1):
        frm = f"{y}-01-01T00:00:00Z"
        to = f"{y}-12-31T23:59:59Z" if y < now.year else now.strftime("%Y-%m-%dT%H:%M:%SZ")
        c = gql("""query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
              contributionsCollection(from:$from,to:$to){ totalCommitContributions
                contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } } } }""",
                token, {"login": login, "from": frm, "to": to})["user"]["contributionsCollection"]
        commits_all += c["totalCommitContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]

    langs = {}
    seen = set()
    profile_repo = f"{login}/{login}".lower()
    for r in base["repositories"]["nodes"] + contrib["nodes"]:
        if r["nameWithOwner"].lower() in seen or r["nameWithOwner"].lower() == profile_repo:
            continue
        seen.add(r["nameWithOwner"].lower())
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    cal = base["contributionsCollection"]["contributionCalendar"]
    return dict(
        login=login,
        followers=base["followers"]["totalCount"],
        prs=base["pullRequests"]["totalCount"],
        merged=base["merged"]["totalCount"],
        issues=base["issues"]["totalCount"],
        repos=base["repositories"]["totalCount"],
        contributed=contrib["totalCount"],
        stars=sum(r["stargazerCount"] for r in base["repositories"]["nodes"]),
        commits_year=base["contributionsCollection"]["totalCommitContributions"],
        commits_all=commits_all,
        year_total=cal["totalContributions"],
        weeks=[[(d["date"], d["contributionCount"], d["contributionLevel"]) for d in w["contributionDays"]]
               for w in cal["weeks"]],
        days=days,
        langs=langs,
        today=now.date().isoformat(),
    )


def mock(login):
    rnd = random.Random(4)
    today = dt.date(2026, 12, 16)
    start = today - dt.timedelta(days=364 + (today.weekday() + 1) % 7)
    weeks, days, cur = [], {}, start
    while cur <= today:
        wk = []
        for _ in range(7):
            if cur > today:
                break
            act = rnd.random() < (0.35 + 0.4 * ((cur - start).days / 365))
            n = rnd.choice([1, 1, 2, 3, 4, 6, 9]) if act else 0
            lvl = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"][
                0 if n == 0 else 1 if n <= 1 else 2 if n <= 3 else 3 if n <= 5 else 4]
            wk.append((cur.isoformat(), n, lvl))
            days[cur.isoformat()] = n
            cur += dt.timedelta(days=1)
        weeks.append(wk)
    return dict(login=login, followers=2, prs=14, merged=11, issues=9, repos=2, contributed=6, stars=1,
                commits_year=212, commits_all=240, year_total=sum(days.values()), weeks=weeks, days=days,
                langs={"TypeScript": 420000, "Python": 310000, "NetLogo": 90000, "CSS": 40000,
                       "HTML": 21000, "JavaScript": 15000, "Verilog": 9000},
                today=today.isoformat())


# ── derived numbers ────────────────────────────────────────────────────────
def streaks(days, today):
    dates = sorted(days)
    longest, run, best_end, prev = 0, 0, None, None
    for d in dates:
        if days[d] > 0:
            run = run + 1 if prev and (dt.date.fromisoformat(d) - dt.date.fromisoformat(prev)).days == 1 and days[prev] > 0 else 1
            if run > longest:
                longest, best_end = run, d
        prev = d
    cur = 0
    day = dt.date.fromisoformat(today)
    if days.get(day.isoformat(), 0) == 0:
        day -= dt.timedelta(days=1)  # today isn't over yet
    while days.get(day.isoformat(), 0) > 0:
        cur += 1
        day -= dt.timedelta(days=1)
    best_start = (dt.date.fromisoformat(best_end) - dt.timedelta(days=longest - 1)).isoformat() if best_end else None
    return cur, longest, best_start, best_end


def fmt(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 10000 else f"{n:,}"


def nice_date(iso):
    return dt.date.fromisoformat(iso).strftime("%d %b %Y").lstrip("0") if iso else "—"


# ── cards ──────────────────────────────────────────────────────────────────
FONTS = ["pf700", "pf500i", "in400", "in500", "in600", "jb400", "jb600"]


def card_numbers(d):
    Wc, H = 490, 300
    fdefs, fbody = frame(Wc, H, uid="n")
    b = [fbody, t(28, 44, "BY THE NUMBERS", "jb600", 12, YELLOW, tracking=1.5),
         t(Wc - 28, 44, "public activity", "jb400", 12, DIM, "end")]
    cells = [(fmt(d["year_total"]), "contributions", "this year"),
             (fmt(d["commits_all"]), "commits", "all time"),
             (fmt(d["prs"]), "pull requests", f"{d['merged']} merged"),
             (fmt(d["issues"]), "issues", "opened"),
             (fmt(d["repos"]), "repositories", "of my own"),
             (fmt(d["contributed"]), "contributed to", "last year")]
    cw = (Wc - 56) / 3
    for i, (num, lab, sub) in enumerate(cells):
        x = 28 + (i % 3) * cw
        y = 112 + (i // 3) * 104
        col = [CREAM, CREAM, CHERRY_HI, CREAM, OLIVE_HI, YELLOW][i]
        b.append(t(x, y, num, "pf700", 40, col))
        b.append(t(x, y + 26, lab, "in500", 14, CREAM))
        b.append(t(x, y + 45, sub, "jb400", 11.5, DIM))
    b.append(f'<line x1="28" y1="176" x2="{Wc - 28}" y2="176" stroke="{NAVY_LINE}" stroke-dasharray="3 5"/>')
    return svg(Wc, H, "\n".join(b), FONTS, "GitHub numbers", fdefs)


def card_streak(d):
    Wc, H = 490, 300
    cur, longest, ls, le = streaks(d["days"], d["today"])
    total = sum(d["days"].values())
    fdefs, fbody = frame(Wc, H, uid="s")
    b = [fbody, t(28, 44, "STREAK", "jb600", 12, YELLOW, tracking=1.5),
         t(Wc - 28, 44, "updated daily", "jb400", 12, DIM, "end")]
    cx, cy, R = 136, 172, 74
    circ = 2 * 3.14159 * R
    frac = min(cur / max(longest, 1), 1) if longest else 0
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{NAVY_SOFT}" stroke-width="10"/>')
    b.append(f'<defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{YELLOW}"/>'
             f'<stop offset="1" stop-color="{CHERRY}"/></linearGradient></defs>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#sg)" stroke-width="10" stroke-linecap="round" '
             f'stroke-dasharray="{circ * frac:.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})">'
             f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{circ * frac:.1f} {circ:.1f}" dur="1.4s" fill="freeze"/></circle>')
    b.append(t(cx, cy + 12, str(cur), "pf700", 50, CREAM, "middle"))
    b.append(t(cx, cy + 38, "day streak" if cur == 1 else "days streak", "jb400", 11.5, MUTED, "middle"))
    # flame
    b.append(f'<path d="M{cx} {cy - R - 20} c-7 8 -11 13 -11 19 a11 11 0 0 0 22 0 c0 -6 -4 -11 -11 -19z" fill="{CHERRY_HI}" stroke="{NAVY_DEEP}" stroke-width="3"/>'
             f'<path d="M{cx} {cy - R - 6} c-3 4 -5 6 -5 9 a5 5 0 0 0 10 0 c0 -3 -2 -5 -5 -9z" fill="{YELLOW}"/>')
    x = 262
    b.append(t(x, 112, "LONGEST", "jb600", 11.5, CHERRY_HI, tracking=1.5))
    b.append(t(x, 152, f"{longest} days", "pf700", 32, CREAM))
    b.append(t(x, 174, f"{nice_date(ls)} – {nice_date(le)}" if longest else "—", "jb400", 11.5, DIM))
    b.append(f'<line x1="{x}" y1="196" x2="{Wc - 28}" y2="196" stroke="{NAVY_LINE}" stroke-dasharray="3 5"/>')
    b.append(t(x, 226, "ALL-TIME", "jb600", 11.5, OLIVE_HI, tracking=1.5))
    b.append(t(x, 264, fmt(total), "pf700", 32, CREAM))
    tw = text_width(fmt(total), "pf700", 32)
    b.append(t(x + tw + 10, 262, "contributions", "jb400", 11.5, DIM))
    return svg(Wc, H, "\n".join(b), FONTS, "Contribution streak", fdefs)


LANG_COLORS = [CHERRY_HI, YELLOW, OLIVE_HI, WINE_2, CHERRY, OLIVE, MUTED]


def card_langs(d):
    Wc, H = 490, 430
    fdefs, fbody = frame(Wc, H, uid="l")
    b = [fbody, t(28, 44, "LANGUAGES I SHIP IN", "jb600", 12, YELLOW, tracking=1.5),
         t(Wc - 28, 44, "by code size", "jb400", 12, DIM, "end")]
    items = sorted(d["langs"].items(), key=lambda kv: -kv[1])
    total = sum(v for _, v in items) or 1
    top = items[:6]
    rest = sum(v for _, v in items[6:])
    if rest:
        top.append(("Other", rest))
    # stacked bar
    x, bw = 28, Wc - 56
    b.append(f'<clipPath id="lc"><rect x="28" y="72" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#lc)">')
    for i, (name, v) in enumerate(top):
        w = bw * v / total
        b.append(f'<rect x="{x:.1f}" y="72" width="{w + .5:.1f}" height="14" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        x += w
    b.append("</g>")
    y = 132
    for i, (name, v) in enumerate(top):
        pct = 100 * v / total
        col = LANG_COLORS[i % len(LANG_COLORS)]
        b.append(f'<rect x="28" y="{y - 11}" width="10" height="10" rx="2" fill="{col}"/>')
        b.append(t(48, y, name, "in600", 15, CREAM))
        b.append(t(Wc - 28, y, f"{pct:.1f}%", "jb400", 13, MUTED, "end"))
        b.append(f'<rect x="28" y="{y + 10}" width="{Wc - 56}" height="4" rx="2" fill="{NAVY_SOFT}"/>')
        b.append(f'<rect x="28" y="{y + 10}" width="{(Wc - 56) * pct / 100:.1f}" height="4" rx="2" fill="{col}">'
                 f'<animate attributeName="width" from="0" to="{(Wc - 56) * pct / 100:.1f}" dur="1.2s" fill="freeze"/></rect>')
        y += 42
    if not items:
        b.append(t(28, 140, "No public code yet.", "in400", 15, MUTED))
    return svg(Wc, H, "\n".join(b), FONTS, "Top languages", fdefs)


LEVEL = {"NONE": NAVY_SOFT, "FIRST_QUARTILE": WINE_2, "SECOND_QUARTILE": CHERRY,
         "THIRD_QUARTILE": CHERRY_HI, "FOURTH_QUARTILE": YELLOW}


def card_calendar(d):
    W, H = 1000, 290
    fdefs, fbody = frame(W, H, uid="c")
    weeks = d["weeks"]
    cell, gap = 13, 4
    gx = W - 36 - len(weeks) * (cell + gap) + gap
    gy = 136
    b = [fbody, t(36, 46, "COMMIT LOG  ·  LAST 12 MONTHS", "jb600", 12, YELLOW, tracking=1.5),
         t(34, 90, "One square at a time.", "pf500i", 34, CREAM)]
    active = sum(1 for w in weeks for _, n, _ in w if n > 0)
    best = max((n for w in weeks for _, n, _ in w), default=0)
    sx = W - 36
    for num, lab in [(str(best), "best day"), (str(active), "active days"), (fmt(d["year_total"]), "contributions")]:
        lw = text_width(lab, "jb400", 11.5)
        b.append(t(sx, 90, lab, "jb400", 11.5, DIM, "end"))
        nw = text_width(num, "pf700", 30)
        b.append(t(sx - lw - 8, 92, num, "pf700", 30, CREAM, "end"))
        sx -= lw + nw + 34
    last_month = None
    for i, w in enumerate(weeks):
        x = gx + i * (cell + gap)
        m = w[0][0][5:7]
        if m != last_month and w[0][0][8:] <= "07":
            b.append(t(x, gy - 10, dt.date.fromisoformat(w[0][0]).strftime("%b").upper(), "jb400", 10.5, DIM))
            last_month = m
        for date, n, lvl in w:
            wd = (dt.date.fromisoformat(date).weekday() + 1) % 7
            y = gy + wd * (cell + gap)
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVEL.get(lvl, NAVY_SOFT)}">'
                     f'<title>{date}: {n}</title></rect>')
    for wd, lab in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        b.append(t(gx - 10, gy + wd * (cell + gap) + 10, lab, "jb400", 10, DIM, "end"))
    lx = 36
    b.append(t(lx, H - 22, "less", "jb400", 10.5, DIM))
    for i, c in enumerate(LEVEL.values()):
        b.append(f'<rect x="{lx + 36 + i * 17}" y="{H - 33}" width="13" height="13" rx="3" fill="{c}"/>')
    b.append(t(lx + 36 + 5 * 17 + 4, H - 22, "more", "jb400", 10.5, DIM))
    return svg(W, H, "\n".join(b), FONTS, "Contribution calendar", fdefs)


TIERS = ["C", "B", "A", "A+", "S", "S+"]
TIER_COL = [OLIVE, OLIVE_HI, YELLOW, CHERRY_HI, CHERRY, WINE_2]
TROPHIES = [
    ("Commits", "commits_all", [10, 50, 150, 300, 600, 1000]),
    ("Pull Requests", "prs", [1, 5, 15, 40, 80, 150]),
    ("Contributions", "year_total", [25, 100, 250, 500, 1000, 2000]),
    ("Repositories", "repos", [1, 3, 6, 12, 20, 40]),
    ("Collaborations", "contributed", [1, 3, 6, 10, 20, 40]),
    ("Stars", "stars", [1, 5, 15, 40, 100, 250]),
]


def card_trophies(d):
    W, H = 1000, 236
    fdefs, fbody = frame(W, H, uid="t")
    b = [fbody, t(36, 46, "TROPHY SHELF", "jb600", 12, YELLOW, tracking=1.5),
         t(W - 36, 46, "C · B · A · A+ · S · S+", "jb400", 12, DIM, "end")]
    n = len(TROPHIES)
    cw = (W - 72) / n
    for i, (name, key, th) in enumerate(TROPHIES):
        v = d[key]
        rank = sum(1 for x in th if v >= x)
        cx = 36 + cw * i + cw / 2
        col = TIER_COL[rank - 1] if rank else NAVY_LINE
        label = TIERS[rank - 1] if rank else "—"
        y0 = 70
        # cup
        b.append(f'<g opacity="{1 if rank else .55}">'
                 f'<path d="M{cx - 22} {y0} h44 v14 a22 22 0 0 1 -44 0z" fill="{col}"/>'
                 f'<path d="M{cx - 22} {y0 + 6} h-8 a9 9 0 0 0 9 13 M{cx + 22} {y0 + 6} h8 a9 9 0 0 1 -9 13" fill="none" stroke="{col}" stroke-width="3"/>'
                 f'<rect x="{cx - 4}" y="{y0 + 35}" width="8" height="10" fill="{col}"/>'
                 f'<rect x="{cx - 16}" y="{y0 + 45}" width="32" height="7" rx="2" fill="{col}"/>'
                 + t(cx, y0 + 22, label, "pf700", 17, NAVY_DEEP, "middle") + "</g>")
        if rank >= 4:
            b.append(f'<circle cx="{cx}" cy="{y0 + 14}" r="34" fill="none" stroke="{col}" stroke-opacity=".35">'
                     f'<animate attributeName="r" values="30;38;30" dur="3s" repeatCount="indefinite"/>'
                     f'<animate attributeName="stroke-opacity" values=".45;0;.45" dur="3s" repeatCount="indefinite"/></circle>')
        b.append(t(cx, 160, name, "in600", 14.5, CREAM, "middle"))
        b.append(t(cx, 180, f"{fmt(v)}", "jb400", 12, MUTED, "middle"))
        nxt = next((x for x in th if v < x), None)
        lo = th[rank - 1] if rank else 0
        frac = 1 if nxt is None else (v - lo) / (nxt - lo)
        bw = cw - 50
        b.append(f'<rect x="{cx - bw / 2}" y="194" width="{bw}" height="4" rx="2" fill="{NAVY_SOFT}"/>'
                 f'<rect x="{cx - bw / 2}" y="194" width="{bw * frac:.1f}" height="4" rx="2" fill="{col if rank else DIM}"/>')
        b.append(t(cx, 216, "maxed out" if nxt is None else f"next at {fmt(nxt)}", "jb400", 10.5, DIM, "middle"))
    return svg(W, H, "\n".join(b), FONTS, "Trophy shelf", fdefs)


if __name__ == "__main__":
    login = sys.argv[1] if len(sys.argv) > 1 else "earth-bhumi22"
    data = mock(login) if "--mock" in sys.argv else fetch(login, os.environ["GITHUB_TOKEN"])
    write("numbers.svg", card_numbers(data), "generated")
    write("streak.svg", card_streak(data), "generated")
    write("languages.svg", card_langs(data), "generated")
    write("calendar.svg", card_calendar(data), "generated")
    write("trophies.svg", card_trophies(data), "generated")
    print("live cards written for", login)
