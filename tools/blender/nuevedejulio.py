"""A northbound sprint along Avenida 9 de Julio in Buenos Aires."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

SIDES = (-1, 1)
STONE = 0xCEBCA2
CREAM = 0xFDE4B8
WARM = 0xFFDE87
GLASS = 0x39545C
BRONZE = 0x5C4738
IRON = 0x383A38
GOLD = 0xFFC611
WHITE = 0xFDF5DC
DARK = 0x19252C
GRASS = 0x778D4B
PAVERS = 0xBDB1A0
STOPS = (159, 1260, 3247, 5150, 7020, 8640, 10830, 12460, 13683, 15850, 17411)
CROSSINGS = (105, 1155, 3189, 6720, 9756, 13638, 17552, 17763)
FACING = -math.pi / 2


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(length, d))
        return (
            22
            + 0.005 * sum(max(0, min(s["to"], d) - s["from"]) for s in stages if s["kind"] == "work")
            + 0.29 * math.sin(d / 147)
        )

    def heading(d):
        return math.radians(2) * math.sin(d / 600)

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = height(d)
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
    return rows, stages, length, mean, 0.05


def detour(d):
    # The southbound carriageway bends around the west side of the plaza.
    return 24 * (smooth(17338, 17569, d) - smooth(17789, 18000, d))


def road(r, st, length, col, bc):
    surface = bc.Builder("AvenidaPavement", "terrain")
    surface.colours = []

    def band(d, e, a, b, z, c, divert=False):
        start = detour(d) if divert else 0
        end = detour(e) if divert else 0
        surface.quad(r.pos(d, a + start, z), r.pos(e, a + end, z), r.pos(e, b + end, z), r.pos(d, b + start, z))
        surface.colours.extend([lin(c)] * 4)

    # Offsets in Blender increase to the rider's left. The bus lanes run
    # against the adjacent traffic so both sets of doors open onto the island.
    for i in range(0, len(r.s) - 1, 3):
        d, e = r.s[i]["d"], r.s[min(i + 3, len(r.s) - 1)]["d"]
        for a, b, z, c in (
            (-94, 127, -0.20, 0xAC9E87),
            (-48, 95, 0.001, PAVERS),
            (-38, -26, 0.02, 0x57565C),
            (-25.65, -12.5, 0.022, GRASS),
            (-12.25, 12.25, 0.026, 0x494952),
            (12.95, 20, 0.032, 0xA04C3E),
            (20, 28, 0.032, 0x7C8A4C),
            (28, 35.05, 0.032, 0xA04C3E),
            (35.7, 86, 0.016, 0x58575B),
        ):
            band(d, e, a, b, z, c)
        for x in (-12.09, 12, 13.04, 19.74, 28.09, 34.77):
            band(d, e, x, x + 0.125, 0.073, 0xEDE4CF)
        for x in (35.98, 60.04):
            band(d, e, x, x + 0.14, 0.074, 0xE0D8C4, True)
        if not 17320 < d < 18014:
            band(d, e, 60.53, 73.9, 0.032, GRASS)

    for d in range(-51, int(length) + 34, 9):
        if any(-9 < d - x < 5 for x in CROSSINGS):
            continue
        for j in range(1, 7):
            for base in (-12.25, 35.75):
                a = base + j * 3.5
                band(d, d + 3, a - 0.063, a + 0.063, 0.079, 0xEAE3D4, base > 0)
        for x in (-34, -30, 16.5, 31.5) if 17324 < d < 18011 else (-34, -30, 16.5, 31.5, 78, 82):
            band(d, d + 3, x, x + 0.12, 0.076, 0xDAD2C3)
    surface.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Avenida blocks", "terrain")
    b.colours = []
    for i in range(0, len(r.s) - 3, 3):
        b.quad(r.at(i, -570, -0.5), r.at(i + 3, -570, -0.5), r.at(i + 3, 570, -0.5), r.at(i, 570, -0.5))
        b.colours.extend([lin(0x9F9C90)] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.35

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
        mesh, cols, rows = self.s.signs, 4, 8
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
        self.face([(x + u * w / 2, y + v * d / 2, 0.108) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], c)

    def front(self, x, y, z, w, h, index, a=0):
        dx, dy = math.cos(a) * w * 0.5, math.sin(a) * w * 0.5
        tile(
            self.s.fronts,
            [self.at(x + dx * t, y + dy * t, z + h * b) for t, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))],
            index,
            4,
            4,
        )

    def canopy(self, x, y, z, w, h, tile_index, angle=0):
        for a in (angle, angle + 1.59):
            u, v = math.cos(a) * w / 2, math.sin(a) * w / 2
            tile(
                self.s.trees,
                [self.at(x + u * t, y + v * t, z + h * b) for t, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))],
                tile_index,
                3,
                1,
            )

    def plant(self, x, y, z, w, kind=2, angle=0):
        for a in (angle, angle + 1.49):
            u, v = math.cos(a) * w / 2, math.sin(a) * w / 2
            tile(
                self.s.fronts,
                [
                    self.at(x + u * t, y + v * t, z + w * 0.74 * b)
                    for t, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))
                ],
                kind,
                4,
                4,
            )

    def oval(self, x, y, z, rx, ry, c, n=12):
        self.face(
            [(x + rx * math.cos(j * math.tau / n), y + ry * math.sin(j * math.tau / n), z) for j in range(n)], c
        )

    def pediment(self, x, y, z, w, h, c):
        self.face([(x - w / 2, y, z), (x + w / 2, y, z), (x, y, z + h)], c)
        self.box(x, y - 0.1, z - 0.22, w + 0.55, 0.46, 0.22, CREAM)
        for side in SIDES:
            self.bar((x + side * w / 2, y - 0.09, z), (x, y - 0.09, z + h), 0.19, CREAM)

    def figure(self, x, y, z, index):
        # Local right and left legs, shoes, tapered jacket and sleeves.
        coat = (0x902D43, 0xDD8E41, 0x467393, 0x3F7662, 0xEAE2DA, 0x594574)[index % 6]
        tone = (0xAC7651, 0x683D28, 0xCE926A, 0xEAC19B)[index % 4]
        height = 0.78 + 0.032 * (index % 5)
        for s in SIDES:
            self.box(x + s * 0.105, y, z, 0.147, 0.243, 0.11, DARK)
            self.box(x + s * 0.099, y, z + 0.072, 0.151, 0.16, height, 0x343B4E)
            self.bar(
                (x + 0.228 * s, y, z + height + 0.46), (x + 0.24 * s, y - 0.09, z + height + 0.05), 0.112, coat
            )
        self.post(x, y, z + height, 0.181, 0.57, coat, 0.235, 6)
        self.post(x, y, z + height + 0.55, 0.127, 0.26, tone, 0.14, 7)
        self.post(x, y, z + height + 0.776, 0.157, 0.12, BRONZE, 0.095, 7)


class Avenida:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        k.B["plaza-lights"] = type(k.B["glow-window"])("LandmarkLights", "glow-window")
        self.lights = Painted(k, "plaza-lights")
        self.signs = pictured(k, "PortenoBoards")
        self.fronts = pictured(k, "PortenoFacades")
        self.trees = pictured(k, "AvenidaTrees")
        self.opera = pictured(k, "TeatroColon")
        self.mural = pictured(k, "EvitaSteel")

    def buildings(self):
        rng = self.k.rng
        for side, offset in ((-1, -55), (1, 103)):
            for j, d in enumerate(range(-49, 18129, 27)):
                if any(abs(d - x) < 18 for x in CROSSINGS) or (d % 293 < 23 and 500 < d < 17280):
                    continue
                if side == 1 and 9770 < d < 9883 or side == -1 and 6803 < d < 6927:
                    continue
                if 17542 < d < 17851:
                    continue
                p = Plot(self, d, offset)
                w = rng.uniform(25.3, 27)
                levels = rng.randrange(4, 11)
                h = levels * 3.21 + 4.5
                tint = rng.choice((0xA49D91, 0xB4B1A6, 0xC1836A, 0xDDC8A2, 0xB9AD9D, 0x99A7B0))
                p.box(0, 0, -0.32, w, 18, h + 0.32, tint)
                p.box(0, 0, h - 0.23, w + 0.64, 18.7, 0.56, STONE)
                if j % 4 == 0:
                    p.box(0, 1, h, 17, 9, 3.03, 0x978F85)
                style = rng.choice((0, 1, 4, 5, 6, 7, 8, 9))
                if style == 0:
                    for z in range(0, levels, 4):
                        p.front(0, -9.025, 4.35 + z * 3.21, w, min(4, levels - z) * 3.21, 8)
                else:
                    p.front(0, -9.035, 4.35, w, h - 4.35, style)
                # Street-level shops and a return facade down the side street.
                p.front(0, -9.034, 0.1, w, 4.25, 10 + j % 2)
                for s in SIDES:
                    p.front(s * (w / 2 + 0.052), 0, 0.2, 17.9, h - 0.23, style or 6, s * math.pi / 2)
                if any(abs(d - x) < 162 for x in (80, 3210, 6740, 9780, 13620, 17530)):
                    self.frontage(p, j, h, w)
                    p.box(0, -9.36, 4.25, w, 0.89, 0.35, CREAM)
                    for z in range(1, levels, 3):
                        p.box(0, -9.35, 4.3 + z * 3.21, w - 0.2, 1.14, 0.213, STONE)
                    p.box(0, -9.77, 3.63, w - 0.12, 2.22, 0.36, IRON)
                    for i in range(3):
                        p.label(8.7 * (i - 1), -10.91, 3.17, 8.46, 0.9, 16 + (j + i) % 6)
                if j % 5 == 0:
                    for x in (-6, 6):
                        p.box(x, -5, h, 0.21, 0.22, 5.5, IRON)
                    p.box(0, -5.47, h + 1.27, 18, 0.34, 6.31, IRON)
                    p.label(0, -5.68, h + 1.47, 17.7, 5.94, 9 + (j // 5) % 5)

            for j, d in enumerate(range(0, 18100, 43)):
                # Behind the street wall, put a second row of office towers.
                # Leave daylight around the opera house and the Ministry.
                base = side * 58 + offset
                near_landmark = (side > 0 and abs(d - 9828) < 91) or (side < 0 and abs(d - 6868) < 112)
                p = Plot(self, d, base)
                w = 42.5 if j % 3 else 37
                h = rng.uniform(23, 51)
                if near_landmark:
                    h = 15.5 + 1.04 * (j % 7)
                style = (6, 9, 4, 5, 8, 1)[j % 6]
                p.box(0, 0, -0.7, w, 49, h + 0.7, 0x968676)
                p.box(0, 2, h, w * 0.77, 26, 3.5, 0x7D7871)
                p.box(0, 0, h - 0.42, w + 0.87, 50, 0.69, STONE)
                layers = 2 if h > 33 else 1
                for i in range(layers):
                    p.front(0, -24.57, i * h / layers, w, h / layers, style)
                    p.front(
                        -side * (w / 2 + 0.054),
                        0,
                        i * h / layers,
                        48.98,
                        h / layers,
                        style,
                        -side * math.pi / 2,
                    )
                if j % 5 == 3:
                    p.box(0, 0, h + 3.53, 0.21, 0.31, 7.5, IRON)

    def frontage(self, p, j, h, w):
        if j % 3 == 1:
            for level in range(7, int(h) - 2, 4):
                p.box(0, -9.77, level, w - 1.28, 1.67, 0.29, CREAM)
                p.box(0, -10.51, level + 1.13, w - 1.41, 0.153, 0.104, IRON)
                for x in range(-12, 13, 2):
                    p.box(x, -10.45, level + 0.21, 0.093, 0.118, 0.914, BRONZE)
        elif j % 3 == 2:
            for x in (-11.7, -7.2, -2.41, 2.41, 7.2, 11.7):
                p.box(x, -9.37, 4.59, 0.68, 1.12, h - 4.55, STONE)
                for z in (4.64, h - 0.84):
                    p.box(x, -9.48, z, 1.064, 1.28, 0.66, CREAM)
            p.pediment(0, -9.46, h + 0.41, 13, 3.56, 0xC69164)
            p.ring(0, -9.71, h + 1.61, 0.77, 0.18, CREAM)
        else:
            p.hipped(0, 0, h + 0.26, w, 19, 3.73, 0x515765)
            for x in (-8, 0, 8):
                p.box(x, -8.21, h + 0.4, 2.79, 3.59, 2.64, STONE)
                p.box(x, -10.03, h + 0.52, 1.97, 0.11, 2.16, GLASS)
                p.hipped(x, -8.4, h + 3.04, 3.1, 3.47, 1.36, 0x49413A)
        for x in (-11.7, -8.1, -4.01, -0.21, 3.99, 8.31, 11.7):
            p.box(x, -10.21, -0.13, 0.27, 0.39, 3.81, IRON)
        for x in (-9, 0, 9):
            p.box(x, -10.61, 0.081, 8.87, 2.19, 0.081, PAVERS)
            if (x + j) % 3 == 1:
                p.figure(x + 0.623, -11.52, 0.173, j)
            if j % 2:
                for side in SIDES:
                    p.box(x + side * 2.6, -10.97, 0.12, 1.74, 1.19, 0.68, 0x7E6551)
                    p.plant(x + side * 2.6, -10.97, 0.81, 1.66)

    def planted_edges(self):
        # Small groups of honey-coloured grasses and shrubs surround the
        # pedestrian refuges. Their corners are clipped away at the zebras.
        for d in CROSSINGS:
            for offset in (-5.7, 5.7):
                for v in (-17.14, 24):
                    p = Plot(self, d + offset, v, yaw=0)
                    p.box(0, 0, 0.04, 2.05, 5.39, 0.474, 0xC8B8A5)
                    p.box(0, 0, 0.513, 1.82, 5.19, 0.044, 0x504325)
                    for i in range(6):
                        p.plant(
                            0.39 * math.cos(i * 2.32), i * 0.818 - 2.05, 0.56, 1.46, (2, 0, 2, 2, 0, 3)[i], i
                        )
            for v in (-14.25, 22.2):
                for j in range(3):
                    p = Plot(self, d + 9 + j * 2, v)
                    p.oval(0, 0, 0.11, 0.67, 0.37, 0x3C493D)
                    p.figure(0, 0, 0.104, j + 4)
        for d in (9773, 9801, 9833, 9838):
            self.garden(d, 67, 2, 12.15, True)
        for d in (6744, 6781, 6794, 6845, 6910):
            self.garden(d, -19, 2 if d < 6820 else 1, 9.1, True)
        for d, v in (
            (9796, 87.1),
            (9813, 87.5),
            (9846, 87.3),
            (9859, 88),
            (6751, -42),
            (6764, -41),
            (6787, -40),
            (6853, -40.4),
        ):
            self.garden(d, v, 0, 9.14, True)
        for d in (6741, 6783, 6821, 9838, 9844):
            p = Plot(self, d, -22.6 if d < 7000 else 67)
            for u in (-3, 3):
                p.box(u, 0, 0.04, 4.6, 1.32, 0.55, STONE)
                for j in (-1, 0, 1):
                    p.plant(u + j * 1.35, 0, 0.593, 1.67, 2)
        # A cafe terrace beyond the Subte entrance and a row of street trees.
        for d in (13665, 13669, 13673):
            p = Plot(self, d, -18.45)
            p.post(0, 0, 0.046, 0.043, 2.94, IRON)
            p.post(0, 0, 2.5, 1.472, 0.457, 0xA93829, 0.11, 10)
            p.post(0, 0, 2.334, 1.471, 0.169, 0xD04C33, n=10)
            p.post(0, 0, 0.789, 0.614, 0.095, STONE, n=10)
            for s in SIDES:
                p.box(s * 0.861, 0, 0.431, 0.464, 0.464, 0.075, BRONZE)
                p.box(s * 1.058, 0, 0.441, 0.065, 0.488, 0.535, BRONZE)
                for x in (-0.16, 0.16):
                    for y in (-0.168, 0.168):
                        p.box(s * 0.861 + x, y, 0.05, 0.061, 0.061, 0.401, IRON)

    def garden(self, d, v, kind, h, detail=False):
        p = Plot(self, d, v)
        span = h * (0.87 if kind == 0 else 0.58)
        p.canopy(0, 0, 0.035, span, h, kind, d * 0.13)
        p.oval(0.9, 0, 0.093, span * 0.59, span * 0.28, 0x566038, 9)
        if not detail:
            return
        # A spreading jacaranda fork, and fallen flower clusters beneath it.
        if kind == 0:
            p.post(0, 0, 0.05, 0.255, h * 0.38, BRONZE, 0.135, 6)
            for k in range(4):
                a = k * 1.57 + d
                x, y = math.cos(a) * span, math.sin(a) * span
                p.bar((0, 0, h * 0.26), (x * 0.143, y * 0.143, h * 0.462), 0.167, 0x635048)
                p.plant(x * 0.157, y * 0.157, h * 0.399, span * 0.577, 3, a)
            for i in range(25):
                a = i * 2.399
                p.oval(
                    math.cos(a) * i * 0.17,
                    math.sin(a) * i * 0.112,
                    0.113,
                    0.113 + i * 0.018,
                    0.092 + i * 0.012,
                    (0x9678BA, 0x705698, 0xB694CD)[i % 3],
                    6,
                )
        elif kind == 1:
            p.post(0, 0, 0.06, 0.48, h * 0.178, 0x585941, 0.75, 7)
            p.post(0, 0, h * 0.178, 0.75, h * 0.31, 0x5C643C, 0.24, 7)
        else:
            p.post(0, 0, 0.02, 0.24, h * 0.63, 0x6F4A28, 0.175, 6)
        for i in range(6):
            a = i * 1.47 + d
            p.plant(1.34 * math.cos(a), 1.2 * math.sin(a), 0.11, 1.64, (0, 2, 2)[i % 3], a)

    def planting(self):
        rng = self.k.rng
        for d in range(-49, 18071, 14):
            if any(abs(d - x) < 7 for x in CROSSINGS):
                continue
            detail = any(abs(d - x) < 135 for x in (80, 3210, 6740, 9780, 13620, 17530))
            for v in (-19, 67):
                if v > 0 and (17321 < d < 18048 or 9729 < d < 9890):
                    continue
                if v < 0 and (6700 < d < 6940 or 13568 < d < 13681 or 17578 < d < 17613):
                    continue
                self.garden(
                    d,
                    v + rng.uniform(-1.8, 1.8),
                    rng.choice((0, 0, 0, 1, 1, 2)),
                    rng.uniform(8.22, 14.75),
                    detail,
                )
            if all(abs(d - x) > 37 for x in STOPS) and not 9710 < d < 9920 and d < 17425:
                self.garden(d, 24, rng.choice((0, 0, 1)), rng.uniform(7.42, 10.8))
        for d in range(-43, 18110, 54):
            if d > 17522 or 6738 < d < 6855:
                continue
            # Paired curved highway lights over the carriageways.
            for v in (-13.4, 36):
                if (v > 0 and d > 17334) or any(abs(d - x) < 9 for x in CROSSINGS):
                    continue
                p = Plot(self, d, v)
                p.post(0, 0, 0.04, 0.128, 10.28, IRON, 0.076, 5)
                for s in SIDES:
                    p.bar((0, 0, 9.89), (0, s * 1.47, 10.83), 0.105, IRON)
                    p.bar((0, s * 1.47, 10.83), (0, s * 3.11, 11.01), 0.086, IRON)
                    p.box(0, s * 3.06, 10.881, 0.41, 1.05, 0.176, IRON)
                    p.box(0, s * 3.06, 10.816, 0.312, 0.745, 0.088, WHITE)

    def stops(self):
        # Metrobús 9 de Julio. The supports form a shallow W in cross section.
        for index, d in enumerate(STOPS):
            p = Plot(self, d, 24)
            major = d in (159, 3247, 13683, 17411)
            name = {159: 2, 3247: 0, 13683: 0, 17411: 1}.get(d, 2)
            p.box(0, 0, -0.21, 58, 8, 0.61, PAVERS)
            p.box(0, 0, 0.405, 48, 3.8, 0.03, 0x857661)
            for side in SIDES:
                p.box(0, 3.7 * side, 0.404, 57.8, 0.38, 0.035, GOLD)
                p.box(0, 3.972 * side, 0.409, 57.92, 0.052, 0.051, WHITE)
                p.box(0, 3.94 * side, 4.58, 48.43, 0.211, 0.561, GOLD)
                p.box(0, 3.89 * side, 5.132, 48.55, 0.38, 0.105, 0xD04D23)
                p.box(0, 3.73 * side, 4.54, 48.16, 0.099, 0.058, WHITE)
                p.label(0, 4.06 * side, 4.619, 7.72, 0.481, 30, math.pi if side > 0 else 0)
                for u in (-18, 17):
                    p.box(u, 3.36 * side, 3.111, 8.45, 0.21, 1.32, DARK)
                    p.label(u, 3.478 * side, 3.143, 8.24, 1.234, name, math.pi if side > 0 else 0)
                    for x in (-3, 3):
                        p.post(u + x, 3.36 * side, 3.78, 0.059, 0.98, IRON, n=5)
            p.box(0, 0, 4.39, 48.14, 7.9, 0.235, 0xA89579)
            p.box(0, 0, 4.60, 48.1, 2.76, 0.52, 0xBD6240)
            # A fine mesh and patterned windscreen separate the benches.
            for j in range(-24, 25, 6):
                for s in SIDES:
                    p.box(j, s * 1.17, 0.4, 0.188, 0.183, 4.09, BRONZE)
                    p.bar((j, s * 1.17, 3.17), (j, s * 3.95, 4.63), 0.126, BRONZE)
                    p.bar((j, 0, 4.41), (j, s * 1.17, 3.61), 0.151, BRONZE)
                if j >= 24:
                    continue
                p.label(j + 3, 0, 0.61, 5.92, 2.22, 5)
                if major:
                    for s in SIDES:
                        p.box(j + 3, 0.742 * s, 0.765, 4.78, 0.53, 0.106, 0xADABA5)
                        for x in (1.1, 4.9):
                            p.box(j + x, s * 0.78, 0.403, 0.16, 0.37, 0.38, IRON)
            if major:
                for j in range(15):
                    x = -23 + j * 3.03
                    p.figure(x, (-1 if j % 4 else 1) * (1.96 + 0.41 * (j % 3)), 0.405, j)
                for s in SIDES:
                    for x in (-28, -27, -26, -25, -24):
                        p.post(x, s * 2.52, 0.391, 0.036, 1.14, IRON, n=5)
                    p.bar((-28, s * 2.52, 1.5), (-24, s * 2.52, 1.5), 0.072, IRON)
                    p.post(-25.2, s * 3.09, 0.38, 0.115, 3.73, IRON, n=6)
                    p.label(-25.39, s * 3.09, 2.68, 1.45, 1.41, 3 if s > 0 else 4, FACING)
                p.label(-25, 0, 0.44, 1.47, 2.46, 6, FACING)

    def kiosk(self, d, v):
        p = Plot(self, d, v)
        enamel = 0x184639
        p.box(0, 0, -0.09, 3.16, 1.03, 2.43, enamel)
        p.front(0, -0.537, 0.14, 3.04, 2.03, 14)
        for s in SIDES:
            p.box(s * 1.81, -0.42, 0.17, 0.557, 0.16, 1.92, enamel)
            p.front(s * 1.81, -0.52, 0.19, 0.521, 1.83, 14)
        p.box(0, -0.37, 2.24, 4.31, 1.94, 0.14, enamel)
        p.label(0, -1.37, 2.08, 4.24, 0.36, 19)

    def crossings(self):
        for d in CROSSINGS:
            p = Plot(self, d, 0, yaw=0)
            for a, b in ((-38, -26), (-12, 12), (13, 20), (28, 35)):
                p.floor(0, (a + b) / 2, 4.61, b - a, 0xA9867A if a in (13, 28) else 0x585459)
                for x in range(a, b):
                    p.box(0, x + 0.5, 0.12, 4.49, 0.45, 0.01, 0xE7E4D7)
            p.box(-3.05, 0, 0.091, 0.49, 24, 0.02, WHITE)
            p.box(-7.28, 0, 0.09, 0.48, 24, 0.02, WHITE)
            for off in (-8, 8):
                # Motorcycle waiting area between the two stop bars.
                tile(
                    self.signs,
                    [
                        p.at(x, off - y, 0.157)
                        for x, y in ((-6, -1.18), (-6, 1.18), (-4.25, 1.18), (-4.25, -1.18))
                    ],
                    24,
                    4,
                    8,
                )
            for v in (-16.28, 24):
                isle = Plot(self, d, v, yaw=0)
                isle.box(0, 0, -0.032, 8.4, 8.26, 0.218, PAVERS)
                for s in SIDES:
                    isle.box(0, 3.14 * s, 0.192, 5.22, 0.62, 0.028, GOLD)
                    for j in (-1, 0, 1):
                        isle.post(s * 3.14, 1.51 * j, 0.18, 0.119, 0.74, IRON, n=7)
                for j in range(4):
                    isle.figure(-2.43 + j * 0.57, 1.37 * (j % 2) - 0.69, 0.187, j + 1)
                for s in SIDES:
                    # Suspended green lights on curved arms.
                    q = Plot(self, d + 2.96, v + 3.66 * s, yaw=FACING)
                    q.post(0, 0, 0.1, 0.115, 4.59, IRON, 0.075, 7)
                    q.bar((0, 0, 4.63), (-s * 1.44, 0, 5.55), 0.165, IRON)
                    q.bar((-s * 1.44, 0, 5.55), (-s * 4.89, 0, 5.55), 0.15, IRON)
                    for x, z in ((0, 3.04), (-s * 4.61, 4.17)):
                        q.box(x, 0, z, 0.486, 0.317, 1.35, 0xE4A326)
                        q.box(x, -0.17, z + 0.045, 0.396, 0.114, 1.26, DARK)
                        for i, c in enumerate((0x54D39A, 0x633E22, 0x4B1714)):
                            q.art = self.lights
                            q.disk(x, -0.241, z + 0.25 + 0.422 * i, 0.147, c, 10)
                        q.art = self.art
                    q.box(-s * 0.22, 0, 1.89, 0.53, 0.26, 0.964, GOLD)
                    q.label(-s * 0.22, -0.164, 1.91, 0.467, 0.897, 22)
            if d not in (9756, 17763):
                for v in (-19.2, 23.2):
                    q = Plot(self, d - 3.39, v, yaw=FACING)
                    q.post(0, 0, 0, 0.069, 3.7, IRON, n=6)
                    q.label(0, -0.07, 2.77, 3.54, 0.82, 7 if v < 0 else 8)
        # Corrientes corner. Public stairs with glazed mesh balustrades.
        for d in (13648, 17590):
            p = Plot(self, d, -18.32)
            p.box(0, 0, -0.05, 13.12, 7.03, 0.216, PAVERS)
            p.box(0, 0, 0.17, 9, 3.16, 0.03, DARK)
            for side in SIDES:
                p.box(0, side * 1.72, 0.22, 9.41, 0.199, 0.97, IRON)
                p.front(0, side * 1.84, 0.217, 9.36, 0.937, 13, 0 if side < 0 else math.pi)
                p.box(0, side * 1.71, 1.21, 9.45, 0.18, 0.135, 0xC7B594)
                for u in (-4.61, 4.61):
                    p.post(u, side * 1.72, 0.2, 0.137, 1.23, IRON, n=6)
            p.post(-4.48, -1.72, 0.2, 0.106, 3.71, IRON, n=6)
            p.label(-4.48, -1.92, 2, 1.79, 2.45, 15, math.pi * 0.28)
            self.kiosk(d + 11.92, -19)
        for d in (128, 3245, 6739, 9849, 13652, 17551):
            for v in (-23, 69):
                p = Plot(self, d, v)
                p.post(0, 0, 0.04, 0.32, 0.69, IRON, 0.145, 7)
                for x in (-0.104, 0.104):
                    p.post(x, 0, 0.52, 0.043, 3.18, IRON, n=5)
                p.post(0, 0, 3.68, 0.17, 0.47, WARM, 0.437, 9)
                p.post(0, 0, 4.15, 0.51, 0.148, IRON, 0.43, 9)

    def ministry(self):
        # Former Ministerio de Obras Públicas. Set the lot along the avenue,
        # with the narrow south wall towards the approaching rider.
        p = Plot(self, 6868, -58)
        sandstone = 0xCAB294
        granite = 0x846755
        p.box(0, 0, -0.45, 97, 36, 1, granite)
        p.box(0, -2, 0.55, 73, 29, 6.7, granite)
        for j in range(6):
            p.box(0, -18.92 + 0.39 * j, 0.09 * j, 35, 0.71, 0.1, 0xA6897B)
        # Lower wings, stepped floor plates, two side returns around the court.
        for s in SIDES:
            p.box(s * 29, 1, 7.25, 16, 23, 29, sandstone)
            p.front(s * 29, -10.54, 7.4, 15.61, 28.33, 12)
            p.front(s * 37.06, 1, 7.4, 22.74, 28.33, 12, s * math.pi / 2)
            p.box(s * 29, 1, 35.9, 16.54, 23.68, 0.57, CREAM)
            p.box(s * 15, 5, 7, 14, 24, 75, sandstone)
            p.front(s * 22.1, 12, 36.5, 9.7, 44.45, 12, s * math.pi / 2)
        p.box(0, -3, 7.1, 44, 22, 75, sandstone)
        for j in range(3):
            p.front(0, -14.06, 7.36 + 24.6 * j, 43.18, 24.32, 12)
            p.box(0, -14.25, 7.04 + 24.6 * j, 44.63, 0.61, 0.41, STONE)
        for x in (-21.72, -14, -6, 6, 14, 21.72):
            p.box(x, -14.22, 7.3, 0.64, 0.67, 74.7, STONE)
        for s in SIDES:
            p.front(22.05 * s, -3, 36.39, 21.81, 15.84, 12, s * math.pi / 2)
            # Keep the course's existing static end-wall steel relief.
            p.panel(self.mural, 22.12 * s, -3, 52.31, 21.47, 28.71, 0.33, 0.338, s * math.pi / 2, 0, 0.84)
        # Three bronze and glass bays and a projecting entrance marquee.
        for s in SIDES:
            for x in (12, 15, 18, 21, 24, 27, 30, 33):
                p.box(x * s, -16.625, 1.28, 2.34, 0.24, 4.19, GLASS)
                p.box(x * s, -16.817, 1.1, 2.82, 0.48, 0.27, STONE)
                p.box(x * s, -16.84, 1.37, 0.088, 0.12, 4.22, BRONZE)
                p.box(x * s, -16.83, 3.67, 2.47, 0.14, 0.113, BRONZE)
            for x in range(6):
                p.box(s * 36.605, -13.12 + 4.61 * x, 1.27, 0.47, 3.2, 4.08, GLASS)
                p.box(s * 36.811, -13.12 + 4.61 * x, 0.96, 0.56, 3.68, 0.46, STONE)
            p.box(36.44 * s, -1.89, 6.81, 0.83, 29.68, 0.44, STONE)
        p.box(0, -16.44, 6.81, 73.69, 0.877, 0.44, STONE)
        for x in (-18, -13, 13, 18):
            p.post(x, -19, 0.532, 0.081, 7.96, IRON, 0.061)
            for j, tone in enumerate((0x71BAE3, WHITE, 0x71BAE3)):
                p.face(
                    [
                        (x, -19, 7.21 + j * 0.421),
                        (x + 1.32, -19.321, 6.99 + j * 0.421),
                        (x + 1.32, -19.321, 7.41 + j * 0.421),
                        (x, -19, 7.63 + j * 0.421),
                    ],
                    tone,
                )
        for x in range(-11, 11):
            p.figure(x * 2.27, -19.65, 0.39, x)
        for x in (-5.3, 0, 5.3):
            p.box(x, -16.57, 0.55, 4.28, 0.22, 5.48, GLASS)
            for j in range(5):
                p.box(x + (j - 2), -16.74, 0.65, 0.11, 0.11, 5.21, BRONZE)
            for j in range(4):
                p.box(x, -16.75, 0.61 + j * 1.46, 4.1, 0.112, 0.094, BRONZE)
            for s in SIDES:
                p.bar((x, -16.78, 2.87), (x + 1.93 * s, -16.78, 4.41), 0.11, WARM)
                p.bar((x + 1.93 * s, -16.78, 4.41), (x, -16.78, 5.86), 0.11, WARM)
        p.box(0, -17.18, 6.14, 19, 2.71, 0.357, BRONZE)
        p.label(0, -16.55, 6.59, 16, 0.558, 25)
        for z, w, depth, h in ((82, 44.7, 24, 1.2), (83.2, 39, 18, 4.5), (87.7, 28, 14, 3.3), (91, 21, 11, 2)):
            p.box(0, -2, z, w, depth, h, STONE)
        for i in range(8):
            c = 0xD04135 if i % 2 else WHITE
            for s in SIDES:
                p.box(s * 0.69, -2, 93 + i * 2, 0.15, 0.19, 2, c)
                p.bar((s * 0.69, -2, 93 + i * 2), (-s * 0.69, -2, 95 + i * 2), 0.083, c)
        p.post(0, -2, 108, 0.142, 5, IRON, 0.068)

    def theatre(self):
        p = Plot(self, 9828, 95)
        wall = 0xD7AF75
        yellow = 0xFFDFA3
        roof = 0x395059
        p.box(0, 18, -0.41, 68, 36, 26.4, wall)
        p.hipped(0, 18, 25.98, 69, 36, 6.14, roof)
        p.box(0, 23, 29, 26, 19, 6.87, 0xCB9959)
        p.hipped(0, 23, 35.87, 26, 19, 2.88, roof)
        p.box(0, 23, 38.43, 19, 3.25, 1.67, IRON)
        p.hipped(0, 23, 40.1, 19, 3.25, 1.07, roof)
        # The stage-side elevation faces Cerrito across the sunken courts.
        p.panel(self.opera, 0, -0.082, 0, 67.9, 25.81)
        p.label(0, -5.045, 4.772, 13.37, 0.931, 31)
        for s in SIDES:
            p.front(s * 34.08, 17, 0.34, 33.95, 25.5, 8, s * math.pi / 2)
        for z, h in ((0.03, 1.09), (9.57, 1.01), (21.63, 0.897), (25.79, 0.694)):
            p.box(0, -0.49, z, 69, 1.04, h, yellow)
        for x in range(-33, 34):
            p.box(x, -1.16, 21.4, 0.431, 0.394, 0.497, wall)
        for x in (-33, -29, -22, -15, -10.5, -3.5, 3.5, 10.5, 15, 22, 29, 33):
            p.box(x, -0.544, 1, 1.24, 1.03, 8.66, wall)
            p.post(x, -0.841, 10.52, 0.65, 10.29, yellow, 0.523, 9)
            for z in (10.54, 20.75, 21.21):
                p.box(x, -0.821, z, 1.64, 1.48, 0.455, wall)
        for s in SIDES:
            for x in (13, 18.5, 25.5):
                p.pediment(s * x, -1.05, 18.9, 4.55, 1.66, wall)
                p.box(s * x, -1.05, 10.99, 4.27, 0.54, 0.39, wall)
            for x in (13.25, 18.55, 25.44):
                p.disk(x * s, -0.391, 24.02, 1.11, roof)
                p.ring(x * s, -0.469, 24.02, 1.25, 0.29, yellow)
            p.box(11 * s, -0.16, 24.88, 1.71, 2.12, 2.28, wall)
            p.post(11 * s, -0.16, 27.16, 0.55, 1.42, yellow, 0.095)
        for x in (-7, 0, 7):
            p.front(x, -0.325, 11.04, 5.8, 9.47, 15)
            p.box(x, -0.467, 1.14, 4.68, 0.266, 6.82, BRONZE)
            for off in (-1.51, 0, 1.51):
                p.box(x + off, -0.71, 1.24, 1.38, 0.362, 6.24, GLASS)
        p.box(0, -1.41, 9.47, 22.66, 3.22, 0.69, yellow)
        p.box(0, -2.81, 11.05, 22.34, 0.31, 0.24, yellow)
        for x in range(-21, 22):
            p.post(x * 0.5, -2.84, 10.15, 0.117, 0.91, wall, 0.081, 6)
        p.pediment(0, -1.01, 22.47, 22.8, 5.32, wall)
        p.disk(0, -1.19, 24.45, 1.69, yellow)
        p.ring(0, -1.24, 24.45, 1.42, 0.31, wall)
        p.pediment(0, 4, 27.06, 25.62, 5.87, wall)
        p.ring(0, 3.68, 29.06, 1.75, 0.36, CREAM)
        # Quarter-barrel glazed marquee, with a white light inside each rib.
        arc = [
            (-1.73 - 4.11 * math.sin(i * math.pi / 16), 6.16 + 3.12 * math.cos(i * math.pi / 16))
            for i in range(9)
        ]
        for (y, z), (b, c) in itertools.pairwise(arc):
            self.lights.face(
                [p.at(*v) for v in ((-10, y, z), (10, y, z), (10, b, c), (-10, b, c))], (lin(0x62C7E2),) * 4
            )
            for x in range(-10, 11):
                p.bar((x, y, z), (x, b, c), 0.114, roof)
        p.box(0, -5.95, 5.87, 20.52, 0.38, 0.37, 0x52C2D5)
        p.box(0, -4.93, 4.685, 13.56, 0.124, 1.084, GLASS)
        for x in range(-9, 10):
            p.box(x, -6.19, 5.94, 0.363, 0.121, 0.151, WHITE)
        for j in range(6):
            p.box(0, -6.08 + j * 0.6, 0.178 * j, 25, 0.82, 0.188, STONE)
        for s in SIDES:
            p.box(24 * s, -3.33, 0, 16, 4.49, 0.525, GLASS)
            for j in range(-8, 9):
                p.box(24 * s + j, -3.33, 0.539, 0.176, 4.52, 0.18, IRON)
            for u in (-5, 5):
                self.garden(9828 + 24 * s + u, 90, 2, 12, True)

    def tower(self, p):
        # Obelisco shaft with gently tapering square cross sections. The cap
        # has one opening at each of the four faces, above the 63 m sill.
        p.box(0, 0, 0.386, 10.56, 10.56, 0.18, 0xDFCEBE)
        p.box(0, 0, 0.54, 8, 8, 0.21, CREAM)
        p.art = self.lights
        for i in range(4):
            a = i * math.pi / 2
            c, s = math.cos(a), math.sin(a)

            def surface(x, z, out=0, c=c, s=s):
                r = (3.4 - z * 1.65 / 63 if z <= 63 else 1.75 * (67.5 - z) / 4.5) + out
                return (x * c + r * s, x * s - r * c, z + 0.75)

            shades = (0xFFF2D7, 0xDFCEB9, 0xE0CEBD, 0xF9EBCC)
            for j in range(63):
                r = 3.4 - j * 1.65 / 63
                end = r - 1.65 / 63
                color = lin(shades[i])
                strength = math.exp(-0.104 * j)
                tint = tuple(a * (1 - strength) + b * strength for a, b in zip(color, lin(0xFFA632)))
                p.art.face(
                    [p.at(*surface(x, z)) for x, z in ((-r, j), (r, j), (end, j + 1), (-end, j + 1))],
                    (tint,) * 4,
                )
                if j % 2 == 0:
                    p.bar(surface(-r + 0.03, j, 0.015), surface(r - 0.03, j, 0.015), 0.022, 0xDDCCA9)
            p.face(
                [surface(-1.75, 63), surface(1.75, 63), surface(0, 67.5)],
                (WHITE, 0xFFFFF4, 0xD6EAF4, 0xFFFFFE)[i],
            )
            for width, base, top, out, tone in (
                (0.375, 62.91, 64.17, 0.06, STONE),
                (0.292, 63, 64.034, 0.113, DARK),
            ):
                p.face(
                    [
                        surface(x, z, out)
                        for x, z in ((-width, base), (width, base), (width, top), (-width, top))
                    ],
                    tone,
                )
            p.bar(surface(0, 63, 0.15), surface(0, 64, 0.15), 0.059, IRON)
            tile(
                self.signs,
                [
                    p.at(*surface(x, z, 0.067))
                    for x, z in ((-2.21, 4.9), (2.21, 4.9), (2.21, 10.8), (-2.21, 10.8))
                ],
                26 + i,
                4,
                8,
            )
        p.art = self.art
        p.post(0, 0, 68.21, 0.071, 1.811, IRON, 0.038)
        p.box(0, 3.38, 0.75, 0.71, 0.114, 1.8, BRONZE)
        # Continuous oval railing, larger uprights at the panel joints.
        for j in range(160):
            a = math.tau * j / 160
            b = math.tau * (j + 1) / 160
            x, y = 9 * math.cos(a), 7.9 * math.sin(a)
            w = 0.107 if j % 8 == 0 else 0.044
            p.box(x, y, 0.37, w, w, 1.84 if j % 8 == 0 else 1.63, IRON)
            for z in (0.57, 1.89):
                p.bar((x, y, z), (9 * math.cos(b), 7.9 * math.sin(b), z), 0.058, IRON)
        # Six curved poles, each with a bank of eight floodlights.
        for x in (-11, 0, 11):
            for s in SIDES:
                y = s * 9.96
                p.post(x, y, 0.41, 0.185, 4.15, IRON, 0.105)
                p.bar((x, y, 4.53), (x, s * 9.59, 5.46), 0.19, IRON)
                p.bar((x, s * 9.59, 5.46), (x, s * 8.89, 5.91), 0.166, IRON)
                for u in (-0.612, -0.204, 0.204, 0.612):
                    for z in (5.83, 6.22):
                        p.box(x + u, 8.875 * s, z, 0.376, 0.21, 0.34, IRON)
                        p.box(x + u, 8.761 * s, z + 0.042, 0.298, 0.068, 0.245, WARM)

    def topiary(self):
        green = 0x4B933A
        light = 0x9CC937
        # The two planted letters span 13.27 m at the north end.
        q = Plot(self, 17747, 47.6, up=0.51, yaw=-0.497)
        q.art = self.lights
        for x in (-3.41, 3.41):
            q.box(x, 0, 0, 6.45, 1.66, 0.44, 0x557132)
        q.box(-5.895, 0, 0.41, 1.47, 1.39, 6.07, green)
        # Two half rings with continuous edges form the rounded lobes.
        for z in (2.18, 4.77):
            for t in SIDES:
                q.box(-4.38, 0, z + t * 1.145 - 0.56, 3.07, 1.389, 1.12, green)
            for i in range(16):
                a, b = i * math.pi / 16, (i + 1) * math.pi / 16
                pts = [
                    (-2.88 + u * math.sin(t), z + v * math.cos(t))
                    for u, v, t in ((2.32, 1.705, a), (2.32, 1.705, b), (1.15, 0.585, b), (1.15, 0.585, a))
                ]
                for s in SIDES:
                    q.face([(x, 0.695 * s, h) for x, h in pts[::s]], green)
                for j in (0, 2):
                    q.face(
                        [
                            (x, y, h)
                            for n, y in ((j, -0.695), (j + 1, -0.695), (j + 1, 0.695), (j, 0.695))
                            for x, h in [pts[n]]
                        ],
                        0x386828,
                    )
        for s in SIDES:
            q.bar((3.19 + s * 2.36, 0, 0.32), (3.19 + s * 0.21, 0, 6.15), 1.48, light)
        q.box(3.19, 0, 5.91, 1.605, 1.479, 0.54, light)
        q.box(3.19, 0, 1.47, 3.72, 1.4, 1.41, light)
        for _ in range(560):
            x = self.k.rng.uniform(-6.32, 6.08)
            z = self.k.rng.uniform(0.64, 6.17)
            if x < 0:
                dz = min(abs(z - 2.18), abs(z - 4.77))
                dx = max(x + 2.88, 0)
                if (dx / 2.24) ** 2 + (dz / 1.62) ** 2 >= 1 or (
                    x > -5.09 and (dx / 1.28) ** 2 + (dz / 0.67) ** 2 <= 1
                ):
                    continue
                tone = 0x6FAB3F
            else:
                dx = abs(x - 3.19)
                if abs(dx - 2.54 + 0.37 * z) > 0.56:
                    continue
                tone = 0x7FB73A
            q.face([(x, -0.77, z), (x + 0.12, -0.775, z + 0.034), (x + 0.066, -0.776, z + 0.16)], tone)
        for x in range(-12, 13):
            q.plant(x * 0.61, -0.88, 0, 0.915, 0, 0.1 * x)

    def plaza(self):
        p = Plot(self, 17699, 47.6)
        p.box(0, 0, -0.38, 147, 23.29, 0.746, PAVERS)
        for x in range(-73, 74, 3):
            p.box(x, 0, 0.368, 0.055, 23.2, 0.016, 0x918677)
        self.tower(p)
        self.topiary()
        for s in SIDES:
            p.box(44 * s, 0, 0.367, 37, 17, 0.13, GRASS)
            for x in (25.5, 62.5):
                p.post(x * s, 0, 0.367, 8.5, 0.127, GRASS, n=28)
            for x in range(21, 64, 2):
                for side in SIDES:
                    p.plant(x * s, (7.45 + 0.41 * math.sin(x)) * side, 0.49, 2.35, 2 if x % 3 else 0, x)
            # A blue-white-blue flag rising above each garden.
            x = 33 * s
            p.post(x, 0, 0.5, 0.157, 21.87, IRON, 0.068)
            for idx, color in enumerate((0x69BEE2, WHITE, 0x69BEE2)):
                z = 18.68 + 1.14 * idx
                for j in range(7):
                    p.face(
                        [
                            (x + t, 0.78 * math.sin(t), z + h - 0.044 * t)
                            for t, h in ((j, 0), (j + 1, 0), (j + 1, 1.14), (j, 1.14))
                        ],
                        color,
                    )
            p.disk(x + 3.5, -0.625, 20.19, 0.367, GOLD)
            for side in SIDES:
                self.garden(17699 + s * (64 if s == 1 else 49), 47.6 + side * 7.42, 2, 11)
                for x in (13, 18):
                    p.box(x * s, 8 * side, 0.38, 0.5, 4.37, 0.45, STONE)
        self.skyline()

    def skyline(self):
        # The eastern curtain wall towers above 11 floors of balconies
        # across the square. Mix horizontal and vertical corner displays.
        for side in SIDES:
            for j, d in enumerate((17570, 17605, 17640, 17692, 17734, 17780, 17824)):
                p = Plot(self, d, 108 if side > 0 else -61)
                h = (45, 33, 48, 39, 42, 34, 49)[j]
                if side < 0 and j >= 5:
                    h = 54 if j == 5 else 80
                p.box(0, 0, -0.8, 34, 29, h + 0.8, STONE)
                p.front(-side * 17.04, 0, 0.1, 28, h - 0.44, (9, 4, 5, 6, 8, 7, 9)[j], -side * math.pi / 2)
                p.front(side * 17.06, 0, 0.1, 28, h - 0.44, (8, 9, 6, 4, 7, 1, 9)[j], side * math.pi / 2)
                for x in (-12.3, -5.1, 6.4, 12.7):
                    p.box(x, -14.915, 0.4, 0.49, 0.91, h - 0.4, STONE)
                for i in range(math.ceil(h / 26)):
                    z = i * 26
                    p.front(0, -14.57, z, 33.86, min(26, h - z), (5, 7, 6, 1, 4, 9, 9)[j])
                p.box(0, 0, h, 34.32, 29.6, 0.51, CREAM)
                p.front(0, -15.62, 0.2, 33.89, 4.47, 10 + j % 2)
                for t in (-1, 1):
                    p.box(8.3 * t, -15.997, 3.3, 16.23, 1.67, 1.092, IRON)
                    p.label(8.3 * t, -16.87, 3.34, 16.2, 0.968, 16 + (t + j) % 6)
                if j == 3 and side > 0:
                    for z in range(11):
                        p.box(0, -15.53, 5.1 + z * 3, 33.94, 2.46, 0.532, WHITE)
                    p.box(0, -16, 3.53, 34, 3.24, 0.81, 0x276E55)
                    p.label(0, -15.56, 36.24, 32.49, 2.84, 23)
                elif side < 0 and j >= 5:
                    for x in range(-16, 17, 2):
                        p.box(x, -14.92, 3, 0.194, 0.94, h - 17, IRON)
                    for i in range(5):
                        p.box(0, -15.1, h - 15 + i * 3, 34, 1.94, 0.52, WHITE)
                    for i in range(4):
                        p.box(0, i, h + i * 1.34, 32 - 2 * i, 26 - i * 2, 1.34, STONE)
                elif j == (1 if side < 0 else 4):
                    p.box(-8, -14.98, 3, 5.76, 0.72, 30.72, IRON)
                    p.label(-8, -15.42, 3, 5.76, 30.72, 14)
                    p.label(7, -15.44, 8, 12, 10, 9 if side > 0 else 12)
                elif j in (0, 2, 5):
                    p.label(-side * 10.22, -15.45, 9, 13.5, 21, 9 + (j + side) % 5)
                    p.label(-side * 17.19, -7.73, 9, 13.5, 21, 9 + (j + side) % 5, -side * math.pi / 2)
                    p.disk(-side * 10.22, -15.55, 34, 3.45, WARM)
                    p.ring(-side * 10.22, -15.68, 34, 3.31, 0.34, 0xC74929)
                    for hour in range(12):
                        a = hour * math.pi / 6
                        p.disk(
                            -side * 10.22 + 2.58 * math.sin(a), -15.76, 34 + 2.58 * math.cos(a), 0.145, IRON, 7
                        )
                    p.bar((-side * 10.22, -15.81, 34), (-side * 10.22 + 1.45, -15.81, 33.49), 0.285, IRON)
                    p.bar((-side * 10.22, -15.81, 34), (-side * 10.22 - 1.12, -15.81, 35.85), 0.173, IRON)
                else:
                    p.label(0, -15.54, 12, 23, 11, 13)
                    for x in range(-12, 14, 6):
                        p.box(x, -15.47, h, 0.26, 0.22, 3, IRON)
                    p.label(0, -15.72, h + 1, 28, 6, 9 + j % 4)


def scenery(k):
    city = Avenida(k)
    city.buildings()
    city.planting()
    city.stops()
    city.crossings()
    city.planted_edges()
    city.ministry()
    city.theatre()
    city.plaza()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 12.0,
    "land": {"mid": 0xA2A092},
    "sky": [0xFFF19E, 0xFF9871, 0xC293A8, 0x6D79B6, 0x334879],
    "haze": 0xCCC0AE,
    "light": [0xFFDEAA, 2.13],
    "fill": [0xDFDDDA, 0xB7A994],
    "sun_radius": 11,
    "sun_altitude": 0.27,
    "sun_azimuth": 0.80,
}
