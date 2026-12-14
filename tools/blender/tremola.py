"""The Tremola's cobbled terraces between Airolo and the Gotthard hospice."""

import math
from math import cos, sin, pi, tau
from random import Random
from bisect import bisect_left
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin

PROFILE = [
    [0, 1451.5125],
    [1350.0, 1514.0175],
    [2725.0, 1628.005],
    [4075.0, 1690.51],
    [5450.0, 1804.4975],
    [6800.0, 1867.0025],
    [8175.0, 1980.99],
    [10875.0, 2106.0],
]


def elevation(d):
    for (a, z), (b, y) in zip(PROFILE, PROFILE[1:]):
        if d <= b:
            return z + (y - z) * max(0, (d - a) / (b - a))
    return PROFILE[-1][1]


def heading(d):
    rack = max(0, min(1, (d - 400) / 490, (10000 - d) / 540))
    return 0.14 * math.sin(d / 180) + rack * 1.43 * math.tanh(3.9 * math.sin((d - 440) * math.pi / 386))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        rows.append(
            dict(
                d=d,
                x=x,
                y=y,
                z=elevation(d),
                h=h,
                k=heading(d + 0.5) - heading(d - 0.5),
                g=100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            )
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP / 2))
        y += bc.STEP * math.sin(heading(d + bc.STEP / 2))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    m = bc.Builder("FanSetts", "terrain")
    m.colours = []
    m.uvs = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        end = r.s[i + 1]["d"]
        for a, b, ha, hb in ((-3.45, 0, 0.045, 0.089), (0, 3.45, 0.089, 0.045)):
            picture(
                m,
                [r.at(i, a, ha), r.at(i + 1, a, ha), r.at(i + 1, b, hb), r.at(i, b, hb)],
                ((a / 3.8, d / 3.8), (a / 3.8, end / 3.8), (b / 3.8, end / 3.8), (b / 3.8, d / 3.8)),
            )
    m.build(col)


def clamp(t):
    return max(0, min(1, t))


def ramp(a, b, t):
    w = clamp((t - a) / (b - a))
    return w * w * (3 - 2 * w)


def shade(c, t):
    return tuple(x * t for x in c[:3]) + (1,)


def local(road, d):
    x0, y0, z = road.pos(d)
    c, s = cos(heading(d)), sin(heading(d))
    return lambda x, y: ((x - x0) * c + (y - y0) * s, (y - y0) * c - (x - x0) * s, z)


def creek(u):
    return 14.5 + 1.45 * sin(0.155 * u)


def lake_edge(u):
    return 5 + 1.2 * cos(0.29 * u) + 2.1 * sin(0.125 * u)


def land(r, col, theme, bc):
    grass = bc.Builder("AlpineGraniteTurf", "terrain")
    grass.colours = []
    grass.uvs = []
    xs = [p["x"] for p in r.s]
    ys = [p["y"] for p in r.s]
    stream, overlook, pass_top = (local(r, d) for d in (4612, 6552, 10692))

    def height(x, y):
        # Work in map coordinates. The lower and upper traverses can face
        # opposite ways on the same slope. Protect the bench around both.
        j = max(1, min(len(xs) - 1, bisect_left(xs, x)))
        a, b = r.s[j - 1 : j + 1]
        base = a["z"] + (b["z"] - a["z"]) * clamp((x - a["x"]) / max(0.01, b["x"] - a["x"]))
        _, idx, dist = r.tree.find((x, y, 0))
        q = r.s[idx]
        along = (y - q["y"]) * cos(q["h"]) - (x - q["x"]) * sin(q["h"])
        fall = along * (1 if sin(q["h"]) >= 0 else -1)
        rug = (
            sin(x / 63) * cos(y / 53)
            + 0.39 * sin(x / 17 + y / 23)
            + 0.22 * cos(y / 8 - x / 11)
            + 0.13 * cos(x / 4 + y / 8)
        )
        knoll = min(dist, 125) * (0.083 + 0.115 * rug)
        if q["d"] < 400 or q["d"] > 10000:
            base = q["z"]
        bench = q["z"] - 0.82 - ramp(4, 14, fall) * 5 + ramp(-7, -26, fall) * (4 + 2 * rug)
        z = bench + (base + knoll - bench) * ramp(10, 60, dist)
        # An open cirque for the high turns. Keep the distant scree under
        # the route around which the upper terraces are built.
        if 800 < x < 1620 and y > 255:
            w = ramp(246, 292, y) * ramp(800, 1030, x) * ramp(1620, 1380, x)
            z += (1577 + 0.355 * (y - 292) + 0.006 * (x - 1210) + 2.6 * rug - z) * w
            # The gallery slots sit just outside the steep scree.
            z += ramp(394, 457, y) * ramp(1150, 1270, x) * ramp(1570, 1430, x) * (11 + 4 * rug)
        if 1700 < x < 1920:
            u, v, datum = stream(x, y)
            cut = ramp(-44, -22, u) * ramp(89, 66, u) * ramp(17, 6, abs(v - creek(u)))
            z = min(z, z + cut * (datum - 8 + 0.115 * u - z))
        if 2060 < x < 2390:
            u, v, datum = overlook(x, y)
            w = ramp(3, 43, u) * ramp(260, 200, u) * ramp(-225, -160, v) * ramp(12, -21, v)
            z += (datum - 50 - 0.061 * u + 2.3 * rug - z) * w
        if x > 4100:
            u, v, datum = pass_top(x, y)
            inlet = ramp(-39, -16, u) * ramp(144, 115, u) * ramp(0, 7, v - lake_edge(u)) * ramp(92, 76, v)
            z += (datum - 4 - z) * inlet
            apron = ramp(-5, 10, u) * ramp(107, 85, u) * ramp(-60, -48, v) * ramp(0, -6, v)
            z += (datum + 0.45 - z) * apron
        return min(z, q["z"] - 0.58) if dist < 9 else z

    # Denser samples around the river bed and shoreline only.
    last = None
    x = int(min(xs)) - 156
    while x < max(xs) + 186:
        row = [(x, y, height(x, y)) for y in range(int(min(ys)) - 255, int(max(ys)) + 284, 6)]
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                pts = (a, e, c, b)
                picture(grass, pts, [(xx * 0.125, yy * 0.125) for xx, yy, zz in pts])
        last = row
        x += 3 if 1740 < x < 1830 or 4220 < x < 4385 else 7
    return grass.build(col), height


slate, schist, iron, white, stucco, ochre, rose, scarlet = map(
    lin, (0x53616A, 0x8F9187, 0x263338, 0xFFF9E9, 0xF0E3C9, 0xDEAD65, 0xE6947C, 0xE91627)
)


def face(art, pts, c):
    art.face(pts, (c,) * len(pts))


def rock(stone, pts, scale=2.55):
    w = math.dist(pts[0], pts[1]) / scale
    h = math.dist(pts[1], pts[2]) / scale
    picture(stone, pts, ((0, 0), (w, 0), (w, h), (0, h)))


def granite(art, p, r, h, seed):
    # Tilt split faces inward. A sloping cap avoids rows of flat cylinders.
    x, y, z = p
    low = []
    high = []
    for i in range(6):
        a = tau * i / 6 + seed
        t = r * (0.87 + 0.21 * cos(14 * a + seed))
        low.append((x + t * cos(a), y + t * sin(a), z - h * 0.32))
        high.append(
            (
                x + t * (0.48 * cos(a) + 0.21),
                y + t * 0.51 * sin(a),
                z + h * (0.69 + 0.24 * cos(a + 0.4) + 0.16 * sin(4 * a)),
            )
        )
    for i in range(6):
        c = shade(slate, 0.82 + 0.36 * sin(i + seed))
        art.face((low[i - 1], low[i], high[i], high[i - 1]), (c, c, shade(schist, 0.85), c))
    for i in range(1, 5):
        face(art, (high[0], high[i], high[i + 1]), shade(schist, 0.93 + 0.29 * cos(seed + i)))


def ridges(k):
    peaks = Painted(k, "peaks")
    # Two closed, independently profiled ridgelines. Dark spurs project
    # toward the road, revealing snow in the higher gullies behind them.
    rng = Random(1023)
    for j, (rx, ry, bottom, top) in enumerate(((5900, 4320, 0x7492B0, 0x96ADC6), (4530, 2860, 0x344D51, 0x71838B))):
        n = 367
        ribs = []
        for i in range(n):
            a = i * tau / n
            g = sin(7 * a + 4 * j) + 0.6 * cos(17 * a - 3 * j) + 0.31 * sin(47 * a + j) + 0.17 * cos(123 * a)
            s = 1 + (0.075 if j else 0.047) * cos(a * 13 + 3 * j) + rng.uniform(-0.018, 0.018)
            high = 2860 - 596 * j + g * (210 - 86 * j) + rng.uniform(-45, 45)
            high -= 430 * ramp(0.68, 0.98, cos(a))
            points = []
            for fraction, depth in ((0, 0.62), (0.43, 0.74), (0.70, 0.82), (0.91, 0.94), (1, 1)):
                scale = s * depth + (0.026 if j else 0.041) * sin(i + depth * 22)
                z = 750 + (high - 750) * fraction
                points.append((2250 + rx * scale * cos(a), ry * scale * sin(a), z))
            ribs.append(points)
        for i in range(n):
            for level, (a, b, c, d) in enumerate(zip(ribs[i - 1], ribs[i], ribs[i][1:], ribs[i - 1][1:])):
                light = 0.92 + 0.27 * cos(0.4 * i + j) + rng.uniform(-0.09, 0.13)
                if j and level <= 1:
                    tint = lin(0x506C56 if level else bottom)
                else:
                    tint = lin(top if level >= 2 else bottom)
                left = shade(tint, light)
                right = shade(tint, light * 1.13)
                if level == 3 and max(c[2], d[2]) > 2990 and rng.random() < 0.68:
                    right = lin(0xE5EAF0)
                    if rng.random() < 0.54:
                        left = lin(0xCBD9E5)
                face(peaks, (a, b, c), left)
                face(peaks, (a, c, d), right)
    # The original valley artwork appears once on the eastern horizon.
    sky = pictured(k, "LeventinaSky")
    for i in range(32):

        def horizon(q, z):
            a = (q / 32 - 0.5) * 2.48
            return 2300 + 11500 * cos(a), -11500 * sin(a), z

        picture(
            sky,
            [horizon(i, -3370), horizon(i + 1, -3370), horizon(i + 1, 6950), horizon(i, 6950)],
            ((i / 32, 0), ((i + 1) / 32, 0), ((i + 1) / 32, 1), (i / 32, 1)),
        )


def flowers(k, art):
    rng = Random(2234)
    for anchor in (140, 2340, 4610, 6550, 8460, 10690):
        for j in range(13):
            d = anchor + rng.uniform(-6, 37)
            side = -1 if j % 2 or anchor == 4610 else 1
            at, h = site(k, d, side * rng.uniform(3.94, 4.37))
            for n in range(14):
                x, y = rng.uniform(-1.3, 1.3), rng.uniform(-0.27, 0.27)
                tall = rng.uniform(0.32, 0.94)
                tint = lin(rng.choice((0x4B6434, 0x94A342, 0x657D39)))
                face(
                    art, [at(x - 0.14, y, -0.24), at(x + 0.16, y, -0.24), at(x + 0.09, y + 0.15, tall * 0.65)], tint
                )
                if n % 2:
                    continue
                beam(art, at(x, y, -0.21), at(x, y, tall), 0.017, tint)
                shade1 = lin(rng.choice((0xDD4192, 0xEC80B7, 0xAE4698, 0xF0D574)))
                art.tube(at(x, y, tall - 0.18), 0.049, 0.021, 0.21, shade1, shade(shade1, 1.38), 4)


def edges(k, art, stone):
    r = k.road
    # Follow the exact pavement samples, including the crown. The edge
    # drain joins the wall at 3.62 m with no strip of missing terrain.
    curb = lin(0xB7B4AA)
    dark = lin(0x696A63)
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        exposed = 1 if sin(p["h"]) >= 0 else -1
        turn = abs(p["k"]) > 0.017 and 800 < d < 9870
        for side in (-1, 1):
            outside = exposed == side
            parapet = outside and turn
            height = 0.57 if parapet else 0.12

            def strip(a, b, c, e):
                return (
                    r.at(i, side * a, c),
                    r.at(i + 1, side * a, c),
                    r.at(i + 1, side * b, e),
                    r.at(i, side * b, e),
                )

            face(art, strip(3.45, 3.62, 0.045, 0.01), dark)
            rock(stone, strip(3.62, 3.62, 0.01, height), 1.8)
            rock(stone, strip(3.62, 4.0, height, height), 1.54)
            rock(stone, strip(4.0, 4.18, height, -11 if outside else -2.1))
            if turn:
                for s in (0, 1, 2, 3):
                    a = d + s
                    face(
                        art,
                        [
                            r.pos(t, side * v, height + 0.012)
                            for t, v in ((a, 3.62), (a + 0.045, 3.62), (a + 0.045, 4), (a, 4))
                        ],
                        dark,
                    )
            if (outside or i % 3 == 0) and not (4590 < d < 4653 and side == 1):
                # Square, tapered blocks, with a narrower cap at the top.
                at, h = site(k, d, side * 3.8)
                high = 0.99 + 0.044 * cos(i * 17)
                for j in range(4):
                    a = j * pi / 2 + 0.785
                    b = a + pi / 2
                    tint = shade(curb, 0.77 + 0.13 * sin(a + h))

                    def corner(t, radius, z):
                        return at(radius * cos(t), radius * sin(t), z)

                    art.face(
                        (
                            corner(a, 0.236, 0.08),
                            corner(b, 0.236, 0.08),
                            corner(b, 0.181, high),
                            corner(a, 0.181, high),
                        ),
                        (dark, dark, tint, tint),
                    )
                face(
                    art,
                    [at(0.181 * cos(q * pi / 2 + 0.785), 0.181 * sin(q * pi / 2 + 0.785), high) for q in range(4)],
                    curb,
                )
            if not outside and i % 3 == 0 and d < 10200 and not (6400 < d < 6650):
                x, y, z = r.at(i, side * 8.7)
                granite(art, (x, y, z - 1.17), 2.83, 1.06 + 1.4 * (0.5 + 0.5 * cos(i * 0.27)), i)
    # Tall summer fireweed around the low stone coping.
    flowers(k, art)
    sign = pictured(k, "TremolaSigns")
    crowd = pictured(k, "GotthardVisitors")
    for j, (d, v) in enumerate(
        ((153, 4.34), (2377, 4.34), (4639, -4.33), (6573, 4.38), (8496, -4.35), (10705, -4.27))
    ):
        at, h = site(k, d, v)
        art.box(at(0, 0, -1.4), (0.11, 0.11, 3.48), h, iron)
        wide = 1.49 if j in (0, 5) else 1.01
        idx = 0 if j == 0 else 2 if j == 5 else 1
        u = idx / 3 + 0.003
        w = (idx + 1) / 3 - 0.003
        picture(
            sign,
            [at(-0.09, y, z) for y, z in ((wide, 1.04), (-wide, 1.04), (-wide, 2.17), (wide, 2.17))],
            ((u, 0), (w, 0), (w, 1), (u, 1)),
        )
    for i, d in enumerate((178, 504, 1620, 2398, 3890, 4711, 5986, 7385, 8516, 8943, 9390, 10232, 10723)):
        at, h = site(k, d, -4.72)
        u = (i % 4) * 0.25
        picture(
            crowd,
            [at(0, v, z) for v, z in ((-1.37, -0.17), (1.37, -0.17), (1.37, 1.65), (-1.37, 1.65))],
            ((u + 0.003, 0), (u + 0.247, 0), (u + 0.247, 1), (u + 0.003, 1)),
        )
    for d in range(146, 10600, 1000):
        at, h = site(k, d, -3.91)
        art.box(at(0, 0, -0.42), (0.57, 0.53, 1.31), h, curb)
        art.box(at(0, 0, 0.89), (0.58, 0.54, 0.24), h, scarlet)
        for z, w in ((0.74, 0.34), (0.61, 0.21), (0.45, 0.28)):
            art.box(at(-0.29, 0, z), (0.019, w, 0.044), h, iron)


def terraces(k, art, stone):
    # The terraces on the opposite slope connect at alternating ends.
    # Half circles around the ends give their walls a continuous outside
    # face like Il Voltone, rising three metres through each turn.
    rng = Random(2235)
    points = []
    for row in range(5):
        direction = 1 if row % 2 == 0 else -1
        for q in range(32):
            x = (q / 32 - 0.5) * 126 * direction
            y = 292 + row * 31
            points.append((1210 + x, y, 1583 + row * 11 + q / 32 * 8, 0 if direction > 0 else pi))
        if row == 4:
            break
        for q in range(14):
            a = q * pi / 14
            points.append(
                (
                    1210 + direction * (63 + 15.5 * sin(a)),
                    292 + row * 31 + 15.5 * (1 - cos(a)),
                    1591 + row * 11 + 3 * q / 14,
                    a if direction > 0 else pi - a,
                )
            )

    def p(pt, width, z):
        x, y, h, t = pt
        return x - width * sin(t), y + width * cos(t), h + z

    for a, b in zip(points, points[1:]):
        face(art, [p(a, -3.6, 0), p(b, -3.6, 0), p(b, 3.6, 0), p(a, 3.6, 0)], lin(0xC6BDAA))
        for v in (-3.6, 3.6):
            # Continue the foot under the ground. An exposed end must
            # never read as the lower edge of a floating paper wall.
            rock(stone, [p(a, v, -28), p(b, v, -28), p(b, v, 0.55), p(a, v, 0.55)], 3.74)
            beam(art, p(a, v, 0.55), p(b, v, 0.55), 0.46, lin(0xE0D8C6))
            art.tube(p(a, v, 0.5), 0.21, 0.16, 0.82, schist, white, 4)
    # A broad bank catches the outside wall. Grass ledges separate
    # the long parallel straights where they reverse above one another.
    for row in range(5):
        sign = 1 if row % 2 == 0 else -1

        def ledge(q, lower):
            x, y = 1153 + q * 3.8, 292 + row * 31 - 3.6
            h = 1587 + row * 11 + sign * (x - 1210) * 8 / 126
            if lower:
                return (x, y - 13, h - 17.4 + 1.23 * sin(x / 6))
            return (x, y + 0.05, h - 5.86 + 0.86 * sin(x / 8))

        for q in range(30):
            tint = lin(rng.choice((0x718448, 0x788F4C, 0x607644)))
            face(art, [ledge(q, 0), ledge(q, 1), ledge(q + 1, 1), ledge(q + 1, 0)], tint)
            if q % 3 == row % 3:
                x, y, z = ledge(q, 0)
                granite(art, (x, y - 1, z - 1.45), rng.uniform(1.42, 3.8), rng.uniform(2.02, 3.72), q)
    # The dark granite outcrop seen against the far end of Il Voltone.
    for j in range(19):
        x, y = rng.uniform(1102, 1139), rng.uniform(277, 307)
        granite(art, (x, y, k.height_at(x, y) - 3.7), rng.uniform(9, 20), rng.uniform(12, 31), j)
    # A long avalanche gallery crosses the hillside above the bends.
    for i in range(32):
        x, y = 1276 + i * 4.58, 424 + i * 1.38
        z = 1629.2 + 0.54 * i - 0.025 * (max(0, i - 22) ** 2)
        a = math.atan2(1.38, 4.58)
        art.box((x, y, z - 35), (4.86, 7.21, 35), a, schist)
        art.box((x, y, z), (4.86, 7, 4.78), a, iron)
        art.box((x, y - 3.63, z), (1.17, 1.19, 4.78), a, schist)
        art.box((x, y, z + 4.64), (4.86, 8.24, 0.79), a, lin(0xB2B2A8))


def torrent(k, art, stone, water):
    at, h = site(k, 4612)
    rng = Random(60202)

    # The old crossing is to the left of the active road. Channel, banks
    # and arch use this same local frame and the same stream datum.
    def flow(u, w):
        return at(u, creek(u) + w, -4.19 + 0.103 * u + 0.009 * sin(4 * u + w))

    for u in range(-30, 76, 2):
        pts = (flow(u, -6.4), flow(u, 6.4), flow(u + 2, 6.4), flow(u + 2, -6.4))
        picture(water, pts, [(x * 0.28, y * 0.28) for x, y, z in pts])
        for sign in (-1, 1):
            bank = creek(u) + sign * 13

            def top(v):
                x, y, _ = at(v, bank)
                return x, y, k.height_at(x, y) + 0.27

            face(art, (flow(u, 6.3 * sign), flow(u + 2, 6.3 * sign), top(u + 2), top(u)), lin(0x596533))
            for j in range(3):
                a = u + rng.uniform(0, 2)
                w = sign * rng.uniform(4, 8)
                granite(art, flow(a, w), rng.uniform(0.35, 1.97), rng.uniform(0.54, 1.68), a)
        for j in range(6):
            a = u + rng.uniform(0, 2)
            w = rng.uniform(-4.2, 4.2)
            r = rng.uniform(0.12, 0.61)
            granite(art, flow(a, w), r, r * rng.uniform(0.41, 1.28), w)
            for s in (-1, 1):

                def whitewater(x, y):
                    px, py, pz = flow(x, y)
                    return px, py, pz + 0.05

                face(
                    art,
                    [whitewater(a, w), whitewater(a + 1, w + s * r), whitewater(a - 0.7, w + s * r * 0.51)],
                    lin(0xE0F3F1),
                )

    span = 6.32
    rise = 4.26
    center = 14.62

    def ring(u, t, band=0):
        return at(u, center + (span + band) * cos(t), -2.88 + (rise + band) * sin(t))

    for i in range(33):
        a = i * pi / 33
        b = (i + 1) * pi / 33
        tint = shade(lin(0xD6C9AF), rng.uniform(0.77, 1.07))
        rock(stone, [ring(16, a), ring(20, a), ring(20, b), ring(16, b)], 2.65)
        for u in (16, 20):
            pts = [ring(u, a, 0.79), ring(u, b, 0.79)]
            face(art, [ring(u, a), ring(u, b), *pts[::-1]], tint)
            face(
                art,
                [
                    ring(u - 0.017, a),
                    ring(u - 0.017, a + 0.005),
                    ring(u - 0.017, a + 0.005, 0.79),
                    ring(u - 0.017, a, 0.79),
                ],
                slate,
            )
            rock(stone, pts + [(x, y, elevation(4612) + 2.74) for x, y, z in pts[::-1]])
    for s in (-1, 1):
        v = center + s * 9.4
        for u in (16, 20):
            rock(stone, [at(u, v + s * x, z) for x, z in ((-2.29, -6), (3, -6), (3, 2.74), (-2.29, 2.74))])
        art.box(at(18, v, -6), (3.99, 4.58, 8.68), h, schist)
        art.box(at(18, center + s * 6.69, -6), (4, 0.83, 3.16), h, schist)
        for i in range(12):
            w = center + s * rng.uniform(9.4, 12.7)
            granite(art, at(rng.uniform(12, 20), w, -2), rng.uniform(1, 2.6), rng.uniform(1.2, 4.3), i)
    art.box(at(18, center, 2.66), (4.37, 24.8, 0.23), h, lin(0xC2B797))
    for u in (16, 20):
        for i in range(24):
            art.box(at(u, center - 11.5 + i, 2.85), (0.48, 0.968, 0.36), h, lin(0xC9C4B2))
    # The low twin railing on the riding side should leave sight of the water.
    for d in range(4588, 4652, 4):

        def p(s, z):
            return k.road.pos(s, 3.8, z)

        beam(art, p(d, 0.12), p(d, 1.01), 0.085, iron)
        for z in (0.51, 0.99):
            beam(art, p(d, z), p(d + 4, z), 0.061, iron)
    # A cascade splits over the upper shelves before the arch.
    for i in range(40):
        u = 72 + rng.uniform(0, 11)
        v = creek(u) + rng.uniform(-16, 16)
        granite(art, at(u, v, -3), rng.uniform(6, 10), rng.uniform(8, 18), i)
    for s in (-1, 1):
        for n in range(13):

            def rapid(q, w):
                return at(
                    62 + 0.61 * q, 14 + s * (0.15 * q + 0.34 * cos(q)) + 0.22 * sin(q * 0.67) + w, 2.4 + q * 1.13
                )

            face(art, [rapid(n, -0.32), rapid(n, 0.32), rapid(n + 1, 0.28), rapid(n + 1, -0.28)], lin(0xDEEEEC))


def airolo(k, art):
    at, h = site(k, 6552)
    rng = Random(2208)

    def terrain(u, v, up=0):
        x, y, _ = at(u, v)
        return x, y, k.height_at(x, y) + up

    def spruce(u, v, t):
        p = terrain(u, v, -1)
        w = t * 0.169
        dark = lin(rng.choice((0x163C3F, 0x284E3D, 0x245242)))
        light = lin(rng.choice((0x426C52, 0x345A4C, 0x406246)))
        for i in range(2):
            art.tube((p[0], p[1], p[2] + t * (0.1 + i * 0.34)), w * (1 - 0.38 * i), 0.07, t * 0.62, dark, light, 5)

    for i in range(490):
        u, v = rng.uniform(53, 205), rng.uniform(-210, 5)
        if (80 < u < 162 and -128 < v < -21) or (u < 98 and -135 < v < -25):
            continue
        spruce(u, v, rng.uniform(5.2, 13.5))
    for i in range(50):
        u = 79 + i // 10 * 14 + rng.uniform(-1, 1)
        v = -141 + i % 10 * 12 + rng.uniform(-1, 1)
        if (85 < u < 109 and -79 < v < -56) or i in (5, 9, 13, 26, 37, 41):
            continue
        if i in (11, 25, 28, 32, 38, 42):
            spruce(u, v, 11)
            spruce(u + 2, v - 3, 7.73)
            continue
        ht = rng.uniform(5.41, 12.51)
        tint = rng.choice((stucco, white, ochre, rose))
        yaw = h + rng.uniform(-0.08, 0.08) + (pi / 2 if i % 3 == 1 else 0)
        length = rng.uniform(7.64, 9.32)
        breadth = rng.uniform(5.7, 7.3)
        art.box(terrain(u, v, -3), (length, breadth, ht + 3), yaw, tint)
        art.roof(
            terrain(u, v, ht),
            length + 0.41,
            breadth + 0.52,
            rng.uniform(1.87, 2.74),
            yaw,
            shade(slate, rng.uniform(0.69, 1.34)),
        )
        ax, ay, az = terrain(u, v, ht)
        art.box(
            (ax + 2 * cos(yaw) - sin(yaw), ay + 2 * sin(yaw) + cos(yaw), az + 0.57), (0.82, 0.87, 2.23), yaw, schist
        )
        for z in (-2.65, -5.36):
            for x in (-2.58, 0, 2.58):
                d = breadth / 2 + 0.035
                art.box(
                    (ax + x * cos(yaw) - d * sin(yaw), ay + x * sin(yaw) + d * cos(yaw), az + z),
                    (1.29, 0.1, 1.51),
                    yaw,
                    iron,
                )
            for side in (-1, 1):
                d = length / 2 + 0.045
                for v2 in (-1.45, 1.45):
                    art.box(
                        (ax + side * d * cos(yaw) - v2 * sin(yaw), ay + side * d * sin(yaw) + v2 * cos(yaw), az + z),
                        (0.11, 1.22, 1.47),
                        yaw,
                        iron,
                    )

    # Campanile of SS Nazario e Celso, with louvres and a white clock.
    def church(u, v, z):
        x, y, _ = at(96 + u, -66 + v)
        return x, y, terrain(96, -66)[2] + z

    art.box(church(7, -6, -6), (18, 9, 16), h, stucco)
    art.roof(church(7, -6, 10), 18, 9, 3.9, h, slate)
    art.box(church(0, 0, -6), (5, 5, 29.5), h, lin(0xC1B7A2))
    for z in (14, 18.8, 23.55):
        art.box(church(0, 0, z), (5.4, 5.4, 0.55), h, white)
    for x in (-0.83, 0.83):
        art.box(church(x, 0, 19.35), (1.03, 5.12, 3.42), h, iron)
        art.box(church(0, x, 19.35), (5.13, 1.03, 3.42), h, iron)
    for j in range(14):
        a = j * tau / 14
        b = (j + 1) * tau / 14
        face(
            art,
            [
                church(-2.56, 0, 16.6),
                church(-2.56, 1.69 * cos(a), 16.6 + 1.69 * sin(a)),
                church(-2.56, 1.69 * cos(b), 16.6 + 1.69 * sin(b)),
            ],
            white,
        )
    beam(art, church(-2.69, 0, 16.6), church(-2.69, 0, 17.92), 0.16, iron)
    beam(art, church(-2.69, 0, 16.6), church(-2.69, 0.89, 16.68), 0.17, iron)
    art.tube(church(0, 0, 24), 3.9, 0.05, 11.9, slate, iron, 4)

    # Shallow concrete arch over the valley floor, open between spandrels.
    cement = lin(0xD8D6C9)

    def deck(q, side, up):
        v = -165 + q * 3.97
        return at(158 + 0.0028 * (v + 89) ** 2 + side, v, -33 + 0.08 * q + up)

    for i in range(36):
        for v in (-2.7, 2.7):
            beam(art, deck(i, v, 0), deck(i + 1, v, 0), 1.72, cement)
            beam(art, deck(i, v, 1.32), deck(i + 1, v, 1.32), 0.62, white)

            def arch(t):
                return deck(t, v, -0.57 - 0.103 * (t - 16) ** 2)

            if 8 <= i < 24:
                beam(art, arch(i), arch(i + 1), 1.96, cement)
                if i % 2 == 0:
                    beam(art, arch(i), deck(i, v, 0), 0.74, cement)
            elif i % 5 == 0:
                beam(art, deck(i, v, 0), deck(i, v, -38), 2.1, schist)
        face(art, [deck(i, -3, 0.66), deck(i, 3, 0.66), deck(i + 1, 3, 0.66), deck(i + 1, -3, 0.66)], slate)
    for i in (8, 24):
        for v in (-2.7, 2.7):
            beam(art, deck(i, v, 0), deck(i, v, -40), 2.19, cement)


def flags(art, at, h, u, v, z, size):
    art.box(at(u, v, z - 1), (0.091, 0.091, 6.88), h, iron)

    def point(x, t):
        return at(u + 0.24 * sin(6 * x) + 0.11 * x, v + size * x, z + 5.83 - size * t - 0.22 * x + 0.12 * sin(x * 8))

    for i in range(14):
        a = i / 14
        b = (i + 1) / 14
        half = 3 if i in (6, 7) else 1 if 3 <= i <= 10 else 0
        for start, end, tint in ((0, 7 - half, scarlet), (7 - half, 7 + half, white), (7 + half, 14, scarlet)):
            if start != end:
                face(art, [point(a, start / 14), point(b, start / 14), point(b, end / 14), point(a, end / 14)], tint)


def summit(k, art, stone, water):
    at, h = site(k, 10692)
    rng = Random(2091)
    # Below the rock margin the shelf descends into the Lago della Piazza.
    for u in range(-31, 136, 3):

        def bank(x, w):
            return at(x, lake_edge(x) + w, -1.07)

        pts = [bank(u, 0), bank(u, 74), bank(u + 3, 74), bank(u + 3, 0)]
        picture(water, pts, [(x / 4, y / 4) for x, y, z in pts])
        face(
            art,
            [bank(u, 0), bank(u + 3, 0), at(u + 3, 4, -0.64 + 0.046 * (u + 3)), at(u, 4, -0.64 + 0.046 * u)],
            lin(0x65704A),
        )
        for q in range(3):
            granite(art, bank(u + q, rng.uniform(0.7, 2)), rng.uniform(0.46, 1.57), rng.uniform(0.71, 1.56), q + u)
        for q in range(4):
            w = rng.uniform(52, 74)
            granite(art, bank(u + rng.uniform(0, 6), w), rng.uniform(1.41, 5.8), rng.uniform(1.25, 4.1), u + q)
    # Stone apron and retaining courses outside the hotel.
    rock(stone, [at(x, y, z) for x, y, z in ((8, -7.55, -3), (82, -7.55, -3), (82, -7.55, 1.21), (8, -7.55, 1.21))])
    art.box(at(44, -23, -2.7), (71.95, 30.68, 3.93), h, lin(0xBAAE9C))
    rock(stone, [at(8, y, z) for y, z in ((-38, -1), (-7.55, -1), (-7.55, 1.23), (-38, 1.23))])
    for i in range(25):
        art.box(at(9.4 + 2.9 * i, -7.51, 1.19), (2.83, 0.53, 0.32), h, schist)
    for i in range(5):
        art.box(at(5.39 + 0.55 * i, -15, 0.16 + 0.213 * i), (0.57, 5.16, 0.22), h, schist)
    # Timber benches and a few red restaurant parasols along the apron.
    for i in range(3):
        u = 17 + i * 7
        art.box(at(u, -12, 1.26), (0.26, 0.26, 2.21), h, iron)
        art.tube(at(u, -12, 3.41), 2.49, 0.08, 0.84, scarlet, rose, 10)
        art.box(at(u, -12, 2.07), (3.53, 0.87, 0.14), h, ochre)
        for side in (-1, 1):
            art.box(at(u, -12 + 0.81 * side, 1.7), (3.53, 0.35, 0.13), h, schist)
            for x in (-1.16, 1.16):
                art.box(at(u + x, -12 + 0.81 * side, 1.23), (0.18, 0.18, 0.54), h, iron)
    for u, v, size in ((10, -6.5, 1.78), (35, -9, 2.17), (56, -9.2, 2.07)):
        flags(art, at, h, u, v, 1.23, size)

    # The pink Albergo. Crop the painted facade to the plaster and shutters
    # only. The balcony, hipped roof, eaves and chimneys stand in relief.
    hotel = pictured(k, "GotthardHospice")
    point = lambda x, y, z: at(29 + x, -24 + y, 1.23 + z)
    art.box(point(0, 0, 0), (16, 12, 11.53), h, rose)
    art.box(point(0, 0, 11.49), (16.91, 12.66, 0.5), h, iron)
    art.roof(point(0, 0, 11.94), 16.79, 12.46, 3.89, h, slate)
    for v in (-6.04, 6.04):
        pts = [point(u, v, z) for u, z in ((-8, 0), (8, 0), (8, 11.46), (-8, 11.46))]
        picture(hotel, pts, ((0.009, 0.025), (0.234, 0.025), (0.234, 0.681), (0.009, 0.681)))
    for u in (-8.04, 8.04):
        pts = [point(u, v, z) for v, z in ((6, 0), (-6, 0), (-6, 11.46), (6, 11.46))]
        picture(hotel, pts, ((0.044, 0.025), (0.201, 0.025), (0.201, 0.681), (0.044, 0.681)))
    for z in (3.2, 5.88):
        art.box(point(-8.62, 0, z), (1.24, 3.47, 0.22), h, white)
        art.box(point(-9.25, 0, z + 0.97), (0.094, 3.47, 0.09), h, iron)
        for i in range(-5, 6):
            art.box(point(-9.25, i * 0.31, z), (0.067, 0.067, 1.03), h, iron)
    for u in (-5.2, 5.25):
        art.box(point(u, -0.85, 13.3), (1.03, 0.98, 3.48), h, stucco)
        art.box(point(u, -0.85, 16.72), (1.32, 1.21, 0.21), h, slate)

    # The old Ospizio. The facade and chapel stand under one steep metal
    # roof with a bellcote at the ridge and three dormers on the lake side.
    def p(u, v, z):
        return at(52 + u, -17.55 + v, 1.23 + z)

    art.box(p(0, 0, 0), (19, 14, 8.9), h, stucco)
    for u in (-9.5, 9.5):
        face(art, [p(u, -7, 8.9), p(u, 7, 8.9), p(u, 0, 17.28)], stucco)
    roof = lin(0x636363)
    for side in (-1, 1):
        face(
            art,
            [p(-9.71, side * 7.28, 8.75), p(9.71, side * 7.28, 8.75), p(9.71, 0, 17.51), p(-9.71, 0, 17.51)],
            roof,
        )
        for i in range(-15, 16):
            beam(art, p(i * 0.63, side * 7.28, 8.77), p(i * 0.63, 0, 17.54), 0.051, lin(0x9E9E99))
    for z, count in ((0.44, 5), (3.33, 5), (6.12, 5), (9.26, 3), (12.3, 1)):
        for i in range(count):
            v = 2.63 * (i - (count - 1) / 2)
            is_door = z == 0.44 and i == 2
            if is_door:
                art.box(p(-9.54, v, 0.04), (0.13, 1.54, 2.48), h, iron)
                for j in range(12):
                    a = j * pi / 12
                    b = (j + 1) * pi / 12
                    face(
                        art,
                        [
                            p(-9.61, v, 2.51),
                            p(-9.61, v + 0.77 * cos(a), 2.51 + 0.77 * sin(a)),
                            p(-9.61, v + 0.77 * cos(b), 2.51 + 0.77 * sin(b)),
                        ],
                        iron,
                    )
                continue
            art.box(p(-9.54, v, z), (0.13, 1.12, 1.73), h, iron)
            art.box(p(-9.61, v, z), (0.07, 0.075, 1.73), h, white)
            art.box(p(-9.61, v, z + 1.07), (0.07, 1.12, 0.069), h, white)
            art.box(p(-9.63, v, z - 0.07), (0.23, 1.32, 0.11), h, schist)
    for u in range(-7, 8, 2):
        for z in (0.67, 3.41, 6.18):
            art.box(p(u, 7.02, z), (0.97, 0.13, 1.72), h, iron)
            art.box(p(u, 7.1, z), (0.064, 0.05, 1.71), h, white)
    for u in (-5.4, 0, 5.4):
        art.box(p(u, 4.97, 10.5), (2.03, 1.98, 1.71), h, schist)
        art.box(p(u, 5.99, 10.7), (1.26, 0.11, 1.28), h, iron)
        art.roof(p(u, 4.97, 12.11), 1.95, 2.1, 0.87, h + pi / 2, roof)
    art.box(p(6.76, 0, 15.9), (2.2, 2.3, 4.89), h, stucco)
    art.box(p(6.76, 0, 18.2), (1.29, 2.36, 1.89), h, iron)
    art.tube(p(6.76, 0, 20.79), 1.85, 0.046, 3.21, slate, iron, 4)
    beam(art, p(6.76, 0, 23.91), p(6.76, 0, 25.3), 0.108, iron)
    beam(art, p(6.76, -0.46, 24.78), p(6.76, 0.46, 24.78), 0.108, iron)

    # Five shaded openings at the foot of the ochre museum.
    art.box(at(76, -21, 1.23), (12, 18, 8), h, ochre)
    art.roof(at(76, -21, 9.23), 12, 18, 4.11, h, slate)
    for j in range(5):
        v = -28 + j * 3.53
        art.box(at(69.95, v, 1.23), (0.19, 2.58, 2.07), h, iron)
        for i in range(10):
            a = i * pi / 10
            b = (i + 1) * pi / 10
            face(
                art,
                [
                    at(69.87, v, 3.3),
                    at(69.87, v + 1.29 * cos(a), 3.3 + 1.29 * sin(a)),
                    at(69.87, v + 1.29 * cos(b), 3.3 + 1.29 * sin(b)),
                ],
                iron,
            )
        art.box(at(69.96, v, 6.23), (0.15, 1.13, 1.9), h, iron)


def scenery(k):
    art = Painted(k)
    stone = pictured(k, "TerraceStone")
    water = pictured(k, "TicinoWater")
    ridges(k)
    edges(k, art, stone)
    terraces(k, art, stone)
    torrent(k, art, stone, water)
    airolo(k, art)
    summit(k, art, stone, water)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 3.45,
    "terrain": {"sea": False},
    "land": {"mid": 0x939275},
    "sky": [0xC8D5DE, 0xB7D0E4, 0x96BBDD, 0x679AC7, 0x507FAF],
    "haze": 0xC2D0D9,
    "light": [0xFFF1D6, 1.5],
    "fill": [0xC8D9EB, 0x928775],
    "sun_altitude": 0.80,
    "sun_azimuth": -0.92,
}
