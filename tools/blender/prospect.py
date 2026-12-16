"""Brooklyn's park drive, twice around a single landscape on the original GCN clock."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin, smooth

LAP = 6200
PROFILE = (
    (0, 28),
    (500, 29),
    (1240, 31),
    (1700, 30),
    (2080, 36),
    (2450, 49),
    (2860, 59),
    (3320, 53),
    (4060, 40),
    (4650, 31),
    (5130, 24),
    (5720, 24),
    (6200, 28),
)
WATER = 22.1


def height(d):
    d %= LAP
    for (a, z), (b, y) in pairwise(PROFILE):
        if d <= b:
            return z + (y - z) * smooth(a, b, d)


def heading(d):
    angle = math.tau * d / LAP
    return angle + 0.41 * math.sin(2 * angle) + 0.17 * math.sin(4 * angle + 0.25)


# Integrating a unit tangent keeps chainage in metres. Opposite halves cancel exactly.
CENTRE = [(0.0, 0.0)]
for station in range(LAP):
    x, y = CENTRE[-1]
    a = heading(station + 0.5)
    CENTRE.append((x + math.cos(a), y + math.sin(a)))


def pos(d, left=0, up=0):
    s = d % LAP
    i = int(s)
    a = heading(s)
    x, y = CENTRE[i]
    return (
        x + (s - i) * math.cos(a) - left * math.sin(a),
        y + (s - i) * math.sin(a) + left * math.cos(a),
        height(d) + up,
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, z = pos(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": heading(d),
                "k": (heading(d + 1) - heading(d - 1)) / 2,
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    return rows, stages, length, mean, 0.02


def ground(d, v):
    shore = smooth(4730, 4910, d) * (1 - smooth(5820, 5960, d)) * smooth(8, 17, v) * (1 - smooth(109, 156, v))
    grade = height(d) + 2 * math.sin(d / 147 + v / 71) * smooth(7, 65, abs(v))
    # Flatten the apron below both feet of the arch and its fountain. Fall
    # away to the hillside again behind the paved public space.
    plaza = smooth(2845, 2870, d) * (1 - smooth(2950, 2980, d)) * smooth(6, 11, v) * (1 - smooth(56, 78, v))
    grade = grade * (1 - plaza) + (height(2904) - 0.08) * plaza
    return grade * (1 - shore) + (WATER - 1.5) * shore


def lawn_colour(d, v, x, y):
    n = int(6 * math.sin(x / 44 + y / 23) + 4 * math.cos(y / 29 + x / 51))
    tint = 0x839736
    if 2868 <= d <= 2950 and 9 <= v <= 57:
        tint = 0xCABDA9
    elif 3996 <= d <= 4152 and 8 <= v <= 33:
        tint = 0xAF9A79
    elif 1090 <= d <= 1390 and 6 <= v <= 8:
        tint = 0xC6AC81
    elif 4810 <= d <= 5892 and 6 <= v <= 8:
        tint = 0x94887C
    elif 1192 <= d <= 1360 and 12 < v < 55:
        tint = 0xABC25E
    elif 4760 <= d <= 5960 and 128 < v < 158:
        tint = 0x475940
    return lin(tint + n * 0x010101)


def land(r, col, theme, bc):
    b = bc.Builder("BrooklynLawn", "terrain")
    b.colours = []
    bands = (-290, -160, -85, -39, -17, -6, 6, 8, 12, 17, 33, 57, 79, 109, 132, 156, 245, 315)
    for d in range(0, LAP, 10):
        for u, v in pairwise(bands):
            pts = ((d, u), (d + 10, u), (d + 10, v), (d, v))
            b.quad(*(pos(t, s, ground(t, s) - height(t) - 0.06) for t, s in pts))
            b.colours.extend(lawn_colour(d + 5, (u + v) / 2, t, s) for t, s in pts)
    b.build(col)

    def sample(x, y):
        i = min(range(0, LAP, 40), key=lambda t: (CENTRE[t][0] - x) ** 2 + (CENTRE[t][1] - y) ** 2)
        a = heading(i)
        d = i + (x - CENTRE[i][0]) * math.cos(a) + (y - CENTRE[i][1]) * math.sin(a)
        v = -(x - CENTRE[i][0]) * math.sin(a) + (y - CENTRE[i][1]) * math.cos(a)
        return ground(d % LAP, v) - 0.06

    return None, sample


# Zebra bars, an inside buffer and paired cycle stencils follow the actual curvature.
CROSSINGS = (105, 875, 1314, 1934, 2321, 2826, 3147, 3528, 4037, 4453, 4845, 5258, 5630, 6060)


def road(r, st, length, col, bc):
    b = bc.Builder("BrooklynDrive", "terrain")
    b.colours = []
    chalk = 0xF9F4DB

    def patch(points, z, c):
        b.quad(*(pos(t, v, z) for t, v in points))
        b.colours.extend([lin(c)] * 4)

    def strip(d, e, u, v, z, c):
        patch(((d, u), (e, u), (e, v), (d, v)), z, c)

    def stroke(d, v, a, b, w=0.095):
        x, y = a
        ex, ey = b
        angle = math.atan2(ey - y, ex - x)
        offset = math.sin(angle) * w / 2
        r = math.cos(angle) * w / 2
        patch(
            (
                (d + x + offset, v + y - r),
                (d + ex + offset, v + ey - r),
                (d + ex - offset, v + ey + r),
                (d + x - offset, v + y + r),
            ),
            0.081,
            chalk,
        )

    def cycle(d, v):
        for x in (-0.64, 0.64):
            for n in range(10):
                a, b = 0.2 * math.pi * n, 0.2 * math.pi * (n + 1)
                stroke(
                    d,
                    v,
                    (x + 0.43 * math.cos(a), 0.27 * math.sin(a)),
                    (x + 0.43 * math.cos(b), 0.27 * math.sin(b)),
                    0.078,
                )
        for a, b in (
            ((-0.64, 0), (-0.1, 0.49)),
            ((-0.1, 0.49), (0.3, 0)),
            ((0.3, 0), (0.64, 0)),
            ((-0.1, 0.49), (-0.16, 0)),
            ((-0.26, 0), (0.43, 0)),
        ):
            stroke(d, v, a, b)

    def walker(d, v, sign):
        for a, b in (
            ((0, 0), (0.52, 0)),
            ((0.4, 0), (0.18, 0.22)),
            ((0.4, 0), (0.22, -0.23)),
            ((0.05, 0), (-0.42, 0.23)),
            ((0.05, 0), (-0.43, -0.21)),
            ((0.67, 0), (0.78, 0)),
        ):
            stroke(d, v, (a[0] * sign, a[1]), (b[0] * sign, b[1]), 0.15)

    for d in range(0, LAP, 4):
        e = d + 4
        strip(d, e, -6, 6, 0.032, 0xADAA9B)
        strip(d, e, -5.6, 5.6, 0.06, 0x63615F)
        for v in (-3.58, -3.35, 1.91, 2.48):
            strip(d, e, v, v + 0.092, 0.073, 0xF6F3DF)
        if d % 12 == 0:
            strip(d, d + 2, -0.65, -0.56, 0.075, 0xEEEAD9)
        strip(d, d + 0.102, 2.0, 2.48, 0.076, 0xF4EFDD)
    for d in range(92, LAP, 76):
        if min(abs(d - c) for c in CROSSINGS) < 6:
            continue
        cycle(d, 0.78)
        cycle(d, -1.92)
        for shift in (1.54, 2.10):
            for side in (-1, 1):
                stroke(d, -1.92, (shift, 0.5 * side), (shift + 0.36, 0), 0.14)
        if d % 152 == 92:
            for v in (3.85, -4.51):
                walker(d, v + 0.46, 1)
                walker(d, v - 0.46, -1)
    for d in CROSSINGS:
        for j in range(15):
            v = j * 0.72 - 5.24
            strip(d, d + 2.74, v, v + 0.38, 0.082, chalk)
        strip(d - 1.18, d - 0.96, -3.26, 1.91, 0.083, chalk)
    b.build(col)


# A local frame is along the drive, towards its inside, then up. All dimensions in metres.
STONE, BRONZE, GREEN, IRON, WOOD, IVORY, DARK, GLASS, COPPER, BRASS = (
    lin(c)
    for c in (0xD6CCB9, 0x504C3D, 0x385749, 0x253134, 0x946343, 0xFFF5DD, 0x273039, 0x47636D, 0xAF583C, 0xBE9450)
)


class Site:
    def __init__(self, k, art, d, v=0, base=None, turn=0):
        self.origin = k.road.pos(d, v)
        self.heading = heading(d) + turn
        self.cos, self.sin = math.cos(self.heading), math.sin(self.heading)
        self.base = ground(d, v) - 0.06 if base is None else base
        self.art = art

    def p(self, x, y, z=0):
        return (
            self.origin[0] + x * self.cos - y * self.sin,
            self.origin[1] + x * self.sin + y * self.cos,
            z + self.base,
        )

    def box(self, x, y, z, w, depth, h, c, turn=0):
        self.art.box(self.p(x, y, z), (w, depth, h), self.heading + turn, c)

    def beam(self, a, b, w, t, c):
        beam(self.art, self.p(*a), self.p(*b), w, t, c)

    def post(self, x, y, z, r, s, h, c, n=8):
        self.art.tube(self.p(x, y, z), r, s, h, c, c, n, c)

    def colour(self, points, c):
        self.art.face([self.p(*p) for p in points], (c,) * len(points))

    def image(self, mesh, x, y, z, w, h, angle=0, uv=(0, 0, 1, 1)):
        dx = math.cos(angle) * w / 2
        dy = math.sin(angle) * w / 2
        left, b, r, t = uv
        picture(
            mesh,
            (
                self.p(x - dx, y - dy, z),
                self.p(x + dx, y + dy, z),
                self.p(x + dx, y + dy, z + h),
                self.p(x - dx, y - dy, z + h),
            ),
            ((left, b), (r, b), (r, t), (left, t)),
        )

    def oval(self, x, y, z, w, depth, h, c, n=7):
        # Two tapered ends and a broad middle carry the highlights on the sphere.
        xyz = [(math.cos(i * math.tau / n) * w, math.sin(i * math.tau / n) * depth) for i in range(n)]
        for a, b in zip(xyz, xyz[1:] + xyz[:1]):
            self.colour(((x, y, z - h), (x + b[0], y + b[1], z), (x + a[0], y + a[1], z)), c)
            self.colour(((x + a[0], y + a[1], z), (x + b[0], y + b[1], z), (x, y, z + h)), c)

    def globe(self, x, y, z, r, c):
        for off, a, b in ((-1, 0.10, 0.86), (-0.5, 0.86, 1), (0, 1, 0.86), (0.5, 0.86, 0.10)):
            self.post(x, y, z + r * off, r * a, r * b, r * 0.5, c)

    def roof(self, x, y, z, w, depth, rise, c):
        self.art.roof(self.p(x, y, z), w, depth, rise, self.heading, c)


def guest(a, x, y, coat, step=0):
    boots, skin, hair = DARK, lin(0xAA715B if step % 2 else 0xDAA783), lin(0x403230)
    for side in (-1, 1):
        u = x + side * 0.105
        shift = side * 0.15 if step % 3 == 0 else 0
        a.beam((u, y, 0.83), (u, y + shift, 0.09), 0.15, 0.18, boots)
        a.box(u, y + shift + 0.05, 0, 0.16, 0.28, 0.115, boots)
        elbow = (x + 0.29 * side, y + 0.07, 1.07)
        a.beam((x + side * 0.19, y, 1.33), elbow, 0.135, 0.135, coat)
        a.beam(elbow, (x + side * 0.19, y + 0.30, 1.2 if step % 2 else 0.95), 0.1, 0.12, skin)
    a.post(x, y, 0.77, 0.19, 0.238, 0.63, coat, 6)
    a.post(x, y, 1.38, 0.068, 0.08, 0.14, skin, 6)
    a.post(x, y, 1.46, 0.124, 0.15, 0.24, skin, 7)
    a.post(x, y - 0.025, 1.62, 0.164, 0.13, 0.125, hair, 7)
    if step % 3 == 1:
        a.box(x + 0.28, y, 0.44, 0.34, 0.21, 0.4, IVORY)
        a.box(x + 0.28, y, 0.84, 0.16, 0.035, 0.16, WOOD)


def grove(k, art, trees):
    def trunk(d, v, id, high):
        a = Site(k, art, d, v)
        left = (id % 3) / 3
        bottom = (1 - id // 3) / 2
        uv = (left + 0.001, bottom + 0.001, left + 1 / 3 - 0.001, bottom + 0.5 - 0.001)
        for angle in (0.84, 2.40):
            a.image(trees, 0, 0, -0.44, high * 1.1, high, angle, uv)
            tint = lin(0xFFBD84 if id == 4 else 0xFFD5A6 if id == 5 else 0xF2EBDE)
            trees.colours[-4:] = [lin(0x978C7A), lin(0x978C7A), tint, tint]

    for d in range(2, LAP, 10):
        for side in (-1, 1):
            if side > 0 and any(a < d < b for a, b in ((1110, 1430), (2730, 3040), (3880, 4160), (4780, 5930))):
                continue
            v = side * k.rng.uniform(16, 24)
            trunk(d, v, k.rng.choice((0, 1, 2, 4, 4, 5)), k.rng.uniform(14, 23))
    # The interior of the loop rises behind the lake and lawn. The opposite edge stays urban.
    for d in range(0, LAP, 21):
        if not 1020 < d < 1490 and not 4700 < d < 6030:
            trunk(d, 54 + d % 29, d % 5, 19 + d % 9)
        trunk(d, -61 - d % 13, (d // 21) % 5, 19 + d % 8)
    for d in range(4790, 5960, 29):
        trunk(d, 151 + d % 8, 3, 17 + d % 7)
    for d in range(4660, 6010, 17):
        trunk(d, 179 + d % 45, d % 6, 22 + d % 11)
    for d in range(1040, 1490, 13):
        trunk(d, 107 + d % 21, d % 6, 19 + d % 12)
    for d in (1155, 1215, 1302, 1337, 1390):
        trunk(d, 50 + (d % 17), 4, 18 + d % 7)
    # Broken edge of apartment roofs beyond the meadow. Three planting
    # depths prevent gaps in the skyline through bends and at the lap line.
    for d in range(0, LAP, 19):
        trunk(d, -112 - (d % 33), 4 if d % 3 else 5, 18 + d % 11)
        if not 4660 < d < 6010:
            trunk(d, 145 + (d % 45), d % 6, 22 + d % 8)
    for d in range(30, 210, 13):
        trunk(d, -38 - d % 13, d % 5, 17 + d % 8)
        trunk(d, 36 + d % 9, 4, 15 + d % 10)
    for d in (*range(3970, 4170, 13), *range(2780, 3020, 13)):
        trunk(d, 75 + d % 16, 4 if d % 3 else 2, 21 + d % 8)
    # Shoreline willows lean over the water from two planted islands.
    for d, v in ((5189, 37), (5187, 91), (5723, 61), (5772, 48), (5778, 61), (5754, 60)):
        a = Site(k, art, d, v, WATER)
        a.oval(0, 0, -0.8, 11.9, 11.5, 2.95, lin(0x617235), 16)
        for j in range(7):
            theta = math.tau * j / 7
            a.oval(7.9 * math.cos(theta), 7.25 * math.sin(theta), -0.24, 3.2, 2.8, 1.46, BRONZE, 8)
        for i in range(2):
            for angle in (0.84, 2.4):
                a.image(
                    trees, -4 + i * 7, 0, 0.74, 14 + i * 2.4, 14 + i * 2.3, angle, (0.001, 0.001, 0.332, 0.499)
                )
    for d in (2940, 2970, 3010, 4015, 4050, 4149, 5759, 5830):
        trunk(d, 162 + d % 34, 2, 32)
    for d in range(4810, 5870, 10):
        a = Site(k, art, d, 137, WATER)
        a.oval(0, 0, -1.2, 14, 9, 3.4, GREEN, 11)
        for theta in (-1.0, 0, 1.0):
            a.oval(theta * 4.74, -4, 0.17, 4.55, 5.41, 2.9 + math.cos(d), lin(0x798940 if d % 20 else 0x527052), 9)
    # Fallen leaves in the gutters. The scatter is baked once for both laps.
    for d in (
        *range(32, 158),
        *range(1180, 1320),
        *range(2820, 2950),
        *range(4030, 4120),
        *range(5100, 5220),
        *range(5690, 5800),
    ):
        for side in (-1, 1):
            y = side * k.rng.uniform(4.6, 5.7)
            x = d + k.rng.random()
            r = k.rng.uniform(0.04, 0.14)
            leaf = lin(k.rng.choice((0xA74823, 0xE29D42, 0xF2C445, 0xAD6427)))
            art.face(
                (pos(x - r, y, 0.105), pos(x, y - r, 0.105), pos(x + r, y, 0.118), pos(x, y + 0.42 * r, 0.105)),
                (leaf,) * 4,
            )


def benches(k, art, d, v):
    a = Site(k, art, d, v)
    for x in (-0.82, 0.82):
        a.beam((x, -0.28, 0), (x, 0.21, 0.84), 0.063, 0.058, IRON)
        a.beam((x, 0.24, 0), (x, -0.2, 0.44), 0.063, 0.058, IRON)
        a.box(x, 0, 0.63, 0.075, 0.46, 0.057, IRON)
        a.box(x, -0.20, 0.42, 0.051, 0.052, 0.22, IRON)
        a.box(x, 0, 0.39, 0.072, 0.65, 0.07, IRON)
    for y in (-0.24, -0.09, 0.06, 0.21):
        a.box(0, y, 0.455, 2.2, 0.128, 0.044, GREEN)
    for z in (0.685, 0.856):
        a.box(0, 0.20, z, 2.2, 0.062, 0.14, GREEN)


def street(k, art, signs):
    def lantern(d, offset, signal=False):
        a = Site(k, art, d, offset)
        for z, b, t, h in (
            (-0.16, 0.26, 0.232, 0.35),
            (0.19, 0.16, 0.14, 0.82),
            (1.01, 0.195, 0.175, 0.085),
            (1.09, 0.11, 0.06, 2.58),
            (3.67, 0.12, 0.115, 0.11),
        ):
            a.post(0, 0, z, b, t, h, IRON)
        if signal:
            side = 1 if offset < 0 else -1
            y = side * 0.57
            yellow = lin(0xE9A637)
            a.box(0, y * 0.5, 3.29, 0.105, 0.64, 0.1, IRON)
            a.box(0, y, 2.65, 0.27, 0.48, 1.32, yellow)
            for i, c in enumerate((0x43EC7F, 0x644122, 0x582B20)):
                z = 2.91 + i * 0.406
                a.box(-0.15, y, z - 0.16, 0.05, 0.32, 0.32, IRON)
                a.oval(-0.19, y, z, 0.077, 0.133, 0.133, lin(c), 10)
                a.box(-0.27, y, z + 0.14, 0.25, 0.32, 0.052, yellow)
            return
        a.post(0, 0, 3.78, 0.156, 0.264, 0.47, IVORY)
        a.post(0, 0, 4.24, 0.288, 0.088, 0.17, IRON)
        a.post(0, 0, 4.38, 0.071, 0.035, 0.123, IRON)
        for i in range(4):
            x, y = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2)
            a.beam((0.158 * x, 0.158 * y, 3.78), (0.272 * x, 0.272 * y, 4.26), 0.035, 0.033, IRON)

    for d in CROSSINGS:
        for v in (6.42, -6.42):
            lantern(d + 3.4, v, True)
    for d in (45, 78, 123, 151, 1201, 1282, 2875, 2937, 4053, 4130, 5189, 5781):
        lantern(d, -6.44)
        if d < 500 or 1190 < d < 1310:
            lantern(d, 6.59)
    for d in (62, 100, 128, 176, 1175, 1232, 1263, 1287, 1359, 1450, 2780, 2868, 2931, 4100):
        benches(k, art, d, 7.28)
    for d in (90, 1215, 2815, 4140, 5236, 5676):
        a = Site(k, art, d, 7.22)
        for y in (-0.67, 0.67):
            a.box(0, y, -0.07, 0.09, 0.09, 2.07, IRON)
        a.box(0, 0, 1.02, 0.16, 1.69, 1.02, GREEN)
        a.image(signs, -0.085, 0, 1.02, 1.69, 1.02, -math.pi / 2, (0.002, 0.502, 0.498, 0.998))
    # A low retaining wall and the pole-mounted call box beside the opening crossing.
    for d in range(93, 134, 2):
        a = Site(k, art, d, -7.49)
        a.box(0, 0, -0.4, 2.02, 0.46, 1.05, STONE)
        a.box(0, 0, 0.65, 2.06, 0.59, 0.133, IVORY)
    a = Site(k, art, 103, 6.75)
    a.post(0, 0, 0, 0.119, 0.065, 3.27, STONE)
    a.box(0, 0, 2.3, 0.17, 0.46, 0.73, lin(0x275C83))
    for z in (2.57, 2.72):
        a.box(-0.097, 0, z, 0.025, 0.3, 0.062, IVORY)
    a.box(0, 0, 3.1, 0.14, 0.64, 0.55, GLASS)
    a.box(0, 0, 1.08, 0.28, 0.42, 0.46, BRASS)


def skyline(k, art):
    # Two setbacks on the skyline, a red cap on the companion tower.
    for d, v, levels in (
        (1323, 146, 10),
        (1347, 162, 8),
        (1379, 172, 11),
        (2924, 92, 9),
        (2957, 92, 7),
        (4102, 60, 8),
    ):
        a = Site(k, art, d, v)
        w = 21 if levels % 2 else 18
        z = levels * 3.46
        brick = lin(0xA28A73 if levels % 2 else 0xC0AA92)
        a.box(0, 0, -3, w, 16, z + 3, brick)
        for j in range(levels):
            for i in range(-3, 4):
                a.box(i * 2.35, -8.08, j * 3.46 + 0.52, 1.22, 0.16, 1.95, GLASS)
            for i in (-5, -2.5, 0, 2.5, 5):
                a.box(-w / 2 - 0.08, i, j * 3.46 + 0.52, 0.16, 1.21, 1.95, GLASS)
        for j in range(3 if levels % 2 else 1):
            a.box(0, 0, z, w + 0.72, 16.72 - j * 2.3, 0.64, IVORY)
            w -= 3
            a.box(0, 0, z + 0.64, w, 12 - j * 2, 2.24, STONE)
            z += 2.88
        if not levels % 2:
            a.roof(0, 0, z, w + 1.14, 13.0, 4.54, COPPER)
        else:
            a.box(0, 0, z, w + 1.10, 9.0, 0.51, IVORY)
    # The brownstone blocks face the drive, punctuated by stoops and double cornice bands.
    for j in range(31):
        d = 2610 + j * 13
        a = Site(k, art, d, -38 - j % 3)
        tall = 11.95 + j % 4
        brick = lin((0x866252, 0xA17055, 0x845F4C, 0xB08264)[j % 4])
        a.box(0, 0, -1, 11.7, 11.8, tall + 1, brick)
        a.box(0, 0, tall, 12.12, 12.2, 0.58, IRON)
        a.box(0, 0, tall - 0.42, 11.98, 12.15, 0.185, STONE)
        for x in (-3.25, 0, 3.25):
            for z in (2.3, 5.9, 9.5):
                a.box(x, 5.94, z, 1.41, 0.16, 2.0, GLASS)
                a.box(x, 6.03, z - 0.12, 1.62, 0.34, 0.14, STONE)
                a.box(x, 6.04, z + 0.97, 1.4, 0.037, 0.077, IVORY)
        for step in range(5):
            a.box(2.8, 6.2 + step * 0.36, -0.3, 1.95, 0.4, 1.62 - step * 0.25, brick)
        for x in (1.84, 3.76):
            a.beam((x, 6.1, 2.2), (x, 7.7, 0.9), 0.095, 0.095, IRON)


def meadow(k, art):
    # The red brick Picnic House, with a projecting white portico and fanlight.
    a = Site(k, art, 1291, 49)
    brick = lin(0xA55842)
    a.box(0, 0, -1.38, 29, 13, 7.98, brick)
    a.box(0, 0, 0, 29.5, 13.34, 0.7, STONE)
    a.box(0, 0, 6.48, 29.73, 13.65, 0.42, IVORY)
    a.roof(0, 0, 6.87, 30.5, 14.32, 3.66, COPPER)
    for x in (-12, -9, -6, -1.22, 1.22, 6, 9, 12):
        a.box(x, -6.57, 0.87, 2.21, 0.19, 4.22, IVORY)
        a.box(x, -6.69, 1.04, 1.92, 0.16, 3.87, GLASS)
        a.box(x, -6.81, 1.04, 0.096, 0.13, 3.87, IVORY)
        for z in (2.11, 3.28, 4.12):
            a.box(x, -6.86, z, 2.13, 0.1, 0.11, IVORY)
    for x in (-4.15, -2.76, 2.76, 4.15):
        a.post(x, -9.46, 0.27, 0.29, 0.23, 5.41, IVORY, 12)
        a.box(x, -9.46, 0.2, 0.84, 0.84, 0.67, STONE)
        a.box(x, -9.46, 5.41, 0.81, 0.81, 0.31, STONE)
    for i in range(3):
        a.box(0, -8.48 - 0.39 * i, -0.48, 10.1, 4.43, 0.96 - 0.14 * i, STONE)
    a.box(0, -8.36, 5.65, 9.79, 4.13, 0.52, IVORY)
    a.colour(((-4.85, -10.38, 6.15), (4.85, -10.38, 6.15), (0, -10.38, 8.56)), brick)
    for x in (-4.94, 4.94):
        a.beam((x, -8.46, 6.12), (0, -8.46, 8.56), 4.12, 0.36, IVORY)
    for j in range(9):
        x = math.cos(math.pi * j / 8) * 1.26
        z = 6.34 + math.sin(math.pi * j / 8) * 1.26
        a.beam((0, -10.4, 6.34), (x, -10.4, z), 0.14, 0.12, IVORY)
    # Rounded side windows, cornice returns and a brick chimney are
    # visible on the approach before the fanlight comes into view.
    for x in (-14.5, 14.5):
        for y in (-4.25, -1.4, 1.4, 4.25):
            a.box(x, y, 1.02, 0.34, 1.92, 3.83, IVORY)
            a.box(x, y, 1.18, 0.36, 1.67, 3.53, GLASS)
            a.box(x, y, 1.18, 0.4, 0.12, 3.53, IVORY)
            for z in (2.32, 3.54):
                a.box(x, y, z, 0.39, 1.71, 0.093, IVORY)
            a.box(x, y, 4.98, 0.41, 2.31, 0.14, IVORY)
    for x in (-11, 11):
        a.box(x, 3.74, 6.5, 1.29, 1.27, 3.76, brick)
        a.box(x, 3.74, 10.26, 1.45, 1.51, 0.26, STONE)
    a.box(0, -6.76, 5.81, 29.62, 0.48, 0.22, IVORY)
    for x in (-3.6, 3.6):
        a.post(x, -7, 3.94, 0.17, 0.24, 0.42, IVORY)
        a.post(x, -7, 4.36, 0.28, 0.065, 0.25, IRON)
    # Checkered blankets and baskets between the dog's run and the diamonds.
    for i, (d, v) in enumerate(
        ((1210, 11), (1248, 24), (1257, 31), (1265, 20), (1272, 14), (1284, 23), (1307, 16), (1335, 29))
    ):
        a = Site(k, art, d, v)
        cloth = lin((0xC96759, 0x678EAA, 0xE2A553)[i % 3])
        a.box(0, 0, -0.24, 2.99, 2.26, 0.35, cloth)
        for u in (-1.21, -0.45, 0.45, 1.21):
            a.box(u, 0, 0.11, 0.125, 2.25, 0.021, IVORY)
        for y in (-0.89, 0, 0.89):
            a.box(0, y, 0.11, 2.99, 0.097, 0.024, IVORY)
        a.box(0.93, -0.43, 0.12, 0.7, 0.55, 0.46, WOOD)
        a.box(0.93, -0.43, 0.58, 0.73, 0.57, 0.061, IVORY)
        guest(a, -0.36, -0.9, lin(0xB5493E if i % 2 else 0x39608A), i)
        if i % 2:
            guest(a, 1.43, 1.19, lin(0x456351), i + 1)
    a = Site(k, art, 1248, 47)
    # Batter's screen, the diagonal backstop net and short side returns.
    for x in range(-5, 6, 2):
        a.post(x, -3, 0, 0.056, 0.047, 3.75, IRON, 5)
        a.beam((x, -3, 3.75), (x, -2.32, 4.65), 0.083, 0.087, IRON)
    for y, z in ((-3, 0.22), (-3, 3.75), (-2.32, 4.64)):
        a.box(0, y, z, 10, 0.075, 0.075, IRON)
    for x in range(-10, 6):
        for z, q in ((0.24, 3.74), (3.74, 0.24)):
            a.beam((x * 0.5, -3, z), ((x + 4) * 0.5, -3, q), 0.022, 0.019, IRON)
    for x in (-5, 5):
        a.beam((x, -3, 3.75), (x * 1.6, 1.2, 3.0), 0.085, 0.085, IRON)
        a.post(x * 1.6, 1.2, -0.2, 0.055, 0.055, 3.2, IRON)
    for x, y in ((0, 1), (-8, 10), (8, 10), (0, 19)):
        a.box(x, y, -0.146, 0.72, 0.72, 0.31, IVORY, math.pi / 4)
    guest(a, 0, 2, IVORY)
    guest(a, 2, 10, COPPER, 1)


def eagle(a, x, y):
    a.box(x, y, -1, 2.5, 2.5, 1.66, STONE)
    for z, r, s, t, c in (
        (0.66, 1.32, 1.21, 0.44, IRON),
        (1.1, 1.13, 0.98, 0.57, STONE),
        (1.67, 0.84, 0.62, 5.2, STONE),
        (6.87, 0.72, 0.94, 0.49, IVORY),
    ):
        a.post(x, y, z, r, s, t, c, 12)
    for i in range(5):
        a.post(x, y, 1.78 + i, 0.89 - 0.04 * i, 0.89 - 0.04 * i, 0.091, IVORY)
    a.box(x, y, 7.32, 2.31, 2.31, 0.41, STONE)
    a.globe(x, y, 8.06, 0.48, GREEN)
    a.oval(x, y, 8.99, 0.39, 0.38, 0.79, BRONZE)
    a.beam((x - 0.37, y, 9.48), (x - 0.86, y + 0.14, 9.47), 0.21, 0.21, BRASS)
    a.oval(x - 0.28, y, 9.55, 0.29, 0.25, 0.29, BRONZE)
    for side in (-1, 1):
        for j in range(6):
            a.beam(
                (x, y + 0.21 * side, 9.24),
                (x + 0.05 * j, y + (1.94 - j * 0.061) * side, 9.09 + j * 0.29),
                0.13,
                0.41,
                BRONZE,
            )


def chariot(a, z):
    # Four horses, raised forelegs and reins pull the eye to Columbia's wreath.
    a.box(0, 0, z, 6.2, 11.22, 0.37, BRONZE)
    for i, y in enumerate((-3.64, -1.32, 1.32, 3.64)):
        offset = (1 if y > 0 else -1) * 0.83
        a.oval(-1.28, y, z + 2.52, 0.86, 0.77, 0.91, BRONZE, 9)
        a.oval(-2.09, y + offset, z + 3.76, 0.59, 0.45, 0.52, BRONZE, 8)
        a.oval(-2.96, y + offset * 1.38, z + 3.21, 0.34, 0.34, 0.36, BRONZE, 9)
        a.oval(-0.32, y, z + 2.07, 1.84, 0.7, 0.94, BRONZE, 10)
        a.beam((-1.34, y, z + 2.24), (-2.09, y + offset, z + 3.73), 0.74, 0.94, BRONZE)
        a.beam((-1.98, y + offset, z + 3.66), (-2.98, y + offset * 1.38, z + 3.22), 0.55, 0.59, BRONZE)
        for side in (-1, 1):
            a.beam(
                (-2, y + offset + side * 0.18, z + 3.76),
                (-2.07, y + offset + side * 0.27, z + 4.19),
                0.18,
                0.18,
                BRONZE,
            )
            for j, x in enumerate((-1.44, 0.71)):
                lifted = not j and (side == 1) == (i % 2 == 0)
                limb = y + 0.41 * side
                knee = (x - (1.04 if lifted else -0.19), limb, z + (1.77 if lifted else 1.16))
                a.beam((x, limb, z + 2.05), knee, 0.33, 0.36, BRONZE)
                a.beam(
                    knee,
                    (x + (-0.59 if lifted else 0.43), limb + 0.19 * side, z + (1.06 if lifted else 0.31)),
                    0.24,
                    0.29,
                    BRONZE,
                )
        a.beam((-2.35, y + offset, z + 3.22), (0.62, y * 0.19, z + 4.65), 0.089, 0.088, BRONZE)
    for sign in (-1, 1):
        a.oval(0.29, sign * 1.52, z + 2.28, 0.52, 0.41, 1.1, BRONZE)
        a.beam((0.71, sign * 1.07, z + 3.38), (0.28, sign * 3.48, z + 5.35), 0.45, 0.28, BRONZE)
    a.box(1.23, 0, z + 0.34, 2.75, 3.92, 2.01, BRONZE)
    a.post(0.9, 0, z + 2.30, 1.17, 0.58, 2.86, BRONZE, 11)
    a.globe(0.89, 0, z + 5.55, 0.47, BRONZE)
    a.beam((0.73, -0.42, z + 4.88), (0.18, -1.38, z + 6.24), 0.29, 0.33, BRONZE)
    a.beam((0.73, 0.42, z + 4.88), (-0.36, 1.26, z + 4.43), 0.32, 0.3, BRONZE)

    def wreath(i):
        angle = i * math.tau / 12
        return 0.15, -1.38 + 0.52 * math.sin(angle), z + 6.72 + 0.57 * math.cos(angle)

    for i in range(12):
        a.beam(wreath(i), wreath(i + 1), 0.18, 0.19, BRONZE)


def figures(a, y):
    # Recessed bronze tableaux. Three pairs of ascending figures frame a
    # larger central figure. Relief comes from overlapping torsos and cloaks.
    for i in range(7):
        x = -5.02 - 0.82 * (i % 2)
        u = y + (i - 3) * 0.73
        link = abs(i - 3)
        foot = 3.42 + 1.07 * (3 - link)
        tone = lin(0x535B4B if i % 2 else 0x4C483A)
        a.post(x, u, 3.54, 0.53, 0.34, foot - 3.1, BRONZE)
        a.post(x, u, foot + 0.91, 0.45, 0.6, 1.24, tone)
        a.oval(x - 0.02, u, foot + 2.47, 0.32, 0.34, 0.45, tone, 9)
        a.post(x, u, foot + 2.69, 0.36, 0.26, 0.21, BRONZE)
        for side in (-1, 1):
            knee = (x - 0.41, u + side * 0.27, foot + 0.61)
            a.beam((x, u + 0.2 * side, foot + 1.04), knee, 0.44, 0.41, BRONZE)
            a.beam(knee, (x - 0.28, u + 0.28 * side, foot + 0.14), 0.32, 0.35, tone)
            wrist = (x - 0.49, u + 0.71 * side, foot + 2.28 + 0.51 * math.sin(i * side))
            a.beam((x, u + 0.34 * side, foot + 1.92), wrist, 0.28, 0.31, tone)
            a.oval(*wrist, 0.22, 0.2, 0.22, tone)
    for side in (-1, 1):
        for i in range(4):
            a.beam(
                (-5.71, y + side * 0.32, 8.22),
                (-5.71, y + side * (0.98 + 0.27 * i), 10.87 - 0.57 * i),
                0.22,
                0.42,
                BRONZE,
            )


def inscription(a):
    # Individual recessed strokes remain sharp on the stone at grazing angles.
    # Each point in a glyph is one digit on a three-by-three grid.
    strokes = {
        "T": "02 17",
        "O": "02860",
        "H": "06 28 35",
        "E": "2068 35",
        "D": "601576",
        "F": "602 35",
        "N": "6082",
        "R": "60253 48",
        "S": "203586",
        "U": "0682",
        "I": "02 17 68",
    }
    words = "TO THE DEFENDERS OF THE UNION"

    def point(index, char):
        y = (len(words) / 2 - index) * 0.68 - (int(char) % 3) * 0.22
        return -5.027, y, 20.18 - (int(char) // 3) * 0.41

    for i, glyph in enumerate(words):
        for line in strokes.get(glyph, "").split():
            for u, v in pairwise(line):
                a.beam(point(i, u), point(i, v), 0.095, 0.095, BRONZE)


def plaza(k, art):
    # Turn the arch toward the approach. The nearest footing stays outside the drive.
    a = Site(k, art, 2904, 26, height(2904), 0.4)
    a.box(0, 0, -1.86, 21, 31, 1.99, STONE)
    for step in range(-3, 4):
        a.box(-8.43, step * 1.02, 0.32, 4.19, 0.55, 0.041, IVORY)
    for step in (-1, 1):
        guest(a, -8, step * 5.47, GREEN if step == 1 else COPPER, 2)
    for j in range(-8, 9):
        a.box(0, j * 1.38, 0.32, 15.9, 0.025, 0.014, STONE)
    a.box(0, 0, -1.88, 16, 26, 2.2, IVORY)
    radius = 5.34
    for y in (-8.67, 8.67):
        a.box(0, y, 0, 9.3, 6.51, 1.25, IRON)
        a.box(0, y, 1.25, 8.4, 6.66, 16.11, STONE)
        for row in range(20):
            a.box(-4.23, y, 1.3 + row * 0.77, 0.084, 6.63, 0.057, lin(0x998B77))
        for step in (-2.31, 0, 2.31):
            for x in (-4.20, 4.20):
                a.post(x, y + step, 1.25, 0.72, 0.57, 12.55, IVORY, 12)
                a.box(x, y + step, 1.25, 1.53, 1.53, 1.41, STONE)
                a.box(x, y + step, 13.68, 1.46, 1.46, 0.71, IVORY)
        a.box(-4.6, y, 2.8, 2.21, 5.81, 0.9, STONE)
        figures(a, y)
        for yy in (-1.36, 1.36):
            a.oval(-4.54, y + yy, 11.77, 0.05, 0.93, 0.94, BRASS, 12)
            a.oval(-4.63, y + yy, 11.77, 0.09, 0.73, 0.73, BRONZE, 12)

    def vault(x, t, r=radius):
        return a.p(x, r * math.cos(t), 9.91 + r * math.sin(t))

    for j in range(29):
        u = math.pi * j / 29
        v = math.pi * (j + 1) / 29
        for x in (-4.2, 4.2):
            art.face(
                (
                    vault(x, u),
                    vault(x, v),
                    a.p(x, radius * math.cos(v), 17.36),
                    a.p(x, radius * math.cos(u), 17.36),
                ),
                (STONE,) * 4,
            )
        art.face((vault(-4.2, u), vault(4.2, u), vault(4.2, v), vault(-4.2, v)), (lin(0x978B78),) * 4)
        outer = 7.03 if j == 14 else 6.38
        art.face(
            (vault(-4.37, u), vault(-4.37, v - 0.008), vault(-4.37, v - 0.008, outer), vault(-4.37, u, outer)),
            (IVORY,) * 4,
        )
        if j % 2 == 0:
            for x in (-2.6, 0, 2.6):
                art.face(
                    (vault(x - 1, u, 5.26), vault(x + 1, u, 5.26), vault(x + 1, v, 5.26), vault(x - 1, v, 5.26)),
                    (DARK,) * 4,
                )
    for z, w, t in ((17.26, 24.43, 1.19), (18.45, 22.7, 2.64), (21.09, 24.44, 0.80), (21.89, 23.7, 0.37)):
        a.box(0, 0, z, 9.97, w, t, STONE)
    for y in range(-11, 12):
        a.box(-5.03, y, 17.28, 0.37, 0.39, 0.63, IVORY)
        a.box(-5, y, 20.81, 0.42, 0.59, 0.34, IVORY)
    inscription(a)
    chariot(a, 22.43)
    for y in (-10.84, 10.84):
        eagle(a, -13, y)
    # Bailey Fountain seen through the coffered vault.
    a.post(26, 0, -2, 8.64, 8.82, 2.83, lin(0xBD9A87), 32)
    a.post(26, 0, 0.83, 8.06, 8.06, 0.076, lin(0x7199A7), 32)
    a.post(26, 0, 0.83, 2.74, 1.09, 2.27, STONE, 9)
    for side in (-1, 1):
        a.post(26, 0.54 * side, 3, 0.53, 0.35, 2.43, BRONZE, 7)
        a.globe(26, 0.54 * side, 5.71, 0.32, BRONZE)
        for i in range(10):
            a.beam(
                (26, side * (1 + i * 0.52), 0.91 + 4.9 * math.sin(i * math.pi / 10)),
                (26, side * (1 + (i + 1) * 0.52), 0.91 + 4.9 * math.sin((i + 1) * math.pi / 10)),
                0.128,
                0.135,
                IVORY,
            )


def market(k, art, signs):
    cloths = [lin(c) for c in (0x305E4C, 0xFFF5E3, 0xA64133, 0x31547D, 0xFFF4E2)]
    fruit = [lin(c) for c in (0xDC3224, 0x8FB73A, 0xEDAF28, 0x62833D)]
    for row in range(2):
        for j in range(13):
            d = 4074 + (j - 6) * 11 + row * 4
            a = Site(k, art, d, 13.6 + row * 12)
            cloth = cloths[(j + row) % 5]
            a.box(0, 0, -0.4, 7.22, 5.61, 0.53, WOOD)
            for x in (-3.41, 3.41):
                for y in (-2.53, 2.53):
                    a.post(x, y, 0, 0.063, 0.063, 2.91, IRON, 5)
            corners = [(x, y, 2.92) for x, y in ((-3.72, -2.8), (3.72, -2.8), (3.72, 2.8), (-3.72, 2.8))]
            for p, q in zip(corners, corners[1:] + corners[:1]):
                a.colour((p, q, (0, 0, 4.59)), cloth)
                a.beam(p, q, 0.09, 0.12, IRON)
            for stripe in range(18):
                a.box(-3.51 + stripe * 0.413, -2.8, 2.56, 0.418, 0.075, 0.36, cloth if stripe % 2 else IVORY)
            index = (j + row) % 3 + 1
            u = (index % 2) / 2
            v = (1 - index // 2) / 2
            a.box(0, -2.76, 2.92, 3.62, 0.17, 0.84, IRON)
            a.image(signs, 0, -2.87, 2.93, 3.58, 0.82, 0, (u + 0.002, v + 0.002, u + 0.498, v + 0.498))
            a.box(0, -1.7, 0.12, 5.96, 1.12, 0.86, cloth)
            a.box(0, -1.7, 0.98, 6.15, 1.27, 0.11, IVORY)
            for i in range(-2, 3):
                x = i * 1.12
                c = fruit[(i + j) % 4]
                a.box(x, -1.86, 1.09, 1.023, 0.96, 0.27, WOOD)
                a.box(x, -1.86, 1.31, 0.92, 0.84, 0.18, c)
                if row == 0 and 3 <= j <= 9:
                    for z in (1.14, 1.29):
                        a.box(x, -2.36, z, 1.07, 0.063, 0.088, BRASS)
                    for p in (-0.3, 0, 0.3):
                        for q in (-0.17, 0.12):
                            a.oval(x + p, -1.89 + q, 1.5, 0.155, 0.147, 0.152, c, 6)
                    a.box(x, -2.41, 1.18, 0.31, 0.07, 0.189, IVORY)
                    a.box(x, -2.46, 1.23, 0.19, 0.023, 0.051, IRON)
            if row == 0 and j == 6:
                a.beam((0, -2.8, 2.91), (0, -3.12, 2.91), 0.112, 0.11, IRON)
                # Suspended pan below this hook belongs to BrooklynPark.
                a.box(0, -3.12, 2.40, 0.069, 0.07, 0.53, IRON)
            guest(a, 1.14, -0.51, cloths[(j + 2) % 5])
            guest(a, -2.61, -4.58, cloths[(j + 4) % 5], j)
            if row == 0:
                guest(a, 2.59, -3.9, cloths[(j + 3) % 5], j + 1)
    for d in (3998, 4057, 4110):
        a = Site(k, art, d, 34)
        a.box(0, 0, 0.54, 6.74, 2.63, 2.37, COPPER)
        a.box(3.82, 0, 0.63, 1.98, 2.52, 1.94, IVORY)
        a.box(3.83, -1.3, 1.52, 1.52, 0.096, 0.83, GLASS)
        a.box(0, -1.33, 1.23, 4.17, 0.088, 1.28, IRON)
        a.box(0, -1.83, 2.46, 4.4, 1.26, 0.11, IVORY)
        for x in (-2.15, 3.15):
            for y in (-1.23, 1.23):
                a.oval(x, y, 0.54, 0.54, 0.246, 0.54, IRON, 10)


def lake(k, art, water):
    # A single water level reaches beyond the sloping terrain on both banks.
    for d in range(4760, 5960, 5):
        pts = [pos(t, v, WATER - height(t)) for t, v in ((d, 8), (d + 5, 8), (d + 5, 161), (d, 161))]
        picture(water, pts, ((0, 0), (1, 0), (1, 1), (0, 1)))
        water.colours[-4:] = [lin(0x69979B), lin(0x679697), lin(0x416764), lin(0x496E60)]
    # Pink coping, turned cast iron feet and collars at each rail joint.
    for start, end in ((5090, 5224), (5668, 5796)):
        for d in range(start, end, 3):
            a = Site(k, art, d, 8.04)
            a.box(0, 0, -1.89, 3.065, 0.66, 1.98, lin(0xAE8377))
            a.box(0, 0, 0.025, 3.06, 0.73, 0.19, lin(0xD0AB94))
            a.box(0, 0, 0.21, 0.36, 0.36, 0.085, IRON)
            a.post(0, 0, 0.29, 0.13, 0.062, 0.41, IRON, 6)
            a.oval(0, 0, 0.72, 0.134, 0.118, 0.122, IRON)
            a.box(0, 0, 0.68, 3.04, 0.094, 0.094, IRON)
    for d in (*range(4960, 5114, 6), *range(5187, 5654, 6), *range(5772, 5851, 5)):
        a = Site(k, art, d, 14.5, WATER)
        for i in range(4):
            a.oval(
                i * 1.21,
                k.rng.uniform(-1, 2),
                -0.2,
                k.rng.uniform(0.46, 1.5),
                1.46,
                0.84,
                STONE if i % 2 else BRONZE,
            )
        for i in range(9):
            x = k.rng.uniform(-1, 1)
            a.beam((x, 1, -0.12), (2 * x, 1.43, k.rng.uniform(0.52, 1.42)), 0.086, 0.11, lin(0x77853D))
    # The rustic timber shelter looks across to the near bridge abutment.
    a = Site(k, art, 5205, 24, WATER)
    a.post(0, 0, -1.8, 5.74, 5.47, 2.69, STONE)
    a.post(0, 0, 0.89, 5.51, 5.51, 0.24, WOOD)
    for n in range(8):
        theta = n * math.tau / 8
        x, y = 4.73 * math.cos(theta), 4.73 * math.sin(theta)
        a.post(x, y, 1.1, 0.167, 0.19, 3.9, WOOD)
        for s in (-1, 1):
            a.beam((x, y, 3.29), (x + s * 0.24 * y, y - s * 0.24 * x, 5.04), 0.188, 0.19, WOOD)
    a.post(0, 0, 4.93, 5.96, 0.16, 3.66, DARK)
    a.post(0, 0, 8.58, 0.24, 0.11, 0.57, WOOD)
    # Lullwater Bridge on a shallow arch with openwork spandrels.
    a = Site(k, art, 5189, 64, WATER)
    for side in (-1, 1):
        y = 24 * side
        a.oval(0, y + 5 * side, -1, 21, 16, 2.74, GREEN, 16)
        a.box(0, y, -1.26, 10.51, 7.49, 4.39, BRONZE)
        for i in range(3):
            a.box(0, y, i * 0.79, 10.73, 7.76, 0.12, STONE)
        a.box(0, y, 3.04, 11.1, 8.19, 0.44, STONE)
        a.box(0, y, 3.49, 6.5, 7.31, 0.46, WOOD)
        for x in (-4.73, 4.73):
            a.box(x, y, 3.43, 1.2, 6.0, 1.16, STONE)
            a.box(x, y, 4.52, 1.43, 6.16, 0.31, IVORY)
    jade = lin(0x508276)

    def rise(y):
        return 3.71 - 2.83 * (y / 21) ** 2

    for i in range(-14, 14):
        y = i * 1.5
        t = y + 1.5
        a.box(0, y + 0.75, 4.11, 5.71, 1.53, 0.34, WOOD)
        for x in (-2.77, 2.77):
            a.beam((x, y, rise(y)), (x, t, rise(t)), 0.56, 0.46, jade)
            a.box(x, y, rise(y), 0.18, 0.15, 5.56 - rise(y), jade)
            a.box(x, y + 0.75, 4.19, 0.28, 1.55, 0.21, jade)
            a.box(x, y + 0.75, 5.46, 0.26, 1.54, 0.14, BRASS)
            for side in (-1, 1):
                a.beam((x, y, 4.93 + 0.53 * side), (x, t, 4.93 - 0.53 * side), 0.086, 0.096, BRASS)
            if i % 3 == 0:
                a.oval(x - 0.11, y, 4.94, 0.15, 0.26, 0.26, BRASS)


def boathouse(k, art, front):
    a = Site(k, art, 5746, 40, WATER, -0.57)
    a.box(0, 0, -1.14, 41, 17, 2.08, STONE)
    a.box(0, 0, -0.08, 41, 20.8, 0.51, WOOD)
    for i in range(4):
        a.box(0, -7.2 - i * 0.44, 0.42, 37, 0.77, 0.68 - i * 0.15, STONE)
    a.box(0, 0, 1.04, 36, 12, 6.82, IVORY)
    a.box(0, 0.6, 7.73, 22.91, 9.11, 3.78, IVORY)
    a.roof(0, 0.6, 11.42, 24.1, 10.34, 1.57, COPPER)
    # The local glazing atlas becomes a recessed layer behind mouldings, lights and gallery.
    a.image(front, 0, -6.09, 0.99, 36.46, 11.81, 0, (0.002, 0.006, 0.998, 0.997))
    a.box(0, -6.18, 7.06, 36.9, 0.52, 0.37, STONE)
    a.box(0, -6.23, 7.44, 37.1, 0.55, 0.22, IVORY)
    a.box(0, -6.16, 8.34, 36.64, 0.35, 0.19, IVORY)
    for i in range(-5, 5):
        x = (i + 0.5) * 3.76
        a.post(x, -6.085, 1.12, 0.265, 0.231, 5.74, IVORY, 10)
        a.box(x, -6.1, 6.75, 0.67, 0.58, 0.33, STONE)
        a.box(x, -6.29, 7.65, 0.53, 0.41, 0.88, IVORY)
        a.post(x, -7.02, 1.01, 0.275, 0.184, 0.44, GREEN)
        a.post(x, -7.02, 1.45, 0.105, 0.075, 2.83, GREEN)
        a.post(x, -7.02, 4.28, 0.11, 0.243, 0.24, GREEN)
        a.globe(x, -7.02, 4.89, 0.385, lin(0xFFE695))
    for i in range(-4, 5):
        x = i * 3.76
        for j in range(9):
            u, v = j * math.pi / 9, (j + 1) * math.pi / 9
            a.beam(
                (x + 1.4 * math.cos(u), -6.14, 4.88 + 1.4 * math.sin(u)),
                (x + 1.4 * math.cos(v), -6.14, 4.88 + 1.4 * math.sin(v)),
                0.18,
                0.19,
                IVORY,
            )
        a.box(x, -6.146, 1.1, 0.093, 0.104, 3.8, IVORY)
    for x in (-10.9, 10.9):
        a.box(x, 0.92, 11.08, 0.99, 0.99, 2.13, IVORY)
        a.box(x, 0.92, 13.1, 1.2, 1.2, 0.31, IVORY)
    for x in range(-9, 10, 3):
        a.post(x, -6.49, 7.57, 0.057, 0.058, 2.73, IVORY, 5)
        a.box(x, -6.34, 7.88, 2.86, 0.26, 0.089, IVORY)
    for i in range(66):
        a.post(-16.25 + i * 0.5, -6.26, 7.55, 0.06, 0.059, 0.84, IVORY, 5)
    for i in range(54):
        x = -9.45 + 0.35 * i
        c = IVORY if i % 2 else GREEN
        a.box(x, -6.14, 10.27, 0.35, 2.14, 0.12, c)
        a.box(x, -7.14, 10.01, 0.35, 0.094, 0.31, c)
    for x in range(-20, 21, 2):
        a.post(x, -10, 0.42, 0.066, 0.066, 0.72, IRON, 5)
    picture(
        front,
        (a.p(-18, -10.4, 0.042), a.p(18, -10.4, 0.042), a.p(11, -25.1, 0.042), a.p(-11, -25.1, 0.042)),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )


def scenery(k):
    art = Painted(k)
    trees = pictured(k, "BrooklynCanopy")
    signs = pictured(k, "BrooklynSigns")
    front = pictured(k, "AudubonFacade")
    water = pictured(k, "Lullwater")
    grove(k, art, trees)
    street(k, art, signs)
    skyline(k, art)
    meadow(k, art)
    plaza(k, art)
    market(k, art, signs)
    lake(k, art, water)
    boathouse(k, art, front)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 5.6,
    "land": {"mid": 0x839957},
    "sky": [0xEBDDBF, 0xE5E4D4, 0xC7DFDF, 0x9DC8D9, 0x79B5D1],
    "haze": 0xD8D9BC,
    "light": [0xFFEBBD, 2.3],
    "fill": [0xBDD4DE, 0x939477],
    "sun_radius": 7,
    "sun_altitude": 0.72,
    "sun_azimuth": -0.82,
}
