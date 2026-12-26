#!/usr/bin/env python3
"""
Draws the fixed parts of the README into assets/. Edit the copy here, then run:

    python scripts/build_scene.py

Analytics and contributions are drawn separately by generate_stats.py.
"""
import json
import os
import random

from scene import DRIP_CSS, GROUND, ICE, LOOP, MOON, PALE, SLICES, SOFT, TXT, card, drip, icicle, n, poly, render, ribbon, skateboard, smooth, snowcap, snowfall, text, width

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
ICONS = json.load(open(os.path.join(HERE, "icons.json"), encoding="utf-8"))


def write(name, svg):
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def icon(name, x, y, size, fill=PALE):
    return f'<path fill="{fill}" transform="translate({n(x)} {n(y)})scale({size / 24:.3f})" d="{ICONS[name]}"/>'


def paragraph(x, y, lines, size=19, lead=28, fill=SOFT):
    return "".join(text(x, y + i * lead, l, size, 400, fill) for i, l in enumerate(lines))


# ---------------------------------------------------------------- hero
def coder(x, y):
    """Someone on the hill with a laptop, seen from behind against the moon, and a cat for company."""
    rim, coat, dark = "#A9C4FF", "#26346B", "#151D42"
    return (f'<g transform="translate({x} {y})">'
            # laptop light spilling on the snow, then the laptop's edge
            '<ellipse class="lap" cx="-46" cy="2" rx="86" ry="20" fill="url(#screen)"/>'
            '<path fill="#0E1433" d="M-70 -30l34 5v27l-34 -4Z"/><path fill="#BFE4FF" d="M-67 -26l29 4v20l-29 -3Z"/>'
            # legs folded, coat, arm
            f'<path fill="{dark}" d="M-44 6c-6 -14 10 -24 30 -22h36c22 -2 38 8 32 22c-20 8 -78 8 -98 0Z"/>'
            f'<path fill="{coat}" d="M-24 4c-8 -30 -6 -62 8 -72q14 -6 30 0c17 11 21 44 14 72c-14 6 -38 6 -52 0Z"/>'
            f'<path fill="{dark}" d="M8 -70c20 6 27 44 20 74c-6 3 -14 4 -22 4c12 -26 12 -54 2 -78Z"/>'
            f'<path fill="{coat}" d="M-18 -54c-14 8 -22 24 -26 40l12 6c6 -10 12 -18 20 -22Z"/>'
            f'<path fill="none" stroke="{rim}" stroke-width="2.4" stroke-linecap="round" d="M-18 -60c-13 9 -20 24 -24 40"/>'
            # scarf tails first, so the knot covers where they join
            '<g class="scarf"><path fill="#E4574F" d="M12 -68c18 -10 34 2 50 -8c10 -6 18 -4 26 -9c-2 12 -10 18 -22 21c-18 5 -34 0 -52 8Z"/>'
            '<path fill="#B53A45" d="M12 -64c14 -2 24 12 40 8c8 -2 13 1 20 0c-5 9 -13 12 -23 11c-15 -1 -26 -7 -38 -8Z"/></g>'
            '<path fill="#E4574F" d="M-20 -66c10 -12 32 -13 42 -1c1 6 -1 11 -5 14c-10 5 -24 5 -33 0c-4 -4 -5 -9 -4 -13Z"/><path fill="#B53A45" d="M4 -73c8 1 14 3 18 6c1 6 -1 11 -5 14q-6 3 -12 3c5 -8 5 -15 -1 -23Z"/>'
            # head: loose spiky hair with a moonlit side
            f'<g class="hair"><path fill="{dark}" d="M-27 -78l-7 8l0 -14l-9 1l7 -13l-6 -5l10 -6l-2 -10l11 1l3 -11l9 5l8 -10l6 9l11 -6l2 10l12 -1l-2 10l11 5l-7 7l8 11l-10 0l3 13l-9 -4l-3 9c-12 8 -34 8 -46 -9Z"/>'
            f'<path fill="none" stroke="{rim}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" d="M-43 -83l7 -13l-6 -5l10 -6l-2 -10l11 1l3 -11l9 5l8 -10"/></g>'
            # cat
            f'<g transform="translate(78 6)"><path class="tail" fill="none" stroke="{dark}" stroke-width="6" stroke-linecap="round" d="M12 -4c14 2 18 -8 14 -20"/>'
            f'<path fill="{dark}" d="M-14 0c-3 -16 1 -26 6 -30l-3 -16l9 6h8l9 -6l-3 16c6 6 8 18 5 30c-9 4 -22 4 -31 0Z"/>'
            f'<path fill="none" stroke="{rim}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M-15 -4c-1 -13 2 -22 7 -26l-3 -16l9 6"/></g></g>')


def pole(x, y):
    """A utility pole and its sagging wires, the way every anime evening has them."""
    c = "#0C1230"
    wires = "".join(f'<path fill="none" stroke="{c}" stroke-width="1.6" d="M-10 {a}Q{n(x * .52)} {b} {x + o} {y - h}M{x + o} {y - h}Q{x + 40} {y - h + 14} 1010 {y - h + 4}"/>'
                    for a, b, o, h in ((26, 128, -30, 268), (66, 160, -22, 238)))
    return (f'<g class="wire">{wires}</g>' + f'<path fill="{c}" d="M{x - 5} {y}l2 -292h7l2 292ZM{x - 38} {y - 270}h77v6h-77ZM{x - 28} {y - 240}h57v5h-57ZM{x + 7} {y - 226}h15v30h-15Z"/>'
            f'<path fill="#E9F0FF" d="M{x - 39} {y - 270}q19 -7 38 -3t40 0v2h-78ZM{x - 5} {y - 292}q5 -6 10 0v3h-10Z"/>')


def hero():
    g = GROUND
    css = ("@keyframes tw{50%{opacity:.15}}.tw{animation:tw 4s ease-in-out infinite}"
           f"@keyframes c{{to{{transform:translateX({LOOP}px)}}}}.c1{{animation:c 150s linear infinite}}.c2{{animation:c 95s linear infinite}}.c3{{animation:c 64s linear infinite}}"
           "@keyframes glow{50%{opacity:.62}}.glow{animation:glow 7s ease-in-out infinite}.lap{animation:glow 2.6s ease-in-out infinite}"
           "@keyframes hair{0%,100%{transform:none}40%{transform:rotate(1.6deg) scaleX(1.02)}70%{transform:rotate(-1.2deg)}}.hair{transform-origin:-4px -72px;animation:hair 3.2s ease-in-out infinite}"
           "@keyframes wire{0%,100%{transform:none}50%{transform:translateY(3px)}}.wire{animation:wire 5s ease-in-out infinite}"
           "@keyframes gust{0%,30%{stroke-dashoffset:120;opacity:0}38%{opacity:.7}62%,100%{stroke-dashoffset:-420;opacity:0}}.gust{stroke-dasharray:110 700;animation:gust 9s ease-in-out infinite}"
           "@keyframes star2{0%,40%{transform:none;opacity:0}42%{opacity:1}49%,100%{transform:translate(-260px,95px);opacity:0}}.star2{opacity:0;animation:star2 17s linear infinite}"
           "@keyframes scarf{0%,100%{transform:none}30%{transform:rotate(-7deg) scaleX(1.05)}65%{transform:rotate(5deg) scaleX(.95)}}.scarf{transform-origin:10px -66px;animation:scarf 3.2s ease-in-out infinite}"
           "@keyframes tail{0%,60%,100%{transform:none}75%{transform:rotate(16deg)}88%{transform:rotate(-8deg)}}.tail{transform-origin:12px -4px;animation:tail 5s ease-in-out infinite}"
           "@keyframes star{0%,86%{transform:none;opacity:0}88%{opacity:1}96%,100%{transform:translate(-330px,120px);opacity:0}}.star{opacity:0;animation:star 13s linear infinite}")
    defs = ('<linearGradient id="trail"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#9FBEFF" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="screen"><stop offset="0" stop-color="#8FD0FF" stop-opacity=".8"/><stop offset="1" stop-color="#8FD0FF" stop-opacity="0"/></radialGradient>')
    far = [(0, g + 26), (170, g + 4), (380, g + 24), (560, g + 14), (820, g - 6), (1000, g + 16)]
    near = [(0, g + 52), (210, g + 62), (430, g + 34), (690, g + 2), (860, g + 22), (1000, g + 44)]
    shade = [(1000, g + 74), (850, g + 52), (740, g + 36), (690, g + 60), (520, g + 72), (300, g + 92), (0, g + 84)]
    under = "L1000 %d" % (g + 94) + smooth([(1000, g + 94), (850, g + 84), (690, g + 99), (500, g + 90), (330, g + 101), (150, g + 88), (0, g + 97)])
    b = ['<path class="star" fill="none" stroke="url(#trail)" stroke-width="2.4" stroke-linecap="round" d="M560 40l74 -27"/><path class="star2" fill="none" stroke="url(#trail)" stroke-width="2" stroke-linecap="round" d="M960 58l60 -22"/>',
         f'<path fill="url(#night)" d="M0 {g + 78}h1000v40h-1000Z"/>',
         ribbon("hero")[0],
         f'<path fill="#8FA6E2" d="M0 {g + 26}{smooth(far)}V{g + 80}H0Z"/>', pole(930, g + 36),
         f'<path fill="#EAF0FF" d="M0 {g + 52}{smooth(near)}V{g + 80}H0Z"/>',
         f'<path fill="#B4C6F3" d="M1000 {g + 74}{smooth(shade)}V{g + 80}H1000Z"/>',
         # the hill breaks off in an uneven edge, with icicles under it
         "".join(icicle(x, g + 84, 7, h) for x, h in ((212, 24), (224, 36), (236, 22), (846, 20), (857, 30))),
         f'<path fill="url(#snow2)" d="M0 {g + 72}{smooth([(0, g + 72), (300, g + 80), (560, g + 64), (820, g + 60), (1000, g + 70)])}{under}Z"/>',
         coder(MOON[0], g + 8),
         # a skateboard left leaning on the pole
         f'<g transform="translate(909 {g + 36}) rotate(-72) translate(27 0)">{skateboard()}</g>',
         # gusts of wind
         f'<path class="gust" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" d="M430 {g - 62}c90 -26 150 16 230 -4s60 -52 30 -50s-14 40 40 36s130 -26 250 -10"/>',
         f'<path class="gust" style="animation-delay:-4s" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" d="M40 {g - 14}c120 -30 190 18 300 0s150 -22 260 -2"/>',
         snowfall("hero"),
         text(60, 128, "Prince Kumar", 62, 700, TXT, track=-.5),
         text(62, 168, "Full-stack developer", 27, 500, "#BFD4FF"),
         text(62, 198, "React, Next.js and Node.js, with C++ for DSA", 19, 400, "#D5DDF5")]
    write("hero", render("hero", "".join(b), "Prince Kumar, full-stack developer", css, defs=defs))


def nap(x, y):
    """A cat asleep on a ledge at (x, y), tail hanging over the edge."""
    c, rim = "#0D1434", "#A9C4FF"
    return (f'<path class="tail" fill="none" stroke="{c}" stroke-width="5.5" stroke-linecap="round" d="M{x + 23} {y - 4}c9 2 9 12 5 21"/>'
            f'<path fill="{c}" d="M{x - 30} {y + 2}c-6 -8 -5 -15 1 -18l0 -8l7 5h6l7 -5l1 8c10 -8 34 -6 36 13c0 3 -1 4 -3 5Z"/>'
            f'<path fill="none" stroke="{rim}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M{x - 32} {y - 6}c-1 -5 0 -8 3 -10l0 -8l7 5h6l7 -5l1 8c7 -5 18 -6 26 -2"/>'
            f'<path fill="none" stroke="{rim}" stroke-width="1.4" stroke-linecap="round" d="M{x - 26} {y - 8}q2.5 2 5 0M{x - 16} {y - 8}q2.5 2 5 0"/>')


def sparkle(x, y, k, delay):
    return f'<path class="spark" style="animation-delay:-{delay}s" fill="#fff" d="M{x} {y - k}Q{x} {y} {x + k} {y}Q{x} {y} {x} {y + k}Q{x} {y} {x - k} {y}Q{x} {y} {x} {y - k}Z"/>'


def links():
    """Cel-shaded buttons: ink outline, two flat tones, a hard drop shadow."""
    top = SLICES["links"][0] + 38
    for key, label, x, w in (("linkedin", "LinkedIn", 0, 320), ("instagram", "Instagram", 320, 310), ("email", "princekrr267@gmail.com", 630, 370)):
        a, b = (24 if x == 0 else x + 10), (976 if x + w == 1000 else x + w - 10)
        tw = 26 + 12 + width(label, 21, 500)
        ix, w2 = (a + b - tw) / 2, b - a
        body = (f'<rect x="{a}" y="{top + 6}" width="{w2}" height="56" rx="18" fill="#04071A"/><rect x="{a}" y="{top}" width="{w2}" height="56" rx="18" fill="#2C3F8F"/>'
                f'<path fill="#1D2B6B" d="M{a} {top + 30}Q{n(a + w2 * .3)} {top + 42} {n(a + w2 * .55)} {top + 35}T{b} {top + 24}V{top + 38}a18 18 0 0 1 -18 18H{a + 18}a18 18 0 0 1 -18 -18Z"/>'
                f'<rect x="{a}" y="{top}" width="{w2}" height="56" rx="18" fill="none" stroke="#04071A" stroke-width="3"/>'
                + snowcap(a + 12, top, w2 - 24, len(label) + 3)
                + icon(key, ix, top + 17, 25, "#BFE4FF") + text(ix + 38, top + 37, label, 21, 500))
        if key == "instagram":
            body += nap(b - 66, top)
        elif key == "linkedin":
            body += sparkle(b - 26, top + 25, 8, 1.6) + sparkle(b - 40, top + 17, 4, .9)
        css = (f"@keyframes tail{{0%,55%,100%{{transform:none}}70%{{transform:rotate(14deg)}}85%{{transform:rotate(-8deg)}}}}.tail{{transform-origin:{b - 43}px {top - 6}px;animation:tail 5s ease-in-out infinite}}"
               if key == "instagram" else "@keyframes spark{0%,100%{opacity:.95}50%{opacity:.15}}.spark{animation:spark 3.2s ease-in-out infinite}")
        write("link-" + key, render("links", body, label, css, (x, w)))


# ---------------------------------------------------------------- about and college
def about():
    y = SLICES["about"][0] + 46
    b = [card(24, y, 952, 138, 31, ice=332), drip(332, y + 152, 1),
         text(60, y + 50, "About me", 28, 700),
         paragraph(60, y + 83, ["I build real-time web apps and practise DSA in C++.", "Technical Head at Hashtag Official Society."]),
         f'<path stroke="{ICE}" stroke-opacity=".28" d="M572 {y + 32}v78"/>',
         text(608, y + 50, "College", 28, 700),
         paragraph(608, y + 83, ["B.Tech CSE, JIMS EMTC Greater Noida", "2024 to 2028, CGPA 8.03"])]
    write("about", render("about", "".join(b), "About me and college", DRIP_CSS))


# ---------------------------------------------------------------- tech arsenal, frozen into ice blocks
def stack():
    top = SLICES["stack"][0] + 34
    rows = [["JavaScript", "TypeScript", "C++", "Java", "Python", "React", "Next.js", "Tailwind CSS"],
            ["Node.js", "Express", "Socket.IO", "MongoDB", "PostgreSQL", "MySQL", "Docker", "GitHub Actions"]]
    short = {"Tailwind CSS": "Tailwind", "GitHub Actions": "Actions"}
    b = [text(40, top + 34, "Tech arsenal", 30, 700)]
    w, h, d = 100, 88, 9
    for r, row in enumerate(rows):
        for c, name in enumerate(row):
            x, y = 34 + c * 117.5, top + 66 + r * 122
            rng = random.Random(name)
            a = rng.uniform(.25, .6)
            b.append(poly([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], "#CDEBFF", 'opacity=".85" ')      # lit top face
                     + poly([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], "#2D6F9A", 'opacity=".9" ')
                     + f'<path fill="#131C40" fill-opacity=".9" d="M{n(x)} {n(y)}h{w}v{h}h-{w}Z"/><path fill="url(#frost)" stroke="#8FD3FE" stroke-opacity=".45" d="M{n(x)} {n(y)}h{w}v{h}h-{w}Z"/>'
                     + poly([(x, y), (x + w * a, y), (x, y + h * (a + .25))], "#fff", 'opacity=".09" ')
                     + poly([(x + w, y + h), (x + w * (1 - a), y + h), (x + w, y + h * .45)], "#8FD3FE", 'opacity=".1" ')
                     + f'<path fill="none" stroke="#fff" stroke-opacity=".32" stroke-width=".8" d="M{n(x + w * a)} {n(y)}l{n(rng.uniform(-9, 9))} 13l{n(rng.uniform(4, 13))} 11l{n(rng.uniform(-8, 2))} 9"/>')
            b.append(snowcap(x + 1, y - d + 1, w + d - 4, name))
            b.append(icon(name, x + w / 2 - 16, y + 17, 32) + text(x + w / 2, y + 73, short.get(name, name), 16, 500, TXT, "middle"))
    write("stack", render("stack", "".join(b), "Tech arsenal"))


# ---------------------------------------------------------------- projects
def turned(cx, base, prof):
    """A chess piece turned from ice, from (radius, height) pairs."""
    left = [(cx - r, base - h) for r, h in prof]
    right = [(cx + r, base - h) for r, h in prof][::-1]
    return f'<path fill="url(#piece)" d="M{n(left[0][0])} {n(left[0][1])}{smooth(left)}L{n(right[0][0])} {n(right[0][1])}{smooth(right)}Z"/>'


KING = [(27, 0), (27, 8), (21, 14), (13, 34), (10, 66), (13, 84), (19, 88), (12, 93), (17, 112), (10, 117), (3, 120)]
QUEEN = [(25, 0), (25, 8), (19, 14), (12, 32), (9, 58), (12, 74), (17, 78), (11, 82), (18, 102), (8, 98), (5, 106), (2, 109)]
PAWN = [(17, 0), (17, 6), (12, 11), (6, 26), (10, 32), (6, 35), (10, 43), (8, 51), (2, 55)]
ROOK = [(22, 0), (22, 8), (16, 14), (12, 30), (11, 54), (17, 62), (17, 76)]


def chess_art(cx, y):
    """Ice pieces on a polished board, seen in perspective."""
    def at(u, v):                                       # u, v in 0..8, v = 8 is nearest
        t = v / 8
        half = 118 + 92 * t ** 1.15
        return cx - half + 2 * half * u / 8, y - 74 + 92 * t ** 1.15
    o = []
    for v in range(8):
        d = "".join("M" + "L".join(f"{n(p[0])} {n(p[1])}" for p in (at(u, v), at(u + 1, v), at(u + 1, v + 1), at(u, v + 1))) + "Z"
                    for u in range(8) if (u + v) % 2 == 0)
        o.append(f'<path fill="#7CC4F2" opacity="{.16 + .05 * v:.2f}" d="{d}"/>')
    edge = [at(0, 0), at(8, 0), at(8, 8), at(0, 8)]
    o.append(poly(edge, "none", f'stroke="{ICE}" stroke-opacity=".6" '))
    l, r = edge[3], edge[2]
    o.append(poly([l, r, (r[0], r[1] + 9), (l[0], l[1] + 9)], "#3C86B5"))
    for prof, u, v, s in ((PAWN, 1.5, 2.5, .8), (ROOK, 6.5, 1.5, .85), (PAWN, 5.5, 3.5, .9), (QUEEN, 2.6, 4.2, 1), (KING, 4.4, 5.2, 1.06), (PAWN, 6.6, 6.3, 1.12), (PAWN, 1.3, 6.5, 1.12)):
        px, py = at(u, v)
        mv = ' class="mv"' if (u, v) == (6.6, 6.3) else ""            # this pawn keeps playing its opening move
        g = turned(0, 0, prof)
        if prof is ROOK:
            g += '<path fill="url(#piece)" d="M-17 -75v-12h8v5h5v-5h8v5h5v-5h8v12Z"/>'
        if prof is KING:
            g += '<path fill="#E9F6FF" d="M-2.5 -118v-7h-6v-5h6v-7h5v7h6v5h-6v7Z"/>'
        o.append(f'<g transform="translate({n(px)} {n(py)})"><g{mv}><g transform="scale({s} -{s * .2:.2f})" opacity=".2">{g}</g>'
                 f'<ellipse rx="{n(prof[0][0] * s * 1.1)}" ry="{n(5 * s)}" fill="#05080D" opacity=".45"/><g transform="scale({s})">{g}</g></g></g>')
    return "".join(o)


def globe_art(cx, cy, r=94):
    """A snow globe with a small lit neighbourhood and map pins: freelancers nearby."""
    rng = random.Random(9)
    css = "@keyframes g{from{transform:translateY(-16px)}to{transform:translateY(16px)}}.g{animation:g 7s ease-in-out infinite alternate}"
    css += "@keyframes pin{50%{transform:translateY(-6px)}}.pin{animation:pin 2.8s ease-in-out infinite}@keyframes lamp{0%,100%,46%,54%{opacity:1}50%{opacity:.55}}.lamp{animation:lamp 5s linear infinite}"
    clip = f'<clipPath id="ball"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
    grad = ('<radialGradient id="air" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#5DA9D8" stop-opacity=".55"/><stop offset=".55" stop-color="#17405C" stop-opacity=".75"/>'
            '<stop offset="1" stop-color="#0A1A28"/></radialGradient>')
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#air)"/><g clip-path="url(#ball)">']
    o.append(f'<path fill="#86B3D0" d="M{cx - r} {cy + 38}q50 -34 100 -12t100 -8v90h-200Z"/>')
    def home(x, y, w, h, wall):
        return (poly([(x, y), (x, y - h), (x + w / 2, y - h - w * .42), (x + w, y - h), (x + w, y)], wall)
                + f'<path fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" d="M{n(x - 3)} {n(y - h + 1)}L{n(x + w / 2)} {n(y - h - w * .42)}L{n(x + w + 3)} {n(y - h + 1)}"/>'
                + "".join(f'<path class="lamp" fill="#FFD48A" d="M{n(x + w * k)} {n(y - h * .62)}h{n(w * .2)}v{n(h * .34)}h-{n(w * .2)}Z"/>' for k in (.2, .6)))
    o.append(home(cx - 66, cy + 40, 36, 24, "#1B3A50") + home(cx + 32, cy + 38, 34, 26, "#1B3A50"))
    o.append(f'<path fill="url(#snow)" d="M{cx - r} {cy + 52}q46 -18 96 -4t100 -4v60h-200Z"/>' + home(cx - 22, cy + 58, 48, 34, "#12293A"))
    def pin(x, y, s, col):
        return f'<path fill="{col}" d="M{n(x)} {n(y)}c{n(-3 * s)} {n(-6 * s)} {n(-9 * s)} {n(-9 * s)} {n(-9 * s)} {n(-16 * s)}a{n(9 * s)} {n(9 * s)} 0 1 1 {n(18 * s)} 0c0 {n(7 * s)} {n(-6 * s)} {n(10 * s)} {n(-9 * s)} {n(16 * s)}Z"/><circle cx="{n(x)}" cy="{n(y - 16 * s)}" r="{n(3.6 * s)}" fill="#0A1A28"/>'
    links = [(cx - 48, cy - 10), (cx + 2, cy - 2), (cx + 49, cy - 14)]
    o.append(f'<path fill="none" stroke="{PALE}" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round" d="M{links[0][0]} {links[0][1]}Q{cx - 24} {cy - 62} {links[1][0]} {links[1][1]}Q{cx + 28} {cy - 66} {links[2][0]} {links[2][1]}"/>')
    o.append("".join(f'<g class="pin" style="animation-delay:-{t}s">{p}</g>' for t, p in
                     ((0, pin(*links[0], .95, ICE)), (.9, pin(*links[2], .95, ICE)), (1.8, pin(*links[1], 1.25, "#fff")))))
    d = "".join(f"M{n(cx + rng.uniform(-r, r))} {n(cy + rng.uniform(-r, r))}h.01" for _ in range(46))
    o.append(f'<path class="g" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".8" d="{d}"/></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{PALE}" stroke-opacity=".75" stroke-width="1.6"/>'
             f'<path fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".55" d="M{cx - 76} {cy - 20}A78 78 0 0 1 {cx - 34} {cy - 70}"/>')
    y = cy + r - 14
    o.append(f'<path fill="#24465E" d="M{cx - 62} {y}h124l14 30h-152Z"/><path fill="#3C6D8E" d="M{cx - 62} {y}h124l3 7h-130Z"/>' + snowcap(cx - 76, y + 28, 152, 6))
    return "".join(o), css, clip + grad


def projects():
    top = SLICES["projects"][0]
    y = top + 78
    title = text(40, top + 38, "Featured projects", 30, 700)

    def info(x, name, lines, cta):
        return (text(x, y + 262, name, 32, 700) + paragraph(x, y + 293, lines, 18, 26) + text(x, y + 367, cta, 18, 500, ICE))
    a = (title + card(24, y, 464, 388, 51) + chess_art(256, y + 190)
         + info(54, "next-chess", ["Full-stack chess platform on Next.js, React 19", "and Postgres, with Drizzle and Better Auth."], "Play it live"))
    css = "@keyframes mv{0%,30%{transform:none}42%,78%{transform:translate(-7px,-26px) scale(.93)}90%,100%{transform:none}}.mv{animation:mv 8s ease-in-out infinite}"
    write("project-chess", render("projects", a, "next-chess, a full-stack chess platform", css, (0, 500)))
    art, css, defs = globe_art(744, y + 116)
    b = (card(512, y, 464, 388, 57) + art
         + info(542, "SkillSphere", ["Hyperlocal freelance marketplace, built during my", "Nayoda internship. Bids, live chat and escrow."], "Read the source"))
    write("project-skillsphere", render("projects", b, "SkillSphere, a hyperlocal freelance marketplace", css, (500, 500), defs))


if __name__ == "__main__":
    for draw in (hero, about, links, stack, projects):
        draw()
