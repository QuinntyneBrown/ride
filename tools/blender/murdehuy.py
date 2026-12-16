"""Chemin des Chapelles, its Walloon village and the wall above the Meuse."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x, y, z = 0, 0, 78

    def heading(d):
        return math.radians(45) * math.sin(d / 55) * (0.59 + 0.41 * math.cos((d - 4810) / 660))

    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        steep = 0.12 + 0.14 * math.exp(-(((d - 4810) / 83) ** 4))
        grade = steep if stage["level"] >= 21 else (0.042 if stage["kind"] == "warm-up" else -0.049)
        if stage["kind"] == "cool-down":
            grade = 0.024
        if d < 0 or d >= length:
            grade = 0
        h = heading(d)
        rows.append(
            {"d": d, "x": x, "y": y, "z": z, "h": h, "k": heading(d + 0.5) - heading(d - 0.5), "g": grade * 100}
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
        z += bc.STEP * grade
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    return rows, stages, length, mean, 0.05


def in_woods(d):
    return any(
        a < d < b
        for a, b in (
            (780, 1140),
            (1960, 2220),
            (2690, 3040),
            (4120, 4550),
            (5480, 5870),
            (7350, 7840),
            (8520, 9110),
            (9320, 9830),
            (10100, 10340),
        )
    )


def road(r, st, length, col, bc):
    b = bc.Builder("HuyTarmac", "terrain")
    b.colours = []
    b.uvs = []
    # Keep the class width. Wet gutters, worn wheel tracks and broken tree shadows
    # are vertex colours on the same draw as the asphalt.
    lanes = (-3.58, -3.08, -2.9, -2.46, -1.88, -1.21, -0.63, 0.43, 1.24, 1.82, 2.46, 2.91, 3.08, 3.58)

    def colour(d, y):
        edge = abs(y)
        x = (
            math.sin(0.074 * d - 1.3 * y)
            + 0.56 * math.cos(y * 0.61 + d * 0.87)
            + 0.45 * math.cos(d * 0.22 + y * 2.5)
        )
        v = 201 + 11 * x
        if 1.2 <= edge < 1.7:
            v -= 21
        if edge > 2.9:
            v -= 37
        if in_woods(d):
            v -= 40 + 31 * x
        if d < 188 and y < math.sin(0.071 * d) * 2:
            v -= 31
        v = int(min(242, max(80, v)))
        return lin((v - 3) << 16 | v << 8 | (v + 5))

    for i, p in enumerate(r.s[:-1]):
        for a, e in itertools.pairwise(lanes):
            for j, y in ((i, a), (i + 1, a), (i + 1, e), (i, e)):
                d = r.s[j]["d"]
                b.colours.append(colour(d, y))
                b.uvs.append((y / 4, d / 4))
            b.quad(r.at(i, a, 0.035), r.at(i + 1, a, 0.035), r.at(i + 1, e, 0.035), r.at(i, e, 0.035))
    b.build(col)


def bank(d, off):
    edge = max(0, abs(off) - 4)
    if off < 0:
        if 10750 < d < 10950:
            return -0.16 + smooth(26, 53, abs(off)) * (0.19 * edge + 0.16)
        return 0.19 * edge
    # Hold up the grass shelf around the oratories. Drop the near bank
    # for the river sightline between the two wooded ridges.
    fall = smooth(6260, 6430, d) * (1 - smooth(6760, 6920, d))
    base = -0.48 * max(0, off - 8)
    return min(base, -1.36 * max(0, off - 7) * fall)


def land(r, col, theme, bc):
    b = bc.Builder("Meuse hills", "terrain")
    b.colours = []
    offsets = (-490, -160, -57, -21, -11, -7, -4, -3.4, 3.4, 4, 7, 11, 21, 36, 57, 160, 490)

    def pt(i, off):
        p = r.s[i]
        x, y, z = r.at(i, off)
        t = smooth(9, 51, abs(off))
        x += (p["x"] - x) * t
        y += (p["y"] + off - y) * t
        z += bank(p["d"], off) + smooth(13, 50, abs(off)) * 5 * math.sin(p["d"] / 100 + off * 0.035)
        return x, y, z - 0.14

    for i in range(0, len(r.s) - 2, 2):
        for a, e in itertools.pairwise(offsets):
            face = (pt(i, a), pt(i + 2, a), pt(i + 2, e), pt(i, e))
            b.quad(*face)
            for x, y, z in face:
                v = int(
                    11 * math.sin(x * 0.064 + y * 0.018)
                    + 6 * math.cos(y * 0.054)
                    + 8 * math.sin(y * 0.8 + x * 0.24)
                )
                if in_woods(r.s[i]["d"]):
                    v -= 25
                b.colours.append(lin((108 + v) << 16 | (139 + v) << 8 | (70 + v)))
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.14

    return None, sample


SLATE = lin(0x455167)
BASALT = lin(0x555B60)
IRON = lin(0x27333B)
STEEL = lin(0xB1BDC2)
CREAM = lin(0xFFF4DC)
STONE = lin(0xCABFAA)
LIME = lin(0xE5DBBE)
BRICK = lin(0xA75038)
OCHRE = lin(0xE5A538)
WHITE = lin(0xF7F4EA)
INK = lin(0x142330)
BARK = lin(0x56483C)
GLASS = lin(0x456074)


def face(art, points, c):
    art.face(points, (c,) * len(points))


class Block:
    """A local frame in metres. X follows the road, positive Y is rider left."""

    def __init__(self, k, d, y=0, turn=0):
        self.art = k.art
        self.p, self.h = site(k, d, y)
        self.up = 0
        self.h += turn
        self.c = math.cos(turn)
        self.s = math.sin(turn)

    def __call__(self, x, y, z):
        return self.p(x * self.c - y * self.s, y * self.c + x * self.s, z + self.up)

    def box(self, c, x, y, z, w, l, h):
        self.art.box(self(x, y, z), (w, l, h), self.h, c)

    def bar(self, c, a, b, w=0.08, h=None):
        beam(self.art, self(*a), self(*b), w, h or w, c)

    def tube(self, c, x, y, z, base, top, h, n=8):
        self.art.tube(self(x, y, z), base, top, h, c, c, n, c)

    def panel(self, c, *pts):
        face(self.art, [self(*p) for p in pts], c)

    def inset(self, k, n, x, y, z, w, h):
        half = w / 2
        label(
            k,
            n,
            (self(x, y + half, z), self(x, y - half, z), self(x, y - half, z + h), self(x, y + half, z + h)),
        )

    def banner(self, k, n, x, y, z, w, h, side):
        half = w * side / 2
        label(
            k,
            n,
            (self(x - half, y, z), self(x + half, y, z), self(x + half, y, z + h), self(x - half, y, z + h)),
        )


def label(k, n, points, lo=0, hi=1):
    # The same 4-by-6 grid is drawn in huy-signs.ts. Blender flips V on export.
    u = n % 4 * 0.25
    v = 1 - (1 + n // 4) / 6
    l, r = u + 0.002, u + 0.248
    b = v + 0.002 + lo * 0.162
    t = v + 0.002 + hi * 0.162
    picture(k.labels, points, ((l, b), (r, b), (r, t), (l, t)))


def stripe(k, d, n, width=3.8, depth=2.65, offset=0):
    """Read from the saddle, left to right. Split at every road sample on the wall."""
    end = d + depth
    while d < end - 0.0001:
        stop = min(end, (math.floor(d / 4) + 1) * 4)
        left, right = offset + width / 2, offset - width / 2
        pts = [k.road.pos(s, y, 0.066) for s, y in ((d, left), (d, right), (stop, right), (stop, left))]
        label(k, n, pts, 1 - (end - d) / depth, 1 - (end - stop) / depth)
        d = stop


def paving(k, start, end, side, width=1.15):
    for d in range(start, end, 3):
        for y1, y2, n, z in [(2.87, 3.22, 13, 0.047), (3.22, 3.22 + width, 12, 0.122)]:
            label(k, n, [k.road.pos(t, side * y, z) for t, y in [(d, y2), (d, y1), (d + 3, y1), (d + 3, y2)]])
        for y, z, c in ((3.22, 0.07, STONE), (3.22 + width, -0.16, BASALT)):
            face(
                k.art,
                [
                    k.road.pos(t, side * y, h)
                    for t, h in [(d, z - 0.35), (d + 3, z - 0.35), (d + 3, 0.121), (d, 0.121)]
                ],
                c,
            )


def hedges(k, begin, end, side, y=4.45, high=1.35, flowers=False):
    for d in range(begin, end, 3):
        s = side * y
        a = Block(k, d, s)
        e = Block(k, d + 3, s)
        for y1, z, y2, top in (
            (-0.35 * side, -0.95, -0.35 * side, high),
            (-0.35 * side, high, 0.35 * side, high),
        ):
            pts = (a(0, y1, z), e(0, y1, z), e(0, y2, top), a(0, y2, top))
            label(k, 14, pts)
        a.bar(STONE, (0, 0, high), (3.05, 0, high + k.s[k.road.index(d)]["g"] * 0.03), 0.82, 0.12)
        if flowers:
            for x in (0.05, 0.94, 1.96, 2.92):
                if k.rng.random() < 0.26:
                    continue
                a.banner(
                    k,
                    15,
                    x,
                    k.rng.uniform(-0.61, -0.45) * side,
                    high - k.rng.uniform(0.2, 0.61),
                    k.rng.uniform(1, 1.84),
                    k.rng.uniform(0.94, 1.62),
                    side,
                )


def terrace(k, start, count, side, y):
    for n in range(count):
        d = start + n * 8.7
        a = Block(k, d, side * y)
        h = k.rng.uniform(5.95, 7.45)
        c = k.rng.choice((BRICK, lin(0x966351), lin(0x995337), lin(0x917D71)))
        a.box(c, 0, 0, -2.55, 8.76, 6.45, h + 2.55)
        k.art.roof(a(0, 0, h), 8.28, 6.38, 2.35, a.h, SLATE if n % 4 else lin(0x805146))
        a.box(BRICK, 2.74, 0.5, h + 1.3, 0.68, 0.72, 2.14)
        a.box(STONE, 2.74, 0.5, h + 3.44, 0.91, 0.88, 0.13)
        front = -side * 3.24
        tile = n % 5 not in (0, 3)
        u, v = (0.5, 0.5) if tile else (0, 0)
        picture(
            k.walls,
            [a(x, front, z) for x, z in ((-4.34, -0.2), (4.34, -0.2), (4.34, h), (-4.34, h))],
            ((u + 0.006, v + 0.012), (u + 0.494, v + 0.012), (u + 0.494, v + 0.49), (u + 0.006, v + 0.49)),
        )
        a.box(STONE, 0, front, 0.04, 8.71, 0.17, 0.21)
        a.box(SLATE, 0, front, h - 0.21, 8.69, 0.32, 0.23)
        a.box(STEEL, -4.06, front - side * 0.13, -0.15, 0.099, 0.092, h)
        a.box(BASALT, 0, front - side * 0.04, -1, 8.71, 0.15, 1.02)
        # Side return, chimney cap and dormers break up the stepped roofline.
        for kx in (-1, 1):
            a.box(LIME, kx * 4.19, 0, -0.38, 0.41, 6.55, h + 0.38)
            for z in (1.2, h * 0.64):
                a.inset(k, 20, -4.407, kx * 1.6, z, 1.45, 1.82)
        if n % 3:
            a.box(SLATE, 0.84, -2.08 * side, h + 0.16, 1.74, 1.37, 1.39)
            k.art.roof(a(0.84, -2.08 * side, h + 1.55), 1.01, 1.21, 0.78, a.h + math.pi / 2, SLATE)
            a.banner(k, 20, 0.84, -2.78 * side, h + 0.39, 1.17, 1.11, side)


def lower_town(k):
    for start, count, y in ((-35, 16, 8.3), (1210, 6, 9.1), (3160, 7, 8.8), (5990, 8, 8.8), (10445, 6, 9.1)):
        for side in (-1, 1):
            terrace(k, start, count, side, y if side == 1 or start > 0 else 8.85)
    terrace(k, 112, 9, 1, 10)
    terrace(k, 127, 6, -1, 13)
    for side in (-1, 1):
        paving(k, -43, 196, side, 1.68 if side == 1 else 1.95)
        hedges(k, 100 if side == 1 else 81, 187, side, 5.33, 1.18, True)
    a = Block(k, 91, -4.61, 0.16)
    a.box(IRON, 0, 0, -0.2, 0.082, 0.082, 3.79)
    a.inset(k, 0, -0.073, 0, 2.86, 1.72, 0.59)
    a.inset(k, 1, -0.065, 0, 1.24, 1.51, 1.52)
    # Street lamps, swan necks and a sagging overhead service wire.
    for side in (-1, 1):
        for d in range(1, 173, 25):
            a = Block(k, d, side * 4.55)
            a.tube(IRON, 0, 0, -0.3, 0.105, 0.061, 5.97)
            a.bar(IRON, (0, 0, 5.3), (0, -side * 0.85, 5.99), 0.079)
            a.box(IRON, 0, -side, 5.93, 0.45, 0.91, 0.13)
            a.box(CREAM, 0, -side, 5.88, 0.38, 0.72, 0.055)
            for n in range(5):

                def wire(j, d=d, side=side):
                    return k.road.pos(d + j * 5, side * 4.55, 5.42 - 0.86 * math.sin(j * 0.2 * math.pi))

                beam(k.art, wire(n), wire(n + 1), 0.019, 0.023, IRON)
    for d, n in ((67, 5), (86, 4), (111, 6), (1259, 7), (1390, 5), (3221, 4), (6025, 7)):
        stripe(k, d, n)


def shrine(k, d, side, index):
    # Three open stone arcades. Turn the entrance slightly uphill to reveal
    # the depth of the grille, engaged columns and back wall from the saddle.
    a = Block(k, d, side * 6.01, side * 0.96)
    a.box(BASALT, 0, 0, -1.22, 2.15, 2.68, 1.62)
    a.box(STONE, 0, 0, 0.4, 2.32, 2.79, 0.2)
    for j in range(3):
        a.box(STONE, -1.46 + j * 0.21, 0, -0.63, 0.33, 1.94, 0.82 + j * 0.14)
    a.box(CREAM, 0.91, 0, 0.6, 0.28, 2.41, 2.76)
    a.box(IRON, 0.724, 0, 0.84, 0.14, 1.69, 2.13)
    a.inset(k, 16, 0.635, 0, 0.91, 1.52, 1.93)
    for side_y in (-1, 1):
        y = side_y
        for x in (-0.84, 0.74):
            a.box(STONE, x, y, 0.6, 0.38, 0.4, 0.29)
            a.tube(BASALT, x, y, 0.87, 0.196, 0.195, 0.09)
            a.tube(LIME, x, y, 0.96, 0.168, 0.142, 1.55)
            a.tube(STONE, x, y, 2.51, 0.18, 0.202, 0.15)
            a.box(CREAM, x, y, 2.64, 0.44, 0.43, 0.137)
        a.box(BASALT, 0, y, 0.6, 1.53, 0.32, 0.19)
        for j in range(9):
            u = -0.7 + 0.17 * j
            a.box(IRON, u, y, 0.69, 0.031, 0.039, 1.46)
        a.box(IRON, 0, y, 2, 1.69, 0.045, 0.07)
    for normal in (-1, 0, 1):

        def opening(t, z, normal=normal):
            return (-0.84, 1.0 * t, z) if normal == 0 else (0.795 * t - 0.05, normal, z)

        for j in range(10):
            lo = j * 0.2 - 1
            hi = lo + 0.2
            z1 = 3.16 - 0.42 * lo * lo
            z2 = 3.16 - 0.42 * hi * hi
            quad = (opening(lo, z1), opening(hi, z2), opening(hi, 3.62), opening(lo, 3.62))
            a.panel(CREAM, *(quad if normal < 0 else quad[::-1]))
            a.bar(STONE, opening(lo, z1), opening(hi, z2), 0.18, 0.095)
    for j in range(-6, 7):
        y = j * 0.132
        h = 2.22 - 0.23 * y * y
        a.box(IRON, -0.835, y, 0.62, 0.038, 0.04, h)
        a.tube(IRON, -0.835, y, 0.61 + h, 0.053, 0.002, 0.155, 4)
    for z in (0.72, 2.29):
        a.box(IRON, -0.84, 0, z, 0.055, 1.9, 0.075)
    a.box(CREAM, 0, 0, 3.33, 2.1, 2.44, 0.27)
    a.box(STONE, 0, 0, 3.6, 2.27, 2.57, 0.14)
    base = [(-1.28, -1.43, 3.74), (-1.28, 1.43, 3.74), (1.28, 1.43, 3.74), (1.28, -1.43, 3.74)]
    for j, p in enumerate(base):
        a.panel((SLATE, BASALT, IRON, SLATE)[j], p, base[(j + 1) % 4], (0, 0, 5.01))
        a.bar(BASALT, p, (0, 0, 5.01), 0.068)
    a.box(IRON, 0, 0, 4.81, 0.083, 0.083, 1.09)
    a.box(IRON, 0, 0, 5.55, 0.088, 0.62, 0.079)
    a.inset(k, 16 + index if index <= 3 else 20 + index - 3, -1.056, 0, 3.26, 0.72, 0.343)


def marker(k):
    a = Block(k, 4824, 6.15, 0.39)
    a.box(STONE, -0.21, 0, -1, 3.55, 2.85, 1.45)
    a.box(BASALT, 0, 0, 0.45, 1.13, 1.39, 1.15)
    a.box(IRON, 0, 0, 1.6, 1.24, 1.46, 0.15)
    a.inset(k, 8, -0.573, 0, 0.62, 1.24, 0.81)
    for i in range(16):

        def point(j):
            t = math.tau * j / 16
            return (0, 0.71 * math.cos(t), 2.42 + 0.72 * math.sin(t))

        a.bar(STEEL, point(i), point(i + 1), 0.13, 0.092)
        if i % 2 == 0:
            a.bar(STEEL, (0, 0, 2.42), point(i), 0.052)
    a.panel(OCHRE, (-0.14, -0.48, 2.27), (-0.14, -0.11, 2.9), (-0.14, 0.49, 2.41))


def chapels(k):
    for i, (d, side) in enumerate(((360, -1), (2355, 1), (4835, 1), (6346, -1), (8834, -1), (10546, -1)), 1):
        shrine(k, d, side, i)
    marker(k)
    for side in (-1, 1):
        paving(k, 2270, 2410, side, 1.26)
    for a, b in ((2270, 2324), (2328, 2348), (2362, 2401)):
        hedges(k, a, b, 1, 5.1, 1.26, True)
    hedges(k, 2270, 2333, -1, 4.96, 1.84, True)
    hedges(k, 2333, 2362, -1, 4.96, 1.03)
    hedges(k, 2362, 2401, -1, 4.96, 1.84, True)
    for d in range(2333, 2362, 3):
        a = Block(k, d, -4.98)
        e = Block(k, d + 3, -4.98)
        for z in (1.21, 1.95):
            beam(k.art, a(0, 0, z), e(0, 0, z), 0.052, 0.042, IRON)
        for j in range(12):
            s = Block(k, d + j * 0.25, -4.98)
            s.box(IRON, 0, 0, 0.99, 0.044, 0.048, 1.16)
            s.tube(IRON, 0, 0, 2.15, 0.054, 0.01, 0.161, 4)
    terrace(k, 2339, 5, -1, 14.85)
    for d in (2358, 2362):
        a = Block(k, d, 4.9)
        a.box(STONE, 0, 0, -0.35, 0.42, 0.43, 2.81)
        a.box(CREAM, 0, 0, 2.46, 0.57, 0.58, 0.16)
    for i in range(20):
        a = Block(k, 2358 + i * 0.2, 4.98)
        a.box(lin(0x943626), 0, 0, 0.06, 0.19, 0.15, 1.91 + 0.19 * math.sin(i * math.pi / 20))
    for d, n in ((2331, 5), (2346, 6), (2374, 4), (4790, 4), (4816, 5), (4842, 7), (4862, 4), (8820, 6)):
        stripe(k, d, n)
    for d in (4804, 4830, 4857, 4882):
        stripe(k, d, 9, 2.25, 3.61, -1.05)


def spectators(k):
    # Individual pickets are plumb even where the top rail rises at 26%.
    for begin, end in ((2265, 2331), (2377, 2434), (4680, 5010), (10755, 10950)):
        for d in range(begin, end, 3):
            for side in (-1, 1):
                if side == 1 and 4815 <= d <= 4848:
                    continue
                if d in (10854, 10857):
                    continue
                a = Block(k, d, side * 3.98)
                e = Block(k, d + 3, side * 3.98)
                for z in (0.23, 1.13):
                    beam(k.art, a(0, 0, z), e(0, 0, z), 0.053, 0.063, STEEL)
                panel = d > 10000 or (d // 3) % 5 in (1, 2)
                for j in range(1 if panel else 5):
                    p = Block(k, d + j * 0.6, side * 3.98)
                    p.box(STEEL, 0, 0, 0.045, 0.046, 0.053, 1.06)
                if panel:
                    order = (a, e) if side > 0 else (e, a)
                    label(
                        k,
                        (2, 3, 10, 3)[(d // 3) % 4],
                        [
                            s(0, -side * 0.062, z)
                            for s, z in (
                                (order[0], 0.18),
                                (order[1], 0.18),
                                (order[1], 1.076),
                                (order[0], 1.076),
                            )
                        ],
                    )
                # A little overlap avoids pinholes on the outside of a bend.
                u = k.rng.randrange(4) / 4
                h = k.rng.uniform(1.91, 2.22)
                y = side * 0.62
                picture(
                    k.fans,
                    (a(-0.21, y, -0.1), e(0.21, y, -0.1), e(0.21, y, h), a(-0.21, y, h)),
                    ((u + 0.003, 0.024), (u + 0.247, 0.024), (u + 0.247, 0.979), (u + 0.003, 0.979)),
                )
                if 4700 < d < 4960:
                    a = Block(k, d - 1.52, side * 5.45)
                    u = (u + 0.25) % 1
                    picture(
                        k.fans,
                        (a(-1.8, 0, 0.18), a(1.8, 0, 0.18), a(1.8, 0, h + 0.5), a(-1.8, 0, h + 0.5)),
                        ((u + 0.003, 0), (u + 0.247, 0), (u + 0.247, 1), (u + 0.003, 1)),
                    )


def tree(k, d, off, high, span, kind):
    a = Block(k, d, off)
    bottom = bank(d, off) - 0.53
    u = kind / 3
    for angle in (0.24, 1.80):
        x = span * math.cos(angle)
        y = span * math.sin(angle)
        if abs(off) < 9 and abs(y) > abs(off) - 4.28:
            y = math.copysign(abs(off) - 4.28, y)
        picture(
            k.trees,
            (a(-x, -y, bottom), a(x, y, bottom), a(x, y, bottom + high), a(-x, -y, bottom + high)),
            ((u + 0.002, 0), (u + 0.331, 0), (u + 0.331, 1), (u + 0.002, 1)),
        )


def woodland(k):
    rnd = k.rng
    for d in range(235, 11270, 13):
        for side in (-1, 1):
            if (6360 < d < 6830 and side == 1) or (10755 < d < 10940 and side == -1):
                continue
            off = rnd.uniform(9.89, 23)
            tree(
                k,
                d + rnd.uniform(-4, 4),
                off * side,
                rnd.uniform(8, 16),
                rnd.uniform(4.15, 6.5),
                rnd.randrange(3),
            )
    # The orchard and grove stand back so the oratories remain visible.
    for d in range(2258, 2400, 9):
        for side in (-1, 1):
            tree(k, d, side * 9.8, rnd.uniform(10, 14), 5.1, 1 if side == 1 else 2)
    for d in range(4770, 4910, 11):
        for side in (-1, 1):
            tree(k, d, side * 10.1, rnd.uniform(10, 17), 5.5, rnd.randrange(3))
    for d in range(860, 10500, 13):
        if not in_woods(d):
            continue
        for side in (-1, 1):
            if side < 0 and 8825 < d < 8843:
                continue
            a = Block(k, d + (4 if side > 0 else 0), side * 5.93)
            a.tube(BARK, 0, 0, -1, 0.48, 0.18, 9, 7)
            for j in range(2):
                s = (-1) ** j
                mid = (s * 0.65, -side * 1.9, 5.71 + j)
                top = (s * 2.1, -side * rnd.uniform(4.45, 6.99), 7.5 + j * 0.48)
                a.bar(BARK, (0, 0, 3.28 + j), mid, 0.294, 0.33)
                a.bar(BARK, mid, top, 0.16, 0.19)
                a.bar(BARK, mid, (s * 3.7, -side * 2.85, 7.1), 0.125)
                # Three-dimensional crown with a tilted pair of intersecting leaf clusters.
                x, y, z = top
                u = rnd.randrange(3) / 3
                for w, l in ((5.9, 1.7), (1.9, -5.4)):
                    picture(
                        k.trees,
                        [
                            a(x + u1, y + v1, z + b)
                            for u1, v1, b in ((-w, -l, -1.45), (w, l, -2.06), (w, l, 5.09), (-w, -l, 6.41))
                        ],
                        ((u + 0.011, 0.324), (u + 0.322, 0.324), (u + 0.322, 0.979), (u + 0.011, 0.979)),
                    )
            tree(k, d, side * 7.4, rnd.uniform(11, 15), 5, 1)
    hedges(k, 8671, 8813, 1, 4.69, 1.36)
    hedges(k, 8819, 8942, 1, 4.67, 1.46)
    a = Block(k, 8811, 5.12, -0.3)
    a.box(IRON, 0, 0, -0.2, 0.148, 0.149, 2.96)
    a.inset(k, 11, -0.082, 0, 1.94, 2.47, 0.73)
    for d in range(8686, 8920, 6):
        if 8810 < d < 8849:
            continue
        a = Block(k, d, -6.53)
        # Low, irregular mounds of bramble along the uphill bank.
        for x in (-1.53, 0.26, 1.7):
            for y in (-0.7, 0.5):
                z = bank(d, -6.53 + y) - 0.65 + 0.12 * x
                h = k.rng.uniform(0.87, 1.47)
                a.tube(k.rng.choice((lin(0x4B712E), lin(0x58772D), lin(0x37542A))), x, y, z, 1.18, 0.5, h, 6)
    for d in range(8815, 8834, 2):
        a = Block(k, d, 4.95)
        a.bar(STONE, (-0.8, -0.5, 0.01), (-0.6, 4, 0.1), 0.286, 0.19)


def meuse(k):
    """Origin shared with the cabin and launch in huy-river.ts.
    Three shallow arches on two piers cross the river diagonally in plan.
    """
    a = Block(k, 6530)
    a.up = 4.2
    rnd = k.rng
    water = -20
    # Strips of reflected sky, deeper at the quay. Extend around both
    # shoulders so the rider can look along the water when passing the bend.
    for j, c in enumerate((0x41757B, 0x4D868E, 0x5495A1, 0x589FAF, 0x548E98, 0x42797F, 0x375D65)):
        y = 23 + j * 13
        a.panel(lin(c), (-192, y - 12, water), (238, y + 17, water), (238, y + 30, water), (-192, y + 1, water))
    for _ in range(790):
        x = rnd.uniform(-131, 172)
        y = rnd.uniform(35, 107) + x * 0.064
        a.panel(
            rnd.choice((lin(0x8ABABE), lin(0x4F838A), lin(0xB2D4CF))),
            (x, y, -19.93),
            (x + rnd.uniform(1, 6.4), y + 0.16, -19.93),
            (x + 0.15, y + 0.34, -19.93),
        )

    # The segmental arches have a larger middle opening. Each ring has
    # a deep soffit, pale edge stones, parapet, streetlamps and end bearings.
    def under(x, y, z):
        return (x + 59 - y * 0.57, y, z)

    def spanbar(c, y, z, Y, Z, size, thick=None, x=0):
        a.bar(c, under(x, y, z), under(x, Y, Z), size, thick)

    for y in (25, 54, 87, 116):
        a.box(BASALT, 59 - y * 0.57, y, -21, 10, 2.83, 7.4)
        a.box(STONE, 59 - y * 0.57, y, -14.18, 11, 3.67, 0.66)
    for y0, length in ((25, 29), (54, 33), (87, 29)):
        for n in range(14):
            y = y0 + n * length / 14
            Y = y + length / 14
            z = -14.3 + 4.18 * math.sin(math.pi * n / 14)
            Z = -14.3 + 4.18 * math.sin(math.pi * (n + 1) / 14)
            a.panel(BASALT, under(-4.9, y, z), under(4.9, y, z), under(4.9, Y, Z), under(-4.9, Y, Z))
            for x in (-4.9, 4.9):
                quad = (under(x, y, z), under(x, Y, Z), under(x, Y, -8.85), under(x, y, -8.85))
                a.panel(STONE, *(quad if x > 0 else quad[::-1]))
                spanbar(LIME, y, z, Y, Z, 0.3, 0.55, x)
        for x in (-4.92, 4.92):
            spanbar(IRON, y0, -7.73, y0 + length, -7.73, 0.15, 0.15, x)
            spanbar(CREAM, y0, -8.8, y0 + length, -8.8, 0.54, 0.61, x)
            for n in range(15):
                y = y0 + n * length / 15
                spanbar(IRON, y, -8.69, y, -7.71, 0.082, 0.082, x)
            a.box(OCHRE, x + 59 - (y0 + length * 0.5) * 0.57, y0 + length * 0.5, -10.22, 0.64, 0.91, 1.12)
        a.panel(
            BASALT,
            under(-4.9, y0, -8.79),
            under(4.9, y0, -8.79),
            under(4.9, y0 + length, -8.79),
            under(-4.9, y0 + length, -8.79),
        )
    for y in range(29, 118, 11):
        x = 54.38 - y * 0.57
        a.box(IRON, x, y, -8.82, 0.13, 0.13, 4.39)
        a.tube(CREAM, x, y, -4.5, 0.21, 0.55, 0.82, 6)
        a.tube(IRON, x, y, -3.68, 0.59, 0.082, 0.27, 6)
    # Carry the bridge deck to both embankments. A raised approach ties
    # the distant abutment to the square beneath the collegiate tower.
    a.box(STONE, 45.16, 28, -27, 16.1, 7.1, 18.23)
    a.box(STONE, -8.29, 116.28, -27, 16.65, 9.24, 18.21)
    a.box(STONE, 43, 19.2, -28, 44, 15, 19.18)
    a.box(BASALT, 102, 90, -26, 5.71, 6.53, 9.94)
    a.box(STONE, 102, 90, -16.14, 6.41, 7.04, 0.66)
    # The town steps up from the river to the Collegiate and the citadel.
    a.box(BASALT, 10, 130, -29, 462, 41, 11.86)
    a.box(lin(0x627E5A), 46, 203, -53, 545, 98, 62)
    a.box(lin(0x779079), 134, 252, -51, 540, 66, 63)
    a.box(STONE, 10, 110, -17.14, 369, 1.42, 0.79)
    for j in range(49):
        x = j * 7 - 116
        if -32 < x < -2:
            continue
        h = rnd.uniform(7.35, 13.1)
        y = 117 + rnd.uniform(1.8, 4.4)
        a.box(rnd.choice((BRICK, STONE, CREAM, LIME)), x, y, -17.2, 7, 9.75, h)
        k.art.roof(a(x, y, -17.2 + h), 7, 10, 3.64, a.h, SLATE)
        for z in (2.08, 5.03, 8.32):
            if z + 0.95 > h:
                continue
            for col in (-2.15, 0, 2.15):
                a.panel(
                    INK,
                    *[
                        (x + col + u, y - 4.89, -17.14 + z + v)
                        for u, v in ((-0.62, 0), (0.62, 0), (0.62, 1.64), (-0.62, 1.64))
                    ],
                )
    a.box(STONE, -14, 127, -17, 27, 23, 23)
    k.art.roof(a(-14, 127, 6), 28, 23, 8, a.h, SLATE)
    a.box(STONE, -21, 118, -17, 11, 10, 36)
    for z in (-3, 4, 12, 18):
        a.box(LIME, -21, 118, z, 12, 10.8, 0.82)
    for dx in (-3, 0, 3):
        a.box(IRON, -21 + dx, 112.89, 11.29, 1.62, 0.36, 5.41)
    for dx in (-5, 5):
        a.box(LIME, -21 + dx, 112.83, -17, 1.53, 1.31, 37.21)
    k.art.roof(a(-21, 118, 19), 11, 10, 3.16, a.h, SLATE)
    # Limestone crag built up in facets behind the riverside houses.
    for j in range(45):
        x = 6 + j * 2.83
        y = rnd.uniform(131, 140)
        h = 27 + min(14, j, 45 - j) * 0.45
        a.tube(rnd.choice((BASALT, SLATE, lin(0x817A6E))), x, y, -18, 8, 3.11, h, 5)
        a.tube(lin(0x4C703E), x, y - 2.45, h - 25.6, 4.6, 2, 7.71, 6)
    a.box(STONE, 66, 157, 7, 101, 39, 19)
    for x, y, h, w in ((66, 137, 25, 61), (27, 132, 28, 24), (109, 133, 27, 25), (69, 150, 32, 43)):
        a.box(STONE, x, y, 9, w, 11.8, h - 9)
        a.box(LIME, x, y, h - 1.01, w + 1, 12.8, 1.34)
        a.box(SLATE, x, y, h + 0.33, w, 12.43, 0.52)
        for j in range(-int(w / 2) + 2, int(w / 2), 3):
            for z in (15.6, 19.1, 22.55):
                a.box(INK, x + j, y - 5.94, z, 0.87, 0.22, 1.19)
                a.box(LIME, x + j, y - 6, z - 0.2, 1.33, 0.37, 0.17)
    for j in range(76):
        x = -214 + j * 6
        h = 19 + 13 * math.cos(x * 0.033) + 6 * math.sin(x * 0.041) + rnd.uniform(-4, 4)
        a.tube(lin(rnd.choice((0x759364, 0x68895F, 0x537759))), x, 204, -58, 37, 15, 58 + h, 6)
    # Near bank railing, clear of the road and low enough for the chase camera.
    for d in range(6420, 6690, 3):
        for z in (0.31, 0.69):
            beam(k.art, k.road.pos(d, 6.73, z), k.road.pos(d + 3, 6.73, z), 0.075, 0.058, IRON)
        s = Block(k, d, 6.73)
        s.box(STEEL, 0, 0, -0.55, 0.087, 0.088, 1.29)
    # Layer two tree lines against the ridges and one along the quay.
    for i in range(130):
        x = i * 4.5 - 203
        z = 37 + math.sin(x * 0.037) * 9 + rnd.uniform(-3, 3)
        a.tube(lin(0x809889), x, 251, -62, 34, 3, z + 62, 7)
    for i in range(131):
        x = i * 2.1 - 141
        if -31 < x < -10:
            continue
        y = 179 + rnd.uniform(-19, 1)
        z = 21 + math.sin(x * 0.038) * 6
        if 3 < x < 138 and i % 2:
            z = 3 + rnd.uniform(-5, 2)
            y = 124
        if i % 9 == 0:
            y = 109.8
            z = -17
        u = rnd.randrange(3) / 3
        h = rnd.uniform(9, 16)
        picture(
            k.trees,
            (a(x - 6, y, z), a(x + 6, y, z), a(x + 6, y, z + h), a(x - 6, y, z + h)),
            ((u + 0.012, 0.23), (u + 0.321, 0.23), (u + 0.321, 0.985), (u + 0.012, 0.985)),
        )
    a.box(IRON, -21, 112.69, 3, 4.4, 0.48, 4.46)
    for j in range(20):

        def point(i):
            t = math.pi * i / 10
            return (-21 + 2.42 * math.cos(t), 112.27, 5.2 + 2.44 * math.sin(t))

        a.bar(LIME, point(j), point(j + 1), 0.51)
        if j % 2 == 0:
            a.bar(STEEL, point(j), (-21, 112.2, 5.2), 0.099)
    # Close the reach where the river turns behind a wooded spur. Put each
    # crown over a sloping section rather than a vertical retaining wall.
    for sign in (-1, 1):
        for j in range(29):
            x = sign * (109 + j * 4.83)
            y = 152 - 1.35 * j
            rise = 20 + 12 * math.sin(0.16 * j + 0.34 * sign) + rnd.uniform(-2, 3)
            a.tube(lin(rnd.choice((0x547746, 0x64814E, 0x657E53))), x, y, -32, 23, 6, 32 + rise, 7)
            u = (j % 3) / 3
            picture(
                k.trees,
                (
                    a(x - 11, y - 5, rise - 6),
                    a(x + 11, y - 5, rise - 6),
                    a(x + 11, y - 5, rise + 11),
                    a(x - 11, y - 5, rise + 11),
                ),
                ((u + 0.01, 0.27), (u + 0.323, 0.27), (u + 0.323, 0.992), (u + 0.01, 0.992)),
            )
        for j in range(11):
            x = sign * (214 + j * 3.5)
            y = 118 - j * 3.3
            a.tube(lin(0x637F57), x, y, -37, 26, 5, 55 - j, 7)
    for d in (6660, 6673, 6680, 6687, 6696, 6700, 6705, 6711, 6720):
        tree(k, d, 9 + (d % 3), 11.4, 5.5, 1)
    # Two small levels of the westwork, stone voussoirs and tower windows.
    a.box(LIME, -21, 112.37, -15.77, 5.01, 1.12, 9.58)
    a.box(IRON, -21, 111.74, -16.91, 3.72, 0.24, 8.74)
    for sign in (-1, 1):
        a.bar(STONE, (-21, 111.6, -4.27), (-21 + sign * 2.11, 111.6, -8.32), 0.71)
        for j in range(2):
            a.box(IRON, -8.0 + sign * (1.73 + j * 3.51), 115.32, -9, 1.84, 0.81, 10.76)
        for z in (-14, -10, -7, -3, 1):
            a.box(STONE, -21 + sign * 5.04, 112.12, z, 1.69, 0.27, 0.46)
    for x in range(-132, 185, 12):
        if -33 < x < 2:
            continue
        # A second line of roofs breaks up the transition to the hillside.
        h = 2.4 + 2.9 * math.sin(x * 0.19)
        a.box(rnd.choice((BRICK, STONE, LIME)), x, 129, -11, 12.08, 6, h + 11)
        k.art.roof(a(x, 129, h), 12.03, 6.22, 3.28, a.h, SLATE)
        a.box(BRICK, x + 3.6, 129, h + 1, 1.2, 1.39, 4.15)
        for dx in (-4.3, -1.39, 1.39, 4.3):
            a.box(GLASS, x + dx, 125.81, h - 3.38, 1.33, 0.42, 2.46)
    for d in (6408, 6445, 6634, 6667):
        tree(k, d, 8.25, 12, 4.2, 1)


def sarte(k):
    for side in (-1, 1):
        paving(k, 10750, 10932, side, 3.8)
    # Front gable on rider right, in line with the forecourt. A separate
    # rear tower is visible beyond the small slate bell turret.
    a = Block(k, 10855, -14.8, -0.15)
    a.box(STONE, 13, 0, -1.1, 49, 23, 1.21)
    a.box(BRICK, 17, 0, 0, 30, 13.8, 12.54)
    k.art.roof(a(17, 0, 12.49), 30, 13.9, 7.95, a.h, SLATE)
    a.panel(BRICK, (1.52, 7, 12.45), (1.52, -7, 12.45), (1.52, 0, 20.45))
    for sign in (-1, 1):
        a.bar(LIME, (1.51, 7.18 * sign, 12.32), (1.51, 0, 20.54), 0.31, 0.35)
        for j in range(20):
            a.box(LIME, 1.88, 6.61 * sign, j * 0.625, 0.31, 0.64 + (j % 2) * 0.32, 0.59)
    for z in (1.64, 7.9, 11.69, 12.27):
        a.box(LIME, 17, 0, z, 30.41, 14.12, 0.193 if z > 2 else 0.43)
    for y, z, r in ((0, 15.57, 1.31), (2.51, 10.33, 1.04), (-2.51, 10.33, 1.04)):
        for j in range(18):

            def rim(i, y=y, z=z, r=r):
                theta = math.tau * i / 18
                return (1.29, y + r * math.cos(theta), z + r * math.sin(theta))

            a.panel(INK, (1.29, y, z), rim(j), rim(j + 1))
            a.bar(STONE, rim(j), rim(j + 1), 0.28, 0.24)
            if j % 3 == 0:
                a.bar(STEEL, (1.22, y, z), rim(j), 0.062)
    for j in range(6):
        a.box(LIME, -3.95 + j * 0.42, 0, 0.11, 0.47, 8.8, 0.18 * (1 + j))
    a.box(BRICK, 0.14, 0, 0.2, 3.78, 8.4, 6.61)
    a.box(LIME, 0.14, 0, 6.47, 4.19, 8.86, 0.41)
    a.box(STONE, 0.14, 0, 6.87, 4.54, 9.08, 0.38)
    for y, w in ((0, 1.39), (2.93, 0.55), (-2.93, 0.55)):
        c = lin(0x6E3522) if not y else IRON
        a.box(c, -1.77, y, 1.14, 0.18, 2 * w, 3.49)
        for j in range(12):

            def arch(i, y=y, w=w):
                theta = math.pi * i / 12
                return (-1.872, y + w * math.cos(theta), 4.6 + w * math.sin(theta))

            a.panel(c, (-1.872, y, 4.6), arch(j), arch(j + 1))
            a.bar(LIME, arch(j), arch(j + 1), 0.31, 0.31)
        for m in range(-3, 4):
            a.box(INK, -1.9, y + w * m / 4, 1.13, 0.056, 0.038, 3.5)
        for sign in (-1, 1):
            for j in range(6):
                a.box(LIME, -1.85, y + sign * w, 1.11 + j * 0.57, 0.42, 0.52 if j % 2 else 0.43, 0.54)
    for sign in (-1, 1):
        a.bar(IRON, (-4.13, 4.22 * sign, 1.12), (-1.8, 4.22 * sign, 2.09), 0.084)
        a.box(IRON, -4.1, 4.22 * sign, 0.2, 0.09, 0.09, 0.99)
        a.bar(STONE, (-1.93, 4 * sign, 7.29), (-1.93, 1.48 * sign, 8.94), 0.52, 0.41)
    a.box(LIME, -1.58, 0, 7.1, 0.72, 3.05, 2.54)
    a.box(STONE, -1.56, 0, 9.61, 0.89, 3.56, 0.35)
    a.box(IRON, -1.59, 0, 9.91, 0.16, 0.16, 1.94)
    a.box(IRON, -1.59, 0, 10.99, 0.16, 1.28, 0.151)
    for i in range(10):
        z = 1.92 + i * 0.47
        a.box(lin(0x88533F), -1.78, 0, z, 0.054, 8.38, 0.044)
    for i in range(6):
        a.box(BASALT, -1.974, 0, 7.53 + 0.27 * i, 0.06, 1.92 - 0.11 * i, 0.052)
    for j in range(5):
        x = 5 + j * 5.71
        a.box(LIME, x, 7.18, -0.1, 1, 1.1, 9.01)
        a.box(GLASS, x + 2.8, 6.97, 3.11, 2.48, 0.26, 6.69)
        a.panel(GLASS, (x + 1.56, 7.15, 9.72), (x + 4.04, 7.15, 9.72), (x + 2.8, 7.15, 11.53))
        for dx in (-1.24, 0, 1.24):
            a.box(LIME, x + 2.8 + dx, 7.17, 3.11, 0.14, 0.16, 6.69)
        for dx in (-1.24, 1.24):
            a.bar(LIME, (x + 2.8 + dx, 7.16, 9.72), (x + 2.8, 7.16, 11.53), 0.16)
    a.box(SLATE, 6.1, 0, 18, 3.46, 3.46, 5.19)
    for y in (-0.84, 0, 0.84):
        a.box(INK, 4.32, y, 20.59, 0.17, 0.47, 2.04)
    a.box(LIME, 6.1, 0, 23.1, 3.77, 3.77, 0.28)
    a.tube(SLATE, 6.1, 0, 23.35, 2.65, 0.085, 7.61)
    a.box(IRON, 6.1, 0, 30.91, 0.101, 0.098, 1.68)
    a.box(IRON, 6.1, 0, 31.87, 0.11, 0.98, 0.121)
    a.box(lin(0xCDA36A), 29, -5.8, 0, 7.27, 8.6, 26.1)
    a.box(LIME, 29, -5.8, 25.17, 7.8, 9.11, 0.56)
    for y in (-8, -4):
        a.box(INK, 25.32, y, 20.5, 0.17, 1.6, 3.61)
    for y in (-9.6, -2):
        a.tube(STONE, 25.42, y, 24.17, 0.72, 0.69, 3.72)
        a.tube(SLATE, 25.42, y, 27.89, 0.79, 0.03, 2.2)
    for d in range(10740, 10917, 9):
        if not 10838 < d < 10892:
            tree(k, d, -12.6, k.rng.uniform(10, 16), 6.14, 1)
        tree(k, d, -31.4, k.rng.uniform(16, 22), 8.18, 1)
    for d in range(10777, 10912, 11):
        tree(k, d, 7.1, 8.63, 4.11, 1)
    a = Block(k, 10855)
    for sign in (-1, 1):
        y = 4.4 * sign
        a.box(INK, 0, y, -0.1, 1.08, 1.33, 5.63)
        a.inset(k, 3, -0.556, y, 1.04, 1.264, 1.53)
        a.inset(k, 10, -0.556, y, 2.61, 1.264, 1.72)
        for x in (-0.5, 0.5):
            for j in range(5):
                a.bar(STEEL, (x, y - 0.63, j * 0.91), (x, y + 0.63, (j + 1) * 0.91), 0.098)
    a.box(INK, 0, 0, 4.54, 1.28, 9.63, 1.83)
    a.box(OCHRE, 0, 0, 4.53, 1.31, 9.67, 0.145)
    a.box(INK, 0, 0, 6.35, 1.3, 4.29, 1.25)
    for z, w, c in ((0.07, 0.71, WHITE), (0.085, 0.055, INK)):
        a.box(c, 0, 0, z, w, 6.6, 0.012)
    for d, n in ((10806, 6), (10828, 4), (10843, 5), (10861, 4)):
        stripe(k, d, n, 4.62, 3.02)


def scenery(k):
    k.art = Painted(k)
    k.walls = pictured(k, "HuyFacades")
    k.trees = pictured(k, "HuyLeaves")
    k.labels = pictured(k, "HuyLettering")
    k.fans = pictured(k, "HuySupporters")
    lower_town(k)
    chapels(k)
    spectators(k)
    woodland(k)
    meuse(k)
    sarte(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.06,
    "land": {"mid": 0x718C50},
    "sky": [0xF0E6CD, 0xEEF0E6, 0xC3E0EC, 0x90BED8, 0x629CCC],
    "haze": 0xC3CCBD,
    "light": [0xFFF0D0, 2.15],
    "fill": [0xDDE9EB, 0xBBC49E],
    "sun_radius": 9,
    "sun_altitude": 0.56,
    "sun_azimuth": 0.94,
}
