"""A coast road beneath the seven chalk brows, returning inland from Belle Tout."""

import itertools
import math

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

TURN = 6458.0
RADIUS = 41.0
EAST = TURN - math.pi * RADIUS / 2
PROFILE = (
    (0, 24),
    (335, 17),
    (930, 8),
    (1350, 16),
    (1733, 25),
    (1983, 66),
    (2383, 35),
    (2633, 71),
    (3033, 39),
    (3283, 73),
    (3683, 45),
    (3933, 79),
    (4333, 43),
    (4583, 72),
    (4983, 34),
    (5233, 64),
    (5633, 37),
    (5883, 72),
    (6280, 79),
    (6458, 83),
)


def height(d):
    x = d if d < TURN else 2 * TURN - d
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if x <= b:
            return z + (h - z) * smooth(a, b, x)
    return PROFILE[-1][1]


def baseline(x):
    return (
        92
        + 0.13 * x
        + 26 * math.sin(x / 328)
        + 16 * math.sin(x / 171)
        - 182 * math.exp(-(((x - 105) / 250) ** 2))
        - 176 * math.exp(-(((x - 2530) / 215) ** 2))
        - 141 * math.exp(-(((x - 5420) / 200) ** 2))
    )


def centre(d):
    if EAST < d < EAST + math.pi * RADIUS:
        a = (d - EAST) / RADIUS
        return EAST + RADIUS * math.sin(a), baseline(EAST) + RADIUS * (1 - math.cos(a)), a
    back = d >= EAST + math.pi * RADIUS
    x = 2 * EAST + math.pi * RADIUS - d if back else d
    dy = baseline(x + 0.5) - baseline(x - 0.5)
    return x, baseline(x) + (2 * RADIUS if back else 0), math.atan(dy) + (math.pi if back else 0)


def pos(d, left=0, up=0):
    x, y, h = centre(d)
    if abs(abs(TURN - d) - math.pi * RADIUS / 2) < 8:
        # Join both shoulders across the tangent break at each end of the
        # hairpin without changing the route samples or the timing line.
        a, b, _ = centre(d - 6)
        u, v, _ = centre(d + 6)
        h = math.atan2(v - b, u - a)
    return (x - math.sin(h) * left, y + math.cos(h) * left, height(d) + up)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    pts = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, h = centre(d)
        dh = centre(d + 0.5)[2] - centre(d - 0.5)[2]
        pts.append(
            {
                "x": x,
                "y": y,
                "h": h,
                "d": d,
                "z": height(d),
                "g": 100 * (height(d + 1) - height(d)),
                "k": math.atan2(math.sin(dh), math.cos(dh)),
            }
        )
    return pts, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def pulse(x, mean, width):
    return math.exp(-(((x - mean) / width) ** 2))


def lip(x):
    # The three close approaches are promontories. Beyond each one the edge
    # swings inland before fanning back out, so the rider sees the next face.
    offset = 48 + 23 * math.sin((x - 1733) * math.tau / 650) + 4 * math.sin(x / 27)
    spur = max(pulse(x, d, w) for d, w in ((101, 56), (2550, 33), (5450, 49), (6380, 62)))
    y = baseline(x) - offset * (1 - spur) - 8.8 * spur
    if 200 < x < 985:
        t = smooth(228, 325, x) * (1 - smooth(795, 985, x))
        y += t * (41 - 0.66 * (x - 325) + 12 * math.sin((x - 325) * math.tau / 78) - y)
    if 2555 < x < 3480:
        t = smooth(2555, 2637, x) * (1 - smooth(3160, 3480, x))
        y += t * (302 - 0.64 * (x - 2624) + 12 * math.sin((x - 2615) * math.tau / 100) - y)
    if 5456 < x < 5830:
        t = smooth(5456, 5494, x) * (1 - smooth(5560, 5830, x))
        y += t * (653 + 0.074 * (x - 5494) + 6 * math.sin((x - 5494) / 29) - y)
    return min(baseline(x) - 8.7 - 23 * pulse(x, 319, 65), y)


def river_x(y):
    return 949 - 11 * math.sin((y - 211) / 24) + 17 * math.sin((y - 211) / 54)


def river_level(y):
    return 0.1 + 5.58 * smooth(47, 162, y)


def river_width(y):
    return 13 + 2.1 * math.sin((y - 159) / 16)


def land_height(x, y):
    v = y - baseline(x)
    # Approximate the nearest road section in the plane of the hill so a
    # steep diagonal section does not bury either shoulder.
    m = baseline(x + 0.5) - baseline(x - 0.5)
    side = v if v < 41 else v - 82
    z = height(x + m * side / (1 + m * m) * (1 - smooth(4, 18, abs(side)))) - 0.22
    z += smooth(5, 29, abs(side)) * (1.65 * math.sin(x / 97 + y / 34) + 0.025 * side)
    inland = smooth(100, 350, v)
    z += inland * (36 + 19 * math.sin(x / 172 + y / 112) + 21 * math.cos(x / 245 - y / 127))
    if 252 < x < 860:
        # Carry the pasture right over each summit, then break it sharply
        # against the chalk. No rectangular cutout above the first brow.
        t = smooth(260, 365, x) * (1 - smooth(778, 847, x))
        crest = 47 + 13 * math.cos((x - 355) * math.tau / 78) + 5 * math.cos(x / 56) + 2 * math.sin(x / 8)
        z += t * (crest - z) * (1 - smooth(lip(x), baseline(x) - 7, y))
    if 2570 < x < 3480:
        z += (
            smooth(2590, 2643, x)
            * (1 - smooth(3180, 3480, x))
            * (1 - smooth(lip(x), baseline(x) - 7, y))
            * (75 + 16 * math.cos((x - 2650) * math.tau / 100) + 2.4 * math.cos(x / 11) - z)
        )
    if 5380 < x < 5660:
        # Lower coombe below the road, with the stair landing on its rim.
        t = smooth(5380, 5464, x) * (1 - smooth(5545, 5660, x)) * (1 - smooth(-11, -5, v))
        shelf = 30 + 10 * smooth(5488, 5512, x)
        z += t * (shelf - z)
    if x > EAST - 12:
        # The turn leaves the grade of the two straights. Keep grass below
        # the whole semicircle, including its outer shoulder.
        along = math.atan2(x - EAST, baseline(EAST) + RADIUS - y)
        local = height(EAST + RADIUS * along) if x >= EAST else height(x)
        z += (local - 0.64 - z) * smooth(EAST - 12, EAST + 1, x) * (1 - smooth(54, 79, abs(v - 41)))
    if 610 < x < 1050:
        # Let the face of the Litlington scarp stand above the river flats.
        t = smooth(610, 710, x) * (1 - smooth(1000, 1050, x)) * smooth(95, 137, v)
        z += t * (height(x) - z)
    if 760 < x < 1130:
        delta = abs(x - river_x(y)) - river_width(y)
        flats = (
            river_level(y) + 0.34 + 0.14 * math.cos(0.071 * x - 0.1 * y) - 1.13 * (1 - smooth(2.35, 4.5, delta))
        )
        z += (flats - z) * (1 - smooth(0, 33, delta))
    return z


def road(r, st, length, col, bc):
    t = bc.Builder("DownlandRoad", "terrain")
    t.colours = []
    t.uvs = []
    marks = bc.Builder("FlintRoadPaint", "terrain")
    marks.colours = []
    for i in range(0, math.ceil(length + 45), 2):
        ends = ((i, -3.55), (i + 2, -3.55), (i + 2, 3.55), (i, 3.55))
        picture(t, [pos(d, s, 0.095) for d, s in ends], [(d / 4, s / 4) for d, s in ends])
        if 924 < i < 974 or 11920 < i < 11972 or 10210 < i < 10790:
            continue
        for s in (-3.3, 0, 3.3):
            if s == 0 and (i % 10 >= 4 or i < 382 or 5280 < i < 5530 or 9210 < i < 9960):
                continue
            pts = [
                pos(d, v, 0.124)
                for d, v in ((i, s - 0.054), (i + 2, s - 0.054), (i + 2, s + 0.054), (i, s + 0.054))
            ]
            marks.quad(*pts)
            marks.colours.extend([lin(0xF6F4E2)] * 4)
    t.build(col)
    marks.build(col)


def land(r, col, theme, bc):
    ground = bc.Builder("DownsTurf", "terrain")
    ground.colours = []
    cliffs = bc.Builder("ChalkScarps", "terrain")
    cliffs.colours = []
    cliffs.uvs = []
    portrait = bc.Builder("CuckmereScarps", "terrain")
    portrait.colours = []
    portrait.uvs = []
    beach = bc.Builder("FlintShingle", "terrain")
    beach.colours = []
    beach.uvs = []

    def newrow(x):
        b = baseline(x)
        y = lip(x)
        z = land_height(x, y)
        # Keep both road edges pinned. Close cross-sections in the wetland
        # allow the meandering banks to resolve even at low detail.
        top = []
        for i in range(7):
            yy = y + (b - 4 - y) * (i / 7) ** 1.65
            top.append((x, yy, land_height(x, yy) - max(0, 1.55 - (yy - y)) * 0.53))
        for v in (-4, 0, 4, 13, 24, 42, 61, 71, 78, 82, 86, 98, 123, 151, 191, 246, 335, 450, 650, 900):
            top.append((x, b + v, land_height(x, b + v)))
        strata = []
        for frac in (0, 0.09, 0.27, 0.55, 0.75, 0.92, 0.985, 1):
            fluting = 2.35 * math.sin(x / 6.7) + 1.55 * math.sin(x / 3.8 + frac * 3)
            toe = (1 - frac) * (5.3 + 3 * math.sin(x / 8))
            strata.append((x, y - toe + math.sin(frac * math.pi) * fluting, 0.93 + frac * (z - 1.72)))
        bank = [
            (x, y + 2, 1.09),
            (x, y - 12, 1.38),
            (x, y - 16, 1.60),
            (x, y - 18, 0.83),
            (x, y - 26, 0.42),
            (x, y - 33, -0.75),
        ]
        return top, strata, bank

    last = None
    along = 0.0
    x = -520
    while x <= 7200:
        cur = newrow(x)
        if last:
            # Distance along the curving face, independent of its bearing.
            # Mirror the narrow strip of bare flint in the existing atlas.
            prev = along
            along += math.dist(cur[1][-1][:2], last[1][-1][:2])
            for m, (left, right) in enumerate(zip(last, cur)):
                for j in range(len(left) - 1):
                    pp = (left[j], right[j], right[j + 1], left[j + 1])
                    if m == 0:
                        ground.quad(*pp)
                        for px, py, _ in pp:
                            n = (
                                0.45 * math.sin(px / 35 + py / 42)
                                + 0.35 * math.cos(py / 53 - px / 144)
                                + 0.2 * math.sin(px / 13)
                            )
                            c = 0x689341 if n < -0.38 else (0xA9AF57 if n > 0.52 else 0x8AA950)
                            if j > 17:
                                c = (0x74883B, 0xA3A753, 0xCAB963, 0x819346)[
                                    (int(px / 194) + 2 * int(py / 126)) % 4
                                ]
                            ground.colours.append(lin(c))
                    elif m == 1:
                        if j == len(left) - 2:
                            ground.quad(*pp)
                            ground.colours.extend([lin(0x647032)] * 4)
                        elif 265 < x < 830 or 2563 < x < 3270:
                            coords = [
                                (0.191 - abs((u / 386) % 0.136 - 0.068) * 2, 0.096 + 0.0071 * p[2])
                                for u, p in zip((prev, along, along, prev), pp)
                            ]
                            picture(portrait, pp, coords)
                        else:
                            picture(
                                cliffs,
                                pp,
                                [(u / 43, p[2] / 49) for u, p in zip((prev, along, along, prev), pp)],
                            )
                    else:
                        picture(beach, pp, [(p[0] / 4, p[1] / 4) for p in pp])
        last = cur
        x += 2 if 240 < x < 1110 or 2500 < x < 2940 or 5370 < x < 5590 else 5
    ground.build(col)
    cliffs.build(col)
    portrait.build(col)
    beach.build(col)
    return None, land_height


UV = ((0, 0), (1, 0), (1, 1), (0, 1))

(
    IVORY,
    PLASTER,
    CHALK,
    INK,
    SLATE,
    GLASS,
    LEAD,
    STEEL,
    BRICK,
    TILE,
    OAK,
    POST,
    GRASS,
    DARK_LEAF,
    SUN_LEAF,
    GOLD,
    RED,
) = map(
    lin,
    (
        0xFFF6DB,
        0xF3EFE2,
        0xE5DCC0,
        0x282B2C,
        0x414854,
        0x486475,
        0x626866,
        0xAAB4B8,
        0xA25438,
        0x86432D,
        0x997451,
        0x695139,
        0x829249,
        0x536738,
        0x82994F,
        0xF6C93F,
        0xBC3327,
    ),
)


def panel(art, pts, col):
    art.face(pts, (col,) * len(pts))


def blob(art, p, size, col, steps=7):
    """A low asymmetric crown with a lit shoulder and a darker underside."""
    dx, dy, dz = size
    x, y, z = p

    def vertex(i, s, t):
        a = math.tau * i / steps
        j = 1 + 0.12 * math.sin(a * 3 + x)
        return x + dx * j * s * math.cos(a), y + dy * j * s * math.sin(a), z + dz * t

    dark = tuple(c * 0.58 for c in col[:3]) + (1.0,)
    for j in range(steps):
        a, b = vertex(j, 1, -0.22), vertex(j + 1, 1, -0.22)
        c, d = vertex(j + 1, 0.76, 0.57), vertex(j, 0.76, 0.57)
        art.face((a, b, c, d), (dark, dark, col, col))
        panel(art, (d, c, (x + 0.14 * dx, y, z + dz)), col)
        panel(art, (b, a, (x, y, z - dz)), dark)


def ash(art, x, y, scale=1, wind=True):
    # Across the exposed brows the trunk is vertical only up to the first fork.
    z = land_height(x, y)

    def t(u, v, w):
        return x + u * scale, y + v * scale, z + w * scale

    beam(art, t(0, 0, -0.44), t(0.12, 0.02, 1.95), 0.32 * scale, POST)
    for j, a in enumerate((0.3, 1.55, 2.9, 4.1, 5.7)):
        dx = math.cos(a) * (1.35 if wind else 2.0)
        dy = math.sin(a) * 1.5
        reach = 2.45 if wind else 0.1
        arm = t(0.56 * dx + reach * 0.41, 0.48 * dy + reach * 0.24, 2.24 + 0.25 * (j % 2))
        beam(art, t(0.12, 0.02, 1.81), arm, 0.16 * scale, POST)
        end = t(dx + reach, dy + reach * 0.6, 2.88 + (j % 3) * 0.23)
        beam(art, arm, end, 0.103 * scale, POST)
        blob(
            art,
            end,
            (1.9 * scale, 1.68 * scale, (0.95 if wind else 1.9) * scale),
            (DARK_LEAF, SUN_LEAF, GRASS)[j % 3],
        )


def field_gate(art, at, h, width):
    for side in (-1, 1):
        u = side * width / 2
        art.box(at(u, 0, -0.33), (0.22, 0.23, 1.86), h, POST)
        art.tube(at(u, 0, 1.53), 0.145, 0.02, 0.11, OAK, CHALK, 4)
    for n in range(5):
        art.box(at(0, 0, 0.18 + 0.257 * n), (width, 0.095, 0.109), h, OAK)
    for side in (-1, 1):
        beam(art, at(-width / 2, side * 0.07, 0.21), at(width / 2, side * 0.07, 1.24), 0.107, OAK)
    art.box(at(0.45 * width, 0, 1.21), (0.49, 0.12, 0.095), h, STEEL)


def flintwall(art, mats, at, h, length, ht=1.18):
    art.box(at(0, 0, -0.42), (length, 0.40, ht + 0.4), h, LEAD)
    for s in (-1, 1):
        picture(
            mats["SussexFlint"],
            [
                at(x, s * 0.214, z)
                for x, z in ((-length / 2, -0.4), (length / 2, -0.4), (length / 2, ht), (-length / 2, ht))
            ],
            ((0, 0), (length / 2.7, 0), (length / 2.7, ht / 1.9), (0, ht / 1.9)),
        )
    n = math.ceil(length / 0.72)
    for i in range(n):
        art.box(
            at((i + 0.5) * length / n - length / 2, 0, ht - 0.022),
            (length / n - 0.009, 0.465, 0.14),
            h,
            CHALK if i % 4 else STEEL,
        )


def shifted(at, x, y, z=0):
    return lambda u, v, w=0: at(x + u, y + v, z + w)


def window(art, at, h, u, v, z, width=1.05, ht=1.31, casing=IVORY):
    side = 1 if v > 0 else -1
    art.box(at(u, v, z), (width + 0.19, 0.14, ht + 0.16), h, casing)
    art.box(at(u, v + side * 0.062, z + 0.082), (width, 0.065, ht), h, GLASS)
    art.box(at(u, v + side * 0.105, z + 0.08), (0.045, 0.044, ht), h, casing)
    for a in (0.36, 0.68):
        art.box(at(u, v + side * 0.11, z + a * ht + 0.08), (width, 0.045, 0.041), h, casing)
    art.box(at(u, v + side * 0.104, z - 0.03), (width + 0.25, 0.21, 0.103), h, CHALK)


def roof(art, mats, at, w, depth, z, rise, hip=0, tint=SLATE):
    # The pitch and hipped ends meet along the same ridge.
    x = w / 2 + 0.29
    y = depth / 2 + 0.22
    for s in (-1, 1):
        a = at(-x, y * s, z)
        b = at(x, y * s, z)
        c = at(x - hip, 0, z + rise)
        d = at(-x + hip, 0, z + rise)
        if tint == SLATE:
            picture(
                mats["FlintRoofs"], (a, b, c, d), ((0, 0), (w / 3.4, 0), ((w - hip) / 3.4, 1), (hip / 3.4, 1))
            )
        else:
            panel(art, (a, b, c, d) if s < 0 else (b, a, d, c), tint)
            for i in range(1, 9):
                f = i / 9
                beam(
                    art,
                    at(-x + hip * f, y * s * (1 - f), z + rise * f),
                    at(x - hip * f, y * s * (1 - f), z + rise * f),
                    0.043,
                    BRICK,
                )
        if hip:
            panel(art, (at(x * s, -y * s, z), at(x * s, y * s, z), at((x - hip) * s, 0, z + rise)), tint)
        beam(art, a, b, 0.14, INK)
    beam(art, d, c, 0.146, LEAD if tint == SLATE else BRICK)


def stack(art, at, h, z, stone=CHALK):
    art.box(at(0, 0, z - 1), (0.8, 1.01, 2.45), h, stone)
    art.box(at(0, 0, z + 1.32), (0.94, 1.19, 0.22), h, stone)
    for v in (-0.31, 0, 0.31):
        art.tube(at(0, v, z + 1.54), 0.137, 0.11, 0.49, BRICK, TILE, 7, INK)
        art.tube(at(0, v, z + 1.95), 0.147, 0.144, 0.11, BRICK, BRICK, 7, INK)


def cottages(k, art, mats):
    # Two stepped pairs on the inland shoulder, seen end-on from Seaford Head.
    for i in range(4):
        d = 127 + i * 7.44
        at, h = site(k, d, 11.35 + i * 0.44)
        art.box(at(0, 0, -1), (7.4, 7.12, 6.21), h, PLASTER)
        for s in (-1, 1):
            y = 3.566 * s
            picture(
                mats["CoastguardWhitewash"],
                [at(x, y, w) for x, w in ((-3.67, -0.21), (3.67, -0.21), (3.67, 2.69), (-3.67, 2.69))],
                UV,
            )
            for x in (-2.13, 0, 2.13):
                window(art, at, h, x, 3.62 * s, 3.18, 1.06, 1.24)
            art.box(at(3.38, 3.615 * s, -0.33), (0.103, 0.12, 5.57), h, INK)
        for s in (-1, 1):
            panel(art, [at(s * 3.70, s * y, z) for y, z in ((-3.58, 5.21), (3.58, 5.21), (0, 7.49))], PLASTER)
        roof(art, mats, at, 7.45, 7.25, 5.18, 2.30)
        stack(art, shifted(at, -2.84, 0), h, 7.29, CHALK if i < 2 else IVORY)
        if i == 0:
            end = lambda u, v, w, at=at: at(-v, u, w)
            window(art, end, h + math.pi / 2, 0, 3.74, 3.32, 0.83, 1.02)
            window(art, end, h + math.pi / 2, 1.4, 3.74, 0.74)
            art.box(at(-3.82, -1.5, -0.2), (0.41, 1.38, 2.52), h, POST)
            art.box(at(-3.86, -1.5, 2.3), (0.89, 1.81, 0.16), h, SLATE)
            art.box(at(-4.04, -1.5, 1.17), (0.045, 0.74, 0.71), h, GLASS)
        art.box(at(0, -4.1, 2.32), (2.53, 1.24, 0.16), h, SLATE)
        for side in (-1, 1):
            art.box(at(1.04 * side, -4.58, -0.24), (0.09, 0.09, 2.6), h, IVORY)
        for j in range(5):
            blob(art, at(j * 1.47 - 2.9, -5.48, 0.39), (0.99, 0.76, 0.72 + 0.14 * math.cos(j)), DARK_LEAF)
    for d in (115, 134, 146, 158, 170):
        at, h = site(k, d, 5.11)
        flintwall(art, mats, at, h, 11.85, 0.93)
    at, h = site(k, 124.57, 5.11)
    field_gate(art, at, h, 6.7)
    for d in (103, 180, 241, 290, 379):
        ash(art, *pos(d, 14)[:2], scale=1.2)

    # Cable hut and fishing floats, down below the cottage gardens.
    at, h = site(k, 182, -12)
    art.box(at(0, 0, -1), (7.1, 3.8, 3.8), h, POST)
    art.box(at(0, 0, 2.8), (7.55, 4.48, 0.21), h, SLATE)
    for i in range(9):
        art.box(at(0, 1.92, 0.12 + i * 0.29), (7.1, 0.06, 0.251), h, OAK)
    for i in range(14):
        a = i * math.tau / 14
        b = (i + 1) * math.tau / 14
        beam(
            art,
            at(0.54 * math.cos(a), 2.13, 1.42 + 0.54 * math.sin(a)),
            at(0.54 * math.cos(b), 2.13, 1.42 + 0.54 * math.sin(b)),
            0.16,
            IVORY,
        )
    for j in range(3):
        blob(art, at(j * 0.51 - 1.7, 2.19, 1.2 + j * 0.284), (0.24, 0.16, 0.33), RED if j == 1 else IVORY)


def channel(k, art, mats):
    rng = k.rng
    # Overlap the foot of each shingle berm. Break long rows of foam into
    # short shelves, weighted toward the bays where the camera sees the toe.
    sea = mats["ChannelWater"]
    for x in range(-3050, 10400, 10):
        picture(
            sea, [(x, lip(x) - 15, 0), (x + 10, lip(x + 10) - 15, 0), (x + 10, -6200, 0), (x, -6200, 0)], UV
        )
        if not (25 < x < 810 or 2370 < x < 3370 or 5250 < x < 6460):
            continue
        for step in (28, 39, 58):
            if rng.random() < 0.38:
                continue
            y = lip(x) - step - rng.random() * 7
            for dy in (0, 1.64):
                z = rng.uniform(0.06, 0.24)
                span = rng.uniform(4.5, 14)
                panel(
                    art,
                    [
                        (x - span, y + dy, z),
                        (x + span, y + dy + 1.3, z),
                        (x + span * 0.24, y + dy + 2, z),
                        (x - span * 0.63, y + dy + 0.88, z),
                    ],
                    IVORY if step < 42 else lin(0xADD4D2),
                )
        for _ in range(3):
            u = x + rng.uniform(-6, 6)
            y = lip(u) - rng.uniform(12, 34)
            r = rng.uniform(0.66, 2.8)
            blob(art, (u, y, 0.57), (r * 1.35, r, r * 0.81), rng.choice((CHALK, IVORY, STEEL, LEAD)), 5)
    for x in (121, 173, 211, 245, 913, 948):
        y = lip(x) - 15
        for j in range(14):
            top = 2.84 - j * 0.16
            art.box((x, y - 3 * j, -0.42), (0.43, 0.39, top + 0.55), 0.07, POST)
            if j < 12:
                art.box((x, y - 3 * j - 1.51, top - 1.1), (0.31, 3.1, 1), 0, POST)


def cuckmere(k, art, mats):
    last = None
    for y in range(45, 805, 2):
        x = river_x(y)
        z = river_level(y)
        w = river_width(y)
        row = [(x + s * w, y, z) for s in (-1, 1)]
        if last:
            picture(mats["CuckmereRiver"], (last[0], last[1], row[1], row[0]), UV)
            for i, s in enumerate((-1, 1)):
                a, b = last[i], row[i]
                # Both banks face into the channel. Extend turf over the
                # coarse floodplain grid to keep the sinuous outline intact.
                bank = (
                    (a[0], a[1], a[2] - 0.03),
                    (b[0], y, z - 0.03),
                    (b[0] + s * 0.34, y, z + 0.29),
                    (a[0] + s * 0.34, a[1], a[2] + 0.29),
                )
                sod = (bank[3], bank[2], (b[0] + s * 5, y, z + 0.36), (a[0] + s * 5, a[1], a[2] + 0.36))
                panel(art, bank if s < 0 else bank[::-1], lin(0x755638))
                panel(art, sod if s < 0 else sod[::-1], GRASS)
                if y % 6 == 1 and not (200 < y < 224 or 280 < y < 303):
                    for j in range(4):
                        xx = b[0] + s * (0.33 + 0.18 * j) + 0.19 * math.sin(y * j)
                        panel(
                            art,
                            (
                                (xx, y, z),
                                (xx + 0.21, y, z),
                                (xx + 0.28 * math.sin(y + j), y + 0.19 * j, z + 0.48 + k.rng.random() * 0.39),
                            ),
                            GRASS,
                        )
        last = row
    # White parapets over panelled steel on brick abutments. The footpath is
    # outboard on the north side, crossing the same span as the lane.
    for d in (949, 11946):
        span = 24
        for s in (-1, 1):
            for u in (-span, span):
                t = d + u
                h = centre(t)[2]
                art.box(pos(t, s * 3.97, -3.8), (1.76, 1.34, 5.22), h, BRICK)
                art.box(pos(t, s * 3.97, 1.4), (1.83, 1.43, 0.2), h, CHALK)
                if s == 1:
                    art.box(pos(t, 5.66, -0.25), (0.16, 0.18, 1.59), h, IVORY)
            for j in range(-span, span):
                t = d + j
                y = s * 3.83
                art.box(pos(t + 0.5, y, -1.12), (1.025, 0.45, 1.41), centre(t)[2], lin(0x89A499))
                if j % 2 == 0:
                    art.box(pos(t, y, -1.1), (0.111, 0.56, 2.43), centre(t)[2], IVORY)
                    for z in (0.57, 0.91, 1.29):
                        beam(art, pos(t, y, z), pos(t + 2, y, z), 0.082, IVORY)
            if s == 1:
                for j in range(-span, span, 2):
                    t = d + j
                    art.box(pos(t + 1, 4.83, -0.26), (2.04, 1.78, 0.4), centre(t)[2], STEEL)
                    art.box(pos(t, 5.66, -0.25), (0.11, 0.11, 1.55), centre(t)[2], IVORY)
                    for z in (0.64, 1.28):
                        beam(art, pos(t, 5.66, z), pos(t + 2, 5.66, z), 0.09, IVORY)
    for i in range(14):
        x = 1009 + i * 6
        y = 274 + 17 * math.sin(i * 0.29)
        ash(art, x, y, 0.85 + 0.15 * math.sin(i), False)
    at, h = site(k, 1034, 24)
    art.box(at(0, 0, -2.91), (21, 8.5, 5.83), h, CHALK)
    roof(art, mats, at, 21, 8.83, 2.91, 4.12, 4.1, TILE)
    art.box(at(0, -4.41, -0.8), (5, 0.42, 4.31), h, INK)
    for i in (-1, 1):
        window(art, at, h, i * 6, -4.29, 0.56, 1.75, 1.28)


def white_horse(art):
    # Scarp above the return leg. Cut the figure in the local slope plane so
    # the foreshortening of its back and bent foreleg changes as the bike passes.
    x0, y0 = 795, 438

    def bank(u, v, depth=0):
        # The hill tapers to ground at both ends. Keep the central
        # slope planar so the chalk streaks sit on it without gaps.
        shoulder = 1 - smooth(43, 126, abs(u))
        return x0 + depth - 0.74 * v + 0.49 * u, y0 + u + 0.38 * v, -4 + shoulder * (38 + 0.66 * v)

    for j in range(-3, 3):
        a, b = j * 42, (j + 1) * 42

        def row(u):
            p = bank(u, -35)
            q = bank(u, 37)
            return [(p[0] + 24, p[1], -9), p, q, (q[0] - 34, q[1], q[2] + 0.84), (q[0] - 190, q[1], -17)]

        left, right = row(a), row(b)
        for i in range(4):
            panel(
                art,
                (left[i], right[i], right[i + 1], left[i + 1]),
                (GRASS, lin(0x849845), SUN_LEAF, DARK_LEAF)[i],
            )
        if j not in (-1, 0):
            for n in range(11):
                u = a + n * 4
                if abs(u) < 83:
                    blob(art, bank(u, 33 + math.sin(n), 2), (6, 5, 4 + math.cos(2 * n)), DARK_LEAF)
        # The returning rider and the outbound rider see opposite sides.
        for i in (2, 3):
            panel(art, (left[i], left[i + 1], right[i + 1], right[i]), GRASS)
    for i in range(-9, 9):
        u = i * 6
        blob(
            art,
            bank(u, 36 + 2 * math.cos(i), 0.4),
            (4.8, 5.3, 2.54 + math.sin(i)),
            DARK_LEAF if i % 3 else GRASS,
        )

    def p(u, v):
        return bank(1.78 * (u - 14), 2.07 * (v - 9), 0.22)

    def band(points):
        for (u, v, w), (x, y, r) in itertools.pairwise(points):
            panel(art, (p(u, v - w), p(x, y - r), p(x, y + r), p(u, v + w)), IVORY)

    band(
        [
            (-0.28, 14.91, 0.75),
            (0.51, 16.16, 2.08),
            (1.55, 17.72, 1.46),
            (2.51, 18.27, 1.61),
            (4, 17.88, 1.91),
            (6.1, 15.61, 2.57),
            (7.4, 14.12, 3.52),
            (9.59, 13.86, 3.68),
            (12.55, 13.74, 3.15),
            (15.79, 13.86, 3.02),
            (18.56, 14.46, 3.32),
            (20.59, 14.44, 3.93),
            (21.94, 14.67, 3.32),
            (23.1, 15.16, 1.91),
            (23.69, 15.53, 0.45),
        ]
    )
    for line in (
        ((1.9, 18.3), (0.69, 20.87)),
        ((2.7, 18.52), (2.3, 21.21)),
        ((1, 17.45), (-0.8, 13.93), (-0.29, 13.42)),
        ((8.17, 11.8), (4.48, 6.77), (6.37, 4.74), (5.24, 3.61)),
        ((9.5, 11), (10.3, 0.76), (8.94, 0.18)),
        ((20.7, 12), (21, 7.2), (19.4, 4), (19.8, 3.3)),
        ((22.4, 13), (24, 8), (24.3, 3.1), (25.1, 3.1)),
        ((22, 17.15), (25, 15), (26.1, 11.62), (26.7, 9.81)),
    ):
        for (a, b), (c, d) in itertools.pairwise(line):
            # Flat cuts of chalk on the slope. A raised beam would leave
            # just its unlit side showing at a grazing camera angle.
            length = math.hypot(c - a, d - b)
            dx = (c - a) / length
            dy = (d - b) / length
            radius = 0.37 if b >= 18 else (0.60 if b < 5 or b > 16 else 0.48)
            x1, y1 = a - 0.21 * dx, b - 0.21 * dy
            x2, y2 = c + 0.21 * dx, d + 0.21 * dy
            panel(
                art,
                (
                    p(x1 + radius * dy, y1 - radius * dx),
                    p(x2 + radius * dy, y2 - radius * dx),
                    p(x2 - radius * dy, y2 + radius * dx),
                    p(x1 - radius * dy, y1 + radius * dx),
                ),
                IVORY,
            )


def sightseeing(k, art):
    """An open upper deck, a raked windscreen and the rising sun on the rear."""
    at, h = site(k, 5476, 8.3)
    blue = lin(0x66BDF2)
    marine = lin(0x1557A8)
    tire = lin(0x21242A)
    # The road falls through the cutting. A flat lay-by supports all four wheels.
    art.box(at(0, 0, -1.5), (16, 5.6, 1.54), h, LEAD)
    art.box(at(0, 0, 0.53), (11.55, 2.56, 2.98), h, blue)
    art.box(at(0, 0, 0.39), (11.59, 2.58, 0.43), h, marine)
    art.box(at(0, 0, 3.49), (11.47, 2.55, 0.095), h, INK)
    for side in (-1, 1):
        v = 1.29 * side
        for x, w in ((-4.88, 1.38), (-2.57, 1.75), (-0.88, 0.66), (0.77, 1.98), (2.47, 0.98), (3.92, 1.36)):
            art.box(at(x, v, 1.48), (w, 0.08, 1.21), h, INK)
            art.box(at(x, v * 1.02, 1.54), (w - 0.1, 0.06, 1.07), h, GLASS)
            art.box(at(x, v * 1.04, 2.35), (w, 0.039, 0.07), h, INK)
        # Ground-level tyres are disks in the side elevation.
        for x in (-3.32, 3.48):
            for radius, pad, c in (
                (0.619, 0.105, tire),
                (0.34, 0.121, STEEL),
                (0.224, 0.13, LEAD),
                (0.114, 0.15, CHALK),
            ):

                def rim(a, x=x, radius=radius, side=side, v=v, pad=pad):
                    return at(x + radius * math.cos(a), v + side * pad, 0.626 + radius * math.sin(a))

                for i in range(16):
                    panel(
                        art, (rim(math.pi * i / 8), rim(math.pi * (i + 1) / 8), at(x, v + side * pad, 0.626)), c
                    )
        for i in range(25):
            x = -5.43 + i * 0.448
            z = 0.82 + 0.107 * math.cos(x * 3)
            art.box(at(x, v * 1.014, z - 0.29), (0.47, 0.053, 0.36), h, marine)
        for i in range(16):

            def ray(a, v=v):
                return at(4.86 + 0.64 * math.cos(a), v * 1.07, 2.66 + 0.66 * math.sin(a))

            panel(art, (ray(i * math.pi / 8), ray((i + 1) * math.pi / 8), at(4.86, v * 1.07, 2.66)), GOLD)
        for x in (-5, -3, -1, 1, 3, 5, 5.62):
            art.box(at(x, side * 1.22, 3.55), (0.036, 0.036, 0.51), h, STEEL)
        for up in (3.78, 4.04):
            beam(art, at(-5, side * 1.22, up), at(5.62, side * 1.22, up), 0.044, STEEL)
        art.box(at(-5.8, 0.98 * side, 0.76), (0.078, 0.34, 0.28), h, IVORY)
        art.box(at(-5.82, 1.33 * side, 2.24), (0.33, 0.17, 0.52), h, INK)
    art.box(at(-5.8, 0, 1.25), (0.087, 2.36, 1.61), h, GLASS)
    art.box(at(-5.82, 0, 2.86), (0.085, 2.18, 0.41), h, INK)
    art.box(at(-5.85, 0, 0.51), (0.081, 0.62, 0.17), h, IVORY)
    for v in (-1.17, 0, 1.17):
        beam(art, at(-5.91, v, 1.22), at(-5.91, v, 2.84), 0.076, INK)
        beam(art, at(-5.76, v, 3.47), at(-5.38, v, 4.41), 0.071, blue)
    panel(
        art, (at(-5.77, -1.16, 3.47), at(-5.77, 1.16, 3.47), at(-5.38, 1.16, 4.4), at(-5.38, -1.16, 4.4)), GLASS
    )
    for i in range(9):
        for s in (-1, 1):
            art.box(at(4.89 - i * 0.922, s * 0.66, 3.57), (0.18, 0.81, 0.36), h, GOLD)
            art.box(at(4.9 - i * 0.922, s * 0.66, 3.91), (0.18, 0.82, 0.081), h, INK)


def birling(k, art, mats):
    sightseeing(k, art)
    # The Gap cuts diagonally across the road. A shingle-floored stairwell
    # sits seaward of the landing and the four cottages turn across the bank.
    x = 5497
    y = lip(x)
    z = land_height(x, y)
    silver = lin(0x9CAEB8)
    art.box((x, y - 6, z - 0.55), (5, 18, 0.52), 0, LEAD)
    for s in (-1, 1):
        for j in range(10):
            a = y + 1.5 - 1.9 * j
            art.box((x + s * 2.37, a, z - 0.59), (0.123, 0.12, 1.82), 0, silver)
            if j:
                for up in (0.4, 1.1):
                    beam(
                        art,
                        (x + s * 2.37, a, z + up + 0.12 * math.cos(j)),
                        (x + s * 2.37, a + 1.9, z + up + 0.12 * math.cos(j - 1)),
                        0.1,
                        STEEL,
                    )
    y -= 16
    for s in (-1, 1):
        for x2 in (x - 5, x + 5):
            art.tube((x2, y + 2 * s, 0), 0.43, 0.4, 3.6, LEAD, CHALK, 7)
            art.box((x2, y + 2 * s, 3), (0.28, 0.28, z - 2), 0, silver)
    for f in range(6):
        top = z - f * (z - 3.6) / 6
        step = (z - 3.6) / 108
        s = (-1) ** f
        art.box((x + 4.15 * s, y, top - 0.34), (2.06, 4.16, 0.29), 0, STEEL)
        for j in range(18):
            art.box((x + (3.06 - j * 0.36) * s, y, top - (j + 1) * step), (0.38, 1.74, 0.106), 0, SLATE)
        for side in (-1, 1):
            beam(art, (x - 5, y + 2 * side, top), (x + 5, y + 2 * side, top - 18 * step), 0.188, silver)
            beam(art, (x + 5, y + 2 * side, top), (x - 5, y + 2 * side, top - 18 * step), 0.188, silver)
            for up in (-0.18, 1.1):
                beam(
                    art,
                    (x + 3.24 * s, y + 0.93 * side, top + up),
                    (x - 3.24 * s, y + 0.93 * side, top + up - 18 * step),
                    0.112,
                    STEEL,
                )
            beam(art, (x + 5 * s, y + 2 * side, top + 1), (x + 5 * s, y - 2 * side, top + 1), 0.091, STEEL)
        art.box((x + 4.12 * s, y - 2.02, top + 0.36), (1.27, 0.09, 0.52), 0, RED)
    art.box((x + 4, y, 3.4), (2.27, 4.03, 0.27), 0, STEEL)
    for i in range(10):
        art.box((x + 5 + i * 0.4, y, 3.5 - i * 0.24), (0.42, 1.84, 0.125), 0, LEAD)

    # The west elevation faces the stairs. White end cottage, buff gable,
    # stepped stacks, short slate hoods over the sash-windowed entrances.
    def at(u, v, w):
        return 5524 - v, 671 + u, 40.1 + w

    h = math.pi / 2
    art.box(at(0, 0, -10), (20, 7.8, 15.62), h, lin(0xAB876B))
    roof(art, mats, at, 20, 7.75, 5.62, 2.46, 2.84)
    for i in range(4):
        u = 5 * i - 7.5
        if not i:
            art.box(at(u, 0, -3.6), (5.02, 7.88, 9.18), h, PLASTER)
        for side in (-1, 1):
            for x0 in (-1.23, 1.17):
                window(art, at, h, u + x0, side * 3.96, 3.56, 0.96, 1.42)
            window(art, at, h, u + 1.03, side * 3.97, 0.88, 1.4, 1.37)
            art.box(at(u - 1.18, side * 3.99, 0), (1.1, 0.12, 2.43), h, GLASS)
            art.box(at(u - 1.18, side * 4.23, 2.4), (1.83, 1.21, 0.18), h, SLATE)
    for u in (-7, 0, 7):
        stack(art, shifted(at, u, 0), h, 7.72, LEAD)
    for v in (-2.74, 0, 2.74):
        art.box(at(-10.15, v, -4), (0.78, 0.76, 8.5), h, CHALK)
    # Terrace garden runs to the cut.
    art.box(at(0, 0, -7), (23, 12.6, 7), h, GRASS)
    for i in range(47):
        art.box(at(-11 + i * 0.48, 6.05, -0.1), (0.21, 0.12, 1.18), h, POST)
    for up in (0.3, 0.85):
        art.box(at(0, 6.05, up), (22, 0.11, 0.14), h, POST)


def beacon(art, mats, centre_point, offshore):
    x, y, z = centre_point
    count = 24 if offshore else 32

    def p(i, r, h):
        a = i * math.tau / count
        return x + r * math.cos(a), y + r * math.sin(a), z + h

    def ring(h, r, R, height, c, cap=None):
        art.tube((x, y, z + h), r, R, height, c, c, count, cap)

    if offshore:
        ring(-1, 6.86, 4.8, 7, LEAD)
        ring(6, 4.8, 4.51, 4.6, PLASTER)
        ring(10.6, 4.51, 3.68, 9.81, RED)
        ring(20.4, 3.68, 3.13, 8.39, PLASTER)
        for j in range(7):
            a = j * 3.44
            for side in (-1, 1):

                def opening(u, v, a=a, j=j, side=side):
                    return p(a + u, 4.91 - 0.08 * (3.24 * j + v), 6.18 + 3.24 * j + v + 0.33 * side)

                panel(
                    art,
                    [
                        opening(u + (0 if side > 0 else count / 2), v)
                        for u, v in ((-0.51, 0), (0.51, 0), (0.51, 1.4), (-0.51, 1.4))
                    ],
                    INK,
                )
        art.box((x, y + 6.84, -1), (5, 5, 5.35), 0, LEAD)
        for j in range(12):
            art.box((x - 2 + j * 0.36, y + 9, 3.99 - 0.34 * j), (0.38, 1.52, 0.18), 0, STEEL)
        deck = 29.7
        paint = RED
        radius = 2.37
        tall = 3.9
    else:
        ring(-0.57, 3.86, 3.28, 9.75, lin(0xC6C1AB))
        for j in range(13):
            ring(j * 0.7, 3.851 - j * 0.042, 3.847 - j * 0.042, 0.036, LEAD)
        ring(0.12, 3.94, 3.9, 0.39, SLATE)
        ring(8.28, 3.46, 3.45, 0.33, IVORY)
        # Tall recessed opening with a rounded lintel and a single slit above.
        art.box((x - 3.82, y, 0), (0.16, 1.54, 2.3), 0, INK)
        for j in range(12):
            a = j * math.pi / 12
            b = (j + 1) * math.pi / 12
            panel(
                art,
                (
                    (x - 3.9, y, 2.24),
                    (x - 3.9, y + 0.76 * math.cos(a), 2.24 + 0.76 * math.sin(a)),
                    (x - 3.9, y + 0.76 * math.cos(b), 2.24 + 0.76 * math.sin(b)),
                ),
                INK,
            )
        art.box((x - 3.55, y, 5.45), (0.19, 0.53, 1.18), 0, INK)
        for j in range(0, count, 2):
            beam(art, p(j, 3.3, 8.18), p(j, 4.34, 9.41), 0.23, CHALK)
        deck = 9.62
        paint = SLATE
        radius = 2.92
        tall = 2.59
    ring(deck - 0.88, 3.24, 4.08, 0.64, paint)
    ring(deck - 0.29, 4.23, 4.23, 0.37, paint, PLASTER)
    ring(deck + 0.05, radius + 0.14, radius + 0.14, 0.39, paint, paint)
    for i in range(count):
        beam(art, p(i, 4, deck), p(i, 4, deck + 1.19), 0.072, paint)
        for up in (0.49, 0.81, 1.16):
            beam(art, p(i, 4, deck + up), p(i + 1, 4, deck + up), 0.052, paint)
        z0 = deck + 0.44
        picture(
            mats["BelleToutGlass"],
            [p(j, radius, h) for j, h in ((i, z0), (i + 1, z0), (i + 1, z0 + tall), (i, z0 + tall))],
            UV,
        )
        if offshore:
            for s in (-1, 1):
                beam(art, p(i, radius + 0.074, z0), p(i + 3 * s, radius + 0.074, z0 + tall), 0.081, RED)
        else:
            beam(art, p(i, radius + 0.03, z0), p(i, radius + 0.03, z0 + tall), 0.09, IVORY)
            for a in (1, 2):
                beam(
                    art,
                    p(i, radius + 0.03, z0 + a * tall / 3),
                    p(i + 1, radius + 0.03, z0 + a * tall / 3),
                    0.075,
                    IVORY,
                )
    cap = deck + 0.44 + tall
    ring(cap, radius + 0.29, radius + 0.29, 0.18, paint)
    ring(cap + 0.18, radius + 0.22, radius * 0.68, 1.18 if offshore else 0.53, paint)
    peak = cap + (1.34 if offshore else 0.7)
    ring(peak, radius * 0.69, 0.4, 0.66, paint, paint)
    ring(peak + 0.65, 0.42, 0.36, 0.72, paint, paint)
    ring(peak + 1.37, 0.088, 0.065, 1.21, paint, paint)
    beam(art, p(0, 0, peak + 2.27), p(count / 4, 1.12, peak + 2.27), 0.087, paint)


def lights(k, art, mats):
    at, h = site(k, 6322, -14.4)
    beacon(art, mats, at(0, 0, -0.36), False)
    # Flat clifftop lodge: dark recess, projecting white bay windows and a
    # solid parapet, with a short flight of steps to the gated garden.
    art.box(at(9.1, 0, -1.61), (12.41, 9.66, 5.55), h, PLASTER)
    art.box(at(9.2, 0.2, 3.84), (11.68, 8.55, 2.42), h, POST)
    for up in (3.81, 6.22):
        art.box(at(9.15, 0, up), (12.6, 9.83, 0.27), h, IVORY)
    for s in (-1, 1):
        for u in (5.02, 7.78, 10.54, 13.30):
            window(art, at, h, u, s * 4.88, 1.6, 1.81, 1.81)
            window(art, at, h, u, 0.2 + s * 4.31, 4.38, 1.73, 1.41)
    for u in (4.81, 13.29):
        art.box(at(u, 0, 6.41), (0.61, 0.87, 0.81), h, LEAD)
    for j in range(8):
        art.box(at(-4.47 - j * 0.474, 0, -1.01), (1, 2.18, 1.31 - 0.135 * j), h, STEEL)
    for j in range(-8, 16):
        art.box(at(j, 6.23, -0.32), (0.113, 0.112, 1.37), h, INK)
        for up in (0.24, 0.89):
            beam(art, at(j, 6.23, up), at(j + 1, 6.23, up), 0.066, INK)
    for s in (-1, 1):
        art.box(at(-11.37, s * 1.63, -0.46), (0.72, 0.64, 2.11), h, BRICK)
    art.box(at(-11.37, 0, 0.86), (0.19, 3.31, 0.18), h, PLASTER)
    beam(art, at(-11.37, -1.5, 0.26), at(-11.37, 1.47, 0.91), 0.116, INK)
    for j in range(12):
        x, y, _ = at(-12 - j * 1.79, j * 0.83, 0)
        z = land_height(x, y)
        art.box((x, y, z - 0.58), (2.24, 2.83, 0.66), h - 0.43, CHALK)
        if j % 2 == 0:
            art.box((x, y - 1.33, z - 0.3), (0.16, 0.16, 1.19), h, POST)
    beacon(art, mats, (6504, 742, 0), True)
    # A pair of wakes behind a low, orange passenger RIB.
    orange = lin(0xE46423)
    for x, y in ((6430, 788), (2711, 213), (5554, 581)):
        art.box((x, y, 0.06), (8.4, 2.44, 0.73), 0, SLATE)
        for s in (-1, 1):
            beam(art, (x - 4.5, y + s * 1.29, 0.67), (x + 3.81, y + s * 1.29, 0.67), 0.58, orange)
            beam(art, (x + 3.81, y + s * 1.29, 0.67), (x + 5.43, y, 1.12), 0.58, orange)
            art.box((x - 4.6, y + s * 0.7, 0), (0.8, 0.71, 1.43), 0, INK)
            beam(art, (x - 4.41, y + s * 1.22, 0.88), (x - 4.41, y + s * 1.22, 2.61), 0.09, STEEL)
            panel(
                art,
                (
                    (x - 2, y + s, 0.13),
                    (x - 16, y + s * 4, 0.1),
                    (x - 25, y + s * 8, 0.1),
                    (x - 7, y + s * 4, 0.1),
                ),
                IVORY,
            )
            for j in range(5):
                art.tube((x - 3.25 + j * 1.38, y + s * 0.56, 0.74), 0.27, 0.28, 0.66, INK, RED, 6, INK)
                blob(art, (x - 3.25 + j * 1.38, y + s * 0.56, 1.55), (0.19, 0.22, 0.21), POST, 5)
        beam(art, (x - 4.41, y - 1.22, 2.61), (x - 4.41, y + 1.22, 2.61), 0.12, STEEL)


def turned(at, h, a):
    cs, sn = math.cos(a), math.sin(a)
    return lambda u, v, w: at(cs * u - sn * v, sn * u + cs * v, w), h + a


def farm(k, art, mats):
    at, h = site(k, 7888, -27)
    art.box(at(0, 0, -3), (32, 12, 9.12), h, CHALK)
    roof(art, mats, at, 32, 12.23, 6, 4, 2.8)
    for side in (-1, 1):
        picture(
            mats["SussexFlint"],
            [at(u, 6.04 * side, z) for u, z in ((-16, -1.1), (16, -1.1), (16, 6), (-16, 6))],
            ((0, 0), (8, 0), (8, 2), (0, 2)),
        )
        art.box(at(side * 8, 6.10, -0.4), (4.91, 0.15, 5.82), h, INK)
        for u in range(-15, 16, 2):
            if 5 < abs(u) < 11:
                continue
            for z in (2.7, 4.39):
                art.box(at(u, 6.15, z), (0.23, 0.1, 0.22), h, POST)
    at, h = site(k, 7874, -7.1)
    field_gate(art, at, h, 5.83)
    for i in (-1, 1):
        for j in range(6):
            centre = 7874 + i * (5 + j * 4)
            p, bearing = site(k, centre, -7.1)
            flintwall(art, mats, p, bearing, 4.15, 1.34)
    for i in range(5):
        at, h = site(k, 8004 + i * 12, -22)
        art.box(at(0, 0, -4), (11, 7.45, 9.1), h, CHALK)
        roof(art, mats, at, 11, 7.45, 5.1, 3.32, 2.79, TILE)
        for j in (-1, 0, 1):
            window(art, at, h, j * 3.41, 3.78, 2.93)
        stack(art, shifted(at, 4, 0), h, 7.69, BRICK)


def tiger(k, art, mats):
    # The terrace turns across the village green, half-hip on the white
    # section and dormers continuing down the flint section.
    at, h = turned(*site(k, 9654, -28), 0.77)
    for side in (-1, 1):
        u = side * 11.82
        p = shifted(at, u, 0)
        art.box(p(0, 0, -5), (23.64, 8.71, 10.14), h, IVORY if side > 0 else CHALK)
        roof(art, mats, p, 23.6, 8.9, 5.12, 3.61, 2.15, TILE)
        if side < 0:
            picture(
                mats["SussexFlint"],
                [p(x, 4.38, z) for x, z in ((-11.8, -0.1), (11.8, -0.1), (11.8, 5.14), (-11.8, 5.14))],
                ((0, 0), (9, 0), (9, 2), (0, 2)),
            )
        for x in (-8.54, 7):
            stack(art, shifted(p, x, 0), h, 8.57, CHALK)
        for j in range(6):
            x = j * 3.92 - 9.8
            if side < 0:
                art.box(p(x, 3.44, 4.81), (2.04, 1.84, 1.66), h, PLASTER)
                art.roof(p(x, 3.44, 6.46), 1.87, 1.91, 0.73, h + math.pi / 2, SLATE)
                window(art, p, h, x, 4.4, 5.11, 1.45, 0.98)
            elif j != 3:
                window(art, p, h, x, 4.42, 3.02, 1.21, 1.57)
                art.box(p(x, 4.67, 2.81), (1.56, 0.35, 0.32), h, INK)
                for n in range(-2, 3):
                    blob(
                        art,
                        p(x + 0.25 * n, 4.71, 3.14),
                        (0.2, 0.19, 0.22),
                        RED if (j + n) % 3 else DARK_LEAF,
                        5,
                    )
            if j != 3:
                window(art, p, h, x, 4.43, 0.67, 1.58, 1.48)
            else:
                art.box(p(x, 4.51, 0), (1.76, 0.14, 2.41), h, INK)
                art.box(p(x, 4.62, 0), (1.46, 0.12, 2.23), h, PLASTER)
                for t in (-0.31, 0.31):
                    art.box(p(x + t, 4.7, 1.19), (0.46, 0.08, 0.87), h, GLASS)
        if side > 0:
            art.box(p(1.93, 4.51, 3.02), (3.29, 0.37, 1.6), h, lin(0x264E40))
            blob(art, p(1.83, 4.81, 3.77), (0.94, 0.21, 0.37), lin(0xED9B3C))
            blob(art, p(2.48, 4.86, 3.92), (0.35, 0.25, 0.38), GOLD)
            for j in range(5):
                art.box(p(1.23 + j * 0.24, 5, 3.62), (0.078, 0.052, 0.43 - 0.046 * j), h, POST)
            for i in range(36):
                x = i * 0.64 - 11.45
                z = 2.68 + 0.17 * math.cos(i * math.tau / 12)
                panel(
                    art,
                    [p(x + a, 4.84, z + b) for a, b in ((0, 0), (0.46, 0), (0.23, -0.41))],
                    (RED, IVORY, lin(0x203D70))[i % 3],
                )
    for u, v in ((2, 8), (9, 7), (15, 8), (21, 8), (1, 13), (10, 12)):
        x, y, z = at(u, v, 0)
        p = shifted(at, u, v, land_height(x, y) - z)
        for x in (-0.82, 0.82):
            for s in (-1, 1):
                beam(art, p(x, 0.67 * s, 0), p(x, -0.43 * s, 0.85), 0.124, POST)
        for s in (-1, 1):
            art.box(p(0, s * 0.78, 0.45), (2.31, 0.29, 0.10), h, OAK)
        art.box(p(0, 0, 0.81), (2.36, 0.85, 0.11), h, OAK)
        if u in (2, 15):
            art.tube(p(0, 0, 0.92), 0.052, 0.052, 1.8, IVORY, OAK, 6)
            art.tube(p(0, 0, 2.59), 1.66, 0.1, 0.67, lin(0x953B2A), RED, 10, RED)
    at, h = site(k, 9634, -6.29)
    art.box(at(0, 0, -0.26), (0.16, 0.16, 3.19), h, PLASTER)
    art.tube(at(0, 0, 2.92), 0.158, 0.066, 0.18, INK, INK, 8, INK)
    for v, w in ((-0.56, 2.45), (0.56, 2.45), (0.56, 1.85)):
        art.box(at(0, v, w), (0.113, 1.05, 0.337), h, PLASTER)
        for i in range(7):
            art.box(at(-0.064, v - 0.337 + 0.1 * i, w + 0.11), (0.04, 0.064, 0.126), h, INK)


def friston(k, art, mats):
    at, h = turned(*site(k, 10568, -35), 0.42)
    art.box(at(0, 0, -4), (22.3, 9, 10.46), h, CHALK)
    roof(art, mats, at, 22.3, 9.1, 6.45, 4.88, 0, TILE)
    for s in (-1, 1):
        panel(art, [at(11.15 * s, a * s, b) for a, b in ((-4.5, 6.45), (4.5, 6.45), (0, 11.34))], CHALK)
        for u in (-9.1, -6.81, -4.03, 4.03, 6.81, 9.1):
            art.box(at(u, s * 4.59, 1.44), (1.04, 0.25, 2.89), h, GLASS)
            panel(
                art, (at(u - 0.52, s * 4.71, 4.33), at(u + 0.52, s * 4.71, 4.33), at(u, s * 4.71, 5.46)), GLASS
            )
            art.box(at(u, s * 4.77, 1.43), (0.096, 0.1, 3.41), h, CHALK)
        for u in (-10.3, -1.2, 10.3):
            art.box(at(u, 4.93 * s, -2), (0.96, 1.11, 6.39), h, PLASTER)
    art.box(at(7.3, 0, 8), (4.19, 4.15, 5.04), h, POST)
    art.tube(at(7.3, 0, 12.99), 3.2, 0.11, 2.33, TILE, BRICK, 8, SLATE)
    art.tube(at(7.3, 0, 15.11), 0.08, 0.042, 2.1, INK, INK, 6)
    art.box(at(0, 6.2, -1.37), (4.4, 3.7, 4.86), h, PLASTER)
    art.roof(at(0, 6.2, 3.46), 4, 4.41, 2.36, h + math.pi / 2, TILE)
    art.box(at(0, 8.11, 0), (1.81, 0.09, 2.82), h, POST)
    # The small dew pond and reed clumps sit between church and lane.
    p, h = site(k, 10530, -16)
    for i in range(24):

        def rim(j):
            a = j * math.tau / 24
            return p(12.83 * math.cos(a), 8.49 * math.sin(a), 0.22)

        a = rim(i)
        b = rim(i + 1)
        panel(art, (p(0, 0, 0.22), a, b), lin(0x59878E))
        panel(art, (a, b, (b[0], b[1], b[2] - 4), (a[0], a[1], a[2] - 4)), DARK_LEAF)
        if i > 9:
            blob(art, a, (1.62, 0.71, 0.57), GRASS)
    for d in (10503, 10514, 10585, 10598):
        ash(art, *pos(d, -24)[:2], 1.85, False)


def pasture(k, art, mats):
    rng = k.rng
    for start, end, side in (
        (0, 110, 1),
        (78, 115, -1),
        (187, 227, -1),
        (2436, 2538, 1),
        (2575, 2620, -1),
        (5345, 5449, -1),
        (6203, 6310, 1),
        (6336, 6375, -1),
        (9586, 9622, 1),
        (9670, 9750, -1),
        (274, 668, -1),
        (1140, 1630, 1),
        (1810, 2375, -1),
        (2700, 3345, 1),
        (3510, 4320, -1),
        (4490, 4900, 1),
        (5090, 5320, 1),
        (5590, 6140, 1),
        (6440, 6920, 1),
        (7130, 7750, -1),
        (8160, 9280, 1),
        (9360, 9570, -1),
        (9740, 10130, 1),
        (10740, 11160, -1),
        (11460, 11800, 1),
        (12120, 12497, -1),
    ):
        off = side * 5.62
        for d in range(start, end, 6):
            at, h = site(k, d, off)
            art.box(at(0, 0, -0.59), (0.143, 0.162, 1.76), h, POST)
            if d + 6 >= end:
                continue
            if (d - start) % 252 == 54:
                p, angle = site(k, d + 3, off)
                field_gate(art, p, angle, 5.79)
            else:
                there, _ = site(k, d + 6, off)
                for up in (0.34, 0.84):
                    beam(art, at(0, 0, up), there(0, 0, up), 0.027, LEAD)
    for start, end, side in (
        (308, 706, 1),
        (1450, 2380, -1),
        (2664, 4114, 1),
        (4210, 5260, -1),
        (5680, 6200, 1),
        (8430, 9330, -1),
        (9730, 10510, 1),
        (10830, 11880, -1),
    ):
        for d in range(start, end, 4):
            for v in (0, 1.29):
                corners = []
                for q, u in ((d, -0.33), (d + 4, -0.33), (d + 4, 0.33), (d, 0.33)):
                    x, y, _ = pos(q, side * (11 + 3 * math.sin(q / 95) + v + u))
                    corners.append((x, y, land_height(x, y) + 0.16))
                panel(art, corners if side > 0 else corners[::-1], CHALK)
    for d in range(10192, 10487, 4):
        flintwall(art, mats, *site(k, d, 5.3), 4.16)
    for d in range(286, 12465, 113):
        if (
            700 < d < 1120
            or 5200 < d < 5730
            or 6200 < d < 6660
            or 9450 < d < 9810
            or 10495 < d < 10615
            or 11700 < d < 12130
        ):
            continue
        frequency = 3 if d > 6700 else 1
        for _ in range(frequency):
            x, y, _ = pos(d + rng.uniform(-27, 27), rng.choice((-1, 1)) * rng.uniform(11, 43))
            if y < lip(x) + 5:
                continue
            ash(art, x, y, rng.uniform(0.83, 1.64), d < 6700 or rng.random() < 0.4)
    for d in range(10, 12467, 7):
        if (
            92 < d < 170
            or 880 < d < 1016
            or 5400 < d < 5550
            or 6270 < d < 6360
            or 9560 < d < 9670
            or 10500 < d < 10598
            or 11910 < d < 12044
        ):
            continue
        for side in (-1, 1):
            x, y, _ = pos(d + rng.uniform(-3, 3), side * rng.uniform(5.1, 15))
            if y < lip(x) + 2:
                continue
            z = land_height(x, y)
            w = rng.uniform(0.62, 1.84)
            ht = rng.uniform(0.49, 1.29)
            for h in (0.31, 1.95):
                a, b = w * math.cos(h), w * math.sin(h)
                picture(
                    mats["DownlandGorse"],
                    [
                        (x - a, y - b, z - 0.19),
                        (x + a, y + b, z - 0.19),
                        (x + a, y + b, z + ht),
                        (x - a, y - b, z + ht),
                    ],
                    UV,
                )
            if d % 35 == 10:
                blob(art, (x, y, z + 0.41), (1.66, 1.28, ht), DARK_LEAF)
                for j in range(7):
                    u, v = x + 1.21 * math.cos(j), y + 0.98 * math.sin(j)
                    r = rng.uniform(0.09, 0.21)
                    panel(art, ((u - r, v, z + ht), (u + r, v, z + ht), (u, v + 0.14, z + ht + 0.24)), GOLD)
    for d in (91, 712, 1204, 1741, 2320, 2561, 3855, 5337, 5660, 6042, 9632, 10477, 12028):
        at, h = site(k, d, 4.95)
        art.box(at(0, 0, -0.34), (0.18, 0.19, 2.75), h, OAK)
        for j in range(3):
            wing, angle = turned(at, h, j * math.pi / 2)
            art.box(wing(0.52, 0, 2.17 - 0.22 * j), (1.12, 0.146, 0.196), angle, POST)
            art.box(wing(0.72, 0, 2.26 - 0.22 * j), (0.31, 0.16, 0.063), angle, CHALK)
        art.box(at(0, 0, 1.36), (0.19, 0.21, 0.15), h, GOLD)
    for j, (d, off) in enumerate(((126, -5.8), (6306, -5.17), (5468, 5.39), (906, 5.09))):
        at, h = site(k, d, off)
        for y in (-0.98, 0.98):
            art.box(at(0, y, -0.3), (0.16, 0.16, 2.11), h, POST)
        art.box(at(0, 0, 0.69), (0.166, 2.51, 1.26), h, OAK)
        u = j % 2 * 0.5
        v = 0.5 - j // 2 * 0.5
        picture(
            mats["DownsWaymarks"],
            [at(-0.09, s, z) for s, z in ((1.21, 0.74), (-1.21, 0.74), (-1.21, 1.9), (1.21, 1.9))],
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )


def rambler(art, at, h, coat, i):
    # Alternating boots and a forward plant of the walking pole.
    skin = lin((0xEEC19F, 0x8D593E, 0xCC8F63)[i % 3])
    pack = lin(0x1C4D57) if i % 2 else lin(0x9E4025)
    for s in (-1, 1):
        u = s * (0.22 if i % 3 else -0.16)
        hip = at(0, s * 0.097, 0.94)
        knee = at(0.09 + 0.63 * u, s * 0.108, 0.55)
        foot = at(u, s * 0.124, 0.12)
        beam(art, hip, knee, 0.16, SLATE)
        beam(art, knee, foot, 0.114, INK)
        blob(art, at(u + 0.059, s * 0.124, 0.109), (0.176, 0.091, 0.107), POST, 6)
        arm = at(-u * 0.47, s * 0.214, 1.157)
        hand = at(-u + 0.104, s * 0.255, 1.013 + 0.036 * s)
        beam(art, at(0.059, s * 0.165, 1.415), arm, 0.113, coat)
        beam(art, arm, hand, 0.09, coat)
        blob(art, hand, (0.066, 0.066, 0.073), skin, 6)
        if s == 1:
            beam(art, hand, at(-u - 0.19, s * 0.288, 0.02), 0.023, STEEL)
    blob(art, at(0.04, 0, 1.205), (0.19, 0.233, 0.359), coat, 8)
    blob(art, at(0.103, 0, 1.606), (0.129, 0.115, 0.159), skin, 8)
    blob(art, at(0.085, 0, 1.689), (0.137, 0.127, 0.109), IVORY, 7)
    art.box(at(0.24, 0, 1.674), (0.123, 0.209, 0.023), h, IVORY)
    blob(art, at(-0.135, 0, 1.256), (0.13, 0.196, 0.278), pack)
    art.box(at(-0.249, 0, 1.201), (0.043, 0.26, 0.051), h, CHALK)


def visitors(k, art, mats):
    # Place pairs on the grassy verge, near the open-top sightseeing stop
    # and on the path to the decommissioned lantern.
    for i, (d, v, coat) in enumerate(
        (
            (110, 6.36, RED),
            (111, 7.18, STEEL),
            (2501, 8.6, GOLD),
            (2563, -5.3, RED),
            (5459, 6.38, GOLD),
            (5470, 5.43, lin(0x17696B)),
            (6299, -8.06, RED),
            (6301, -9.29, lin(0x1E536E)),
            (9646, -9.43, RED),
            (9647, -10.2, GOLD),
        )
    ):
        x, y, _ = pos(d, v)
        h = centre(d)[2] + (math.pi if i in (2, 3, 8, 9) else 0.08)
        z = land_height(x, y) - 0.038

        def at(u, v, w=0, x=x, y=y, z=z, h=h):
            return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), z + w

        rambler(art, at, h, coat, i)
    # A low wall and timber seat sit across the pond from the weatherboard bell turret.
    for d in range(10512, 10546, 4):
        x, y, _ = pos(d, -27)
        h = centre(d)[2]
        z = land_height(x, y)

        def wall(u, v, w=0, x=x, y=y, z=z, h=h):
            return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), z + w

        flintwall(art, mats, wall, h, 4.08, 0.84)
    p, h = site(k, 10527, -6.46)
    for s in (-1, 1):
        art.box(p(s * 0.79, 0, -0.64), (0.12, 0.496, 1.053), h, LEAD)
        art.box(p(s * 0.79, 0.2, 0), (0.092, 0.086, 0.985), h, LEAD)
    for j in range(4):
        art.box(p(0, -0.21 + j * 0.13, 0.42), (1.97, 0.113, 0.046), h, POST)
        art.box(p(0, 0.165, 0.57 + j * 0.11), (1.97, 0.047, 0.091), h, OAK)
    for d in (10511, 10515, 10519, 10535, 10539):
        at, h = site(k, d, -4.59)
        art.box(at(0, 0, -0.49), (0.14, 0.14, 1.22), h, PLASTER)
        art.box(at(0, 0, 0.67), (0.15, 0.15, 0.194), h, INK)


def landing(art):
    # A plank landing on the outside of the meander, with a bank-side
    # handrail and contrasting launches drawn up beyond the public edge.
    x = river_x(246) + river_width(246)
    for j in range(32):
        art.box((x + 0.2, 241.94 + j * 0.25, 5.96), (4.2, 0.241, 0.153), 0, POST if j % 3 else OAK)
    for side in (-1, 1):
        for y in (241.92, 245.85, 249.75):
            art.tube((x + side * 1.79, y, 4.82), 0.132, 0.122, 1.71, POST, OAK, 7, IVORY)
        beam(art, (x + side * 1.79, 241.95, 6.51), (x + side * 1.79, 249.75, 6.51), 0.068, OAK)
    for i, col in enumerate((RED, lin(0x117D97), GOLD)):
        x0 = x + 3.45 + i * 1.19
        y0 = 245 + i * 0.52
        z = land_height(x0, y0) + 0.2
        blob(art, (x0, y0, z), (0.42, 1.82, 0.24), col, 10)
        blob(art, (x0, y0, z + 0.18), (0.25, 0.61, 0.093), INK, 8)
        beam(art, (x0 - 0.81, y0 - 0.92, z + 0.23), (x0 + 0.81, y0 + 0.69, z + 0.32), 0.04, IVORY)
    # Broken reed screens mark the wet margin instead of a continuous hedge.
    for y in range(221, 279, 2):
        for s in (-1, 1):
            if s == 1 and 239 < y < 253:
                continue
            x0 = river_x(y) + s * (river_width(y) + 0.57)
            for i in range(6):
                h = 0.64 + 0.41 * math.cos(y + 1.93 * i)
                x = x0 + s * (i % 3) * 0.18
                yy = y + i * 0.21
                blade = ((x, yy, 5.63), (x + 0.1, yy + 0.15, 5.63), (x + 0.16, yy - 0.2, 5.73 + h))
                panel(art, blade, DARK_LEAF if i % 2 else GRASS)
                panel(art, blade[::-1], GRASS)


def scenery(k):
    art = Painted(k)
    mats = {
        key: pictured(k, key)
        for key in (
            "ChannelWater",
            "CuckmereRiver",
            "DownlandGorse",
            "CoastguardWhitewash",
            "SussexFlint",
            "FlintRoofs",
            "BelleToutGlass",
            "DownsWaymarks",
        )
    }
    channel(k, art, mats)
    cottages(k, art, mats)
    cuckmere(k, art, mats)
    birling(k, art, mats)
    lights(k, art, mats)
    farm(k, art, mats)
    tiger(k, art, mats)
    friston(k, art, mats)
    white_horse(art)
    pasture(k, art, mats)
    visitors(k, art, mats)
    landing(art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": True},
    "road_half_width": 3.55,
    "land": {"mid": 0x90A565},
    "haze": 0xB5D0DF,
    "sky": [0xD6E2E3, 0xB1D1DB, 0x97C1D4, 0x6CA7D4, 0x467AB6],
    "light": [0xFFF0CB, 1.60],
    "fill": [0xCEDFE3, 0xA9B194],
    "sun_altitude": 0.55,
    "sun_azimuth": 0.42,
}
