#!/usr/bin/env python3
"""
Generates snow-capped analytics SVGs for a GitHub profile README.

  assets/generated/overview.svg   contributions, streaks, repos, stars, top language
  assets/generated/languages.svg  most used languages
  assets/generated/heatmap.svg    contribution calendar for the last year

Standard library only. Runs inside a GitHub Action (see .github/workflows/analytics.yml).
With a GITHUB_TOKEN it uses the official API; without one it falls back to public pages.
"""
import os, re, json, math, random, html, datetime as dt, urllib.request, urllib.error

USER = os.environ.get("GH_USER", "Princekr267")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT_DIR", "assets/generated")
UA = {"User-Agent": "profile-analytics-script"}

SANS = "Inter,'Segoe UI',system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif"
P1, P2, EDGE = "#15181D", "#0E1115", "#272C34"
ICE, ICE2, DIM, DIM2, TXT = "#8FD3FE", "#BFE6FF", "#8A929B", "#A5ADB6", "#E8ECF0"
LANG_COLORS = ["#8FD3FE", "#A99BFF", "#7EE0B5", "#7FA8FF", "#F2D4A0", "#E58FB1", "#6FD6E8"]
OTHER_COLOR = "#8A929B"
LEVELS = ["#1A1F26", "#14405C", "#1F6A93", "#4FB3E8", "#BFE6FF"]


# ------------------------------------------------------------------ http helpers
def http(url, headers=None, data=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def api(path):
    h = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    return json.loads(http("https://api.github.com" + path, h))


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    res = json.loads(http("https://api.github.com/graphql",
                          {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}, body))
    if "errors" in res:
        raise RuntimeError(res["errors"])
    return res["data"]


# ------------------------------------------------------------------ data: repositories
def scrape_repos():
    out, seen, page = [], set(), 1
    while page <= 6:
        h = http(f"https://github.com/{USER}?tab=repositories&type=source&page={page}")
        items = re.split(r'<li[^>]*itemprop="owns"', h)[1:]
        new = 0
        for it in items:
            n = re.search(r'itemprop="name codeRepository"[^>]*>\s*([^<\s]+)', it)
            if not n or n.group(1) in seen:
                continue
            seen.add(n.group(1))
            lang = re.search(r'itemprop="programmingLanguage">([^<]+)<', it)
            st = re.search(r'/stargazers"[^>]*>(.*?)</a>', it, re.S)
            digits = re.sub(r"\D", "", re.sub(r"<[^>]+>", "", st.group(1))) if st else ""
            out.append(dict(name=n.group(1), stars=int(digits or 0), langs={}, lang=lang.group(1) if lang else None))
            new += 1
        if not new:
            break
        page += 1
    return out


def load_repos():
    try:
        repos, page = [], 1
        while True:
            chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
            repos += chunk
            if len(chunk) < 100:
                break
            page += 1
        out = []
        for r in repos:
            if r.get("fork"):
                continue
            try:
                langs = api(f"/repos/{USER}/{r['name']}/languages")
            except Exception:
                langs = {}
            out.append(dict(name=r["name"], stars=r["stargazers_count"], langs=langs, lang=r.get("language")))
        return out, "by code size across public repositories"
    except Exception as e:
        print("API unavailable, using public pages:", e)
        return scrape_repos(), "by number of public repositories"


def language_totals(repos, mode):
    tot = {}
    for r in repos:
        if r["name"].lower() == USER.lower():
            continue  # the profile repo itself (README, scripts) would skew the numbers
        if mode.startswith("by code size") and r["langs"]:
            for k, v in r["langs"].items():
                tot[k] = tot.get(k, 0) + v
        elif r["lang"]:
            tot[r["lang"]] = tot.get(r["lang"], 0) + 1
    return tot


# ------------------------------------------------------------------ data: contributions
def calendar_html(year):
    h = http(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', h):
        c = re.search(r"(\d+)\s+contribution", m.group(2))
        tips[m.group(1)] = int(c.group(1)) if c else 0
    days = {}
    for m in re.finditer(r"<td[^>]*ContributionCalendar-day[^>]*>", h):
        tag = m.group(0)
        d = re.search(r'data-date="([\d-]+)"', tag)
        i = re.search(r'\bid="([^"]+)"', tag)
        if d and i:
            days[d.group(1)] = tips.get(i.group(1), 0)
    return days


GQL = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def calendar_graphql(year):
    now = dt.datetime.utcnow()
    end = min(now, dt.datetime(year, 12, 31, 23, 59, 59))
    data = graphql(GQL, {"login": USER, "from": f"{year}-01-01T00:00:00Z", "to": end.strftime("%Y-%m-%dT%H:%M:%SZ")})
    weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def load_calendar():
    today = dt.date.today()
    start = today.year - 10
    if TOKEN:
        try:
            start = int(api(f"/users/{USER}")["created_at"][:4])
        except Exception:
            start = today.year - 5
    days, empty = {}, 0
    for y in range(today.year, max(start, today.year - 10) - 1, -1):
        got = None
        if TOKEN:
            try:
                got = calendar_graphql(y)
            except Exception as e:
                print("GraphQL failed, using page for", y, e)
        if got is None:
            got = calendar_html(y)
        days.update(got)
        if sum(got.values()) == 0:
            empty += 1
            if empty >= 2:
                break
        else:
            empty = 0
    return {dt.date.fromisoformat(k): v for k, v in days.items() if dt.date.fromisoformat(k) <= today}


def streaks(days):
    ds = sorted(days)
    best, cur, start, best_rng = 0, 0, None, None
    for d in ds:
        if days[d] > 0:
            if cur == 0:
                start = d
            cur += 1
            if cur > best:
                best, best_rng = cur, (start, d)
        else:
            cur = 0
    # current streak: today may still be empty
    i = len(ds) - 1
    if i >= 0 and days[ds[i]] == 0:
        i -= 1
    end = ds[i] if i >= 0 else None
    n = 0
    while i >= 0 and days[ds[i]] > 0:
        n += 1
        i -= 1
    cur_rng = (ds[i + 1], end) if n else None
    return n, cur_rng, best, best_rng


# ------------------------------------------------------------------ svg helpers
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(d):
    return f"{d:%b} {d.day}"


def defs():
    return (f'<linearGradient id="pan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P1}"/>'
            f'<stop offset="1" stop-color="{P2}"/></linearGradient>'
            '<linearGradient id="snowg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
            '<stop offset="1" stop-color="#CFE3F1"/></linearGradient>'
            '<filter id="b3" x="-5%" y="-400%" width="110%" height="900%"><feGaussianBlur stdDeviation="3"/></filter>')


def snowcap(x, y, w, rng, pad=20):
    x0, x1 = x + pad, x + w - pad
    segs, cx = [], x0
    while cx < x1 - 4:
        st = min(rng.uniform(14, 34), x1 - cx)
        hu = rng.uniform(5, 9) if rng.random() < .28 else rng.uniform(1.8, 4)
        hd = rng.uniform(5, 9) if rng.random() < .16 else rng.uniform(.4, 2)
        segs.append((cx, cx + st, hu, hd))
        cx += st
    bu, bd = y + 3.5, y + 6.5
    d = f"M{x0:.1f},{bu + 1:.1f}"
    for a, b, hu, hd in segs:
        d += f" Q{(a + b) / 2:.1f},{bu - hu * 2:.1f} {b:.1f},{bu:.1f}"
    d += f" L{x1:.1f},{bd:.1f}"
    for a, b, hu, hd in reversed(segs):
        d += f" Q{(a + b) / 2:.1f},{bd + hd * 2:.1f} {a:.1f},{bd:.1f}"
    d += " Z"
    out = [f'<path d="{d}" fill="#fff" opacity=".28" filter="url(#b3)"/>', f'<path d="{d}" fill="url(#snowg)"/>']
    for _ in range(int(w / 11)):
        px = x + w * (rng.random() ** .6)
        py = y + 9 + abs(rng.gauss(0, 9))
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rng.choice([.5, .7, .9, 1.2])}" fill="#fff" '
                   f'opacity="{max(.12, .85 - (py - y) / 38):.2f}"/>')
    for _ in range(int(w / 9)):
        px = x + w - abs(rng.gauss(0, 60)) - 4
        py = y + 6 + abs(rng.gauss(0, 18))
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rng.choice([.5, .7, 1])}" fill="#fff" '
                   f'opacity="{max(.1, .8 - (py - y) / 40):.2f}"/>')
    return "".join(out)


def card(x, y, w, h, rng, r=22):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#pan)" stroke="{EDGE}"/>'
            + snowcap(x, y, w, rng, pad=r))


def svg(W, H, body, css, title, extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{esc(title)}"><defs>{defs()}{extra_defs}</defs>'
            f'<style>@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}{css}</style>{body}</svg>')


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# ------------------------------------------------------------------ overview
def overview(total, first, cur, cur_rng, best, best_rng, n_repos, stars, top_lang):
    W, H = 1000, 300
    rng = random.Random(7)
    pct = min(1.0, cur / best) if best else 0
    css = (f"@keyframes ring{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:{100 - pct * 100:.1f}}}}}"
           ".arc{animation:ring 1.6s ease-out both}"
           "@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
           ".r1{animation:rise .8s ease-out both}.r2{animation:rise .8s ease-out .15s both}.r3{animation:rise .8s ease-out .3s both}")
    b = [card(2, 14, 996, 272, rng)]
    b.append(f'<line x1="335" y1="58" x2="335" y2="216" stroke="{EDGE}"/><line x1="665" y1="58" x2="665" y2="216" stroke="{EDGE}"/>')
    # col 1
    sub1 = f"{first:%b %Y} - Present" if first else ""
    b.append(f'<g class="r1"><text x="170" y="134" text-anchor="middle" font-family="{SANS}" font-size="56" font-weight="700" fill="{TXT}">{total:,}</text>'
             f'<text x="170" y="186" text-anchor="middle" font-family="{SANS}" font-size="15" fill="{DIM2}">Total contributions</text>'
             f'<text x="170" y="207" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{DIM}">{esc(sub1)}</text></g>')
    # col 2 ring
    cx, cy, r = 500, 112, 52
    rng_txt = f"{fmt(cur_rng[0])} - {fmt(cur_rng[1])}" if cur_rng else "No active streak"
    b.append(f'<g class="r2"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EDGE}" stroke-width="8"/>')
    if cur:
        b.append(f'<circle class="arc" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ICE}" stroke-width="8" stroke-linecap="round" '
                 f'pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" transform="rotate(-90 {cx} {cy})"/>')
    b.append(f'<circle cx="{cx}" cy="{cy - r}" r="12" fill="#13161B"/>'
             f'<path transform="translate({cx},{cy - r + 1}) scale(.95)" d="M0.5,-10 C1,-5 6,-3 6,3 C6,7 3.5,10 0,10 C-3.5,10 -6,7 -6,3 C-6,0 -4.5,-2 -3,-3.5 C-2.5,-1 -1.5,0 -0.5,0 C0.5,-3 -0.5,-6 0.5,-10Z" fill="{ICE}"/>')
    b.append(f'<text x="{cx}" y="{cy + 15}" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="700" fill="{TXT}">{cur}</text>'
             f'<text x="{cx}" y="186" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{ICE}">Current streak</text>'
             f'<text x="{cx}" y="207" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{DIM}">{esc(rng_txt)}</text></g>')
    # col 3
    sub3 = f"{fmt(best_rng[0])} - {fmt(best_rng[1])}" if best_rng else ""
    b.append(f'<g class="r3"><text x="830" y="134" text-anchor="middle" font-family="{SANS}" font-size="56" font-weight="700" fill="{TXT}">{best}</text>'
             f'<text x="830" y="186" text-anchor="middle" font-family="{SANS}" font-size="15" fill="{DIM2}">Longest streak</text>'
             f'<text x="830" y="207" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{DIM}">{esc(sub3)}</text></g>')
    b.append(f'<line x1="40" y1="228" x2="960" y2="228" stroke="{EDGE}"/>')
    for x, big, small in [(170, str(n_repos), "public repositories"), (500, str(stars), "stars earned"), (830, top_lang or "-", "most used language")]:
        b.append(f'<text x="{x}" y="263" text-anchor="middle" font-family="{SANS}"><tspan font-size="22" font-weight="700" fill="{ICE}">{esc(big)}</tspan>'
                 f'<tspan dx="8" font-size="15" fill="{DIM2}">{small}</tspan></text>')
    write("overview.svg", svg(W, H, "".join(b), css, "GitHub contribution overview"))


# ------------------------------------------------------------------ languages
def languages(tot, mode):
    W, H = 1000, 216
    rng = random.Random(8)
    items = sorted(tot.items(), key=lambda kv: -kv[1])
    top, rest = items[:7], sum(v for _, v in items[7:])
    if rest:
        top.append(("Other", rest))
    s = sum(v for _, v in top) or 1
    b = [card(2, 14, 996, 192, rng)]
    b.append(f'<text x="40" y="58" font-family="{SANS}" font-size="17" font-weight="600" fill="{TXT}">Most used languages</text>')
    b.append(f'<text x="960" y="58" text-anchor="end" font-family="{SANS}" font-size="13" fill="{DIM}">{mode}</text>')
    x0, bw = 40, 920
    clip = ('<clipPath id="bar"><rect x="40" y="78" width="920" height="16" rx="8"><animate attributeName="width" from="0" to="920" '
            'dur="1.4s" fill="freeze"/></rect></clipPath>')
    segs, x = [], x0
    for i, (name, v) in enumerate(top):
        w = bw * v / s
        col = OTHER_COLOR if name == "Other" else LANG_COLORS[i % len(LANG_COLORS)]
        segs.append(f'<rect x="{x:.1f}" y="78" width="{max(w - 3, 2):.1f}" height="16" fill="{col}"/>')
        x += w
    b.append(f'<rect x="40" y="78" width="920" height="16" rx="8" fill="{EDGE}"/>')
    b.append('<g clip-path="url(#bar)">' + "".join(segs) + "</g>")
    for i, (name, v) in enumerate(top):
        col = OTHER_COLOR if name == "Other" else LANG_COLORS[i % len(LANG_COLORS)]
        cx = 40 + (i % 4) * 230
        cy = 134 + (i // 4) * 38
        b.append(f'<circle cx="{cx + 5}" cy="{cy - 5}" r="5" fill="{col}"/>'
                 f'<text x="{cx + 18}" y="{cy}" font-family="{SANS}" font-size="15"><tspan fill="{TXT}">{esc(name)}</tspan>'
                 f'<tspan dx="8" fill="{DIM}">{100 * v / s:.1f}%</tspan></text>')
    write("languages.svg", svg(W, H, "".join(b), "", "Most used languages", clip))


# ------------------------------------------------------------------ heatmap
def heatmap(days):
    today = dt.date.today()
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    start = sunday - dt.timedelta(weeks=52)
    cols = [[start + dt.timedelta(weeks=c, days=r) for r in range(7)] for c in range(53)]
    vals = [days.get(d, 0) for col in cols for d in col if d <= today]
    mx, total = max(vals + [1]), sum(vals)
    W, H, pitch, cell = 1000, 252, 16, 13
    x0, y0 = 92, 92
    rng = random.Random(9)
    css = ("@keyframes wk{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}.wk{animation:wk .5s ease-out both}"
           "@keyframes sweep{0%{transform:translateX(0)}70%,100%{transform:translateX(1150px)}}.sweep{animation:sweep 9s linear 1.5s infinite}")
    b = [card(2, 14, 996, 228, rng)]
    b.append(f'<text x="40" y="58" font-family="{SANS}" font-size="17" font-weight="600" fill="{TXT}">{total:,} contributions in the last year</text>')
    lx = 740
    b.append(f'<text x="{lx}" y="58" font-family="{SANS}" font-size="12" fill="{DIM}">Less</text>')
    for i, c in enumerate(LEVELS):
        b.append(f'<rect x="{lx + 34 + i * 17}" y="47" width="13" height="13" rx="3" fill="{c}"/>')
    b.append(f'<text x="{lx + 34 + 5 * 17 + 4}" y="58" font-family="{SANS}" font-size="12" fill="{DIM}">More</text>')
    last_m = None
    for ci, col in enumerate(cols):
        for d in col:
            if d.day == 1 and d <= today and (last_m != d.month):
                if ci < 51:
                    b.append(f'<text x="{x0 + ci * pitch}" y="{y0 - 10}" font-family="{SANS}" font-size="12" fill="{DIM}">{d:%b}</text>')
                last_m = d.month
    for r, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        b.append(f'<text x="40" y="{y0 + r * pitch + 11}" font-family="{SANS}" font-size="11" fill="{DIM}">{name}</text>')
    for ci, col in enumerate(cols):
        cells = []
        for r, d in enumerate(col):
            if d > today:
                continue
            n = days.get(d, 0)
            lvl = 0 if n == 0 else min(4, max(1, math.ceil(4 * n / mx)))
            cells.append(f'<rect x="{x0 + ci * pitch}" y="{y0 + r * pitch}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[lvl]}"/>')
        b.append(f'<g class="wk" style="animation-delay:{ci * 0.018:.2f}s">{"".join(cells)}</g>')
    gh = 7 * pitch
    sw = ('<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#BFE6FF" stop-opacity="0"/>'
          '<stop offset=".5" stop-color="#BFE6FF" stop-opacity=".28"/><stop offset="1" stop-color="#BFE6FF" stop-opacity="0"/></linearGradient>'
          f'<clipPath id="gridclip"><rect x="{x0 - 4}" y="{y0 - 4}" width="{53 * pitch + 8}" height="{gh + 4}" rx="8"/></clipPath>')
    b.append(f'<g clip-path="url(#gridclip)"><rect class="sweep" x="-200" y="{y0 - 4}" width="200" height="{gh + 4}" fill="url(#sw)"/></g>')
    write("heatmap.svg", svg(W, H, "".join(b), css, f"{total} contributions in the last year", sw))


# ------------------------------------------------------------------ main
def main():
    repos, mode = load_repos()
    days = load_calendar()
    if not days:
        raise SystemExit("No contribution data found; leaving existing images untouched.")
    nz = [d for d, v in days.items() if v > 0]
    first = min(nz) if nz else None
    total = sum(days.values())
    cur, cur_rng, best, best_rng = streaks(days)
    tot = language_totals(repos, mode)
    top_lang = max(tot, key=tot.get) if tot else None
    stars = sum(r["stars"] for r in repos)
    overview(total, first, cur, cur_rng, best, best_rng, len(repos), stars, top_lang)
    languages(tot, mode)
    heatmap(days)
    print(f"user={USER} total={total} current={cur} longest={best} repos={len(repos)} stars={stars} top={top_lang} mode={mode}")


if __name__ == "__main__":
    main()
