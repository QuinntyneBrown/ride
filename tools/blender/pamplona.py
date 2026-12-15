"""The dawn encierro: Plaza Consistorial, Mercaderes into Estafeta, and the callejón."""

import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

TURN = 3180
PORTAL = 8984


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(length, d))
        variation = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        return (
            429
            + 13 * smooth(0, 960, d)
            + 9 * smooth(960, 3170, d)
            + 4 * smooth(3320, 6330, d)
            + 0.00038 * variation
            + 0.44 * math.sin(d / 312)
        )

    def heading(d):
        gentle = (0.09 * math.sin(d / 182) + 0.07 * math.sin(d / 408)) * (
            1 - smooth(3100, 3150, d) + smooth(3220, 3280, d)
        )
        return gentle - math.pi * 0.5 * smooth(TURN - 10, TURN + 10, d)

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        z = height(d)
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
    return rows, stages, length, mean, 0.04


def width(d):
    return (
        4.37
        + 7.5 * smooth(1440, 1510, d) * (1 - smooth(1614, 1695, d))
        + 2.2 * smooth(6940, 7090, d) * (1 - smooth(7270, 7380, d))
    )


EXIT = PORTAL + 25
CENTRE = EXIT + 37
IRON = 0x282631
STONE = 0xC6B59B
CREAM = 0xFCE5BC
BROWN = 0x725342
GOLD = 0xFFBA36
GREEN = 0x266356
RED = 0xBB132E
GLASS = 0x26303A
SIDE = (-1, 1)
FACING = -math.pi / 2


def road(r, st, length, col, bc):
    b = bc.Builder("EstafetaSetts", "terrain")
    b.colours = []
    b.uvs = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        if d >= EXIT - 1:
            break
        j = i + 1
        # Follow the course normals on the outside of the turn. Keep the
        # inside verge narrow so the wedges do not fold over one another.
        for left, right, z, c in (
            (-1.17, 1.17, 0.012, 0xAA9884),
            (-1, 1, 0.06, 0x687482),
            (-1, -0.90, 0.067, 0x4E5A63),
            (0.90, 1, 0.067, 0x4E5A63),
        ):
            loc = ((i, left), (j, left), (j, right), (i, right))
            vs = [(n, v * width(r.s[n]["d"])) for n, v in loc]
            b.quad(*(r.at(n, v, z) for n, v in vs))
            b.colours.extend([lin(c if d < PORTAL else 0x7E6852)] * 4)
            b.uvs.extend((r.s[n]["d"] / 2.96, v / 1.48) for n, v in vs)
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Old town ground", "terrain")
    b.colours = []
    for i in range(0, len(r.s) - 2, 2):
        j = i + 2
        d = r.s[i]["d"]
        sand = d >= EXIT - 2
        for a, e in ((-72, -10), (-10, 10), (10, 72)):
            z = 0.049 if sand else -0.052
            c = 0xDFB276 if sand else 0x989185
            pts = (r.at(i, a, z), r.at(j, a, z), r.at(j, e, z), r.at(i, e, z))
            b.quad(*pts)
            b.colours.extend([lin(c)] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.15

    return None, sample


def tile(mesh, vertices, index, cols, rows):
    u = index % cols / cols
    v = 1 - (1 + index // cols) / rows
    picture(
        mesh,
        vertices,
        (
            (u + 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 1 / rows - 0.003),
            (u + 0.003, v + 1 / rows - 0.003),
        ),
    )


class Plot:
    """A level frontage. Local x goes right as seen from the road, y goes into the lot."""

    def __init__(self, scene, d, v, up=0, yaw=None, along=0):
        self.s = scene
        self.art = scene.art
        self.origin, self.h = site(scene.k, d, v)
        self.z = up
        self.along = along
        self.yaw = (0 if v > 0 else math.pi) if yaw is None else yaw
        self.c, self.sn = math.cos(self.yaw), math.sin(self.yaw)

    def at(self, x, y, z=0):
        return self.origin(self.along + self.c * x - self.sn * y, self.sn * x + self.c * y, z + self.z)

    def box(self, x, y, z, w, depth, height, c, a=0):
        self.art.box(self.at(x, y, z), (w, depth, height), self.h + self.yaw + a, lin(c))

    def post(self, x, y, z, r, height, c, top=None, n=8):
        tone = lin(c)
        self.art.tube(self.at(x, y, z), r, r if top is None else top, height, tone, tone, n, tone)

    def bar(self, a, b, w, c):
        beam(self.art, self.at(*a), self.at(*b), w, w, lin(c))

    def face(self, pts, c):
        self.art.face([self.at(*p) for p in pts], (lin(c),) * len(pts))

    def label(self, x, y, z, w, h, index, a=0):
        ca, sa = math.cos(a), math.sin(a)
        mesh, cols, rows = self.s.signs, 4, 6
        tile(
            mesh,
            [
                self.at(x + t * ca, y + t * sa, z + up)
                for t, up in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))
            ],
            index,
            cols,
            rows,
        )

    def disk(self, x, y, z, r, c, n=14):
        self.face(
            [(x + r * math.cos(j * math.tau / n), y, z + r * math.sin(j * math.tau / n)) for j in range(n)], c
        )

    def panel(self, mesh, x, y, z, w, h, u=0, span=1, a=0, bottom=0, top=1):
        dx, dy = math.cos(a) * w * 0.5, math.sin(a) * w * 0.5
        picture(
            mesh,
            [self.at(x + dx * t, y + dy * t, z + up) for t, up in ((-1, 0), (1, 0), (1, h), (-1, h))],
            ((u + 0.002, bottom), (u + span - 0.002, bottom), (u + span - 0.002, top), (u + 0.002, top)),
        )

    def ring(self, x, y, z, r, w, c, n=20):
        for j in range(n):
            self.face(
                [
                    (x + math.sin(k * math.tau / n) * a, y, z + math.cos(k * math.tau / n) * a)
                    for a, k in ((r, j), (r, j + 1), (r - w, j + 1), (r - w, j))
                ],
                c,
            )

    def lamp(self, x, y, z=0.05):
        self.post(x, y, z, 0.213, 0.51, IRON, 0.148, 6)
        self.post(x, y, z + 0.51, 0.112, 2.68, 0x34443E, 0.064, 6)
        self.post(x, y, z + 3.19, 0.13, 0.32, IRON, 0.313, 6)
        self.post(x, y, z + 3.51, 0.23, 0.68, 0xFFE39B, 0.335, 6)
        self.post(x, y, z + 4.19, 0.396, 0.32, IRON, 0.047, 6)
        for sign in SIDE:
            self.bar((x + sign * 0.22, y, z + 3.5), (x + sign * 0.31, y, z + 4.2), 0.035, IRON)

    def plane_tree(self, x, y, h):
        self.post(x, y, -0.37, 0.236, h * 0.71, BROWN, 0.15, 7)
        for i in range(7):
            a = i * math.tau / 7
            u = x + math.cos(a) * 0.198 * h
            v = y + math.sin(a) * 0.18 * h
            z = h * (0.672 + 0.071 * math.cos(i * 12.13 + x))
            self.bar((x, y, h * 0.36), (u, v, z), 0.135, BROWN)
            self.canopy(u, v, z, h * 0.186, h * 0.36, (0x59773A, 0x657E35, 0x87933B)[i % 3])
        self.canopy(x, y, h * 0.81, h * 0.215, h * 0.37, 0x788F33)

    def canopy(self, x, y, z, width, high, c):
        # Irregular crowns with sunlit upper leaves.
        ring = []
        for j in range(7):
            a = j * math.tau / 7
            radius = width * (1 + 0.123 * math.cos(17 * a + x + z))
            ring.append(
                self.at(
                    x + radius * math.cos(a), y + radius * math.sin(a), z + high * 0.17 * math.sin(a * 3 + y)
                )
            )
        dark = lin(0x34402B)
        light = lin(c)
        shade = tuple(t * 0.54 for t in light[:3]) + (1,)
        top = self.at(x + 0.12 * width, y, z + high * 0.57)
        bottom = self.at(x, y, z - high * 0.51)
        for j, b in enumerate(ring):
            a = ring[j - 1]
            self.art.face((a, b, top), (shade, light, light))
            self.art.face((b, a, bottom), (light, shade, dark))

    def figure(self, x, y, z, s, c):
        self.post(x, y, z, 0.32 * s, 1.22 * s, c, 0.19 * s, 6)
        self.post(x, y, z + 1.22 * s, 0.19 * s, 0.36 * s, c, 0.43 * s, 6)
        self.post(x, y, z + 1.58 * s, 0.195 * s, 0.382 * s, c, 0.15 * s, 7)
        self.bar((x - 0.36 * s, y, z + 1.48 * s), (x - 0.145 * s, y - 0.31 * s, z + 1.11 * s), 0.179 * s, c)
        self.bar((x + 0.34 * s, y, z + 1.49 * s), (x + 0.22 * s, y - 0.36 * s, z + 1.32 * s), 0.159 * s, c)

    def crowd(self, x, y, z, i, angle=0, scale=1):
        self.panel(
            self.s.people, x, y, z, 1.04 * scale, (2.12 + 0.036 * (i % 5)) * scale, (i % 6) / 6, 1 / 6, angle
        )

    def arch(self, x, y, z, r, h):
        self.box(x, y, z, 2 * r, 0.11, h, GLASS)
        self.disk(x, y - 0.072, z + h, r, GLASS, 26)
        for i in range(9):
            t = i * math.pi / 8
            self.bar(
                (x, y - 0.11, z + h), (x + r * math.cos(t), y - 0.11, z + h + r * math.sin(t)), 0.063, 0xA8A08B
            )
        self.bar((x, y - 0.11, z), (x, y - 0.11, z + h), 0.14, STONE)
        for n in range(16):
            self.face(
                [
                    (
                        x + radius * math.cos(t * math.pi / 16),
                        y - 0.14,
                        z + h + radius * math.sin(t * math.pi / 16),
                    )
                    for radius, t in ((r, n), (r + 0.24, n), (r + 0.24, n + 1), (r, n + 1))
                ],
                STONE if n % 2 else CREAM,
            )
        for s in SIDE:
            self.box(x + s * (r + 0.12), y - 0.09, z, 0.25, 0.3, h, CREAM)

    def balcony(self, x, z, w, people, cloth=False):
        self.box(x, -0.48, z, w, 1.04, 0.145, STONE)
        self.face([(x + a * w, y, z) for a, y in ((-0.5, -1), (-0.5, 0), (0.5, 0), (0.5, -1))], 0x827764)
        for s in SIDE:
            self.bar((x + s * w * 0.39, -0.03, z - 0.37), (x + s * w * 0.39, -0.72, z), 0.083, IRON)
        for dz in (0.28, 1.06):
            self.box(x, -1, z + dz, w, 0.083, 0.078, IRON)
        self.label(x, -1, z + 0.32, w, 0.75, 16)
        for s in SIDE:
            self.box(x + s * w / 2, -0.5, z + 1.06, 0.051, 1, 0.073, IRON)
            self.box(x + s * w / 2, -1, z + 0.12, 0.082, 0.082, 1, IRON)
        for j in range(people):
            self.crowd(
                x + (j - (people - 1) / 2) * 0.84, -0.61, z + 0.13, self.s.k.rng.randrange(6), scale=0.94
            )
        if cloth:
            self.label(x, -1.078, z - 0.35, 1.68, 1.54, 3)


class Pamplona:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.houses, self.people, self.hall, self.signs = [
            pictured(k, n) for n in ("EstafetaHouses", "SanFerminCrowd", "Ayuntamiento", "CallePlaques")
        ]

    def stripe(self, d, end, a, b, z, c):
        self.art.face(
            [self.k.road.pos(n, v, z) for n, v in ((d, a), (end, a), (end, b), (d, b))], (lin(c),) * 4
        )

    def paving(self):
        # Double rows of limestone cross the darker setts along Estafeta.
        for d in range(3208, 6940, 13):
            for offset in (0, 0.46):
                self.stripe(d + offset, d + offset + 0.24, -3.85, 3.85, 0.079, 0xD9CFBE)
            for s in SIDE:
                self.stripe(d, d + 13, s * 3.81 - 0.075, s * 3.81 + 0.075, 0.081, 0xC9BFAE)
            self.stripe(d + 0.07, d + 0.62, -0.28, 0.28, 0.088, 0x5A5551)
        for d in range(-24, PORTAL - 6, 5):
            if abs(d - TURN) < 22:
                continue
            for s in SIDE:
                a = s * width(d)
                b = s * width(d + 5)
                self.art.face(
                    [
                        self.k.road.pos(n, v, 0.025)
                        for n, v in ((d, a), (d + 5, b), (d + 5, b + 6 * s), (d, a + 6 * s))
                    ][::s],
                    (lin(0x938776),) * 4,
                )

    def house(self, p, j, w=9.13, rich=False, height=None, ends=False, shops=True):
        h = height or (15.1, 16.64, 14.81, 17.1)[j]
        stucco = (0xD5C7B3, 0xD29D61, 0xBF7A68, 0xEDDAB9)[j]
        p.box(0, 4, -0.35, w, 7.9, h + 0.23, stucco)
        p.panel(self.houses, 0, 0, -0.18, w, h + 0.18, j * 0.25, 0.25, top=0.97)
        p.box(0, 3.62, h - 0.05, w + 0.18, 8, 0.27, 0xA94A31)
        if ends:
            for s in SIDE:
                p.panel(
                    self.houses,
                    s * (w / 2 + 0.041),
                    3.98,
                    -0.18,
                    7.95,
                    h + 0.18,
                    j * 0.25,
                    0.25,
                    a=s * math.pi / 2,
                    top=0.97,
                )
        if not rich:
            z = h * 0.28
            p.box(0, -0.45, z, w * 0.91, 0.92, 0.163, STONE)
            p.face(
                [(a * w, y, z) for a, y in ((-0.455, -0.91), (-0.455, 0), (0.455, 0), (0.455, -0.91))], 0x897965
            )
            p.label(0, -0.94, z + 0.16, w * 0.91, 0.94, 16)
            p.crowd(0.94, -0.62, z + 0.17, j + round(h))
            if j % 2:
                p.label(-1.58, -0.98, z - 0.13, 1.36, 1.21, 3)
            return
        for level, ratio in enumerate((0.281, 0.515, 0.738)):
            z = h * ratio
            if level == 0 and j in (1, 2):
                p.balcony(0, z, w * 0.88, 6, True)
            elif level == 1 and j == 0:
                # A wooden mirador, with glazing on its projecting ends.
                p.box(0, -0.58, z, w * 0.89, 1.18, 2.89, 0xDDCFB8)
                p.label(0, -1.18, z + 0.14, w * 0.86, 2.63, 17)
                p.face(
                    [(a * w, y, z) for a, y in ((-0.445, -1.17), (-0.445, 0), (0.445, 0), (0.445, -1.17))],
                    0x918472,
                )
                for s in SIDE:
                    p.label(s * w * 0.449, -0.58, z + 0.14, 1.15, 2.63, 17, math.pi / 2)
            else:
                for s in SIDE:
                    p.balcony(s * w * 0.23, z, w * 0.375, 2 + (j + level) % 2, s == 1 and (j + level) % 2)
        p.box(0, -0.29, h - 0.12, w + 0.05, 0.66, 0.29, BROWN)
        for s in SIDE:
            p.box(s * w * 0.477, -0.04, 0, 0.106, 0.136, h, 0x615653)
            p.box(s * w * 0.477, -0.04, 0, 0.175, 0.205, 1.26, IRON)
        if j < 3 and self.k.rng.random() < 0.54 and shops:
            p.box(0, -0.08, 2.94, w * 0.81, 0.22, 0.81, GREEN if j == 1 else RED)
            p.label(0, -0.21, 2.96, w * 0.80, 0.75, 8 + j)
            if j == 1:
                p.box(3, -0.8, 2.91, 0.06, 1.69, 0.13, IRON)
                p.label(3, -0.89, 1.97, 1.26, 0.88, 22, math.pi / 2 if p.yaw else -math.pi / 2)

    def streets(self):
        for d in range(-42, 8910, 9):
            for s in SIDE:
                if 1440 < d < 1660 or 7060 < d < 7360:
                    continue
                if (s < 0 and 55 < d < 146) or (s > 0 and 115 < d < 181):
                    continue
                if (s > 0 and 3157 < d < 3210) or (s < 0 and 3170 < d < 3193):
                    continue
                rich = 4910 < d < 5140 or 3100 < d < 3270 or d < 60 or 6930 < d < 7060
                p = Plot(self, d, s * (width(d) + (3.54 if d < 6940 else 5.75)))
                self.house(
                    p,
                    self.k.rng.randrange(4),
                    rich=rich,
                    ends=abs(d - TURN) < 55
                    or abs(d - 136) < 70
                    or abs(d - 1540) < 180
                    or abs(d - 7170) < 250
                    or d > 8880,
                )

    def fences(self):
        # Two rows of three timbers with access gaps along the outer row.
        for d in range(-36, 8983, 8):
            if abs(d - TURN) < 17:
                continue
            close = (
                d < 520 or 1420 < d < 1740 or 2980 < d < 3410 or 4820 < d < 5280 or 6890 < d < 7550 or d > 8510
            )
            for s in SIDE:
                p = Plot(self, d, s * (width(d) + 0.32))
                if close:
                    for row in (0, 1.09):
                        if row and d % 64 == 4:
                            continue
                        for j, z in enumerate((0.42, 0.87, 1.32)):
                            c = (0x9C7E61, 0xB49677, 0xA18568, 0x90725B)[(j + d // 8) % 4]
                            p.box(0, row, z, 8.06, 0.165, 0.195, c)
                        for u in (-3.93, 0.02):
                            p.box(u, row + 0.17, -0.12, 0.224, 0.23, 1.76, BROWN)
                        if not row:
                            for x in (-3.88, 0.08):
                                p.label(x, -0.098, 1.324, 0.42, 0.19, 12 + (d // 8 + int(abs(x))) % 4)
                    if d < 150 and s < 0 and d > 65:
                        continue
                # Turn shoulders into the approach. Previously the panels
                # disappeared edge-on from the rider's view along the street.
                for j in range(8 if close else 3):
                    x = -3.48 + j * (1 if close else 2.47)
                    p.crowd(
                        x, 1.79 + 0.115 * (j % 3), 0.03 + 0.125 * (j % 2), self.k.rng.randrange(6), -s * 0.97
                    )
                    if close and j % 3:
                        p.crowd(x + 0.23, 2.67, 0.36, self.k.rng.randrange(6), -s * 0.62)
                if close:
                    p.box(0, 2.68, -0.16, 8, 1, 0.54, 0x746C66)

    def santo_domingo(self):
        # Recessed shrine in the retaining wall, with sixteen folded scarves.
        for d in range(64, 146, 9):
            p = Plot(self, d, -6.97)
            p.box(0, 1.3, -0.45, 9.05, 2.63, 5.36, 0x9A8875)
            p.label(0, -0.034, -0.15, 9.04, 4.96, 18)
            p.box(0, 0, 4.75, 9.11, 0.72, 0.28, CREAM)
            p.plane_tree(0, 3.1, 9.4 + d % 5)
            p.box(0, 0, 5.93, 9, 0.18, 0.083, IRON)
            p.label(0, -0.11, 5.02, 9, 0.94, 16)
        p = Plot(self, 99, -6.79, yaw=math.pi + 0.047)
        p.box(0, -0.19, 0.67, 2.16, 0.45, 3.78, STONE)
        p.arch(0, -0.46, 1.22, 0.82, 1.92)
        p.box(0, -0.65, 1.14, 2.42, 0.94, 0.24, CREAM)
        p.figure(0, -0.81, 1.39, 0.93, RED)
        p.post(0, -0.97, 1.44, 0.149, 1.02, CREAM, 0.082)
        p.post(0, -1.03, 2.42, 0.058, 0.48, GOLD)
        p.post(0, -0.85, 2.88, 0.18, 0.33, 0xD49A6B)
        p.bar((-0.15, -1.05, 2.59), (0.15, -1.05, 2.59), 0.057, GOLD)
        p.post(0, -0.81, 3, 0.2, 0.61, GOLD, 0.024)
        p.post(0.4, -0.93, 1.38, 0.043, 1.91, GOLD)
        p.ring(0.4, -0.94, 3.32, 0.092, 0.043, GOLD)
        p.label(0, -0.64, 0.77, 1.93, 0.35, 7)
        for s in SIDE:
            p.box(s * 2.83, -0.18, 1.17, 3.08, 0.26, 2.37, 0xFFF3DD)
            for j in range(8):
                x = s * 2.83 + (j % 4 - 1.5) * 0.72
                z = 1.36 + j // 4 * 1.06
                p.face(((x - 0.33, -0.34, z + 0.91), (x, -0.48, z), (x + 0.33, -0.34, z + 0.91)), RED)
                p.label(x, -0.49, z + 0.48, 0.28, 0.28, 3)
        # Fans gathered above the niche hold scarves at the start.
        for j in range(11):
            p.crowd((j - 5) * 0.93, 0.74, 5.04, j, 0.04)
            if j % 2 == 0:
                p.label((j - 5) * 0.93, -0.28, 5.02, 1.13, 1.29, 3)
        p = Plot(self, 153, 16.9, yaw=FACING)
        p.box(0, 4, 0, 23, 8, 10.56, 0xA84332)
        p.panel(self.houses, 11.55, 4, 0.01, 8.27, 10.56, 0.5, 0.25, math.pi / 2, top=0.97)
        p.box(11.55, 4, 10.53, 0.6, 8.51, 0.32, CREAM)
        p.box(0, 0, 0.08, 14.6, 0.52, 10.76, 0xDDC8A5)
        for s in SIDE:
            p.arch(s * 3.42, -0.52, 0.06, 2.83, 4.41)
            for i in range(3):
                p.arch(s * 9.32, -0.18, 0.21 + 3.29 * i, 1.24, 1.59)
            p.box(s * 10, 0, 10.5, 4, 0.8, 1.16, CREAM)
        p.label(0, -0.37, 7.79, 13.48, 1.82, 6)
        for z in (7.57, 9.72, 10.8):
            p.box(0, -0.14, z, 15.22, 1, 0.19, CREAM)
        for d in (121, 130, 139, 148, 157, 166, 175):
            p = Plot(self, d, 31)
            self.house(p, d % 4)

    def city_hall(self):
        for s in SIDE:
            for d in range(1444, 1666, 9):
                v = width(d) + 8 + 10 * smooth(1440, 1500, d) * (1 - smooth(1614, 1658, d))
                self.house(Plot(self, d, s * v), self.k.rng.randrange(4), ends=True)
            for d in range(1478, 1631, 24):
                if s > 0 and 1570 < d < 1600:
                    continue
                p = Plot(self, d, s * (width(d) + 3.87))
                p.lamp(0, 0)
                if s < 0:
                    p.plane_tree(3, 5, 10.4)
            for j in range(4 if s < 0 else 0):
                p = Plot(self, 1592 + j * 1.43, -(19 + j * 1.23), yaw=FACING)
                p.box(0, 0.7, -0.2, 11, 1.45, 0.38 + j * 0.62, STONE)
                for n in range(11):
                    p.crowd(n - 5, 0, 0.18 + j * 0.62, n + 2 * j)
            for d in range(1450, 1658, 4):
                self.stripe(d, d + 4, min(s * 10, s * 34), max(s * 10, s * 34), 0.006, 0xB69D84)
        p = Plot(self, 1580, 21, yaw=FACING)
        p.box(0, 5, -0.25, 19.5, 9.92, 15.48, STONE)
        p.panel(self.hall, 0, 0, 0, 21.16, 15.45, top=0.733)
        p.panel(self.hall, 9.79, 5, 0, 10.1, 15.45, a=math.pi / 2, top=0.733)
        for z in (5.93, 10.57, 15.21):
            p.box(0, -0.24, z, 20.3, 1.02, 0.26, CREAM)
        for s in SIDE:
            for col in (3.04, 3.91, 7.9, 8.75):
                for z, h in ((0.5, 5.38), (6.17, 4.3), (10.83, 4.29)):
                    p.post(s * col, -0.25, z, 0.286, h, STONE, 0.245)
                    for dz in (0, h - 0.36):
                        p.box(s * col, -0.25, z + dz, 0.75, 0.78, 0.34, CREAM)
            p.figure(s * 3.05, -0.76, 0.76, 1.25, CREAM)
            p.box(s * 3.05, -0.51, 0, 1.11, 1.3, 0.79, STONE)
        for level, z in enumerate((5.98, 10.66)):
            for x in (-5.96, 0, 5.96):
                p.balcony(x, z, 5.6, 3 if level else 5, level == 0)
        # Baroque pediment above the balcony. Two large bells and a third
        # small bell hang on wrought iron brackets beside the clock.
        p.box(0, 0, 15.44, 8.86, 1.3, 3.55, STONE)
        for s in SIDE:
            p.bar((0, -0.85, 20.57), (s * 5.32, -0.85, 18.7), 0.39, CREAM)
            p.box(s * 4.1, 0, 15.41, 0.48, 1.67, 3.5, CREAM)
            p.disk(s * 6.94, -0.2, 16.06, 1.5, STONE)
            p.ring(s * 6.94, -0.23, 16.06, 1.43, 0.29, CREAM)
            p.ring(s * 6.94, -0.26, 16.06, 0.83, 0.18, CREAM)
            p.figure(s * 7.32, 0, 17.45, 1.03, STONE)
            p.label(s * 3.15, -0.72, 15.71, 1.29, 2.32, 3)
            p.bar((s * 4.18, -0.57, 18.78), (s * 6.48, -0.57, 18.78), 0.15, IRON)
            p.bar((s * 4.18, -0.57, 17.95), (s * 5.27, -0.57, 18.78), 0.105, IRON)
            for j in range(1 + (s > 0)):
                z = 17.32 - 1.25 * j
                x = s * (5.68 - 0.53 * j)
                p.post(x, -0.57, z + 0.72, 0.053, 18.8 - z - 0.72, IRON)
                p.post(x, -0.57, z, 0.6 - 0.24 * j, 0.32, 0x796754, 0.42 - 0.19 * j)
                p.post(x, -0.57, z + 0.32, 0.42 - 0.19 * j, 0.55, 0x685C51, 0.25 - 0.11 * j)
                p.post(x, -0.57, z - 0.18, 0.09, 0.27, IRON)
        p.face([(-5, -0.71, 18.8), (5, -0.71, 18.8), (0, -0.71, 20.49)], STONE)
        p.label(0, -0.85, 15.61, 3.47, 3.47, 2)
        p.figure(0, 0, 20.42, 1.19, STONE)
        p.bar((0, -0.25, 22.45), (2.03, -0.36, 23.17), 0.137, GOLD)
        p.disk(2.04, -0.37, 23.17, 0.272, GOLD)

    def corner(self):
        # The outgoing centreline runs 22.1 m ahead of the 3160 m station.
        # Lay both runs of walls on that station's axes to join them squarely.
        for i in range(4):
            p = Plot(self, 3160, 7.42, along=i * 8 + 1)
            self.house(p, i, 8.22, True, 17.19)
        for i in range(4):
            p = Plot(self, 3160, 3.07 - i * 8.02, yaw=FACING, along=29.44)
            self.house(p, (1, 2, 0, 1)[i], 8.25, True, 17.19, ends=True, shops=i > 1)
        p = Plot(self, 3160, 0, yaw=FACING)
        p.box(0, 28.96, 2.21, 4.4, 0.37, 2.55, CREAM)
        p.label(0, 28.67, 3.54, 4.32, 1.11, 0)
        p.label(0, 28.67, 2.33, 4.32, 1.11, 1)
        for j in range(7):
            z = 0.13 + j * 0.278
            for a, b in [(-7, -1), (-0.5, 11)] if j == 4 else [(-7, 11)]:
                p.box((a + b) / 2, 27.74, z, b - a, 0.21, 0.264, (0x967055, 0xAB8363, 0x94745B)[j % 3])
        for j in range(10):
            p.box(j * 1.96 - 6.94, 27.88, -0.14, 0.23, 0.24, 2.31, BROWN)
            x = j * 1.72 - 6.34
            if abs(x) > 2.42:
                p.crowd(x, 28.56, 0.64, j)
        p.box(4.62, 27.87, 1.91, 0.13, 0.18, 2.28, IRON)
        p.label(4.62, 27.64, 3.03, 3.09, 1.14, 4)
        for s in SIDE:
            p = Plot(self, 3160, s * 7.24, yaw=0)
            p.box(8, 0, 3.54, 0.137, 1.38, 0.085, IRON)
            p.box(8, -s * 1.19, 2.53, 0.13, 0.11, 1.07, IRON)
            p.label(7.915, -s * 0.73, 2.56, 1.95, 0.94, 20 + (1 - s) // 2, FACING)
        for n in range(3):
            p = Plot(self, 3160, 6.64)
            p.box(15 + 5 * n, 0, -0.18, 5, 0.32, 1.61, 0x815A42)
            for j in range(5):
                p.crowd(13 + 5 * n + j, 0.51, 0.29, j + n, -0.92)

    def telefonica(self):
        p = Plot(self, 7212, 19.25, yaw=FACING)
        p.box(0, 13, 0, 23.3, 26, 20, STONE)
        for x, y, a, count in ((0, 0, 0, 5), (11.65, 13, math.pi / 2, 6)):
            c, s = math.cos(a), math.sin(a)
            for floor in range(4):
                z = 4.15 + floor * 3.91
                for n in range(count):
                    t = (n - (count - 1) / 2) * 4.19
                    p.label(x + c * t + 0.04 * s, y + s * t - 0.04 * c, z, 3.7, 3.32, 19, a)
                p.box(x + 0.18 * s, y - 0.18 * c, z - 0.41, count * 4.19 + 2, 0.77, 0.38, CREAM, a)
            p.box(x + 0.25 * s, y - 0.25 * c, 19.85, count * 4.19 + 2.63, 1.24, 0.39, CREAM, a)
        for n in range(5):
            p.box((n - 2) * 4.22, -0.09, 0.06, 3.51, 0.27, 3.26, GLASS)
        p.label(0, -0.59, 2.66, 9.4, 1.18, 5)
        for d in range(7058, 7365, 9):
            for s in SIDE:
                p = Plot(self, d, s * (31 + math.sin(d) * 0.4))
                self.house(p, (d + s) % 4)
                if d % 18 == 2 and (s < 0 or d < 7168 or d > 7240):
                    p.plane_tree(0, -19, 11 + d % 4)
                    p.lamp(4, -20)

    def callejon(self):
        # A low white lintel and a straight, bright opening onto the sand.
        for s in SIDE:
            for d in range(8916, 8980, 9):
                g = Plot(self, d, s * (12 + (d % 3)))
                g.plane_tree(0, 0, 10 + d % 4)
                g.lamp(4.26, -3)
                self.house(Plot(self, d, 29 * s), d % 4)
        p = Plot(self, PORTAL, 0, yaw=FACING)
        for s in SIDE:
            p.box(15 * s, 11, -0.43, 20, 22, 7.9, 0xBE7955)
            p.box(4.94 * s, 12.54, -0.23, 0.41, 25.14, 5.21, CREAM)
            p.box(4.65 * s, 12.46, -0.18, 0.2, 25.2, 2.3, RED)
            for z in (0.38, 1.65, 2.09):
                p.box(4.53 * s, 12.54, z, 0.12, 25.23, 0.076, 0x761526)
            for j in range(7):
                p.box(4.51 * s, 4.09 * j, 0, 0.17, 0.13, 2.19, IRON)
                p.box(4.64 * s, 4.09 * j, 2.11, 0.24, 0.34, 2.56, STONE)
            for j in range(6):
                p.arch(s * (7.03 + j * 3.14), -0.42, 0.6, 1.24, 3.48)
            p.box(s * 8.5, -0.64, 5.64, 1.03, 0.61, 1.49, STONE)
            p.label(s * 8.5, -0.97, 5.58, 1.28, 1.68, 3)
            for i in range(4):
                p.box(5 * s, -0.41, 0.26 + i * 1.07, 0.87, 0.86, 0.96, CREAM)
        p.box(0, 12.41, 4.67, 10.47, 25.31, 2.79, 0xF6E7CA)
        p.face([(-5, -0.22, 4.63), (-5, 25, 4.63), (5, 25, 4.63), (5, -0.22, 4.63)], 0xFEF3D8)
        for i in range(8):
            p.box(0, 3.44 * i, 4.39, 9.39, 0.39, 0.24, 0xCFBCA1)
            p.box(0, 3.44 * i, 4.32, 2.93, 0.22, 0.12, 0xFFFFDE)
        p.box(0, -0.33, 4.54, 11.65, 1.16, 0.39, CREAM)
        p.label(0, -0.52, 5.23, 9.97, 1.71, 11)
        p.box(0, 0, 7.25, 50, 1, 0.37, CREAM)
        for i in range(-26, 27):
            p.crowd(i * 0.89, 0, 7.63, i)
            if i % 3 == 0:
                p.label(i * 0.89, -0.55, 6.94, 2.16, 1.63, 3)
        p.box(0, -0.48, 8.43, 50, 0.13, 0.098, GREEN)

    def arena(self):
        # Faceted tendidos. Keep an opening at each end of the diameter,
        # including through the outer wall, for the class and run-out.
        n = 44
        for j in range(n):
            t = (j + 0.5) * math.tau / n
            gate = j % n in (0, n - 1, n // 2, n // 2 - 1)
            p = Plot(self, CENTRE, math.sin(t) * 37, yaw=t + FACING, along=math.cos(t) * 37)

            def span(y):
                return 2 * (37 + y) * math.tan(math.pi / n)

            if gate:
                if math.cos(t) > 0:
                    p.box(0, 2.1, 4.46, span(2.1), 4.8, 2.69, RED)
                    p.label(0, -0.39, 4.78, span(0) - 0.2, 1.86, 7)
            else:
                p.box(0, 0.06, -0.39, span(0.2), 0.42, 2.24, RED)
                p.box(0, 0, 1.72, span(0), 0.63, 0.16, CREAM)
                p.box(0, 2.2, 0, span(2.4), 0.41, 2.29, 0x822136)
            for tier, (start, z, h) in enumerate(((2.4, 2.21, 0.59), (10.1, 7.21, 0.67), (17.8, 12.91, 0.57))):
                if gate and tier == 0:
                    continue
                for row in range(6):
                    y = start + row * 1.28
                    up = z + h * row
                    width = span(y)
                    p.box(0, y + 0.64, up - 1.68, span(y + 1.28), 1.32, 1.68, STONE)
                    count = round(width / 0.86)
                    for i in range(count):
                        if i == 0 and j % 3 == 0:
                            continue
                        p.crowd(
                            (i + 0.5 - count / 2) * width / count,
                            y + 0.39,
                            up,
                            self.k.rng.randrange(6),
                            scale=0.95,
                        )
                p.box(0, start, z - 0.13, span(start), 0.26, 0.92, GREEN if tier else RED)
                p.box(0, start, z + 0.75, span(start), 0.24, 0.13, CREAM)
                if tier and j % 2:
                    p.label(0, start - 0.19, z - 0.61, 3.39, 1.73, 3)
            p.box(0, 25.38, 7.31 if gate else -0.5, span(26), 0.72, 9.87 if gate else 17.69, 0xBE7755)
            if math.cos(t) < -0.28:
                # The exterior rises behind the entrance, following the ring.
                facade = Plot(self, CENTRE, math.sin(t) * 63.16, yaw=t - FACING, along=math.cos(t) * 63.16)
                for s in SIDE:
                    for z in (8.08, 12.61):
                        facade.arch(s * 2.21, 0, z, 1.48, 2.17)
                    if not gate:
                        facade.arch(s * 2.21, 0, 0.36, 1.48, 5.11)
                for z in (7.21, 12.14, 16.88):
                    facade.box(0, 0, z, span(26.7), 0.84, 0.42, CREAM)
                facade.box(0, 0, 17.34, span(27), 1.32, 0.36, 0xAF5439)
                if j % 2:
                    facade.label(0, -0.54, 10.91, 2.26, 2.46, 3)
            p.box(0, 15, 16.82, span(15), 16.1, 0.54, 0xB86D4D)
            p.face(
                [
                    (-span(7) / 2, 7, 16.79),
                    (-span(25) / 2, 25, 16.79),
                    (span(25) / 2, 25, 16.79),
                    (span(7) / 2, 7, 16.79),
                ],
                0x5C4033,
            )
            p.box(0, 24, 16.82, span(26), 4, 0.54, 0xB86D4D)
            p.box(0, 7, 16.67, span(7), 0.51, 0.54, GREEN)
            for s in SIDE:
                x = s * span(10) / 2
                p.box(x, 10, 6, 0.38, 0.64, 6.72, CREAM)
                p.box(x, 10, 12.72, 0.21, 0.27, 4.21, GREEN)
                p.bar((x, 10, 14.33), (x * 0.61, 10, 16.87), 0.21, GREEN)
                for i in range(9):
                    q = i / 9
                    p.box(
                        x * (1 - q),
                        10,
                        10.39 + 1.84 * math.sqrt(1 - (1 - q) ** 2),
                        span(10) / 17,
                        0.69,
                        0.67,
                        STONE,
                    )
            p.box(0, 10, 12.55, span(10), 0.76, 0.41, CREAM)
            if not gate:
                p.box(0, 10, 0, span(11), 2, 6, STONE)
                p.box(0, 17, 0, span(18), 2, 12, 0xAA664D)
        p = Plot(self, CENTRE, 0, yaw=FACING)
        for s in SIDE:
            p.box(s * 4.75, 49, -0.34, 0.56, 24, 4.97, RED)
            p.box(s * 4.75, 49, 1.33, 0.61, 24, 0.21, CREAM)
            p.box(s * 4.75, 37, 0.04, 0.73, 0.76, 4.68, CREAM)
            for i in range(10):
                p.crowd(s * 5.89, 63 + i, 0, i, -s * 0.44)
            for i in range(4):
                p.plane_tree(s * (9.2 + i * 0.94), 68 + i * 9, 11 + i)
        p.box(0, 49, 4.31, 10.04, 25, 0.68, CREAM)
        p.face([(-5, 36.5, 4.28), (-5, 61.5, 4.28), (5, 61.5, 4.28), (5, 36.5, 4.28)], CREAM)
        p.label(0, 36.39, 4.7, 9.33, 2.15, 23)
        # Beyond the toril the pack runs out between courtyard walls. A
        # second gateway and trees close the distant view after the finish.
        for d in range(9111, 9201, 9):
            for s in SIDE:
                p = Plot(self, d, s * 6.74)
                p.box(0, 1, -0.38, 9.24, 2, 4.96, 0xCA926D)
                p.label(0, -0.062, 0, 9.12, 4.26, 18)
                p.box(0, 0, 4.24, 9.18, 0.73, 0.39, 0xB65838)
                p.box(0, -1.49, 0.03, 9.04, 0.26, 1.76, RED)
                for z in (0.43, 1.63):
                    p.box(0, -1.62, z, 9.06, 0.15, 0.073, CREAM)
                p.lamp(-1, -0.55)
                for j in range(7):
                    p.crowd(j * 1.12 - 3.8, -0.79, 0.31, j + d, -s * 0.92)
                if d % 18 == 3:
                    p.plane_tree(0, 3.51, 11.6 + d % 3)
        p = Plot(self, 9161, 0, yaw=FACING)
        for s in SIDE:
            p.box(s * 7.51, 0, -0.21, 4.11, 2, 7.43, STONE)
            p.box(s * 7.51, 0, 7.17, 4.65, 2.41, 0.37, CREAM)
            p.arch(s * 7.51, -1.26, 2.04, 1.01, 2.87)
            p.label(s * 7.51, -1.37, 1.8, 2.41, 2.31, 3)
        p.box(0, 0, 4.68, 11.19, 1.95, 1.79, RED)
        p.label(0, -1.04, 4.85, 9.44, 1.38, 7)
        for i in range(12):
            p.crowd(i * 0.88 - 4.84, -0.27, 6.51, i)
        p.box(0, -0.99, 7.62, 11.1, 0.12, 0.11, GREEN)
        for s in SIDE:
            self.house(Plot(self, 9196, s * 9, yaw=FACING), 1 if s > 0 else 3, 10.3)


def scenery(k):
    city = Pamplona(k)
    city.paving()
    city.streets()
    city.fences()
    city.santo_domingo()
    city.city_hall()
    city.corner()
    city.telefonica()
    city.callejon()
    city.arena()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.37,
    "land": {"mid": 0xB3ACA2},
    "sky": [0xE2D4C4, 0xC4CDD5, 0xA5B9CD, 0x889FBC, 0x708BAC],
    "haze": 0xB7BBC4,
    "light": [0xFAD0A0, 1.8],
    "fill": [0xCED9EA, 0x999DA9],
    "sun_radius": 7,
    "sun_altitude": 0.22,
    "sun_azimuth": -0.61,
}
