"""Plateau Road, a single closed 9.4 km route around the Giza archaeological landscape."""

import math
from bisect import bisect_right
from itertools import pairwise

import giza_scenery
from worldkit import Painted, lin, smooth

LENGTH = 9400
PROFILE = [(0, 61), (1430, 73), (2950, 69), (4560, 42), (5900, 64), (6820, 85), (7890, 71), (9120, 59), (9400, 61)]
WAYPOINTS = [
    (-1090, 180),
    (-680, 255),
    (-315, 185),
    (-90, 365),
    (260, 420),
    (455, 645),
    (722, 690),
    (870, 450),
    (777, 235),
    (935, -30),
    (1180, -295),
    (960, -565),
    (640, -660),
    (450, -915),
    (-155, -1110),
    (-650, -1035),
    (-1110, -1110),
    (-1590, -720),
    (-1720, -315),
    (-1490, 65),
]


def spline(t):
    i = math.floor(t)
    p, q, r, s = [WAYPOINTS[(i + n) % len(WAYPOINTS)] for n in (-1, 0, 1, 2)]
    u = t - i
    return tuple(
        0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u**3)
        for a, b, c, d in zip(p, q, r, s)
    )


raw = [spline(n / 64) for n in range(len(WAYPOINTS) * 64 + 1)]
arc = [0]
for a, b in pairwise(raw):
    arc.append(arc[-1] + math.dist(a, b))
scale = LENGTH / arc[-1]


def xy(d):
    pos = (d % LENGTH) / scale
    i = min(len(raw) - 2, bisect_right(arc, pos) - 1)
    t = (pos - arc[i]) / (arc[i + 1] - arc[i])
    return tuple((a + (b - a) * t) * scale for a, b in zip(raw[i], raw[i + 1]))


# Shape the archaeological road around the monuments: a rider sees the faces before
# turning along their bases. Re-measure the new centre line so the odometer follows the bends.
def approaches():
    line = []
    for i in range(1881):
        d = i * 5
        x, y = xy(d)
        a, b = xy(d - 0.5)
        c, e = xy(d + 0.5)
        h = math.atan2(e - b, c - a)
        lateral = 0
        for station, slope, reach in ((82, -0.46, 145), (1440, -0.32, 120), (2970, 0.54, 85), (4570, -0.31, 62)):
            delta = (d - station + LENGTH / 2) % LENGTH - LENGTH / 2
            lateral += slope * delta * math.exp(-((delta / reach) ** 2))
        line.append((x - lateral * math.sin(h), y + lateral * math.cos(h)))
    cumulative = [0]
    for a, b in pairwise(line):
        cumulative.append(cumulative[-1] + math.dist(a, b))
    return line, cumulative, LENGTH / cumulative[-1]


raw, arc, scale = approaches()


def elevation(d):
    pos = d % LENGTH
    for (a, h), (b, k) in pairwise(PROFILE):
        if pos <= b:
            return h + (k - h) * (pos - a) / (b - a)
    return PROFILE[0][1]


def heading(d):
    x, y = xy(d - 0.5)
    u, v = xy(d + 0.5)
    return math.atan2(v - y, u - x)


def offset(d, left):
    x, y = xy(d)
    h = heading(d)
    return x - left * math.sin(h), y + left * math.cos(h)


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    rows = []
    for i in range(math.ceil((bc.LEAD_IN + LENGTH + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = xy(d)
        a = heading(d + 0.5) - heading(d - 0.5)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": heading(d),
                "k": math.atan2(math.sin(a), math.cos(a)),
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / LENGTH
    return rows, stages, LENGTH, mean, 0


# Each monument stays at one world position regardless of the rider's heading.
KHAFRE = (-786, 110, 215, 137, True)
KHUFU = (363, 346, 230, 139, False)
MENKAURE = (-510, -115, 103, 65, False)


# Positive offsets are left of the road in Blender. The right-hand turnout
# carries the two level wheel tracks and the full hoof sweep.
COURTS = (
    (128, 9.4, 5, 3.4),
    (1541, -8.2, 5, 3.5),
    (6828, 9.4, 5, 3.4),
    (6842, 12.7, 5, 2.9),
    (6855, 9.4, 5, 3.4),
    (6870, -8.2, 5, 3.5),
    (6883, 9.4, 5, 3.4),
    (1449, -7.15, 3, 1.85),
    (2968, 7.05, 3, 1.85),
    (4582, 8.5, 8, 3),
    (6839, 6.6, 4, 1.9),
    (6841, -15.7, 16, 11.1),
    (9143, 8.2, 4, 2.75),
)


def terrain(road, col, theme, bc):
    def height(x, y):
        _, j, dist = road.tree.find((x, y, 0))
        p = road.s[j]
        cs, sn = math.cos(p["h"]), math.sin(p["h"])
        dx, dy = x - p["x"], y - p["y"]
        along = dx * cs + dy * sn
        lane = dy * cs - dx * sn
        distance = p["d"] + along
        z = p["z"] + 0.01 * p["g"] * along
        fade = smooth(10, 95, dist)
        dune = (
            5.1 * math.sin(x / 122 + y / 71) + 3.6 * math.cos(y / 166 - x / 210) + 1.2 * math.sin(x / 31 + y / 79)
        )
        base = z - 0.25 + fade * (dune - 3.6)
        # Levelled courts beneath the people, coach and post. Keep grade through
        # the carriageway. All distances use the exported road station and lane.
        for at, centre, reach, across in COURTS:
            if abs(distance - at) <= reach + 9:
                blend = (1 - smooth(reach, reach + 8, abs(distance - at))) * (
                    1 - smooth(across, across + 3.5, abs(lane - centre))
                )
                if blend:
                    base += blend * (elevation(at) - 0.25 - base)
        return base

    sand = bc.Builder("Desert floor", "terrain")
    sand.colours = []

    def quad(points):
        for x, y, z in points:
            tone = lin(0xEABF80)
            grain = (
                0.94
                + 0.082 * math.sin(x / 45 + y / 81)
                + 0.083 * math.cos(x / 143 - y / 55)
                + 0.045 * math.sin(x / 14 + y / 17)
            )
            sand.colours.append(tuple(v * grain for v in tone[:3]) + (1,))
        sand.quad(*points)

    # The broad dunes lie under a narrow, accurately graded strip along the road.
    for x in range(-4100, 4100, 65):
        for y in range(-3600, 3600, 65):
            quad([(u, v, height(u, v) - 2.9) for u, v in ((x, y), (x + 65, y), (x + 65, y + 65), (x, y + 65))])
    start, finish = road.index(0), road.index(LENGTH)
    i = start
    while i < finish:
        d = road.s[i]["d"]
        busy = any(abs(d - at) <= reach + 20 for at, _, reach, _ in COURTS)
        end = min(i + (1 if busy else 2), finish)
        # Keep identical cross sections on both sides of each grid join.
        # Only the step along the road changes near the busier stops.
        lanes = [-45, -30, -26, -17, -10, -6, -4.2, 4.2, 6, 8, 11, 15, 21, 30, 45]
        for a, b in pairwise(lanes):
            if a == -4.2:
                continue
            pts = []
            for ix, lane in ((i, b), (i, a), (end, a), (end, b)):
                x, y, _ = road.at(ix, lane)
                drop = max(0, abs(lane) - 29) * 0.11
                pts.append((x, y, height(x, y) - drop))
            quad(pts)
        i = end
    road.receivers.append(sand)
    return sand.build(col), height


def pyramid(b, x, y, z, width, height, cap, rng, ruin=False):
    """Projecting courses, staggered side joints and Khafre's surviving casing."""
    rows = max(7, round(height / (1.45 if ruin else 1.16)))
    pitch = height / rows
    stone = [lin(v) for v in (0xC9AD87, 0xD0B88B, 0xDDBC93, 0xBFA57D, 0xBE9A72, 0xDAB786)]

    def corners(r, up):
        return [(x - r, y - r, up), (x + r, y - r, up), (x + r, y + r, up), (x - r, y + r, up)]

    for j in range(rows):
        r = width * 0.5 * (1 - j / rows)
        n = max(0.74, width * 0.5 * (1 - (j + 1) / rows))
        lo = z + j * pitch
        base, lip, inner = corners(r, lo), corners(r, lo + pitch), corners(n, lo + pitch)
        for k in range(4):
            end = (k + 1) % 4
            a, c = base[k], base[end]
            count = max(1, round(2 * r / (3.2 if ruin else 6.14)))
            side = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            stagger = 0.29 * (j % 2)

            def edge(s, stagger=stagger, count=count):
                return max(0, min(1, (s + stagger) / count))

            for s in range(-1, count):
                f, g = edge(s), edge(s + 1)
                if g <= f:
                    continue

                def point(q, rise, over, a=a, c=c, side=side, lo=lo):
                    return (
                        a[0] + q * (c[0] - a[0]) + side[0] * over,
                        a[1] + q * (c[1] - a[1]) + side[1] * over,
                        lo + rise,
                    )

                tint = rng.choice(stone)
                sh = tuple(v * 0.74 for v in tint[:3]) + (1,)
                b.face(
                    (point(f, 0, 0), point(g, 0, 0), point(g, pitch, 0), point(f, pitch, 0.04)),
                    (sh, sh, tint, tint),
                )
            b.face((lip[k], lip[end], inner[end], inner[k]), (lin(0xD9C298),) * 4)
    # Uneven loss of slabs beneath a thin, bright upper face. Leave pockets
    # of exposed steps rather than covering the entire pyramid in limestone.
    if cap:
        levels = 24
        for k in range(4):
            for s in range(levels):
                a = (s + 0.5) / levels
                bottom = (
                    0.72
                    + 0.028 * math.cos(a * 22 + k * 0.7)
                    + 0.015 * math.sin(a * 48)
                    + rng.uniform(-0.02, 0.017)
                )
                if s in (5, 13, 14):
                    bottom += 0.063
                for row in range(5):

                    def surface(i, j, bottom=bottom, k=k):
                        t = bottom + (0.997 - bottom) * j / 5
                        p = corners(1.42 + width * 0.5 * (1 - t), z + height * t)
                        f = i / levels
                        return tuple((1 - f) * a + f * c for a, c in zip(p[k], p[(k + 1) % 4]))

                    pts = [surface(s, row), surface(s + 1, row), surface(s + 1, row + 1), surface(s, row + 1)]
                    tint = lin(rng.choice((0xF8E8C3, 0xEBDBB6, 0xF2DEBA, 0xF9EACB)))
                    b.face(pts, (tint,) * 4)
                    if row == 0:
                        b.face(
                            (
                                pts[0],
                                pts[1],
                                (pts[1][0], pts[1][1], pts[1][2] - 0.55),
                                (pts[0][0], pts[0][1], pts[0][2] - 0.55),
                            ),
                            (lin(0x8C7153),) * 4,
                        )
        b.face(corners(1.72, z + height - 0.32), (lin(0xF7E9CD),) * 4)
    else:
        b.face(corners(0.75, z + height), (lin(0xD9C59E),) * 4)


def sphinx(b, x, y, z, yaw):
    """Original ring sections for the lion's recumbent body and the royal head in its nemes."""

    def pt(u, v, w):
        return x + u * math.cos(yaw) - v * math.sin(yaw), y + u * math.sin(yaw) + v * math.cos(yaw), z + w

    ochre, cream, brown = lin(0xCDA67B), lin(0xD9B990), lin(0xB58B63)

    def form(sections, tone):
        rings = []
        for u, v, w, rx, ry in sections:
            rings.append(
                [
                    pt(u + rx * math.cos(i * math.tau / 24), v + ry * math.sin(i * math.tau / 24), w)
                    for i in range(24)
                ]
            )
        for j, (bottom, top) in enumerate(pairwise(rings)):
            for i in range(24):
                end = (i + 1) % 24
                f = 0.95 + 0.045 * math.cos(i * 0.9 + j * 0.8)
                col = tuple(v * f for v in tone[:3]) + (1,)
                b.face((bottom[i], bottom[end], top[end], top[i]), (col,) * 4)
        b.face(rings[-1], (tone,) * 24)

    form(
        [
            (-6, 0, -1, 22, 8),
            (-6, 0, 2, 24, 8.5),
            (-7, 0, 4.7, 24, 8.4),
            (-9, 0, 6.5, 21, 7),
            (-12, 0, 8.4, 14, 6.6),
            (-12, 0, 9.2, 9, 4.3),
        ],
        ochre,
    )
    for side in (-1, 1):
        v = side * 5.2
        form(
            [(14, v, -0.6, 17, 2.55), (14, v, 1.35, 17, 2.45), (13, v, 2.60, 14, 2.1), (10, v, 3.2, 7, 1.9)], cream
        )
        for toe in (-1, 0, 1):
            form(
                [
                    (29, v + toe * 1.02, 0, 2.8, 0.58),
                    (29, v + toe * 1.02, 0.85, 2.8, 0.58),
                    (29, v + toe * 1.02, 1.48, 2.1, 0.47),
                ],
                ochre,
            )
    form(
        [
            (10, 0, 1, 7.8, 6.7),
            (10.4, 0, 5.5, 7.8, 6.7),
            (10.2, 0, 9.4, 6.6, 6.0),
            (10.8, 0, 12.7, 4.8, 4.4),
            (12.4, 0, 14.1, 3.2, 3.25),
        ],
        ochre,
    )
    # Fabric flares into the shoulders, with two separate striped lappets framing the cheeks.
    for side in (-1, 1):
        for i in range(15):
            a = i / 15
            c = (i + 1) / 15

            def ring(t, side=side):
                wide = 3.42 + 2.52 * math.sin(t * 1.65)
                front = 12.82 + 2.4 * t
                return [
                    pt(front, side * 1.95, 18.5 - 7.35 * t),
                    pt(front + 0.19, side * wide, 18.5 - 7.35 * t),
                    pt(8.65 - 0.35 * t, side * (wide + 0.15), 18.5 - 7.35 * t),
                    pt(8.59, side * 2.23, 18.5 - 7.35 * t),
                ]

            top, low = ring(a), ring(c)
            for n in range(4):
                j = (n + 1) % 4
                face = (top[n], low[n], low[j], top[j])
                b.face(face if side > 0 else face[::-1], ((ochre if i % 3 else brown),) * 4)
    form(
        [
            (12.1, 0, 13.0, 2.7, 2.5),
            (12.85, 0, 13.55, 3.35, 2.65),
            (12.85, 0, 15.1, 3.55, 3.2),
            (12.4, 0, 16.5, 3.9, 3.65),
            (11.8, 0, 18.5, 4.3, 4.0),
            (11.4, 0, 20.1, 3.9, 3.7),
            (11.0, 0, 20.75, 3.55, 3.2),
        ],
        ochre,
    )
    for side in (-1, 1):
        form([(15.62, 1.55 * side, 16.52, 0.49, 1.00), (15.64, 1.55 * side, 16.84, 0.48, 0.94)], brown)
        form([(15.57, 1.55 * side, 16.85, 0.58, 1.11), (15.52, 1.55 * side, 17.20, 0.42, 1.05)], cream)
    form([(15.9, 0, 15.52, 0.42, 0.62), (16.12, 0, 16.02, 0.45, 0.61), (15.75, 0, 17.22, 0.4, 0.47)], ochre)
    form([(15.82, 0, 14.27, 0.38, 1.13), (15.93, 0, 14.62, 0.4, 1.13)], brown)


def road_surface(road, st, length, col, bc):
    tar = bc.Builder("Plateau asphalt", "asphalt")
    kerb = bc.Builder("Plateau kerbstones", "terrain")
    drift = bc.Builder("Wind blown sand", "terrain")
    mark = bc.Builder("RoadPaint", "paint")
    kerb.colours = []
    drift.colours = []
    tar.colours = []
    mark.colours = []
    pave, dust = lin(0x595659), lin(0xBD966D)
    for i in range(road.index(0), road.index(LENGTH)):
        d = road.s[i]["d"]

        def band(batch, left, right, h0, h1, colour=None, i=i):
            pts = [
                road.at(i, left, h0),
                road.at(i, right, h1),
                road.at(i + 1, right, h1),
                road.at(i + 1, left, h0),
            ]
            batch.quad(*pts)
            if colour:
                batch.colours.extend([lin(colour)] * 4)

        # Broken-down shoulders encroach over the older darker surface. The
        # asphalt bands share edges. A few repaired seams cross the windrows.
        lanes = [4.2, 3.55, 2.83, 1.91, 1.22, 0.42, -0.42, -1.22, -1.91, -2.83, -3.55, -4.2]
        for a, b in pairwise(lanes):
            band(tar, a, b, 0.024, 0.024)
            for s, lane in ((d, a), (d, b), (d + 4, b), (d + 4, a)):
                r = abs(lane)
                grit = smooth(2.35, 4.2, r) * (0.48 + 0.26 * math.cos(s / 13 + lane) + 0.17 * math.sin(s / 4.6))
                wash = (
                    1
                    - 0.15 * math.exp(-((r - 1.91) ** 2) / 0.83)
                    + 0.048 * math.sin(s / 25.71)
                    + 0.026 * math.sin(lane * 3.5 + s / 31)
                )
                mix = tuple(
                    ((1 - grit) * pigment + grit * tint) * wash for pigment, tint in zip(pave[:3], dust[:3])
                )
                tar.colours.append((*mix, 1))
        if i % 4 == 1:
            band(mark, 0.066, -0.066, 0.036, 0.036, 0xCEBC9D)
        if i % 27 == 1:
            seam = [road.at(i, lane, 0.029) for lane in [4.16, 0, -4.16]]
            for side in (0, 1):
                a, c = seam[side : side + 2]
                ang = road.s[i]["h"]
                dx, dy = math.cos(ang), math.sin(ang)

                def shifted(p, amount, dx=dx, dy=dy):
                    return p[0] + amount * dx, p[1] + amount * dy, p[2]

                drift.quad(
                    shifted(a, 0.21 * side),
                    shifted(c, 0.21 * (side + 1)),
                    shifted(c, 0.21 * (side + 1) + 0.043),
                    shifted(a, 0.21 * side + 0.036),
                )
                drift.colours.extend([lin(0x403A36)] * 4)
        for side in (-1, 1):
            left, right = sorted((side * 4.20, side * 4.52), reverse=True)
            band(kerb, left, right, 0.17, 0.17, 0xCFB994 if i % 3 else 0xBFAD8D)
            a, c = road.at(i, side * 4.20, 0.028), road.at(i + 1, side * 4.20, 0.028)
            pts = [a, c, (*c[:2], c[2] + 0.14), (*a[:2], a[2] + 0.14)]
            kerb.quad(*(pts if side > 0 else pts[::-1]))
            kerb.colours.extend([lin(0xA59072)] * 4)

            def reach(s, side=side):
                return side * (4.2 - 0.072 - 0.94 * max(0, math.sin(s / 7.7 + side) * math.sin(s / 42)) ** 2)

            if side > 0:
                pts = [
                    road.at(i, 4.2, 0.044),
                    road.at(i, reach(d), 0.036),
                    road.at(i + 1, reach(d + 4), 0.036),
                    road.at(i + 1, 4.2, 0.044),
                ]
            else:
                pts = [
                    road.at(i, reach(d), 0.036),
                    road.at(i, -4.2, 0.044),
                    road.at(i + 1, -4.2, 0.044),
                    road.at(i + 1, reach(d + 4), 0.036),
                ]
            drift.quad(*pts)
            drift.colours.extend([lin(0xC7A072)] * 4)
    # The map builder assembles these parts only after adding the monuments.
    road.receivers = [tar, kerb, drift, mark]
    for b in road.receivers:
        b.build(col)


def scenery(k):
    b = Painted(k)
    far = Painted(k, "peaks")
    rng = k.rng
    for name, (x, y, w, h, cap) in zip(("Khafre", "Khufu", "Menkaure"), (KHAFRE, KHUFU, MENKAURE)):
        part = Painted(k, "giza-" + name.lower())
        part.b.name = name
        floor = k.height_at(x, y) - 8
        pyramid(part, x, y, floor, w, h + 8, cap, rng)
        giza_scenery.monument(part, name, x, y, floor, w, h + 8)
    # Place the three queens' pyramids on adjacent cut terraces. A single
    # line down the valley hides the two lower ruins from the rider.
    pyramid(b, 914, 227, k.height_at(914, 227) - 5, 43, 25, False, rng, True)
    for x, y, height in ((864, 236, 19.3), (815, 239, 16.7)):
        for level in range(4):
            width = 47.82 - level * 1.244
            z = 43 if not level else 56.1 + (level - 1) * 2.12
            h = 13.23 if not level else 2.19
            b.box((x, y, z), (width, width, h), 0, lin(giza_scenery.STONE[level]))
            for i in range(7):
                offset_x = (i - 3) * width / 7
                b.box(
                    (x + offset_x, y + width / 2, z),
                    (width / 7 - 0.089, 1.072, h - 0.056),
                    0,
                    lin(giza_scenery.STONE[(level + i) % 5]),
                )
        pyramid(b, x, y, 62.23, 42.5, height, False, rng, True)
    # The face looks obliquely towards the approach. The low temple remains below the head.
    d = 4649
    x, y = offset(d, -23)
    z = k.height_at(x, y) + 0.38
    sculpture = Painted(k, "giza-sphinx")
    sculpture.b.name = "Sphinx"
    sphinx(sculpture, x, y, z, heading(d) + math.pi * 1.03)
    # Curve the original carved portrait round the head in the monument’s own axes.
    # Its brow and lips stand proud of the stone. The lappets recede toward the back.
    portrait = Painted(k, "giza-relief")
    portrait.b.name = "Relief"
    portrait.b.uvs = []
    yaw = heading(d) + math.pi * 1.03

    def carved(u, v):
        across = (u - 0.5) * 12.4
        side = abs(2 * u - 1)
        depth = 16.63 - 5.7 * side**2
        depth += 0.51 * math.exp(-(((v - 0.40) / 0.11) ** 2) - (across / 0.9) ** 2)
        depth -= 0.9 * max(0, (0.16 - v) / 0.16)
        depth -= 1.60 * max(0, (v - 0.66) / 0.34)
        return (
            x + depth * math.cos(yaw) - across * math.sin(yaw),
            y + depth * math.sin(yaw) + across * math.cos(yaw),
            z + 20.93 - v * 9.75,
        )

    for row in range(16):
        for col in range(24):
            points = [
                (col / 24, row / 16),
                (col / 24, (row + 1) / 16),
                ((col + 1) / 24, (row + 1) / 16),
                ((col + 1) / 24, row / 16),
            ]
            portrait.face([carved(u, v) for u, v in points], (lin(0xFFFFFF),) * 4)
            portrait.b.uvs.extend(points)
    giza_scenery.enclosure(k, b, x, y, z, yaw)
    giza_scenery.build(k, b, far)
    for d in range(22, 9370, 7):
        if any(
            abs(d - at) < radius
            for at, radius in ((113, 85), (1469, 132), (3000, 213), (4620, 119), (6842, 95), (9240, 213))
        ):
            continue
        left = rng.choice((-1, 1)) * rng.uniform(5.7, 19)
        x, y = offset(d, left)
        w = rng.uniform(0.15, 0.71)
        b.tube(
            (x, y, k.height_at(x, y) - 0.11),
            w,
            w * 0.64,
            w * rng.uniform(0.54, 0.92),
            lin(0x927559),
            lin(0xDBB995),
            5,
            lin(0xE2BF89),
        )
    for n in range(32):
        cx = -2450 - rng.uniform(0, 1100)
        cy = -3000 + n * 200
        length = rng.uniform(220, 570)
        height = rng.uniform(28, 88)
        crest = []
        for j in range(24):
            t = j / 23
            crown = height * (math.sin(t * math.pi) ** 0.8) * (1 + 0.1 * math.sin(t * 13 + n))
            crest.append((cx + length * (t - 0.5), cy + 28 * math.sin(t * 4 + n), 45 + crown))
        for a, c in pairwise(crest):
            for side, reach, tint in ((-1, 160, 0xC1A481), (1, 65, 0xDBBF90)):
                pts = (a, c, (c[0], c[1] + side * reach, 38), (a[0], a[1] + side * reach, 38))
                far.face(pts if side > 0 else pts[::-1], (lin(tint),) * 4)
    # Apartment roofs approach from the northern city edge, beyond the archaeological site.
    for i in range(104):
        x = -815 + (i % 41) * 22 + rng.uniform(-5, 5)
        y = 624 + 145 * (i // 41) + rng.uniform(-20, 20)
        if k.road.tree.find((x, y, 0))[2] < 85:
            continue
        w = rng.uniform(10, 23)
        h = rng.uniform(12, 26)
        z = 62
        tone = lin(rng.choice((0xBDA591, 0xBCA694, 0xB8A297, 0xC1A992)))
        far.box((x, y, z), (w, 13, h), 0, tone)
        for floor in range(2, int(h), 4):
            far.box((x, y - 6.6, z + floor), (w + 0.2, 0.65, 0.37), 0, lin(0xAA9485))
            for j in (-0.3, 0, 0.3):
                far.box((x + j * w, y - 6.57, z + floor + 0.44), (1.8, 0.2, 1.8), 0, lin(0x988B81))
        far.tube((x + 2, y, z + h), 1.2, 1.18, 1.8, tone, tone, 9, tone)
    for x, y in ((-422, 647), (-85, 821), (352, 1060)):
        z = 65
        tone = lin(0xAD9886)
        far.tube((x, y, z), 2.5, 1.85, 37, tone, tone, 12)
        for h, w in ((26, 3.4), (38, 2.65)):
            far.tube((x, y, z + h), w, w, 0.85, tone, lin(0xC7AD92), 12, tone)
        far.tube((x, y, z + 37.5), 1.52, 0.86, 8, tone, tone, 12)
        far.tube((x, y, z + 45.5), 1.1, 0.07, 5, lin(0x9D8C7F), tone, 12)
    # Cairo lies to the east throughout the ride. Bake distant blocks by district and a few slender minarets.
    for n in range(370):
        x = rng.uniform(2250, 3100)
        y = rng.uniform(-3600, 3700)
        h = rng.uniform(12, 42)
        base = 44
        tone = lin(rng.choice((0xA79C93, 0xAF9C90, 0xA99B92, 0xB5A799)))
        far.box((x, y, base), (rng.uniform(12, 44), rng.uniform(14, 46), h), 0.12, tone)
        if n % 17 == 0:
            far.tube((x, y, base + h), 2.3, 1.7, 21, tone, tone, 10)
            far.tube((x, y, base + h + 20), 3.5, 3.5, 1.5, tone, tone, 10, tone)
            far.tube((x, y, base + h + 21.5), 1.65, 0.4, 14, tone, tone, 10, tone)
    giza_scenery.sun_shadows(k.B.values(), k.road.receivers, THEME["sun_azimuth"], THEME["sun_altitude"])
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "road_builder": road_surface,
    "land_builder": terrain,
    "terrain": {"sea": False},
    "land": {"mid": 0xD4B888},
    "sky": [0xFFE6B8, 0xF4BA89, 0xB9ACB4, 0x879FBC, 0x5082B0],
    "haze": 0xE1BB96,
    "light": [0xFFE0AD, 3.45],
    "fill": [0xD3DCEA, 0xC09879],
    "sun_azimuth": 0.63,
    "sun_altitude": 0.147,
    "sun_radius": 27,
    "palette": {"sun": 0xFFF0C6, "asphalt": 0x514E4C, "paint": 0xCEBC9D},
}
