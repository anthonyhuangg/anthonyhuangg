"""Six climbing-wall README variants built from contrib.json (GitHub contributionCalendar)."""

import json
import math
import random
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
CAL = json.loads((HERE / "contrib.json").read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]
WEEKS, TOTAL = CAL["weeks"], CAL["totalContributions"]
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

CELLS = {}
for w, week in enumerate(WEEKS):
    for day in week["contributionDays"]:
        d = (date.fromisoformat(day["date"]).weekday() + 1) % 7
        CELLS[(w, d)] = (day["contributionCount"], LEVEL[day["contributionLevel"]])
NW = len(WEEKS)

ROUTE, prev = [], 3
for w in range(NW):
    lvl, _, d = max((CELLS[(w, d)][1], -abs(d - prev), d) for d in range(7) if (w, d) in CELLS)
    d = d if lvl > 0 else prev
    ROUTE.append((w, d))
    prev = d
WEEK_TOTALS = [sum(CELLS[(w, d)][0] for d in range(7) if (w, d) in CELLS) for w in range(NW)]
SCORES = [sum(WEEK_TOTALS[: i + 1]) for i in range(NW)]
MONTHS, _last = [], None
for w, week in enumerate(WEEKS):
    m = date.fromisoformat(week["contributionDays"][0]["date"])
    if m.month != _last:
        if _last is not None and w < NW - 2:
            MONTHS.append((w, m.strftime("%b")))
        _last = m.month

NAME = "Anthony Huang"
ROLE = "Actuarial Studies and Computer Science at UNSW, Sydney"
EDU = "Actuarial Studies and Computer Science, UNSW"
STACK = ["Python", "TypeScript", "SQL", "React", "Next.js", "PostgreSQL"]
CONTRIB_LINE = f"{TOTAL:,} contributions in the last year"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
W = 840


def f(x):
    return f"{x:.4f}".rstrip("0").rstrip(".")


def appear(start, cycle, fade=0.95):
    a = start / cycle
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{f(a)};{f(a + 0.002)};{f(fade)};{f(fade + 0.015)};1" '
            f'dur="{cycle}s" repeatCount="indefinite"/>')


def vanish(start, cycle):
    a = start / cycle
    return (f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{f(a)};{f(a + 0.01)};1" '
            f'dur="{cycle}s" repeatCount="indefinite"/>')


def motion(pairs, cycle, end=0.955):
    vals = [pairs[0][0]] + [p for p, _ in pairs] + [pairs[-1][0], pairs[0][0], pairs[0][0]]
    ts = [0] + [t / cycle for _, t in pairs] + [end, end + 0.001, 1]
    assert all(b > a for a, b in zip(ts, ts[1:])), ts
    vs = ";".join(f"{x:.1f},{y:.1f}" for x, y in vals)
    return (f'<animateMotion values="{vs}" keyTimes="{";".join(f(t) for t in ts)}" calcMode="spline" '
            f'keySplines="{";".join(["0.4 0 0.2 1"] * (len(vals) - 1))}" dur="{cycle}s" repeatCount="indefinite"/>')


def dwell_pairs(points, arrive, dwell):
    return [pair for p, t in zip(points, arrive) for pair in ((p, t), (p, t + dwell))]


def counter(x, y, arrive, cycle, style, fmt=lambda s: f"{s:06d}", values=None, anchor="end", end=0.955):
    values = values or SCORES
    shown = [(fmt(0), 0.0)] + [(fmt(values[i]), arrive[i] + 0.15) for i in range(len(arrive))]
    out = []
    for k, (label, t) in enumerate(shown):
        b = shown[k + 1][1] if k + 1 < len(shown) else end * cycle
        if b <= t:
            continue
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="{style}" opacity="0">{label}'
                   f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{f(t / cycle)};{f(b / cycle)};1" '
                   f'calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/></text>')
    return out


def blob(cx, cy, r, rnd, squash=0.85):
    n = 7
    pts = []
    for k in range(n):
        ang = 2 * math.pi * k / n + rnd.uniform(-0.25, 0.25)
        rr = r * rnd.uniform(0.75, 1.15)
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang) * squash))
    mids = [((pts[k][0] + pts[(k + 1) % n][0]) / 2, (pts[k][1] + pts[(k + 1) % n][1]) / 2) for k in range(n)]
    d = f"M{mids[0][0]:.1f} {mids[0][1]:.1f}"
    for k in range(1, n + 1):
        p, m = pts[k % n], mids[k % n]
        d += f"Q{p[0]:.1f} {p[1]:.1f} {m[0]:.1f} {m[1]:.1f}"
    return d + "Z"


HOLD_R = {2: 4.6, 3: 6.0, 4: 7.4}


def hold(x, y, lvl, rnd, fill, extra=""):
    if lvl == 1:
        a = rnd.uniform(-30, 30)
        return (f'<rect x="-4.8" y="-1.8" width="9.6" height="3.6" rx="1.8" fill="{fill}" '
                f'transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})"{extra}/>')
    return f'<path d="{blob(x, y, HOLD_R[lvl], rnd)}" fill="{fill}"{extra}/>'


def climber(color, accent, swing, scale=1.2):
    rot = lambda a, b, cx, cy: (f'<animateTransform attributeName="transform" type="rotate" values="{a} {cx} {cy};{b} {cx} {cy};{a} {cx} {cy}" '
                                f'dur="{swing:.3f}s" repeatCount="indefinite"/>')
    return (f'<g transform="scale({scale})"><g stroke="{color}" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M0 0 L-3 12"/>'
            f'<path d="M-3 12 L7 4">{rot(-35, 25, -3, 12)}</path>'
            f'<path stroke="{accent}" stroke-width="4.5" d="M-3 12 L-4 27"/>'
            f'<path d="M-4 27 L-11 34 L-9 43">{rot(8, -12, -4, 27)}</path>'
            f'<path d="M-4 27 L4 34 L2 43">{rot(-10, 12, -4, 27)}</path>'
            f'</g><circle cx="-5" cy="7" r="4.2" fill="{color}"/></g>')


def standing(color, accent, scale=1.2):
    return (f'<g transform="scale({scale})"><g stroke="{color}" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M-5 0 L-1 -14 L3 0"/>'
            f'<path stroke="{accent}" stroke-width="4.5" d="M-1 -14 L-1 -28"/>'
            '<path d="M-1 -26 L-10 -37 M-1 -26 L8 -37"/>'
            f'</g><circle cx="-1" cy="-33" r="4.2" fill="{color}"/></g>')


def banner(title, sub, start, cycle, box, title_fill, sub_fill, font=MONO, cx=420, cy=160):
    return (f'<g opacity="0">{appear(start, cycle, 0.94)}'
            f'<rect x="{cx - 125}" y="{cy - 33}" width="250" height="66" rx="8" {box}/>'
            f'<text x="{cx}" y="{cy - 3}" text-anchor="middle" style="font: 800 22px {font}; fill: {title_fill}">{title}</text>'
            f'<text x="{cx}" y="{cy + 19}" text-anchor="middle" style="font: 12.5px {font}; fill: {sub_fill}">{sub}</text></g>')


def tapes(x, y, colors, text_fill="#15171a"):
    out = []
    for item, color in zip(STACK, colors):
        width = len(item) * 7 + 14
        out.append(f'<rect x="{x:.1f}" y="{y - 12}" width="{width}" height="17" rx="2" fill="{color}" transform="rotate(-1.5 {x:.1f} {y})"/>')
        out.append(f'<text x="{x + 7:.1f}" y="{y + 0.5}" style="font: 700 11px {MONO}; fill: {text_fill}">{item}</text>')
        x += width + 8
    return out


def svg(height, label, body):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" xml:space="preserve" role="img" aria-label="{label}">', "<style>text { white-space: pre; }</style>"] + body + ["</svg>"])


# ------------------------------------------------------------------ 1 & 6: gym wall, lit or by headlamp

def gym(night=False):
    H, gx0, px, gy0, py = 320, 42, 14.55, 98, 21
    cycle, cs, ce = 19.0, 0.8, 14.0
    t_per = (ce - cs) / NW
    arrive = [cs + i * t_per for i in range(NW)]
    pos = lambda w, d: (gx0 + w * px, gy0 + d * py)
    points = [pos(*p) for p in ROUTE]

    bg, seam, fg, dim = ("#0a0b0e", "#14161a", "#e6e9ee", "#5d6672") if night else ("#1c1f24", "#262a31", "#f0f6fc", "#9aa4b2")
    greens = {1: "#2f7a4b", 2: "#2fa35a", 3: "#3cc868", 4: "#7ce495"}
    tips = {3: "#7fe09b", 4: "#b8f5c7"}
    rnd = random.Random(11)
    holds = []
    for (w, d), (_, lvl) in sorted(CELLS.items()):
        if lvl == 0:
            continue
        x, y = pos(w, d)
        holds.append(hold(x, y, lvl, rnd, greens[lvl]))
        if lvl >= 3:
            holds.append(f'<path d="{blob(x - 1.2, y - 1.6, HOLD_R[lvl] * 0.45, rnd)}" fill="{tips[lvl]}" opacity="0.7"/>')

    body = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{bg}" stroke="#30363d"/>']
    body += [f'<line x1="{sx}" y1="68" x2="{sx}" y2="262" stroke="{seam}" stroke-width="2"/>' for sx in range(140, W, 140)]
    body.append(f'<line x1="1" y1="68" x2="{W - 1}" y2="68" stroke="{seam}" stroke-width="2"/>')
    body.append(f'<text x="24" y="34" style="font: 700 19px {SANS}; fill: {fg}">{NAME}</text>')
    body.append(f'<text x="24" y="54" style="font: 13px {SANS}; fill: {dim}">{ROLE}</text>')
    body.append(f'<text x="{W - 128}" y="34" text-anchor="end" style="font: 700 13px {MONO}; fill: {dim}">P1 SCORE</text>')
    body += counter(W - 24, 34, arrive, cycle, f"font: 700 14px {MONO}; fill: #ffd66b")
    body.append(f'<text x="{W - 24}" y="54" text-anchor="end" style="font: 12.5px {SANS}; fill: {dim}">{CONTRIB_LINE}</text>')
    body += [f'<text x="{gx0 + w * px - 4:.1f}" y="86" style="font: 10px {MONO}; fill: {dim}" opacity="0.7">{m}</text>' for w, m in MONTHS]

    if night:
        hx, hy = -6 * 1.2, 8 * 1.2
        lamp = dwell_pairs([(x + hx, y + hy) for x, y in points], arrive, t_per * 0.55)
        body.append('<defs><radialGradient id="beam"><stop offset="0" stop-color="#fff"/><stop offset="0.55" stop-color="#fff" stop-opacity="0.8"/>'
                    '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                    f'<mask id="lamp" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#000"/>'
                    f'<circle r="86" fill="url(#beam)">{motion(lamp, cycle)}</circle></mask></defs>')
        body.append(f'<g opacity="0.1">{"".join(holds)}</g>')
        body.append(f'<g mask="url(#lamp)">{"".join(holds)}</g>')
    else:
        body += holds

    rnd = random.Random(5)
    for i, (w, d) in enumerate(ROUTE):
        if CELLS.get((w, d), (0, 0))[1] == 0:
            continue
        x, y = points[i]
        r = HOLD_R.get(CELLS[(w, d)][1], 4.0) * 0.8
        body.append(f'<path d="{blob(x + 0.5, y + 0.5, r, rnd)}" fill="#ffffff" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;0.42;0.42;0;0" keyTimes="0;{f((arrive[i] + t_per * 0.6) / cycle)};'
                    f'{f((arrive[i] + t_per * 0.6) / cycle + 0.002)};0.955;0.97;1" dur="{cycle}s" repeatCount="indefinite"/></path>')

    body.append(f'<rect x="20" y="262" width="800" height="14" rx="4" fill="{"#121418" if night else "#2a2e35"}"/>')
    body += [f'<line x1="{mx}" y1="262" x2="{mx}" y2="276" stroke="{bg}" stroke-width="2"/>' for mx in range(120, 820, 100)]

    accent = "#ffd66b" if night else "#ffa657"
    lamp_dot = '<circle cx="-2" cy="7" r="1.8" fill="#fff6c8"/>' if night else ""
    body.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.01;0.03;0.945;0.955;1" dur="{cycle}s" repeatCount="indefinite"/>'
                f'{motion(dwell_pairs(points, arrive, t_per * 0.55), cycle)}{climber("#f0f6fc", accent, t_per * 2)}'
                f'<g transform="scale(1.2)">{lamp_dot}</g></g>')
    body.append(banner("SENT", f"{NW}-move traverse, flashed", ce + 0.3, cycle, 'fill="#0d1117" stroke="#ffd66b" stroke-width="1.5"', "#ffd66b", "#9aa4b2"))
    body += tapes(24, 300, ["#ffd66b", "#79c0ff", "#ff9ecb", "#7ee787", "#e6e9ee", "#d2a8ff"])
    body.append(f'<text x="{W - 24}" y="300" text-anchor="end" style="font: 12.5px {SANS}; fill: {dim}">Off the wall: gaming</text>')
    label = "Contribution graph as a night-time climbing wall lit by the climber's headlamp" if night else "Contribution graph as a climbing gym wall with a climber traversing it"
    return svg(H, label, body)


# ------------------------------------------------------------------ 2: Sydney sandstone boulder at dusk

def sandstone():
    H, gx0, px, gy0, py = 346, 42, 14.55, 122, 21
    cycle, cs, ce = 20.0, 0.8, 14.0
    t_per = (ce - cs) / NW
    arrive = [cs + i * t_per for i in range(NW)]
    pos = lambda w, d: (gx0 + w * px, gy0 + d * py)
    points = [pos(*p) for p in ROUTE]
    top_y = lambda x: 96 + 6 * math.sin(x / 70) + 4 * math.sin(x / 23 + 1)

    edge = [(x, top_y(x)) for x in range(10, 831, 20)]
    rock = f"M0 {H} L0 150 Q4 {edge[0][1] + 20:.1f} {edge[0][0]} {edge[0][1]:.1f} " + " ".join(f"L{x} {y:.1f}" for x, y in edge[1:]) + f" Q836 {edge[-1][1] + 10:.1f} 840 140 L840 {H} Z"
    body = ['<defs>'
            '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f2a50"/><stop offset="0.5" stop-color="#5b4677"/><stop offset="1" stop-color="#e3925e"/></linearGradient>'
            '<linearGradient id="stone" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#b56e3a"/><stop offset="0.5" stop-color="#d49a5e"/><stop offset="1" stop-color="#a65f2e"/></linearGradient>'
            f'<clipPath id="rock"><path d="{rock}"/></clipPath>'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="10"/></clipPath></defs>',
            '<g clip-path="url(#card)">',
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
            f'<path d="M0 104 Q120 70 260 96 T520 88 T840 92 L840 140 L0 140 Z" fill="#3b3157" opacity="0.6"/>',
            f'<path d="{rock}" fill="url(#stone)"/>', '<g clip-path="url(#rock)">']
    rnd = random.Random(3)
    for k in range(7):
        y0 = 118 + k * 28 + rnd.uniform(-6, 6)
        d = f"M0 {y0:.1f} " + " ".join(f"Q{x + 30} {y0 + rnd.uniform(-7, 7):.1f} {x + 60} {y0 + rnd.uniform(-3, 3):.1f}" for x in range(0, 840, 60))
        body.append(f'<path d="{d}" fill="none" stroke="#6e3a19" stroke-width="{rnd.uniform(1.5, 5):.1f}" opacity="0.28"/>')
    body.append("</g>")
    for (w, d), (_, lvl) in sorted(CELLS.items()):
        if lvl == 0:
            continue
        x, y = pos(w, d)
        if lvl == 1:
            a = rnd.uniform(-20, 20)
            body.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})"><rect x="-5" y="-2.6" width="10" height="2" rx="1" fill="#f0c08a"/>'
                        '<rect x="-5" y="-0.8" width="10" height="2.6" rx="1.3" fill="#4a2814"/></g>')
        else:
            r = HOLD_R[lvl]
            body.append(f'<path d="{blob(x, y - 1.3, r * 1.05, rnd)}" fill="#f0c08a" opacity="0.85"/>')
            body.append(f'<path d="{blob(x, y + 0.6, r * 0.82, rnd)}" fill="#3f2010"/>')

    for i, (w, d) in enumerate(ROUTE):
        if CELLS.get((w, d), (0, 0))[1] == 0:
            continue
        x, y = points[i]
        body.append(f'<path d="{blob(x, y - 3, 4.5, rnd)}" fill="#fffaf0" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;0.55;0.55;0;0" keyTimes="0;{f((arrive[i] + t_per * 0.6) / cycle)};'
                    f'{f((arrive[i] + t_per * 0.6) / cycle + 0.002)};0.955;0.97;1" dur="{cycle}s" repeatCount="indefinite"/></path>')

    body.append(f'<rect y="300" width="{W}" height="{H - 300}" fill="#1b1c17"/>')
    for x0, x1, c in ((26, 240, "#2f5d8a"), (250, 520, "#8a2f3c"), (530, 816, "#2f5d8a")):
        body.append(f'<rect x="{x0}" y="290" width="{x1 - x0}" height="14" rx="4" fill="{c}"/><line x1="{(x0 + x1) / 2}" y1="290" x2="{(x0 + x1) / 2}" y2="304" stroke="#00000055" stroke-width="2"/>')

    ex = points[-1][0]
    t_top = ce + 0.6
    pairs = dwell_pairs(points, arrive, t_per * 0.55) + [((ex, top_y(ex) + 2), t_top)]
    body.append(f'<g>{vanish(t_top + 0.05, cycle)}<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.01;0.03;1" dur="{cycle}s" repeatCount="indefinite"/>'
                f'{motion(pairs, cycle)}{climber("#1d1a24", "#2f8f9d", t_per * 2)}</g></g>')
    body.append(f'<g transform="translate({ex - 4:.1f} {top_y(ex - 4) + 1:.1f})" opacity="0">{appear(t_top + 0.05, cycle, 0.955)}{standing("#1d1a24", "#2f8f9d")}</g>')

    body.append(f'<text x="24" y="36" style="font: 700 20px {SANS}; fill: #fff7ee">{NAME}</text>')
    body.append(f'<text x="24" y="56" style="font: 13px {SANS}; fill: #e8d6ea">{ROLE}</text>')
    body.append(f'<text x="{W - 24}" y="36" text-anchor="end" style="font: 700 13px {SANS}; fill: #e8d6ea">{CONTRIB_LINE}</text>')
    body.append(f'<text x="{W - 24}" y="56" text-anchor="end" style="font: italic 13px {SERIF}; fill: #f6c79b" opacity="0">Topped out. {NW} moves, no falls.{appear(t_top + 0.4, cycle, 0.94)}</text>')
    body.append(f'<text x="24" y="330" style="font: 11.5px {MONO}; fill: #cbb9a4">{"   ".join(STACK)}</text>')
    body.append(f'<text x="{W - 24}" y="330" text-anchor="end" style="font: 12px {SANS}; fill: #cbb9a4">Off the rock: gaming</text>')
    body.append("</g>")
    body.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#30363d"/>')
    return svg(H, "Contribution graph as a sandstone boulder at dusk with a climber topping out", body)


# ------------------------------------------------------------------ 3: LED training board

def led_board():
    H, gx0, px, gy0, py = 330, 44, 14.55, 104, 24
    cycle, cs, ce = 18.0, 1.0, 12.5
    t_per = (ce - cs) / NW
    arrive = [cs + i * t_per for i in range(NW)]
    pos = lambda w, d: (gx0 + w * px, gy0 + d * py)
    rnd = random.Random(9)
    body = [f'<defs><filter id="glow" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="2.2" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0e0f12" stroke="#30363d"/>',
            f'<rect x="18" y="80" width="{W - 36}" height="196" rx="6" fill="#17181c" stroke="#25272d"/>']
    for w in range(NW):
        for d in range(7):
            x, y = pos(w, d)
            body.append(hold(x, y, rnd.choice([1, 2, 2, 3]), rnd, "#2b2d34"))
    levels = {1: 0.25, 2: 0.45, 3: 0.7, 4: 1}
    for (w, d), (_, lvl) in sorted(CELLS.items()):
        if lvl:
            x, y = pos(w, d)
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.6" fill="none" stroke="#3aa8ff" stroke-width="1.4" opacity="{levels[lvl]}"/>')
    for i, (w, d) in enumerate(ROUTE):
        x, y = pos(w, d)
        color = "#3ddc84" if i == 0 else "#ff4fa3" if i == NW - 1 else "#7fdcff"
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.4" fill="none" stroke="{color}" stroke-width="2.6" filter="url(#glow)" opacity="0">'
                    f'{appear(arrive[i], cycle, 0.955)}</circle>')
    body.append(f'<text x="24" y="36" style="font: 800 18px {SANS}; letter-spacing: 2px; fill: #f2f3f5">ANTHONY HUANG</text>')
    body.append(f'<text x="24" y="58" style="font: 13px {SANS}; fill: #8b919c">{ROLE}</text>')
    body.append(f'<text x="{W - 24}" y="34" text-anchor="end" style="font: 800 13px {SANS}; letter-spacing: 1.5px; fill: #ff4fa3">THE LAST TWELVE MONTHS</text>')
    body.append(f'<text x="{W - 24}" y="55" text-anchor="end" style="font: 12.5px {SANS}; fill: #8b919c">{CONTRIB_LINE}, set at 40 degrees</text>')
    body += counter(W - 40, 302, arrive, cycle, f"font: 700 12px {MONO}; fill: #7fdcff", fmt=lambda s: f"MOVE {s:02d} / {NW}",
                    values=list(range(1, NW + 1)))
    body.append(f'<text x="24" y="302" style="font: 12px {MONO}; fill: #8b919c">{"    ".join(STACK)}</text>')
    body.append(banner("SENT", "Off the board: gaming", ce + 0.4, cycle, 'fill="#0e0f12" stroke="#ff4fa3" stroke-width="1.5"', "#ff4fa3", "#c9ccd3", SANS))
    return svg(H, "Contribution graph as an LED training board lighting up a problem", body)


# ------------------------------------------------------------------ 4: pixel platformer

SPRITE = ["..HHHH..", ".HHHHHH.", ".SSESES.", ".SSSSSS.", "..OOOO..", ".OOOOOO.", "S.OOOO.S", "..BBBB..", "..B..B..", ".KK..KK."]
SPRITE_C = {"H": "#2b1d16", "S": "#f1c27d", "E": "#1a1a1a", "O": "#ff8c42", "B": "#2f4d8a", "K": "#151515"}


def pixel():
    H, gx0, px, gy0, py = 330, 36, 14.6, 112, 22
    cycle, cs, ce = 20.0, 0.8, 15.0
    t_per = (ce - cs) / NW
    arrive = [cs + i * t_per for i in range(NW)]
    pos = lambda w, d: (gx0 + w * px, gy0 + d * py)
    pal = {1: ("#6b6f80", "#9a9eb0", "#45485a"), 2: ("#3f9d5a", "#6fd18a", "#2a6b3d"), 3: ("#e0a83a", "#ffd479", "#9c6f1c"), 4: ("#5fd4ff", "#c4f1ff", "#2b8fb5")}
    body = ['<defs><linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#191638"/><stop offset="1" stop-color="#5b3f86"/></linearGradient>'
            '<pattern id="brick" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="#8a4630"/>'
            '<rect width="24" height="2" fill="#5a2a1a"/><rect x="11" y="2" width="2" height="10" fill="#5a2a1a"/></pattern>'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="10"/></clipPath></defs>',
            '<g clip-path="url(#card)" shape-rendering="crispEdges">', f'<rect width="{W}" height="{H}" fill="url(#dusk)"/>']
    for cx, cy, s in ((120, 82, 1), (430, 70, 1.3), (700, 88, 1)):
        body.append(f'<g transform="translate({cx} {cy}) scale({s})" fill="#ffffff" opacity="0.13">'
                    '<rect x="0" y="6" width="48" height="8"/><rect x="8" y="0" width="20" height="6"/><rect x="26" y="2" width="14" height="4"/></g>')
    for (w, d), (_, lvl) in sorted(CELLS.items()):
        if lvl == 0:
            continue
        x, y = pos(w, d)
        base, hi, lo = pal[lvl]
        x0, y0 = x - 6, y - 6
        body.append(f'<rect x="{x0:.1f}" y="{y0}" width="12" height="12" fill="{base}"/><rect x="{x0:.1f}" y="{y0}" width="12" height="2" fill="{hi}"/>'
                    f'<rect x="{x0:.1f}" y="{y0}" width="2" height="12" fill="{hi}"/><rect x="{x0:.1f}" y="{y0 + 10}" width="12" height="2" fill="{lo}"/>'
                    f'<rect x="{x0 + 10:.1f}" y="{y0}" width="2" height="12" fill="{lo}"/>')
    body.append(f'<rect y="292" width="{W}" height="{H - 292}" fill="url(#brick)"/><rect y="292" width="{W}" height="3" fill="#c9774f"/>')

    feet = [(x, y - 6) for x, y in (pos(*p) for p in ROUTE)]
    pairs = []
    for i, p in enumerate(feet):
        pairs += [(p, arrive[i]), (p, arrive[i] + t_per * 0.35)]
        if i + 1 < NW:
            q = feet[i + 1]
            pairs.append((((p[0] + q[0]) / 2, min(p[1], q[1]) - 16), arrive[i] + t_per * 0.7))
    sprite = "".join(f'<rect x="{c * 2 - 8}" y="{r * 2 - 20}" width="2" height="2" fill="{SPRITE_C[ch]}"/>'
                     for r, row in enumerate(SPRITE) for c, ch in enumerate(row) if ch != ".")
    body.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.01;0.03;0.945;0.955;1" dur="{cycle}s" repeatCount="indefinite"/>'
                f'{motion(pairs, cycle)}<g transform="scale(1.7)">{sprite}</g></g>')
    for i, (x, y) in enumerate(feet):
        if WEEK_TOTALS[i] == 0:
            continue
        a = (arrive[i] + 0.05) / cycle
        b = a + 0.9 / cycle
        body.append(f'<text x="{x:.1f}" y="{y - 30:.1f}" text-anchor="middle" style="font: 800 10px {MONO}; fill: #ffe066" opacity="0">+{WEEK_TOTALS[i]}'
                    f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{f(a)};{f(a + 0.004)};{f(b)};1" dur="{cycle}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{y - 30:.1f};{y - 30:.1f};{y - 46:.1f};{y - 46:.1f}" keyTimes="0;{f(a)};{f(b)};1" dur="{cycle}s" repeatCount="indefinite"/></text>')
    body.append(f'<text x="24" y="36" style="font: 800 18px {MONO}; fill: #ffffff">ANTHONY HUANG</text>')
    body.append(f'<text x="24" y="56" style="font: 12.5px {MONO}; fill: #cfc3ec">{ROLE}</text>')
    body.append(f'<text x="{W - 110}" y="36" text-anchor="end" style="font: 800 14px {MONO}; fill: #cfc3ec">P1 SCORE</text>')
    body += counter(W - 24, 36, arrive, cycle, f"font: 800 15px {MONO}; fill: #ffe066")
    body.append(f'<text x="{W - 24}" y="56" text-anchor="end" style="font: 12.5px {MONO}; fill: #cfc3ec">{CONTRIB_LINE}</text>')
    body.append(banner("STAGE CLEAR", "Player 2? Let's talk.", ce + 0.4, cycle, 'fill="#191638" stroke="#ffe066" stroke-width="3"', "#ffe066", "#cfc3ec"))
    body.append(f'<text x="24" y="318" style="font: 700 11.5px {MONO}; fill: #ffe9dc">{"   ".join(STACK)}</text>')
    body.append(f'<text x="{W - 24}" y="318" text-anchor="end" style="font: 700 11.5px {MONO}; fill: #ffe9dc">Off screen: bouldering</text>')
    body.append("</g>")
    body.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#30363d"/>')
    return svg(H, "Contribution graph as a pixel-art platformer level with a character hopping across it", body)


# ------------------------------------------------------------------ 5: guidebook topo

def topo():
    H, gx0, px, gy0, py = 400, 46, 14.5, 104, 21
    cycle, cs, ce = 20.0, 0.8, 12.0
    pos = lambda w, d: (gx0 + w * px, gy0 + d * py)
    ink, red, paper = "#2a2622", "#c8402f", "#f4efe3"
    rnd = random.Random(21)
    outline = []
    for x in range(24, 818, 26):
        outline.append((x, 78 + rnd.uniform(-5, 5) - 6 * math.sin(x / 140)))
    for y in range(90, 262, 26):
        outline.append((818 + rnd.uniform(-4, 4), y))
    for x in range(818, 23, -26):
        outline.append((x, 262 + rnd.uniform(-4, 6)))
    for y in range(250, 79, -26):
        outline.append((22 + rnd.uniform(-4, 4), y))
    rock = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in outline) + "Z"
    body = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{paper}" stroke="#d6ccb6"/>',
            f'<path d="{rock}" fill="#ebe2cd" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/>']
    for _ in range(9):
        x, y = rnd.uniform(60, 780), rnd.uniform(90, 230)
        body.append(f'<path d="M{x:.0f} {y:.0f} q{rnd.uniform(-8, 8):.0f} 12 {rnd.uniform(-4, 4):.0f} {rnd.uniform(20, 36):.0f}" fill="none" stroke="{ink}" stroke-width="0.8" opacity="0.35"/>')
    for k in range(14):
        x = 640 + k * 12
        body.append(f'<line x1="{x}" y1="258" x2="{x + 14}" y2="240" stroke="{ink}" stroke-width="0.7" opacity="0.3"/>')
    for (w, d), (_, lvl) in sorted(CELLS.items()):
        if lvl == 0:
            continue
        x, y = pos(w, d)
        extra = f' stroke="{ink}" stroke-width="1"'
        body.append(hold(x, y, lvl, rnd, "#f8f4ea" if lvl < 4 else "#d9ccb0", extra))
    body += [f'<text x="{gx0 + w * px - 4:.1f}" y="282" style="font: italic 11px {SERIF}; fill: #6b6256">{m}</text>' for w, m in MONTHS]

    pts = [pos(*p) for p in ROUTE]
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a, e = cs / cycle, ce / cycle
    body.append(f'<defs><mask id="draw" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                f'<polyline points="{line}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" stroke-dasharray="{length:.0f}" stroke-dashoffset="{length:.0f}">'
                f'<animate attributeName="stroke-dashoffset" values="{length:.0f};{length:.0f};0;0;{length:.0f};{length:.0f}" keyTimes="0;{f(a)};{f(e)};0.955;0.956;1" '
                f'dur="{cycle}s" repeatCount="indefinite"/></polyline></mask></defs>')
    body.append(f'<polyline points="{line}" fill="none" stroke="{red}" stroke-width="2.2" stroke-dasharray="6 4" stroke-linejoin="round" mask="url(#draw)"/>')
    sx, sy = pts[0]
    body.append(f'<circle cx="{sx - 14:.1f}" cy="{sy + 16:.1f}" r="9" fill="{paper}" stroke="{red}" stroke-width="1.6"/>'
                f'<text x="{sx - 14:.1f}" y="{sy + 20:.1f}" text-anchor="middle" style="font: 700 12px {SERIF}; fill: {red}">1</text>')
    ex, ey = pts[-1]
    body.append(f'<g opacity="0">{appear(ce, cycle, 0.955)}<line x1="{ex - 6:.1f}" y1="{ey - 12:.1f}" x2="{ex + 6:.1f}" y2="{ey - 12:.1f}" stroke="{red}" stroke-width="2.2"/>'
                f'<line x1="{ex:.1f}" y1="{ey - 12:.1f}" x2="{ex:.1f}" y2="{ey - 4:.1f}" stroke="{red}" stroke-width="2.2"/></g>')

    body.append(f'<text x="26" y="40" style="font: 700 21px {SERIF}; fill: {ink}">{NAME}</text>')
    body.append(f'<text x="26" y="60" style="font: italic 13px {SERIF}; fill: #5c5348">{ROLE}. {EDU}.</text>')
    body.append(f'<text x="{W - 26}" y="40" text-anchor="end" style="font: 700 11px {SANS}; letter-spacing: 2px; fill: #6b6256">SECTOR GITHUB</text>')
    body.append(f'<text x="{W - 26}" y="58" text-anchor="end" style="font: 11px {SANS}; letter-spacing: 1px; fill: #6b6256">Dec 2025 to Nov 2026</text>')
    y = 316
    body.append(f'<circle cx="35" cy="{y - 5}" r="9" fill="{paper}" stroke="{red}" stroke-width="1.6"/><text x="35" y="{y - 1}" text-anchor="middle" style="font: 700 12px {SERIF}; fill: {red}">1</text>')
    body.append(f'<text x="54" y="{y}" style="font: 700 15px {SERIF}; fill: {ink}">The Last Twelve Months   V8</text>')
    body.append(f'<text x="290" y="{y}" style="font: 15px {SERIF}; fill: {red}" opacity="0">★★★{appear(ce + 0.4, cycle, 0.955)}</text>')
    body.append(f'<text x="54" y="{y + 22}" style="font: 13px {SERIF}; fill: #3d3730">{NW} moves, {TOTAL:,} contributions. Steady crimps through summer, steeper every month,</text>')
    body.append(f'<text x="54" y="{y + 40}" style="font: 13px {SERIF}; fill: #3d3730">crux in October and November. Gear: {", ".join(STACK)}.</text>')
    body.append(f'<text x="54" y="{y + 62}" style="font: italic 12.5px {SERIF}; fill: #6b6256">FA A. Huang, 2026. Rest day activity: gaming.</text>')
    return svg(H, "Contribution graph drawn as a climbing guidebook topo with the route line drawing itself", body)


VARIANTS = {"1-gym": gym, "2-sandstone": sandstone, "3-led-board": led_board, "4-pixel": pixel, "5-topo": topo, "6-headlamp": lambda: gym(night=True)}

if __name__ == "__main__":
    out = HERE / "walls"
    out.mkdir(exist_ok=True)
    for name, build in VARIANTS.items():
        (out / f"{name}.svg").write_text(build())
    print("built", len(VARIANTS))
