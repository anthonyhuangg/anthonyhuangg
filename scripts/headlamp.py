"""Variant 6 with an articulated climber: two-bone IK limbs, pull/reach/latch/settle, bump-and-match hands, foot steps onto real holds."""

import math
import random

from walls import (CELLS, MONTHS, NAME, NW, ROLE, SANS, MONO, SCORES, CONTRIB_LINE, HOLD_R, W,
                   TOTAL, appear, blob, counter, f, hold, standing, svg, tapes)

H, GX0, PX, GY0, PY = 326, 42, 14.55, 98, 21
WALL_BOTTOM = 262
HAND_ROWS = 4
UA = FA = 11.0
TH = SH = 12.4
TORSO, SHOULDER, HIP, NECK = 19.5, 5.2, 3.4, 7.6


def pos(w, d):
    return (GX0 + w * PX, GY0 + d * PY)


def lvl(w, d):
    return CELLS.get((w, d), (0, 0))[1]


def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def lerp(a, b, s):
    return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)


def norm(v):
    n = math.hypot(*v) or 1.0
    return (v[0] / n, v[1] / n)


def ease(s):
    return s * s * (3 - 2 * s)


def route():
    holds, pw, prev = [(0, 3)], 0, 3
    cands0 = [(lvl(0, d), -abs(d - 2), d) for d in range(HAND_ROWS)]
    holds = [(0, max(cands0)[2])]
    prev = holds[0][1]
    while pw < NW - 1:
        cands = []
        for w in (pw + 1, pw + 2):
            if w >= NW:
                continue
            for d in range(HAND_ROWS):
                reach = 1 if w == pw + 2 else 2
                if abs(d - prev) <= reach and lvl(w, d) > 0:
                    cands.append((1, w - pw, lvl(w, d), -abs(d - prev), w, d))
        if not cands:
            w = min(pw + 2, NW - 1)
            cands = [(0, 0, 0, 0, w, prev)]
        *_, w, d = max(cands)
        holds.append((w, d))
        pw, prev = w, d
    return holds


FOOT_HOLDS = [pos(w, d) for (w, d), (_, l) in CELLS.items() if l > 0]


def ik(root, target, l1, l2, outward):
    d = math.dist(root, target)
    u = norm(sub(target, root))
    if d >= l1 + l2 - 0.05:
        target = add(root, u, l1 + l2 - 0.05)
        d = l1 + l2 - 0.05
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    mid = add(root, u, a)
    perp = (-u[1], u[0])
    options = [add(mid, perp, h), add(mid, perp, -h)]
    joint = max(options, key=lambda e: (e[0] - root[0]) * outward + (e[1] - root[1]) * 0.6)
    return joint, target


class Climber:
    def __init__(self, hands, feet):
        self.hands = dict(hands)
        self.feet = dict(feet)
        self.on = {"L": True, "R": True}
        self.pull = 0.0
        self.look = 0.0
        self.sway = 0.0

    def pose(self):
        weights = {k: (1.0 if self.on[k] else 0.25) for k in "LR"}
        total = sum(weights.values())
        sup = (sum(self.hands[k][0] * weights[k] for k in "LR") / total, sum(self.hands[k][1] * weights[k] for k in "LR") / total)
        planted = [self.feet[k] for k in "LR" if self.feet[k] is not None]
        drop = 20.0 + (11.0 - 20.0) * self.pull
        sm = (sup[0], sup[1] + drop)
        if planted:
            feet_mid = (sum(q[0] for q in planted) / len(planted), sum(q[1] for q in planted) / len(planted))
            sm = (sup[0] + 0.08 * (feet_mid[0] - sup[0]), sm[1])
        for _ in range(6):
            for k, side in (("L", -1), ("R", 1)):
                if self.feet[k] is None:
                    continue
                hip_k = (sm[0] + side * HIP, sm[1] + TORSO)
                dist = math.dist(hip_k, self.feet[k])
                if dist > LEG - 1.5:
                    sm = add(sm, norm(sub(self.feet[k], hip_k)), dist - (LEG - 1.5))
            for k, side in (("L", -1), ("R", 1)):
                if not self.on[k]:
                    continue
                shoulder = (sm[0] + side * SHOULDER, sm[1])
                dist = math.dist(shoulder, self.hands[k])
                if dist > UA + FA - 0.6:
                    sm = add(sm, norm(sub(self.hands[k], shoulder)), dist - (UA + FA - 0.6))
        tilt = max(-0.18, min(0.18, (feet_mid[0] - sm[0]) / 40)) if planted else 0.0
        down = norm((tilt + self.sway * 0.45, 1))
        hip = add(sm, down, TORSO)
        perp = (down[1], -down[0])
        joints = {"sm": sm, "hip": hip}
        joints["head"] = add(add(sm, down, -NECK), (self.look * 1.8, 0))
        for k, side in (("L", -1), ("R", 1)):
            shoulder = add(sm, perp, side * SHOULDER)
            joints["s" + k] = shoulder
            joints["e" + k], joints["h" + k] = ik(shoulder, self.hands[k], UA, FA, side)
            hip_k = add(hip, perp, side * HIP)
            joints["p" + k] = hip_k
            foot = self.feet[k] if self.feet[k] is not None else add(hip_k, (side * 2.5 + self.sway * 14, LEG - 2.5 - abs(self.sway) * 4))
            joints["k" + k], joints["f" + k] = ik(hip_k, foot, TH, SH, side)
        return joints


LEG = TH + SH


def ideal_foot(joints, side):
    return (joints["sm"][0] + 2 + side * 7, joints["hip"][1] + 13)


def foot_target(joints, side, also=None):
    k = "L" if side < 0 else "R"
    want = ideal_foot(joints, side)
    hips = [joints["p" + k]] + ([also["p" + k]] if also else [])
    near = [q for q in FOOT_HOLDS
            if math.dist(q, want) < 20 and all(q[1] > hp[1] - 2 and math.dist(q, hp) < LEG - 1 for hp in hips)]
    return min(near, key=lambda q: math.dist(q, want)) if near else None


def build(speed=0.25):
    holds = route()
    points = [pos(*h) for h in holds]
    start = points[0]
    c = Climber({"L": (start[0] - 3, start[1]), "R": (start[0] + 3, start[1])}, {"L": None, "R": None})
    j = c.pose()
    for k, side in (("L", -1), ("R", 1)):
        c.feet[k] = foot_target(j, side)

    frames, latches, dynos = [], [], []
    clock = [0.6]
    frames.append((clock[0], c.pose()))

    def emit(dt):
        clock[0] += dt * speed
        j = c.pose()
        for k in "LR":
            if c.feet[k] is not None and math.dist(j["p" + k], c.feet[k]) > LEG - 0.4:
                c.feet[k] = None
                j = c.pose()
        frames.append((clock[0], j))

    def tween(dur, n, apply):
        for i in range(1, n + 1):
            apply(ease(i / n))
            emit(dur / n)

    def arc(origin, target, lift):
        ctrl = add(lerp(origin, target, 0.5), (0, -lift))
        return lambda s: lerp(lerp(origin, ctrl, s), lerp(ctrl, target, s), s)

    def move_limb(group, k, target, dur, n, lift, pull_curve=None):
        path = arc(group[k], target, lift)

        def apply(s):
            group[k] = path(s)
            if pull_curve:
                c.pull = pull_curve(s)
        tween(dur, n, apply)

    def predict(hands, feet=None):
        return Climber(hands, feet if feet is not None else c.feet).pose()

    def step(k, future):
        side = -1 if k == "L" else 1
        target = foot_target(future, side, also=c.pose())
        if target is None:
            return
        if c.feet[k] is None:
            c.feet[k] = c.pose()["f" + k]
        if math.dist(target, c.feet[k]) > 3.5:
            move_limb(c.feet, k, target, 0.15, 3, 6)

    def dyno(p):
        c.look = 1.0
        tween(0.1 / speed, 3, lambda s: setattr(c, "pull", 0.6 * s))
        tween(0.05 / speed, 2, lambda s: setattr(c, "pull", 0.6 - 0.55 * s))
        launch = c.pose()
        c.on = {"L": False, "R": False}
        c.feet = {k: launch["f" + k] for k in "LR"}
        paths = {"L": arc(c.hands["L"], (p[0] - 3, p[1]), 16), "R": arc(c.hands["R"], (p[0] + 3, p[1]), 16)}
        feet_from = dict(c.feet)

        def fly(s):
            for k in "LR":
                c.hands[k] = paths[k](s)
            c.feet = {k: lerp(feet_from[k], add(c.pose()["p" + k], (0, LEG - 3)), min(1, s * 2.5)) for k in "LR"}
            c.pull = 0.1 + 0.2 * math.sin(math.pi * s)
        tween(0.2 / speed, 8, fly)
        c.feet = {"L": None, "R": None}
        c.on = {"L": True, "R": True}
        latches.append((clock[0], holds[i]))
        dynos.append(clock[0])
        tween(0.6 / speed, 14, lambda s: (setattr(c, "sway", 1.25 * (1 - s) ** 1.5 * math.cos(4 * math.pi * s)), setattr(c, "pull", 0.5 * (1 - s))))
        c.sway = 0.0
        c.look = 0.3
        step("R", c.pose())
        step("L", c.pose())

    for i in range(1, len(points)):
        p = points[i]
        final = predict({"L": (p[0] - 3, p[1]), "R": (p[0] + 3, p[1])}, {"L": None, "R": None})
        here = lerp(c.hands["L"], c.hands["R"], 0.5)
        big_up = math.dist(here, p) > 33 and p[1] < here[1]
        no_feet = foot_target(final, -1) is None and foot_target(final, 1) is None
        if no_feet or big_up or i == len(points) - 1:
            dyno(p)
            emit(0.04)
            continue
        c.look = 1.0
        step("R", predict({"L": c.hands["L"], "R": p}))
        tween(0.1, 2, lambda s: setattr(c, "pull", 0.85 * s))
        c.on["R"] = False
        move_limb(c.hands, "R", p, 0.24, 4, 6, lambda s: 0.85 - 0.25 * s)
        c.on["R"] = True
        latches.append((clock[0], holds[i]))
        tween(0.3, 5, lambda s: (setattr(c, "pull", 0.6 * (1 - s)), setattr(c, "sway", 0.45 * (1 - s) * math.sin(2.5 * math.pi * s))))
        c.sway = 0.0
        c.look = 0.3
        step("L", c.pose())
        c.on["L"] = False
        right_from = c.hands["R"]

        def match(s, origin=c.hands["L"]):
            c.hands["L"] = lerp(origin, (p[0] - 3, p[1]), s)
            c.hands["R"] = lerp(right_from, (p[0] + 3, p[1]), s)
            c.pull = 0.35 * math.sin(math.pi * s)
        tween(0.18, 3, match)
        c.on["L"] = True
        step("R", c.pose())
        step("L", c.pose())
        emit(0.04)

    climb_end = clock[0]
    cycle = round(climb_end + 5.0, 1)
    return holds, points, frames, latches, climb_end, cycle, dynos


def fmt_pt(p):
    return f"{p[0]:.1f} {p[1]:.1f}"


def render():
    holds, points, frames, latches, climb_end, cycle, dynos = build()
    times = [0.0] + [t / cycle for t, _ in frames] + [0.955, 0.956, 1.0]
    poses = [frames[0][1]] + [p for _, p in frames] + [frames[-1][1], frames[0][1], frames[0][1]]
    kt = ";".join(f(t) for t in times)
    t_drop = climb_end + 0.5
    t_lights = t_drop + 0.35
    t_tag = t_lights + 0.6

    def anim(attr, values):
        return f'<animate attributeName="{attr}" values="{";".join(values)}" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>'

    def path(keys):
        return [("M" + " L".join(fmt_pt(p[k]) for k in keys)) for p in poses]

    bg, seam, fg, dim = "#0a0b0e", "#14161a", "#e6e9ee", "#5d6672"
    greens = {1: "#2f7a4b", 2: "#2fa35a", 3: "#3cc868", 4: "#7ce495"}
    tips = {3: "#7fe09b", 4: "#b8f5c7"}
    rnd = random.Random(11)
    wall = []
    for (w, d), (_, l) in sorted(CELLS.items()):
        if l == 0:
            continue
        x, y = pos(w, d)
        wall.append(hold(x, y, l, rnd, greens[l]))
        if l >= 3:
            wall.append(f'<path d="{blob(x - 1.2, y - 1.6, HOLD_R[l] * 0.45, rnd)}" fill="{tips[l]}" opacity="0.7"/>')

    lamp = [add(p["head"], (6 + 4 * (p["hR"][0] > p["sm"][0] + 8), -6)) for p in poses]
    body = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{bg}" stroke="#30363d"/>']
    body += [f'<line x1="{sx}" y1="68" x2="{sx}" y2="{WALL_BOTTOM + 4}" stroke="{seam}" stroke-width="2"/>' for sx in range(140, W, 140)]
    body.append(f'<line x1="1" y1="68" x2="{W - 1}" y2="68" stroke="{seam}" stroke-width="2"/>')
    body.append(f'<text x="24" y="34" style="font: 700 19px {SANS}; fill: {fg}">{NAME}</text>')
    body.append(f'<text x="24" y="54" style="font: 13px {SANS}; fill: {dim}">{ROLE}</text>')
    body.append(f'<text x="{W - 100}" y="44" text-anchor="end" style="font: 700 13px {MONO}; fill: {dim}">P1 SCORE</text>')
    latch_scores = [SCORES[w] for _, (w, _) in latches]
    body += counter(W - 24, 44, [t - 0.15 for t, _ in latches], cycle, f"font: 700 18px {MONO}; fill: #ffd66b", values=latch_scores)
    body += [f'<text x="{GX0 + w * PX - 4:.1f}" y="84" style="font: 10px {MONO}; fill: {dim}" opacity="0.7">{m}</text>' for w, m in MONTHS]

    body.append('<defs><radialGradient id="beam"><stop offset="0" stop-color="#fff"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.85"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                f'<mask id="lamp" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#000"/>'
                f'<circle r="88" fill="url(#beam)">{anim("cx", [f"{p[0]:.1f}" for p in lamp])}{anim("cy", [f"{p[1]:.1f}" for p in lamp])}</circle>'
                f'<rect width="{W}" height="{H}" fill="#fff" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{f(t_lights / cycle)};{f((t_lights + 0.7) / cycle)};0.955;0.956;1" dur="{cycle}s" repeatCount="indefinite"/></rect></mask></defs>')
    body.append(f'<g opacity="0.1">{"".join(wall)}</g>')
    body.append(f'<g mask="url(#lamp)">{"".join(wall)}</g>')

    rnd = random.Random(5)
    for t, (w, d) in latches:
        if lvl(w, d) == 0:
            continue
        x, y = pos(w, d)
        a = t / cycle
        body.append(f'<path d="{blob(x + 0.5, y + 0.5, HOLD_R.get(lvl(w, d), 4.0) * 0.8, rnd)}" fill="#ffffff" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;0.4;0.4;0;0" keyTimes="0;{f(a)};{f(a + 0.002)};0.955;0.97;1" dur="{cycle}s" repeatCount="indefinite"/></path>')

    body.append(f'<rect x="20" y="{WALL_BOTTOM + 6}" width="800" height="14" rx="4" fill="#121418"/>')
    body += [f'<line x1="{mx}" y1="{WALL_BOTTOM + 6}" x2="{mx}" y2="{WALL_BOTTOM + 20}" stroke="{bg}" stroke-width="2"/>' for mx in range(120, 820, 100)]

    HX = ["%.1f" % p["head"][0] for p in poses]
    HY = ["%.1f" % p["head"][1] for p in poses]
    LX = ["%.1f" % (p["head"][0] + 2.6) for p in poses]
    LY = ["%.1f" % (p["head"][1] - 1.6) for p in poses]
    skin, accent, pants = "#e9edf2", "#ffd66b", "#8fa3c0"
    limb = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    body.append(
        f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.01;0.03;{f(t_drop / cycle)};{f(t_drop / cycle + 0.002)};1" '
        f'dur="{cycle}s" repeatCount="indefinite"/>'
        f'<path stroke="{pants}" stroke-width="3.2" {limb}>{anim("d", path(["pL", "kL", "fL"]))}</path>'
        f'<path stroke="{pants}" stroke-width="3.2" {limb}>{anim("d", path(["pR", "kR", "fR"]))}</path>'
        f'<path stroke="{accent}" stroke-width="6.6" {limb}>{anim("d", path(["sm", "hip"]))}</path>'
        f'<path stroke="{skin}" stroke-width="2.7" {limb}>{anim("d", path(["sL", "eL", "hL"]))}</path>'
        f'<path stroke="{skin}" stroke-width="2.7" {limb}>{anim("d", path(["sR", "eR", "hR"]))}</path>'
        f'<circle r="4.9" fill="{skin}">{anim("cx", HX)}{anim("cy", HY)}</circle>'
        f'<circle r="1.7" fill="#fff6c8">{anim("cx", LX)}{anim("cy", LY)}</circle>'
        "</g>"
    )
    end_pose = frames[-1][1]
    x_end = end_pose["hip"][0]
    y_from, y_to = max(end_pose["fL"][1], end_pose["fR"][1]), WALL_BOTTOM + 6
    a, b = t_drop / cycle, (t_drop + 0.32) / cycle
    body.append(
        f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{f(a)};{f(a + 0.002)};0.955;0.956;1" dur="{cycle}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{x_end:.1f} {y_from:.1f};{x_end:.1f} {y_from:.1f};{x_end:.1f} {y_to:.1f};{x_end:.1f} {y_to:.1f}" '
        f'keyTimes="0;{f(a)};{f(b)};1" calcMode="spline" keySplines="0 0 1 1;0.5 0 1 1;0 0 1 1" dur="{cycle}s" repeatCount="indefinite"/>'
        f'{standing(skin, accent, scale=1.4)}</g>'
    )
    body.append(
        f'<g opacity="0" transform="rotate(-2 420 165)">{appear(t_tag, cycle, 0.955)}'
        '<rect x="196" y="136" width="448" height="58" rx="3" fill="#ffd66b"/>'
        f'<text x="216" y="160" style="font: 800 15px {MONO}; fill: #15171a">THE LAST TWELVE MONTHS</text>'
        f'<text x="624" y="160" text-anchor="end" style="font: 800 15px {MONO}; fill: #15171a">V6</text>'
        f'<text x="216" y="182" style="font: 12px {MONO}; fill: #3a3320">{TOTAL:,} contributions    set by {NAME}</text></g>'
    )
    body += tapes(24, 308, ["#ffd66b", "#79c0ff", "#ff9ecb", "#7ee787", "#e6e9ee", "#d2a8ff"])
    body.append(f'<text x="{W - 24}" y="308" text-anchor="end" style="font: 12.5px {SANS}; fill: {dim}">Off the wall: skiing, travelling, gaming</text>')
    blanks = sum(1 for w, d in holds if lvl(w, d) == 0)
    return svg(H, "Contribution graph as a night-time climbing wall; a climber traverses it by headlamp", body), len(holds), blanks, cycle, len(frames)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    out, n, blanks, cycle, nf = render()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "climb.svg"
    path.write_text(out)
    print(f"holds={n} blanks={blanks} cycle={cycle}s frames={nf} bytes={len(out)}")
