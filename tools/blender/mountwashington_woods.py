"""Woodland approach, early toll house, Hideaway porch and Radiator Spring."""

from math import cos, pi, sin

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin

WOOD = lin(0x744B2F)
LOG = lin(0xA26A3B)
GREEN = lin(0x164F38)
WHITE = lin(0xFFFBDF)
GLASS = lin(0x354858)
BARK = lin(0x4C3B29)
STEEL = lin(0xB9C4C5)
SLATE = lin(0x353941)
BRASS = lin(0xCF9742)


def terrace(k, d, off, yaw):
    """Frame a ledge's level cut in the same local coordinates as the road."""
    p, h = site(k, d, off)

    def at(x, y, z=0):
        return p(x * cos(yaw) - y * sin(yaw), x * sin(yaw) + y * cos(yaw), z)

    return at, h + yaw


def tree(mesh, a, x, y, z, r, high, kind, angle):
    u = kind / 3
    for th in (angle, angle + 1.48):
        dx = r * cos(th)
        dy = r * sin(th)
        v = 0.078 if kind != 2 else 0.035
        picture(
            mesh,
            (a(x - dx, y - dy, z), a(x + dx, y + dy, z), a(x + dx, y + dy, z + high), a(x - dx, y - dy, z + high)),
            ((u + 0.003, v), (u + 1 / 3 - 0.003, v), (u + 1 / 3 - 0.003, 0.99), (u + 0.003, 0.99)),
        )


def birch(a, art, rng):
    pale = lin(0xDBD8BD)
    for j in range(3):
        x = j * 0.36
        u = rng.uniform(-1.6, 1.75)
        start = a(x, 0, -1)
        top = a(x + u, 0.7, 7.7)
        beam(art, start, top, 0.21, 0.23, pale)
        for q in range(7):
            t = 0.1 + q * 0.104
            beam(
                art,
                a(x + t * u - 0.11, 0.7 * t, 8.7 * t - 1),
                a(x + t * u + 0.09, 0.7 * t, 8.7 * t - 0.98),
                0.24,
                0.061,
                BARK,
            )
        fork = a(x + 0.61 * u, 0.43, 4.31)
        beam(art, fork, a(x + u + 1, -0.3, 6.84), 0.12, 0.14, pale)


def forest(k, woods, art):
    rng = k.rng
    for d in range(-62, 6332, 7):
        for side in (-1, 1):
            for row in range(3):
                off = side * rng.uniform(8 + row * 12, 16 + row * 12)
                at = d + rng.uniform(-3, 3)
                if (42 < at < 143 and abs(off) < 23) or (3613 < at < 3654 and side < 0 and abs(off) < 14):
                    continue
                a, _ = site(k, at, off)
                kind = int(rng.random() < 0.22) if d < 2590 else (1 if d < 4660 else 2)
                r = min(abs(off) - 4.92, rng.uniform(3.67, 6.4) if kind != 2 else rng.uniform(1, 2.72))
                high = rng.uniform(8, 15) if kind != 2 else rng.uniform(1.33, 3.38)
                slope = 0.17 if side < 0 else -0.12
                if at > 4600:
                    slope = 0.31 if side < 0 else -0.52
                foot = (abs(off) - 5) * slope
                if abs(off) < 21 and (d < 156 or 3612 < d < 3656):
                    foot = 0
                tree(woods, a, 0, 0, foot - 1.25 - row * 1.81, r, high + row * 2, kind, rng.uniform(-0.24, 0.32))
                if kind == 2 and row == 0:
                    tree(woods, a, 1.9, 0, foot - 0.65, r * 0.85, high * 0.8, 2, -0.3)
    for d in (59, 78, 83, 91, 111, 117, 122, 152):
        for side in (1, -1):
            a, _ = site(k, d, side * rng.uniform(19, 22))
            birch(a, art, rng)
            tree(woods, a, 0.65, 0.17, 1.42, 4.3, rng.uniform(9, 14), 0, 0.33)
    for d in (81, 83, 87, 131, 133):
        for side in (-1, 1):
            a, _ = site(k, d, side * (10 + cos(d)))
            tree(woods, a, 0, 0, -0.77, 3.53, 12 + sin(d) * 1.43, 0, 0.22)
    for d in (3603, 3613, 3627, 3644, 3651):
        for side in (-1, 1):
            a, _ = site(k, d, side * (10 + 1.5 * sin(d)))
            tree(woods, a, 0, 0, -0.83, 3.3, 8 + 1.24 * sin(d), 1, -0.43)
    for d in range(-40, 5030, 6):
        side = 1 if d % 4 else -1
        off = rng.uniform(5.28, 7.81)
        if 66 < d < 125 or 3610 < d < 3656:
            continue
        a, _ = site(k, d, off * side)
        rise = (off - 5) * (0.14 if side < 0 else -0.13)
        for t in range(3):
            r = rng.uniform(0.18, 0.64)
            art.tube(a(t * 0.64, 0, rise - 0.39), r, 0.12, r + 0.24, lin(0x374329), lin(0x88953D), 5)


def sash(art, a, h, x, y, z, w, height):
    art.box(a(x, y, z), (w, 0.18, height), h, GREEN)
    front = y + 0.1
    art.box(a(x, front, z + 0.11), (w - 0.24, 0.075, height - 0.22), h, GLASS)
    art.box(a(x, front + 0.05, z + 0.08), (0.053, 0.054, height - 0.16), h, WHITE)
    for dy in (height / 3, 2 * height / 3):
        art.box(a(x, front + 0.05, z + dy), (w - 0.2, 0.054, 0.05), h, WHITE)
    art.box(a(x, front, z - 0.034), (w + 0.19, 0.27, 0.1), h, GREEN)


def barrel(a, art, x, y, seed):
    art.tube(a(x, y), 0.37, 0.466, 0.68, WOOD, LOG, 12, BARK)
    for z, r in ((0.11, 0.405), (0.51, 0.449), (0.603, 0.477)):
        art.tube(a(x, y, z), r, r, 0.062, SLATE, SLATE, 12)
    for i in range(17):
        th = 2.41 * i
        w = 0.12 + 0.31 * cos(i * 2.21)
        petal = lin((0xF45A45, 0xFFC555, 0xF56A9B)[(i + seed) % 3])
        p = a(x + w * cos(th), y + w * sin(th), 0.67)
        art.tube(p, 0.121, 0.072, 0.155, GREEN, lin(0x749034), 6, petal)
        art.tube((p[0], p[1], p[2] + 0.121), 0.042, 0.094, 0.12, petal, petal, 7, petal)


def toll(k, art):
    a, h = terrace(k, 103, -11.7, 0.938)
    art.box(a(0, 0.12, -1.9), (10.8, 8, 1.94), h, lin(0x958B74))
    art.box(a(0, 0, 0), (7.1, 4.55, 3.67), h, WHITE)
    for i in range(31):
        art.box(a(i * 0.228 - 3.42, 2.28), (0.052, 0.085, 3.65), h, lin(0xE7E4CF))
    art.roof(a(0, 0, 3.65), 7.53, 4.91, 1.88, h, SLATE)
    for side in (-1, 1):
        end = side * 3.93
        art.face((a(end, -2.66, 3.64), a(end, 2.66, 3.64), a(end, 0, 5.43)), (WHITE,) * 3)
        for v in (-1.14, 1.22):
            art.box(a(3.53 * side, v, 1.12), (0.165, 1.174, 1.55), h, GREEN)
            art.box(a(3.61 * side, v, 1.23), (0.081, 0.95, 1.29), h, GLASS)
            art.box(a(3.66 * side, v, 1.23), (0.05, 0.058, 1.32), h, WHITE)
            art.box(a(3.66 * side, v, 1.83), (0.06, 0.97, 0.059), h, WHITE)
        sash(art, a, h, 2.23 * side, 2.3, 1.03, 1.46, 1.65)
    art.box(a(0, 2.31, 0.12), (1.32, 0.22, 2.49), h, GREEN)
    for i in range(3):
        for j in range(2):
            art.box(a((i - 1) * 0.347, 2.43, 1.28 + j * 0.556), (0.278, 0.048, 0.48), h, GLASS)
    art.box(a(0.477, 2.489, 1.04), (0.093, 0.11, 0.14), h, BRASS)
    art.box(a(0, 2.8, 0.07), (1.9, 1.03, 0.175), h, lin(0x867C70))
    art.box(a(0, 2.387, 2.85), (3.34, 0.16, 0.533), h, GREEN)
    words(art, "TOLL HOUSE", a(0, 2.482, 2.99), (-cos(h), -sin(h), 0), (0, 0, 1), 0.365, 3.02, 0xFFF4C7)
    for i in range(12):
        art.box(a(-1.82, -0.44, 4.87 + i * 0.154), (0.62, 0.693, 0.15), h, lin(0x9B4B34))
    art.box(a(-1.82, -0.44, 6.71), (0.738, 0.819, 0.19), h, SLATE)
    barrel(a, art, 2, 3, 1)


def porch(k, art):
    a, h = terrace(k, 111, 14, -0.76)
    art.box(a(0, -0.3, -2.45), (14.6, 10, 2.47), h, lin(0x797465))
    art.box(a(0, 0), (12, 5.8, 4.49), h, WOOD)
    for x in (-6, 6):
        for i in range(14):
            art.box(a(x, 0, 0.27 + 0.27 * i), (0.134, 5.88, 0.242), h, LOG)
        for y in (-1.72, 0.22, 1.85):
            art.box(a(x, y, 1.46), (0.24, 1.02, 1.54), h, GREEN)
            art.box(a(x, y, 1.59), (0.28, 0.79, 1.29), h, GLASS)
            art.box(a(x, y, 2.16), (0.31, 0.78, 0.058), h, WHITE)
    art.roof(a(0, 0, 4.44), 12.46, 6.36, 2.02, h, GREEN)
    for n in range(14):
        art.box(a(0, -2.93, 0.26 + n * 0.27), (12.19, 0.2, 0.24), h, LOG)
    for x in (-3.14, 3.14):
        art.box(a(x, -3.04, 1.23), (2.73, 0.21, 1.98), h, GREEN)
        art.box(a(x, -3.16, 1.35), (2.46, 0.08, 1.71), h, GLASS)
        for j in (-1, 0, 1):
            art.box(a(x + j * 0.616, -3.226, 1.35), (0.079, 0.081, 1.71), h, WHITE)
    art.box(a(0, -3.09, 0.3), (1.56, 0.234, 2.6), h, GREEN)
    art.box(a(0, -3.23, 1.51), (1.23, 0.045, 1.13), h, GLASS)
    art.box(a(0, -4.51, 0.035), (12.53, 3.07, 0.27), h, LOG)
    for x in range(-6, 7, 3):
        art.tube(a(x, -5.71, 0.25), 0.15, 0.14, 3.59, WOOD, LOG, 8)
        beam(art, a(x, -5.71, 3), a(x + 0.76, -5.71, 3.66), 0.12, 0.14, WOOD)
    beam(art, a(-6.53, -5.72, 3.71), a(6.53, -5.72, 3.71), 0.192, 0.34, LOG)
    for i in range(27):
        x = i * 0.49 - 6.37
        beam(art, a(x, -2.6, 4.75), a(x, -6.33, 3.73), 0.483, 0.125, GREEN)
    art.box(a(0, -5.95, 3.16), (5.54, 0.18, 0.79), h, GREEN)
    words(art, "HIDEAWAY SHOP", a(0, -6.052, 3.39), (cos(h), sin(h), 0), (0, 0, 1), 0.48, 5.12, 0xFFF3CB)
    for x in (-3.32, 3.32):
        barrel(a, art, x, -6.58, int(x))
        art.box(a(x, -4.38, 0.66), (0.96, 0.86, 0.144), h, LOG)
        for t in range(6):
            beam(
                art, a(x - 0.431 + t * 0.17, -4.09, 0.76), a(x - 0.431 + t * 0.17, -3.86, 1.86), 0.134, 0.084, LOG
            )
        for side in (-1, 1):
            beam(art, a(x + side * 0.39, -4.4, 0.29), a(x + side * 0.39, -4.4, 1.04), 0.13, 0.13, WOOD)
            art.box(a(x + side * 0.412, -4.4, 1.04), (0.184, 1, 0.071), h, LOG)
    # The red petrol pump by the porch.
    p = -4.92
    red = lin(0xB92618)
    art.tube(a(p, -6.71, 0.04), 0.55, 0.39, 0.25, SLATE, SLATE, 12, SLATE)
    art.box(a(p, -6.71, 0.27), (0.796, 0.563, 1.841), h, red)
    art.box(a(p, -7.018, 1.32), (0.67, 0.047, 0.641), h, WHITE)
    art.box(a(p, -7.054, 1.69), (0.52, 0.033, 0.14), h, SLATE)
    art.tube(a(p, -6.71, 2.09), 0.346, 0.312, 0.27, red, red, 12, WHITE)
    for j in range(11):
        v = j * pi / 10
        beam(
            art,
            a(p + 0.6 + 0.23 * cos(v), -6.71, 1.58 - 1.18 * sin(v)),
            a(p + 0.6 + 0.23 * cos(v + 0.315), -6.71, 1.58 - 1.18 * sin(v + 0.315)),
            0.064,
            0.067,
            SLATE,
        )


def shoulder(k, art, at, side, start, stop, edge, reach):
    """Apron connecting the paved shoulder to a level entrance."""
    z = k.road.pos(at)[2]
    for n in range(start, stop):
        v0 = reach + 0.32 * sin(0.91 * n)
        v1 = reach + 0.32 * sin(0.91 * (n + 1))

        def p(x, y):
            u, v, h = k.road.pos(x, y * side, 0.019)
            return u, v, h if y < 5 else z - 0.03

        left = p(n, edge)
        right = p(n + 1, edge)
        gravel = lin(0xBD9F79)
        art.face((left, right, p(n + 1, v1), p(n, v0))[::side], (gravel,) * 4)
        # Taper the exposed sides into the grass.
        if n == start or n == stop - 1:
            base = left if n == start else right
            t = p(n, v0) if n == start else p(n + 1, v1)
            a = k.road.pos(n, side * v0, -0.19)
            art.face((base, t, a), (gravel,) * 3)
            art.face((a, t, base), (gravel,) * 3)


def meadow(k, art):
    for d in range(65, 127):
        for side in (-1, 1):
            off = 5.4 + abs(sin(d * 0.18)) * 0.62
            if (side < 0 and 92 < d < 110) or (side > 0 and 100 < d < 119):
                continue
            a, _ = site(k, d, off * side)
            for n in range(5):
                x = n * 0.24
                height = 0.155 + 0.14 * sin(n * 1.58 + d)
                tint = lin(0x947037 if n % 3 == 0 else 0x768135)
                tip = a(x + 0.09, 0, height)
                art.face((a(x - 0.077, 0, -0.29), tip, a(x + 0.074, 0.03, -0.29)), (WOOD, tint, tint))
                if d % 7 == 1:
                    art.tube(tip, 0.052, 0.081, 0.064, tint, BRASS, 5, lin(0xFFCC35))


def clearing(k, art):
    shoulder(k, art, 103, -1, 96, 104, 4.88, 9)
    shoulder(k, art, 111, 1, 103, 110, 4.87, 11.7)
    shoulder(k, art, 3636, -1, 3629, 3639, 4.82, 7.47)
    meadow(k, art)
    toll(k, art)
    porch(k, art)
    a, h = site(k, 96, -5.8)
    for side in (-1, 1):
        art.box(a(side * 2.77, 0, -0.545), (0.154, 0.154, 2.57), h, WOOD)
    for z in (0.386, 0.782):
        art.box(a(0, 0, z), (5.61, 0.11, 0.158), h, LOG)
    beam(art, a(-2.77, 0, 1.85), a(2.77, 0, 1.85), 0.041, 0.041, WHITE)


def radiator(k, art):
    a, h = terrace(k, 3636, -6.85, 0.91)
    art.box(a(0, 0, -1.47), (4.42, 2.55, 1.48), h, lin(0x817661))

    # The hose hangs over the centre of the blue half-pipe.
    def rim(x, n):
        return a(x, 0.487 * cos(n * pi / 14), 0.99 - 0.482 * sin(n * pi / 14))

    for i in range(14):
        art.face((rim(-1.61, i), rim(1.61, i), rim(1.61, i + 1), rim(-1.61, i + 1)), (lin(0x147ABE),) * 4)
        for x in (-1.61, 1.61):
            art.face((rim(x, i), rim(x, i + 1), a(x, 0, 0.99)), (lin(0x005C9D),) * 3)
    art.face(
        (a(-1.61, -0.457, 0.87), a(1.61, -0.457, 0.87), a(1.61, 0.457, 0.87), a(-1.61, 0.457, 0.87)),
        (lin(0x86D9E5),) * 4,
    )
    for side in (-1, 1):
        art.box(a(0, side * 0.486, 0.954), (3.42, 0.068, 0.099), h, lin(0x37A9ED))
        art.box(a(1.45 * side, 0, -0.31), (0.28, 0.29, 1.6), h, WOOD)
        art.box(a(1.45 * side, 0, 0.37), (0.3, 1.28, 0.2), h, LOG)
        art.box(a(1.73 * side, -0.67, -0.3), (0.18, 0.18, 2.86), h, WOOD)
    beam(art, a(0, -0.49, 0.18), a(0, -0.49, 1.84), 0.109, 0.112, SLATE)
    beam(art, a(0, -0.49, 1.86), a(0, 0, 1.86), 0.11, 0.116, SLATE)
    beam(art, a(0, 0, 1.915), a(0, 0, 1.63), 0.117, 0.11, SLATE)
    art.box(a(0, -0.73, 2.01), (3.93, 0.26, 0.93), h, WOOD)
    for label, z, size in (("RADIATOR SPRING", 2.55, 0.32), ("WATER FOR RADIATOR ONLY", 2.19, 0.238)):
        words(art, label, a(0, -0.576, z), (-cos(h), -sin(h), 0), (0, 0, 1), size, 3.6, 0xFFDF93)
    for d in range(3582, 3667):
        for j in range(5):
            r = k.rng.uniform(0.024, 0.128)
            p = k.road.pos(d + j * 0.15, -k.rng.uniform(3.91, 5.13), 0.006)
            art.tube(p, r, r * 0.5, r * 0.36, lin(0x625A4D), lin(0xA68F6F), 5, lin(0xD1BB98))
