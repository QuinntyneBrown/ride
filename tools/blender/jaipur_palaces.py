"""Painted gates, bazaar verandas and the stepped oriels of Hawa Mahal."""

import itertools
import math

from worldkit import lin

OCHRE = 0xEC8958
ROSE = 0xCC5945
LIME = 0xFFF1C4
SHADOW = 0x4F2B2C
LIGHT = 0xFFCD91
PLUM = 0x822F32
WOOD = 0x733B2D
GOLD = 0xECA430


class Front:
    """Horizontal distance along the facade, depth towards the street, height above the plinth."""

    def __init__(self, art, centre, angle):
        self.art, self.centre, self.angle = art, centre, angle
        self.c, self.s = math.cos(angle), math.sin(angle)

    def point(self, u, v, z):
        x, y, base = self.centre
        return x + u * self.c - v * self.s, y + u * self.s + v * self.c, base + z

    def box(self, u, v, z, w, depth, h, colour):
        self.art.box(self.point(u, v, z), (w, depth, h), self.angle, lin(colour))

    def face(self, coords, colour):
        self.art.face([self.point(*p) for p in coords], [lin(colour)] * len(coords))

    def panel(self, u, v, z, w, h, colour):
        """One painted quad. Projecting stone and lintels are separate geometry."""
        a, b = u - w / 2, u + w / 2
        self.face(((a, v, z), (a, v, z + h), (b, v, z + h), (b, v, z)), colour)

    def band(self, points, v, colour):
        for a, b in itertools.pairwise(points):
            self.face(
                ((a[0], v, a[1]), (a[2], v, a[3]), (b[2], v, b[3]), (b[0], v, b[1])),
                colour,
            )

    def arch(self, u, v, z, r, rise, thickness, colour, steps=14, lobes=5):
        points = []
        for i in range(steps + 1):
            a = math.pi * (1 - i / steps)
            scallop = 1 - 0.075 * abs(math.sin(lobes * a))
            x, y = math.cos(a) * scallop, math.sin(a) * scallop
            points.append(
                (
                    u + r * x,
                    z + rise * y,
                    u + (r + thickness) * x,
                    z + (rise + thickness) * y,
                )
            )
        self.band(points, v, colour)

    def flower(self, u, v, z, r, colour):
        for i in range(8):
            a = i * math.pi / 4
            x, y = math.cos(a) * r, math.sin(a) * r
            self.face(
                (
                    (u, v, z),
                    (u + 0.52 * x - 0.18 * y, v, z + 0.52 * y + 0.18 * x),
                    (u + x, v, z + y),
                    (u + 0.52 * x + 0.18 * y, v, z + 0.52 * y - 0.18 * x),
                ),
                colour,
            )
        self.panel(u, v + 0.01, z - 0.10 * r, 0.2 * r, 0.2 * r, GOLD)

    def tube(self, u, v, z, r0, r1, h, dark, top, n=10):
        self.art.tube(self.point(u, v, z), r0, r1, h, lin(dark), lin(top), n, lin(top))

    def pavilion(self, u, v, z, radius):
        def post(dx, dy):
            self.box(
                u + dx * radius,
                v + dy * radius,
                z,
                0.15 * radius,
                0.15 * radius,
                radius,
                LIME,
            )

        for a in (-0.64, 0.64):
            for b in (-0.64, 0.64):
                post(a, b)
        self.box(
            u, v, z - 0.04 * radius, 1.75 * radius, 1.75 * radius, 0.12 * radius, ROSE
        )
        self.box(u, v, z + radius, 2 * radius, 2 * radius, 0.14 * radius, ROSE)
        self.box(
            u, v, z + 1.14 * radius, 2.15 * radius, 2.15 * radius, 0.10 * radius, LIME
        )
        for bottom, r0, r1, h in (
            (1.24, 0.82, 0.99, 0.2),
            (1.44, 0.99, 0.85, 0.35),
            (1.79, 0.85, 0.44, 0.29),
            (2.08, 0.44, 0.09, 0.18),
        ):
            self.tube(
                u,
                v,
                z + radius * bottom,
                radius * r0,
                radius * r1,
                radius * h,
                ROSE,
                LIGHT,
            )
        self.tube(
            u,
            v,
            z + 2.26 * radius,
            0.13 * radius,
            0.018 * radius,
            0.42 * radius,
            GOLD,
            LIME,
            6,
        )

    def window(self, u, v, z, w, h, shutter=SHADOW):
        """Lime plaster around a deep shutter. All heights relative to the sill."""
        self.panel(u, v, z, w, h, PLUM)
        self.panel(u, v + 0.02, z + 0.04, w * 0.83, h * 0.88, shutter)
        for s in (-1, 1):
            self.panel(u + s * w * 0.47, v + 0.035, z, 0.075 * w, h * 0.72, LIME)
        self.arch(u, v + 0.04, z + 0.69 * h, 0.45 * w, 0.32 * h, w * 0.075, LIME, 10)
        self.panel(u, v + 0.06, z, 0.058 * w, h * 0.88, LIGHT)
        self.box(u, v, z - 0.06, w * 1.17, 0.32, 0.12, LIME)


def oriel(f, u, z, width, h, wide, upper, green):
    """Three sides project from the wall. Outer lights stay in the angled cheeks."""
    r = width * 0.49
    v = 1.02 if wide else 1.34
    face_width = width * (0.77 if wide else 0.47)
    flat = face_width / 2
    top = z + h
    f.panel(u, v, z, face_width, h, OCHRE if wide else ROSE)
    for s in (-1, 1):
        x = u + s * flat
        far = u + s * r
        f.face(
            ((far, 0, z), (x, v, z), (x, v, top), (far, 0, top)),
            ROSE if s < 0 else 0xB6503E,
        )
        for a, b, ink in ((0.1, 0.9, LIGHT), (0.19, 0.81, WOOD), (0.38, 0.62, LIME)):
            u0, u1 = far + (x - far) * a, far + (x - far) * b
            f.face(
                (
                    (u0, v * a + 0.04, z + 0.24 * h),
                    (u1, v * b + 0.04, z + 0.24 * h),
                    (u1, v * b + 0.04, z + 0.69 * h),
                    (u0, v * a + 0.04, z + 0.69 * h),
                ),
                ink,
            )
        f.panel(x, v + 0.04, z, 0.085, h, LIME)
    f.box(u, v * 0.58, z - 0.09, width * 0.99, v * 1.27, 0.18, PLUM)
    f.box(u, v * 0.58, z + 0.09, width * 1.03, v * 1.38, 0.13, LIME)
    f.box(u, v * 0.7, top - 0.25, width, v, 0.16, PLUM)
    f.box(u, v * 0.7, top - 0.09, width * 1.06, v * 1.16, 0.13, LIGHT)
    # Thin lime fretwork resolves as a dark mesh backed by an occasional green shutter.
    lo = z + h * 0.29
    w = face_width * (0.66 if wide else 0.83)
    # The lowest openings are blind. Shadows deepen behind the screens above.
    tint = ROSE if z < 1 else (0x185647 if green else 0x36222C)
    f.window(u, v + 0.07, lo, w, h * 0.40, tint)
    for side in (-1, 1):
        f.panel(u + side * w * 0.23, v + 0.14, lo, w * 0.035, h * 0.37, LIGHT)
    for j in range(1, 4):
        f.panel(u, v + 0.145, lo + j * 0.085 * h, w * 0.95, 0.047, LIGHT)
    f.panel(u, v + 0.04, z + 0.22, face_width, 0.125 * h, LIGHT)
    for k in (-1, 0, 1) if wide else (0,):
        x = u + k * face_width * 0.28
        f.panel(x, v + 0.085, z + 0.29, face_width * 0.23, 0.08 * h, ROSE)
        f.flower(x, v + 0.12, z + 0.29 + 0.04 * h, min(0.15, face_width * 0.11), LIME)
    f.arch(u, v + 0.13, z + h * 0.62, flat * 0.93, h * 0.24, 0.09, LIME)
    if wide:
        # A broad curved sunshade over each central opening.
        f.arch(u, v + 0.21, z + 0.68 * h, flat, h * 0.21, 0.20, PLUM, 12, 0)
        f.arch(u, v + 0.22, z + 0.68 * h, flat, h * 0.21, 0.07, LIGHT, 12, 0)
    if not wide and not upper:
        # A domed chajja breaks the straight line of the window heads.
        for dz, radius, height in (
            (0, 0.56, 0.14),
            (0.14, 0.45, 0.27),
            (0.41, 0.29, 0.31),
        ):
            f.tube(u, v, top - 0.98 + dz, radius, radius * 0.55, height, ROSE, LIGHT, 8)
        f.tube(u, v, top - 0.25, 0.1, 0.025, 0.41, GOLD, LIGHT, 6)
    if upper:
        f.tube(u, 0.55, top, width * 0.45, width * 0.35, 0.33, OCHRE, LIGHT, 8)
        f.tube(u, 0.55, top + 0.33, width * 0.35, 0.10, width * 0.24, ROSE, LIGHT, 8)
        f.tube(u, 0.55, top + 0.33 + width * 0.24, 0.13, 0.023, 0.61, GOLD, LIME, 6)


def palace(f):
    # Real 06. Five broad central bays separated by paired polygonal drums.
    # Upper tiers step down to either side of the three central arches.
    f.box(0, -1.2, -0.5, 36, 6, 1.15, 0x9B5546)
    for j in range(3):
        f.box(0, 2.6 - j * 0.35, 0.02 + j * 0.19, 36 - j * 0.4, 0.79, 0.2, 0xD9A27B)
    for tier in range(5):
        floor = 0.65 + 4.34 * tier
        count = 5 if tier < 4 else 3
        w = 6.66 * count
        f.box(0, -2.38, floor, w, 4.84, 4.34, OCHRE)
        for i in range(count):
            x = (i - (count - 1) * 0.5) * 6.66
            h = 4.34
            if tier == 4:
                h += 1.38 - 0.68 * abs(i - 1)
                f.box(x, -2.38, floor + 4.32, 6.66, 4.82, h - 4.32, OCHRE)
            oriel(
                f,
                x,
                floor,
                3.51,
                h,
                True,
                tier == 4 or (tier == 3 and i in (0, 4)),
                (tier + i) % 4 == 1,
            )
            for side in (-1, 1):
                oriel(
                    f,
                    x + side * 2.55,
                    floor,
                    1.53,
                    h,
                    False,
                    tier == 4 or (tier == 3 and i in (0, 4)),
                    (i - tier + side) % 5 == 0,
                )
    for side in (-1, 1):
        # Off-centre corner chhatris, perforated parapets and a lower band of street shops.
        x = side * 20.5
        cap = 14.1 if side > 0 else 16.25
        f.box(x, -3.26, -0.65, 8, 4, cap + 0.65, ROSE if side < 0 else OCHRE)
        for z in (9.3, 12.1):
            for dx in (-2.4, -1.2, 0, 1.2, 2.4):
                for up in (0, 0.74):
                    f.panel(x + dx, -1.22, z + up, 0.43, 0.48, WOOD)
        f.box(x, -3.25, cap, 8.6, 4.7, 0.21, LIME)
        for i in range(9):
            u = x + (i - 4) * 0.88
            f.box(u, -1.24, cap + 0.2, 0.66, 0.45, 0.58, ROSE)
            f.box(u, -1.24, cap + 0.78, 0.26, 0.36, 0.35, LIME)
        f.pavilion(x + side * 1.8, -2.95, cap + 0.21, 1.75)
        for i in range(4):
            x = side * (18.42 + i * 3.4)
            f.box(x, -1, -0.9, 3.42, 2.65, 8.4, OCHRE)
            f.panel(x, 0.39, 0.06, 2.95, 3.4, SHADOW)
            f.window(x, 0.41, 4.3, 2.13, 2.16, PLUM)
            f.panel(x, 0.47, 6.84, 3.44, 0.19, LIME)
            for j in range(5):
                c = (GOLD, PLUM, 0x9B373B, ROSE, 0x24686A)[j]
                for h in range(5):
                    u = x + (j - 2) * 0.52
                    f.panel(u, 0.44, 0.41 + 0.22 * h, 0.48, 0.19, c if h % 3 else LIGHT)
            f.box(x, 0.59, 0.09, 2.82, 0.55, 0.39, WOOD)
            f.box(x, 0.72, 3.72, 3.42, 1.42, 0.31, LIGHT)
            for k in range(6):
                a = x + (k - 3) * 0.55
                f.face(
                    (
                        (a, 0.45, 3.32),
                        (a + 0.55, 0.45, 3.32),
                        (a + 0.55, 2.25, 2.55),
                        (a, 2.25, 2.55),
                    ),
                    LIGHT if k % 2 else PLUM,
                )
    # Join the palace forecourt to the pavement. Clay steps and low railings leave the view open.
    f.box(0, 6.3, -1.48, 56, 9, 1.44, 0xC48C6C)
    for u in range(-24, 25, 2):
        f.box(u, 10.5, -0.17, 0.09, 0.09, 1.15, 0x353B3C)
    for z in (0.25, 0.88):
        f.box(0, 10.5, z, 48, 0.12, 0.1, 0x353B3C)


def pointed(u, z, r, h, n=28):
    """Pointed opening with vertical jambs."""
    return [
        (u + r * t, z + h * math.sqrt(max(0, 1 - (0.22 + 0.78 * abs(t)) ** 2) / 0.9516))
        for t in (i * 2 / n - 1 for i in range(n + 1))
    ]


def through(f, u, z, r, h, top, depth, stone):
    # A continuous vaulted reveal joining the two elevations.
    curve = pointed(u, z, r, h)
    for (x, a), (y, b) in itertools.pairwise(curve):
        f.face(((x, depth, a), (y, depth, b), (y, -depth, b), (x, -depth, a)), WOOD)
        for s in (-1, 1):
            v = s * depth
            q = ((x, v, a), (x, v, top), (y, v, top), (y, v, b))
            f.face(q if s > 0 else q[::-1], stone)
    for offset, t, colour in (
        (0, 0.24, LIGHT),
        (0.24, 0.13, PLUM),
        (0.37, 0.15, LIME),
        (0.68, 0.09, LIME),
    ):
        inner = pointed(u, z, r + offset, h + offset)
        outer = pointed(u, z, r + offset + t, h + offset + t)
        f.band(
            [(x, y, a, b) for (x, y), (a, b) in zip(inner, outer)], depth + 0.06, colour
        )
        for s in (-1, 1):
            f.panel(u + s * (r + offset + t * 0.5), depth + 0.07, 0, t, z, colour)


def bouquet(f, u, v, z):
    """Paired lime stems rise from the painted urn on each jamb."""
    f.panel(u, v, z, 2.69, 4.93, LIME)
    f.panel(u, v + 0.02, z + 0.09, 2.47, 4.75, ROSE)
    f.panel(u, v + 0.05, z + 0.2, 1.13, 0.11, LIGHT)
    f.face(
        (
            (u - 0.3, v + 0.06, z + 0.3),
            (u - 0.59, v + 0.06, z + 0.98),
            (u + 0.59, v + 0.06, z + 0.98),
            (u + 0.3, v + 0.06, z + 0.3),
        ),
        LIME,
    )
    f.panel(u, v + 0.06, z + 0.91, 1.34, 0.14, LIGHT)
    f.panel(u, v + 0.07, z + 1, 0.085, 3.18, LIME)
    f.flower(u, v + 0.1, z + 4.2, 0.48, LIME)
    for s in (-1, 1):
        for j in range(3):
            a = z + 1.02 + j * 0.88
            x = u + s * 0.77
            f.face(
                (
                    (u, v + 0.09, a),
                    (u, v + 0.09, a + 0.13),
                    (x, v + 0.09, a + 0.69),
                    (x, v + 0.09, a + 0.56),
                ),
                LIME,
            )
            f.flower(x, v + 0.11, a + 0.65, 0.32, LIME)


def gate(f, chandpole):
    """Each main opening spans the whole road, with separate pedestrian passages."""
    stone = 0xE67341 if chandpole else 0xCC4D39
    depth = 2.2
    through(f, 0, 4.82, 7.6, 5.58, 11.56, depth, stone)
    for side in (-1, 1):
        f.box(side * 9.53, 0, -0.56, 3.86, depth * 2, 12.12, stone)
        f.box(side * 16.34, 0, -0.56, 4.16, depth * 2, 12.12, stone)
        f.box(side * 19.12, 0, -0.56, 1.41, 21.52, 7.86, ROSE)
        f.box(side * 19.12, 0, 7.29, 1.66, 21.52, 0.32, LIGHT)
        through(f, side * 12.86, 2.54, 1.4, 1.68, 11.56, depth, stone)
        # The folded timber doors are dark verticals seen through the opening.
        f.box(side * 7.55, 0, -0.1, 0.21, 3.8, 4.92, WOOD)
        for z in (0.7, 2.49, 4.19):
            f.box(side * 7.44, 0, z, 0.13, 3.76, 0.12, SHADOW)
        if not chandpole:
            bouquet(f, side * 9.7, 2.31, 0.53)
            bouquet(f, side * 12.87, 2.31, 5.39)
            f.flower(side * 8.8, 2.37, 8.36, 1.57, LIME)
        else:
            f.panel(side * 9.6, 2.3, 0.49, 2.56, 8.48, LIGHT)
            f.panel(side * 9.6, 2.33, 0.67, 2.17, 8.14, ROSE)
            f.window(side * 9.6, 2.39, 5.35, 1.32, 2.66)
            f.flower(side * 9.6, 2.39, 3.12, 0.73, LIME)
            f.window(side * 12.87, 2.39, 6.25, 1.5, 2.44)
        f.box(side * 16.42, 0, 10.82, 4.21, 5.08, 0.3, LIGHT)
        for k in range(5):
            f.panel(side * (14.98 + k * 0.66), 2.28, 0.22, 0.15, 10.4, LIGHT)
        for j in range(4):
            f.flower(side * (3.2 + j * 1.18), 2.42, 10.65 - j * j * 0.16, 0.39, LIME)
    for z, t, d, c in (
        (10.97, 0.36, 5.1, PLUM),
        (11.32, 0.21, 5.79, LIME),
        (11.53, 0.76, 4.51, stone),
        (12.29, 0.11, 4.57, LIGHT),
    ):
        f.box(0, 0, z, 37, d, t, c)
    for i in range(-19, 20):
        x = i * 0.94
        f.panel(x, 2.33, 11.71, 0.64, 0.39, LIGHT)
        if chandpole and abs(x) < 6.6:
            continue
        f.box(x, 1.83, 12.4, 0.65, 0.86, 0.48, stone)
        f.box(x, 1.83, 12.88, 0.29, 0.51, 0.21, LIME)
    if chandpole:
        # Two levels of tibaris over the central arch at Chandpole.
        for row, n in enumerate((7, 5)):
            z = 12.4 + 2.48 * row
            w = n * 1.85
            f.box(0, -0.4, z, w, 3.3, 2.48, stone)
            for i in range(n):
                f.window((i - n // 2) * 1.85, 1.29, z + 0.28, 1.39, 1.69)
            f.box(0, -0.35, z + 2.12, w + 0.64, 4.64, 0.27, PLUM)
            f.box(0, -0.35, z + 2.39, w + 0.7, 4.7, 0.1, LIME)
        for x in (-3.28, 0, 3.28):
            f.tube(x, 0, 17.36, 0.18, 0.06, 0.73, GOLD, LIME)
    else:
        for side in (-1, 1):
            f.pavilion(9.59 * side, 0, 12.4, 1.59)
