"""
The scene behind the profile README: one winter night, with snow falling through it.

The README is one tall drawing (1000 x HEIGHT) cut into slices so each slice can
be its own link. Sky, snowfall, the snowy trail and the skateboarder riding it from
top to bottom live here in global coordinates; every
slice draws the part it can see, which keeps the seams invisible. Change a height
in SLICES, never in a single SVG.

Text is drawn as Jost outlines (scripts/font, SIL OFL) because an SVG inside a
README cannot load web fonts. Standard library only.
"""
import json
import math
import os
import random
import re

W = 1000
_heights = [("hero", 440), ("about", 236), ("links", 180), ("stack", 440), ("projects", 560),
            ("analytics", 350), ("contributions", 560)]
SLICES, _y = {}, 0              # name: (top, height)
for _name, _h in _heights:
    SLICES[_name] = (_y, _h)
    _y += _h
HEIGHT = _y

TXT, SOFT = "#F4F6FF", "#B9C2DE"
ICE, PALE, DEEP = "#8FD3FE", "#D6EEFF", "#1C5C86"

_font = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "font", "jost-outlines.json"), encoding="utf-8"))


def n(v):
    """Shortest readable number for path data."""
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


# ---------------------------------------------------------------- type
def _advances(s, size, weight, track):
    f = _font[str(weight)]
    k, x, out = size / f["upm"], 0, []
    for i, c in enumerate(s):
        out.append(x)
        x += f["glyphs"][c][0] * k + track
        x += f["kern"].get(s[i:i + 2], 0) * k
    return out, x - track


def width(s, size, weight=400, track=0):
    return _advances(s, size, weight, track)[1]


def text(x, y, s, size, weight=400, fill=TXT, anchor="start", track=0):
    """A line of type. Letters are references; render() adds each shape once per file."""
    k = size / _font[str(weight)]["upm"]
    adv, total = _advances(s, size, weight, track)
    x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
    uses = "".join(f'<use href="#g{weight // 100}-{ord(c)}" x="{round(a / k)}"/>' for c, a in zip(s, adv) if c != " ")
    return f'<g fill="{fill}" transform="translate({n(x)} {n(y)})scale({k:.4g} -{k:.4g})">{uses}</g>'


def _glyph_defs(body):
    ids = sorted(set(re.findall(r'#g(\d)-(\d+)"', body)))
    return "".join(f'<path id="g{w}-{c}" d="{_font[w + "00"]["glyphs"][chr(int(c))][1]}"/>' for w, c in ids)


# ---------------------------------------------------------------- shapes
def poly(pts, fill, extra=""):
    return f'<path fill="{fill}" {extra}d="M{"L".join(f"{n(x)} {n(y)}" for x, y in pts)}Z"/>'


def smooth(pts):
    """Catmull-Rom through pts, as bezier path data without the leading M."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        out.append(f"C{n(p1[0] + (p2[0] - p0[0]) / 6)} {n(p1[1] + (p2[1] - p0[1]) / 6)} "
                   f"{n(p2[0] - (p3[0] - p1[0]) / 6)} {n(p2[1] - (p3[1] - p1[1]) / 6)} {n(p2[0])} {n(p2[1])}")
    return "".join(out)


# ---------------------------------------------------------------- snow and ice
def snowcap(x, y, w, seed):
    """Uneven snow lying along a top edge, heavier in places."""
    rng = random.Random(seed)
    pts, cx = [(x, y + 3)], x
    while cx < x + w - 30:
        cx += rng.uniform(18, 46)
        pts.append((min(cx, x + w - 8), y - (rng.uniform(5, 11) if rng.random() < .3 else rng.uniform(1.5, 5))))
    pts.append((x + w, y + 3))
    low, cx = [(x + w, y + 3)], x + w
    while cx > x + 34:
        cx -= rng.uniform(16, 40)
        low.append((max(cx, x + 8), y + (rng.uniform(7, 13) if rng.random() < .22 else rng.uniform(4, 6))))
    low.append((x, y + 3))
    # cel shading: a flat white cap, and one hard-edged shadow along its lower side
    rim = [(px, py + 4.5) for px, py in pts[1:-1]]
    return (f'<path fill="#F6F9FF" d="M{n(x)} {n(y + 3)}{smooth(pts)}{smooth(low)}Z"/>'
            f'<path fill="#A9BFF3" d="M{n(x)} {n(y + 3)}{smooth([(x, y + 3)] + rim + [(x + w, y + 3)])}{smooth(low)}Z"/>')


def icicle(x, y, w, h, lean=0):
    """One icicle hanging from (x, y): a clear body, a lit left edge and a bright core."""
    a, b, t = x - w / 2, x + w / 2, x + lean
    return (f'<path fill="url(#icicle)" d="M{n(a)} {n(y)}C{n(a + w * .14)} {n(y + h * .35)} {n(t - w * .12)} {n(y + h * .7)} {n(t)} {n(y + h)}'
            f'C{n(t + w * .12)} {n(y + h * .7)} {n(b - w * .14)} {n(y + h * .35)} {n(b)} {n(y)}Z"/>'
            f'<path fill="#fff" opacity=".6" d="M{n(a + w * .16)} {n(y)}C{n(a + w * .26)} {n(y + h * .35)} {n(t - w * .06)} {n(y + h * .66)} {n(t)} {n(y + h * .95)}'
            f'C{n(t - w * .02)} {n(y + h * .6)} {n(a + w * .4)} {n(y + h * .3)} {n(a + w * .36)} {n(y)}Z"/>')


def drip(x, y, delay):
    """A drop that swells and falls; pair with DRIP_CSS."""
    return (f'<path class="drip" style="animation-delay:{delay}s" fill="#DFF3FF" d="M{n(x)} {n(y)}c2 4 3.4 5.4 3.4 7.4a3.4 3.4 0 0 1 -6.8 0c0 -2 1.4 -3.4 3.4 -7.4Z"/>')


DRIP_CSS = "@keyframes drip{0%,55%{transform:none;opacity:0}66%{transform:none;opacity:1}92%{opacity:.8}100%{transform:translateY(46px);opacity:0}}.drip{opacity:0;animation:drip 6s ease-in infinite}"


def card(x, y, w, h, seed, r=20, ice=None):
    """A glass panel under snow. ice puts one small cluster of icicles at that x."""
    hang = "".join(icicle(ice + dx, y + h - 1, 7, tall) for dx, tall in ((-12, 13), (0, 25), (11, 16))) if ice else ""
    return (hang + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glass)" stroke="url(#rim)" stroke-width="1.2"/>'
            + snowcap(x + r * .7, y, w - r * 1.4, seed))


# ---------------------------------------------------------------- props shared by the first and last slice
def pine(x, y, h, body="#0C1436", snow="#8EA5E6"):
    """A dark pine standing on (x, y) with snow on the moonlit side of each tier."""
    o = [f'<path fill="#070B1E" d="M{n(x - h * .03)} {n(y)}h{n(h * .06)}v{n(-h * .2)}h{n(-h * .06)}Z"/>']
    for i in range(4):
        base, half = y - h * (.1 + .19 * i), h * .25 * (1 - i * .2)
        top = y - h if i == 3 else base - h * .36
        o.append(poly([(x, top), (x + half, base), (x + half * .4, base - h * .025), (x, base + h * .02), (x - half * .45, base - h * .025), (x - half, base)], body)
                 + poly([(x, top), (x - half, base), (x - half * .55, base - h * .04), (x - half * .38, base - h * .1), (x - half * .12, base - h * .1)], snow))
    return "".join(o)


def skateboard(deck="#E4574F"):
    """Side view, wheels on y = 0, centred on x = 0."""
    return (f'<path fill="none" stroke="{deck}" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round" d="M-27 -13l7 4h40l7 -4"/>'
            '<path fill="#C9D4F5" d="M-17 -7h8v3h-8ZM9 -7h8v3h-8Z"/>'
            + "".join(f'<circle cx="{x}" cy="-3.6" r="3.8" fill="#FFE2B0"/><circle cx="{x}" cy="-3.6" r="1.4" fill="#7A4A3A"/>' for x in (-13, 13)))


def rider():
    """The coder from the first slice on a skateboard, the cat on its nose. Wheels on y = 0, facing right."""
    coat, dark, rim = "#33448C", "#1B2553", "#A9C4FF"
    return (skateboard("#4FC3C7")
            + f'<path fill="none" stroke="{dark}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" d="M-13 -13l3 -11l7 -8M4 -13l3 -10l-7 -9"/>'
            f'<path fill="none" stroke="{coat}" stroke-width="14" stroke-linecap="round" d="M-3 -34l4 -13"/>'
            f'<path fill="none" stroke="{coat}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M1 -47l-12 7l-9 -5M3 -46l10 8l9 -4"/>'
            '<path class="flag" fill="#E4574F" d="M2 -53c-10 -6 -18 2 -27 -4c-4 -2 -7 0 -10 -1c2 6 6 9 13 9c9 0 16 -4 24 1Z"/><path fill="none" stroke="#E4574F" stroke-width="5" stroke-linecap="round" d="M-3 -52h9"/>'
            f'<path fill="#FFDCC4" d="M-3 -62h12v8q-6 4 -11 0Z"/><path fill="{dark}" d="M-8 -57l-3 -3l1 -5l-4 -3l5 -3l0 -5l5 1l3 -4l4 3l5 -2l1 4l5 1l-2 4l3 4l-7 -1l-4 3l-5 -1l-2 6Z"/>'
            f'<path fill="{dark}" stroke="{rim}" stroke-width=".7" d="M13 -13c-1 -7 0 -10 3 -12l-1 -7l4 3h3l4 -3l0 7c3 3 3 8 2 12Z"/>')


# ---------------------------------------------------------------- backdrop
GROUND = 330                    # the snowy hill in the first slice


def cloud(x, y, w, seed, lit, base):
    """A cel-shaded cumulus bank: flat body, flat moonlit tops."""
    rng = random.Random(seed)
    puffs = []
    for i in range(9):
        t = (i + .5) / 9
        puffs.append((x + w * t, y - w * .05 * math.sin(math.pi * t) * rng.uniform(.6, 2.2), w * (.05 + .062 * math.sin(math.pi * t)) * rng.uniform(.85, 1.25)))
    disc = lambda px, py, pr: f"M{n(px - pr)} {n(py)}a{n(pr)} {n(pr)} 0 1 1 {n(2 * pr)} 0a{n(pr)} {n(pr)} 0 1 1 {n(-2 * pr)} 0Z"
    flat = f"M{n(x)} {n(y)}h{n(w)}q{n(w * .06)} {n(w * .05)} {n(-w * .05)} {n(w * .055)}h{n(-w * .9)}q{n(-w * .1)} {n(-w * .01)} 0 {n(-w * .055)}Z"
    return (f'<path fill="{lit}" d="{"".join(disc(*q) for q in puffs)}"/>'
            f'<path fill="{base}" d="{"".join(disc(px + pr * .16, py + pr * .34, pr * .93) for px, py, pr in puffs)}{flat}"/>')


def _sky():
    rng = random.Random(5)
    o = [f'<rect width="{W}" height="{GROUND + 110}" fill="url(#sky)"/>']
    d = "".join(f"M{round(rng.uniform(8, 992))} {round(rng.uniform(8, 270))}h.01" for _ in range(60))
    o.append(f'<path stroke="#DDE6FF" stroke-width="1.4" stroke-linecap="round" opacity=".6" d="{d}"/>')
    for i in range(7):                                     # a few four-point stars that twinkle
        x, y, k = rng.uniform(20, 980), rng.uniform(16, 200), rng.uniform(3, 6)
        o.append(f'<path class="tw" style="animation-delay:-{rng.uniform(0, 4):.1f}s" fill="#fff" d="M{n(x)} {n(y - k)}L{n(x + k * .2)} {n(y - k * .2)}L{n(x + k)} {n(y)}L{n(x + k * .2)} {n(y + k * .2)}L{n(x)} {n(y + k)}L{n(x - k * .2)} {n(y + k * .2)}L{n(x - k)} {n(y)}L{n(x - k * .2)} {n(y - k * .2)}Z"/>')
    mx, my = MOON
    o.append(f'<circle class="glow" cx="{mx}" cy="{my}" r="230" fill="url(#halo)"/><circle cx="{mx}" cy="{my}" r="104" fill="#F4F7FF"/>'
             f'<path fill="#D3DEFA" d="M{mx + 39} {my - 96.4}a104 104 0 0 1 0 192.8a150 150 0 0 0 0 -192.8Z"/>'
             f'<g fill="#DDE6FB"><circle cx="{mx - 40}" cy="{my - 34}" r="17"/><circle cx="{mx - 12}" cy="{my - 66}" r="9"/><circle cx="{mx - 62}" cy="{my + 12}" r="10"/><circle cx="{mx + 6}" cy="{my + 2}" r="13"/></g>')
    # clouds cross the whole sky: each layer is drawn twice, one LOOP apart, and slides by one LOOP
    far = cloud(-60, 318, 420, 3, "#5369B2", "#33457F") + cloud(470, 304, 300, 31, "#5369B2", "#33457F") + cloud(860, 294, 340, 8, "#6078C2", "#3B4F8E")
    near = cloud(250, 326, 380, 12, "#475DA2", "#28376B") + cloud(-130, 338, 300, 15, "#475DA2", "#243262") + cloud(740, 334, 330, 22, "#475DA2", "#28376B")
    wisp = "".join(f'<path d="M{x} {y}q{w * .2:.0f} -9 {w * .45:.0f} -5t{w * .55:.0f} 1q-{w * .2:.0f} 9 -{w * .5:.0f} 7t-{w * .5:.0f} -3Z"/>'
                   for x, y, w in ((120, 40, 190), (640, 30, 240), (1080, 46, 170)))
    for cls, art in (("c1", far), ("c2", near), ("c3", f'<g fill="#B9C8F5" opacity=".42">{wisp}</g>')):
        o.append(f'<g class="{cls}"><g id="{cls}">{art}</g><use href="#{cls}" x="-{LOOP}"/></g>')
    return "".join(o)


MOON = (690, 168)
LOOP = 1300                     # how far a cloud layer slides before it repeats


def _night(top, h):
    """Below the snowfield: near-black air, faint stars and two far-off glows."""
    rng = random.Random(21)
    o = [f'<path fill="url(#night)" d="M0 {top}h{W}v{h}H0Z"/>']
    for cx, y, rx, ry, col in ((120, 760, 420, 230, "aur2"), (900, 1240, 460, 260, "aur1"), (160, 1620, 420, 220, "aur2")):
        o.append(f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{col})" opacity=".3"/>')
    d = "".join(f"M{round(rng.uniform(6, 994))} {round(rng.uniform(GROUND + 110, HEIGHT - 260))}h.01" for _ in range(45))
    o.append(f'<path stroke="#BFE0F5" stroke-width="1.3" stroke-linecap="round" opacity=".35" d="{d}"/>')
    return "".join(o)


# Snowfall. One tile of flakes repeats down the whole page and moves at one constant speed.
# Images on a page share a clock, so a flake that leaves one slice enters the next in step:
# it is born above the first slice and disappears into the snow in the last one.
TILE, SLANT, SPEED = 780, 60, 52                  # px, px sideways per tile, px per second


def snowfall(name):
    top, h = SLICES[name]
    rng = random.Random(41)
    layers = ""
    for count, size, op in ((40, 2, .5), (24, 3.2, .75), (9, 4.8, .9)):
        d = "".join(f"M{round(rng.uniform(0, W))} {round(rng.uniform(0, TILE))}h.01" for _ in range(count))
        layers += f'<path stroke-width="{size}" opacity="{op}" d="{d}"/>'
    copies = ""
    for k in range(top // TILE - 1, (top + h) // TILE + 1):
        x = SLANT * k % W
        copies += "".join(f'<use href="#sn" x="{x - W * j}" y="{k * TILE}"/>' for j in (0, 1))
    return f'<defs><g id="sn">{layers}</g></defs><g class="sn" stroke="#fff" stroke-linecap="round">{copies}</g>'


SNOW_CSS = f"@keyframes sn{{to{{transform:translate({SLANT}px,{TILE}px)}}}}.sn{{animation:sn {TILE / SPEED:g}s linear infinite}}"


# ---------------------------------------------------------------- the trail and its rider
T = {k: v[0] for k, v in SLICES.items()}
K = .87                         # sections shrink a little and step aside for the trail
PLACE = {"about": 14, "links": 14, "stack": 116, "projects": 14, "analytics": 116}
TRAIL = [(-70, GROUND + 74), (150, GROUND + 78), (400, GROUND + 76), (640, GROUND + 66), (800, GROUND + 64), (878, GROUND + 78), (930, T["about"] + 60), (944, T["about"] + 150), (930, T["links"] + 40),
         (900, T["links"] + 116), (760, T["links"] + 150), (480, T["links"] + 158), (240, T["links"] + 170), (90, T["stack"] + 30),
         (52, T["stack"] + 130), (76, T["stack"] + 230), (52, T["stack"] + 320), (110, T["stack"] + 384), (300, T["stack"] + 410), (600, T["stack"] + 414), (840, T["projects"] - 2),
         (938, T["projects"] + 80), (952, T["projects"] + 200), (928, T["projects"] + 320), (944, T["projects"] + 430), (860, T["projects"] + 496), (620, T["projects"] + 520), (320, T["projects"] + 536),
         (110, T["analytics"] + 18), (52, T["analytics"] + 100), (70, T["analytics"] + 190), (150, T["analytics"] + 262), (400, T["analytics"] + 290), (720, T["analytics"] + 300),
         (920, T["contributions"] + 20), (956, T["contributions"] + 120), (934, T["contributions"] + 230), (962, T["contributions"] + 340), (948, T["contributions"] + 440), (900, T["contributions"] + 492), (780, T["contributions"] + 505), (520, T["contributions"] + 505), (240, T["contributions"] + 505), (-80, T["contributions"] + 505)]


def along(pts, step=8):
    """Points at an even spacing along the curve through pts."""
    raw = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for t in (k / 24 for k in range(24)):
            raw.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    raw.append(pts[-1])
    out, need = [raw[0]], step
    for a, b in zip(raw, raw[1:]):
        L = math.dist(a, b)
        while L >= need:
            a = (a[0] + (b[0] - a[0]) * need / L, a[1] + (b[1] - a[1]) * need / L)
            out.append(a)
            L, need = math.dist(a, b), step
        need -= L
    return out


PATH = along(TRAIL)
FOLDS = [("links", 128, "#141E50", "#3D52A0", 1), ("stack", 372, "#121A47", "#364A94", -1), ("projects", 478, "#0F163E", "#31448A", 1), ("analytics", 250, "#121B49", "#3A4E9A", -1)]


def hillside(name):
    """Night air, then the snowy folds of the hill, one behind each crossing of the trail.
    A fold hides everything under it, so whatever is covered in this slice is left out."""
    top, h = SLICES[name]
    o = [_night(top, h)]
    for fold, dy, tone, rim, way in FOLDS:
        y = T[fold] + dy
        if y - 60 > top + h:
            break
        pts = [(x, y + 20 * math.sin(x / 210 + y) + way * (x - 500) * .035) for x in range(-20, 1060, 106)]
        low = [(x, yy + 9 + 6 * math.sin(x / 97)) for x, yy in pts]
        end = top + h + 2
        if max(yy for _, yy in low) + 20 < top:
            o = [f'<path fill="{tone}" d="M0 {top}h{W}v{h}H0Z"/>']
        else:
            line = lambda q: f"M{n(q[0][0])} {n(q[0][1])}{smooth(q)}"
            o.append(f'<path fill="{rim}" d="{line(pts)}L{n(low[-1][0])} {n(low[-1][1] + 8)}{smooth([(x, yy + 8) for x, yy in low[::-1]])}Z"/>'
                     f'<path fill="{tone}" d="{line(low)}V{max(end, y + 60)}H-20Z"/>')
        side = 960 if way < 0 else 34
        o += [pine(side + dx, y + 30 + dy2, tall, "#0B1232", "#7C93DA") for dx, dy2, tall in ((-26, 0, 52), (6, 6, 76)) if y + 40 > top]
    return "".join(o)


LAP, RUN = 46, 45               # seconds for one journey, and the part spent on the page
FIRST = next(i for i, (x, y) in enumerate(PATH) if x > 850)                       # where the bank leaves the hill
LAST = next(i for i, (x, y) in enumerate(PATH) if y > T["contributions"] + 497)   # where it meets the ground


def ribbon(name):
    """The trail as a bank of drifted snow. Returns its art, the line the board carves in it, and that line's CSS."""
    top, h = SLICES[name]
    seen = [i for i in range(FIRST, LAST + 1, 4) if top - 130 < PATH[i][1] < top + h + 130]
    if len(seen) < 3:
        return "", ""
    left, right, mid, glints = [], [], [], ""
    for i in seen:
        a, b = PATH[max(i - 4, 0)], PATH[min(i + 4, len(PATH) - 1)]
        L = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        x, y = PATH[i]
        # two slow waves a side: long swells, with now and then a fuller drift
        u = i / 4
        wa, wb = 18 + 5 * math.sin(u * .41) + 4 * math.sin(u * .97 + 1), 18 + 5 * math.sin(u * .33 + 2) + 4 * math.sin(u * 1.13)
        left.append((x + nx * wa, y + ny * wa * .85))
        right.append((x - nx * wb, y - ny * wb * .85))
        mid.append((x, y + 2))
        k = i // 4
        if k % 11 == 7:
            gx, gy = x + nx * 9, y + ny * 7
            glints += f'<path class="gl" style="animation-delay:-{k % 4}s" fill="#9FB6F2" d="M{n(gx)} {n(gy - 6)}Q{n(gx)} {n(gy)} {n(gx + 6)} {n(gy)}Q{n(gx)} {n(gy)} {n(gx)} {n(gy + 6)}Q{n(gx)} {n(gy)} {n(gx - 6)} {n(gy)}Q{n(gx)} {n(gy)} {n(gx)} {n(gy - 6)}Z"/>'
    back = right[::-1]
    d = f"M{n(left[0][0])} {n(left[0][1])}{smooth(left)}L{n(back[0][0])} {n(back[0][1])}{smooth(back)}Z"
    # the carved line is drawn at the rider's pace, so it always ends under the board
    at = lambda i: 100 * RUN / LAP * i / (len(PATH) - 1)
    line = f'<path class="carve" pathLength="1" fill="none" stroke="#A3B9F3" stroke-width="3.2" stroke-linecap="round" d="M{n(mid[0][0])} {n(mid[0][1])}{smooth(mid)}"/>'
    css = (f"@keyframes carve{{0%,{at(seen[0]):.2f}%{{stroke-dashoffset:1;opacity:1}}{at(seen[-1]):.2f}%,92%{{stroke-dashoffset:0;opacity:1}}97%{{stroke-dashoffset:0;opacity:0}}98%,100%{{stroke-dashoffset:1;opacity:0}}}}"
           f".carve{{stroke-dasharray:1 1.1;animation:carve {LAP}s linear infinite}}@keyframes gl{{50%{{opacity:.1}}}}.gl{{animation:gl 4s ease-in-out infinite}}")
    return (f'<defs><path id="rb" d="{d}"/></defs><use href="#rb" x="5" y="13" fill="#060A20" opacity=".5"/>'
            f'<use href="#rb" x="3" y="7" fill="#7F9AE4"/><use href="#rb" x="1.5" y="3" fill="#BACBF8"/><use href="#rb" y="-2" fill="#F6F9FF"/>{glints}{line}', css)


def _ride():
    """The rider follows the same points as the grooves, at one speed."""
    keys, last = [], 1
    N = RUN * 4                                            # one key each quarter second
    for k in range(N + 1):
        i = round(k / N * (len(PATH) - 1))
        a, b = PATH[max(i - 5, 0)], PATH[min(i + 5, len(PATH) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        lean = dx / math.hypot(dx, dy)                     # -1 heading left, 1 heading right
        way = 1 if lean > .12 else -1 if lean < -.12 else last
        turn = max(-24, min(24, math.degrees(math.atan2(dy, abs(dx))) * .5)) * way
        x, y = PATH[i]
        size = .7 + .16 * min(1, max(0, y - GROUND - 60) / 400)
        keys.append(f"{100 * RUN / LAP * k / N:.6g}%{{transform:translate({n(x)}px,{n(y + 3)}px) rotate({n(turn)}deg) scale({size * way:.2f},{size:.2f})}}")
        last = way
    end = keys[-1].split("{", 1)[1]
    keys.append("100%{" + end)                             # both ends of the path lie outside the page
    x, y = PATH[-1]
    css = (f"@keyframes go{{{''.join(keys)}}}.go{{animation:go {LAP}s linear infinite}}"
           "@keyframes flag{50%{transform:rotate(9deg) scaleX(.92)}}.flag{transform-origin:2px -52px;animation:flag .9s ease-in-out infinite}"
           "@keyframes spray{from{opacity:.9}to{transform:translate(-24px,-12px);opacity:0}}.spray{opacity:0;animation:spray .7s linear infinite}")
    spray = "".join(f'<circle class="spray" style="animation-delay:-{d}s" cx="-24" cy="-3" r="{q}"/>' for d, q in ((0, 3), (.2, 2.2), (.4, 3.4), (.55, 2)))
    return f'<g class="go" transform="translate({n(x)} {n(y)}) scale(-.84 .84)"><g fill="#fff">{spray}</g>{rider()}</g>', css


RIDER, RIDE_CSS = _ride()


def rides_through(name, x, w):
    """Whether the rider is ever inside this slice."""
    top, h = SLICES[name]
    return any(x - 60 < px < x + w + 60 and top - 20 < py < top + h + 90 for px, py in PATH)


def backdrop(name):
    if name == "hero":
        return _sky()
    return hillside(name) + ("" if name == "contributions" else ribbon(name)[0])


# ---------------------------------------------------------------- output
def _grad(id, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a < 1 else "") + "/>" for o, c, a in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def _radial(id, col, a):
    return (f'<radialGradient id="{id}"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/><stop offset=".45" stop-color="{col}" stop-opacity="{a * .38:.2f}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')


DEFS = {
    "sky": _grad("sky", [(0, "#080C24", 1), (.45, "#16235A", 1), (.8, "#3A4F98", 1), (1, "#8C86C4", 1)]),
    "aur1": _radial("aur1", "#5A4BC4", .42),
    "aur2": _radial("aur2", "#3F6BE0", .4),
    "night": (f'<linearGradient id="night" gradientUnits="userSpaceOnUse" x1="0" y1="{GROUND}" x2="0" y2="{HEIGHT}"><stop offset="0" stop-color="#0B1130"/>'
              '<stop offset=".6" stop-color="#070B1E"/><stop offset="1" stop-color="#101C4A"/></linearGradient>'),
    "halo": _radial("halo", "#A9C2FF", .6),
    "snow": _grad("snow", [(0, "#FFFFFF", 1), (1, "#C3D4F7", 1)]),
    "snow2": _grad("snow2", [(0, "#F6F9FF", 1), (.5, "#CBDBFA", 1), (1, "#7F9BDC", 1)]),
    "glass": _grad("glass", [(0, "#131A38", .93), (1, "#0B1026", .88)], .3),
    "rim": _grad("rim", [(0, "#8FD3FE", .55), (.4, "#46548C", .6), (1, "#8FD3FE", .3)], 1),
    "icicle": _grad("icicle", [(0, "#E9F6FF", .95), (.45, "#8FCBEF", .75), (1, "#D9F1FF", .9)]),
    "frost": _grad("frost", [(0, "#BFE6FF", .24), (.5, "#5FA9D6", .08), (1, "#8FD3FE", .17)], 1),
    "piece": _grad("piece", [(0, "#F4FBFF", 1), (.28, "#A9D6F2", 1), (.6, "#4C8DB8", 1), (1, "#B9E2F8", 1)], 1, 0),
}
CSS = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


TICK = .05                      # seconds between redraws on a phone


def on_phones(css, w):
    """The same animations at 20 steps a second, for when the image is shown phone-sized.

    Phones redraw a whole SVG for every animated frame. Moving everything on one shared tick
    cuts that work, and at phone size a step is about a pixel. Larger screens stay smooth.
    """
    out = ""
    for cls, name, secs in re.findall(r"\.(\w+)\{[^{}]*animation:(\w+) ([\d.]+)s", css):
        secs = float(secs)
        if cls == "go":                                    # its keys are already a quarter second apart
            out += f".go{{animation-timing-function:steps({round(.25 / TICK)})}}"
            continue
        frames = re.search(r"@keyframes " + name + r"\{((?:[^{}]*\{[^{}]*\})*)\}", css)[1]
        keys = []
        for sel, rule in re.findall(r"([^{}]*)\{([^{}]*)\}", frames):
            keys += [({"from": 0, "to": 100}.get(q) if q in ("from", "to") else float(q[:-1]), rule) for q in sel.split(",")]
        ticks = [(round(q / 100 * secs / TICK), rule) for q, rule in sorted(keys, key=lambda k: k[0])]
        total = round(secs / TICK)
        stops = [t for t, _ in ticks] + [total]
        steps = [max(1, b - a) for a, b in zip(stops, stops[1:])]
        body = "".join(f"{t * 100 / total:.7g}%{{{rule};animation-timing-function:steps({k})}}" for (t, rule), k in zip(ticks, steps))
        out += f"@keyframes {name}{{{body}}}.{cls}{{animation-timing-function:steps({max(1, stops[0] or steps[0])})}}"
    return f"@media(max-width:{round(w * .6)}px){{{out}}}"


def _flat(svg):
    """Fade fills and strokes themselves: whole-element opacity makes the browser draw an extra layer."""
    def fix(m):
        tag = m[0]
        line, fill = ' stroke="' in tag, ' fill="' in tag and ' fill="none"' not in tag
        if "class=" in tag or line == fill or "-opacity=" in tag:
            return tag
        return tag.replace(' opacity="', ' stroke-opacity="' if line else ' fill-opacity="')
    return re.sub(r'<(?:path|circle|ellipse|rect) [^>]* opacity="[^>]*>', fix, svg)


def render(name, body, label, css="", part=None, defs=""):
    """One slice as a standalone SVG. part=(x, w) cuts it vertically as well."""
    top, h = SLICES[name]
    x, w = part or (0, W)
    if part and name in PLACE:                             # the cuts move with the shrunken section
        lo = 0 if x == 0 else round(PLACE[name] + x * K, -1)
        hi = W if x + w == W else round(PLACE[name] + (x + w) * K, -1)
        x, w = lo, hi - lo
    inner = backdrop(name) + ("" if name in ("hero", "contributions") else snowfall(name)) + (
        f'<g transform="translate({PLACE[name]} {n(top * (1 - K))}) scale({K})">{body}</g>' if name in PLACE else body)
    if rides_through(name, x, w):
        inner += RIDER
        css += RIDE_CSS
    css += ribbon(name)[1]
    clip, wrap = "", ("", "")
    if name in ("hero", "contributions"):
        clip = f'<clipPath id="round"><rect y="{top if name == "hero" else top - 60}" width="{W}" height="{h + 60}" rx="20"/></clipPath>'
        wrap = ('<g clip-path="url(#round)">', "</g>")
    inner = _flat(inner)
    css = SNOW_CSS + css
    used = "".join(d for k, d in DEFS.items() if f"url(#{k})" in inner + defs)
    # "none" lets the browser absorb the sub-pixel rounding that would otherwise show as a hairline
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {top} {w} {h}" '
            f'preserveAspectRatio="none" role="img"><title>{esc(label)}</title><defs>{used}{_glyph_defs(inner)}{clip}{defs}</defs>'
            f'<style>{css}{on_phones(css, w)}{CSS}</style>{wrap[0]}{inner}{wrap[1]}</svg>\n')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
