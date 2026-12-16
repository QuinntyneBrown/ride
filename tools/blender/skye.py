"""From Loch Harport to Glen Brittle, below the Red and Black Cuillin."""

import math
from itertools import pairwise
from random import Random

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 10),
    (420, 13),
    (860, 14),
    (1780, 24),
    (2300, 19),
    (2940, 76),
    (3630, 96),
    (3980, 101),
    (4700, 129),
    (5200, 144),
    (5750, 118),
    (6320, 92),
    (6880, 89),
    (7400, 105),
    (8110, 122),
    (8840, 111),
    (9480, 94),
    (10120, 71),
    (10800, 49),
    (11300, 36),
    (12140, 8),
    (12725, 5),
)
BAYS = (
    450,
    920,
    1650,
    2180,
    2580,
    3190,
    3510,
    3995,
    4380,
    4740,
    5120,
    5710,
    6240,
    6470,
    6880,
    7240,
    7680,
    8170,
    8580,
    8860,
    9220,
    9810,
    10310,
    10940,
    11570,
    11960,
)


def height(d):
    if d <= 0:
        return 10
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return 5


def bend(d):
    return (
        0.25 * math.sin(d / 490)
        + 0.21 * math.cos(d / 254)
        + 0.095 * math.sin(d / 83)
        + 0.35 * (smooth(1550, 2100, d) - smooth(3100, 3500, d))
        - 0.42 * (smooth(5540, 5880, d) - smooth(6750, 6940, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = bend(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": height(d),
                "h": h,
                "k": bend(d + 0.5) - bend(d - 0.5),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
        x += bc.STEP * math.cos(bend(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(bend(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


INK, CHARCOAL, SLATE, STEEL, CHALK, BONE, PEAT, WOOD, STONE, RED, BRASS, BLUE, PINE, GLASS = map(
    lin,
    (
        0x202833,
        0x30343D,
        0x505965,
        0x969FA2,
        0xEFEFE8,
        0xD1D2C5,
        0x43372E,
        0x886145,
        0x817D71,
        0xC44036,
        0xD49C52,
        0x245B84,
        0x334D3D,
        0x344C5A,
    ),
)
HARPORT = 7.4
BRITTLE = 2.6


def shade(c, f):
    return tuple(min(1, x * f) for x in c[:3]) + (1.0,)


def turnout(d):
    return max((1 - smooth(8, 25, abs(d - b)) for b in BAYS), default=0.0)


def road(r, st, length, col, bc):
    mat = bc.Builder("SkyeRoad", "terrain")
    mat.colours = []
    mat.uvs = []
    prev = None
    for i, p in enumerate(r.s):
        d = p["d"]
        row = []
        for s in (-1, 1):
            width = 2.24 + 0.11 * math.sin(d / 15 + s) + (0.0 if s < 0 else 2.5 * turnout(d))
            row.append((r.at(i, s * width), (s * width, d)))
        if prev:
            a, b, c, e = prev[0], row[0], row[1], prev[1]
            picture(mat, (a[0], b[0], c[0], e[0]), (a[1], b[1], c[1], e[1]))
        prev = row
    mat.build(col)


def shore(d, side):
    if side > 0 and d < 2480:
        return HARPORT, 1 - smooth(2060, 2480, d)
    if side < 0 and d > 11460:
        return BRITTLE, smooth(11460, 12085, d)
    return 0, 0


def ground(d, side):
    z = height(d)
    r = abs(side)
    large = smooth(7, 92, r)
    open_glen = smooth(260, 520, d) * (1 - smooth(11720, 12150, d))
    # Keep the grass just below the bitumen, including the single-track passing bays.
    z += smooth(4.9, 26, r) * (0.4 * math.sin(d / 19 + side * 0.23) + 0.36 * math.cos(d / 38)) * open_glen
    z += large * (0.10 * r + 6 * math.sin(d / 64 + side * 0.017) + 3 * math.sin(d / 27 + side * 0.051))
    z += smooth(110, 480, r) * (34 * math.sin(d / 244 - side * 0.0025) + 27 * math.cos(d / 114 + side * 0.012))
    z -= 2.95 * (1 - smooth(7, 27, abs(d - 6332))) * smooth(3, 9, -side)
    z -= 2.1 * (1 - smooth(6, 14, abs(d - 10512))) * smooth(2.5, 8, r)
    water, coast = shore(d, side)
    if coast:
        # Compress the shore below the distillery and pull the strand out at low tide.
        edge = (
            (14 + 3 * math.sin(d * 0.037) if d < 490 else 33 + 6 * math.sin(d / 74))
            if side > 0
            else 30 + 5 * math.cos(d / 51)
        )
        if side < 0:
            beach = water + 1.14 - 0.073 * (r - 12)
            bank = min(z, beach)
        else:
            bank = water + 0.6
        z += (bank - z) * coast * smooth(4.67, 12.8 if side < 0 else edge - 7, r)
        z -= coast * 3.5 * smooth(edge - 6, edge + 11, r)
        if side > 0:
            z += coast * smooth(296, 640, r) * (67 + 32 * math.cos(d / 192) + 17 * math.sin(d / 57))
    return z - 0.12


def land(r, col, theme, bc):
    b = bc.Builder("SkyeMoor", "terrain")
    b.colours = []
    b.uvs = []
    # Ease out the road normal before it can fold the outer slopes across a hairpin.
    offsets = (
        -1640,
        -910,
        -580,
        -365,
        -235,
        -161,
        -116,
        -81,
        -57,
        -40,
        -30,
        -21,
        -15,
        -10,
        -7,
        -5,
        -2,
        0,
        2,
        5,
        7,
        10,
        15,
        21,
        30,
        40,
        57,
        81,
        116,
        161,
        235,
        365,
        580,
        910,
        1640,
    )
    last = None
    for i, p in enumerate(r.s):
        d = p["d"]
        if i % 3 and not (d < 260 or 6230 < d < 6400 or 10450 < d < 10570 or 11950 < d < 12500):
            continue
        line = []
        for v in offsets:
            h = p["h"] * (1 - smooth(50, 235, abs(v)))
            x = p["x"] - v * math.sin(h)
            y = p["y"] + v * math.cos(h)
            z = ground(d, v)
            # The shader uses the first coordinate for exposure and the second for wet shingle.
            brightness = (
                0.79
                + 0.14 * math.sin(d / 61 + v / 33)
                + 0.1 * math.cos(d / 27 - v / 58)
                + 0.28 * smooth(60, 200, abs(v))
            )
            water, coast = shore(d, v)
            beach = coast * (1 - smooth(water + 0.46, water + 1.46, z))
            if abs(v) < 3:
                brightness *= 0.75
            line.append(((x, y, z), (brightness, beach)))
        if last:
            for a, c, e, f in zip(last, last[1:], line[1:], line):
                picture(b, (a[0], f[0], e[0], c[0]), (a[1], f[1], e[1], c[1]))
        last = line

    def height_at(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        return ground(p["d"], v)

    return b.build(col), height_at


def ridges(k):
    # A continuous mountain chain beyond each valley. The cuts in the original
    # photograph end below the foreground spurs instead of at the skyline.
    black = pictured(k, "BlackCuillin")
    red = pictured(k, "RedCuillin")
    harport = pictured(k, "HarportRelief")

    def chain(mesh, d, v, width, depth, base, high, lo, hi):
        cx, cy, _ = k.road.pos(d, v)
        direction = 1 if v > 0 else -1
        last = None
        for i in range(81):
            t = i / 80
            u = lo + (hi - lo) * t
            row = []
            for level in (0, 0.19, 0.47, 0.75, 1):
                valley = math.sin(u * 26 + 0.8) * 0.48 + math.sin(u * 67) * 0.21 + math.sin(u * 11)
                rib = depth * ((1 - level) * (0.76 + 0.18 * valley) - 0.13 * valley)
                arch = smooth(0, 0.22, t) * smooth(0, 0.22, 1 - t)
                crest = high * arch
                # Long, raking spurs bend down into the pasture in front of the peaks.
                x = cx + (t - 0.5) * width * direction
                y = cy + direction * (0.08 * width * abs(t - 0.5) - rib)
                z = base + crest * level + crest * 0.04 * valley * math.sin(level * math.pi)
                row.append(((x, y, z), (u, level)))
            if last:
                for a, b, c, e in zip(last, row, row[1:], last[1:]):
                    picture(mesh, (a[0], b[0], c[0], e[0]), (a[1], b[1], c[1], e[1]))
            last = row

    # The Skye ridges run along the glen. Their own rock and grass overlap at the foot.
    chain(red, 4670, -754, 2630, 193, -54, 493, 0.01, 0.98)
    chain(black, 6870, -822, 3110, 203, -39, 470, 0.11, 0.98)
    chain(black, 10560, 836, 2400, 210, -97, 563, 0.26, 0.91)
    chain(black, 1800, 1240, 4580, 320, -110, 560, 0.02, 0.98)
    chain(black, 6980, 970, 4080, 265, -100, 746, 0.055, 0.93)
    chain(black, 9030, 920, 2810, 242, -65, 609, 0.03, 0.98)
    chain(black, 11880, 1030, 3460, 230, -45, 541, 0.04, 0.97)
    # Cropped grass and heather on a real, undulating far bank. No sky or
    # baked-in second water line from the reference panorama.
    last = None
    for i in range(137):
        t = i / 136
        x = -990 + t * 4920
        level = 77 + 26 * math.sin(t * 19) + 21 * math.cos(t * 38) + 5 * math.sin(t * 63)
        row = []
        for j in range(6):
            w = j / 5
            p = x, 813 + 43 * math.cos(t * 18) + 215 * w, 3 + level * w
            row.append((p, (0.02 + t * 0.73, 0.531 + 0.125 * w)))
        if last:
            for a, b, c, e in zip(last, row, row[1:], last[1:]):
                picture(harport, (a[0], b[0], c[0], e[0]), (a[1], b[1], c[1], e[1]))
        last = row


def crag(art, c, size, rng):
    x, y, z = c
    a, b, h = size
    rock = lin(rng.choice((0x535651, 0x605A51, 0x505258, 0x494847)))
    moss = lin(rng.choice((0x7B8051, 0x8C804B, 0x778261, 0x737167)))
    angle = rng.uniform(0, 0.8)
    last = None
    for r, up in ((1, -0.36), (0.92, 0.47), (0.59, 0.75)):
        ring = []
        for i in range(6):
            theta = math.tau * i / 6 + angle
            scale = r * rng.uniform(0.79, 1.17)
            ring.append(
                (
                    x + a * (math.cos(theta) * scale + up * 0.28),
                    y + b * math.sin(theta) * scale,
                    z + h * (up + rng.uniform(-0.16, 0.18)),
                )
            )
        if last:
            for i in range(6):
                j = (i + 1) % 6
                f = 0.8 + 0.19 * math.sin(i + angle)
                art.face(
                    (last[i], last[j], ring[j], ring[i]),
                    (shade(rock, f * 0.55),) * 2 + (shade(rock, f * 1.27),) * 2,
                )
        last = ring
    for i in range(6):
        art.face((last[i], last[(i + 1) % 6], (x + 0.22 * a, y, z + 0.9 * h)), (rock, moss, shade(moss, 1.12)))


def spruce(art, c, size, rng):
    x, y, z = c
    tone = lin(rng.choice((0x223B36, 0x2F4937, 0x384C39, 0x233532, 0x40543A)))
    art.tube((x, y, z - 0.87), 0.019 * size, 0.01 * size, size * 0.67, PEAT, WOOD, 5)
    turn = rng.uniform(0, 1)
    for j in range(4):
        z0 = z + size * (0.14 + 0.17 * j)
        ring = []
        for n in range(8):
            a = n * math.pi / 4 + turn + j * 1.1
            w = size * (0.229 - 0.033 * j) * rng.uniform(0.74, 1.17)
            ring.append((x + w * math.cos(a), y + w * math.sin(a), z0 + size * rng.uniform(-0.06, 0.05)))
        for i, p in enumerate(ring):
            art.face(
                (p, ring[(i + 1) % 8], (x, y, z0 + size * (0.51 - 0.05 * j))),
                (shade(tone, 0.72), shade(tone, 0.82), shade(tone, 1.7)),
            )


def moor(k, art):
    rng = Random(2211)
    # Hummocks, rock outcrops and gaps in the tree line keep parallax through empty stretches.
    for d in range(300, 12450, 39):
        side = rng.choice((-1, 1))
        if shore(d, side)[1] > 0.12 or 6220 < d < 6420 or 10300 < d < 10800 or 11420 < d < 11600:
            continue
        for n in range(4):
            off = side * rng.uniform(16, 68)
            x, y, _ = k.road.pos(d + n * 8, off)
            crag(art, (x, y, ground(d + n * 8, off) - 1), (9, 6, rng.uniform(1.9, 8)), rng)
    for start, end, side in (
        (210, 380, -1),
        (1320, 1520, -1),
        (3490, 3590, 1),
        (4740, 4820, -1),
        (5160, 5520, 1),
        (5490, 5770, -1),
        (5800, 6110, 1),
        (6170, 6320, 1),
        (6580, 6850, -1),
        (6870, 7250, 1),
        (7670, 8010, -1),
        (8190, 8430, 1),
        (8570, 8820, -1),
        (8878, 8970, 1),
        (9270, 9560, 1),
        (9820, 10360, -1),
        (10410, 10470, 1),
        (10630, 10810, 1),
        (11140, 11210, -1),
        (11440, 11480, 1),
        (12220, 12290, 1),
    ):
        for d in range(start, end, 6):
            for row in range(3):
                v = side * (rng.uniform(7.8, 14) + row * 11 + math.sin(d * 0.04) * 1.8)
                dist = d + rng.uniform(-3, 3)
                x, y, _ = k.road.pos(dist, v)
                spruce(art, (x, y, ground(dist, v)), rng.uniform(5.5, 12.3) + row, rng)
    # Drop the stock fence at unfenced grazing bays. Move it out at passing places.
    for start, end, side in (
        (340, 665, -1),
        (850, 1000, 1),
        (1594, 1805, -1),
        (2320, 2990, 1),
        (3150, 3890, -1),
        (3750, 3967, 1),
        (4032, 4100, 1),
        (3965, 4480, -1),
        (4870, 5240, 1),
        (5740, 5990, -1),
        (6110, 6270, 1),
        (6480, 6610, -1),
        (7170, 7560, 1),
        (8110, 8290, -1),
        (8660, 8950, -1),
        (9240, 9470, 1),
        (9590, 10080, -1),
        (10300, 10410, 1),
        (10910, 11270, -1),
        (11610, 12100, 1),
    ):
        prev = None
        for d in range(start, end, 5):
            if start == 3965 and d < 4035:
                continue
            v = side * (4.4 + 2.1 * turnout(d) + 0.35 * math.sin(d * 0.045))
            x, y, _ = k.road.pos(d, v)
            z = ground(d, v)
            art.box((x, y, z - 0.18), (0.115, 0.13, 1.28), bend(d), shade(WOOD, rng.uniform(0.68, 1.3)))
            if prev:
                for rise in (0.33, 0.67, 0.98):
                    beam(art, (prev[0], prev[1], prev[2] + rise), (x, y, z + rise), 0.023, SLATE)
            prev = x, y, z


def plaque(signs, cell, centre, across, high, h=0):
    # The first cell is a diamond on its point. The other nine are signboards.
    u = cell % 2 * 0.5
    v = 1 - (cell // 2 + 1) * 0.2
    x, y, z = centre
    u_span, v_span = across
    dx = u_span * math.cos(h) - v_span * math.sin(h)
    dy = u_span * math.sin(h) + v_span * math.cos(h)
    coords = ((u + 0.002, v + 0.002), (u + 0.498, v + 0.002), (u + 0.498, v + 0.198), (u + 0.002, v + 0.198))
    picture(
        signs,
        ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + high), (x - dx, y - dy, z + high)),
        coords,
    )


def board(k, art, signs, d, offset, cell, width, high, up, turn=0):
    corner, h = site(k, d, offset)
    h += turn
    x, y, z = corner(0, 0, ground(d, offset) - height(d))
    c, s = math.cos(h), math.sin(h)
    for f in (-0.36, 0.36):
        art.box((x - f * width * s, y + f * width * c, z - 0.3), (0.12, 0.12, up + high + 0.32), h, WOOD)
    art.box((x - 0.09 * c, y - 0.09 * s, z + up), (0.07, width + 0.08, high + 0.08), h, PEAT)
    plaque(signs, cell, (x - 0.135 * c, y - 0.135 * s, z + up + 0.04), (s * width / 2, -c * width / 2), high)


def croft(k, art, d, side, inn=False):
    at, h = site(k, d, side)
    z = ground(d, side) - height(d)
    w, top = (15, 4.7) if inn else (10, 3.12)
    face = -math.copysign(1, side)
    art.box(at(0, 0, z - 1), (w, 6, top + 1), h, CHALK)
    art.roof(at(0, 0, z + top), w, 6, 2.77, h, CHARCOAL)
    for s in (-1, 1):
        u = s * (w * 0.5 - 0.5)
        art.box(at(u, 0, z + top), (0.76, 1, 3.9), h, BONE)
        for v in (-0.25, 0.25):
            art.tube(at(u, v, z + top + 3.89), 0.15, 0.16, 0.45, PEAT, RED, 8, INK)
        art.box(at(u, 0.01, z + top - 1.8), (0.9, 1.2, 1.8), h, CHALK)
        # Keep the gable white, with two matching sash windows and a slate verge.
        face_x = s * (w * 0.5 + 0.364)
        art.face(
            (at(face_x, -3.28, z + top), at(face_x, 3.28, z + top), at(face_x, 0, z + top + 2.68)), (BONE,) * 3
        )
        for v in (-1.42, 1.42):
            art.box(at(u + s * 0.52, v, z + 0.82), (0.11, 1.08, 1.47), h, GLASS)
            art.box(at(u + s * 0.61, v, z + 0.82), (0.09, 0.065, 1.48), h, BONE)
            art.box(at(u + s * 0.59, v, z + 1.53), (0.09, 1.12, 0.075), h, BONE)
            art.box(at(u + s * 0.61, v, z + 0.75), (0.31, 1.22, 0.12), h, SLATE)
            art.box(at(face_x + s * 0.06, v * 0.6, z + top + 0.21), (0.087, 0.68, 0.89), h, SLATE)
        art.box(at(u, 3.12 * face, z), (0.1, 0.12, top), h, INK)
        for j in range(1, 3 if inn else 2):
            a = s * w * j * 0.206
            art.box(at(a, 3.05 * face, z + 0.88), (1.16, 0.08, 1.42), h, GLASS)
            art.box(at(a, 3.15 * face, z + 0.78), (1.36, 0.32, 0.12), h, RED if inn else STONE)
            for height_ in (1.58, 2.31):
                art.box(at(a, 3.11 * face, z + height_), (1.2, 0.095, 0.07), h, BONE)
            art.box(at(a, 3.12 * face, z + 0.9), (0.065, 0.06, 1.45), h, BONE)
            if inn:
                art.box(at(a, face * 2.32, z + 3.46), (1.72, 1.59, 2.13), h, BONE)
                art.roof(at(a, face * 2.32, z + 5.59), 1.68, 1.51, 0.69, h + math.pi * 0.5, SLATE)
                art.box(at(a, face * 3.16, z + 3.76), (1.26, 0.12, 1.59), h, GLASS)
                art.box(at(a, face * 3.24, z + 3.75), (0.084, 0.07, 1.62), h, CHALK)
    art.box(at(0, 3.11 * face, z), (1.47, 0.24, 2.44), h, RED if inn else PINE)
    art.box(at(0, 3.24 * face, z + 1.25), (1, 0.04, 0.96), h, GLASS)
    art.box(at(0, 3.41 * face, z - 0.38), (2.45, 1.1, 0.56), h, STONE)
    art.box(at(0, 3.5 * face, z + 2.48), (2.33, 1.41, 0.21), h, SLATE)


def village(k, art, signs):
    # Long sea-facing bond store, with end gables set back behind the still house.
    at, h = site(k, 133, -11)
    art.box(at(0, 0, -1), (39, 12, 8.7), h, CHALK)
    art.roof(at(0, 0, 7.7), 39, 12, 2.4, h, SLATE)
    art.box(at(0, 6.04, 7.47), (39.4, 0.34, 0.27), h, INK)
    for u in (-19, -9, 9, 19):
        art.box(at(u, 6.12, -0.53), (0.19, 0.23, 8.17), h, INK)
    for i in range(8):
        u = 4.68 * (i - 3.5)
        art.box(at(u, 6.06, 1.73), (0.83, 0.11, 1.83), h, CHARCOAL)
        art.box(at(u, 6.14, 1.61), (1.1, 0.32, 0.13), h, SLATE)
        for j in (-1, 0, 1):
            art.box(at(u + 0.22 * j, 6.138, 1.7), (0.037, 0.053, 1.85), h, INK)
    plaque(signs, 1, at(0, 6.15, 4.25), (-8, 0), 2.63, h)
    plaque(signs, 1, at(-19.62, 0, 3.87), (0, -4.85), 1.86, h)
    for u in (-14, 0, 14):
        art.box(at(u, -22, -1), (13.5, 24, 9.8), h, BONE)
        art.roof(at(u, -22, 8.8), 24, 13.5, 3.4, h + math.pi / 2, SLATE)
        for n in (-1, 1):
            art.tube(at(u, -22 + n * 6, 11.4), 0.77, 0.64, 1.83, INK, SLATE, 8)
            art.tube(at(u, -22 + n * 6, 13.22), 1.09, 0.47, 0.81, SLATE, INK, 8, INK)
    art.tube(at(13, -8), 1.09, 0.72, 20, STEEL, CHALK, 13)
    art.tube(at(13, -8, 20), 0.79, 0.77, 2.1, INK, CHARCOAL, 13, INK)
    for u in (23.8, 30.3):
        art.tube(at(u, -7, -0.4), 2.91, 2.9, 8.7, SLATE, STEEL, 16)
        art.tube(at(u, -7, 8.3), 3, 0.21, 1.29, STEEL, BONE, 16)
    # Water's edge and two weathered steel rails.
    # A hardstanding between still house and road, with a low wall at the entrance.
    art.box(at(-21, -3, -0.51), (2.7, 15, 0.51), h, STONE)
    for v in (-4.2, 2.4):
        art.box(at(-22, v, -0.83), (0.7, 6.2, 1.71), h, STONE)
        art.box(at(-22, v, 0.88), (0.84, 6.31, 0.16), h, BONE)
    prev = None
    for d in range(39, 163, 3):
        edge, h = site(k, d, 3.44)
        art.box(edge(0, 0, -1.4), (0.106, 0.13, 2.51), h, PEAT)
        if prev:
            for z in (0.49, 1.04):
                beam(art, prev(0, 0, z), edge(0, 0, z), 0.072, WOOD)
            beam(art, prev(0, 0, -0.25), edge(0, 0, -0.25), 0.73, STONE)
        prev = edge
    croft(k, art, 171, -9, True)
    at, h = site(k, 171, -9)
    plaque(signs, 2, at(0, 3.146, 2.76), (-2.86, 0), 0.98, h)
    art.box(at(-6.3, 4.2, 3.71), (0.12, 2.38, 0.14), h, INK)
    plaque(signs, 2, at(-6.37, 4.46, 2.59), (0, -0.95), 0.99, h)
    for u in (-1.32, 1.32):
        art.box(at(u, 3.44, 1.7), (0.26, 0.27, 0.52), h, BRASS)
        art.roof(at(u, 3.44, 2.22), 0.18, 0.16, 0.2, h, INK)
    at, h = site(k, 173, 7)
    art.box(at(0, 0, -3.2), (8, 4, 6.21), h, CHARCOAL)
    for i in range(-19, 20):
        art.box(at(i * 0.197, -2.02, -0.17), (0.105, 0.063, 3.18), h, SLATE)
    art.box(at(0, 0, 3), (8.39, 4.75, 0.21), h, INK)
    art.box(at(0, -2.15, 0.87), (6.25, 0.16, 1.27), h, INK)
    art.box(at(0, -2.49, 0.92), (6.77, 0.87, 0.16), h, BRASS)
    for u in (-3, 0, 3):
        art.box(at(u, -2.23, 0.97), (0.11, 0.17, 1.46), h, BRASS)
    plaque(signs, 3, at(0, -2.22, 2.19), (4, 0), 0.81, h)
    for d, v in (
        (83, -10),
        (191, -9),
        (223, -13),
        (236, -12),
        (273, -13),
        (411, -9),
        (895, -13),
        (1231, -25),
        (1850, -27),
        (1924, -33),
        (2020, -30),
        (2394, -17),
        (3998, -14),
        (4037, 20),
        (11466, -15),
        (11500, -16),
        (12190, 15),
    ):
        croft(k, art, d, v)

    # The sea-side chapel has a bellcote and paired round-headed lights.
    at, h = site(k, 207, 11)
    art.box(at(0, 0, -5), (7.6, 12, 10.36), h, CHALK)
    art.roof(at(0, 0, 5.36), 12, 7.6, 3.3, h + math.pi * 0.5, SLATE)
    art.face((at(-3.93, -6.36, 5.35), at(3.93, -6.36, 5.35), at(0, -6.36, 8.62)), (CHALK,) * 3)
    for a in (-1.65, 1.65):
        art.box(at(a, -6.07, 1.32), (1.31, 0.14, 2.74), h, GLASS)
        for n in range(10):

            def arc(i, a=a):
                return at(
                    a + 0.655 * math.cos(i * math.pi * 0.1), -6.14, 4.06 + 0.655 * math.sin(i * math.pi * 0.1)
                )

            art.face((at(a, -6.14, 4.05), arc(n), arc(n + 1)), (GLASS,) * 3)
        art.box(at(a, -6.16, 1.32), (0.06, 0.08, 3.37), h, BONE)
        for z in (2.22, 3.18, 4):
            art.box(at(a, -6.18, z), (1.32, 0.07, 0.062), h, BONE)
    for off in (-0.49, 0.49):
        art.box(at(off, -5.96, 7.56), (0.35, 0.91, 2.57), h, CHALK)
    art.box(at(0, -5.96, 9.85), (1.45, 1.19, 0.37), h, STONE)
    art.tube(at(0, -5.96, 8.44), 0.32, 0.16, 0.68, BRASS, PEAT, 8)
    art.tube(at(0, -5.96, 10.22), 0.28, 0.15, 0.48, STONE, BONE, 8, BONE)
    art.box(at(-4, -2, -1.56), (3, 3, 4.75), h, BONE)
    art.roof(at(-4, -2, 3.19), 3, 3, 1.5, h, SLATE)
    art.box(at(-4, -3.56, -0.33), (1.36, 0.12, 2.62), h, PEAT)
    for a in (-6, 3):
        art.box(at(a, -7.38, -0.57), (6.1, 0.39, 1.57), h, CHALK)
        art.box(at(a, -7.38, 1), (6.2, 0.46, 0.14), h, SLATE)
    art.tube(at(-1, -7.38), 0.062, 0.062, 2.72, INK, INK, 8)
    art.tube(at(-1, -7.38, 2.72), 0.22, 0.18, 0.35, CHALK, CHALK, 8, CHALK)


def waters(k, art, sea):
    for start, end, side, level in ((-40, 2410, 1, HARPORT), (11500, 12770, -1, BRITTLE)):
        last = None
        for d in range(start, end + 1, 10):
            edge = 8 if side > 0 and d < 550 else 17
            x, y, _ = k.road.pos(d, side * edge)
            outer = k.road.pos(d, 0)
            row = [(x, y, level), (outer[0], outer[1] + side * 1700, level)]
            if last:
                picture(sea, (*last, *row[::-1]), ((0, 0), (1, 0), (1, 1), (0, 1)))
            last = row
    # The opposite shore is too far from the road for the normal to be
    # useful here. Match the outer rows of the terrain in world coordinates.
    for d in (1268, 1410, 1534, 1706, 1975, 2040, 2118, 2182):
        for n in range(3):
            dist = d + 16 * n
            x, y, _ = k.road.pos(dist)
            v = 387 + 20 * (n % 2)
            z = ground(dist, v)
            art.box((x, y + v, z - 6), (12, 7, 10.4), 0, CHALK)
            art.roof((x, y + v, z + 4.4), 12, 7, 3.2, 0, SLATE)
            art.box((x + 4.4, y + v, z + 6.2), (1, 1, 2.8), 0, BONE)
            for a in (-3, 0, 3):
                art.box((x + a, y + v - 3.53, z + 1.15), (1.53, 0.17, 1.86), 0, INK)
    # Small broken lines of surf follow the wet sand, widening around the headland.
    rng = Random(52)
    for i in range(165):
        d = rng.randrange(12055, 12705)
        v = -rng.uniform(26, 55)
        at, _ = site(k, d, v)
        w = rng.uniform(1, 9)
        z = BRITTLE - height(d) + 0.05
        art.face(
            (at(-w, 0, z), at(0.46 * w, -0.46, z + 0.16), at(w, 0, z), at(0.23 * w, 1.1, z)),
            (STEEL, CHALK, BONE, STEEL),
        )
    # A dark finger of cliff beyond the surf, seen end-on from Glen Brittle.
    end, _h = site(k, 12718, -12)
    for i in range(34):
        z = BRITTLE - height(12718)
        crag(art, end(307 + 32 * math.sin(i * 0.34), -27 * i, z), (115, 54, 35 + 26 * math.cos(i * 0.15)), rng)


def harbour(k, art):
    pier, h = site(k, 1819, 0)
    z = HARPORT - height(1819)

    def dock(u, v, w=0):
        return pier(u, v, z + w)

    # Timber piles and diagonal bracing, a walkway, bollards and a steel ladder.
    art.box(dock(0, 41, 1.58), (5.7, 49, 0.41), h, WOOD)
    art.box(dock(0, 61, 1.56), (32, 7, 0.49), h, PEAT)
    for v in range(22, 59, 4):
        for s in (-1, 1):
            u = 2.69 * s
            art.box(dock(u, v, -1.33), (0.34, 0.34, 4.52), h, PEAT)
            beam(art, dock(u, v, 3.13), dock(u, v + 4, 3.13), 0.12, WOOD)
            beam(art, dock(u, v, 0.13), dock(u, v + 4, 1.61), 0.19, WOOD)
    for a in range(-15, 16, 3):
        for v in (57.8, 64.3):
            art.box(dock(a, v, -1.18), (0.41, 0.42, 3.89), h, WOOD)
            art.tube(dock(a, v, 2.64), 0.32, 0.31, 0.21, CHARCOAL, INK, 8, INK)
            if a < 15:
                beam(art, dock(a, v, 0.17), dock(a + 3, v, 1.66), 0.22, PEAT)
    for u in (-5.41, -4.59):
        art.box(dock(u, 57.4, -0.4), (0.1, 0.09, 3.51), h, BRASS)
    for i in range(10):
        art.box(dock(-5, 57.4, i * 0.288), (0.88, 0.09, 0.082), h, BRASS)
    for u in (4, 10):
        for s in (-1, 1):
            art.box(dock(u + s, 60, 2), (0.15, 0.53, 0.54), h, CHARCOAL)
        art.box(dock(u, 60, 2.51), (2.76, 0.6, 0.13), h, WOOD)
        art.box(dock(u, 60.3, 2.56), (2.76, 0.12, 0.51), h, WOOD)

    # The visitor at the pier. Loft each strake onto a flared hull.
    def hull(at, length, width, height_, tint):
        last = None
        for s, col in ((-0.35, INK), (0.19, RED), (0.88, tint), (1, WOOD)):
            row = []
            for side in (-1, 1):
                for j in range(13):
                    t = side * (j - 6) / 6
                    beam_ = (1 - t * t) ** 0.66 * (0.84 + 0.16 * s)
                    sheer = 0.18 * t * t + 0.07 * t
                    row.append(
                        at(length * (t * 0.5 + s * 0.018), side * width * 0.5 * beam_, height_ * (s + sheer))
                    )
            for a, b in pairwise(range(13)):
                if last:
                    for i, j in ((a, b), (a + 13, b + 13)):
                        art.face((last[i], last[j], row[j], row[i]), (shade(col, 0.82),) * 2 + (col, col))
                if s == 1:
                    art.face((row[a], row[b], row[25 - b], row[25 - a]), (WOOD,) * 4)
            last = row

    at, h = site(k, 1825, 70)

    def vessel(u, v, w):
        return at(u, v, HARPORT - height(1825) + w)

    hull(vessel, 35, 7.67, 3.15, CHALK)
    art.box(vessel(-5, 0, 3.13), (10, 5, 2.32), h, CHALK)
    art.box(vessel(-5, 0, 5.43), (10.69, 5.57, 0.28), h, WOOD)
    art.box(vessel(-7, 0, 5.68), (4, 3.83, 1.74), h, BONE)
    art.box(vessel(-7, 0, 7.39), (4.54, 4.23, 0.32), h, PEAT)
    for s in (-1, 1):
        for i in range(7):
            art.box(vessel(-8.95 + 1.3 * i, 2.52 * s, 4), (0.91, 0.12, 0.91), h, GLASS)
        for i in range(4):
            art.box(vessel(-8.48 + i, s * 1.94, 6.15), (0.82, 0.11, 1), h, INK)
        for i in range(-10, 12, 2):
            v = 3.83 * s * (1 - (i / 17.5) ** 2) ** 0.66
            art.box(vessel(i, v, 2.12), (0.53, 0.26, 0.47), h, INK)
            art.box(vessel(i, v, 3.11), (0.07, 0.07, 1.38), h, CHALK)
            if i % 4 == 0:
                beam(art, vessel(i, v, 4.1), vessel(i, v + 0.24 * s, 2.6), 0.053, INK)
                art.tube(vessel(i, v + 0.3 * s, 1.42), 0.36, 0.39, 1.22, RED, lin(0xFF813D), 9, CHALK)
    beam(art, vessel(14, 0, 3.51), vessel(24, 0, 6.44), 0.32, WOOD)
    for u, high in ((-4, 26), (6, 23)):
        art.tube(vessel(u, 0, 3.12), 0.32, 0.13, high - 3.12, PEAT, RED, 9, INK)
        for side in (-1, 1):
            for j in range(3):
                beam(
                    art, vessel(u, 0, high - 4), vessel(u - 1.88 + j * 1.44, side * 2.9, 3.53), 0.071, CHARCOAL
                )
    for y, w in ((11, 6.97), (15.6, 5.68), (19.5, 4.6)):
        beam(art, vessel(6, -w, y), vessel(6, w, y), 0.24, INK)
        for j in range(-4, 4):
            beam(
                art,
                vessel(6, j * w / 4, y - 0.39 - 0.18 * math.cos(j * 2)),
                vessel(6, (j + 1) * w / 4, y - 0.39 - 0.18 * math.cos((j + 1) * 2)),
                0.56,
                BONE,
            )
        for s in (-1, 1):
            beam(art, vessel(6, w * s, y), vessel(6, 0, y + 3.77), 0.063, INK)
    for a, b in (
        ((-16, 0, 3.7), (-4, 0, 25.7)),
        ((-4, 0, 25.7), (6, 0, 22.8)),
        ((6, 0, 22.8), (24, 0, 6.44)),
        ((6, 0, 18.2), (19, 0, 4.3)),
    ):
        beam(art, vessel(*a), vessel(*b), 0.082, CHARCOAL)
    beam(art, vessel(-4, 0, 8.15), vessel(-15, 0, 8.5), 0.27, RED)
    beam(art, vessel(-4, 0, 8.68), vessel(-14, 0, 9.13), 0.71, BONE)
    # Separate single-mast moorings beyond the pier.
    for i in range(14):
        d = 1280 + 64 * i
        v = 95 + 38 * math.sin(i * 0.61) + 42 * (i % 3)
        anchor, h = site(k, d, v)

        def boat(u, v, w, anchor=anchor, d=d):
            return anchor(u, v, HARPORT - height(d) + w)

        hull(boat, 11, 3.22, 1.1, BLUE if i % 4 == 0 else CHALK)
        art.box(boat(-1, 0, 1.13), (4.87, 2.1, 0.81), h, BONE)
        art.box(boat(-1, -1.08, 1.4), (3.91, 0.074, 0.36), h, GLASS)
        art.tube(boat(1, 0, 1.8), 0.1, 0.055, 13, INK, STEEL, 6)
        for x in (-4.6, 5.51):
            beam(art, boat(x, 0, 1.31), boat(1, 0, 14.79), 0.047, SLATE)
        beam(art, boat(-4.55, 0, 2.92), boat(1, 0, 2.88), 0.45, RED if i % 2 else BLUE)
        art.tube(boat(9, 0, -0.25), 0.5, 0.38, 0.93, BRASS, lin(0xFEC337), 8, BRASS)


def signs_and_gates(k, art, signs):
    for d in BAYS:
        at, h = site(k, d + 10, 5.45)
        art.tube(at(0, 0, -0.36), 0.051, 0.051, 2.52, SLATE, STEEL, 8)
        # The sign image is already rotated 45 degrees.
        uv = ((0.002, 0.802), (0.498, 0.802), (0.498, 0.998), (0.002, 0.998))
        pts = tuple(at(-0.067, v, 1.97 + up) for v, up in ((0.56, 0), (0, -0.56), (-0.56, 0), (0, 0.56)))
        picture(signs, pts, uv)
    for d, side in ((3620, -4.8), (3997, -4.5), (8838, -4.6), (10530, 5.4), (11452, -4.6), (12098, 5.3)):
        at, h = site(k, d, side)
        for u in (-2.2, 2.2):
            art.box(at(u, 0, -0.42), (0.27, 0.27, 1.93), h, PEAT)
            art.box(at(u, 0, 1.51), (0.3, 0.3, 0.11), h, WOOD)
        for z in (0.29, 0.54, 0.79, 1.04, 1.29):
            art.box(at(0, 0, z), (4.29, 0.11, 0.11), h, WOOD)
        for u in (-2.02, 0, 2.02):
            art.box(at(u, 0.09, 0.21), (0.13, 0.1, 1.24), h, WOOD)
        for u in (-2.02, 2.02):
            beam(art, at(0, 0.11, 1.37), at(u, 0.11, 0.31), 0.105, WOOD)
        for z in (0.47, 1.16):
            art.box(at(2.01, 0.18, z), (0.62, 0.069, 0.096), h, STEEL)
    # Drystone wall on the approach to the croft. Break at the gate.
    rng = Random(491)
    for d in range(3970, 4035):
        if abs(d - 3997) < 3:
            continue
        at, h = site(k, d, -4.51 + 0.22 * math.sin(d * 0.21))
        for row in range(3):
            crag(art, at(0.45 * (row % 2), 0, -0.17 + 0.29 * row), (0.77, 0.54 - row * 0.08, 0.49), rng)


def hikers(k, art, signs):
    board(k, art, signs, 6345, -4.9, 4, 3.91, 0.99, 1.17, 0.35)
    for d in (6341, 6348, 6355, 6362, 6369):
        at, h = site(k, d, -3.41)
        art.box(at(0, 0, -0.31), (0.16, 0.18, 1.09), h, CHALK)
        art.box(at(0, 0, 0.78), (0.16, 0.18, 0.31), h, INK)
        art.box(at(-0.085, 0, 0.89), (0.03, 0.13, 0.14), h, RED)

    # Rough stone path above the lower pool, with two walkers climbing to the corrie.
    def trail(t, dx=0):
        d = 6351 + 14 * math.sin(t * 0.085) + t * 0.87 + dx
        off = -5 - t
        return k.road.pos(d, off, ground(d, off) - height(d) + 0.21)

    last = None
    gravel = lin(0xBCA886)
    for i in range(92):
        row = trail(i, -1.22), trail(i, 1.22)
        if last:
            art.face((*last, *row[::-1]), (STONE, gravel, gravel, STONE))
        last = row
    for t, coat, sheen in ((2, BRASS, RED), (6, RED, SLATE), (19, BLUE, BRASS)):
        x, y, z = trail(t)

        def walker(a, b, c, x=x, y=y, z=z):
            return x + a, y + b, z + c

        for s in (-1, 1):
            beam(art, walker(s * 0.13, 0, 0.86), walker(s * 0.13, s * 0.24, 0.03), 0.152, CHARCOAL)
            beam(art, walker(s * 0.22, 0, 1.38), walker(s * 0.38, -s * 0.21, 0.88), 0.148, coat)
            beam(art, walker(s * 0.37, -s * 0.18, 1.09), walker(s * 0.43, 0.25 - s * 0.21, -0.12), 0.034, INK)
        art.tube(walker(0, 0, 0.72), 0.249, 0.278, 0.72, shade(coat, 0.58), coat, 9, coat)
        art.box(walker(0, 0.18, 0.84), (0.42, 0.3, 0.64), 0, sheen)
        art.tube(walker(0, -0.06, 1.39), 0.13, 0.154, 0.29, WOOD, BRASS, 8)
        art.tube(walker(0, -0.067, 1.61), 0.18, 0.135, 0.14, sheen, sheen, 8, sheen)


def hostel(k, art, signs, sea):
    board(k, art, signs, 10519, 4.53, 7, 2.42, 0.66, 1.32, -0.15)
    at, h = site(k, 10512)
    for s in (-1, 1):
        for a in range(-6, 7, 2):
            art.box(at(a, s * 2.97, -2.3), (0.32, 0.34, 3.6), h, SLATE)
        for z in (0.42, 0.86, 1.22):
            beam(art, at(-6, s * 2.97, z + 0.27), at(6, s * 2.97, z - 0.21), 0.145, STEEL)
        rng = Random(432 + s)
        last = None
        for i in range(5, 66):
            v = i * s
            z = ground(10512, v) - height(10512) + 0.55

            def edge(u, v=v, z=z):
                return at(u + 1.36 * math.sin(v * 0.31), v, z)

            row = edge(-3.1), edge(3.1)
            if last:
                picture(sea, (*last, *row[::-1]), ((0, 0), (1, 0), (1, 1), (0, 1)))
            last = row
            for q in (-1, 1):
                if rng.random() < 0.38:
                    crag(art, edge(q * 3.74), (2.56, 1.62, 1.34), rng)
            if i % 4 == 0:
                beam(art, edge(-2.89), edge(0.42), 0.105, BONE)
    at, h = site(k, 10542, 16)
    art.box(at(0, 0, -3), (23, 9, 8.04), h, WOOD)
    art.roof(at(0, 0, 5.04), 23, 9, 4.12, h, CHARCOAL)
    for j in range(24):
        art.box(at(0, -4.514, 0.22 * j - 0.15), (23, 0.05, 0.04), h, PEAT)
    for s in (-1, 1):
        art.box(at(s * 8, 0, 5.7), (0.84, 1.2, 4.9), h, RED)
        art.box(at(s * 8, 0, 10.6), (0.99, 1.39, 0.34), h, BONE)
        art.box(at(s * 11.51, -4.5, -0.92), (0.19, 0.27, 5.98), h, CHALK)
        for j in range(1, 5):
            for z in (0.58, 3.02):
                u = s * j * 2.46
                art.box(at(u, -4.6, z), (1.44, 0.14, 1.51), h, CHALK)
                for shift in (-0.31, 0.31):
                    art.box(at(u + shift, -4.711, z + 0.106), (0.528, 0.12, 1.31), h, GLASS)
    art.box(at(0, -5, -1.54), (3.74, 3.5, 4.39), h, PINE)
    art.box(at(0, -6.82, -0.21), (1.49, 0.16, 2.53), h, BONE)
    art.roof(at(0, -5, 2.85), 3.46, 3.7, 1.05, h + math.pi * 0.5, SLATE)
    # A narrow high fall framed by sloping rock, feeding the burn behind the chalet.
    at, h = site(k, 10512, 140)
    rng = Random(722)
    for i in range(14):
        top = 2 + i * 4.41
        x = 1.83 * math.sin(i * 0.47)
        for s in (-1, 1):
            crag(art, at(x + s * 20, i * 4, top - 6), (21, 12, 16), rng)
        beam(
            art,
            at(x, i * 4 - 10, top + 3),
            at(1.83 * math.sin((i + 1) * 0.47), (i + 1) * 4 - 10, top + 7.45),
            1.02,
            CHALK,
        )


def campsite(k, art, signs):
    board(k, art, signs, 12133, 4.16, 5, 3.22, 1.67, 1.26, -0.34)
    board(k, art, signs, 12153, -3.99, 8, 2.16, 1.52, 0.73, 0.23)
    at, h = site(k, 12163, 10)
    green = lin(0x335841)
    # Four roof lights break the run of standing seams.
    art.box(at(0, 0, -1.56), (18, 7, 4.85), h, green)
    art.roof(at(0, 0, 3.29), 18, 7, 1.67, h, SLATE)
    for n in range(-35, 36):
        u = n * 0.257
        art.box(at(u, -3.515, -0.75), (0.058, 0.092, 4.04), h, PINE)
        beam(art, at(u, -3.85, 3.31), at(u, 0, 4.99), 0.046, STEEL)
    for i in range(4):
        u = 4.24 * (i - 1.5)
        art.face(
            (at(u - 1, -3.28, 3.67), at(u + 1, -3.28, 3.67), at(u + 1, -0.74, 4.78), at(u - 1, -0.74, 4.78)),
            (BONE,) * 4,
        )
    for u in (-5.7, 1.71, 6.39):
        art.box(at(u, -3.58, 0.87), (2.99, 0.25, 1.56), h, BONE)
        art.box(at(u, -3.737, 1.03), (2.71, 0.1, 1.23), h, GLASS)
        art.box(at(u, -3.83, 1), (0.082, 0.11, 1.36), h, BONE)
    art.box(at(-1.49, -3.61, -0.2), (1.58, 0.23, 2.55), h, BONE)
    art.box(at(-1.49, -3.76, 0.32), (1.29, 0.15, 1.96), h, GLASS)
    plaque(signs, 3, at(0, -3.64, 2.5), (3.79, 0), 0.71, h)
    plaque(signs, 9, at(-9.14, 0, 0.97), (0, -2.82), 2.11, h)
    # Painted K6 shell and the shallow curved cap above the telephone panels.
    at, h = site(k, 12159, 4.64)
    enamel = lin(0xC51F26)
    art.box(at(0, 0, -0.26), (1.2, 1.2, 2.92), h, enamel)
    art.box(at(0, 0, -0.24), (1.26, 1.26, 0.38), h, INK)
    for s in (-1, 1):
        for i in range(3):
            w = 0.36 if i == 1 else 0.23
            for j in range(8):
                a = 0.312 * (i - 1)
                z = 0.25 + 0.246 * j
                art.box(at(a, s * 0.603, z), (w, 0.043, 0.2), h, GLASS)
                art.box(at(s * 0.603, a, z), (0.043, w, 0.2), h, GLASS)
    for j in range(5):
        w = 1.37 - 0.033 * j * j
        art.box(at(0, 0, 2.66 + j * 0.062), (w, w, 0.074), h, enamel)
    plaque(signs, 6, at(-0.619, 0, 2.31), (0, -0.54), 0.24, h)
    plaque(signs, 6, at(0, -0.619, 2.31), (0.54, 0), 0.24, h)
    # Low tents nestle between the vans on the pitches above the strand.
    rng = Random(836)
    for j in range(21):
        d = 12228 + j * 19
        v = (-1 if j % 3 else 1) * rng.uniform(7.57, 15.7)
        at, h = site(k, d, v)
        z = ground(d, v) - height(d)
        if j % 4 == 1:
            art.box(at(0, 0, z + 0.32), (6, 2.49, 2.46), h, CHALK)
            art.box(at(0, 0, z + 2.78), (5.64, 2.35, 0.14), h, BONE)
            art.box(at(-3.01, 0, z + 1.52), (0.11, 2.27, 1), h, GLASS)
            for s in (-1, 1):
                for u in (-1.98, 1.89):
                    art.box(at(u, 1.21 * s, z), (1.01, 0.24, 0.76), h, INK)
                    art.box(at(u, 1.24 * s, z + 1.46), (1.41, 0.11, 0.86), h, GLASS)
        else:
            tint = rng.choice((RED, BLUE, BRASS, PINE))
            for s in (-1, 1):
                art.face(
                    (
                        at(-2, s * 1.72, z - 0.32),
                        at(2, s * 1.72, z - 0.32),
                        at(1.2, 0, z + 1.86),
                        at(-1.2, 0, z + 1.86),
                    ),
                    (shade(tint, 0.55),) * 2 + (tint,) * 2,
                )
                art.face(
                    (at(2 * s, -1.72, z - 0.32), at(2 * s, 1.72, z - 0.32), at(1.2 * s, 0, z + 1.86)),
                    (tint, tint, BONE),
                )
                art.face(
                    (at(2.05 * s, -0.79, z - 0.32), at(2.05 * s, 0.79, z - 0.32), at(1.48 * s, 0, z + 1.34)),
                    (CHARCOAL,) * 3,
                )


def scenery(k):
    art = Painted(k)
    flora = pictured(k, "SkyeHeather")
    loch = pictured(k, "SeaLochs")
    signs = pictured(k, "PassingPlaces")
    ridges(k)
    moor(k, art)
    village(k, art, signs)
    waters(k, art, loch)
    harbour(k, art)
    signs_and_gates(k, art, signs)
    hikers(k, art, signs)
    hostel(k, art, signs, loch)
    campsite(k, art, signs)
    for d in range(2, 12770, 7):
        for side in (-1, 1):
            for off in (k.rng.uniform(4.75, 8.2), k.rng.uniform(10, 25)):
                if side > 0 and turnout(d) > 0.06 and off < 7:
                    continue
                if d < 286 or 6301 < d < 6374 or 10499 < d < 10570 or 12131 < d < 12184:
                    continue
                i = k.rng.randrange(4)
                off *= side
                x, y, _ = k.road.pos(d, off)
                z = ground(d, off) - 0.08
                water, coast = shore(d, off)
                if coast and z < water + 0.3:
                    continue
                w = k.rng.uniform(0.77, 1.81)
                ht = w * (0.56 if i == 3 else 0.77)
                h = k.rng.uniform(0, math.pi)
                for yaw in (h, h + 1.44):
                    dx = w * math.cos(yaw)
                    dy = w * math.sin(yaw)
                    u = i % 2 * 0.5
                    v = (1 - i // 2) * 0.5
                    picture(
                        flora,
                        (
                            (x - dx, y - dy, z),
                            (x + dx, y + dy, z),
                            (x + dx, y + dy, z + ht),
                            (x - dx, y - dy, z + ht),
                        ),
                        (
                            (u + 0.003, v + 0.003),
                            (u + 0.497, v + 0.003),
                            (u + 0.497, v + 0.497),
                            (u + 0.003, v + 0.497),
                        ),
                    )
    rng = Random(6320)
    at, h = site(k, 6331, -9.7)
    prev = None
    for j in range(24):
        w = 2.55 + 0.78 * math.cos(j * 0.78)
        shift = 3.1 * math.sin(j * 0.34)
        m = -2 - 1.74 * j
        z = 2.61 + j * 0.34
        row = at(shift - w, m, z), at(shift + w, m, z)
        if prev:
            picture(loch, (*prev, *row[::-1]), ((0, 0), (1, 0), (1, 1), (0, 1)))
        for s in (-1, 1):
            crag(art, at(shift + s * (w + 3.15), m, z - 1.68), (3.8, 3.81, 2.86), rng)
            crag(art, at(shift + s * (w + 7.27), m - 2.4, z - 5.2), (4.62, 3.89, 5.15), rng)
        if j % 3 == 0:
            beam(art, row[0], row[1], 0.21, CHALK)
        prev = row
    for side in (-1, 1):
        for i in range(25):
            v = rng.uniform(-8.7, 3.6)
            u = side * rng.uniform(6, 11.4)
            z = max(-1, -0.25 - v * 0.22)
            crag(
                art,
                at(u, v, z),
                (rng.uniform(0.44, 1.3), rng.uniform(0.46, 1.16), rng.uniform(0.62, 1.91)),
                rng,
            )
    # Face across the burn toward the lane. Fold the pool out below the
    # cascade and turn the rock lip back into the hillside above it.
    pool = pictured(k, "FairyPools")
    at, h = site(k, 6331, -9.7)
    # Texture height, metres toward the road, height above the road.
    profile = (
        (0, 4.8, -0.56),
        (0.24, 1.7, -0.5),
        (0.37, 0.3, -0.36),
        (0.62, -0.15, 1.04),
        (0.8, -0.4, 2.28),
        (1, -2, 2.74),
    )
    last = None
    for v, near, z in profile:
        row = []
        for i in range(9):
            u = i / 8
            ledge = 0.55 * math.cos(i * 1.56) + 0.14 * math.sin(7 * v + i)
            row.append((at(9.8 * (0.5 - u), near + ledge, z + max(0, v - 0.45) * ledge), (u, v)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                picture(pool, (a[0], b[0], c[0], e[0]), (a[1], b[1], c[1], e[1]))
        last = row

    # Blend the cascade into the moor with gabbro and heather from the
    # existing atlas. Recess the upper ridge and overlap the near ledges.
    def outcrop(x, near, base, width, height, kind=3):
        u, v = kind % 2 * 0.5, (1 - kind // 2) * 0.5
        coords = (
            (u + 0.003, v + 0.003),
            (u + 0.497, v + 0.003),
            (u + 0.497, v + 0.497),
            (u + 0.003, v + 0.497),
        )
        tilt = 0.18 * width * math.sin(x)
        picture(
            flora,
            (
                at(x + width, near + tilt, base),
                at(x - width, near - tilt, base),
                at(x - width, near - tilt - 0.65, base + height),
                at(x + width, near + tilt - 0.65, base + height),
            ),
            coords,
        )

    for side in (-1, 1):
        outcrop(side * 6.1, -1.9, -2.8, 4.2, 6.2)
        outcrop(side * 5.7, -0.7, 0.8, 2.9, 2.45, 0 if side > 0 else 1)
        outcrop(side * 5.65, 0.85, -2.9, 3, 4.9)
        outcrop(side * 4.9, 2.6, -2, 2.25, 2.8)
        outcrop(side * 5.6, 3.7, -0.8, 1.75, 1.8, 2)
        outcrop(side * 4.8, 4.45, -1.2, 1.9, 1.25)
    for j in range(-1, 2):
        outcrop(j * 4.3, -4, -2.8, 4.1, 5.8)
        outcrop(j * 3.8, -3.4, 1.7, 2.6, 1.58 + 0.26 * math.sin(j * 5), j % 2)
    for s in (-1, 1):
        at, h = site(k, 6342, s * 3.12)
        for j in (-3, 0, 3):
            art.box(at(j, 0, -0.21), (0.17, 0.17, 1.04), h, WOOD)
        art.box(at(0, 0, 0.71), (6.4, 0.13, 0.15), h, WOOD)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 2.24,
    "terrain": {"sea": False},
    "land": {"mid": 0x797754},
    "haze": 0xBDC1BA,
    "sky": [0xCDCEC6, 0xBBC4C4, 0xA9B4B9, 0x98A6AE, 0x87999F],
    "light": [0xE5E0C9, 1.18],
    "fill": [0xD0D8D5, 0xA6A591],
    "sun_altitude": 0.41,
    "sun_azimuth": -0.81,
}
