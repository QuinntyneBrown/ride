"""Paseo de la Reforma. Coordinates in each plaza run across, away from the rider and up."""

import math
from math import cos, sin, tau

from bondi import beam
from iten_landmarks import site
from worldkit import lin

GOLD = 0xFFBC39
LIGHT = 0xFFEFAB
SHADE = 0xBB6627
BONE = 0xF7DFC3
VIOLET = 0x5A2B7F
IRON = 0x232435
AMBER = 0xFF9A24
ROSE = 0xEB3277


class Facade:
    def __init__(self, k, b, d, lane, turn=0):
        at, heading = site(k, d, -lane)
        self.base = at(0, 0)
        self.b = b
        self.heading = heading + turn
        self.s = sin(self.heading)
        self.c = cos(self.heading)

    def p(self, x, y, z):
        u, v, w = self.base
        return u + x * self.s + y * self.c, v - x * self.c + y * self.s, w + z

    def patch(self, points, paint, top=None):
        colors = [lin(paint)] * len(points)
        if top:
            colors[-2:] = [lin(top)] * 2
        self.b.face([self.p(*p) for p in points], colors)

    def box(self, x, y, z, w, length, height, color):
        self.b.box(
            self.p(x, y, z), (length, w, height), self.heading, lin(color), foot=0.43
        )

    def bar(self, a, b, w, c):
        beam(self.b, self.p(*a), self.p(*b), w, w, lin(c))

    def ring(self, x, y, z, r, s, h, c, top=None, n=12):
        self.b.tube(self.p(x, y, z), r, s, h, lin(c), lin(top or c), n, lin(top or c))

    def bead(self, x, y, z, rx, ry, rz, c, t=None, n=9):
        def pt(j, i):
            a = tau * i / n
            k = sin(j * math.pi / 4)
            return (
                x + rx * k * cos(a),
                y + ry * k * sin(a),
                z - rz * cos(j * math.pi / 4),
            )

        for j in range(4):
            for i in range(n):
                points = (pt(j, i), pt(j, i + 1), pt(j + 1, i + 1), pt(j + 1, i))
                if j == 0:
                    points = points[1:]
                if j == 3:
                    points = points[:3]
                self.patch(points, (t or c) if j > 1 else c)

    def arch(self, x, y, z, r, h, thickness, color, n=12):
        def pt(j, u):
            a = j * math.pi / n
            return x + (r + u) * cos(a), y, z + (h + u) * sin(a)

        for j in range(n):
            self.patch(
                (pt(j, 0), pt(j + 1, 0), pt(j + 1, thickness), pt(j, thickness)), color
            )

    def rosette(self, x, y, z, r, c, n=10):
        def petal(i):
            a = tau * i / n
            return x + r * cos(a), y, z + r * sin(a)

        for i in range(n):
            self.patch(
                ((x, y - 0.29 * r, z), petal(i), petal(i + 1)), c, GOLD if i % 2 else c
            )


def leones(k, b):
    gate = Facade(k, b, 100, 14.9, -0.50)
    for s in (-1, 1):
        x = s * 6.1
        for z, w, h, c in (
            (0, 4.8, 0.52, IRON),
            (0.52, 4.42, 0.28, 0x866A76),
            (0.8, 3.75, 4.1, 0x766074),
            (4.9, 4.12, 0.2, 0xD3B37E),
            (5.1, 4.32, 0.32, IRON),
            (5.42, 3.56, 0.28, 0x897585),
        ):
            gate.box(x, 0, z, w, w, h, c)
        for j in range(-2, 3):
            gate.box(x + 0.59 * j, -1.9, 1.28, 0.36, 0.17, 3.17, 0xB39189)
        # Two reclining bronzes, each facing away from its granite post.
        dark = 0x302F3A
        bronze = 0x907051
        gate.bead(x, 0.19, 6.23, 1.49, 0.57, 0.61, dark, 0x695747)
        gate.bead(x - s * 0.78, -0.1, 6.79, 0.63, 0.68, 0.94, dark, bronze)
        gate.bead(x - s * 0.8, -0.45, 7.1, 0.48, 0.4, 0.51, 0x796047, 0xC79256)
        gate.bead(x - s * 0.78, -0.85, 6.95, 0.28, 0.2, 0.17, dark, bronze)
        for a in (-1, 1):
            gate.bead(x - s * 0.79 + 0.38 * a, -0.42, 7.5, 0.14, 0.18, 0.19, bronze)
            gate.bead(x - s * 0.79 + 0.21 * a, -0.82, 7.23, 0.07, 0.064, 0.062, IRON)
            gate.bead(
                x - s * 0.94 + 0.26 * a, -0.61, 5.87, 0.21, 0.68, 0.2, dark, bronze
            )
        # Amber-edged manes and a shadow seam below the capstone.
        for i in range(16):
            t = tau * i / 16
            u = t + tau / 32
            cx = x - s * 0.78
            gate.patch(
                (
                    (cx + 0.33 * cos(t), -0.67, 7.05 + 0.379 * sin(t)),
                    (cx + 0.778 * cos(t), -0.36, 6.96 + 0.91 * sin(t)),
                    (cx + 0.602 * cos(u), -0.49, 6.95 + 0.754 * sin(u)),
                ),
                dark,
                bronze if i % 2 else 0x68402C,
            )
        for z, w, h in (
            (4.81, 4.09, 0.112),
            (1.015, 3.87, 0.106),
            (5.361, 4.47, 0.093),
        ):
            gate.box(x, 0, z, w, w, h, 0x402435)
    gate.box(0, 0, 0, 8.7, 0.44, 0.47, IRON)
    for j in range(-11, 12):
        z = 4.9 - 0.012 * j * j
        gate.bar((j * 0.377, 0, 0), (j * 0.377, 0, z), 0.087, IRON)
        gate.ring(j * 0.377, 0, z, 0.102, 0.019, 0.27, GOLD, n=5)
    for z in (1, 1.32, 2.85, 3.31):
        gate.bar((-4.3, 0, z), (4.3, 0, z), 0.093, IRON)
    for s in (-1, 1):
        for u in range(5):
            gate.arch(s * (0.39 + 0.76 * u), -0.07, 2.15, 0.33, 0.44, 0.08, GOLD)
    gate.rosette(0, -0.18, 4.19, 0.73, GOLD)
    gate.rosette(0, -0.414, 4.19, 0.592, 0x2E2F41)
    for i in range(9):
        t = i * tau / 9
        gate.rosette(0.329 * cos(t), -0.628, 4.19 + 0.329 * sin(t), 0.124, GOLD, 6)
    gate.rosette(0, -0.633, 4.19, 0.19, LIGHT, 9)


def estela(k, b):
    # Two quartz screens. Simplified at boulevard scale, with daylight between them.
    a = Facade(k, b, 183, 19.8, -0.6)
    for y in (-1.56, 1.56):
        a.box(0, y, 0, 6.39, 0.37, 63.3, 0xFFDAAC)
        for j in range(8):
            x = j * 0.78 - 2.73
            a.box(
                x,
                y - 0.23,
                0.42,
                0.72,
                0.17,
                62.9,
                (0xFFECBF, 0xFFFBE2, 0xFFF1D4)[j % 3],
            )
        for j in range(63):
            a.box(0, y - 0.346, 0.45 + j, 6.39, 0.048, 0.052, 0xD8B79D)
    for j in range(4):
        a.box(j * 1.87 - 2.8, 0, 0.11, 0.32, 2.96, 62.54, 0x8F7659)


def reforma_towers(k, b):
    # A folded concrete book and inclined glazed face, facing the other side of the street.
    a = Facade(k, b, 249, -63, 0.58)
    for s in (-1, 1):
        a.patch(
            ((s * 15, -9, 0), (0, 12, 0), (0, 12, 101), (s * 15, -1.1, 90)),
            0x655971,
            0xECD4B5,
        )
    a.patch(
        ((-15, -9, 0), (15, -9, 0), (15, -1.1, 90), (-15, -1.1, 90)), 0x22405F, 0x608EA9
    )
    for i in range(30):
        z = i * 2.94
        y = -9.23 + z * 7.9 / 90
        a.box(0, y, z, 30.5, 0.26, 0.43, 0x263953)
        for j in range(-3, 4):
            if (i * 17 + j * 11) % 13 < 5:
                a.box(
                    4 * j,
                    y + 0.12,
                    z + 0.64,
                    3.81,
                    0.28,
                    1.67,
                    0xFCD694 if j % 2 else 0x99DDF2,
                )
    for s in (-1, 1):
        a.bar((15 * s, -9.37, 0), (15 * s, -1.47, 90.3), 0.82, 0xDEC6AC)
        a.bar((15 * s, -1.47, 90.3), (0, 12, 101), 0.82, 0xDEC6AC)
    # Dark diamond braces and open garden notches across the avenue.
    bld = Facade(k, b, 236, 62, -0.45)
    bld.box(0, 0, 0, 26, 26, 84.3, 0x21395A)
    for section in range(6):
        z = 14 * section
        bld.box(0, -13.06, z, 26.2, 1, 1.5, 0x4D849A)
        bld.box(-13.06, 0, z, 1, 26.2, 1.5, 0x3B6A99)
        for i in range(6):
            h = z + 1.9 + 1.93 * i
            bld.box(0, -13.18, h, 26.3, 0.2, 0.26, 0x416E8E)
            if i % 2 == 1:
                bld.box(4.1 * (i % 3 - 1), -13.24, h + 0.36, 9, 0.14, 1.09, 0xFFC582)
        for s in (-1, 1):
            for x in (-6.5, 6.5):
                for face in (False, True):
                    p = (x + 6.5 * s, -13.61, z)
                    q = (x - 6.5 * s, -13.61, z + 14)
                    if face:
                        p, q = (p[1], p[0], p[2]), (q[1], q[0], q[2])
                    bld.bar(p, q, 0.92, 0x163352)
    bld.box(0, 0, 84, 27, 27, 0.47, 0x7DE0DD)


def victory(a, z):
    # The plume edges remain a silhouette from both banks of the roundabout.
    a.bead(0, 0, z + 0.22, 0.64, 0.65, 0.47, SHADE, GOLD)
    a.ring(0, 0, z + 0.36, 0.77, 0.39, 1.92, SHADE, GOLD, n=12)
    for i in range(11):
        t = tau * i / 11
        a.bar(
            (0.72 * cos(t), 0.72 * sin(t), z + 0.45),
            (0.36 * cos(t + 0.47), 0.36 * sin(t + 0.47), z + 2.22),
            0.124,
            LIGHT if i % 2 else GOLD,
        )
    a.bead(0, 0, z + 2.64, 0.52, 0.42, 0.78, SHADE, GOLD)
    a.bead(0.13, 0.17, z + 3.56, 0.47, 0.46, 0.51, SHADE, GOLD)
    a.bead(0.06, -0.12, z + 3.56, 0.343, 0.35, 0.393, GOLD, LIGHT)
    a.ring(0, 0, z + 3.19, 0.22, 0.21, 0.28, GOLD)
    for s in (-1, 1):
        # Flight feathers descend from an arched upper edge.
        for i in range(9):
            u = i / 8
            tip = (s * (1.08 + 1.97 * u), 0.46 + 0.77 * u, z + 1.75 + 3.95 * u)
            a.patch(
                (
                    (0.34 * s, 0.1, z + 2.61),
                    tip,
                    (tip[0] + 0.21 * s, tip[1], tip[2] + 0.72 - 0.52 * u),
                    (1.06 * s, 0.22, z + 4.08),
                ),
                SHADE,
                GOLD,
            )
            a.bar((0.91 * s, 0.32, z + 3.55), tip, 0.104, LIGHT if i % 2 else GOLD)
        a.bar((s * 0.39, 0.1, z + 2.92), (s * 1.21, 0.33, z + 4.29), 0.284, GOLD)
        a.bar((s * 1.21, 0.33, z + 4.29), (s * 3.1, 1.27, z + 5.8), 0.22, LIGHT)
    a.bar((-0.31, 0, z + 3.04), (-1, -0.31, z + 3.81), 0.264, GOLD)
    a.bar((-1, -0.31, z + 3.81), (-1.14, -0.49, z + 4.67), 0.196, LIGHT)
    for j in range(12):
        t = j * tau / 12
        a.bead(
            -1.14 + 0.54 * cos(t),
            -0.51,
            z + 5.21 + 0.54 * sin(t),
            0.176,
            0.12,
            0.174,
            GOLD,
            LIGHT,
            5,
        )
    a.bar((0.31, -0.1, z + 3.01), (0.98, -0.45, z + 2.45), 0.232, GOLD)
    a.bar((0.98, -0.45, z + 2.45), (1.88, -0.38, z + 2.51), 0.183, LIGHT)
    for i in range(3):
        for s in (-1, 1):
            a.arch(
                1.88, -0.38, z + 2.35 - 0.32 * i, 0.112, 0.166 * s, 0.044 * s, GOLD, 7
            )


def angel(k, b):
    # Keep clear of the race lane even where the road bends toward the island.
    a = Facade(k, b, 4014, 16.64, -0.461)
    a.ring(0, 0, -0.3, 13.59, 13.64, 0.61, 0xA7918B, n=40)
    a.ring(0, 0, 0.29, 13.36, 13.36, 0.32, 0x32543E, 0x506E44, n=40)
    for j in range(78):
        t = tau * j / 78
        if abs(cos(t)) < 0.16:
            continue
        x, y = cos(t) * 12.4, sin(t) * 12.4
        a.ring(x, y, 0.6, 0.78, 0.68, 0.41, 0xB84E17, AMBER if j % 3 else GOLD, n=6)
    for j in range(9):
        r = 10.48 - 0.396 * j
        a.ring(0, 0, 0.44 + j * 0.21, r, r, 0.23, 0x865995, 0xC498BD, n=28)
        a.ring(0, 0, 0.60 + j * 0.21, r + 0.044, r + 0.044, 0.055, 0xF7D8B6, n=28)
    for z, w, h, c in (
        (2.32, 8.2, 0.43, 0xFFDABA),
        (2.75, 7.6, 1.19, 0x936581),
        (3.94, 7.95, 0.34, 0xE0B28A),
        (4.28, 5.8, 2.97, 0xC497A1),
        (7.25, 6.43, 0.46, 0xFFEBBF),
        (7.71, 4.98, 0.5, 0xB87792),
    ):
        a.box(0, 0, z, w, w, h, c)
    a.box(0, -2.94, 4.67, 2.6, 0.135, 2.22, 0x5E4150)
    for j in range(5):
        a.box(0, -3.035, 6.34 - 0.286 * j, 1.72 - (j % 2) * 0.44, 0.034, 0.084, GOLD)
    # Seated bronzes at all four corners of the pedestal.
    for s in (-1, 1):
        for q in (-1, 1):
            x = 3.13 * s
            y = 3.18 * q
            a.box(x, y, 2.38, 2.25, 2.2, 1.11, 0xC08384)
            a.box(x, y, 3.49, 2.37, 2.27, 0.22, 0xF0C3AE)
            a.bead(x, y, 4.39, 0.57, 0.5, 0.96, 0x30293F, 0x5B635D)
            a.bead(x, y + 0.19 * q, 5.57, 0.332, 0.35, 0.39, 0x554C4A, 0x967554)
            for i in (-1, 1):
                a.bar(
                    (x + 0.44 * i, y, 4.93),
                    (x + i * 0.64, y + 0.64 * q, 4.24),
                    0.25,
                    0x425355,
                )
                a.bar(
                    (x + 0.3 * i, y, 4.14),
                    (x + 0.4 * i, y + 1.04 * q, 4.07),
                    0.42,
                    0x504556,
                )
                a.bar(
                    (x + 0.4 * i, y + 1.04 * q, 4.07),
                    (x + 0.4 * i, y + 1.18 * q, 3.07),
                    0.32,
                    0x3C4B4F,
                )
    for z, r, R, h, c in (
        (8.21, 2.7, 2.66, 0.43, 0xFFD7AC),
        (8.64, 2.27, 1.88, 0.86, 0x935598),
        (9.5, 1.91, 1.91, 0.27, GOLD),
        (9.77, 1.64, 1.38, 16.78, 0x6316DA),
        (26.55, 1.52, 2.17, 1.31, 0xED99D4),
        (27.86, 2.33, 2.33, 0.33, GOLD),
    ):
        a.ring(0, 0, z, r, R, h, c, 0xF887F9 if z == 9.77 else c, 24)
    for i in range(14):
        z = 9.88 + i * 1.18
        r = 1.663 - 0.018 * i
        a.ring(0, 0, z, r, r, 0.123, 0xE994F5 if i % 3 else 0xFFEBCB, n=24)
    for i in range(22):
        t = tau * i / 22
        x, y = cos(t), sin(t)
        a.bar(
            (x * 1.61, y * 1.61, 9.84),
            (x * 1.37, y * 1.37, 26.59),
            0.094,
            0xB829E4 if i % 2 else 0x9651E7,
        )
        a.bar((x * 1.51, y * 1.51, 26.6), (x * 2.05, y * 2.05, 27.85), 0.234, LIGHT)
        a.bar((x * 2.13, y * 2.13, 28.15), (x * 2.13, y * 2.13, 28.81), 0.055, GOLD)
    a.ring(0, 0, 28.77, 2.18, 2.2, 0.088, GOLD, n=24)
    a.ring(0, 0, 28.23, 1.76, 1.27, 0.89, 0x783B76, GOLD, n=18)
    victory(a, 29.12)


def palacio(k, b):
    a = Facade(k, b, 5578, -24.8, 0.54)
    # Marble wings and stepped tower under the copper-and-gold glass cupola.
    for s in (-1, 1):
        a.box(s * 12.17, 0.49, 0, 12.58, 13, 11.1, 0xE5C5BE)
        for j in range(3):
            x = s * (8.3 + j * 3.54)
            a.box(x, -6.05, 0.41, 2.38, 0.13, 7.31, 0x754665)
            a.box(x, -6.16, 1.03, 1.79, 0.09, 6.3, 0xFBA965)
            a.box(x, -6.25, 4.38, 1.81, 0.1, 0.28, 0x453758)
            a.box(x, -6.24, 0.89, 0.17, 0.1, 6.4, 0x453758)
            a.box(x + s * 1.73, -6.1, 0.11, 0.7, 0.72, 9.9, BONE)
        a.box(s * 12.17, -6.1, 9.13, 12.82, 0.73, 0.34, 0xFFDBA5)
        a.box(s * 12.17, -6.11, 10.86, 12.82, 1.08, 0.31, 0xFFEFCD)
        a.box(s * 12.17, -5.86, 11.1, 12.82, 0.56, 0.82, 0xCF9C9A)
    a.box(0, 0, 0, 14.7, 14.3, 13.36, 0xD2ABAC)
    a.box(0, -7.17, 0, 8.9, 0.42, 8.46, 0x342635)
    for i in range(24):
        t = math.pi * i / 24
        u = math.pi * (i + 1) / 24
        a.patch(
            (
                (0, -7.37, 8.2),
                (4.41 * cos(t), -7.37, 8.2 + 3.71 * sin(t)),
                (4.41 * cos(u), -7.37, 8.2 + 3.71 * sin(u)),
            ),
            0x652B44,
        )
    for i, c in enumerate((GOLD, 0xFFDDBC, 0x956665, BONE)):
        a.arch(0, -7.5, 8.2, 4.38 + i * 0.16, 3.71 + i * 0.16, 0.161, c, 19)
    for i in range(-4, 5):
        a.box(
            i * 0.88,
            -7.43,
            0.18,
            0.55,
            0.16,
            8.26 - 0.172 * i * i,
            0xFEA353 if i % 2 else 0xEFD1A0,
        )
    for s in (-1, 1):
        for d in (5.01, 6.42):
            a.ring(s * d, -7.46, 0.14, 0.61, 0.47, 11.3, 0xB78F8C, BONE, n=9)
            a.box(s * d, -7.45, 11.44, 1.4, 1.51, 1.78, BONE)
    a.box(0, -7.29, 13.11, 15.71, 1.22, 0.54, BONE)
    a.ring(0, 0, 12.93, 7.01, 7, 3.42, 0xCCA295, BONE, n=22)
    for j in range(24):
        x, y = 7 * cos(tau * j / 24), 7 * sin(tau * j / 24)
        a.box(x, y, 13.74, 0.64, 0.64, 2.4, 0x6C5161)
    a.ring(0, 0, 16.34, 7.23, 7.23, 0.45, BONE, n=26)
    for i in range(5):
        a.ring(
            0,
            0,
            16.79 + i * 1.22,
            7 * cos(i * math.pi / 11),
            7 * cos((i + 1) * math.pi / 11),
            1.22,
            (0xFFA82C, 0xFF7613, 0xF26312, 0xD44224, 0xB33130)[i],
            n=26,
        )
    for j in range(13):
        for i in range(5):

            def node(n, j=j):
                r = 7.12 * cos(n * math.pi / 11)
                return r * cos(tau * j / 13), r * sin(tau * j / 13), 16.79 + n * 1.22

            a.bar(node(i), node(i + 1), 0.121, LIGHT)
    a.ring(0, 0, 22.9, 1.26, 1.26, 1.61, IRON)
    a.ring(0, 0, 24.51, 1.61, 0.44, 1, GOLD)
    a.ring(0, 0, 25.51, 0.33, 0.01, 1.2, IRON)

    tower = Facade(k, b, 5661, 35.6, -0.3)
    for span, z, h in (
        (13.2, 0, 12.1),
        (10, 12.1, 29.8),
        (7.24, 41.9, 14.44),
        (4.3, 56.34, 5.52),
    ):
        tower.box(0, 0, z, span, span, h, 0x204767)
        for j in range(math.floor(h / 1.42)):
            color = 0xFFC894 if j % 4 == 1 else 0x8AACC9
            tower.box(0, 0, z + 0.72 + j * 1.42, span + 0.39, span + 0.4, 0.42, color)
    tower.ring(0, 0, 61.8, 1.48, 0.96, 4.4, 0x673B4D)
    tower.ring(0, 0, 66.2, 0.56, 0.09, 14.2, 0xEFD2BF)
    for h in (69.4, 74.4, 80.39):
        tower.bead(0, 0, h, 0.46, 0.44, 0.49, 0xFE372D)
