"""Portal de Mercaderes, Zócalo lighting and an ofrenda scaled to the avenue."""

from math import cos, sin, tau

from muertos_landmarks import AMBER, BONE, GOLD, IRON, LIGHT, ROSE, VIOLET, Facade
from worldkit import lin

JADE = 0x27DBC2
LILAC = 0xDE8DF8


def arcades(k, b):
    for side in (-1, 1):
        for section in range(4):
            f = Facade(k, b, 7464 + 34 * section, side * 27.8, -side * 1.571)
            # Warm recessed shops under the arches, narrow windows in red stone.
            f.box(0, 3.15, -0.2, 33.94, 4, 6.3, 0x452752)
            f.box(0, 0, 6.1, 33.94, 10, 8.65, 0x804053 if side > 0 else 0xB46668)
            for z in (6.11, 6.61, 10.71, 14.54):
                f.box(0, -5.15, z, 34.08, 0.54, 0.196, 0xFBB486)
            for j in range(-3, 4):
                x = j * 4.86
                f.box(x, 1.08, 0.1, 3.68, 0.28, 4.86, 0xE67438)
                f.box(x, 0.82, 0.11, 2.65, 0.3, 4.06, 0xFFB454 if j % 3 else 0x43737C)
                f.box(x, 0.44, 3.83, 3.33, 0.64, 0.32, IRON)
                for s in (-1, 1):
                    f.box(x + 0.987 * s, 0.62, 1.99, 0.112, 0.15, 1.92, IRON)
                    f.box(x + 0.65 * s, 0.59, 0.14, 1.07, 0.17, 0.54, 0x6C3731)
                f.box(x, 0.68, 0.08, 0.24, 0.11, 4.12, IRON)
                f.box(x, 0.63, 2.6, 2.78, 0.11, 0.13, IRON)
                for item in range(8):
                    f.rosette(
                        x - 0.98 + 0.285 * item,
                        0.073,
                        3.942,
                        0.107,
                        AMBER if item % 2 else ROSE,
                        5,
                    )
                for z in (7, 11.17):
                    f.box(x, -5.01, z, 2.19, 0.26, 3.11, 0xE6B598)
                    f.box(x, -5.21, z + 0.21, 1.88, 0.16, 2.71, IRON)
                    for s in (-1, 1):
                        f.box(
                            x + 0.411 * s,
                            -5.31,
                            z + 0.49,
                            0.61,
                            0.034,
                            2.22,
                            0xF89E50 if (section + j + z) % 3 < 2 else 0x402749,
                        )
                    f.box(x, -5.74, z, 2.32, 1.32, 0.19, 0xF8BA9C)
                    f.box(x, -6.29, z + 0.25, 2.25, 0.08, 0.56, IRON)
                    f.box(x, -6.29, z + 0.98, 2.41, 0.08, 0.11, 0xFFB465)
                f.box(x, -4.91, 14.69, 0.8, 1.01, 0.98, BONE)
                f.ring(x, -4.94, 15.67, 0.48, 0.075, 0.89, AMBER, n=6)
                f.arch(x, -4.98, 3.91, 2.06, 1.91, 0.42, BONE)
                f.arch(x, -4.993, 3.91, 1.984, 1.82, 0.085, AMBER)
                f.box(x + 2.43, -4.46, -0.1, 0.83, 1.12, 4.32, 0xEFA77A)
                f.box(x + 2.43, -4.46, 0, 1.03, 1.49, 0.68, 0xB47679)
                f.box(x + 2.43, -4.46, 3.77, 1.09, 1.49, 0.26, BONE)
                f.box(x + 2.43, -4.68, 4.03, 0.9, 0.61, 2.19, 0xA26372)
                f.box(x + 2.43, -5.18, 4.93, 0.34, 0.16, 0.69, 0xFFF8BC)
            if section == 1:
                neon(f)


def neon(f):
    # A custom floral light lattice mounted outside the balcony rails.
    for color, r in ((ROSE, 3.16), (LILAC, 3.36)):
        for s in (-1, 1):
            f.arch(0, -6.58, 10.37, r, r * s, 0.163 * s, color, 20)
    for i in range(16):
        t = tau * i / 16
        f.rosette(
            4.11 * cos(t),
            -6.78,
            10.37 + 4.11 * sin(t),
            0.73,
            GOLD if i % 2 else ROSE,
            7,
        )
    # A pair of curling borders, petals radiating around a single candle.
    for s in (-1, 1):
        for i in range(3):
            x = (6.8 + 4 * i) * s
            f.arch(x, -6.51, 10.43, 2.11, 2.31, 0.17, JADE)
            f.arch(x, -6.51, 10.43, 2.11, -2.31, -0.17, ROSE)
            f.rosette(x, -6.8, 10.43, 1.07, AMBER, 9)
        f.bar((0.81 * s, -6.72, 8.38), (0.81 * s, -6.72, 11.37), 0.223, LIGHT)
        f.bar((0, -6.73, 11.51), (0.48 * s, -6.72, 12.02), 0.22, AMBER)
        f.bar((0.48 * s, -6.72, 12.02), (0, -6.74, 12.9), 0.21, GOLD)
    for z in (8.46, 11.3):
        f.bar((-0.81, -6.69, z), (0.81, -6.69, z), 0.23, LIGHT)


def candles(k, b):
    # Warm pools under glass votives outside the traffic corridor. Alternate
    # high and low candles among marigolds along the approach to the altar.
    for side in (-1, 1):
        for i in range(31):
            d = 7461 + i * 1.489
            if side > 0 and 7473 < d < 7484:
                continue
            x = side * (6.26 + 0.75 * cos(i * 0.42))
            f = Facade(k, b, d, x)
            for j in range(9):

                def foot(u, j=j):
                    t = tau * (j + u) / 9
                    return 1.08 * cos(t), 0.707 * sin(t), 0.057

                b.face(
                    [f.p(*p) for p in (foot(0), foot(1), (0, 0, 0.061))],
                    (lin(0x191D38), lin(0x191D38), lin(0x994429)),
                )
            for s in (-1, 1):
                h = 0.394 + 0.082 * sin(i + s)
                f.ring(0.23 * s, 0, 0.058, 0.166, 0.153, h, 0x92253F, 0xFFD161, n=8)
                f.ring(0.23 * s, 0, h + 0.058, 0.093, 0.124, 0.113, 0xFFF7C7, n=7)
                f.bead(0.23 * s, 0, h + 0.233, 0.053, 0.061, 0.136, AMBER, 0xFFFDBD, 5)
            for j in range(9):
                y = (j % 3 - 1) * 0.23
                z = 0.095 + 0.078 * (j % 2)
                f.bead(
                    0.061 * (j - 4),
                    y - 0.267,
                    z,
                    0.122,
                    0.111,
                    0.109,
                    0xAA282B,
                    AMBER if j % 2 else 0xE94F0A,
                    5,
                )


def ofrenda(k, b):
    f = Facade(k, b, 7481.7, 7.84, -0.49)
    f.box(0, -0.38, 0.018, 5.56, 2.51, 0.074, 0x281B33)
    for side in (-1, 1):
        x = side * 2.52
        f.box(x, 0, 0, 0.39, 0.53, 4.51, VIOLET)
        for j in range(13):
            f.rosette(
                x, -0.312, 0.4 + j * 0.347, 0.32, ROSE if j % 3 == 0 else AMBER, 7
            )
    f.arch(0, 0, 4.41, 2.37, 1.37, 0.51, 0x63164A)
    f.arch(0, -0.2, 4.41, 2.31, 1.31, 0.064, LIGHT)
    for j in range(22):
        t = j * tau / 42
        f.rosette(
            2.63 * cos(t),
            -0.32,
            4.41 + 1.64 * sin(t),
            0.283,
            AMBER if j % 3 else ROSE,
            7,
        )
        f.rosette(2.63 * cos(t), -0.411, 4.41 + 1.64 * sin(t), 0.127, LIGHT, 5)
    for step in range(4):
        z = 0.05 + step * 0.53
        y = -1.42 + 0.53 * step
        width = 4.72 - 0.54 * step
        f.box(0, y + 0.48, z, width, 1.31, 0.53, VIOLET if step % 2 else 0xBF1748)
        f.box(0, y + 0.43, z + 0.44, width + 0.04, 1.47, 0.08, LILAC)
        for n in range(9):
            x = (n - 4) * width * 0.102
            f.rosette(x, y - 0.189, z + 0.18, 0.14, AMBER, 6)
            if n % 2:
                f.ring(x, y - 0.057, z + 0.53, 0.078, 0.082, 0.348, BONE, n=6)
                f.bead(x, y - 0.057, z + 0.91, 0.064, 0.13, 0.128, AMBER, LIGHT, 4)
            else:
                f.bead(x, y - 0.04, z + 0.66, 0.159, 0.162, 0.127, 0xED6136, GOLD, 6)
    f.box(0, 0.3, 2.13, 1.73, 0.4, 1.92, AMBER)
    f.box(0, 0.04, 2.27, 1.47, 0.22, 1.65, IRON)
    f.rosette(0, -0.11, 3.1, 0.57, ROSE, 12)
    f.rosette(0, -0.32, 3.1, 0.204, LIGHT, 16)
    for j in range(8):
        f.rosette(
            0.45 * cos(tau * j / 8),
            -0.383,
            3.1 + 0.45 * sin(tau * j / 8),
            0.136,
            JADE,
            6,
        )


def flower_gate(k, b, d, rise):
    f = Facade(k, b, d, 0)
    for s in (-1, 1):
        x = s * 8.1
        f.box(x, 0, 0, 0.53, 0.49, rise, 0x5A3744)
        f.box(x, 0, 0, 0.98, 0.98, 0.59, IRON)
        for i in range(15):
            f.rosette(
                x,
                -0.26,
                0.56 + i * (rise - 0.56) / 14,
                0.345,
                AMBER if i % 3 else ROSE,
                6,
            )
    for j in range(36):
        t = j * tau / 72
        u = t + tau / 72
        x = 8.1 * cos(t)
        z = rise + 3.74 * sin(t)
        f.bar((x, 0, z), (8.1 * cos(u), 0, rise + 3.74 * sin(u)), 0.58, 0xEE6128)
        for lane in (-1, 1):
            f.rosette(x, -0.35, z + lane * 0.276, 0.333, AMBER if j % 4 else ROSE, 6)
        f.rosette(x, -0.53, z, 0.248, LIGHT, 5)
