"""Spectator terraces, the Louis II tunnel and the pit straight."""

from math import cos, sin

from bondi import beam, words
from iten_landmarks import site
from monaco_marina import (
    BLUE,
    CHALK,
    GLASS,
    IRON,
    NAVY,
    RED,
    SILVER,
    STONE,
    WHITE,
    parasol_pine,
    pennant,
)
from worldkit import lin


def grid(b, r, d):
    # Each box is open at the rear. Keep the 3D paint just above the asphalt.
    for side, offset in ((-1, 0), (1, 4)):

        def mark(s, t, y, u, c):
            p = r.pos
            b.quad(p(s, y, 0.031), p(t, y, 0.031), p(t, u, 0.031), p(s, u, 0.031))
            b.colours.extend([c] * 4)

        start = d + offset
        y = 2.56 * side
        for edge in (-1.18, 1.04):
            mark(start, start + 2.32, y + edge, y + edge + 0.14, CHALK)
        mark(start + 2.23, start + 2.4, y - 1.18, y + 1.18, CHALK)
        mark(start + 1.65, start + 1.79, y - 1.91, y + 1.91, lin(0xF4B72A))


def tunnel(k, art, light):
    # The inner bend is tiled. The outer edge opens to the water between piers.
    for d in range(4656, 4976, 8):
        a, h = site(k, d)
        e, _ = site(k, d + 8)

        def stripe(y, z, v, w, col, a=a, e=e):
            art.face((a(0, v, w), e(0, v, w), e(0, y, z), a(0, y, z)), (col,) * 4)

        for u, v, c in (
            (-0.14, 0.91, lin(0x5F5C58)),
            (0.91, 1.09, WHITE),
            (1.09, 1.36, lin(0xBD4939)),
            (1.36, 3.88, lin(0xCDC6AD)),
            (3.88, 5.38, lin(0x989487)),
        ):
            stripe(-6.49, u, -6.49, v, c)
        for y, v in ((-6.49, -4.79), (-4.79, -4.61), (-4.61, 4.63), (4.63, 4.79), (4.79, 7.59)):
            stripe(y, 5.38, v, 5.38, lin(0x474448 if abs(y - v) > 1 else 0x726559))
        for z in (1.99, 2.63, 3.27, 3.91, 4.55):
            beam(art, a(0, -6.45, z), e(0, -6.45, z), 0.05, 0.032, lin(0x8C8B82))
        for i in range(5):
            beam(art, a(1.59 * i, -6.45, 1.38), a(1.59 * i, -6.45, 4.56), 0.036, 0.046, lin(0x8C8B82))
        # Solid bearing and a chamfered reveal at the head of each opening.
        art.box(a(0, 6.76, -0.43), (1.08, 1.41, 5.84), h, lin(0xB4A385))
        beam(art, a(0, 6.78, 3.52), a(0, 5.01, 5.25), 1.05, 0.61, lin(0xD6CDB6))
        beam(art, a(0, -6.48, 4.36), a(0, -5.23, 5.26), 0.44, 0.63, lin(0x9A917C))
        beam(art, a(0, -6.49, 5.24), a(0, 7.56, 5.24), 0.43, 0.22, lin(0x655D56))
        for y in (-4.49, -3.84, 3.84):
            beam(art, a(0, y, 5.01), e(0, y, 5.01), 0.28, 0.21, IRON)
            for x in (1.19, 3.18, 5.17, 7.16):
                amber = y < -4
                tint = lin(0xE59B45) if amber else lin(0xFFF5DB)
                light.box(a(x, y, 4.82), (1.72 if amber else 1.25, 0.18, 0.13), h, tint)
        beam(art, a(0, 7.44, 4.35), e(0, 7.44, 4.35), 0.4, 2.43, lin(0x9E9482))
        if d % 32 == 0:
            art.box(a(0.17, -6.29, 0.91), (0.84, 0.43, 1.55), h, RED)
            art.box(a(0.17, -6.02, 1.89), (0.53, 0.14, 0.39), h, WHITE)
            art.box(a(0.17, -6.02, 1.23), (0.36, 0.21, 0.52), h, IRON)
            light.box(a(0, -6.01, 3.73), (0.63, 0.32, 0.38), h, lin(0x209F66))
    for d in (4656, 4976):
        a, h = site(k, d)
        art.box(a(0, 0, 5.35), (1.27, 15.23, 2.47), h, WHITE)
        art.box(a(-0.71, 0, 5.81), (0.24, 14.04, 1.31), h, NAVY)
        words(art, "LOUIS II", a(-0.86, 0, 6.03), (sin(h), -cos(h), 0), (0, 0, 1), 0.99, 10, 0xE5F2FF)
    for d in range(4668, 4976, 24):
        a, h = site(k, d, -7.65)
        art.box(a(0, 1.46, 5.47), (25, 20, 9.78), h, STONE)
        for z in (6.34, 9.18, 12.02):
            art.box(a(0, 11.66, z), (25.1, 0.6, 2.17), h, GLASS)
            art.box(a(0, 11.9, z + 1.99), (25.1, 2.1, 0.34), h, WHITE)


def marshal(art, a, h, x, y, z):
    orange = lin(0xFF5713)
    for side in (-1, 1):
        u = x + side * 0.136
        art.box(a(u, y, z), (0.17, 0.27, 0.121), h, IRON)
        beam(art, a(u, y, z + 0.12), a(u, y, z + 0.94), 0.175, 0.211, orange)
        beam(art, a(u, y, z + 0.37), a(u, y, z + 0.47), 0.191, 0.248, SILVER)
    art.tube(a(x, y, z + 0.76), 0.219, 0.285, 0.684, orange, orange, 9, orange)
    art.tube(a(x, y, z + 0.91), 0.24, 0.25, 0.119, WHITE, CHALK, 9)
    art.tube(a(x, y, z + 1.44), 0.144, 0.148, 0.24, lin(0x975A3E), lin(0xCA805C), 7)
    art.tube(a(x, y, z + 1.58), 0.173, 0.137, 0.13, IRON, IRON, 7)
    art.tube(a(x, y, z + 1.63), 0.192, 0.131, 0.15, WHITE, CHALK, 8, CHALK)
    beam(art, a(x - 0.21, y, z + 1.41), a(x - 0.39, y + 0.18, z + 1.66), 0.154, 0.129, orange)
    beam(art, a(x - 0.39, y + 0.18, z + 1.66), a(x - 0.32, y + 0.54, z + 1.51), 0.153, 0.133, orange)
    beam(art, a(x + 0.19, y, z + 1.4), a(x + 0.27, y + 0.223, z + 1.13), 0.157, 0.142, orange)
    beam(art, a(x + 0.27, y + 0.223, z + 1.13), a(x - 0.27, y + 0.54, z + 1.45), 0.157, 0.142, orange)
    art.tube(a(x - 0.32, y + 0.54, z + 1.41), 0.104, 0.1, 0.21, IRON, IRON, 7, IRON)


def spectator(art, a, x, y, z, n):
    skin = tuple(lin(c) for c in (0xB8694B, 0xE19D72, 0x874320, 0xF0B487))[n % 4]
    shirt = (RED, BLUE, CHALK, lin(0x10A49B), NAVY, lin(0xFEBC16), WHITE)[n % 7]
    shoulders = z + 0.59 + 0.106 * cos(n)
    art.tube(a(x, y, z), 0.17, 0.25, shoulders - z, shirt, shirt, 6, shirt)
    art.tube(a(x, y, shoulders), 0.118, 0.146, 0.24, skin, skin, 6, skin)
    top = shoulders + 0.22
    cap = (NAVY, RED, WHITE, STONE, IRON)[n % 5]
    art.tube(a(x, y, top), 0.168, 0.11, 0.103, cap, cap, 7, cap)
    if n % 3:
        art.tube(a(x, y + 0.079, top), 0.158, 0.155, 0.047, cap, cap, 7, cap)
    for s in (-1, 1):
        high = s == 1 and n % 3 == 1
        mid = a(x + s * 0.274, y + 0.086, shoulders + (0.19 if high else -0.26))
        beam(art, a(x + 0.164 * s, y, shoulders - 0.066), mid, 0.128, 0.13, shirt)
        beam(art, mid, a(x + s * 0.22, y + 0.262, shoulders + (0.48 if high else -0.22)), 0.1, 0.101, skin)


def grandstand(k, art, facades, panel):
    # Start at road level. A flight of silver steps between each pair of
    # blocks brings the spectators to the elevated street behind the stands.
    for d in range(1536, 1752, 18):
        a, h = site(k, d, -8.87)
        for x in (-8.18, 0, 8.18):
            for i in range(3):
                z = 1 + i * 2.74
                y = -4.37 * i
                beam(art, a(x, y, z), a(x, y, 0), 0.147, 0.134, SILVER)
                beam(art, a(x, y, z), a(x, -12.7, 0), 0.109, 0.133, IRON)
            beam(art, a(x, 0.31, 1.29), a(x, -13.09, 9.33), 0.224, 0.173, WHITE)
        for i in range(3):
            z = 1.22 + 2.68 * i
            y = -4.31 * i
            art.box(a(0, y - 2, z - 0.41), (17.74, 4.34, 0.48), h, NAVY)
            for step in range(4):
                art.box(a(0, y - 1.05 * step, z + 0.588 * step), (16.32, 1.22, 0.61), h, lin(0x224D9B))
            for n in range(8):
                art.box(a(-8.7, y - 0.52 * n, z + 0.294 * n), (1.19, 0.66, 0.318), h, SILVER)
            for p in range(4):
                x = p * 4.03 - 8.07
                panel(
                    facades,
                    (
                        a(x, y + 0.35, z + 0.57),
                        a(x + 4.03, y + 0.35, z + 0.57),
                        a(x + 4.03, y - 3.51, z + 3.38),
                        a(x, y - 3.51, z + 3.38),
                    ),
                    2,
                )
            if i == 0:
                for j in range(21):
                    if (j + d) % 11 not in (0, 1, 6):
                        spectator(art, a, -7.55 + 0.74 * j, 0.412, 1.79, d + 13 * j)
            for z0 in (0.33, 0.78):
                beam(art, a(-8.15, y + 0.71, z + z0), a(8.11, y + 0.71, z + z0), 0.052, 0.059, WHITE)
            for x in (-8.14, -4, 0, 4, 8.14):
                beam(art, a(x, y + 0.71, z), a(x, y + 0.71, z + 0.78), 0.065, 0.071, SILVER)
            for x in (-8.15, -9.19):
                beam(art, a(x, y + 0.53, z + 0.77), a(x, y - 3.28, z + 3.31), 0.072, 0.071, WHITE)
        if (d - 1536) % 54:
            y = -10.92
            for x in (-7.31, -0.43, 7.31):
                art.tube(a(x, y, 8.32), 0.1, 0.076, 3.24, IRON, IRON, 7, IRON)
                beam(art, a(x, y, 10.64), a(x, y + 1.95, 11.46), 0.089, 0.092, IRON)
            for j in range(10):
                art.box(a(-7.49 + 1.664 * j, y, 11.438), (1.672, 4.43, 0.18), h, RED if j % 2 else WHITE)
        for x in (-8.2, -0.76, 7.84):
            art.tube(a(x, -12.61, 7.98), 0.077, 0.055, 5.44, WHITE, WHITE)
            pennant(art, a, x, -12.61, 13.4, 2.24)
        if (d - 1536) % 36 == 0:
            art.box(a(0, 1, 0.64), (12.9, 0.24, 1.19), h, NAVY)
            words(art, "MONACO", a(0, 1.16, 0.84), (-cos(h), -sin(h), 0), (0, 0, 1), 0.93, 10, 0xF4E9CE)
        art.box(a(0, -18.56, 9.66), (18.33, 11.28, 1.26), h, STONE)
        art.box(a(0, -13.15, 11.01), (18.33, 0.63, 0.75), h, WHITE)
        parasol_pine(art, a, 4.27, -16.86, 10.92, 6.42, 3.78)
    a, h = site(k, 1632, -6.99)
    art.box(a(0.3, 0, -0.06), (2.88, 1.83, 1.61), h, NAVY)
    art.box(a(0.3, 0, 1.36), (2.96, 1.88, 0.16), h, WHITE)
    marshal(art, a, h, 0.32, 0, 1.55)
    for x in (-1.08, 1.64):
        beam(art, a(x, -0.8, 2.43), a(x, 0.81, 2.43), 0.061, 0.072, SILVER)
        for y in (-0.83, 0.81):
            art.tube(a(x, y, 1.51), 0.04, 0.04, 0.94, SILVER, SILVER, 7)


def pit_building(k, art, facades, panel):
    # Turn the stacked pit garages face-on to the grid for this ride.
    for d in range(6440, 6728, 18):
        a, h = site(k, d, 9.73)
        art.box(a(0, 5.63, -0.19), (18.4, 10.72, 6.14), h, WHITE)
        panel(facades, (a(-8.99, 0.26, 0.02), a(8.99, 0.26, 0.02), a(8.99, 0.26, 5.51), a(-8.99, 0.26, 5.51)), 1)
        for j in (-1, 0, 1):
            u = 6 * j
            art.box(a(u - 2.84, 0.12, -0.14), (0.43, 0.89, 4.63), h, WHITE)
            for rise, width in ((3.39, 5.59), (3.78, 5.59), (4.17, 5.59)):
                art.box(a(u, 0.03, rise), (width, 0.23, 0.17), h, SILVER)
            art.box(a(u, 0.02, 4.39), (5.91, 0.64, 1.01), h, (NAVY, RED, IRON)[j + 1])
            words(
                art,
                str(10 + 3 * ((d - 6440) // 18) + j),
                a(u, -0.32, 4.58),
                (cos(h), sin(h), 0),
                (0, 0, 1),
                0.68,
                4,
                0xFFFFFF,
            )
        for z in (5.55, 9.26):
            art.box(a(0, 4.14, z + 0.19), (18.17, 8.7, 3.71), h, GLASS)
            art.box(a(0, 3.81, z), (18.59, 10.67, 0.31), h, CHALK)
            art.box(a(0, -1.5, z - 0.25), (18.62, 0.16, 0.5), h, RED)
            for j in range(10):
                x = -9 + 1.8 * j
                art.face(
                    (
                        a(x, -0.39, z + 0.32),
                        a(x + 1.8, -0.39, z + 0.32),
                        a(x + 1.8, -1.13, z + 3.55),
                        a(x, -1.13, z + 3.55),
                    ),
                    (NAVY, GLASS, BLUE, BLUE),
                )
                beam(art, a(x, -0.39, z + 0.32), a(x, -1.13, z + 3.55), 0.118, 0.135, WHITE)
                beam(art, a(x, -1.48, z + 0.28), a(x, -1.48, z + 1.33), 0.05, 0.06, SILVER)
            for rise in (0.67, 0.97, 1.34):
                beam(art, a(-9.24, -1.48, z + rise), a(9.24, -1.48, z + rise), 0.059, 0.076, WHITE)
        art.box(a(0, 4.31, 12.9), (18.54, 12.7, 0.48), h, WHITE)
        art.box(a(0, -2.03, 13.17), (18.54, 0.19, 0.17), h, RED)
        art.tube(a(0, -1.5, 13.2), 0.062, 0.048, 3.73, WHITE, CHALK)
        pennant(art, a, 0, -1.5, 16.91, 2.37)
        for x in (-8.96, 0, 8.96):
            art.box(a(x, -1.39, 1.24), (0.24, 0.42, 4.15), h, SILVER)


def gantry(k, art):
    a, h = site(k, 6560)
    for y in (-6.7, 6.65):
        for x in (-0.33, 0.33):
            art.box(a(x, y, -0.19), (0.22, 0.43, 8.12), h, IRON)
        for i in range(8):
            for side in (-1, 1):
                beam(art, a(side * 0.32, y, i), a(-side * 0.32, y, i + 0.96), 0.079, 0.089, SILVER)
    art.box(a(0, 0, 7.64), (1.05, 13.82, 1.72), h, NAVY)
    art.box(a(-0.54, 0, 7.47), (0.167, 13.87, 0.204), h, RED)
    for x in (-0.51, 0.51):
        beam(art, a(x, -6.75, 10.04), a(x, 6.75, 10.04), 0.065, 0.069, SILVER)
        for i in range(-6, 7):
            beam(art, a(x, i, 9.36), a(x, i, 10.04), 0.065, 0.067, SILVER)
    words(art, "MONACO", a(-0.57, 0, 7.83), (sin(h), -cos(h), 0), (0, 0, 1), 1.48, 12.76, 0xFFF4DA)
    # LED display (the digits themselves follow the race time) and start lights.
    art.box(a(0, -3.49, 5.52), (1.19, 4.63, 1.89), h, IRON)
    art.box(a(0, 1.92, 4.64), (1.17, 5.84, 2.78), h, IRON)
    for i in range(5):
        y = -0.29 + 1.11 * i
        art.box(a(-0.63, y, 4.71), (0.16, 0.99, 2.62), h, lin(0x12151D))
        for z in (5.15, 6.06, 6.96):
            for j in range(8):

                def at(t, y=y, z=z):
                    return a(-0.759, y + 0.35 * cos(t * 0.78539816), z + 0.35 * sin(t * 0.78539816))

                c = lin(0x68212C if z != 6.96 else 0x166A52)
                art.face((a(-0.759, y, z), at(j + 1), at(j)), (c,) * 3)
                beam(art, at(j), at(j + 1), 0.046, 0.035, SILVER)

    # Projecting starter seat and a short enclosed stair beside the central post.
    a, h = site(k, 6554, 7.71)
    art.box(a(0, 0.08, 0), (0.79, 1.04, 2.76), h, IRON)
    art.box(a(0, -0.27, 2.76), (3.11, 2.37, 0.97), h, WHITE)
    art.box(a(0, -0.27, 3.73), (2.91, 2.09, 1.19), h, GLASS)
    art.box(a(0, -0.27, 4.92), (3.36, 2.54, 0.31), h, WHITE)
    for i in (-1, 0, 1):
        art.box(a(1.32 * i, -1.34, 3.68), (0.13, 0.13, 1.28), h, CHALK)
    for i in range(9):
        art.box(a(-4.78 + 0.37 * i, 0.01, 0.31 * i), (0.39, 1.14, 0.31), h, SILVER)
    for y in (-0.58, 0.6):
        beam(art, a(-4.94, y, 1.14), a(-1.52, y, 3.72), 0.067, 0.059, SILVER)
        for i in range(4):
            beam(art, a(-4.76 + i, y, 0.16 + 0.74 * i), a(-4.76 + i, y, 1.28 + 0.74 * i), 0.07, 0.07, SILVER)
