"""The Lasseter Highway from the Erldunda turn to the evening light on Uluru."""

import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

SIDES = (-1, 1)
BARK = 0x543A2A
WIRE = 0x38302D
PALE = 0xFFF3D1
RED = 0xC12C19
GOLD = 0xFFBC11
GLASS = 0x23353C
SAGE = 0x89927B
IRON = 0xC7C4B8
FACING = -math.pi / 2


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def elevation(d):
        d = max(0, min(length, d))
        load = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        return 482 + 2.75 * math.sin(d / 883) + 1.33 * math.sin(d / 340) + 0.00093 * load + 0.00042 * d

    def heading(d):
        return 0.012 * math.sin(d / 1123) + 0.065 * smooth(3030, 3250, d) - 0.060 * smooth(8390, 8660, d)

    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        z = elevation(d)
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (elevation(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
    return rows, stages, length, mean, 0.09


def road(r, st, length, col, bc):
    seal = bc.Builder("LasseterSeal", "terrain")
    seal.colours = []
    for i, p in enumerate(r.s[:-1]):
        for a, b, z, c in (
            (-3.76, 3.76, 0.016, 0x916046),
            (-3.59, 3.59, 0.035, 0x494747),
            (-3.32, -3.19, 0.054, 0xF3EFE4),
            (3.19, 3.32, 0.054, 0xF3EFE4),
        ):
            seal.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, b, z), r.at(i, b, z))
            seal.colours.extend([lin(c)] * 4)
    # NT DL1 dividing line. A three metre dash is shorter than a course sample.
    for d in range(-60, int(length) + 35, 12):
        seal.quad(
            r.pos(d, -0.05, 0.057), r.pos(d + 3, -0.05, 0.057), r.pos(d + 3, 0.05, 0.057), r.pos(d, 0.05, 0.057)
        )
        seal.colours.extend([lin(0xFAF6F0)] * 4)
    seal.build(col)


def land(r, col, theme, bc):
    earth = bc.Builder("RedSand", "terrain")
    earth.colours = []
    earth.uvs = []
    # The pale tracks belong on the dirt shoulders. Carry the grain through
    # both ruts so they wander a little without stretching the texture.
    cross = (
        (0, 0xCFA681),
        (3.6, 0xF5CE9E),
        (4.27, 0xF5CA8F),
        (4.52, 0xBD8259),
        (5.72, 0xF5C692),
        (6, 0xC18055),
        (8.3, 0xFFE0A7),
        (16, 0xE8BA89),
        (38, 0xD5BC85),
        (95, 0xAEA775),
        (270, 0xB2A56C),
        (1800, 0xB88C71),
    )
    for i in range(0, len(r.s) - 1, 3):
        for sign in SIDES:
            last = None
            for offset, colr in cross:
                pts = []
                for j in (i, min(i + 3, len(r.s) - 1)):
                    p = r.s[j]
                    u = offset + (0.22 * math.sin(p["d"] / 22) if 4 < offset < 7 else 0)
                    x, y, z = r.at(j, sign * u)
                    k = smooth(40, 160, u)
                    x += (p["x"] - x) * k
                    y += (p["y"] + sign * u - y) * k
                    z -= 0.1 + 0.13 * smooth(3, 12, u)
                    z += k * (2.7 * math.sin(x / 149 + y / 82) + 1.6 * math.cos(y / 58))
                    pts.append((x, y, z))
                if last:
                    strip = (last[0], last[1], pts[1], pts[0])[::sign]
                    earth.quad(*strip)
                    earth.colours.extend([lin(colr)] * 4)
                    earth.uvs.extend([(x / 13, y / 9) for x, y, z in strip])
                last = pts
    earth.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.21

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

    def hipped(self, x, y, z, w, d, h, c):
        self.art.roof(self.at(x, y, z), w, d, h, self.h + self.yaw, lin(c))

    def floor(self, x, y, w, d, c):
        self.face([(x + u * w / 2, y + v * d / 2, -0.062) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], c)


class Lasseter:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.signs = pictured(k, "LasseterSigns")
        self.rocks = pictured(k, "RedCentreRock")
        self.scrub = pictured(k, "DesertScrub")

    def rock(self, d, v, w, depth, height, kind, seed=0):
        # Face the rock across the road. The upper cross sections contract
        # independently of the outline so deep runnels catch the grazing light.
        p = Plot(self, d, v)
        mesa = kind == "mesa"
        dome = kind == "dome"
        n = 88 if dome else 224
        if mesa:
            tiers = (
                (1, 0),
                (0.86, 0.21),
                (0.71, 0.43),
                (0.68, 0.56),
                (0.63, 0.69),
                (0.625, 0.724),
                (0.621, 0.78),
                (0.615, 0.831),
                (0.613, 0.857),
                (0.603, 0.93),
                (0.59, 0.987),
                (0.53, 1),
                (0.026, 1),
            )
        elif dome:
            tiers = ((1, 0), (0.95, 0.25), (0.84, 0.54), (0.67, 0.77), (0.43, 0.93), (0.19, 0.994), (0.02, 1))
        else:
            tiers = (
                (1, 0),
                (0.97, 0.14),
                (0.93, 0.37),
                (0.86, 0.62),
                (0.74, 0.83),
                (0.58, 0.945),
                (0.4, 0.987),
                (0.17, 1),
                (0.02, 1),
            )

        def point(j, r, z):
            t = math.tau * j / n
            x = math.cos(t)
            y = math.sin(t)
            rib = (
                0.54 * math.sin(44 * t + seed + 0.3 * z)
                + 0.29 * math.cos(69 * t + z)
                + 0.17 * math.cos(109 * t)
            )
            ripple = math.sin(8 * t + seed) + 0.5 * math.cos(13 * t + seed)
            radius = r * (1 + (0.019 if dome else 0.01) * ripple + 0.037 * rib * (1 - z**4))
            sx = x * radius
            if mesa:
                crest = z * (1 + 0.007 * ripple - 0.064 * smooth(0.09, 0.18, sx))
                sx += 0.035 * z
                # A paler talus apron gives way to horizontal beds of darker rock.
                bed = 0.46 if 0.69 <= z <= 0.724 or 0.83 < z < 0.85 or z > 0.98 else 0.74 if z > 0.69 else 1
                shade = (0.82 + 0.15 * math.cos(t + 2.6) + 0.34 * rib) * bed
                c = (0.46, 0.66, 1.38) if z >= 0.69 else (1.05, 1.16, 0.92)
                uv = (0.73 + 0.131 * z + 0.008 * rib, 0.46 + 0.36 * sx)
            elif dome:
                crest = z * (1 + 0.032 * ripple * r)
                sx += 0.11 * z * math.sin(seed)
                shade = 0.66 + 0.3 * math.cos(t + 1.81) + 0.16 * rib
                c = (0.137, 0.38, 2.89)
                uv = (0.16 + sx * 0.129 + 0.06 * math.sin(seed), 0.05 + z * 0.913)
            else:
                # Long left shoulder, high crown and blunt right end.
                sx += 0.213 * z
                crest = z * (
                    0.984 + 0.024 * ripple * r - 0.39 * smooth(0.025, 0.85, -sx) - 0.09 * smooth(0.5, 0.78, sx)
                )
                shade = (
                    0.96
                    + 0.29 * math.cos(t + 1.96)
                    + 0.4 * rib
                    - 0.19 * max(0, math.sin(17 * t + 0.5 * z)) ** 6
                )
                c = (1.32, 0.68, 0.38)
                uv = (0.5 + sx * 0.45 + 0.023 * y, 0.061 + z * 0.906)
            xyz = p.at(sx * w * 0.5, depth * radius * y, crest * height - 4.5)
            return (
                xyz,
                uv,
                tuple(min(2.37, max(0.036, shade * b)) for b in c) + (1,),
            )

        last = None
        for r, z in tiers:
            row = [point(j, r, z) for j in range(n)]
            if last:
                for j in range(n):
                    pts = (last[j - 1], last[j], row[j], row[j - 1])
                    picture(self.rocks, [a for a, b, c in pts], [b for a, b, c in pts])
                    self.rocks.colours[-4:] = [c for a, b, c in pts]
            last = row

    def ridges(self):
        self.rock(5620, 800, 1065, 157, 151, "mesa")
        for i, (x, y, w, h) in enumerate(
            (
                (-389, 82, 164, 79),
                (-312, 35, 216, 115),
                (-241, 91, 223, 159),
                (-159, 4, 172, 124),
                (-98, 66, 146, 126),
                (-30, 104, 128, 81),
                (32, 21, 119, 83),
                (102, 97, 160, 108),
                (192, 32, 238, 174),
                (289, 70, 203, 117),
                (370, 56, 158, 86),
                (441, 54, 136, 68),
            )
        ):
            self.rock(8070 + x * 1.1, 778 + y, w * 1.1, w * 0.47, h * 0.92, "dome", 0.84 * i)
        self.rock(10365, -742, 957, 186, 174, "uluru")

    def bowser(self, p, x, y, c):
        p.box(x, y, -0.08, 1.53, 1.15, 0.18, 0xBCB6A8)
        p.box(x, y, 0.1, 0.83, 0.52, 1.66, c)
        p.box(x, y, 1.11, 0.95, 0.57, 0.68, PALE)
        p.label(x, y - 0.29, 1.17, 0.8, 0.51, 10)
        p.box(x, y, 1.76, 0.95, 0.6, 0.11, c)
        p.box(x - 0.46, y - 0.23, 0.79, 0.18, 0.16, 0.64, RED)
        for a, b in zip(
            ((-0.47, 1.3), (-0.68, 0.78), (-0.83, 0.35), (-1.02, 0.54), (-1.03, 1.65)),
            ((-0.68, 0.78), (-0.83, 0.35), (-1.02, 0.54), (-1.03, 1.65), (-0.43, 1.72)),
        ):
            p.bar((x + a[0], y, a[1]), (x + b[0], y, b[1]), 0.051, WIRE)

    def lodge(self, p, x, y, w, roof):
        p.box(x, y, -0.2, w, 6, 3.63, 0xE5D3AC)
        p.hipped(x, y, 3.38, w + 0.9, 6.6, 1.72, roof)
        for i in range(int(w / 3)):
            u = x - w / 2 + 1.6 + 3 * i
            p.box(u, y - 3.04, 0.63, 2.4, 0.12, 1.63, GLASS)
            for dx in (-1.23, 0, 1.23):
                p.box(u + dx, y - 3.11, 0.57, 0.068, 0.07, 1.74, PALE)
            p.box(u, y - 3.12, 0.56, 2.54, 0.21, 0.12, 0xDEE0C3)
            p.post(u, y - 6.1, -0.21, 0.079, 3.14, RED if roof == RED else SAGE)
        p.box(x, y - 4.53, 2.88, w + 0.65, 3.58, 0.2, roof)
        p.box(x, y - 6.31, 2.75, w + 0.65, 0.16, 0.32, roof)

    def erldunda(self):
        # The enclosure on the near side of the drive leaves the pump island
        # visible against the shop and the lower wings of the motor inn.
        p = Plot(self, 96, 14)
        p.floor(1, 6, 49, 30.7, 0x605750)
        p.face([(-4.5, -5.1, -0.04), (12.6, -5.1, -0.04), (14, 3.7, -0.04), (-3, 3.7, -0.04)], 0x3A3028)
        self.lodge(p, 4, 9, 24, RED)
        for x in (-14, 22):
            self.lodge(p, x, 14, 11, IRON)
        for x in (-3, 11):
            p.label(x, 2.56, 2.74, 5, 0.59, 1 if x < 0 else 2)
        for x in (-1.7, 8):
            for y in (-3, 1):
                p.post(x, y, -0.2, 0.132, 4.65, GOLD)
                p.post(x, y, -0.18, 0.15, 0.76, RED)
            self.bowser(p, x, -1, RED)
            self.bowser(p, x + 1.68, -1, GOLD)
        for z, h, c in ((4.27, 0.2, PALE), (4.47, 0.18, RED), (4.65, 0.43, GOLD), (5.08, 0.13, PALE)):
            p.box(3.65, -1, z, 16, 8.3, h, c)
        p.label(3.65, -5.18, 4.42, 9, 0.71, 0)
        p.label(-4.38, -1, 4.42, 6, 0.71, 0, FACING)
        # The rooftop sculpture is a silhouette on a deep timber frame.
        sign = Plot(self, 90, 7.65, yaw=-0.73)
        for x in SIDES:
            sign.post(x * 1.88, 0, -0.3, 0.167, 4.01, BARK)
        sign.box(0, 0, 1.51, 4.41, 0.22, 2.14, BARK)
        sign.label(0, -0.13, 1.58, 4.22, 2, 3)
        sign.label(0, -0.04, 3.61, 3.14, 2.84, 4)
        # Curved iron shelter and wire fence. The emu stands in front of
        # the mural at d=85.5, 9.65 metres left of the centre line.
        pen = Plot(self, 85.5, 9.65)
        pen.label(0, 2.46, 0, 5.8, 1.89, 5)
        for x in SIDES:
            for y in (0.2, 2.48):
                pen.post(2.74 * x, y, -0.1, 0.067, 2.38, IRON)
        for i in range(16):

            def eave(j):
                return 1.33 + 1.63 * math.cos(j * math.pi / 16), 2.24 + 0.71 * math.sin(j * math.pi / 16)

            pen.face(
                [(x, *eave(i + k)) for x, k in ((-3, 0), (3, 0), (3, 1), (-3, 1))], 0xB9C7C8 if i % 2 else IRON
            )
        for x in range(-4, 5, 2):
            pen.post(x, -2.24, -0.12, 0.055, 1.39, WIRE)
        for z in (0.14, 0.37, 0.59, 0.83, 1.11):
            pen.bar((-4, -2.24, z), (4, -2.24, z), 0.021, IRON)
        for x in (-4, 4):
            pen.post(x, 3.1, -0.2, 0.125, 1.5, BARK)
            for z in (0.28, 0.83, 1.11):
                pen.bar((x, -2.24, z), (x, 3.1, z), 0.043, IRON)
        mast = Plot(self, 125, -35)
        for x in (-0.7, 0.7):
            mast.bar((x, 0, -0.4), (0, 0, 30), 0.19, IRON)
            for z in range(3, 26, 5):
                mast.bar((x * 0.61, 0, z), (-x * 0.61, 0, z + 4), 0.081, RED)
        mast.post(0, 0, 29, 0.12, 4, RED)
        for d, v in ((77, 18), (82, 17), (90, 17), (107, 24), (113, 12), (116, 30), (121, 12)):
            self.oak(d, v, 10, True)

    def curtin(self):
        p = Plot(self, 3634, -12)
        p.floor(0, 7, 55, 28, 0x836E59)
        self.lodge(p, -9, 13, 27, IRON)
        p.box(-10, 6, 2.35, 17, 0.17, 0.73, SAGE)
        self.bowser(p, 8, -0.6, IRON)
        # Cream tyre planters with a dark tread at the ends of the stone walls.
        for sign in SIDES:
            x = 5 * sign
            p.post(x, 0, -0.16, 1.04, 0.82, PALE, n=18)
            p.post(x, 0, 0.66, 0.71, 0.04, 0x50372B, n=16)
            for j in range(16):
                a = math.pi * j / 8
                u, v = math.sin(a), math.cos(a)
                p.bar(
                    (x + 1.03 * u - 0.15 * v, 1.03 * v + 0.15 * u, 0.04),
                    (x + 1.055 * u, 1.055 * v, 0.35),
                    0.115,
                    0x8A3023,
                )
                p.bar(
                    (x + 1.055 * u, 1.055 * v, 0.35),
                    (x + 1.03 * u - 0.15 * v, 1.03 * v + 0.15 * u, 0.59),
                    0.115,
                    0x8A3023,
                )
                p.bar((x, 0.0, 0.56), (x + 0.74 * u, 0.74 * v, 0.88 + 0.35 * math.sin(3 * a)), 0.12, SAGE)
            for u, v in ((-0.92, 0.54), (0.92, 0.54), (0, -0.43)):
                p.bar((x + u, v, 0.52), (x - u * 0.22, 0.18, 5.15), 0.108, PALE)
            p.bar((x, 0.18, 4.14), (0, 0.18, 5.38), 0.104, WIRE)
            for j in range(11):
                for row in range(4):
                    p.box(
                        x + sign * (1.1 + j * 0.91 + 0.26 * (row % 2)),
                        2,
                        -0.17 + row * 0.31,
                        0.89,
                        0.54,
                        0.296,
                        (0xB77B52, 0x9C643E, 0xD2A476, 0x976447)[(row * 3 + j) % 4],
                    )
            p.box(x + sign * 6, 2, 1.06, 10.7, 0.67, 0.19, 0xDEBC9B)
        p.bar((-5, 0.17, 4.07), (5, 0.17, 4.07), 0.114, WIRE)
        p.label(0, 0.139, 3.07, 9.68, 1.04, 7)
        for x in (-10, -8.7):
            p.box(x, -1, -0.22, 1.06, 0.8, 2.39, 0x1A4157)
            p.box(x, -1, 1.68, 1.12, 0.98, 0.62, RED)
            p.label(x, -1.5, 0.65, 0.94, 1.61, 8)
        p.post(-6.97, -1.21, -0.09, 0.104, 3.66, BARK)
        for j in range(4):
            p.label(-6.97, -1.34, 3.01 - 0.47 * j, 2.73, 0.437, 11 + j)
        # Bough Shed eaves over the outdoor dining area. The fan hangs
        # from the central beam at 3622 m, 18 m right of the centre line.
        s = Plot(self, 3622, -18)
        s.face([(-6, -4, -0.043), (6.32, -4, -0.043), (6.32, 4, -0.043), (-6, 4, -0.043)], 0x422F20)
        s.hipped(0, 0, 3.83, 13, 8, 1.76, 0xAF8D55)
        for j in range(111):
            x = (j - 55) * 0.117
            s.bar(
                (x, -3.95, 3.88),
                (x + 0.04, -4.08, 3.45 + 0.16 * math.sin(j * 4)),
                0.129,
                0x88724C if j % 3 else 0xCEA968,
            )
        for x in (-5.8, 0, 5.8):
            for y in (-3.5, 3.5):
                s.post(x, y, -0.2, 0.152, 4.04, BARK)
                s.bar((x, y, 2.38), (x + (-1 if x > 0 else 1), y, 3.78), 0.146, BARK)
            s.box(x, 0, 3.65, 0.2, 7.91, 0.25, BARK)
        for j in range(20):
            s.post(j * 0.6 - 5.7, -3.81, 3.24 + 0.19 * math.cos(j * 0.66), 0.069, 0.163, 0xFFE394)
        for x in (-4, -1.79, 1.79, 4):
            s.post(x, 0, -0.12, 0.111, 0.99, WIRE)
            s.post(x, 0, 0.83, 0.78, 0.088, RED, n=14)
            for y in SIDES:
                s.box(x, 1.01 * y, 0.42, 0.56, 0.64, 0.09, WIRE)
                s.box(x, 1.28 * y, 0.49, 0.56, 0.07, 0.55, WIRE)
                for v in (-0.22, 0.22):
                    s.post(x + v, y, -0.1, 0.05, 0.61, WIRE)
        b = Plot(self, 3625, -7.65, yaw=-2.04)
        for side in SIDES:
            b.post(2.17 * side, 0, -0.14, 0.36, 0.93, 0x33526E)
            b.post(2.17 * side, 0, 0.71, 0.157, 3.42, BARK)
        b.label(0, -0.13, 1.45, 4.85, 2.44, 6)
        for d, v in ((3608, -12), (3613, -21), (3629, -21), (3645, -18), (3651, -12), (3658, -23)):
            self.oak(d, v, 10, True)

    def lookout(self):
        p = Plot(self, 5418, 16)
        p.floor(0, 2, 48, 20, 0x857C72)
        p.box(-3, 0, 3.27, 7.93, 4.9, 0.22, 0xA89F84)
        for x in (-6.5, 0.53):
            for y in SIDES:
                p.post(x, 2.15 * y, -0.15, 0.092, 3.61, BARK)
        for x in (-4.3, -1.7):
            p.box(x, 0, 0.74, 1.97, 0.8, 0.1, BARK)
            for s in SIDES:
                p.box(x, s * 0.81, 0.37, 2, 0.39, 0.12, BARK)
                for u in SIDES:
                    p.box(x + u * 0.73, s * 0.38, -0.15, 0.11, 0.14, 0.92, BARK)
        p.post(-9.4, 0, -0.14, 1.73, 3.22, SAGE, n=20)
        p.post(-9.4, 0, 3, 1.75, 0.47, 0xB6B79C, 0.43, 20)
        for i in range(16):
            p.post(-9.4, 0, 0.14 + i * 0.18, 1.756, 0.046, 0x727F6B, n=20)
        p.box(-17, 0, -0.12, 5.11, 4.05, 3.29, SAGE)
        for i in range(45):
            p.box(-19.49 + 0.113 * i, -2.04, 0.59, 0.037, 0.059, 2.65, 0x596052)
        for x in (-18, -16):
            p.box(x, -2.11, -0.1, 1.11, 0.19, 2.47, 0x485747)
        p.box(-17, 0, 3.18, 5.75, 4.46, 0.19, IRON)
        p.post(-16.1, 0.27, 3.34, 0.12, 0.81, IRON)
        for x in range(-20, 19, 3):
            p.post(x, -8, -0.16, 0.105, 0.94, BARK)
        p.box(-0.5, -8, 0.58, 39.26, 0.15, 0.16, BARK)
        # The salt pan is across the highway beyond a low dune.
        p = Plot(self, 5550, -218)
        for j in range(32):
            rim = [
                (334 * math.cos(a), 145 * math.sin(a), -0.83)
                for a in (j * math.tau / 32, (j + 1) * math.tau / 32)
            ]
            p.face([(0, 0, -0.35), *rim], 0xEFE3D9)

    def board(self, d, id, w, h, v=5.85):
        p = Plot(self, d, v, yaw=FACING)
        for x in (0,) if w <= 2 else (-0.31 * w, 0.31 * w):
            p.box(x, 0, -0.26, 0.109, 0.118, 1.86 + h, IRON)
        p.label(0, -0.088, 1.42, w, h, id)

    def highway(self):
        # B4 westbound tourist signs and wildlife diamonds.
        self.boards = (
            (116, 15, 3.76, 2.75),
            (940, 16, 1.55, 1.55),
            (1746, 19, 2.62, 0.88),
            (2590, 17, 1.58, 1.58),
            (4201, 18, 1.6, 1.6),
            (5382, 20, 3.1, 1.48),
            (6213, 16, 1.55, 1.55),
            (7814, 21, 3.2, 1.74),
            (9176, 17, 1.54, 1.54),
            (10172, 22, 4.12, 2.88),
        )
        for d, id, w, h in self.boards:
            self.board(d, id, w, h, 6.34 if w > 3.5 else 5.64)
        for d in range(-57, 10830, 53):
            if 71 < d < 123 or 3599 < d < 3668 or 5391 < d < 5449:
                continue
            for sign in SIDES:
                p = Plot(self, d, sign * 4.59, yaw=FACING)
                p.box(0, 0, -0.22, 0.125, 0.089, 1.06, PALE)
                p.box(0, -0.049, 0.59, 0.091, 0.014, 0.19, RED if sign > 0 else 0xFFFFFF)
        # Posts frame the wide view from the sunset car park.
        for d in range(10178, 10340, 4):
            p = Plot(self, d, -9)
            p.post(0, 0, -0.26, 0.097, 1.16, BARK)
            for z in (0.34, 0.74):
                p.bar((0, 0, z), (-4, 0, z), 0.026, WIRE)
        for d in (10198, 10227, 10261):
            p = Plot(self, d, -7)
            p.box(0, 0, 0.35, 2.43, 0.46, 0.12, BARK)
            for x in SIDES:
                p.post(0.91 * x, 0, -0.16, 0.096, 0.56, WIRE)

    def foliage(self, p, x, y, z, w, h, kind, angle):
        for a in (angle, angle + 1.52):
            u, v = math.cos(a) * w / 2, math.sin(a) * w / 2
            tile(
                self.scrub,
                [p.at(x + u * s, y + v * s, z + t * h) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))],
                kind,
                4,
                2,
            )

    def oak(self, d, v, h, gum=False):
        p = Plot(self, d, v)
        bark = 0xDFD4B8 if gum else 0x463427
        p.post(0, 0, -0.38, h * 0.036, h * 0.62, bark, h * 0.018, 6)
        for j in range(5):
            a = d + math.tau * j / 5
            u, v = math.cos(a) * h, math.sin(a) * h
            z = 0.71 + 0.07 * math.sin(1.84 * j)
            p.bar((0, 0, h * 0.41), (u * 0.19, v * 0.19, h * z), h * 0.032, bark)
            p.bar((u * 0.19, v * 0.19, h * z), (u * 0.31, v * 0.31, h * (z + 0.065)), h * 0.018, bark)
            self.foliage(p, u * 0.27, v * 0.27, h * (z - 0.206), h * 0.49, h * 0.46, 6 if gum else 5, a + 0.64)
        self.foliage(p, 0, 0, h * 0.69, h * 0.64, h * 0.36, 6 if gum else 5, d * 0.13)

    def plants(self):
        rng = self.k.rng
        for d in range(-56, 10805, 4):
            for side in SIDES:
                yard = (side == 1 and (67 < d < 128 or 5389 < d < 5450)) or (side == -1 and 3590 < d < 3670)
                view = (side == -1 and 10149 < d < 10306) or (
                    side == 1 and (5355 < d < 5512 or 7810 < d < 7970)
                )
                verge = side == 1 and any(-14 < d - sign < 6 for sign, *_ in self.boards)
                # A juvenile oak has a single upright plume. Its older
                # neighbours carry loose hanging clumps on horizontal arms.
                if not yard and not view and not verge and rng.random() < 0.13:
                    if rng.random() < 0.24:
                        self.oak(d, side * rng.uniform(9, 26), rng.uniform(6.2, 11))
                    else:
                        p = Plot(self, d, side * rng.uniform(9, 29))
                        self.foliage(p, 0, 0, -0.38, 2.4, rng.uniform(3.2, 7.32), 4, d)
                for j, (lo, hi) in enumerate(((6.52, 11), (12, 23), (24, 52), (54, 111), (113, 184))):
                    if (j < 3 and yard) or (j < 2 and verge) or (j < 2 and not view and rng.random() < 0.21):
                        continue
                    v = side * rng.uniform(lo, hi)
                    if side == -1 and 10180 < d < 10340 and abs(v) < 10:
                        continue
                    p = Plot(self, d + rng.uniform(-2, 2), v)
                    kind = rng.randrange(4) if j < 2 else rng.choice((2, 3, 3, 7))
                    if view:
                        kind = (
                            (kind + j) % 3
                            if j < 2
                            else rng.choice((2, 3, 3))
                            if j == 2
                            else rng.choice((3, 3, 7))
                        )
                    h = (
                        rng.uniform(0.69, 1.45)
                        if kind < 3
                        else rng.uniform(1.4, 3)
                        if kind == 3
                        else rng.uniform(3.5, 6.5)
                    )
                    self.foliage(
                        p,
                        0,
                        0,
                        -0.36 if j < 3 else -0.79,
                        h * (1.07 if kind < 2 else 1.51),
                        h,
                        kind,
                        rng.random() * 3,
                    )
                    if j < 2:
                        # Set the shadow just above the dirt, following the shoulder grade.
                        base = -0.09 - 0.13 * smooth(3, 12, abs(v))
                        w = h * 0.55
                        p.face(
                            [
                                (-w, 0, base),
                                (-w * 0.57, -0.42 * w, base),
                                (0.83 * w, -0.54 * w, base),
                                (w * 1.43, 0, base),
                                (0.72 * w, 0.46 * w, base),
                                (-0.71 * w, 0.34 * w, base),
                            ],
                            0x68381C,
                        )
                    if view and j < 2:
                        for i in range(7):
                            self.foliage(
                                p,
                                (i - 3) * 0.53,
                                1.09 + 0.85 * math.cos(0.73 * i),
                                -0.31,
                                h * 0.96,
                                h * 0.91,
                                i % 2,
                                0.7 * i,
                            )
                    if kind < 2 and j < 2 and rng.random() < 0.27:
                        for i in range(5):
                            a = d + i * 1.17
                            self.foliage(
                                p, 0.83 * math.sin(a), 0.83 * math.cos(a), -0.32, h * 0.88, h * 0.85, kind, a
                            )
        # Loose stands of mature desert oaks and the narrow, upright juveniles.
        # The far bank of scrub sits below the escarpment, on the rolling sand.
        for center, side in ((5410, 1), (7880, 1), (10210, -1)):
            if center != 5410:
                self.oak(center - 12, side * 18, 5.93)
                for f, v, h in ((-6, 22, 3.95), (23, 17, 5.56), (28, 21, 5.15)):
                    self.foliage(Plot(self, center + f, side * v), 0, 0, -0.38, 2.11, h, 4, f)
            for i in range(-224, 284, 10):
                for j, v in enumerate((48, 90, 175)):
                    p = Plot(self, center + i, side * (v + 11 * math.sin(0.1 * i + j)))
                    height = 3.58 + j + 1.2 * math.sin(i * 0.056 + j)
                    self.foliage(
                        p, 0, 0, -0.4 - j, height * 2.06, height * (1.15 if j else 0.76), 7 if j else 3, i
                    )
        for d in range(7100, 8510, 72):
            p = Plot(self, d, 96 + 20 * math.sin(d))
            for i in range(14):
                a, b = i * math.tau / 14, (i + 1) * math.tau / 14
                self.art.face(
                    [
                        p.at(0, 0, 5.2 + 2.6 * math.sin(d)),
                        p.at(77 * math.cos(a), 47 * math.sin(a), -4),
                        p.at(77 * math.cos(b), 47 * math.sin(b), -4),
                    ],
                    (lin(0xCC7848), lin(0x8C4A2D), lin(0xA25C33)),
                )


def scenery(k):
    scene = Lasseter(k)
    scene.ridges()
    scene.erldunda()
    scene.curtin()
    scene.lookout()
    scene.highway()
    scene.plants()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.59,
    "land": {"mid": 0xAC7E5B},
    "sky": [0xF4D9B2, 0x8ACFEF, 0x3295E9, 0x1766C6, 0x0F439C],
    "haze": 0xCABBA7,
    "light": [0xFFF0BF, 2.44],
    "fill": [0xE2E1CA, 0xBF9F82],
    "sun_radius": 10,
    "sun_altitude": 0.71,
    "sun_azimuth": 3.94,
}
