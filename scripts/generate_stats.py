#!/usr/bin/env python3
"""
Draws the two data slices of the README into assets/generated:

  analytics.svg   total contributions, current streak, longest streak
  snowfall.svg    the past year as snowdrifts, one per week, that grow once while the page's snow falls

Standard library only. Runs in .github/workflows/analytics.yml with a GITHUB_TOKEN;
without one it falls back to the public contribution page.
"""
import datetime as dt
import glob
import json
import os
import random
import re
import urllib.request

from scene import DRIP_CSS, ICE, SLICES, SOFT, TXT, card, drip, n, render, ribbon, smooth, text
from scene import snowfall as falling

USER = os.environ.get("GH_USER", "Princekr267")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT_DIR", "assets/generated")
UA = {"User-Agent": "profile-analytics-script"}
TOP = SLICES["contributions"][0]


# ---------------------------------------------------------------- data
def http(url, headers=None, data=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


GQL = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){createdAt
contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def calendar_graphql(year):
    end = min(dt.datetime.now(dt.timezone.utc), dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
    body = {"query": GQL, "variables": {"login": USER, "from": f"{year}-01-01T00:00:00Z", "to": end.strftime("%Y-%m-%dT%H:%M:%SZ")}}
    res = json.loads(http("https://api.github.com/graphql",
                          {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}, json.dumps(body).encode()))
    if "errors" in res:
        raise RuntimeError(res["errors"])
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def calendar_html(year):
    h = http(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', h):
        c = re.search(r"(\d+)\s+contribution", m.group(2))
        tips[m.group(1)] = int(c.group(1)) if c else 0
    days = {}
    for m in re.finditer(r"<td[^>]*ContributionCalendar-day[^>]*>", h):
        d = re.search(r'data-date="([\d-]+)"', m.group(0))
        i = re.search(r'\bid="([^"]+)"', m.group(0))
        if d and i:
            days[d.group(1)] = tips.get(i.group(1), 0)
    return days


def load_calendar(today):
    """Every day back to the first two empty years in a row."""
    days, empty = {}, 0
    for y in range(today.year, today.year - 11, -1):
        got = None
        if TOKEN:
            try:
                got = calendar_graphql(y)
            except Exception as e:
                print("GraphQL failed, using the public page for", y, e)
        if got is None:
            got = calendar_html(y)
        days.update(got)
        empty = 0 if sum(got.values()) else empty + 1
        if empty == 2:
            break
    days = {dt.date.fromisoformat(k): v for k, v in days.items()}
    return {d: v for d, v in days.items() if d <= today}


def streaks(days):
    """((length, first, last) of the current streak, same for the longest)."""
    runs, run = [], []
    for d in sorted(days):
        if days[d]:
            run = run + [d] if run and (d - run[-1]).days == 1 else [d]
            if run[0] is run[-1]:
                runs.append(run)
            else:
                runs[-1] = run
        else:
            run = []
    best = max(runs, key=len)
    last = runs[-1]
    alive = (max(days) - last[-1]).days <= 1                  # today may still be empty
    span = lambda r: (len(r), r[0], r[-1])
    return span(last) if alive else (0, None, None), span(best)


# ---------------------------------------------------------------- analytics
def analytics(stats):
    y = SLICES["analytics"][0] + 40
    day = lambda d: f"{d:%b} {d.day}"
    now, best = stats["current"], stats["longest"]
    b = [card(24, y, 952, 206, 83, ice=712), drip(712, y + 220, 2)]
    b.append(f'<path stroke="{ICE}" stroke-opacity=".22" d="M341 {y + 40}v126M659 {y + 40}v126"/>')
    for cx, big, label, sub in ((182, f"{stats['ever']:,}", "Total contributions", f"{stats['since']:%b %Y} to now"),
                                (818, str(best[0]), "Longest streak", f"{day(best[1])} to {day(best[2])}")):
        b.append(text(cx, y + 104, big, 62, 700, TXT, "middle") + text(cx, y + 148, label, 20, 500, TXT, "middle")
                 + text(cx, y + 173, sub, 17, 400, SOFT, "middle"))
    # current streak: the ring fills towards the longest one, and a spark keeps circling it
    cx, cy, r = 500, y + 76, 48
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2A3567" stroke-width="7"/>')
    if now[0]:
        share = 100 * min(1, now[0] / best[0])
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ICE}" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="{share:.1f} 100" transform="rotate(-90 {cx} {cy})"/>')
    b.append(f'<g class="orbit"><circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="none"/><path fill="none" stroke="url(#trail)" stroke-width="3" stroke-linecap="round" d="M{cx - r} {cy}a{r} {r} 0 0 1 {r} -{r}"/><circle cx="{cx}" cy="{cy - r}" r="3.6" fill="#fff"/></g>')
    b.append(f'<circle cx="{cx}" cy="{cy - r}" r="15" fill="#131A38"/><g class="flame"><path fill="{ICE}" d="M{cx + 1} {cy - r - 14}c.5 6 7 9 7 16a8 8 0 0 1 -16 0c0 -4 2 -6 3.5 -8c.8 3 1.8 4 3 4c1.2 -4 -.5 -8 2.5 -12Z"/><path fill="#fff" d="M{cx} {cy - r - 1}c2 2.5 3.5 4 3.5 6a3.5 3.5 0 0 1 -7 0c0 -2 1.5 -3.5 3.5 -6Z"/></g>')
    b.append(text(cx, cy + 16, str(now[0]), 44, 700, TXT, "middle") + text(cx, y + 153, "Current streak", 20, 500, ICE, "middle")
             + text(cx, y + 177, f"{day(now[1])} to {day(now[2])}" if now[0] else "No active streak", 17, 400, SOFT, "middle"))
    css = (f"@keyframes orbit{{to{{transform:rotate(360deg)}}}}.orbit{{transform-origin:{cx}px {cy}px;animation:orbit 6s linear infinite}}"
           f"@keyframes flame{{0%,100%{{transform:none}}30%{{transform:scale(.93,1.1) rotate(-3deg)}}65%{{transform:scale(1.05,.94) rotate(3deg)}}}}.flame{{transform-origin:{cx}px {cy - r + 9}px;animation:flame 1.6s ease-in-out infinite}}" + DRIP_CSS)
    trail = '<linearGradient id="trail" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#8FD3FE" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
    return render("analytics", "".join(b), "GitHub analytics", css, defs=trail)


# ---------------------------------------------------------------- contributions
def weekly(days, today):
    """(first day, total) for the last 53 weeks, Sunday first like GitHub."""
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    starts = [sunday - dt.timedelta(weeks=w) for w in range(52, -1, -1)]
    return [(s, sum(days.get(s + dt.timedelta(days=i), 0) for i in range(7))) for s in starts]


COLUMN, TALLEST = 16, 285                 # px per week, depth of the busiest week
BUILD = 35                                  # seconds the drifts take to grow; they do it once and stay


def snowfall(days, stats, today):
    """The page's snow settles here: each week's drift grows, once, to the depth of its contributions."""
    rng = random.Random(7)
    weeks = weekly(days, today)
    busiest = max(v for _, v in weeks) or 1
    left, ground = 460 - 53 * COLUMN / 2, TOP + 496
    # a gentle root, so one huge week does not bury the shape of all the others
    depth = [TALLEST * (v / busiest) ** .75 for _, v in weeks]
    xs = [left + (i + .5) * COLUMN for i in range(53)]

    # a shoulder either side of each week's middle keeps weeks readable but still soft
    crest = [(-20, ground), (left - 22, ground - 1)]
    for i, h in enumerate(depth):
        prev = depth[i - 1] if i else 0
        crest += [(xs[i] - COLUMN / 2, ground - min(h, prev) - abs(h - prev) * .36), (xs[i], ground - h)]
    crest += [(xs[-1] + COLUMN / 2, ground - depth[-1] * .45), (xs[-1] + 26, ground - 1), (1020, ground)]
    line = f"M{n(crest[0][0])} {n(crest[0][1])}{smooth(crest)}"
    # cel shading: the same drift again, lower and to the right, in the shadow colour
    low = [(x + 5, ground - (ground - y) * .74 + 4) for x, y in crest]
    shadow = f"M{n(low[0][0])} {n(low[0][1])}{smooth(low)}"
    drift = (f'<g class="grow"><path fill="#F3F7FF" d="{line}V{ground + 8}H-20Z"/><path fill="url(#pile)" d="{shadow}V{ground + 8}H-15Z"/></g>')
    css = (f"@keyframes grow{{from{{transform:scaleY(.04)}}to{{transform:none}}}}.grow{{transform-origin:0 {ground}px;animation:grow {BUILD}s linear 1 both}}"
                      "@keyframes win{0%,100%{opacity:.7}50%{opacity:.4}}.win{animation:win 6s ease-in-out infinite}"
           f"@keyframes gt{{0%,70%,100%{{opacity:0}}85%{{opacity:1}}}}.gt{{animation:gt 5s ease-in-out infinite;opacity:0}}")

    # far behind the drifts: a village as flat shadows in the haze
    def shadows(base, tone, houses, trees):
        d = "".join(f"M{x} {base + 40}V{base - h}h-5L{n(x + w / 2)} {n(base - h - w * .42)}L{x + w + 5} {base - h}h-5V{base + 40}ZM{n(x + w * .7)} {base - h}v{n(-w * .36)}h7v{n(w * .36)}Z" for x, w, h in houses)
        for x, h in trees:
            for k, half in ((0, .24), (.24, .19), (.48, .13)):
                d += f"M{n(x - h * half)} {n(base - h * k)}L{x} {n(base - h * min(1, k + .56))}L{n(x + h * half)} {n(base - h * k)}Z"
        return f'<path fill="{tone}" d="{d}"/>'
    far, near = ground - 150, ground - 92
    village = (f'<path fill="#17215A" d="M0 {far + 4}C130 {far - 18} 260 {far + 8} 420 {far - 4}S720 {far - 22} 1000 {far + 2}V{ground}H0Z"/>'
               + shadows(far, "#17215A", [(148, 44, 24), (206, 36, 20), (470, 46, 26), (532, 38, 20), (756, 42, 26), (812, 46, 22)],
                         [(30, 54), (58, 40), (112, 48), (300, 58), (326, 42), (430, 46), (620, 56), (646, 40), (700, 48), (900, 58), (930, 42)])
               + f'<path fill="#0F1740" d="M0 {near - 6}C200 {near - 24} 330 {near + 8} 520 {near - 6}S820 {near - 20} 1000 {near - 2}V{ground}H0Z"/>'
               + shadows(near, "#0F1740", [(66, 56, 32), (366, 60, 34), (668, 58, 34), (872, 54, 30)],
                         [(12, 78), (44, 56), (160, 72), (194, 54), (262, 84), (460, 66), (490, 86), (588, 60), (760, 80), (792, 58), (958, 84), (986, 60)]))
    panes = "".join(f"M{x} {y}h5v6h-5Z" for x, y in ((82, near - 20), (100, near - 20), (386, near - 22), (402, near - 22), (690, near - 21), (890, near - 18), (166, far - 14), (488, far - 16), (772, far - 15), (830, far - 13)))
    village += f'<path class="win" fill="#FFCF87" opacity=".7" d="{panes}"/>'

    tall = [i for i, h in enumerate(depth) if h > 40]
    glints = "".join(f'<path class="gt" style="animation-delay:{BUILD + rng.uniform(0, 5):.1f}s" fill="#fff" transform="translate({n(xs[i])} {n(ground - depth[i] - 1)})" d="M0 -10L1.6 -1.6L10 0L1.6 1.6L0 10L-1.6 1.6L-10 0L-1.6 -1.6Z"/>'
                     for i in rng.sample(tall, min(6, len(tall))))
    land = f'<path fill="url(#snow2)" d="M0 {ground - 2}C160 {ground - 9} 300 {ground + 3} 470 {ground - 3}S800 {ground - 8} 1000 {ground - 2}V{TOP + 560}H0Z"/>'
    last, months = weeks[0][0].month, ""
    for i, (s, _) in enumerate(weeks):
        if s.month != last:
            last = s.month
            months += text(left + i * COLUMN, ground + 34, f"{s:%b}", 18, 700, "#25336E")
    head = text(40, TOP + 58, "Snow settles on every week I worked. Deeper is busier.", 25, 500)
    defs = (f'<linearGradient id="pile" gradientUnits="userSpaceOnUse" x1="0" y1="{ground - TALLEST}" x2="0" y2="{ground}"><stop offset="0" stop-color="#D3E0FF"/><stop offset="1" stop-color="#9DB6F0"/></linearGradient>'
            '<linearGradient id="lift" x2="0" y2="1"><stop offset="0" stop-color="#2A3F92" stop-opacity="0"/><stop offset="1" stop-color="#4A5DB4" stop-opacity=".6"/></linearGradient>')
    glow = f'<path fill="url(#lift)" d="M0 {ground - 330}h1000v330h-1000Z"/>'
    # the falling snow is drawn between village and drifts, so every flake ends its fall behind a crest
    return render("contributions", glow + village + ribbon("contributions")[0] + falling("contributions") + drift + glints + land + months + head,
                  f"{stats['total']} contributions in the past year, drawn as snowdrifts, one for each week", css, defs=defs)


# ---------------------------------------------------------------- main
def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    days = load_calendar(today)
    if not sum(days.values()):
        raise SystemExit("No contribution data found; leaving the existing images untouched.")
    year = {d: v for d, v in days.items() if d > today - dt.timedelta(days=365)}
    current, longest = streaks(days)
    stats = dict(total=sum(year.values()), ever=sum(days.values()), since=min(d for d, v in days.items() if v), current=current, longest=longest)
    draw(year, stats, today)
    print(USER, stats)


def draw(days, stats, today):
    os.makedirs(OUT, exist_ok=True)
    made = {"analytics.svg": analytics(stats), "snowfall.svg": snowfall(days, stats, today)}
    for old in glob.glob(os.path.join(OUT, "*.svg")):      # this folder only ever holds what is drawn here
        if os.path.basename(old) not in made:
            os.remove(old)
    for name, svg in made.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)


if __name__ == "__main__":
    main()
