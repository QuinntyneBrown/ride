"""Built details on the two sides of Chicago's Lakefront Trail.

Coordinates are local to each building or boat. Along the path, positive u is
south, v points to Lake Michigan and h is height above the local datum.
"""

import math
from itertools import pairwise
from math import cos, sin, tau

from bondi import beam, words
from worldkit import lin

WHITE = 0xFFF9E9
NAVY = 0x173B58
BLUE = 0x1E6995
AQUA = 0x04A7A9
RED = 0xEC4B2D
SUN = 0xFFB921
GLASS = 0x264454
SILVER = 0xA4AEB0


class Site:
    def __init__(self, art, origin, yaw):
        self.art = art
        self.origin = origin
        self.yaw = yaw
        self.s, self.c = sin(yaw), cos(yaw)

    def __call__(self, u, v, h):
        x, y, z = self.origin
        return (x + u * self.c - v * self.s, y + u * self.s + v * self.c, z + h)

    def child(self, u, v, h=0, yaw=0):
        return Site(self.art, self(u, v, h), self.yaw + yaw)

    def rod(self, a, b, r, c):
        beam(self.art, self(*a), self(*b), r, r, lin(c))

    def panel(self, colour, *points):
        self.art.face([self(*p) for p in points], (lin(colour),) * len(points))

    def box(self, at, size, colour):
        self.art.box(self(*at), size, self.yaw, lin(colour))

    def round(self, at, r, top, h, colour, n=10, cap=False):
        tint = lin(colour)
        self.art.tube(
            self(*at), r, top, h, tuple(d * 0.66 for d in tint[:3]) + (1.0,), tint, n, tint if cap else None
        )

    def shade(self, u, v, rx, ry, tone, height=0.021):
        # Broad contact patches belong to the same baked draw as the furniture.
        self.panel(tone, *[(u + rx * cos(i * tau / 12), v + ry * sin(i * tau / 12), height) for i in range(12)])

    def label(self, text, at, size, width, colour=WHITE):
        words(self.art, text, self(*at), (self.c, self.s, 0), (0, 0, 1), size, width, colour)


def trail_marks(k, art, heading):
    # Stretched stencils read from a shallow angle on the bike.
    def stencil(s):
        def stroke(a, b, thick=0.075):
            dx, dy = b[0] - a[0], b[1] - a[1]
            r = thick * 0.5 / math.hypot(dx, dy)
            points = [
                (p[0] + side * dy * r, p[1] - side * dx * r, 0.028)
                for p, side in ((a, 1), (b, 1), (b, -1), (a, -1))
            ]
            s.panel(WHITE, *points)

        for v in (-0.44, 0.44):

            def rim(j, r, v=v):
                return (r * cos(j * tau / 14), v + r * sin(j * tau / 14), 0.027)

            for j in range(14):
                s.panel(WHITE, rim(j, 0.31), rim(j + 1, 0.31), rim(j + 1, 0.245), rim(j, 0.245))
        for a, b in [
            ((0, -0.44), (0.6, -0.28)),
            ((0.59, -0.28), (0.61, -0.11)),
            ((0.01, -0.44), (0, 0.06)),
            ((0, 0.06), (0.49, 0.22)),
            ((0, 0.06), (0.46, -0.25)),
            ((0, 0.44), (0.46, 0.22)),
            ((0, 0.44), (0, 0.06)),
            ((0.43, -0.24), (0.46, 0.22)),
            ((0.5, 0.09), (0.5, 0.31)),
        ]:
            stroke(a, b)
        stroke((1.0, 0), (2.7, 0), 0.17)
        for sign in (-1, 1):
            stroke((2.75, 0), (2.03, 0.42 * sign), 0.17)

    for d in (
        83,
        231,
        662,
        1269,
        1672,
        1786,
        2111,
        2654,
        3032,
        3311,
        3545,
        3861,
        4162,
        4690,
        5126,
        5685,
        6245,
        6781,
        7331,
        7844,
        8130,
        8426,
        8980,
        9356,
        9946,
        10224,
    ):
        for direction in (-1, 1):
            stencil(
                Site(
                    art,
                    k.road.pos(d + direction * 1.25, direction * 1.46),
                    heading(d) + (math.pi if direction > 0 else 0),
                )
            )
    for d, label in (
        (94, "4000 N"),
        (1797, "3200 N"),
        (3554, "1600 N"),
        (5694, "1200 N"),
        (7856, "1000 N"),
        (9956, "600 N"),
    ):
        a = heading(d)
        words(art, label, k.road.pos(d, -1.51, 0.03), (sin(a), -cos(a), 0), (cos(a), sin(a), 0), 0.82, 2.4, WHITE)
        s = Site(art, k.road.pos(d + 1.08), a)
        s.panel(WHITE, (0, -3, 0.027), (0.14, -3, 0.027), (0.14, -0.05, 0.027), (0, -0.05, 0.027))


def lamp(s):
    s.shade(0.14, -0.09, 0.41, 0.24, 0x525936)
    s.round((0, 0, -0.1), 0.18, 0.14, 0.56, GLASS, 8)
    s.round((0, 0, 0.46), 0.09, 0.058, 3.72, 0x356660, 8)
    s.round((0, 0, 4.14), 0.1, 0.22, 0.21, 0x478579)
    for h, r, r1 in ((4.35, 0.17, 0.32), (4.52, 0.32, 0.32), (4.68, 0.32, 0.16), (4.84, 0.16, 0)):
        s.round((0, 0, h), r, r1, 0.17 if h < 4.8 else 0.04, WHITE)


def tent(s):
    s.shade(0.3, -0.52, 2.52, 1.73, 0x596736)
    for i in (-1, 1):
        for j in (-1, 1):
            s.rod((i * 2, j * 1.55, 0), (i * 2, j * 1.55, 2.4), 0.065, WHITE)
        s.box((0, 1.54 * i, 2.13), (4.2, 0.12, 0.3), RED)
        s.box((2 * i, 0, 2.13), (0.1, 3.1, 0.3), RED)
        s.panel(NAVY, (-2.12, 1.62 * i, 2.43), (2.12, 1.62 * i, 2.43), (0.68, 0, 3.63), (-0.68, 0, 3.63))
        s.panel(BLUE, (2.12 * i, -1.62, 2.43), (2.12 * i, 1.62, 2.43), (0.68 * i, 0, 3.63))
        s.box((1.28 * i, 1, 0), (0.12, 0.64, 0.86), WHITE)
        s.box((0.88 * i, 1, 0.87), (0.52, 0.4, 0.43), BLUE)
        s.round((0.28 * i, 1, 0.87), 0.21, 0.21, 0.62, 0xFF631A)
        s.round((0.28 * i, 1, 1.49), 0.23, 0.23, 0.08, WHITE, 10, True)
    s.box((0, 1, 0.82), (3.36, 0.85, 0.09), NAVY)
    s.child(0, 0, 0, math.pi).label("WATER", (0, -1.62, 2.19), 0.32, 2.6)


def park(site, rng):
    for d in range(15, 10550, 46):
        if (
            min(abs(d - a) for a in (80, 1780, 3540, 5680, 7840, 9940)) > 9
            and not 1690 < d < 1810
            and not 5615 < d < 5700
        ):
            lamp(site(d, -5.02))
    for d in (89, 147, 1794, 3560, 5701, 7848, 9975):
        s = site(d, -5.3)
        s.shade(0.21, -0.06, 1.83, 0.6, 0x525B38)
        for u in (-1, 1):
            s.box((u, 0, -0.03), (0.4, 0.53, 0.39), 0x817462)
        s.box((0, 0, 0.35), (2.92, 0.67, 0.16), 0xE5CFAD)
    for d, text in (
        (101, "LINCOLN PARK"),
        (1740, "BELMONT HARBOR"),
        (3512, "NORTH AVE"),
        (5661, "LAKEFRONT"),
        (7822, "OAK ST BEACH"),
        (9890, "NAVY PIER"),
    ):
        s = site(d, -6.35 if d in (1740, 5661) else -4.93).child(0, 0, 0, -1.32)
        s.round((0, 0, -0.12), 0.07, 0.065, 2.32, 0x384F4C)
        s.box((0, 0, 1.48), (2.29, 0.15, 0.79), WHITE)
        s.box((0, -0.077, 1.515), (2.22, 0.025, 0.72), 0x005B55)
        s.label(text, (0, -0.096, 1.87), 0.23, 2.05)
        s.label("LAKEFRONT TRAIL", (0, -0.096, 1.62), 0.14, 1.85)
    for d in (116, 1714, 3567, 7871):
        tent(site(d, -6.43))
    for centre in (80, 1695, 1780, 1850, 3500, 3540, 3620, 5650, 5720, 7780, 7840, 7900, 9910, 9980):
        for n in range(6):
            s = site(centre + n * 9 + rng.uniform(-3, 3), -rng.uniform(9.1, 14.3))
            s.shade(0.16, -0.39, 2.91, 2.49, 0x526A2E, 0.044)
            s.shade(0.09, 0, 1.54, 1.24, 0x453F23, 0.071)
            s.round((0, 0, -0.27), 0.21, 0.12, 4.42, 0x573C26, 7)
            for j in range(5):
                a = tau * j / 5
                u, v = cos(a) * 1.38, sin(a) * 1.38
                s.rod((0, 0, 2.92), (u, v, 4.75), 0.12, 0x563E2B)
                shade = rng.choice((0x638933, 0x7C993D, 0x617D33, 0x638541))
                rise = rng.uniform(-0.46, 1.13)
                r = 1.87 + 0.21 * math.cos(centre + j * 2.17)
                s.round((u, v, 3.91 + rise), 0.52, r, 1.29, 0x365326, 7)
                s.round((u, v, 5.2 + rise), r, r * 0.78, 1.58, shade, 7)
                s.round((u, v, 6.78 + rise), r * 0.78, 0.41, 1.45, 0x7B9B39, 7, True)
                s.round((u * 1.75, v * 1.75, 4.51 + rise), 0.21, 1.09, 0.79, 0x476520, 6)
                s.round((u * 1.75, v * 1.75, 5.3 + rise), 1.09, 0.15, 1.32, shade, 6, True)


def garden(site, rng):
    for d in (84, 96, 127, 163, 1679, 1819, 3521, 3597, 5710, 7859, 7892, 9960):
        s = site(d, -6.31)
        s.shade(0, 0, 3.69, 1.19, 0x56452A, 0.032)
        for i in range(14):
            u = rng.uniform(-2.61, 2.61)
            v = rng.uniform(-0.47, 0.47)
            h = rng.uniform(0.31, 0.62)
            s.round((u, v, 0.04), 0.175, 0.32, h * 0.6, 0x517525, 6)
            s.round((u, v, 0.04 + h * 0.6), 0.32, 0.08, h * 0.4, 0x829B38, 6, True)
            for j in range(3):
                s.round(
                    (u + 0.13 * cos(2 * j), v + 0.11 * sin(2 * j), h),
                    0.102,
                    0.065,
                    0.11,
                    (SUN, WHITE, 0xB06892)[i % 3],
                    5,
                    True,
                )
        for side in (-1, 1):
            s.round((side * 2.9, 0, -0.13), 0.57, 0.36, 0.64, 0xB29F88, 6, True)


def ladders(site, water):
    for d in (*range(5630, 5845, 27), *range(9710, 10170, 61), *range(330, 1540, 103), *range(4650, 5510, 117)):
        s = site(d, 13.6, water)
        for u in (-0.37, 0.37):
            s.rod((u, -0.44, 0.15), (u, -0.44, 0.83), 0.076, 0xC6944E)
            s.rod((u, 0.12, -0.56), (u, 0.12, 0.83), 0.069, 0xCF4128)
            for j in range(8):

                def arc(n, u=u):
                    a = n * math.pi / 8
                    return (u, -0.16 - 0.28 * cos(a), 0.83 + 0.28 * sin(a))

                s.rod(arc(j), arc(j + 1), 0.073, 0xED5733)
        for z in (-0.4, -0.11, 0.17):
            s.rod((-0.37, 0.12, z), (0.37, 0.12, z), 0.05, SILVER)
    # Sheet piling folds along the wet apron. Keep each ladder bay open.
    for d in range(5570, 5860):
        for f in (0.16, 0.65):
            if min(abs(d + f - q) for q in range(5630, 5845, 27)) > 0.68:
                s = site(d + f, 13.62, water)
                s.box((0, 0, -0.23), (0.2, 0.16, 0.41), 0x634332)
        if d % 4 == 0:
            s = site(d, 6.65, water)
            top = site(d, 0).origin[2]
            for j in range(4):
                z = (top - water) * (4 - j) * 0.2 + 0.18 * (j + 1) * 0.2
                s.panel(
                    0x706D65,
                    (-0.02, 1.25 * j, z + 0.015),
                    (0.02, 1.25 * j, z + 0.015),
                    (0.02, 1.25 * (j + 1), z + 0.015),
                    (-0.02, 1.25 * (j + 1), z + 0.015),
                )
    for d in range(5703, 5748):
        if d % 11:
            site(d, 29.6, water).round((0, 0, -0.23), 0.22, 0.22, 0.54 + sin(d) * 0.12, 0x574137, 8, True)


def yacht(s, canvas):
    # Bow at +u. Fine stays to the chainplates, canvas folded along the boom.
    sections = [(-3.25, 0.83, 0.66), (-1.5, 1.12, 0.61), (0.4, 1.1, 0.62), (2.2, 0.73, 0.72), (3.55, 0.026, 0.9)]
    for (u, r, h), (v, t, g) in pairwise(sections):
        for side in (-1, 1):
            a, b = side * r, side * t
            s.panel(0xDBE7E6, (u, 0.72 * a, -0.13), (v, 0.72 * b, -0.13), (v, b, g), (u, a, h))
            s.panel(0x185978, (u, 0.69 * a, 0.018), (u, a * 1.1, 0.018), (v, b * 1.1, 0.018), (v, b * 0.69, 0.018))
            s.rod((u, a, h), (v, b, g), 0.098, NAVY)
        s.panel(WHITE, (u, r, h), (u, -r, h), (v, -t, g), (v, t, g))
    s.box((-3.24, 0, -0.11), (0.08, 1.64, 0.74), WHITE)
    s.box((0, 0, 0.61), (3.46, 1.55, 0.58), WHITE)
    for side in (-1, 1):
        s.box((-0.12, side * 0.79, 0.79), (2.68, 0.025, 0.25), GLASS)
        s.rod((0.52, 0, 9.77), (0.29, side * 1.1, 0.65), 0.021, SILVER)
        for u in (-2, 1.4):
            s.round((u, side * 1.12, 0.23), 0.093, 0.1, 0.5, WHITE, 6)
    s.rod((0.52, 0, 1), (0.52, 0, 9.83), 0.081, SILVER)
    s.rod((0.52, 0, 9.62), (3.46, 0, 0.91), 0.024, WHITE)
    s.rod((0.52, 0, 9.71), (-3.21, 0, 0.66), 0.024, SILVER)
    s.rod((0.54, 0, 1.86), (-2.48, 0, 1.86), 0.22, canvas)
    s.rod((0.54, -0.84, 5.56), (0.54, 0.84, 5.56), 0.06, WHITE)
    s.box((-1.08, 0, 1.19), (1.03, 1.62, 0.38), canvas)


def belmont(site, rng, water):
    for d in (1718, 1786, 1854):
        s = site(d, 32.5, water)
        for j in range(8):
            a = j * tau / 8

            def point(r, angle, h):
                return (r * cos(angle), r * sin(angle), h)

            b = a + tau / 8
            for r in (10.3, 13.05):
                s.panel(0x715846, point(r, a, 0.03), point(r, b, 0.03), point(r, b, 0.46), point(r, a, 0.46))
            s.panel(
                0xB9A482, point(10.3, a, 0.46), point(13.05, a, 0.46), point(13.05, b, 0.46), point(10.3, b, 0.46)
            )
            arm = s.child(0, 0, 0, a)
            arm.box((15.47, 0, 0.055), (6.45, 0.96, 0.42), 0xAA987E)
            arm.box((12.88, 0, 0.48), (0.38, 0.46, 0.71), WHITE)
            arm.box((12.88, 0, 1.19), (0.46, 0.48, 0.09), BLUE)
            for side in (-1, 1):
                if (d + j * 3 + side) % 11 == 0:
                    continue
                boat = arm.child(15.12, side * 1.91, 0, rng.uniform(-0.024, 0.024))
                yacht(boat, rng.choice((NAVY, BLUE, 0x397073, 0xB4A38A, 0x902C2E)))
                arm.rod((18.54, 0.46 * side, 0.49), (18.51, side * 1.91, 0.86), 0.033, WHITE)
    # Moored boats stop short of the marked fairway. Two hook-shaped moles protect it.
    for start, end in ((1510, 1850), (1895, 2051)):
        for d in range(start, end, 12):
            off = 91 - 14 * math.exp(-(((d - 1872) / 38) ** 2))
            s = site(d, off, water)
            s.box((0, 0, -0.4), (14, 16, 1.86), 0x9D977B)
            s.box((0, 0, 1.46), (14, 14, 0.06), 0x749053)
            if (d // 12) % 3:
                s.round((0, 0, 1.5), 0.23, 0.1, 4, 0x523524)
                s.round((0, 0, 3.4), 3, 1, 4.52, 0x537937, 7, True)
    for d, tone in ((1852, 0x27795C), (1890, RED)):
        s = site(d, 81, water)
        s.round((0, 0, 0), 1.49, 0.77, 5.4, WHITE)
        s.round((0, 0, 5.4), 0.94, 0.78, 1.29, tone, 10, True)
    for d in range(1582, 1998, 18):
        s = site(d, 55, water)
        s.round((0, 0, -0.07), 0.23, 0.15, 0.47, RED, 7, True)
    for d in range(1610, 1980, 5):
        s = site(d, 6.57)
        if min(abs(d - v) for v in (1717, 1785, 1853)) < 5:
            continue
        for h in (0.3, 1.08):
            s.rod((-2.5, 0, h), (2.5, 0, h), 0.056, 0x142E39)
        for i in range(14):
            s.rod((-2.5 + i * 0.36, 0, 0.15), (-2.5 + i * 0.36, 0, 1.06), 0.036 if i else 0.1, 0x142E39)


def beach_house(s):
    s.shade(0.5, -1.37, 24.5, 7.03, 0xCBB183, 0.11)
    # Two hulls carry the deck either side of a clear path through the building.
    bow = [(-4, -6), (-13, -6), (-17, -5.65), (-20.2, -4.42), (-23.3, -2.25), (-25, 0)]
    stern = [(4, -6), (17, -6), (20, -5.46), (21.7, -3.54), (22.4, 0)]
    for plan in (bow, stern):
        plan = plan + [(u, -v) for u, v in plan[-2::-1]]
        for a, b in zip(plan, plan[1:] + plan[:1]):
            for lo, hi, tone in ((-0.44, 0.38, BLUE), (0.38, 3.45, WHITE), (3.45, 3.67, NAVY)):
                s.panel(tone, (*a, lo), (*b, lo), (*b, hi), (*a, hi))
            if a[0] == b[0]:
                continue
            for z in (3.98, 4.35, 4.8):
                s.rod((*a, z), (*b, z), 0.058, BLUE)
            count = math.ceil(math.dist(a, b) / 1.25)
            for i in range(count):
                u = a[0] + (b[0] - a[0]) * i / count
                v = a[1] + (b[1] - a[1]) * i / count
                s.round((u, v, 3.66), 0.042, 0.042, 1.15, BLUE, 6)
        s.panel(0xDECFB5, *[(*a, 3.66) for a in plan])
    s.box((0, 0, 3.28), (8.04, 12, 0.39), NAVY)
    s.panel(GLASS, (-4, -6, 3.27), (-4, 6, 3.27), (4, 6, 3.27), (4, -6, 3.27))
    for side in (-1, 1):
        for u in (-14, -11.5, -9, -6.5, 6.5, 9, 11.5, 14, 16.5):
            for r, depth, c in ((0.64, 6.025, BLUE), (0.52, 6.062, GLASS), (0.4, 6.08, 0x568897)):
                s.panel(
                    c, *[(u + r * cos(j * tau / 16), side * depth, 1.9 + r * sin(j * tau / 16)) for j in range(16)]
                )
        for u in (-3.2, 3.2):
            s.round((u, side * 5.51, -0.31), 0.32, 0.32, 3.62, WHITE, 12)
        for h in (3.98, 4.35, 4.8):
            s.rod((-4, 6 * side, h), (4, 6 * side, h), 0.063, BLUE)
        for u in (-3, -1, 1, 3):
            s.rod((u, 6 * side, 3.66), (u, 6 * side, 4.8), 0.077, BLUE)

        # The stair enclosures are tapered white stacks with black collars.
        centre = side * 8
        for h, r, t, rise, c in (
            (3.6, 3, 2.87, 3.82, WHITE),
            (7.42, 2.87, 2.8, 1.12, 0x18222D),
            (8.54, 2.8, 2.79, 0.34, WHITE),
            (8.88, 2.82, 2.82, 0.18, GLASS),
        ):
            s.round((centre, 0, h), r, t, rise, c, 24, True)
        for i in range(7):
            u = centre + i * 0.51 - 1.53
            s.box((u, -2.89 + 0.15 * abs(i - 3), 5.16), (0.26, 0.17, 1.06), NAVY)
        s.round((side * 16.9, 0, 3.59), 0.09, 0.055, 6.74, NAVY)
        s.panel(RED, (side * 16.9, 0, 10.23), (side * 16.9 - 1.34, 0.11, 9.94), (side * 16.9, 0, 9.46))
        for u in range(-6, 7, 3):
            s.round((u, side * 4.52, 3.66), 0.073, 0.073, 2.86, BLUE, 7)
            s.round((u, side * 3.46, 3.66), 0.056, 0.056, 0.92, SILVER, 6)
            s.round((u, side * 3.46, 4.58), 0.63, 0.63, 0.064, WHITE, 10, True)
            for i in (-1, 1):
                person(s.child(u + i * 0.77, side * 3.36, 4.12), AQUA if u * i > 0 else RED)
        for i in range(21):
            u = -6.3 + i * 0.6
            s.panel(
                WHITE if i % 2 else 0x2691A9,
                (u, side * 4.98, 6.5),
                (u + 0.6, side * 4.98, 6.5),
                (u + 0.6, 0, 7.4),
                (u, 0, 7.4),
            )
    s.label("NORTH AVENUE", (-11, -6.025, 2.69), 0.87, 10, NAVY)
    s.label("BEACH HOUSE", (11, -6.025, 2.69), 0.87, 10, NAVY)
    # Louvred ventilation on the north end.
    s.box((-15, 0, 3.67), (5.7, 6.1, 1.83), WHITE)
    s.box((-15, 0, 5.5), (6.03, 6.5, 0.22), BLUE)
    for i in range(6):
        s.box((-17.9, 0, 4 + i * 0.21), (0.12, 4.88, 0.124), NAVY)


def person(s, shirt):
    skin = 0xB97046
    s.round((0, 0, 0), 0.17, 0.22, 0.53, shirt, 8)
    s.round((0, 0, 0.53), 0.11, 0.126, 0.24, skin, 8)
    s.round((0, 0, 0.73), 0.13, 0.086, 0.11, 0x332B28, 8, True)
    for i in (-1, 1):
        s.rod((0.19 * i, 0, 0.46), (0.25 * i, 0.13, 0.14), 0.093, skin)
        s.rod((0.25 * i, 0.13, 0.14), (0.12 * i, 0.4, 0.16), 0.079, skin)
        s.rod((i * 0.1, 0, 0.04), (i * 0.12, 0.43, -0.02), 0.14, NAVY)
        s.rod((i * 0.12, 0.43, -0.02), (i * 0.13, 0.49, -0.36), 0.097, skin)
        s.box((i * 0.13, 0.55, -0.41), (0.12, 0.23, 0.085), WHITE)


def lifeguard(s):
    s.shade(0.36, -0.22, 1.22, 0.9, 0xC8AD74)
    for i in (-1, 1):
        for j in (-1, 1):
            s.rod((i * 0.93, j * 0.81, -0.18), (i * 0.56, j * 0.51, 2.78), 0.093, WHITE)
            s.rod((i * 0.89, j * 0.77, 0.12), (i * 0.58, -j * 0.54, 2.36), 0.081, WHITE)
            s.rod((i * 0.88, j * 0.73, 0.42), (-i * 0.57, j * 0.53, 2.33), 0.062, WHITE)
        for z in (2.45, 3.11):
            s.rod((-0.74, i * 0.65, z), (0.74, i * 0.65, z), 0.077, WHITE)
    s.box((0, 0, 2.35), (1.62, 1.36, 0.13), WHITE)
    s.box((0, -0.68, 2.64), (1.34, 0.06, 0.4), BLUE)
    s.label("LIFEGUARD", (0, -0.72, 2.74), 0.27, 1.22)
    for j in range(6):
        x = -0.95 + j * 0.062
        s.rod((x, -0.48, 0.29 + j * 0.36), (x, 0.48, 0.29 + j * 0.36), 0.097, WHITE)
    s.round((0.62, 0.48, 2.46), 0.041, 0.041, 2.22, NAVY, 6)
    for i in range(5):
        z = 3.91 + i * 0.134
        s.panel(
            WHITE if i % 2 == 0 else AQUA,
            (0.62, 0.48, z),
            (-0.44, 0.64, z + 0.04),
            (-0.44, 0.64, z + 0.174),
            (0.62, 0.48, z + 0.134),
        )
    for i in range(4):
        u = 0.42 - i * 0.2
        s.panel(RED, (u - 0.062, 0.47, 4.27), (u, 0.47, 4.34), (u + 0.062, 0.47, 4.27), (u, 0.47, 4.2))
    person(s.child(0, 0, 2.48), RED)


def court(s, tape, near):
    # Eight by sixteen metres, with a sag to the centre of the top tape.
    for side in (-1, 1):
        s.round((0, side * 4.56, -0.18), 0.061, 0.061, 2.98, WHITE, 8, True)
        s.rod((0, side * 4.56, 2.55), (0, side * 5.57, 0), 0.024, GLASS)
        s.rod((-8, side * 4, 0.021), (8, side * 4, 0.021), 0.038, NAVY)
        s.rod((8 * side, -4, 0.021), (8 * side, 4, 0.021), 0.038, NAVY)
        for z in (2.36, 1.43):
            s.rod((0, 0, z), (0, 4.56 * side, z + 0.064), 0.09, tape)
    if near:
        for i in range(-42, 43):
            s.rod((0, i * 0.1, 1.46), (0, i * 0.1, 2.36), 0.011, GLASS)
        for i in range(9):
            s.rod((0, -4.2, 1.55 + i * 0.093), (0, 4.2, 1.55 + i * 0.093), 0.011, GLASS)
    s.box((0.38, -4.81, -0.07), (0.62, 0.44, 0.45), BLUE)
    s.box((0.38, -4.81, 0.38), (0.63, 0.46, 0.072), WHITE)


def parasol(s, tone):
    s.shade(0.69, -0.86, 1.61, 1.21, 0xBEA979)
    s.round((0, 0, -0.13), 0.04, 0.035, 2.55, WHITE, 6)
    for j in range(10):
        a, b = j * tau / 10, (j + 1) * tau / 10
        c = WHITE if j % 5 == 2 else tone
        r = 1.51
        s.panel(c, (0, 0, 2.63), (r * cos(a), r * sin(a), 2.03), (r * cos(b), r * sin(b), 2.03))
        s.panel(
            c,
            (r * cos(a), r * sin(a), 1.9),
            (r * cos(a), r * sin(a), 2.04),
            (r * cos(b), r * sin(b), 2.04),
            (r * cos(b), r * sin(b), 1.9),
        )


def recliner(s):
    for i in (-1, 1):
        s.rod((i * 0.35, -0.61, -0.1), (i * 0.35, -0.61, 0.36), 0.059, WHITE)
        s.rod((i * 0.35, 0.76, -0.1), (i * 0.35, 0.76, 0.34), 0.059, WHITE)
        s.rod((i * 0.35, -0.5, 0.3), (i * 0.35, -0.89, 1.04), 0.067, WHITE)
    s.box((0, 0.21, 0.28), (0.76, 1.49, 0.079), WHITE)
    for j in range(6):
        s.box((0, -0.53 - 0.066 * j, 0.38 + j * 0.117), (0.74, 0.09, 0.09), WHITE)


def palm(s):
    s.shade(0.15, -0.15, 0.72, 0.52, 0xB39363)
    s.rod((0, 0, -0.22), (0.33, 0.12, 4.6), 0.26, 0x93633B)
    for j in range(15):
        a = j * tau / 15

        def leaf(r, v, z, a=a):
            return (0.33 + r * cos(a) - v * sin(a), 0.12 + r * sin(a) + v * cos(a), z)

        tip = leaf(2.95 - j % 3 * 0.37, 0, 3.51 + j % 3 * 0.82)
        mid = leaf(1.44, 0, 5.1 + j % 3 * 0.31)
        for v in (-0.41, 0.41):
            edge = leaf(1.41, v, 4.75 + j % 3 * 0.31)
            s.panel(0x5B8B36 if v < 0 else 0x74983F, (0.33, 0.12, 4.6), mid, edge)
            s.panel(0x468339 if v < 0 else 0x669647, mid, edge, tip)
            s.panel(0x477B37, edge, mid, (0.33, 0.12, 4.6))
            s.panel(0x3D6731, tip, edge, mid)


def gazebo(s):
    s.shade(0.73, -0.99, 5.31, 4.7, 0xC1A679)
    mint = 0x6FBEB0
    s.round((0, 0, -0.16), 4.73, 4.73, 0.44, 0xB9AC8D, 8, True)
    s.round((0, 0, 3.61), 5.16, 5.16, 0.28, WHITE, 8)
    s.round((0, 0, 3.89), 5.34, 1.43, 1.69, 0x409286, 8)
    s.round((0, 0, 5.58), 1.43, 1.43, 0.53, WHITE, 8)
    s.round((0, 0, 6.11), 1.72, 0, 1.12, 0x39968B, 8)
    for i in range(8):
        a = i * tau / 8
        s.rod((5.35 * cos(a), 5.35 * sin(a), 3.91), (1.4 * cos(a), 1.4 * sin(a), 5.62), 0.065, WHITE)
        s.round((4.58 * cos(a), 4.58 * sin(a), 0.23), 0.16, 0.15, 3.5, WHITE, 8)
        b = s.child(0, 0, 0, a + tau / 16)
        if i not in (2, 6):
            b.box((4.21, 0, 0.29), (0.12, 3.5, 1.14), mint)
            b.box((4.21, 0, 1.43), (0.24, 3.56, 0.08), WHITE)
            for n in range(11):
                x = -1.69 + 0.25 * n
                b.rod((4.29, x, 0.31), (4.29, x + 0.9, 1.41), 0.04, WHITE)
                b.rod((4.29, x, 1.41), (4.29, x + 0.9, 0.31), 0.04, WHITE)
        for j in (-1, 1):
            b.rod((4.2, 1.65 * j, 2.76), (4.2, 0.81 * j, 3.64), 0.094, mint)
        b.round((4.27, 0, 2.53), 0.24, 0.38, 0.33, 0xA34E30, 8)
        b.round((4.27, 0, 2.86), 0.39, 0.2, 0.36, 0x59913A, 8, True)
        b.rod((4.27, 0, 3.21), (4.27, 0, 3.64), 0.046, GLASS)


def oak_street(site):
    gazebo(site(7871, 16.4))
    for d in (7857, 7862, 7879, 7908, 7923, 7941):
        palm(site(d, 19.72 if d % 2 else 11))
    for d in (*range(7851, 7864, 4), *range(7884, 7919, 4)):
        s = site(d, 9.14)
        s.box((0, 0, -0.18), (4.24, 0.32, 1.78), NAVY)
        s.rod((-2.14, 0, 2.31), (2.14, 0, 2.31), 0.078, WHITE)
        s.rod((-2.09, 0, 1.6), (-2.09, 0, 2.34), 0.073, WHITE)
        # Original sunset, wind and wave chevrons on the path-facing wall.
        for j in range(8):
            x = j * 0.52 - 2.08
            z = 1.13 + 0.18 * cos(j * 0.88)
            s.panel(
                (RED, SUN, AQUA, WHITE)[j % 4],
                (x, -0.21, z),
                (x + 0.21, -0.21, 0.26),
                (x + 0.52, -0.21, 1.51),
                (x, -0.21, 1.51),
            )
            s.panel(
                (0x218DB2, 0x2AD6D0)[j % 2],
                (x, -0.23, 0.03),
                (x + 0.52, -0.23, 0.03),
                (x + 0.2, -0.23, 0.53 + 0.28 * sin(j)),
            )
    for d in (7847, 7854, 7862, 7882, 7892, 7901, 7917, 7928, 7934, 7944, 7960):
        s = site(d, 14.27 if d < 7856 or d > 7880 else 24.34)
        parasol(s, AQUA)
        for u in (-1, 1):
            recliner(s.child(u, 0.36))
        if d % 2 == 0:
            person(s.child(1, 0.11, 0.36), RED)
    for d in (7838, 7904, 7974):
        lifeguard(site(d, 22.44))


def waterfront(k, art, heading, water):
    def site(d, off, datum=None):
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y) if datum is None else datum
        return Site(art, (x, y, z), heading(d))

    park(site, k.rng)
    ladders(site, water)
    belmont(site, k.rng, water)
    beach_house(site(3580, 21))
    court(site(3550, 16.3), 0xFF7A14, True)
    for d in (3428, 3449, 3470, 3491, 3512, 3620, 3641, 3662, 3683, 3704):
        court(site(d, 15.56), SUN if d % 2 else RED, False)
    for d in (3524, 3562, 3609, 3675):
        lifeguard(site(d, 9.12))
    for d in (*range(3120, 3400, 24), *range(3720, 3990, 32), *range(7480, 7800, 28), *range(8000, 8190, 27)):
        s = site(d, k.rng.uniform(12, 22))
        parasol(s, k.rng.choice((AQUA, SUN, RED, BLUE)))
        recliner(s.child(1, 0))
    for d in (3574, 3588, 3603):
        parasol(site(d, 10.43), BLUE)
    for d in (5650, 5679, 5688, 5693, 5700, 5716, 5738, 5761, 5802, 5885, 9210, 9690, 9974):
        z = site(d, 0).origin[2] + 0.055
        for i in range(2 if d % 3 else 1):
            j = 1 + d % 4
            h = z - (z - water - 0.18) * j / 5
            s = site(d + i * 0.86, 6.65 + 1.25 * j - 0.26, h)
            person(s, k.rng.choice((RED, AQUA, NAVY, SUN)))
            s.box((0, -0.19, 0.002), (0.8, 0.87, 0.028), 0x4D87A4 if i else WHITE)
    oak_street(site)
    garden(site, k.rng)
