"""The Royal Way from Prašná brána across the Vltava to Hradčany."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 194),
    (1300, 197),
    (2400, 193),
    (3640, 194),
    (5120, 199),
    (6120, 195),
    (7990, 192),
    (10000, 189),
    (10600, 194),
    (11080, 195),
    (11540, 189),
    (13400, 194),
    (15100, 205),
    (16480, 224),
    (17500, 253),
    (18600, 247),
    (19700, 263),
    (21000, 271),
    (21525, 272),
)
WATER = 182


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in st) / length

    def height(d):
        for (a, z), (b, y) in itertools.pairwise(PROFILE):
            if d <= b:
                return z + (y - z) * smooth(a, b, d)
        return PROFILE[-1][1]

    def heading(d):
        winding = 0.32 * math.sin(d / 147) + 0.19 * math.sin(d / 61) + 0.17 * math.sin(d / 415)
        return winding * (1 - smooth(10120, 10510, d) + smooth(11130, 11560, d))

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
    return rows, st, length, mean, 0.06


def width(d):
    return 3.68 + 1.35 * smooth(10460, 10580, d) * (1 - smooth(11110, 11280, d))


def road(r, st, length, col, bc):
    b = bc.Builder("PragueSetts", "terrain")
    b.colours = []
    b.uvs = []
    for i, p in enumerate(r.s[:-1]):
        # The fan runs across the carriageway. A pair of granite gutters
        # separates it from the smaller contrasting stones of the sidewalk.
        for a, e, z, c, scale in (
            (-1.68, 1.68, 0.054, 0xF7E5DA, 1.21),
            (-1, 1, 0.079, 0xAEB3C1, 2.15),
            (-1.047, -1, 0.088, 0x665B59, 0.67),
            (1, 1.047, 0.088, 0x665B59, 0.67),
        ):
            pts = [(n, v * width(r.s[n]["d"])) for n, v in ((i, a), (i + 1, a), (i + 1, e), (i, e))]
            b.quad(*[r.at(n, v, z) for n, v in pts])
            b.colours.extend([lin(c)] * 4)
            b.uvs.extend((r.s[n]["d"] / scale, v / scale) for n, v in pts)
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Royal Way terraces", "terrain")
    b.colours = []
    w = bc.Builder("VltavaWater", "terrain")
    w.colours = []

    def z(i, v):
        p = r.s[i]
        d = p["d"]
        bank = 1 - smooth(10530, 10568, d) + smooth(11118, 11154, d)
        h = p["z"] + (5 + 4 * math.sin(d / 331)) * smooth(30, 150, abs(v))
        if v > 0 and d > 18500:
            h -= 34 * smooth(32, 160, v) * smooth(18500, 20200, d)
        if 21030 < d < 21415 and v > 0:
            h = p["z"] - min(13, max(0, v - 75) * 0.2)
        return WATER - 2.5 + (h - WATER + 2.5) * bank - 0.18

    def pt(i, v):
        p = r.s[i]
        x, y, _ = r.at(i, v)
        f = smooth(36, 147, abs(v))
        return x + (p["x"] - x) * f, y + (p["y"] + v - y) * f, z(i, v)

    for i in range(0, len(r.s) - 3, 3):
        j = i + 3
        for a, e, c in (
            (-730, -120, 0x959977),
            (-120, -35, 0xB3A38C),
            (-35, -6, 0xBEB3A3),
            (-6, 6, 0xC5B9AC),
            (6, 35, 0xBCAD9C),
            (35, 120, 0xA49680),
            (120, 730, 0x919A79),
        ):
            b.quad(*[pt(n, v) for n, v in ((i, a), (j, a), (j, e), (i, e))])
            b.colours.extend([lin(c)] * 4)
        if 10480 < r.s[i]["d"] < 11210:
            # Dark reflections beside the quay and below the span soften
            # into the sky colour toward the open river.
            stops = (-1900, -434, -366, -222, -105, -31, -12, -7, 7, 12, 36, 104, 185, 286, 401, 490, 1900)
            for a, e in itertools.pairwise(stops):
                four = ((i, a), (j, a), (j, e), (i, e))
                w.quad(*[(*pt(n, v)[:2], WATER) for n, v in four])
                for n, v in four:
                    d = r.s[n]["d"]
                    bank = min(d - 10548, 11133 - d, 446 - abs(v))
                    light = smooth(3, 68, bank) * smooth(6, 36, abs(v))
                    sky = smooth(28, 292, abs(v))
                    rgb = (
                        0.024 + 0.058 * light + 0.08 * sky,
                        0.071 + 0.129 * light + 0.097 * sky,
                        0.074 + 0.155 * light + 0.154 * sky,
                    )
                    w.colours.append((*rgb, 1.0))
    b.build(col)
    w.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return z(i, v)

    return None, sample


CREAM = 0xFFE6B5
STONE = 0xB59370
IRON = 0x24222A
GOLD = 0xF8B945
COPPER = 0x59958B
SLATE = 0x313449
TILE = 0xBA5339
GLASS = 0x344452
BROWN = 0x594039
BRONZE = 0x355451
SIDE = (-1, 1)
FACING = -math.pi / 2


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

    def __init__(self, scene, d, v, up=0, yaw=None):
        self.s = scene
        self.art = scene.art
        self.origin, self.h = site(scene.k, d, v)
        self.z = up
        self.yaw = (0 if v > 0 else math.pi) if yaw is None else yaw
        self.c, self.sn = math.cos(self.yaw), math.sin(self.yaw)

    def at(self, x, y, z=0):
        return self.origin(self.c * x - self.sn * y, self.sn * x + self.c * y, z + self.z)

    def box(self, x, y, z, w, depth, height, c, a=0):
        self.art.box(self.at(x, y, z), (w, depth, height), self.h + self.yaw + a, lin(c))

    def post(self, x, y, z, r, height, c, top=None, n=8):
        tone = lin(c)
        self.art.tube(self.at(x, y, z), r, r if top is None else top, height, tone, tone, n, tone)

    def bar(self, a, b, w, c):
        beam(self.art, self.at(*a), self.at(*b), w, w, lin(c))

    def face(self, pts, c):
        self.art.face([self.at(*p) for p in pts], (lin(c),) * len(pts))

    def label(self, x, y, z, w, h, index, a=0, sheet=None):
        ca, sa = math.cos(a), math.sin(a)
        mesh, cols, rows = sheet or (self.s.signs, 4, 5)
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
        # The four painted frontages in each sheet have different widths.
        # End at the eaves so real roofs replace the photographed sky.
        if span == 0.25 and (mesh is self.s.houses or mesh is self.s.arcades):
            i = round(u * 4)
            edges = (0, 0.286, 0.531, 0.745, 1) if mesh is self.s.arcades else (0, 0.301, 0.51, 0.765, 1)
            u = edges[i]
            span = edges[i + 1] - u
            if mesh is self.s.arcades:
                top = min(top, 0.748)
        dx, dy = math.cos(a) * w * 0.5, math.sin(a) * w * 0.5
        picture(
            mesh,
            [self.at(x + dx * t, y + dy * t, z + up) for t, up in ((-1, 0), (1, 0), (1, h), (-1, h))],
            ((u + 0.002, bottom), (u + span - 0.002, bottom), (u + span - 0.002, top), (u + 0.002, top)),
        )

    def wall(self, x, y, z, w, h, a=0):
        self.panel(self.s.stone, x, y, z, w, h, 0, w / 3.8, a, 0, h / 3.4)

    def roof(self, x, y, z, w, d, rise, c=TILE):
        self.art.roof(self.at(x, y, z), w, d, rise, self.h + self.yaw, lin(c))

    def volume(self, x, y, z, w, d, rise, c, ridge=0):
        # A hipped slate roof. A non-zero ridge leaves a short spine at the top.
        a, b, t = w / 2, d / 2, z + rise
        corners = [(x + i * a, y + j * b, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        peaks = [(x + i * ridge * 0.5, y, t) for i in (-1, 1, 1, -1)]
        for j in range(4):
            pts = [corners[j - 1], corners[j], peaks[j]]
            if peaks[j] != peaks[j - 1]:
                pts.append(peaks[j - 1])
            self.face(pts, c if j % 2 else 0x212539)
        if ridge:
            self.bar(*peaks[:2], 0.17, 0x6C716E)

    def arch(self, x, y, z, w, h, c, border=CREAM):
        # Pointed voussoirs and a deep reveal.
        for size, dep, col in ((0.5, 0, border), (0.394, -0.044, c)):
            self.face(
                [
                    (x + a * w * size, y + dep, z + b * h)
                    for a, b in (
                        (-1, 0),
                        (1, 0),
                        (1, 0.68),
                        (0.7, 0.85),
                        (0, 0.76 + size * 0.48),
                        (-0.7, 0.85),
                        (-1, 0.68),
                    )
                ],
                col,
            )

    def ring(self, x, y, z, r, w, c, n=20):
        for j in range(n):
            self.face(
                [
                    (x + math.sin(k * math.tau / n) * a, y, z + math.cos(k * math.tau / n) * a)
                    for a, k in ((r - w, j), (r - w, j + 1), (r, j + 1), (r, j))
                ],
                c,
            )

    def cross(self, x, y, z, w):
        self.bar((x, y, z), (x, y, z + 2 * w), 0.115 * w, GOLD)
        self.bar((x - 0.62 * w, y, z + 1.29 * w), (x + 0.62 * w, y, z + 1.29 * w), 0.124 * w, GOLD)

    def spire(self, x, y, z, r, h):
        self.post(x, y, z, r, h, SLATE, 0.026)
        self.post(x, y, z + h, r * 0.1, r * 0.33, GOLD, n=6)

    def contact(self, x, y, w, d, z=0.116, a=0.0):
        # Soft grounding on the sunlit paving. These quads share a single
        # radial shader and overhang the footprint at the outer corners.
        c, s = math.cos(a), math.sin(a)
        pts = [
            self.at(x + u * c - v * s, y + u * s + v * c, z) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))
        ]
        # The transparent layer uses U = 0..1 for the skyline, 2..3 here.
        picture(self.s.roofs, pts, ((2, 0), (3, 0), (3, 1), (2, 1)))

    def visitors(self, x, y, i, a=0.0, z=0.07):
        self.contact(x, y, 1.377, 0.79, z + 0.052, a)
        self.panel(
            self.s.people, x, y, z, 1.98 if i % 4 else 1.52, 1.65 + 0.047 * (i % 5), i % 4 * 0.25, 0.25, a
        )

    def lamp(self, x, y, z=0.05):
        self.contact(x, y, 0.867, 0.598, z + 0.084)
        self.contact(x - 0.49, y, 1.188, 0.239, z + 0.089)
        self.post(x, y, z, 0.213, 0.51, IRON, 0.148, 6)
        self.post(x, y, z + 0.51, 0.112, 2.68, 0x34443E, 0.064, 6)
        self.post(x, y, z + 3.19, 0.13, 0.32, IRON, 0.313, 6)
        self.post(x, y, z + 3.51, 0.23, 0.68, 0xFFE39B, 0.335, 6)
        self.post(x, y, z + 4.19, 0.396, 0.32, IRON, 0.047, 6)
        for sign in SIDE:
            self.bar((x + sign * 0.22, y, z + 3.5), (x + sign * 0.31, y, z + 4.2), 0.035, IRON)

    def linden(self, x, y, h):
        self.contact(x - 0.46, y, h * 0.41, h * 0.341)
        self.contact(x, y, 1, 0.96)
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

    def dome(self, x, y, z, r):
        for a, b, c, e in (
            (0, 0.22, 1, 1.06),
            (0.22, 0.52, 1.06, 0.961),
            (0.52, 0.78, 0.961, 0.74),
            (0.78, 1, 0.74, 0.242),
        ):
            self.post(x, y, z + a * r, c * r, (b - a) * r, COPPER, e * r, 16)
            for i in range(0, 16, 2):
                cs = math.cos(i * math.pi / 8) * r
                sn = math.sin(i * math.pi / 8) * r
                self.bar(
                    (x + cs * c, y + sn * c, z + a * r),
                    (x + cs * e, y + sn * e, z + b * r),
                    r * 0.023,
                    0x375F5C,
                )
        self.post(x, y, z + r, r * 0.25, r * 0.42, 0x315858, n=10)
        self.post(x, y, z + r * 1.42, r * 0.307, r * 0.37, COPPER, 0.034, 10)
        self.cross(x, y, z + r * 1.79, r * 0.122)

    def figure(self, x, y, z, s, c):
        self.post(x, y, z, 0.32 * s, 1.22 * s, c, 0.19 * s, 6)
        self.post(x, y, z + 1.22 * s, 0.19 * s, 0.36 * s, c, 0.43 * s, 6)
        self.post(x, y, z + 1.58 * s, 0.195 * s, 0.382 * s, c, 0.15 * s, 7)
        self.bar((x - 0.36 * s, y, z + 1.48 * s), (x - 0.145 * s, y - 0.31 * s, z + 1.11 * s), 0.179 * s, c)
        self.bar((x + 0.34 * s, y, z + 1.49 * s), (x + 0.22 * s, y - 0.36 * s, z + 1.32 * s), 0.159 * s, c)


class Prague:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        (
            self.houses,
            self.arcades,
            self.stone,
            self.saints,
            self.people,
            self.signs,
            self.belfry,
            self.tracery,
            self.hall,
            self.roofs,
            self.cobbles,
        ) = [
            pictured(k, n)
            for n in (
                "BohemianHouses",
                "SquareArcades",
                "BohemianStone",
                "BridgeSaints",
                "PragueVisitors",
                "OrlojFace",
                "GothicBelfry",
                "GothicTracery",
                "OldTownHall",
                "HradcanyRoofs",
                "PragueSetts",
            )
        ]

    def square(self, d1, d2, left, right):
        # Follow the profile to avoid triangles disappearing below the ground.
        for d in range(d1, d2, 5):
            pts = [(n, v) for n, v in ((d, -right), (d + 5, -right), (d + 5, left), (d, left))]
            picture(
                self.cobbles,
                [self.k.road.pos(n, v, 0.023) for n, v in pts],
                [(n / 2.1, v / 2.1) for n, v in pts],
            )

    def row_house(self, p, i, w, h, square=False, detail=False):
        colour = (0xE7AC56, 0xF3E1C1, 0xE99879, 0xB3CCBB)[i]
        tile = (TILE, 0xC46A47, 0x913B29, 0xAF4839)[i]
        p.box(0, 4.75, -3, w, 9.5, h + 3, colour)
        p.roof(0, 4.75, h - 0.12, w, 9.58, 3.62, tile)
        p.panel(self.arcades if square else self.houses, 0, -0.052, -0.17, w, h + 0.48, 0.25 * i, 0.25)
        if not detail:
            if square:
                for sign in SIDE:
                    p.panel(
                        self.houses,
                        sign * (w / 2 + 0.031),
                        4.75,
                        -0.17,
                        9.5,
                        h + 0.21,
                        0.25 * ((i + 1) % 4),
                        0.25,
                        math.pi / 2,
                    )
            return
        for sign in SIDE:
            p.panel(
                self.houses,
                sign * (w / 2 + 0.041),
                4.75,
                -0.25,
                9.49,
                h + 0.35,
                0.25 * ((i + 1) % 4),
                0.25,
                math.pi / 2,
            )
            p.box(sign * w * 0.25, 2.16, h + 0.79, 1.22, 1.91, 1.62, colour)
            p.box(sign * w * 0.25, 1.16, h + 1.01, 0.82, 0.091, 1.11, GLASS)
            p.roof(sign * w * 0.25, 2.08, h + 2.41, 1.36, 1.94, 0.56, tile)
        p.box(w * 0.36, 5.7, h + 1.96, 0.91, 1.11, 3.32, colour)
        p.box(w * 0.36, 5.7, h + 5.28, 1.11, 1.31, 0.29, tile)
        p.box(0, -0.09, h - 0.56, w + 0.082, 0.34, 0.214, CREAM)
        p.box(0, -0.143, h - 0.34, w + 0.184, 0.53, 0.21, 0xA88263)
        if square:
            # Alternating stepped Dutch gables and arched shops on the square.
            n = 3 + i % 2
            for j in range(n):
                span = w * (0.67 - 0.14 * j)
                z = h + j * 1.22 - 0.18
                p.box(0, 0.31, z, span, 0.88, 1.19, colour)
                p.box(0, 0.2, z + 1.19, span + 0.19, 1.06, 0.18, CREAM)
                if j < n - 1:
                    p.arch(0, -0.22, z, 0.91, 1.16, GLASS)
            p.post(0, 0, z + 1.36, 0.147, 0.48, STONE)
        else:
            y = -0.71
            p.bar((w * 0.36, -0.09, 3.82), (w * 0.36, -1.47, 3.82), 0.085, IRON)
            p.bar((w * 0.36, -0.09, 4.51), (w * 0.36, -1.36, 3.82), 0.07, IRON)
            p.post(w * 0.36, y - 0.5, 2.91, 0.32, 0.68, 0xFFE89D, 0.39, 6)
            p.post(w * 0.36, y - 0.5, 3.59, 0.427, 0.28, IRON, 0.043, 6)
        if i % 2 == 0:
            p.label(0, -0.114, 3.04, 3.92, 0.79, 9 + i)
            self.awning(p, 0, -0.151, 3.04, 4.4, 0x8B3B24 if i == 2 else 0x3B7166)

    def awning(self, p, x, y, z, w, c):
        for i in range(9):
            a, b = x + w * (i / 9 - 0.5), x + w * ((i + 1) / 9 - 0.5)
            col = CREAM if i % 2 else c
            p.face(((a, y, z), (b, y, z), (b, y - 1.46, z - 0.55), (a, y - 1.46, z - 0.55))[::-1], col)
            p.face(
                (
                    (a, y - 1.46, z - 0.55),
                    (b, y - 1.46, z - 0.55),
                    (b, y - 1.46, z - 0.84),
                    (a, y - 1.46, z - 0.84),
                )[::-1],
                col,
            )

    def streets(self):
        for d in range(-47, 21640, 13):
            if 43 < d < 149 or 10463 < d < 11240 or 21010 < d < 21413:
                continue
            plaza = 3511 < d < 3840
            special = plaza or 6020 < d < 6270 or 14145 < d < 14402 or 16290 < d < 16662
            for side in SIDE:
                offset = 6.69
                if plaza:
                    if side > 0 and 3667 < d < 3750:
                        continue
                    offset = 38 if side > 0 else 28
                if 6020 < d < 6270:
                    if side > 0 and 6122 < d < 6167:
                        continue
                    offset = 19 if side > 0 else 13
                if 14145 < d < 14402:
                    if side > 0 and 14331 < d < 14371:
                        continue
                    offset = 23 if side > 0 else 13
                if side > 0 and 16484 < d < 16514:
                    continue
                i = self.k.rng.randrange(4)
                p = Plot(self, d, side * (offset + self.k.rng.uniform(0, 0.59)))
                h = 10.8 + 1.49 * i + 1.32 * math.cos(d * 1.52 + side)
                self.row_house(p, i, 13.28, h, plaza or 6020 < d < 6270, special)
                # Vary the shop rhythm on the long connecting lanes. Lighter
                # frontages take a dark fabric canopy with alternating scallops.
                if not special:
                    phase = (d * side + 2 * i) % 19
                    if phase in (0, 1, 2, 5):
                        x = 0.64 if i == 0 else 0
                        p.label(x, -0.17, h * 0.269, 3.11, 0.72, (18, 11, 9, 19)[i])
                        self.awning(p, x, -0.207, h * 0.269, 4.31, (0x375478, 0x962D1F, 0x366155, 0x256855)[i])
                    elif phase in (4, 7, 11):
                        p.box(0, -0.13, h * 0.259, 13.22, 0.36, 0.24, 0xE4C89B)
                        p.box(-4.28, -0.22, h * 0.292, 2.51, 0.57, 0.4, 0x563729)
                        for x in (-4.91, -4.26, -3.61):
                            p.canopy(x, -0.37, h * 0.292 + 0.41, 0.43, 0.53, 0x607E29)
                    if (d + side) % 7 == 1:
                        p.bar((4.5, 0, 4.68), (4.5, -1.2, 4.68), 0.062, IRON)
                        p.post(4.5, -1.08, 4.06, 0.27, 0.63, 0xFFDB9C, 0.33, 5)
                        p.post(4.5, -1.08, 4.69, 0.38, 0.16, IRON, 0.04, 5)
                    if i > 0:
                        # At an exposed party wall, keep the side windows
                        # aligned to the eaves on the uphill side.
                        p.panel(
                            self.houses,
                            -6.69 * side,
                            4.75,
                            -0.53,
                            9.5,
                            h + 0.57,
                            0.25 * ((i + 1) % 4),
                            0.25,
                            math.pi / 2,
                        )
                if (
                    i == 0
                    and not special
                    and any(
                        abs(d - b) < 21
                        for b in (43, 150, 3511, 3840, 6020, 6270, 10463, 11240, 14145, 14402, 21010, 21413)
                    )
                ):
                    p.panel(
                        self.houses,
                        -6.69 * side,
                        4.75,
                        -0.21,
                        9.5,
                        h + 0.24,
                        0.25 * ((i + 1) % 4),
                        0.25,
                        math.pi / 2,
                    )
                if d % 5 == 0 and not special:
                    p.visitors(0, -1.17, i, side * 1.03)
                if d % 3 == 0 and not special:
                    p.box(3.2, 4.45, h + 1.64, 0.91, 0.87, 3.21, STONE)
        for a, b, left, right in (
            (45, 151, 44, 32),
            (3510, 3850, 56, 35),
            (6015, 6280, 35, 29),
            (10460, 10540, 35, 40),
            (11135, 11250, 49, 48),
            (14140, 14410, 32, 20),
            (21000, 21425, 69, 36),
        ):
            self.square(a, b, left, right)
        for d, v, h in (
            (92, -17, 7.8),
            (103, 10, 7),
            (3657, 17, 8),
            (3671, -18, 6),
            (3691, -16, 7),
            (6146, -9, 7),
            (10526, -10, 8),
            (10533, 14, 8),
            (14296, 16, 7),
            (14329, 14, 7),
            (21195, -13, 7),
            (21232, -11, 9),
            (21206, 26, 7),
        ):
            Plot(self, d, v).linden(0, 0, h)
        # Alternating pale borders and diamonds made from black and white cubes.
        for a, b in ((55, 117), (3600, 3700), (6095, 6175), (16410, 16582), (21120, 21245)):
            for side in SIDE:
                for d in range(a, b, 2):
                    tile(
                        self.signs,
                        [
                            self.k.road.pos(dd, v * side, 0.067)
                            for dd, v in ((d, 4.06), (d + 2, 4.06), (d + 2, 6.06), (d, 6.06))
                        ],
                        15,
                        4,
                        5,
                    )
            for d in range(a + 6, b, 19):
                p = Plot(self, d, 5.42 if d % 2 else -5.42)
                p.visitors(0, 0, d, -0.99 if d % 2 else 0.95)
        for d, v in (
            (96, -6.2),
            (105, 5.71),
            (3655, -5.98),
            (3677, 6.12),
            (6141, -6),
            (6168, 5.9),
            (16497, -5.17),
            (16523, 5.25),
            (16548, -5.27),
            (21204, -6.13),
            (21232, 6.36),
        ):
            Plot(self, d, v).lamp(0, 0)

    def cafe(self, p, sign):
        # A scalloped parasol shades four chairs around a brass-footed table.
        p.contact(0, 0, 3.23, 2.66)
        p.post(0, 0, 0.042, 0.047, 2.78, IRON)
        p.post(0, 0, 0.77, 0.76, 0.087, CREAM, n=12)
        for j in range(12):
            a, b = j * math.pi / 6, (j + 1) * math.pi / 6
            c = CREAM if j % 2 else sign
            x, y = 1.96 * math.cos(a), 1.96 * math.sin(a)
            u, v = 1.96 * math.cos(b), 1.96 * math.sin(b)
            p.face(((0, 0, 2.96), (x, y, 2.35), (u, v, 2.35)), c)
            p.face(((x, y, 2.35), (u, v, 2.35), ((x + u) * 0.5, (y + v) * 0.5, 2.16)), c)
        for side in SIDE:
            for t in SIDE:
                p.box(side * 0.75, t * 0.63, 0.14, 0.48, 0.46, 0.39, BROWN)
                p.box(side * 0.943, t * 0.63, 0.54, 0.085, 0.46, 0.46, sign)

    def gate(self, d, top, width, powder=False):
        p = Plot(self, d, 0, 0, FACING)
        half = width / 2
        gap = 4.85
        for s in SIDE:
            center = s * (half + gap) * 0.5
            p.contact(center, 0, 4.03, 10.51)
            p.box(center, 0, -0.71, half - gap, 9.8, top + 0.71, SLATE)
            p.wall(center, -4.94, -0.32, half - gap, top + 0.33)
            p.wall((half + 0.042) * s, 0, -0.32, 9.8, top + 0.33, math.pi / 2)
            p.wall((gap - 0.046) * s, 0, -0.31, 9.78, 3.52, math.pi / 2)
            for j in range(3):
                p.box(center, -5, j * 0.428, half - gap + 0.12, 0.4, 0.38, STONE)
            for z in (3, 7.4, 13.1):
                p.arch(center, -5.07, z, 1.93, 3.9, IRON, 0x9E876D)
                p.figure(center, -5.12, z + 0.23, 1.14, 0xAD9377)
                p.post(center, -5.25, z + 2.78, 0.66, 1.73, STONE, 0.02, 6)
            for j in range(10):
                p.box((half - 0.28) * s, -4.93, j * top / 10, 0.64, 0.49, top / 10 - 0.064, 0x96765E)
        for j in range(24):

            def vault(i, y, off=0):
                a = i * math.pi / 24
                return (math.cos(a) * (gap + off), y, 3.19 + (6.68 + off) * math.sin(a))

            x, y, z = vault(j, -4.93)
            u, v, t = vault(j + 1, -4.93)
            for side in SIDE:
                face = 4.942 * side
                pts = [p.at(*pt) for pt in ((x, face, z), (u, face, t), (u, face, 10.34), (x, face, 10.34))]
                picture(
                    self.stone,
                    pts,
                    ((x * 0.26, z * 0.3), (u * 0.26, t * 0.3), (u * 0.26, 3.1), (x * 0.26, 3.1)),
                )
            p.face(((x, y, z), (u, v, t), (u, -v, t), (x, -y, z)), 0x51423E)
            for band in (-4.98, -2.03, 2.03, 4.98):
                p.bar(vault(j, band, -0.024), vault(j + 1, band, -0.024), 0.236, 0xC9A276)
            p.face(
                (vault(j, -5), vault(j + 1, -5), vault(j + 1, -5, 0.52), vault(j, -5, 0.52))[::-1],
                STONE if j % 2 else CREAM,
            )
        for s in SIDE:
            p.bar((gap * s, -4.93, 3.27), (0, 0, 9.84), 0.17, CREAM)
            p.bar((gap * s, 4.93, 3.27), (0, 0, 9.84), 0.17, CREAM)
        p.box(0, 0, 10.31, width, 9.8, top - 10.31, 0x574F4A)
        p.wall(0, -4.99, 10.31, width, top - 10.31)
        for z in (10.67, 11.32, top - 1.12, top):
            p.box(0, 0, z, width + 0.66, 10.77, 0.32, 0xCEA377)
        for i in (-1, 0, 1):
            x = 3.79 * i
            p.arch(x, -5.07, 12.72, 2.93, top - 14.33, IRON, 0xCEAC86)
            p.panel(self.belfry, x, -5.17, 12.72, 2.43, top - 15.18, 0.372, 0.26, 0, 0.37, 0.99)
            p.bar((x, -5.28, 12.83), (x, -5.28, top - 3.49), 0.11, 0xE3BE90)
            p.figure(x, -5.63, 11.7, 1.12, 0x957457)
        for i in range(-8, 9):
            p.box(i * 0.802, -5.36, top - 0.69, 0.37, 0.56, 1.12, STONE)
            p.box(i * 0.802, -5.58, top - 0.873, 0.51, 0.57, 0.31, CREAM)
        p.volume(0, 0, top + 0.27, width + 0.23, 10.44, 8.9 if powder else 7.82, SLATE, width * 0.57)
        for s in SIDE:
            for t in SIDE:
                x, y = s * (half - 0.47), t * 4.71
                p.post(x, y, top - 2.55, 0.681, 4.36, 0x91745E)
                p.spire(x, y, top + 1.81, 1.03, 4.8)
            p.spire(s * width * 0.27, 0, top + (9 if powder else 7.9), 0.37, 1.52)

    def lunette(self, p):
        # A curved reveal and voussoirs cast a rim around the mosaic.
        for i in range(28):
            ends = (math.pi * i / 28, math.pi * (i + 1) / 28)
            cols = [(math.cos(a), math.sin(a)) for a in ends]
            pts = []
            uvs = []
            for col, upper in ((0, 0), (1, 0), (1, 1), (0, 1)):
                x, y = cols[col]
                pts.append(p.at(x * 4.73, -6.787, 11.92 + y * 4.73 * upper))
                uvs.append((0.125 + 0.121 * x, 0.403 + 0.194 * y * upper))
            picture(self.signs, pts, uvs)
            for r, t, front, c in (
                (4.68, 4.89, -6.91, 0xAE8C6E),
                (4.87, 5.31, -7.04, CREAM),
                (5.29, 5.44, -7.17, 0x96744C),
            ):
                a, b = [(x * r, front, 11.92 + y * r) for x, y in cols]
                u, v = [(x * t, front, 11.92 + y * t) for x, y in cols]
                p.face((u, v, b, a), c)
                p.face((a, b, (b[0], front + 0.41, b[2]), (a[0], front + 0.41, a[2])), 0x926741)
                if t > 5.4:
                    p.face(((u[0], -3.54, u[2]), (v[0], -3.54, v[2]), v, u), STONE)
            a = (i + 0.5) * math.pi / 28
            p.disk(5.08 * math.cos(a), -7.07, 11.92 + 5.08 * math.sin(a), 0.109, GOLD, 6)
        # Gilded triple tower crest at the apex, between flanking figures.
        p.disk(0, -7.22, 17.04, 0.74, SLATE)
        p.ring(0, -7.24, 17.04, 0.775, 0.105, GOLD)
        p.box(0, -7.28, 16.74, 0.97, 0.121, 0.34, GOLD)
        for j in (-1, 0, 1):
            p.box(j * 0.31, -7.25, 17, 0.213, 0.17, 0.51 - 0.17 * abs(j), GOLD)
        for s in SIDE:
            p.post(5.46 * s, -5.63, 11.92, 0.73, 0.42, STONE)
            p.figure(5.46 * s, -5.63, 12.32, 1.15, BRONZE)

    def republic(self):
        self.gate(117, 20.2, 15.96, True)
        for side in SIDE:
            for i in range(5):
                p = Plot(self, 56 + i * 12.94, side * (14 if i < 3 else 18.81))
                if side < 0 and i > 1:
                    continue
                self.row_house(p, (i + 1) % 4, 13.05, 14 + (i % 3) * 2, False, True)
            for i in range(2):
                self.row_house(Plot(self, 130 + 13 * i, side * 9.84), i + 1, 13.05, 12 + i, True, True)
        for i in range(5):
            self.row_house(Plot(self, 65 + i * 13.14, -28.16), i % 4, 13.39, 13.42 + (i % 3) * 2.5, True)
            self.row_house(Plot(self, 3668 + i * 14.62, 47.38), i % 4, 15.12, 14.71 + i, False)
        # Obecní dům. A curved glazed salon with a projecting balcony
        # beneath the lunette, a copper lantern and two flagpoles.
        p = Plot(self, 116, -18.3, 0, FACING - 0.31)
        for side in SIDE:
            x = side * 10.06
            p.box(x, 3, -1, 7.82, 9.42, 16.38, CREAM)
            p.panel(self.arcades, x, -1.78, 0.02, 7.82, 15.61, 0.5, 0.25)
            p.roof(x, 3, 15.34, 7.8, 9.92, 3.27, COPPER)
            p.box(x, -1.93, 4.93, 8.1, 0.91, 0.34, STONE)
            p.bar((side * 5.03, -5.53, 5.1), (side * 6.33, -9.2, 11.45), 0.119, GOLD)
            p.label(side * 5.98, -8.59, 6.5, 1.59, 4.38, 6 if side < 0 else 7)
        p.box(0, 4, -0.5, 13, 9.1, 16, CREAM)
        p.post(0, 0, -0.44, 6.31, 16.02, 0xEDCA8C, n=24)
        for z, r, c in (
            (4.36, 7.33, 0x355E57),
            (5, 6.91, CREAM),
            (10.38, 6.66, CREAM),
            (14.93, 6.56, GOLD),
            (15.51, 6.75, CREAM),
        ):
            p.post(0, 0, z, r, 0.39, c, n=24)
        for i in range(-5, 6):
            a = i * math.pi / 12
            for z, h in ((0.14, 4.11), (5.63, 4.51)):
                p.box(6.32 * math.sin(a), -6.32 * math.cos(a), z, 1.36, 0.36, h, GLASS, a)
                p.box(6.55 * math.sin(a), -6.55 * math.cos(a), z + h * 0.72, 1.45, 0.23, 0.119, GOLD, a)
            p.box(6.92 * math.sin(a), -6.92 * math.cos(a), 5.31, 0.16, 0.16, 1.03, 0x295451)
        p.post(0, 0, 6.31, 7.03, 0.14, COPPER, n=24)
        p.box(0, -5.69, 10.76, 11.15, 2.09, 1.22, CREAM)
        self.lunette(p)
        p.label(0, -6.813, 10.77, 8.91, 1.13, 5)
        p.dome(0, 0, 15.78, 5.39)
        for i in range(4):
            self.cafe(Plot(self, 88 + 4.3 * i, -10.89 - 0.44 * i), 0x9E4228)
            Plot(self, 87 + 4.3 * i, -7.52).visitors(0, 0, i, 0.82)

    def square_towers(self):
        p = Plot(self, 3715, 26, 0, FACING - 0.13)
        p.box(0, 16, -1, 21, 34, 21, CREAM)
        p.roof(0, 16, 19.97, 21, 34, 8.5)
        for sign in SIDE:
            x = sign * 8.19
            h = 29 if sign > 0 else 27.8
            p.box(x, 0, -1, 6.81, 7.05, h + 1, 0xDBC99F)
            p.panel(self.belfry, x, -3.58, 13.03, 6.8, h - 13)
            p.panel(self.belfry, x + sign * 3.47, 0, 13, 7.05, h - 13, 0, 1, math.pi / 2)
            for z in (18.04, h - 0.26, h):
                p.box(x, 0, z, 7.38, 7.71, 0.31, CREAM)
            # The smaller turrets stand in two ranks around each spire.
            p.spire(x, 0, h + 0.23, 4.36, 15.3)
            p.cross(x, 0, h + 15.72, 0.83)
            for tier in range(2):
                for u in SIDE:
                    for v in SIDE:
                        a, b = x + u * (2.94 - tier * 1.48), v * (2.94 - tier * 1.48)
                        z = h + 6 * tier
                        p.post(a, b, z - 1, 0.87, 2.61, 0x695F57, 0.79, 6)
                        p.spire(a, b, z + 1.61, 1.19 - tier * 0.32, 5.53 - tier * 0.41)
        p.face(((-6, -2, 19.9), (6, -2, 19.9), (0, -2, 32.59)), 0xFFF1D2)
        p.face(((-4.79, -2.07, 20.1), (4.79, -2.07, 20.1), (0, -2.07, 30.57)), SLATE)
        for j in range(32):
            a = j * math.pi / 16
            r = 2.83 if j % 2 else 2.23
            p.bar((0, -2.23, 24.13), (r * math.cos(a), -2.23, 24.13 + r * math.sin(a)), 0.14, GOLD)
        p.disk(0, -2.26, 24.13, 1.31, 0xF8C962)
        p.figure(0, -2.52, 23.16, 1.1, CREAM)
        p.cross(0, -2.09, 32.54, 0.82)
        for i in range(4):
            self.row_house(
                Plot(self, 3696 + i * 0.61, 12.75 + i * 10.82, 0, FACING - 0.05),
                i,
                10.98,
                11.4 + 1.51 * (i % 2),
                True,
                True,
            )
        for sign in SIDE:
            p.panel(self.tracery, 10.55 * sign, 16, 0, 33.96, 20.1, 0, 1, math.pi / 2)
        # Czech reformer Jan Hus and the bronze congregations on the long plinth.
        p = Plot(self, 3665, -11.69, 0, FACING + 0.47)
        p.contact(0, 0, 10, 5.1)
        for z, w, d, h, c in (
            (-0.29, 13.6, 6.7, 0.64, STONE),
            (0.35, 12.84, 6.13, 0.39, CREAM),
            (0.74, 10.76, 5.28, 1.02, STONE),
            (1.76, 8.34, 4.16, 0.34, BRONZE),
            (2.1, 3.66, 2.58, 1.14, BRONZE),
        ):
            p.box(0, 0, z, w, d, h, c)
        p.figure(0, 0, 3.24, 2.28, 0x34594E)
        for side in SIDE:
            for j in range(4):
                p.figure((1.03 + j * 0.93) * side, -1.68 + 0.21 * j, 2.08, 1.14 - 0.08 * j, 0x3A6056)
        p.label(0, -2.69, 0.81, 5.01, 0.81, 14)
        p = Plot(self, 3654, 10.98, 0, FACING)
        p.contact(0, 0, 4.2, 3.96)
        for z, w, h, c in (
            (0, 5.12, 0.38, STONE),
            (0.38, 4.4, 0.31, CREAM),
            (0.69, 2.81, 1.53, STONE),
            (2.22, 3.15, 0.31, CREAM),
            (2.53, 1.6, 0.93, STONE),
        ):
            p.box(0, 0, z, w, w, h, c)
        p.post(0, 0, 3.46, 0.57, 8.89, 0xDBB888, 0.44, 12)
        p.post(0, 0, 12.35, 0.49, 0.51, CREAM, 0.93)
        p.figure(0, 0, 12.86, 1.12, GOLD)
        p.ring(0, 0.11, 14.69, 0.63, 0.074, GOLD)
        for side in SIDE:
            for i in range(5):
                self.cafe(
                    Plot(self, 3647 + i * 5, side * (21.98 + (i % 2) * 1.14)), (0x863A27, 0x26564A)[i % 2]
                )
            for i in range(16):
                p = Plot(self, 3643 + i * 2.73, side * (6.27 + (i * 3.63) % 12.29))
                p.visitors(0, 0, i, 0.67 + math.sin(i) * 0.49)

    def astronomical_clock(self):
        p = Plot(self, 6143, 10.58, 0, FACING)
        # The separate clock frame projects from the south face. The two openings
        # share their centres with the animated revolving stages in VltavaVisitors.
        p.box(0, 7.96, -0.47, 10.4, 10.57, 25.31, 0xB08868)
        p.wall(0, 2.61, -0.23, 10.42, 25.09)
        for s in SIDE:
            p.panel(self.hall, s * 5.26, 7.96, -0.24, 10.58, 18.48, 0, 1, math.pi / 2)
            for j in range(16):
                p.box(s * 4.92, 2.62, j * 1.31, 0.61 + 0.21 * (j % 2), 0.64, 1.28, 0xC39770)
            p.arch(s * 2.48, 2.47, 14.41, 2.31, 4.27, GLASS)
            p.post(s * 4.86, 3.0, 23.33, 0.71, 3.87, 0xD8B78A)
            p.spire(s * 4.86, 3.0, 27.2, 1.21, 4.66)
        p.box(0, 7.96, 22.16, 11.49, 11.68, 0.59, STONE)
        p.box(0, 7.96, 24.96, 11.49, 11.68, 0.35, CREAM)
        p.volume(0, 7.96, 25.31, 11.43, 11.6, 9.6, 0x44655B, 2.1)
        p.cross(0, 7.96, 34.91, 1.08)
        for j in range(-4, 5):
            p.arch(j * 1.15, 2.53, 22.75, 1.09, 2.16, IRON, STONE)
        p.label(0, 2.49, 18.83, 3.21, 3.21, 13)
        p.box(0, 1.26, -0.43, 7.79, 2.65, 10.36, STONE)
        p.wall(0, -0.12, -0.22, 7.8, 10.14)
        p.box(0, 2.33, 9.93, 7.79, 0.59, 2.19, IRON)
        p.box(0, 1.26, 12.12, 7.79, 2.65, 0.83, CREAM)
        p.roof(0, 1.21, 12.96, 8.42, 3.46, 1.48, COPPER)
        p.box(0, 0.63, 9.92, 1.17, 1.51, 2.24, 0xD7AD7F)
        p.figure(0, -0.29, 10.11, 0.93, GOLD)
        for s in SIDE:
            p.box(s * 3.08, 1.06, 9.93, 1.65, 2.38, 2.19, STONE)
            p.box(s * 1.42, -0.16, 9.76, 1.89, 0.61, 0.2, CREAM)
            for x in (0.58, 2.26):
                p.post(x * s, -0.19, 9.98, 0.097, 2.19, GOLD)
            p.box(3.45 * s, -0.169, 0, 0.59, 0.76, 11.77, 0xC6A078)
            for z in (1.65, 6.48, 9.99):
                p.post(s * 2.91, -0.43, z, 0.43, 0.36, CREAM, 0.59)
                p.figure(s * 2.91, -0.56, z + 0.36, 0.89, 0x9E392F if (s == -1) == (z == 1.65) else CREAM)
                p.spire(s * 2.91, -0.36, z + 2.14, 0.52, 0.89)
        for s in SIDE:
            p.wall(s * 3.96, 1.26, -0.13, 2.64, 9.69, math.pi / 2)
            for j in range(12):
                p.box(3.94 * s, 0.14, j * 0.793, 0.22, 0.39, 0.51, 0xD3B48C)
            p.box(s * 3.95, 1.26, 5.01, 0.29, 2.71, 0.29, CREAM)
        for z in (0.39, 5.01, 9.72, 12.2):
            p.box(0, -0.304, z, 8.02, 0.63, 0.202, CREAM)
        for i, z, w in ((0, 7.49, 4.36), (1, 2.76, 3.91)):
            p.label(0, -0.257, z - w / 2, w, w, i)
            p.ring(0, -0.293, z, w * 0.546, w * 0.061, 0x8A573C, 40)
            p.ring(0, -0.317, z, w * 0.493, 0.072, GOLD, 40)
        p.label(0, -0.667, 0.68, 2.82, 0.51, 12)
        for i in range(4):
            q = Plot(self, 6132 + i * 11.64, 21 + i * 0.24)
            q.box(0, 5, -0.6, 11.72, 10, 13.92, CREAM)
            q.panel(self.hall, 0, -0.069, 0, 11.72, 13.36)
            for side in SIDE:
                q.panel(self.tracery, side * 5.92, 5, -0.19, 10, 13.46, 0, 1, math.pi / 2)
            q.roof(0, 5, 13.32, 11.75, 10, 4.5)
        for j in range(18):
            q = Plot(self, 6125 + j % 5 * 2.13 + 0.48 * math.cos(j), 5.77 + 2.25 * (j // 5) + 0.6 * math.sin(j))
            q.visitors(0, 0, j, -1.41 + 0.45 * math.sin(3 * j))
        self.cafe(Plot(self, 6139, -9.12), 0xAF4132)
        self.cafe(Plot(self, 6144, -9.12), 0x326250)

    def nepomuk(self, d, v):
        # The five gilded stars are on a wire hoop behind the head. The palm
        # and crucifix cross in front of the cape so they read in silhouette.
        p = Plot(self, d, v, 2.21, -2.69)
        patina = 0x77A791
        shadow = 0x335752
        gilt = 0xFFCC62
        p.box(0, 0, 0, 1.6, 1.38, 0.12, BRONZE)
        p.post(0, 0, 0.12, 0.73, 0.14, shadow, 0.61, 10)
        # Folded cassock, surplice, embroidered hem and cape.
        for lo, hi, base, top, c, offset in (
            (0.21, 1.14, 0.623, 0.446, 0x549187, 0.0),
            (0.94, 1.11, 0.61, 0.597, 0x9CB395, 0.19),
            (1.11, 2.21, 0.595, 0.518, patina, 0.23),
            (2.18, 2.26, 0.718, 0.715, shadow, 0.42),
            (2.26, 2.86, 0.726, 0.462, 0x79AD9B, 0.46),
            (2.86, 3, 0.462, 0.192, 0x85B299, 0.56),
        ):

            def fold(i, r, z, offset=offset, lo=lo):
                a = i * math.pi / 12 + offset + (z - lo) * 0.14
                radius = r * (0.88 if i % 2 else 1)
                return (0.066 * math.sin(z * 1.28) + radius * math.cos(a), radius * math.sin(a) * 0.89, z)

            for i in range(24):
                p.face(
                    [
                        fold(j, r, z)
                        for r, z, j in ((base, lo, i), (base, lo, i + 1), (top, hi, i + 1), (top, hi, i))
                    ],
                    c if i % 2 else (0x598579 if lo > 0.5 else shadow),
                )
        # Sleeves turn inwards to the two hands.
        for start, elbow, hand in (
            ((-0.445, -0.119, 2.57), (-0.592, -0.19, 1.98), (-0.63, -0.572, 1.69)),
            ((0.438, -0.161, 2.66), (0.624, -0.324, 2.19), (0.084, -0.694, 2.25)),
        ):
            p.bar(start, elbow, 0.269, 0x598D7D)
            p.bar(elbow, hand, 0.178, 0x77A595)
            p.post(hand[0], hand[1], hand[2] - 0.092, 0.155, 0.181, 0x90B39D, 0.115, 8)
        # Turned face and biretta.
        p.post(-0.06, -0.079, 2.91, 0.148, 0.26, shadow, 0.206)
        p.post(-0.105, -0.147, 3.054, 0.125, 0.337, 0x93B7A3, 0.24, 9)
        p.post(-0.169, -0.295, 2.987, 0.049, 0.164, shadow, 0.132, 7)
        p.bar((-0.151, -0.317, 3.269), (-0.185, -0.382, 3.19), 0.066, patina)
        for i in SIDE:
            p.bar((-0.144 + i * 0.041, -0.342, 3.275), (-0.14 + i * 0.134, -0.305, 3.294), 0.048, shadow)
        p.post(-0.111, -0.127, 3.366, 0.254, 0.179, patina, 0.297, 7)
        for a in range(3):
            u = a * math.tau / 3
            p.face(
                (
                    (-0.11, -0.12, 3.55),
                    (-0.11 + 0.29 * math.sin(u), -0.12 + 0.29 * math.cos(u), 3.539),
                    (-0.11, -0.12, 3.664),
                ),
                shadow,
            )
        p.bar((-0.63, -0.662, 1.61), (0.559, -0.672, 2.74), 0.093, shadow)
        p.bar((0.036, -0.688, 2.66), (0.61, -0.686, 2.056), 0.084, shadow)
        p.bar((-0.46, -0.682, 1.42), (-0.83, -0.695, 2.91), 0.049, gilt)
        for j in range(8):
            x = -0.628 - j * 0.027
            z = 2.088 + j * 0.105
            for s in SIDE:
                p.face(
                    ((x, -0.702, z), (x + s * (0.23 - 0.016 * j), -0.702, z + 0.297), (x, -0.702, z + 0.159))[
                        ::s
                    ],
                    gilt if j % 3 else GOLD,
                )
        p.ring(-0.058, -0.051, 3.47, 0.867, 0.049, gilt, 40)
        for j in range(5):
            a = (j - 2) * 1.09
            x = -0.058 + 0.849 * math.sin(a)
            h = 3.47 + 0.849 * math.cos(a)
            for i in range(12):

                def ray(k, x=x, h=h):
                    t = k * math.pi / 6
                    r = 0.088 if k % 2 else 0.201
                    return (x + r * math.sin(t), -0.086, h + r * math.cos(t))

                p.face(((x, -0.136, h), ray(i + 1), ray(i)), 0xFFDB76 if i % 2 else GOLD)
        # Raised reliefs on the roadward face of the plinth.
        p = Plot(self, d, v, 0, math.pi)
        for j, x in enumerate((-0.727, 0, 0.727)):
            p.box(x, -0.973, 0.37, 0.704, 0.134, 1.439, 0x6B5144)
            p.panel(self.saints, x, -1.047, 0.467, 0.591, 1.16, j * 0.25, 0.25)
        p.disk(0, -1.09, 1.537, 0.234, shadow)
        p.ring(0, -1.104, 1.537, 0.208, 0.034, patina, 12)

    def charles_bridge(self):
        self.gate(10557, 21.36, 15.74)
        # Sixteen open arches. Both statues and the capstones use the actual deck level.
        for i in range(16):
            d = 10575 + i * 33
            p = Plot(self, d, 0, 0, 0)
            z = WATER - self.k.road.pos(d)[2]
            slope = self.k.road.pos(d + 33)[2] - self.k.road.pos(d)[2]
            p.box(0, 0, z - 0.66, 3.65, 13.78, -z + 0.39, STONE)
            for s in SIDE:
                v = s * 6.23
                for j in range(16):

                    def arch(k, v, z=z):
                        a = k * math.pi / 16
                        return (16.5 - 14.72 * math.cos(a), v, z + 0.22 + 8.46 * math.sin(a))

                    x, y, h = arch(j, v)
                    u, _, t = arch(j + 1, v)
                    if s > 0:
                        p.face([arch(k, b) for k, b in ((j, v), (j + 1, v), (j + 1, -v), (j, -v))], 0x745741)
                    picture(
                        self.stone,
                        [p.at(*pt) for pt in ((x, y, h), (u, y, t), (u, y, -0.26), (x, y, -0.26))],
                        [(x / 3, h / 3), (u / 3, t / 3), (u / 3, 0), (x / 3, 0)],
                    )
                for b in (-0.19, 0.19):
                    p.wall(16.5, v + b, -0.39, 33.04, 1.38 + slope * 0.5)
                for j in range(6):
                    p.box(2.75 + j * 5.5, v, 0.92 + slope * j / 6, 5.47, 0.59, 0.19, 0xBD9F7B)
                if not i:
                    continue
                p.contact(0, v, 2.92, 2.46)
                p.box(0, v, -0.24, 2.28, 1.83, 1.11, STONE)
                p.wall(0, v - 0.937 * s, 0.32, 2.21, 1.61)
                p.box(0, v, 0.87, 2.19, 1.79, 1.03, 0x86694D)
                p.box(0, v, 1.9, 2.56, 1.98, 0.31, 0xCEAB7F)
                if i == 8 and s == -1:
                    self.nepomuk(d, v)
                else:
                    # Small reliefs on the stonework and freestanding figures
                    # keep the groups solid even as the camera passes their sides.
                    q = Plot(self, d, v, 2.21, (-0.67 if s > 0 else -2.48) + 0.14 * math.sin(i))
                    n = (i + s) % 4
                    q.panel(self.saints, 0, -0.95, -1.98, 0.98, 1.36, n * 0.25, 0.25)
                    shade = (0x695545, 0x947B58, 0x80674F, 0x55483E)[n]
                    h = 1.52 + 0.14 * (n % 3)
                    q.post(0, 0, 0, 0.84, 0.42, 0x987C55, 0.76)
                    q.figure(0, 0, 0.42, h, shade)
                    for k in range(7):
                        a = k * math.pi / 6
                        q.bar(
                            (0.49 * math.cos(a), -0.51 * math.sin(a), 0.54),
                            (0.27 * math.cos(a + 0.44), -0.29 * math.sin(a + 0.44), 0.42 + h * 1.12),
                            0.105,
                            0xAF936A,
                        )
                    q.post(0, -0.04, h * 1.87 + 0.39, 0.26, 0.18, 0x6D563E, 0.319)
                    # Distinct silhouettes of a hood, a mitre, or long curls.
                    if n == 2:
                        q.post(0, -0.04, h * 1.87 + 0.546, 0.297, 0.438, 0xAD9267, 0.064, 6)
                    elif n == 0:
                        q.ring(-0.061, 0.099, h * 1.87 + 0.32, 0.497, 0.045, GOLD, 16)
                    else:
                        for sign in SIDE:
                            q.post(0.239 * sign, 0, h * 1.61 + 0.351, 0.081, 0.499, 0x866B52, 0.122, 5)
                    q.post(-0.064, -0.233, h * 1.57 + 0.288, 0.068, 0.29, shade, 0.153, 6)
                    q.bar((-0.03, -0.256, h * 1.87 + 0.186), (-0.05, -0.341, h * 1.87 + 0.063), 0.077, 0xAA8D66)
                    if n == 1:
                        q.cross(0.49, -0.31, 1.79, 1.26)
                    elif n == 2:
                        q.bar((-0.65, -0.34, 0.42), (-0.69, -0.42, h * 2.1 + 0.65), 0.089, shade)
                        q.ring(-0.67, -0.46, h * 2.1 + 0.76, 0.24, 0.067, GOLD, 10)
                    else:
                        q.figure(0.57, -0.32, 0.02, 0.79, 0x776149)
                        q.figure(-0.57, -0.31, 0.02, 0.77, 0x846F55)
                if i % 2:
                    p.visitors(3.1, v - 1.04 * s, i + s, -0.91 * s)
            # Timber ice guards point upstream, away from the downstream boats.
            for a in (-1.4, -0.69, 0, 0.69, 1.4):
                p.bar((a, 6.31, z + 4.8), (a * 0.44, 22, z - 0.24), 0.37, BROWN)
            for a in (0, 1, 2):
                p.bar(
                    (-1.6, 8 + 3 * a, z + 4.33 - 0.97 * a), (1.6, 8 + 3 * a, z + 4.33 - 0.97 * a), 0.31, BROWN
                )
        for i in range(37):
            s = 1 if i % 2 else -1
            p = Plot(self, 10585 + 14 * i + (4.65 if i == 35 else 0), 5.71 * s)
            p.lamp(0, 0)
            if i % 2 and abs(10585 + 14 * i - 10840) > 18:
                p.visitors(3.15, -0.61, i, -0.89)
        for i in range(9):
            Plot(self, 10473 + i * 8, 5.31 * (-1 if i % 2 else 1)).lamp(0, 0)
        for d in (10655, 10783, 10862, 10984):
            p = Plot(self, d, 5.47, 0, -1.16)
            for s in SIDE:
                p.bar((s * 0.56, 0, 0.06), (0, 0, 2.16), 0.066, BROWN)
            p.box(0, 0, 0.78, 1.06, 0.14, 1.24, BROWN)
            p.label(0, -0.083, 0.84, 0.94, 1.09, 16)
            p.visitors(-1.92, 1.54, 0, 0.34)
        for i in range(5):
            for s in SIDE:
                self.row_house(
                    Plot(self, 10480 + 13.58 * i, 18.12 * s), (i + 1) % 4, 13.77, 11.64 + i * 0.74, True, True
                )
        self.lesser_town()
        self.banks()

    def lesser_town(self):
        # The Romanesque Judith Tower is short and broad. The later Gothic
        # gate on the opposite side has a tall roof with corner spires.
        p = Plot(self, 11129, 0, 0, FACING)
        for s in SIDE:
            x = s * 10.19
            h = 24 if s > 0 else 12
            p.box(x, 0, -1.22, 10.28, 10.53, h + 1.22, CREAM)
            p.wall(x, -5.31, -0.44, 10.27, h + 0.42)
            for side in SIDE:
                p.wall(x + 5.21 * side, 0, -0.47, 10.47, h + 0.47, math.pi / 2)
            p.box(x, 0, h, 10.79, 11.1, 0.56, CREAM)
            p.volume(x, 0, h + 0.56, 11.07, 11.1, 9.54 if s > 0 else 4.72, SLATE if s > 0 else TILE, 4.84)
            for j in (-1, 0, 1):
                p.arch(x + 2.74 * j, -5.37, h - 6.74, 1.65, 4.35, GLASS)
            if s > 0:
                for t in SIDE:
                    p.post(x + 4.6 * t, -4.98, h - 1, 0.76, 3.15, STONE)
                    p.spire(x + 4.6 * t, -4.98, h + 2.15, 0.97, 4.11)
        p.box(0, 0, 8.3, 10.27, 4.49, 3.62, STONE)
        p.wall(0, -2.29, 8.34, 10.34, 3.62)
        for s in SIDE:
            p.face(((5.14 * s, -2.22, 4.38), (5.14 * s, -2.22, 8.36), (0, -2.22, 8.36))[::s], STONE)
            p.bar((5.11 * s, -2.37, 4.29), (0, -2.37, 8.24), 0.45, CREAM)
        for j in range(-3, 4):
            p.box(j * 1.54, 0, 11.92, 0.83, 4.49, 1.04, STONE)
        for j in (-1, 1):
            p.bar((j * 5.11, 2.21, 4.29), (0, 2.21, 8.24), 0.34, STONE)
            p.face(
                ((5.14 * j, -2.22, 4.38), (0, -2.22, 8.36), (0, 2.22, 8.36), (5.14 * j, 2.22, 4.38))[::j],
                0x79614E,
            )
        for d in (11153, 11167, 11181, 11195, 11209, 11223, 11237):
            for s in SIDE:
                self.row_house(Plot(self, d, 10.71 * s), (d // 14 + s) % 4, 14.36, 13.69, True)
        self.nicholas(11203, -31)

    def nicholas(self, d, v):
        p = Plot(self, d, v, 0, FACING)
        p.box(0, 0, -1, 20, 23, 18, CREAM)
        p.box(0, 0, 17, 18, 19, 5.66, STONE)
        p.panel(self.hall, 0, -11.56, 0, 20, 16.96)
        for sign in SIDE:
            p.panel(self.tracery, 10.08 * sign, 0, 0, 23, 16.96, 0, 1, math.pi / 2)
            p.box(8.36 * sign, -11.76, 0.15, 1.61, 2.17, 17.06, CREAM)
            p.spire(8.36 * sign, -11.76, 17.21, 1.14, 3.27)
        p.box(0, -11.76, 16.91, 21.12, 1.91, 0.79, STONE)
        p.face(((-10.56, -12.09, 17.7), (10.56, -12.09, 17.7), (0, -12.09, 22.19)), CREAM)
        p.ring(0, -12.21, 19.46, 1.11, 0.29, STONE)
        p.cross(0, -12.16, 22.18, 1.41)
        p.post(0, 0, 17, 7.41, 7.31, CREAM, n=16)
        for i in range(16):
            a = i * math.pi / 8
            p.box(7.29 * math.sin(a), -7.29 * math.cos(a), 17.84, 1.41, 0.49, 5.04, GLASS, a)
        p.dome(0, 0, 24.31, 7.49)
        p.box(10.13, -5.94, -0.68, 6, 6, 25.68, CREAM)
        p.panel(self.belfry, 10.13, -9.06, 0.1, 6, 19.6)
        p.panel(self.belfry, 13.16, -5.94, 0.1, 6, 22, 0, 1, math.pi / 2)
        p.label(10.13, -9.17, 20, 3.66, 3.66, 13)
        p.dome(10.13, -5.94, 25, 3.61)

    def banks(self):
        for d, near in ((10539, -1), (11148, 1)):
            for i in range(-28, 29):
                if not i:
                    continue
                p = Plot(self, d, i * 17.61, 0, FACING if near > 0 else -FACING)
                p.box(0, 0, -15, 17.71, 11, 15, STONE)
                p.panel(
                    self.arcades, 0, 11.61, 0, 17.56, 11 + (i * i * 3 + near * i) % 11, (i % 4) * 0.25, 0.25
                )
                p.wall(0, -5.58, -15, 17.71, 15)
                h = 8 + (i * i * 3 + near * i) % 11
                p.box(0, 6.03, -1, 17.56, 11, h + 1, CREAM)
                p.panel(self.arcades, 0, 0.39, 0, 17.56, h, (i % 4) * 0.25, 0.25)
                p.panel(self.houses, 8.84, 6.03, 0, 11.04, h, (i % 4) * 0.25, 0.25, math.pi / 2)
                p.panel(self.houses, -8.84, 6.03, 0, 11.04, h, (i % 4) * 0.25, 0.25, math.pi / 2)
                p.roof(0, 6.03, h, 17.65, 11, 4.61, (TILE, 0xB44923, 0xD46B3B)[i % 3])
                if near > 0 and i < -2:
                    p.box(0, 25, -3, 17.45, 20, h + 16, STONE)
                    p.panel(self.houses, 0, 14.96, h, 17.45, 13, (i % 4) * 0.25, 0.25)
                    p.roof(0, 25, h + 13, 17.66, 20, 5.71)
        p = Plot(self, 10827, 183, WATER - self.k.road.pos(10827)[2], -0.23)
        p.box(0, 0, -0.28, 327, 3, 0.74, STONE)
        for i in range(162):
            p.box(
                i * 2 - 161, -2, 0.03, 2.43, 2.36 + 1.04 * math.sin(i * 3), 0.19 + 0.089 * math.sin(i), 0xC6E2D7
            )
        # A narrow arm of the river and the mill on Kampa, upstream of the deck.
        p = Plot(self, 11095, 39, WATER - self.k.road.pos(11095)[2], FACING)
        p.box(0, 1.65, -1, 17.53, 11.11, 17.45, 0xD7A161)
        p.panel(self.houses, 0, -3.98, 4.62, 17.52, 11.79, 0, 0.25)
        p.wall(0, -4, -0.3, 17.53, 4.89)
        p.panel(self.arcades, 8.83, 1.65, 1, 11.14, 15.48, 0.25, 0.25, math.pi / 2)
        p.label(0, -4.14, 9.81, 6.47, 1.59, 17)
        p.box(0, -4.51, 9.45, 12.64, 1.61, 0.29, BROWN)
        p.box(-6.76, -5, 0, 0.46, 1.21, 9.45, BROWN)
        p.box(6.76, -5, 0, 0.46, 1.21, 9.45, BROWN)
        p.roof(0, 1.65, 16.45, 17.57, 11.11, 5.91)
        p.box(-11.37, -6.12, -1, 3.52, 44.68, 4.41, STONE)
        p.box(10.43, -6.12, -1, 3.52, 44.68, 4.41, STONE)
        for i in range(7):
            q = Plot(self, 11096, 59 + 15 * i, 0, FACING)
            q.box(0, 0, -15, 15.13, 13.51, 6.41, 0x75784B)
            q.wall(0, -6.84, -15, 15.09, 6.27)
            Plot(self, 11096, 59 + 15 * i, -8.59).linden(0, 0, 9.74 + i % 4)

        # The upper embankment stands above a footpath by the water.
        # Behind the mill the channel runs between the quay and the island.
        for bank, d in ((-1, 10548), (1, 11134)):
            for j in range(-22, 22):
                if abs(j + 0.5) < 0.99:
                    continue
                q = Plot(self, d, (j + 0.5) * 18, WATER - self.k.road.pos(d)[2], FACING * bank)
                q.box(0, 2.67, -0.83, 18.08, 5.37, 12.66, STONE)
                q.wall(0, -0.043, 0.2, 18.08, 11.61)
                q.box(0, 0, 11.67, 18.07, 0.68, 0.49, 0xCCB18C)
                q.box(0, -2.22, -0.61, 18.08, 5.12, 2.51, 0xBFA783)
                q.wall(0, -4.83, -0.22, 18.08, 2.12)
                q.box(0, -4.71, 1.86, 18.06, 0.54, 0.19, CREAM)
                q.bar((-9, -0.16, 13.12), (9, -0.16, 13.12), 0.113, IRON)
                for x in range(-8, 9, 4):
                    q.box(x, -0.16, 12.05, 0.16, 0.16, 1.12, IRON)
                if j not in (-12, 6, 15) and j % 3 == 1:
                    q.box(0, -1, 1.88, 1.19, 2.17, 9.92, 0xA68E78)
                    q.post(0, -3.84, 1.88, 0.34, 0.69, IRON, 0.29, 5)
                if j in (-12, 6, 15):
                    for k in range(36):
                        z = 2.02 + k * 0.281
                        q.box(-7.17 + 0.394 * k, -1.58, z - 0.63, 0.411, 2.97, 0.64, 0xD6BEA2)
                    q.bar((-7.3, -2.93, 2.91), (6.85, -2.93, 12.97), 0.095, IRON)
                    for n in range(6):
                        q.box(-7.17 + 2.364 * n, -2.93, 2.02 + 1.686 * n, 0.091, 0.091, 1.06, IRON)
                if j % 2:
                    q.post(1.6, 1.46, 11.78, 0.39, 5.82, 0x685239, 0.213, 6)
                    for z in range(2):
                        q.canopy(1.4 + z, 1.61, 18.04 + z * 2, 3.44, 6.41, 0x747A44 if z else 0x455C33)
                if j % 2 == 0:
                    q.box(-1, -3.74, 1.95, 2.1, 0.56, 0.51, BROWN)
                    q.visitors(3.76, -3.02, j, 0.51, 1.907)
        # Timber landing with a tiny skiff moored on the upstream side.
        mooring = Plot(self, 11086, 58, WATER - self.k.road.pos(11086)[2])
        mooring.box(-6, 0, 0.31, 18.12, 3, 0.37, BROWN)
        for j in range(7):
            for s in SIDE:
                mooring.post(-14.3 + j * 2.81, s * 1.5, -0.48, 0.141, 1.74, 0x967143)
        for s in SIDE:
            mooring.bar((-11.72, 4.32, 0.17), (-9, 4.32 + s * 1.04, 0.42), 0.33, COPPER)
            mooring.bar((-9, 4.32 + s * 1.04, 0.42), (-5, 4.32 + s * 0.72, 0.38), 0.39, COPPER)
        mooring.box(-7.81, 4.32, 0, 5.82, 1.47, 0.22, 0x6D4838)
        mooring.box(-4.99, 4.32, 0.04, 0.31, 1.43, 0.52, COPPER)
        for j in (0, 1):
            mooring.box(-8.89 + j * 2.91, 4.32, 0.34, 0.491, 1.65, 0.09, CREAM)
        # A low stone crossing reconnects the mill to Kampa.
        for s in SIDE:
            p.box(s * 10.92, -10.1, 2.86, 1.18, 27.3, 0.81, 0xAD9073)
            for j in range(6):
                p.post(s * 10.92, -4.8 - 3.62 * j, 3.62, 0.12, 0.79, IRON)
            p.box(s * 10.92, -13.85, 4.41, 0.091, 18.15, 0.089, IRON)
        p.box(-0.38, -22.87, 3.34, 23.4, 3.18, 0.62, 0x9D836C)
        for y in (-21.46, -24.34):
            for i in range(-5, 6):
                p.post(i * 2.08, y, 3.94, 0.062, 1.13, IRON)
            p.box(0, y, 5.04, 21.63, 0.087, 0.101, IRON)
        # Stone coping along the sloping canal corners.
        p.wall(-11.37, -28.51, -0.37, 3.56, 3.82)
        p.wall(10.43, -28.51, -0.37, 3.56, 3.82)
        p.box(-0.33, 12.12, -0.86, 29, 16, 4.2, STONE)
        p.box(-0.33, 11.57, 3.31, 29.21, 15.31, 0.23, 0xA3A263)
        for x in (-11, 11):
            p.post(x, 9.18, 3.49, 0.26, 5.21, BROWN)
            p.canopy(x, 9.18, 9.97, 3.15, 7.35, 0x899A40)
        # Sculpt the opposite river bends. Lower tree groups break the
        # blocks into a staggered skyline instead of a continuous wall.
        for sign in SIDE:
            for j in range(37):
                pos = 433 + 32 * math.cos(j * 0.14) + 11 * math.sin(j * 0.31)
                d = 10552 + j * 16
                p = Plot(self, d, sign * pos, WATER - self.k.road.pos(d)[2])
                h = 3.59 + 1.01 * math.sin(j * 0.79)
                p.box(0, 15, -2, 17.12, 35, h + 2, 0x75744E)
                p.wall(0, -2.56, -0.47, 17.17, h + 0.52)
                for x in (-5, 2):
                    crown = h + 6 + 4.1 * math.sin(x + 1.72 * j)
                    p.canopy(x, 1, crown, 6.61, 10.7, (0x5A702F, 0x7C7943, 0x305941)[(j + x) % 3])
                    p.post(x, 1, h - 0.2, 0.48, max(1, crown - h), BROWN, n=5)
                if j % 7 in (0, 1, 2, 4):
                    self.row_house(
                        Plot(self, d, sign * (pos + 11), h + WATER - self.k.road.pos(d)[2]),
                        j % 4,
                        16.31,
                        11.68 + 4 * math.sin(j * 4),
                        True,
                    )
                if j in (8, 17, 29):
                    p.box(0, 26, h, 6.12, 6.12, 28, CREAM)
                    p.panel(self.belfry, 0, 22.86, h, 6.11, 28)
                    p.spire(0, 26, h + 28, 4.86, 15.1)
                p.canopy(0, 46, h + 1, 32.4, 21 + 16 * math.sin(0.42 + j * 0.62), 0x4A612E)
        self.cathedral(11191, -192, 41, True)

    def nerudova(self):
        self.nicholas(14352, 23.6)
        # A separate track along the edge of Malostranské náměstí.
        for d in range(14164, 14384, 5):
            for offset, up, w in ((6.84, 0.083, 0.137), (8.28, 0.083, 0.137), (7.56, 5.23, 0.047)):
                a, b = (self.k.road.pos(t, -offset, up) for t in (d, d + 5))
                beam(self.art, a, b, w, w, lin(IRON))
            if d % 20 == 4:
                p = Plot(self, d, -10.21)
                p.post(0, 0, -0.34, 0.127, 6.45, IRON, 0.074)
                p.bar((0, 0, 5.23), (0, -3.43, 5.23), 0.073, IRON)
                p.bar((0, 0, 6.02), (0, -3.43, 5.23), 0.055, IRON)
        self.cafe(Plot(self, 14299, 10.55), 0x324837)
        self.cafe(Plot(self, 14305, 10.55), 0xA53D34)
        for i in range(9):
            Plot(self, 14283 + 3 * i, 7.25 + 0.56 * math.sin(i)).visitors(0, 0, i, -1.21)
        p = Plot(self, 16492, 7.11)
        p.box(0, 5, -1.45, 13.28, 10, 12.83, 0xF6C755)
        p.roof(0, 5, 11.38, 13.46, 10.16, 4.34)
        p.panel(self.houses, -6.69, 5, -0.46, 9.98, 11.91, 0.25, 0.25, math.pi / 2)
        for x in (-5.31, -3.18, -1.02, 1.02, 3.18, 5.31):
            for z in (1.14, 4.95, 8.36):
                if z < 2 and abs(x) < 2:
                    continue
                p.box(x, -0.067, z - 0.21, 1.56, 0.22, 2.42, CREAM)
                p.box(x, -0.195, z, 1.18, 0.071, 1.98, GLASS)
                p.box(x, -0.26, z, 0.069, 0.059, 2.05, CREAM)
                p.box(x, -0.26, z + 1.37, 1.22, 0.082, 0.085, CREAM)
                p.box(x, -0.21, z - 0.25, 1.75, 0.37, 0.13, 0xFFE6BF)
                p.box(x, -0.21, z + 2.16, 1.61, 0.34, 0.11, 0xFFEAC3)
        for z, w in ((0.06, 0.36), (4.49, 0.19), (11.09, 0.37), (11.51, 0.17)):
            p.box(0, -0.17, z, 13.32, 0.51, w, CREAM)
        for sign in SIDE:
            x = 3.24 * sign
            p.box(x, 0.13, 11.68, 4.33, 0.73, 1.89, 0xF6C755)
            p.box(x, -0.25, 13.57, 4.84, 0.44, 0.24, CREAM)
            p.face(((x - 2.36, -0.32, 13.81), (x + 2.36, -0.32, 13.81), (x, -0.32, 15.61)), 0xF4C355)
            for s in SIDE:
                p.bar((x + s * 2.48, -0.42, 13.68), (x, -0.42, 15.71), 0.241, CREAM)
                p.bar((x + s * 1.87, -0.312, 13.54), (x + s * 1.87, -0.312, 11.57), 0.27, CREAM)
                p.ring(x + s * 2.52, -0.35, 12.13, 0.53, 0.17, CREAM, 14)
            p.disk(x, -0.41, 12.61, 0.74, CREAM)
            p.disk(x, -0.45, 12.61, 0.56, IRON)
            p.post(x, -0.368, 15.65, 0.09, 0.67, GOLD)
            p.box(6.42 * sign, -0.27, -0.29, 0.18, 0.28, 11.51, 0x785345)
        p.box(0, -0.21, -0.19, 3.51, 0.57, 3.52, STONE)
        p.box(0, -0.53, -0.22, 2.91, 0.13, 3.29, BROWN)
        for sign in SIDE:
            p.box(sign * 1.46, -0.65, -0.34, 0.26, 0.36, 3.44, 0xDBC199)
            p.box(sign * 0.71, -0.627, 0.19, 1.13, 0.084, 2.57, 0x734A33)
            p.box(sign * 0.71, -0.71, 0.61, 0.89, 0.093, 1.12, BROWN)
        p.box(0, -0.44, 3.16, 3.82, 0.71, 0.29, 0xEAC79A)
        p.label(0, -0.54, 3.47, 2.41, 0.97, 2)
        p.label(-1.98, -0.423, 2.66, 1.25, 1.02, 4)
        p.label(-5.27, -0.22, 3.35, 2.43, 0.89, 3)
        p.bar((-3.85, -0.31, 4.05), (-3.85, -1.55, 4.05), 0.071, IRON)
        p.bar((-3.85, -0.31, 4.79), (-3.85, -1.29, 4.05), 0.06, IRON)
        p.post(-3.85, -1.39, 3.12, 0.21, 0.68, 0xFFE7A7, 0.37, 6)
        p.post(-3.85, -1.39, 3.8, 0.41, 0.29, IRON, 0.03, 6)
        self.row_house(Plot(self, 16502, 6.89), 3, 13.39, 13.26, False, True)
        q = Plot(self, 16492, -6.36)
        q.box(0, 0, 2.94, 3.27, 0.29, 1.85, CREAM)
        for sign in SIDE:
            q.disk(sign * 1.41, -0.17, 3.86, 0.84, CREAM)
        q.label(0, -0.23, 3.02, 2.94, 1.69, 10)

    def cathedral(self, d, v, up, far=False):
        p = Plot(self, d, v, up, FACING + (0.01 if far else 0.14))
        if far:
            p.box(0, 10, -61, 161, 79, 61, 0x66723A)
            for j in range(-6, 7):
                x = 15 * j
                z = -15 + 4.17 * math.sin(j * 2.29)
                p.box(x, -44, -41, 15.17, 13.18, 41 + z, 0xAA6E47)
                p.panel(self.houses, x, -50.73, z - 14, 15.39, 14, (j % 4) * 0.25, 0.25)
                p.roof(x, -44, z, 15.94, 14, 5.78, (TILE, 0xE37843, 0xA5492F)[j % 3])
                if j % 3:
                    p.box(x, -65, -43, 15, 9, 17, CREAM)
                    p.panel(self.arcades, x, -69.63, -43, 15, 17, ((j + 1) % 4) * 0.25, 0.25)
                    p.roof(x, -65, -26, 15.35, 10, 3.56)
            for sign in SIDE:
                p.box(79.1 * sign, -25, -14, 12, 17, 27, CREAM)
                p.panel(self.hall, 79.1 * sign, -33.61, -14, 12, 27)
                p.volume(79.1 * sign, -25, 13, 12.5, 17.5, 13, 0x506D64)
                p.box(82 * sign, 15, -21, 14, 80, 31, STONE)
                p.panel(self.hall, 89.11 * sign, 15, -21, 80, 31, 0, 1, math.pi / 2)
                p.volume(82 * sign, 15, 10, 14.61, 82, 6.35, TILE)
            for j in range(-5, 6):
                x = 15 * j
                p.box(x, -26, -15, 15.21, 12, 20, CREAM)
                p.panel(self.hall, x, -32.17, -14, 15, 19)
                p.roof(x, -26, 5, 15.16, 12.2, 4.21)
        # Twin west towers, rose window and bronze doors of St Vitus.
        p.box(0, 26, -1.05, 19.3, 54, 24.42, STONE)
        p.volume(0, 26, 23.38, 20.19, 54.3, 10.62, 0x425458, 1.02)
        p.wall(0, -1.12, -0.41, 16.28, 23.78)
        p.face(((-9.58, -1.09, 23.38), (9.58, -1.09, 23.38), (0, -1.09, 34.36)), 0xBD9671)
        for s in SIDE:
            x = s * 11.49
            h = 31.55
            p.box(x, 0, -1.18, 8.45, 8.74, h + 1.18, STONE)
            for z, ht in ((-0.36, 16.16), (15.83, 15.73)):
                p.panel(self.belfry, x, -4.43, z, 8.56, ht)
                p.panel(self.belfry, x + s * 4.29, 0, z, 8.78, ht, 0, 1, math.pi / 2)
            for z in (8.53, 16.02, 22.56, 31.49):
                p.box(x, 0, z, 9.09, 9.27, 0.42, 0xD6B28B)
            p.spire(x, 0, 31.84, 4.99, 17.43)
            p.cross(x, 0, 49.69, 1.08)
            for side in SIDE:
                u = x + side * 4.05
                p.box(u, -4.6, -0.21, 0.94, 1.44, 31.91, 0xAE886A)
                for j in range(5):
                    p.box(u, -4.75, 3 + j * 6, 1.22, 1.73, 0.48, CREAM)
                p.spire(u, -4.61, 31.81, 0.72, 4.99)
                p.spire(u, 4.61, 31.81, 0.72, 4.99)
                p.bar((x + side * 3.01, -3.38, 31.94), (x, -0.08, 49.25), 0.25, 0x937E68)
            p.bar((s * 9.76, -1.28, 23.31), (0, -1.28, 34.57), 0.46, CREAM)
            for j in range(7):
                y = 7.85 + j * 6.89
                p.panel(self.tracery, s * 9.73, y, 1.31, 6.91, 21.54, 0, 0.5, math.pi / 2)
                p.box(s * 14.84, y + 3.4, -0.61, 1.25, 1.44, 12.71, STONE)
                p.spire(s * 14.84, y + 3.4, 12.09, 0.91, 4.61)
                for z in (6.21, 10.64):
                    p.bar((s * 14.84, y + 3.4, z), (s * 9.69, y + 3.4, z + 6.36), 0.89, 0xDAB787)
        for x in (-11.48, 0, 11.48):
            y = -5.43 if x else -1.17
            w = 5.42 if x else 7.84
            for j, c in enumerate((0xD8BE94, 0x695345, 0xB99870, 0x483325, BRONZE)):
                p.arch(x, y - 0.15 * j, -0.13, w - 0.63 * j, 11.17 - j * 0.86, c, c)
            p.bar((x, y - 0.81, 0), (x, y - 0.81, 5.07), 0.12, 0xBD924B)
        p.disk(0, -1.39, 17.88, 5.16, 0x19374D, 36)
        for r, col in ((5.71, 0xF3CC94), (5.34, 0x6D5342), (5.12, 0xCAA576), (2.17, GOLD), (0.89, CREAM)):
            p.ring(0, -1.55, 17.88, r, 0.21, col, 36)
        for j in range(16):
            a = j * math.pi / 8
            x, z = math.cos(a), math.sin(a)
            p.bar((0.76 * x, -1.64, 17.88 + 0.76 * z), (5.21 * x, -1.64, 17.88 + 5.21 * z), 0.16, 0xD1AB83)
            p.ring(x * 4.29, -1.67, 17.88 + z * 4.29, 0.69, 0.12, CREAM, 9)
            p.disk(x * 4.29, -1.6, 17.88 + z * 4.29, 0.52, 0x9D4A43 if j % 2 else 0x367184, 9)
        for x in range(-4, 5):
            p.arch(1.16 * x, -1.26, 23.69, 1.08, 8.1 - abs(x) * 1.26, SLATE)
        p.cross(0, -1.31, 34.58, 1.06)
        # Two clocks, the open copper gallery and the onion crown of the south tower.
        p.box(17.96, 24, -0.53, 10.63, 11.23, 36.21, 0xA07F65)
        for j in range(3):
            p.panel(self.belfry, 17.96, 18.32, j * 11.81, 10.56, 11.84)
            p.panel(self.belfry, 23.35, 24, j * 11.81, 11.21, 11.84, 0, 1, math.pi / 2)
        for y in (23.91, 29.69):
            w = 4.55 if y > 27 else 3.63
            p.label(17.98, 18.21, y, w, w, 13)
            p.label(23.39, 24, y, w, w, 13, math.pi / 2)
        for z in (22, 35.69, 39.71):
            p.box(17.96, 24, z, 11.23, 11.73, 0.52, CREAM)
        for i in range(5):
            for s in SIDE:
                p.post(13.1 + i * 2.44, 24 + s * 4.99, 36.21, 0.33, 3.51, CREAM)
                if 0 < i < 4:
                    p.post(17.96 + s * 4.84, 19 + i * 2.49, 36.21, 0.33, 3.51, CREAM)
        p.dome(17.96, 24, 40.23, 5.94)

    def hradcany(self):
        self.cathedral(21244, 34, 0)
        for i in range(18):
            d = 21015 + i * 22
            p = Plot(self, d, -24)
            p.box(0, 7, -3, 22.27, 14, 16, CREAM)
            p.panel(self.hall, 0, -0.063, 0.06, 22.23, 12.92)
            p.panel(self.houses, 11.18, 7, -0.36, 14, 13.42, (i % 4) * 0.25, 0.25, math.pi / 2)
            p.roof(0, 7, 13, 22.32, 14, 5.01)
            if 21158 < d < 21316:
                continue
            self.row_house(Plot(self, d, 34), i % 4, 22.44, 10 + i % 3, True)
        # Close the wings of the court around the narrow lane to the finish.
        # The last two bays have open sightlines into the arcades.
        for s in SIDE:
            for j in range(3 if s > 0 else 2):
                p = Plot(self, 21406.6, s * (10.09 + j * 9.43), 0, FACING)
                self.row_house(p, (j + 2) % 4, 9.61, 13.08, True)
                p.box(0, -0.21, 12.83, 9.62, 0.52, 0.38, CREAM)
                p.box(0, -0.14, 13.21, 9.71, 0.48, 0.14, STONE)
            for d in (21290, 21328, 21366, 21398):
                p = Plot(self, d, s * 7.5)
                p.lamp(0, 0)
                p.visitors(-2.6, 1.23, int(d / 2) + s, 0.87 * s)
                q = Plot(self, d + 1.94, s * 15.43)
                q.linden(0, 0, 7.2 + 1.06 * s)
                q.contact(0, -1.97, 2.58, 0.887)
                for x in (-1.01, 1.01):
                    q.box(x, -1.97, 0, 0.38, 0.61, 0.57, STONE)
                q.box(0, -1.97, 0.57, 3.31, 0.74, 0.16, CREAM)
        # Regular guard posts flanking the palace drive and the paired flags.
        for i in range(8):
            p = Plot(self, 21185 + i * 7.12, -8.64)
            p.post(0, 0, 0, 0.276, 0.47, STONE, 0.179, 6)
            p.post(0, 0, 0.46, 0.159, 0.81, BRONZE, 0.13, 6)
            p.post(0, 0, 1.27, 0.164, 0.14, GOLD, 0.048, 6)
            if i < 7:
                p.bar((0, 0, 1.08), (-3.55, 0, 0.78), 0.058, BRONZE)
                p.bar((-3.55, 0, 0.78), (-7.13, 0, 1.08), 0.058, BRONZE)
        for s in SIDE:
            p = Plot(self, 21213, -12, 0, FACING)
            x = 3.62 * s
            p.box(x, 0, 0.07, 1.63, 1.27, 2.72, 0x436A89)
            p.box(x, -0.67, 0.12, 1.13, 0.12, 2.21, IRON)
            p.volume(x, 0, 2.79, 2.03, 1.74, 0.93, SLATE)
            p.post(x + 0.89 * s, 0, 0.13, 0.054, 7.95, IRON)
            p.box(x + 0.89 * s, 0, 0, 0.42, 0.42, 0.92, STONE)
            u = x + 0.89 * s
            p.face(((u, 0, 7.82), (u + 2.11, 0.14, 7.71), (u + 2.13, 0.2, 7.07), (u, 0, 7.18))[::-1], 0xFFFFEF)
            p.face(((u, 0, 7.18), (u + 2.13, 0.2, 7.07), (u + 2.01, 0.16, 6.43), (u, 0, 6.55))[::-1], 0xBD2229)
            p.face(((u, -0.05, 7.82), (u + 1.09, 0.031, 7.11), (u, -0.05, 6.55))[::-1], 0x284777)
        # Obelisk with a skeletal gilded pyramid and a many-armed gas standard.
        p = Plot(self, 21219, 9)
        p.contact(0, 0, 2.68, 2.3)
        p.box(0, 0, -0.21, 2.94, 2.94, 0.89, STONE)
        p.box(0, 0, 0.68, 1.27, 1.27, 11.63, 0xB3A797)
        for s in SIDE:
            for t in SIDE:
                p.bar((0.61 * s, 0.61 * t, 12.31), (0, 0, 13.96), 0.053, GOLD)
        p = Plot(self, 21203, 14.83)
        p.post(0, 0, -0.22, 0.62, 3.69, BRONZE, 0.26)
        for i in range(8):
            a = i * math.pi / 4
            x, y = 1.43 * math.cos(a), 1.43 * math.sin(a)
            p.bar((0, 0, 2.38), (x, y, 3.44), 0.113, BRONZE)
            p.post(x, y, 3.44, 0.19, 0.78, 0xFFECAD, 0.33, 6)
            p.post(x, y, 4.22, 0.41, 0.34, BRONZE, 0.02, 6)
        for i in range(19):
            q = Plot(self, 21200 + i * 3.41, 6.54 + (i * 6.29) % 17)
            q.visitors(0, 0, i, -0.97 + 0.41 * math.cos(i))
        # Terrace, flower beds and shallow gallery on the way into the court.
        for j in range(5):
            q = Plot(self, 21189 + 9 * j, 54.9)
            self.row_house(q, (j + 1) % 4, 9.68, 12.89 + math.cos(j), True)
        for j in range(8):
            q = Plot(self, 21185 + 8 * j, 27.49)
            q.box(0, 0, -0.32, 7.98, 0.93, 1.11, STONE)
            q.box(0, 0, 0.79, 7.98, 1.14, 0.17, CREAM)
            q.box(-3.89, 0, 0.92, 0.95, 1.13, 0.42, CREAM)
            q.visitors(0.71, -1.6, j, -0.84)
        for s in SIDE:
            for j in range(2):
                q = Plot(self, 21192 + 11.11 * j, 15.27 * s)
                q.contact(0, 0, 2.9, 1.22)
                q.box(0, 0, 0.076, 4.37, 1.41, 0.58, 0x785643)
                for n in range(8):
                    q.canopy(-1.85 + n * 0.52, 0.28 * math.sin(n * 3), 0.824, 0.43, 0.86, 0x537B34)
                    q.canopy(
                        -1.79 + n * 0.52,
                        0.26 * math.sin(n * 2),
                        1.16,
                        0.27,
                        0.43,
                        (0xE36F53, 0xEFECD9, 0xD083B3)[n % 3],
                    )
        for i in range(11):
            q = Plot(self, 21140 + 20 * i, 103 + 7 * math.sin(i))
            self.row_house(q, i % 4, 20.94, 12.6 + i % 3, True)
        self.backdrop(21180, 0, 275, 0.92, 93, -69)

    def backdrop(self, d, x, y, a, h, base):
        p = Plot(self, d, 0, base, FACING + a)
        for j in range(32):
            p.panel(self.roofs, x + (j - 15.5) * h * 0.097, y, 0, h * 0.097, h, j / 32, 1 / 32)


def scenery(k):
    city = Prague(k)
    city.streets()
    city.republic()
    city.square_towers()
    city.astronomical_clock()
    city.charles_bridge()
    city.nerudova()
    city.hradcany()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.68,
    "land": {"mid": 0xB3A48C},
    "sky": [0xE5E7DF, 0xD2E0E5, 0xB1CEE1, 0x8BB4D3, 0x7099C2],
    "haze": 0xCED1C6,
    "light": [0xFFEDD1, 2.18],
    "fill": [0xD3DFE7, 0xA99F8A],
    "sun_radius": 7,
    "sun_altitude": 0.68,
    "sun_azimuth": -0.87,
}
