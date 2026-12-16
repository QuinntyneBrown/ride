"""A grass double-track across Khentii, from the ger camp to the evening herd."""

import math
from itertools import pairwise

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = [
    [0, 100],
    [2400.0, 74.4804],
    [3200.0, 70.7739],
    [4475.0, 72.5166],
    [4700.0, 76.1992],
    [4900.0, 72.8725],
    [5700.0, 66.766],
    [6975.0, 68.5087],
    [7775.0, 62.4022],
    [8200.0, 65.5331],
    [9700.0, 103.5834],
    [11300.0, 76.9703],
    [12800.0, 115.0206],
    [14400.0, 88.4075],
    [15900.0, 126.4578],
    [16700.0, 113.1512],
    [17500.0, 107.0447],
    [18350.0, 113.3065],
    [19150.0, 100.0],
]


def heading(d):
    return 0.29 * math.sin(d / 560) + 0.18 * math.sin(d / 241) + 0.056 * math.cos(d / 113)


def height(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return PROFILE[-1][1]


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": height(d),
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
        x += bc.STEP * math.cos(heading(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(heading(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    path = bc.Builder("SteppeRuts", "terrain")
    path.colours = []
    path.uvs = []
    tracks = [(0, length, 0, 1)] + [
        (start, start + span, side * width, 0.77)
        for start, span, side, width in (
            (11, 510, 1, 9),
            (3010, 620, -1, 12),
            (6020, 760, 1, 19),
            (9550, 490, -1, 11),
            (13190, 510, 1, 13),
            (18140, 790, -1, 23),
        )
    ]
    for start, end, width, scale in tracks:
        for i in range(max(0, r.index(start) - 1), min(r.index(end) + 2, len(r.s) - 1)):
            p, q = r.s[i], r.s[i + 1]

            def trail(d, start=start, end=end, width=width, scale=scale):
                if not width:
                    return 0, 2.56
                f = math.sin(math.pi * max(0, min(1, (d - start) / (end - start))))
                return f**1.25 * (width + 1.45 * math.sin(d / 37)), 2.56 * scale * (
                    0.72 + 0.28 * smooth(0, 0.47, f)
                )

            a, wa = trail(p["d"])
            b, wb = trail(q["d"])
            z = 0.018 if width else 0.032
            picture(
                path,
                (r.at(i, a - wa, z), r.at(i + 1, b - wb, z), r.at(i + 1, b + wb, z), r.at(i, a + wa, z)),
                ((0, p["d"] / 5.3), (0, q["d"] / 5.3), (1, q["d"] / 5.3), (1, p["d"] / 5.3)),
            )
    path.build(col)


def land(r, col, theme, bc):
    m = bc.Builder("SteppeTurf", "terrain")
    m.colours = []
    m.uvs = []
    last = None

    def surface(d, v):
        # A wide alluvial floor under both tracks. Offset each fold of pasture
        # along the valley so the skyline rolls past instead of following the bike.
        across = abs(v)
        toe = smooth(40, 136, across)
        shoulder = smooth(86, 330, across)
        ridge = smooth(290, 740, across)
        return (
            height(d)
            - 0.075
            + toe * (5 + 5 * math.sin(d / 124 + v / 57) + 3.4 * math.cos(v / 83 - d / 190))
            + shoulder * (22 + 16 * math.sin(d / 280 + v / 156) + 9 * math.sin(d / 100 + v / 41))
            + ridge * (27 + 24 * math.sin(d / 520 + v / 290))
        )

    for i in range(0, len(r.s), 3):
        d = r.s[i]["d"]
        line = []
        for v in (
            -790,
            -570,
            -410,
            -310,
            -240,
            -174,
            -119,
            -79,
            -40,
            0,
            40,
            79,
            119,
            174,
            240,
            310,
            410,
            570,
            790,
        ):
            x, y, _ = r.at(i, v)
            line.append((x, y, surface(d, v)))
        if last:
            for a, b, c, e in zip(last, last[1:], line[1:], line):
                pts = (a, e, c, b)
                picture(m, pts, [(x / 6, y / 6) for x, y, z in pts])
        last = line
    return m.build(col), lambda x, y: height(r.s[r.tree.find((x, y, 0))[1]]["d"]) - 0.075


rope, cream, ochre, metal, blue, navy, amber = map(
    lin, (0x624433, 0xFFF7DF, 0xEC982F, 0x353539, 0x2482CE, 0x175187, 0xE65912)
)


def panel(art, points, c):
    art.face(points, (c,) * len(points))
    art.face(points[::-1], (c,) * len(points))


def ger(k, art, felt, d, v, r):
    at, h = site(k, d, v)
    ht = r * 0.48
    last = None
    n = 32
    for j in range(n + 1):
        a = math.tau * j / n
        x = r * math.cos(a)
        y = r * math.sin(a)
        row = (at(x, y, -0.14), at(x, y, ht), at(x * 1.04, y * 1.04, ht + 0.07), at(x * 0.21, y * 0.21, r * 0.81))
        if last:
            # Repeat the plain part of the felt swatch. The door is built separately.
            u = (j - 1) % 8 * 0.043 + 0.02
            t = u + 0.043
            picture(felt, (last[0], row[0], row[1], last[1]), ((u, 0), (t, 0), (t, 1), (u, 1)))
            tone = (cream, lin(0xF9EDD4), lin(0xFFFDEC), lin(0xE5DABE))[(j // 5) % 4]
            art.face((last[2], row[2], row[3], last[3]), (tone,) * 4)
            if j % 4 == 0:
                beam(art, row[2], row[3], 0.034, rope)
        last = row
    for z, dz, tint in (
        (-0.13, 0.24, navy),
        (0.23 * ht, 0.04, rope),
        (0.59 * ht, 0.04, rope),
        (0.89 * ht, 0.04, rope),
        (ht - 0.08, 0.15, blue),
    ):
        art.tube(at(0, 0, z), r + 0.028, r + 0.028, dz, tint, tint, n)
    art.tube(at(0, 0, ht), 1.04 * r, 1.04 * r, 0.075, navy, blue, n)
    art.tube(at(0, 0, r * 0.795), r * 0.235, r * 0.23, 0.10, ochre, cream, 16, cap=rope)
    for j in range(4):
        a = j * math.pi / 4
        x, y = r * 0.22 * math.cos(a), r * 0.22 * math.sin(a)
        beam(art, at(-x, -y, r * 0.795 + 0.10), at(x, y, r * 0.795 + 0.10), 0.046, ochre)
    art.box(at(0.13 * r, 0, 0.795 * r + 0.105), (0.24 * r, 0.45 * r, 0.076), h, cream)
    art.tube(at(0.38, 0, r * 0.81), 0.09, 0.08, r * 0.33, metal, metal, 8)
    art.tube(at(0.38, 0, r * 1.14 - 0.06), 0.105, 0.105, 0.055, metal, metal, 8, cap=metal)

    yaw = math.pi + (0.49 if v > 0 else -0.49)
    cs, sn = math.cos(yaw), math.sin(yaw)

    def door(u, y, z):
        return at((r + u) * cs - y * sn, (r + u) * sn + y * cs, z)

    def wood(u, y, z, depth, width, ht, tint):
        art.box(door(u, y, z), (depth, width, ht), yaw + h, tint)

    wood(0.02, 0, -0.09, 0.23, 1.47, ht + 0.13, navy)
    wood(0.15, 0, 0.02, 0.09, 1.29, ht - 0.06, ochre)
    wood(0.35, 0, -0.14, 0.92, 1.63, 0.17, rope)
    wood(0.21, 0, 0.03, 0.11, 1.32, 0.10, amber)
    wood(0.21, 0, ht - 0.16, 0.15, 1.48, 0.14, amber)
    for side in (-1, 1):
        wood(0.21, 0.58 * side, 0.06, 0.14, 0.14, ht - 0.16, amber)
        for j in range(2):
            z = ht * (0.286 + 0.43 * j)
            y = 0.24 * side
            wood(0.20, y, z - 0.17 * ht, 0.045, 0.41, 0.34 * ht, amber)
            for sign in (-1, 1):
                tip = door(0.24, y, z + 0.14 * sign)
                for edge in (-1, 1):
                    beam(art, tip, door(0.24, y + 0.14 * edge, z), 0.035, cream)
    wood(0.24, -0.05, ht * 0.46, 0.11, 0.085, 0.14, metal)


def camp(k, art):
    # A small pitched solar panel on trestles outside the main doorway.
    at, _ = site(k, 3178, 7.7)
    silver = lin(0xB7C4C7)

    def cell(u, v):
        return at(-0.65 + u, v, 0.49 + 0.72 * u)

    panel(art, (cell(0, -0.94), cell(1, -0.94), cell(1, 0.94), cell(0, 0.94)), lin(0x1E3559))
    for j in range(5):
        beam(art, cell(j / 4, -0.94), cell(j / 4, 0.94), 0.024, silver)
    for j in range(9):
        v = -0.94 + 1.88 * j / 8
        beam(art, cell(0, v), cell(1, v), 0.024, silver)
    for side in (-1, 1):
        for u in (0.07, 0.93):
            beam(art, at(u - 0.65, side * 0.74, -0.11), cell(u, 0.74 * side), 0.041, metal)
    for x, y, shade in ((-1.5, 6.4, silver), (-1.67, 7.01, blue)):
        art.tube(at(x, y, -0.11), 0.205, 0.21, 0.65, shade, shade, 12)
        art.tube(at(x, y, 0.54), 0.21, 0.135, 0.09, shade, silver, 12)
        art.tube(at(x, y, 0.63), 0.16, 0.16, 0.07, metal, silver, 12, cap=silver)
        for s in (-1, 1):
            beam(art, at(x, y + s * 0.22, 0.49), at(x, y + s * 0.22, 0.62), 0.04, metal)
    # The horse line, a pair of forked posts and a single sagging rope.
    at, _ = site(k, 18765, -25)
    for y in (-3.5, 3.5):
        beam(art, at(0, y, -0.21), at(0.09, y, 2.72), 0.17, rope)
        beam(art, at(0.07, y, 1.97), at(-0.26, y, 2.53), 0.097, rope)
    last = None
    for j in range(15):
        y = j * 0.5 - 3.5
        z = 1.88 + 0.035 * y * y
        knot = at(-0.04, y, z)
        if last:
            beam(art, last, knot, 0.045, rope)
        last = knot
        if j in (0, 1, 4, 6, 13):
            beam(art, knot, at(0.03, y - 0.12, z - 0.53), 0.09, blue if j < 4 else ochre)


def ovoo(k, art, d, v):
    at, _ = site(k, d, v)
    rng = k.rng
    stones = [lin(c) for c in (0x8A7C6E, 0xB9B2A5, 0x82776B, 0x665A52, 0xD4CDBE, 0x747772)]

    def stone(x, y, z, radius):
        # Each slab has its own rough profile and tilted upper face.
        bases = []
        rim = []
        tint = rng.choice(stones)
        ht = radius * rng.uniform(0.88, 1.51)
        skew = rng.uniform(0.57, 1.19)
        for j in range(6):
            a = math.tau * j / 6 + rng.uniform(-0.19, 0.19)
            rr = radius * rng.uniform(0.82, 1.3)
            dx, dy = rr * math.cos(a), skew * rr * math.sin(a)
            bases.append(at(x + dx, y + dy, z - 0.09))
            rim.append(at(x + dx * 0.66, y + dy * 0.77, z + ht * (0.84 + 0.18 * math.sin(a))))
        for j in range(6):
            art.face((bases[j - 1], bases[j], rim[j], rim[j - 1]), (tint,) * 4)
            art.face((rim[j - 1], rim[j], at(x, y, z + ht)), (tint,) * 3)

    for row, count, r, z, size in (
        (0, 63, 2.34, -0.065, 0.12),
        (1, 22, 1.79, -0.09, 0.41),
        (2, 18, 1.39, 0.29, 0.38),
        (3, 14, 1.01, 0.64, 0.35),
        (4, 10, 0.65, 0.95, 0.31),
        (5, 6, 0.33, 1.24, 0.25),
    ):
        art.tube(at(0, 0, z - 0.10), r, r * 0.69, 0.40 if row else 0.12, stones[3], stones[0], 12, cap=stones[2])
        for j in range(count):
            a = math.tau * j / count + row * 0.32
            rad = r * rng.uniform(0.81, 1.06)
            stone(rad * math.cos(a), rad * math.sin(a), z, size * rng.uniform(0.89, 1.19))
    beam(art, at(0, 0, 1.21), at(0, 0, 4.21), 0.161, rope)
    for j in range(8):
        x, y = math.cos(j * math.tau / 8), math.sin(j * math.tau / 8)
        beam(art, at(0.7 * x, 0.7 * y, 0.81), at(0.11 * x, 0.11 * y, 2.96), 0.078, rope)
        beam(art, at(0.11 * x, 0.11 * y, 2.96), at(0.53 * x, 0.53 * y, 3.56 + 0.39 * math.sin(j)), 0.069, rope)
        # Blue cloth loops tied around the supports, under the moving ends.
        a = at(0.27 * x, 0.29 * y, 2.68 + math.sin(j) * 0.38)
        b = at(0.51 * x, 0.59 * y, 1.99 + math.cos(j) * 0.16)
        c = at(0.72 * x, 0.7 * y, 1.34)
        tint = (navy, blue, lin(0x7ABCEC), blue)[j % 4]
        beam(art, a, b, 0.118, tint)
        beam(art, b, c, 0.093, tint)
    for j in range(10):
        z = 2.05 + j * 0.205
        r = 0.26 + 0.063 * math.cos(j)
        art.tube(at(0, 0, z), r, 0.23, 0.137, navy, blue, 9)
    for side in (-1, 1):
        # A line of smaller folded ribbons, anchored to the stones.
        prev = None
        for j in range(10):
            t = j / 9
            x = -0.28 - 0.34 * math.sin(3 * t)
            y = side * (1.94 * t + 0.11)
            z = 3.28 - 2.83 * t - 0.41 * math.sin(3 * t)
            knot = at(x, y, z)
            if prev:
                beam(art, prev, knot, 0.029, rope)
                tip = at(x + 0.11, y - 0.14, z - rng.uniform(0.24, 0.47))
                panel(
                    art,
                    (prev, knot, tip, at(x + 0.08, y - 0.29, z - 0.19)),
                    (blue, navy, cream, amber, blue, blue, ochre)[j % 7],
                )
            prev = knot


def bloom(art, at, u, v, ht, tone):
    top = at(u, v - 0.06, ht)
    panel(art, (at(u - 0.02, v, -0.11), at(u + 0.019, v, -0.11), top), lin(0x83853D))
    for j in range(4):
        a = j * math.pi / 2
        dx, dy = 0.079 * math.cos(a), 0.079 * math.sin(a)
        p = at(u + dx - dy * 0.51, v - 0.06 + dy + dx * 0.51, ht + 0.052)
        q = at(u + dx + dy * 0.51, v - 0.06 + dy - dx * 0.51, ht + 0.036)
        panel(art, (top, q, p), tone)
    panel(art, (at(u - 0.021, v - 0.06, ht), at(u + 0.021, v - 0.06, ht), at(u, v - 0.06, ht + 0.051)), ochre)


def grass(k, art, flowers):
    rng = k.rng
    purple, gold = map(lin, (0x9C77D3, 0xFFBB2A))
    for i, d in enumerate(range(-4, 19164, 6)):
        if i % 3 and not (12880 < d < 13600):
            continue
        for j in range(2):
            v = rng.choice((-1, 1)) * rng.uniform(2.9, 7.8)
            at, _ = site(k, d + j * 0.9, v)
            ht = rng.uniform(0.16, 0.32)
            w = rng.uniform(0.19, 0.38)
            for a in (0.32, 1.9):
                dx = w * 0.5 * math.cos(a)
                dy = w * 0.5 * math.sin(a)
                picture(
                    flowers,
                    (at(-dx, -dy, -0.09), at(dx, dy, -0.09), at(dx, dy, ht), at(-dx, -dy, ht)),
                    ((0, 0), (1, 0), (1, 1), (0, 1)),
                )
    # Small gravel pockets on the outer edges of the ruts.
    chips = [lin(c) for c in (0x956D50, 0x886849, 0xB6997C, 0xCBBA9D)]
    for d in range(7, 19148, 37):
        at, _ = site(k, d, rng.choice((-1.33, 1.33)))
        for j in range(8):
            u, v = rng.uniform(-1, 1), rng.uniform(-0.21, 0.21)
            radius = rng.uniform(0.016, 0.081)
            shade = rng.choice(chips)
            art.tube(at(u, v, 0.024), radius, radius * 0.61, radius * 0.48, shade, shade, 5, cap=shade)
    # Loose clumps of drooping seed heads along the wheel cuts.
    for d in range(0, 19148, 19):
        side = rng.choice((-1, 1))
        v = side * rng.uniform(1.68, 3.98)
        at, _ = site(k, d, v)
        for j in range(6):
            x, y = rng.uniform(-0.31, 0.31), rng.uniform(-0.18, 0.18)
            ht = rng.uniform(0.18, 0.24 if abs(v) < 3 else 0.49)
            tip = at(x, y - 0.14, ht)
            panel(art, (at(x - 0.018, y, -0.09), at(x + 0.023, y, -0.09), tip), lin(0x939547))
            panel(art, (tip, at(x + 0.038, y - 0.16, ht - 0.05), at(x, y - 0.25, ht + 0.058)), lin(0xF4DA85))
    for centre in (120, 3160, 6550, 9740, 13420, 18740):
        for side in (-1, 1):
            for j in range(22):
                d = centre + rng.uniform(-9, 76)
                v = side * rng.uniform(1.85, 5.8)
                at, _ = site(k, d, v)
                tone = rng.choice((purple, purple, gold))
                for _ in range(rng.randint(3, 7)):
                    bloom(
                        art,
                        at,
                        rng.uniform(-0.39, 0.39),
                        rng.uniform(-0.31, 0.31),
                        rng.uniform(0.14, 0.24 if abs(v) < 3 else 0.38),
                        tone,
                    )


def scenery(k):
    art = Painted(k)
    felt = pictured(k, "GerFelt")
    for d, v, r in (
        (225, 36, 3.3),
        (3182, 12, 3.9),
        (3201, 23, 3.2),
        (3218, 15, 3.5),
        (4440, -29, 3.4),
        (11040, 28, 3.2),
        (13455, 31, 3.1),
        (18769, -18, 3.6),
        (18790, -24, 3.1),
    ):
        ger(k, art, felt, d, v, r)
    camp(k, art)
    for d, v in ((9754, 7.6), (15280, -11.7)):
        ovoo(k, art, d, v)
    grass(k, art, pictured(k, "SteppeFlowers"))
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 2.55,
    "terrain": {"sea": False},
    "land": {"mid": 0x839657},
    "sky": [0xCFDFD9, 0xB8D2DB, 0x9BC5DA, 0x78B0D0, 0x5C9BC4],
    "haze": 0xBBCDC2,
    "light": [0xFFF0D2, 1.3],
    "fill": [0xCDDFE4, 0xB7AE8A],
    "sun_altitude": 0.41,
    "sun_azimuth": -0.94,
}
