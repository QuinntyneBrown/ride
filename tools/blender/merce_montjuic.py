"""The Venetian gate, fountains and Palau Nacional for the Montjuïc finale."""

from math import cos, exp, pi, sin, tau

from iten_landmarks import site
from merce_landmarks import (
    BANNER,
    GLASS,
    GOLD,
    HONEY,
    IRON,
    IVORY,
    LAMP,
    LEAD,
    LIMESTONE,
    OLD,
    TEAL,
    arch,
    column,
    frame,
    pennant,
    rectangle,
    stone,
    text,
)
from worldkit import Painted, lin

BRICK = lin(0xBD5C3A)
COPPER = lin(0x5A9990)
WATER = lin(0x429ACA)
LIGHT = lin(0xDEF0FF)
TERRACOTTA = lin(0xD48D5F)


def campanile(art, p, h, x, y):
    # The roof is a pyramid over an open, four-sided gallery.
    for z, s, r, c in (
        (0, 5.16, 1.78, LIMESTONE),
        (1.78, 4.86, 0.48, HONEY),
        (2.26, 4.48, 14.41, BRICK),
        (16.67, 4.78, 0.57, LIMESTONE),
        (17.24, 5.18, 0.47, IVORY),
        (20.79, 5, 0.34, IVORY),
        (21.13, 5.27, 0.29, LIMESTONE),
    ):
        stone(art, p, h, x, y, z, s, s, r, c)
    for j in range(4):
        a = tau * j / 4

        def pt(u, v, z, a=a):
            return p(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z)

        for u in (-2.04, 2.04):
            art.box(pt(u, -2.18, 2.26), (0.28, 0.24, 14.41), h + j * pi / 2, TERRACOTTA)
        for i in range(-2, 3):
            column(
                art,
                p,
                x + i * cos(a) * 1.03 + 2.15 * sin(a),
                y + i * sin(a) * 1.03 - 2.15 * cos(a),
                17.71,
                0.115,
                3.1,
            )
        art.face(
            (pt(-2.68, -2.68, 21.42), pt(2.68, -2.68, 21.42), pt(0, 0, 26.68)),
            (COPPER, TEAL, COPPER),
        )
    art.tube(p(x, y, 17.71), 0.38, 0.38, 3.08, LAMP, LAMP, 10)
    art.tube(p(x, y, 26.65), 0.105, 0.035, 1.1, IVORY, GOLD, 8)


def dome(art, p, x, y, z, r):
    art.tube(p(x, y, z), r, r, r * 0.78, HONEY, LIMESTONE, 20)
    for j in range(20):
        a = tau * (j + 0.5) / 20

        def edge(u, v, a=a):
            return p(
                x + r * (cos(a) - u * sin(a)), y + r * (sin(a) + u * cos(a)), z + r * v
            )

        art.face(
            (
                edge(-0.078, 0.14),
                edge(0.078, 0.14),
                edge(0.078, 0.61),
                edge(-0.078, 0.61),
            ),
            (GOLD, LAMP, LAMP, HONEY),
        )
    for q, w, b, h, c in (
        (1.07, 1.1, 0.67, 0.11, IVORY),
        (1.03, 0.94, 0.78, 0.29, COPPER),
        (0.94, 0.69, 1.07, 0.33, TEAL),
        (0.69, 0.33, 1.4, 0.23, COPPER),
        (0.33, 0.19, 1.63, 0.09, TEAL),
        (0.21, 0.21, 1.72, 0.32, LAMP),
        (0.23, 0.005, 2.04, 0.26, TEAL),
    ):
        art.tube(
            p(x, y, z + r * b), r * q, r * w, r * h, c, c, 20, c if b == 0.67 else None
        )


def palau(art, p, h):
    stone(art, p, h, 0, 60, -2, 92, 36, 12.72, OLD)
    stone(art, p, h, 0, 56, 10.72, 81, 23, 9.92, HONEY)
    dome(art, p, 0, 53, 20.53, 6.91)
    for sign in (-1, 1):
        dome(art, p, sign * 25, 53, 20.61, 3.27)
        for x, y, base in ((34.36, 44.7, 10.38), (16.84, 48, 13.35)):
            x *= sign
            stone(art, p, h, x, y, base, 5.6, 5.5, 12.72, LIMESTONE)
            for z in (12.24, 18.08, 22.1):
                stone(art, p, h, x, y, base + z - 12.13, 6.08, 6, 0.41, IVORY)
            art.tube(p(x, y, base + 12.72), 3.08, 0.13, 5.26, TEAL, COPPER, 8)
            for j in (-1, 1):
                stone(
                    art,
                    p,
                    h,
                    x + 1.12 * j,
                    y - 2.84,
                    base + 10.38,
                    1.58,
                    0.15,
                    1.68,
                    LAMP,
                )
    stone(art, p, h, 0, 44, 10.33, 22, 8.3, 11.06, LIMESTONE)
    for x in range(-37, 40, 4):
        front = 39.77 if abs(x) <= 10 else 44.44
        stone(art, p, h, x, front, 11.4, 2.9, 0.23, 7.36, GLASS)
        for k in (-0.83, 0, 0.83):
            stone(art, p, h, x + k, front - 0.13, 12.02, 0.68, 0.11, 5.8, LAMP)
        arch(art, p, x, front - 0.23, 18.63, 1.54, 1.32, 0.24, IVORY, steps=8)
        column(art, p, x + 1.86, front - 0.32, 11.4, 0.26, 8.5)
    for y, z, w in ((44.14, 10.62, 82), (44.14, 20.58, 82), (39.61, 21.26, 22.62)):
        stone(art, p, h, 0, y, z, w, 1.07, 0.39, IVORY)
    art.roof(p(0, 41.96, 21.62), 5.44, 21.64, 3.84, h, IVORY)
    for i in range(28):
        z = 0.155 + 0.366 * i
        y = 18.78 + 0.766 * i
        stone(art, p, h, 0, y, 0, 57, 0.78, z, LIMESTONE)
        for sign in (-1, 1):
            stone(
                art,
                p,
                h,
                sign * 11.3,
                y,
                z,
                6.21,
                0.774,
                0.135,
                LIGHT if i % 3 else WATER,
            )
    for x in (-8.26, -2.75, 2.75, 8.26):
        for j in range(3):
            stone(
                art,
                p,
                h,
                x,
                15.58,
                0,
                2.89 - 0.54 * j,
                2.89 - 0.54 * j,
                0.34 * (j + 1),
                IVORY,
            )
        column(art, p, x, 15.58, 1.01, 0.67, 11.91)
        for side in (-1, 1):
            art.tube(
                p(x + side * 0.72, 15.13, 12.12),
                0.26,
                0.284,
                0.49,
                HONEY,
                IVORY,
                8,
                IVORY,
            )


def pool(art, p, h):
    # The three lips catch the cyan and rose light of the dancing water.
    for r, z, rim, c in (
        (9.4, 0.66, LIMESTONE, WATER),
        (6.71, 1.09, IVORY, lin(0xCE509A)),
        (4.21, 1.42, HONEY, lin(0x85D9FE)),
    ):
        art.tube(p(0, 0, 0.1), r - 0.32, r, z - 0.1, HONEY, rim, 36, rim)
        art.tube(p(0, 0, z), r - 0.22, r - 0.22, 0.042, c, c, 36, c)
    for side in (-1, 1):
        for i in range(14):
            x = 10.85 * side
            y = i * 1.18 - 7.4
            art.tube(p(x, y, 0.12), 0.38, 0.45, 0.4, TEAL, LIGHT, 7, WATER)
            art.tube(
                p(x, y, 0.54),
                0.134,
                0.061,
                1.15 + sin(i * 0.48) * 0.54,
                LIGHT,
                WATER,
                5,
            )
    # The road passes behind the left campanile and then beside the garden.
    # Finish its terrace early to keep the diagonal clear of the bicycle.
    for s in (-1, 1):
        for j in range(2 if s < 0 else 8):
            x = s * (18.6 + j * 4.76)
            stone(art, p, h, x, 10.91, -1.2, 4.77, 10, 4, OLD)
            stone(art, p, h, x, 6.07, 2.57, 4.78, 0.84, 0.28, IVORY)
            for m in (-1.87, 1.87):
                stone(art, p, h, x + m, 5.86, 0.08, 0.49, 0.62, 2.64, HONEY)
                art.tube(p(x + m, 5.89, 2.84), 0.32, 0.22, 0.48, LAMP, GOLD, 9, LAMP)
            up = 6.16 + 1.16 * sin(j * 5.28)
            art.tube(p(x, 10.41, 2.74), 0.34, 0.216, up - 2.74, IRON, OLD, 9)
            for m in range(7):
                a = tau * m / 7
                u = x + 1.25 * cos(a)
                v = 10.41 + 1.13 * sin(a)
                z = up + 0.65 * sin(m * 2.13 + j)
                top = lin(0x4E816A) if m % 2 else TEAL
                art.tube(p(u, v, z - 1.94), 0.58, 1.76, 1.37, TEAL, top, 7)
                art.tube(
                    p(u, v, z - 0.57), 1.76, 0.47, 1.94, top, lin(0x88A05B), 7, top
                )


def exposition(k, art, walls, people):
    for side in (-1, 1):
        for d in (12217, 12442, 12498):
            p, h = frame(k, d, side * 24.8, side * pi / 2)
            for j in range(-4, 5):
                x = 5.36 * j
                stone(art, p, h, x, 6.12, -0.11, 5.37, 12.2, 11.38, HONEY)
                rectangle(
                    walls, p, x, -0.17, 0.31, 5.46, 10.38, (0.506, 0.506, 0.664, 0.991)
                )
                column(art, p, x - 2.63, -1.38, 0.12, 0.295, 7.25)
                arch(art, p, x, -1.38, 7.34, 2.65, 2.33, 0.34, IVORY)
                pennant(art, p, x, -1.74, 10, 1.66, 3.7)
                if d > 12260:
                    rectangle(
                        people, p, x, -13, 0.13, 5.22, 2.18, (0.506, 0.007, 0.994, 0.49)
                    )
            stone(art, p, h, 0, -0.98, 10.69, 48.87, 2.94, 0.78, LIMESTONE)
            stone(art, p, h, 0, -0.93, 11.46, 48.95, 3.13, 0.22, IVORY)
    p, h = frame(k, 12286, 10.23)
    for x in (-1.61, 1.61):
        stone(art, p, h, x, 0.32, 0.09, 0.13, 0.19, 5.86, IRON)
        art.tube(p(x, 0.32, 0.12), 0.31, 0.21, 0.69, IRON, HONEY, 8, IVORY)
        art.tube(p(x, 0.32, 5.97), 0.16, 0.055, 0.27, IVORY, GOLD, 8, GOLD)
    stone(art, p, h, 0, 0.03, 3.88, 3.64, 0.29, 2.07, BANNER)
    for z in (3.92, 5.87):
        stone(art, p, h, 0, -0.121, z, 3.61, 0.04, 0.046, GOLD)
    text(art, p, 0, -0.145, 5.06, "LA MERCÈ", 0.571, 3.12, 0xFFEDBA)
    text(art, p, 0, -0.145, 4.35, "PIROMUSICAL", 0.395, 2.94, 0xFFE570)
    for d, side in (
        (12253, -1),
        (12265, -1),
        (12272, -1),
        (12262, 1),
        (12272, 1),
        (12284, 1),
        (12295, 1),
    ):
        p, h = frame(k, d, side * 11.31, side * pi / 2)
        for x in (-2.51, 2.51):
            rectangle(
                people,
                p,
                x,
                1.42,
                0.13,
                5.03,
                2.28,
                (0.506, 0.006, 0.996, 0.49)
                if (d + x) % 6 < 3
                else (0.005, 0.007, 0.494, 0.49),
            )
        for x in (-4.9, 0, 4.9):
            stone(art, p, h, x, 0.73, 0.12, 0.092, 0.08, 0.88, IRON)
        for z in (0.49, 0.99):
            stone(art, p, h, 0, 0.73, z, 10.04, 0.095, 0.071, IRON)
        pennant(art, p, 0.3, 0.66, 0.993, 1.53, 0.77)


def montjuic(k, art, walls, people):
    # A compressed diagonal vista leaves the through lane open past the fountains.
    p, h = frame(k, 12305, -28, -0.57)
    for side in (-1, 1):
        campanile(art, p, h, side * 13.71, -8.22)
    stone(art, p, h, 0, 32.7, -2, 48, 61, 1.77, OLD)
    for sign in (-1, 1):
        for j in range(1 if sign < 0 else 5):
            x = sign * (10.88 + 4.93 * j)
            rectangle(
                people,
                p,
                x,
                -12,
                0.13,
                5.04,
                2.21 if j % 2 else 2.04,
                (0.008, 0.009, 0.49, 0.49) if j % 2 else (0.506, 0.008, 0.989, 0.491),
            )
            for z in (0.47, 0.99):
                stone(art, p, h, x, -12.57, z, 5, 0.073, 0.06, IRON)
            for v in (-2.45, 2.45):
                stone(art, p, h, x + v, -12.57, 0.12, 0.09, 0.092, 0.92, IRON)
    pool(art, p, h)
    palau(art, p, h)
    exposition(k, art, walls, people)

    far = Painted(k, "peaks")
    at, _ = site(k, 12940, 40)
    previous = None
    for v in range(-800, 861, 36):
        peak = 18 + 39 * exp(-(((v + 125) / 255) ** 2)) + 5 * sin(v / 62)
        q = (at(175, v, -6), at(175, v, peak))
        if previous:
            far.face((previous[0], q[0], q[1], previous[1]), (LEAD, LEAD, IRON, IRON))
        previous = q
