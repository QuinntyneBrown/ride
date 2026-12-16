"""Place du Casino. Terrace, garden, colonnade and copper roofs."""

from itertools import pairwise
from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, site
from monaco_marina import (
    BRASS,
    CHALK,
    GLASS,
    IRON,
    STONE,
    WHITE,
    parasol_pine,
    terrace,
)
from worldkit import lin

PALE = lin(0xF0D8AC)
COPPER = lin(0x557C70)


def light_post(art, a, x, y, base):
    for z, r0, r1, h in (
        (0, 0.25, 0.26, 0.35),
        (0.35, 0.18, 0.11, 0.96),
        (1.31, 0.108, 0.071, 2.52),
        (3.83, 0.134, 0.14, 0.29),
    ):
        art.tube(a(x, y, base + z), r0, r1, h, IRON, IRON, 10, IRON)
    for j in (-1, 0, 1):
        dx = x + j * 0.51
        z = base + 4.22 - abs(j) * 0.53
        beam(art, a(x, y, base + 3.38), a(dx, y, z), 0.07, 0.07, IRON)
        art.tube(a(dx, y, z), 0.141, 0.227, 0.42, WHITE, CHALK, 7)
        art.tube(a(dx, y, z + 0.42), 0.261, 0.057, 0.28, IRON, IRON, 7, BRASS)


def palm(palms, a, x, y, z, h):
    for angle in (0.19, 1.69):
        dx = h * cos(angle)
        dy = h * sin(angle)

        # The lower right of the atlas is a second silhouette of the Rock.
        # Keep the full spread of the upper fronds while trimming the trunk.
        def edge(u, v, dx=dx, dy=dy):
            return a(x + (u - 0.312) * dx, y + (u - 0.312) * dy, z + v * h)

        for v, top, u in ((0, 0.25, 0.515), (0.25, 0.471, 0.548), (0.471, 1, 0.643)):
            picture(
                palms,
                (edge(0, v), edge(u, v), edge(u, top), edge(0, top)),
                ((0, v), (u, v), (u, top), (0, top)),
            )


def dome(art, a, h, x):
    y = -2.71
    art.box(a(x, y, 10.24), (5.13, 5.18, 5.97), h, PALE)
    for off in (-1, 1):
        for u in (-1, 1):
            art.tube(a(x + off * 2.41, y + u * 2.46, 3.59), 0.38, 0.26, 12.51, STONE, WHITE)
            for up in (7.01, 11.83, 15.89):
                art.tube(a(x + off * 2.41, y + u * 2.46, up), 0.41, 0.52, 0.44, WHITE, PALE, 9, WHITE)
    for depth, z, high, tint in (
        (5.71, 16.04, 0.62, WHITE),
        (5.96, 16.66, 0.25, BRASS),
        (5.28, 16.91, 0.89, PALE),
    ):
        art.box(a(x, y, z), (depth, depth, high), h, tint)
    rings = ((17.8, 2.81), (18.31, 2.75), (19.37, 2.43), (20.31, 1.42), (20.69, 0.63))
    for (z, r), (u, s) in pairwise(rings):
        art.tube(a(x, y, z), r, s, u - z, COPPER, lin(0x88A28E), 18, COPPER)
        for j in range(12):
            vx = cos(tau * j / 12)
            vy = sin(tau * j / 12)
            beam(art, a(x + vx * r, y + vy * r, z), a(x + vx * s, y + vy * s, u), 0.093, 0.098, BRASS)
    for z, r, s, u, tint in (
        (20.69, 0.62, 0.5, 1.05, COPPER),
        (21.74, 0.69, 0.19, 0.71, BRASS),
        (22.45, 0.12, 0.046, 1.72, COPPER),
    ):
        art.tube(a(x, y, z), r, s, u, tint, tint, 10, tint)


def canopy(art, a):
    for x in (-8.18, -2.89, 2.89, 8.18):
        for y in (0.49, 4.32):
            art.tube(a(x, y, 0.4), 0.196, 0.12, 5.28, IRON, IRON)
            art.tube(a(x, y, 5.47), 0.18, 0.44, 0.68, IRON, IRON)
            for side in (-1, 1):
                beam(art, a(x, y, 4.92), a(x + 1.1 * side, y, 6.14), 0.088, 0.084, IRON)
    for j in range(16):
        x = -8.56 + j * 1.07
        y = 4.36 - 0.007 * x * x
        rise = 6.22 + 0.41 * cos(pi * x / 17)
        art.face(
            (a(x, 0.03, 6.05), a(x + 1.08, 0.03, 6.05), a(x + 1.08, y, rise), a(x, y, rise)),
            (GLASS, GLASS, lin(0x67989C), lin(0x67989C)),
        )
        beam(art, a(x, 0.0, 6.08), a(x, y, rise + 0.046), 0.097, 0.106, COPPER)
        beam(art, a(x, y, rise), a(x + 1.08, y, rise), 0.127, 0.214, IRON)
        beam(art, a(x, y, rise - 0.197), a(x + 1.08, y, rise - 0.197), 0.128, 0.057, BRASS)


def square(k, art, casino, palms):
    for d in range(3156, 3368, 4):
        a, h = site(k, d, -19.48)
        art.box(a(0, 0, -0.31), (4.23, 27.5, 0.412), h, lin(0xDDD0B8))
        if d % 16 == 0:
            light_post(art, a, 0, 12.02, 0.1)
    # Fountain and shallow raised walk. The jets are drawn by the rider's clock.
    a, h = site(k, 3248, -13.5)
    for radius, z, height, tint in (
        (6.16, 0.068, 0.086, PALE),
        (5.76, 0.153, 0.073, WHITE),
        (4.95, 0.226, 0.095, lin(0xC4D0C5)),
    ):
        art.tube(a(0, 0, z), radius, radius, height, tint, tint, 44, tint)
    for side in (-1, 1):
        for i in range(4):
            x = side * (7.12 + 2.26 * i)
            y = -0.09 + 0.38 * sin(0.57 * x)
            art.box(a(x, y, 0.06), (2.26, 4.07, 0.36), h, WHITE)
            art.box(a(x, y, 0.42), (2.24, 3.54, 0.67), h, lin(0x377235))
            for j in range(5):
                col = lin(0xCE3E69 if j % 2 else 0xFFF4DE)
                art.tube(a(x - 0.84 + 0.414 * j, y + 1.57, 1), 0.19, 0.26, 0.327, col, col, 6, col)
    for d, off, height in (
        (3206, -10, 12),
        (3214, -13, 8.5),
        (3226, -13, 11.2),
        (3230, -17.5, 14.2),
        (3260, -9.34, 10.9),
        (3264, -11.97, 8.6),
        (3288, -13.2, 11.93),
    ):
        a, h = site(k, d, off)
        art.tube(a(0, 0, 0.09), 1.29, 1.23, 0.41, STONE, WHITE, 15, lin(0x638647))
        palm(palms, a, 0, 0, 0.41, height)
    for d in (3172, 3192, 3300, 3308, 3320):
        a, h = site(k, d, -12.3)
        parasol_pine(art, a, 0, 0, 0.1, 9.61 + 1.36 * sin(d), 3.51)

    # Keep the photographed stucco between the new towers, canopy and stairs.
    a, h = terrace(k, 3260, -25, 0.69)
    art.box(a(0, -6.47, -0.12), (42.2, 12.86, 11.08), h, STONE)
    art.box(a(0, -5.85, 10.96), (25.6, 11.6, 2.48), h, PALE)
    art.roof(a(0, -5.86, 13.44), 25.84, 11.92, 3.76, h, COPPER)
    picture(
        casino,
        (a(22, 0.06, 0.45), a(-22, 0.06, 0.45), a(-22, 0.06, 23.45), a(22, 0.06, 23.45)),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    for i in range(3):
        art.box(
            a(0, 1.49 + i * 0.55, 0.09 + i * 0.13),
            (27.4 - 1.38 * i, 8.24 - 1.29 * i, 0.16),
            h,
            (WHITE, STONE, PALE)[i],
        )
    for side in (-1, 1):
        dome(art, a, h, side * 9.61)
        for y in (-2.21, -6.44, -10.67):
            for z in (1.22, 6.49):
                art.box(a(side * 21.16, y, z), (0.19, 1.95, 3.35), h, GLASS)
                art.box(a(side * 21.19, y, z), (0.29, 0.116, 3.35), h, WHITE)
                art.box(a(side * 21.27, y, z - 0.23), (0.59, 2.46, 0.36), h, WHITE)
                art.box(a(side * 21.21, y, z + 3.37), (0.31, 2.26, 0.25), h, PALE)
        for y in (-0.39, -4.43, -8.5, -12.54):
            art.tube(a(side * 21.18, y, 0.0), 0.42, 0.319, 10.76, PALE, WHITE, 9, PALE)
        art.box(a(side * 16.82, -6.46, 10.68), (9.96, 13.54, 0.59), h, WHITE)
        art.roof(a(side * 16.82, -6.46, 11.27), 9.45, 13.23, 2.04, h, COPPER)
        for x in (-4.86, 0.0, 4.86):
            for i in range(6):
                t = pi * (i + (6 if side == 1 else 0)) / 12
                u = t + pi / 12
                beam(
                    art,
                    a(x + 2.02 * cos(t), 0.251, 10.48 + 1.86 * sin(t)),
                    a(x + 2.02 * cos(u), 0.251, 10.48 + 1.86 * sin(u)),
                    0.26,
                    0.25,
                    PALE,
                )
        for j in (17.78, 20.63):
            art.tube(a(j * side, 0.46, 0.38), 0.415, 0.266, 10.43, STONE, WHITE)
        light_post(art, a, side * 10.31, 4.92, 0.53)
        beam(art, a(0, 0.19, 17.62), a(side * 6.53, 0.19, 13.87), 0.42, 0.51, WHITE)
    canopy(art, a)
