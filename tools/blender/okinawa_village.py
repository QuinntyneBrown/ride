"""Buildings and roadside construction on Route 58 and the village sprint."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, site
from worldkit import lin

UV = ((0, 0), (1, 0), (1, 1), (0, 1))
CREAM = lin(0xFFECCE)
WOOD = lin(0x6C3C25)
ROOF = lin(0xC54521)
FELT = lin(0x672D28)
SHADE = lin(0x3B2721)
LIME = lin(0xCEBB98)
STEEL = lin(0xADBCB8)
RED = lin(0xE3181A)
YELLOW = lin(0xFFBD0C)


def tile(col, row, width=1):
    """Four columns. The sign atlas is numbered down from the top."""
    u = col * 0.25 + 0.001
    v = 1 - row * 0.25 - 0.001
    return ((u, v - 0.248), (u + 0.25 * width - 0.002, v - 0.248), (u + 0.25 * width - 0.002, v), (u, v))


def facing(a, x, y, z, width, height):
    """Panel facing the oncoming bike."""
    return (
        a(x, y + width / 2, z),
        a(x, y - width / 2, z),
        a(x, y - width / 2, z + height),
        a(x, y + width / 2, z + height),
    )


def facade(a, x, y, z, width, height):
    """Front of a house on the right of the rider."""
    return (
        a(x - width / 2, y, z),
        a(x + width / 2, y, z),
        a(x + width / 2, y, z + height),
        a(x - width / 2, y, z + height),
    )


def hip(art, a, h, length, depth, z, rise, detail=False):
    """A long thin ridge, four tiled faces and white plaster hip rolls."""
    l, w = length / 2, depth / 2
    r = l - 0.9 * w
    art.box(a(0, 0, z - 0.15), (length, depth, 0.14), h, FELT)
    art.face([a(x, y, z - 0.15) for x, y in ((-l, -w), (-l, w), (l, w), (l, -w))], (SHADE,) * 4)
    for sign in (-1, 1):
        for vertices, tint in (
            (((-l, sign * w, z), (l, sign * w, z), (r, 0, z + rise), (-r, 0, z + rise)), ROOF),
            (((sign * l, -w, z), (sign * l, w, z), (sign * r, 0, z + rise)), lin(0xB63E20)),
        ):
            if (len(vertices) == 4) == (sign == 1):
                vertices = vertices[::-1]
            art.face([a(*p) for p in vertices], (tint,) * len(vertices))
        for side in (-1, 1):
            beam(art, a(side * l, sign * w, z + 0.04), a(side * r, 0, z + rise + 0.04), 0.18, 0.123, CREAM)
        if detail:
            # Cap each curved tile roll in pale mortar and terminate at the hip.
            n = round(length / 0.244)
            for i in range(n):
                x = (i + 0.5) * length / n - l
                dx = max(-r, min(r, x))
                end = 1 - abs(x - dx) / (l - r)
                beam(
                    art,
                    a(x, sign * w, z + 0.04),
                    a(x, sign * w * (1 - end), z + rise * end + 0.04),
                    0.121,
                    0.108,
                    lin(0xE56C39),
                )
                art.box(a(x, sign * w, z - 0.061), (0.132, 0.093, 0.129), h, CREAM)
            n = round(depth / 0.245)
            for i in range(n):
                y = (i + 0.5) * depth / n - w
                end = 1 - abs(y) / w
                beam(
                    art,
                    a(sign * l, y, z + 0.04),
                    a(sign * (l - (l - r) * end), y, z + rise * end + 0.04),
                    0.121,
                    0.108,
                    lin(0xE56C39),
                )
        beam(
            art,
            a(sign * (r - 0.23), 0, z + rise + 0.07),
            a(sign * (r + 0.24), 0, z + rise + 0.26),
            0.19,
            0.145,
            CREAM,
        )
    art.box(a(0, 0, z + rise + 0.012), (2 * r, 0.29, 0.14), h, CREAM)
    art.box(a(0, 0, z + rise + 0.15), (2 * r, 0.21, 0.092), h, ROOF)


def fukugi(art, a, x, y, z, height, width):
    """A columnar crown, branching low to form a house windbreak."""
    art.tube(a(x, y, z - 0.37), 0.221, 0.123, height * 0.61, WOOD, SHADE, 6)
    low = lin(0x163E28)
    mid = lin(0x36672C)
    high = lin(0x69933B)
    fresh = lin(0x92B832)
    base = math.sin(height * 23 + width)

    def ring(i, rise, r):
        az = i * math.tau / 9 + base
        scale = r * width * (1 + 0.121 * math.sin(az * 4 + rise * 11) + 0.073 * math.cos(az * 3 - rise * 9))
        return a(
            x + scale * math.cos(az),
            y + scale * math.sin(az),
            z + height * (rise + 0.046 * math.sin(3 * az + rise * 5)),
        )

    bands = (
        (0.147, 0.251, low),
        (0.296, 0.84, low),
        (0.554, 1, mid),
        (0.786, 0.93, mid),
        (0.94, 0.62, high),
        (1, 0.19, fresh),
    )
    for i in range(9):
        for (f, r, c), (g, s, d) in itertools.pairwise(bands):
            q = ring(i, f, r), ring(i + 1, f, r), ring(i + 1, g, s), ring(i, g, s)
            art.face(q, (c, c, d, d))
        art.face((ring(i, 1, 0.19), ring(i + 1, 1, 0.19), a(x, y, z + 1.04 * height)), (fresh,) * 3)
        # Offshoots hold the uneven perimeter against the sky.
        az = i * 2.4 + base
        f = 0.551 + 0.22 * math.sin(i * 1.91 + base)
        x1 = x + width * 0.871 * math.cos(az)
        y1 = y + width * 0.871 * math.sin(az)

        def lobe(j, h, r, az=az, x1=x1, y1=y1, f=f):
            u = az + j * math.tau / 5
            return a(
                x1 + width * r * math.cos(u),
                y1 + width * r * math.sin(u),
                z + height * (f + h + 0.021 * math.sin(3 * u)),
            )

        tip = lobe(0, 0.132, 0.069)
        foot = lobe(0, -0.14, -0.081)
        for j in range(5):
            left, right = lobe(j, 0, 0.317), lobe(j + 1, 0, 0.317)
            art.face((left, right, tip), (mid, mid, fresh if f > 0.64 else high))
            art.face((right, left, foot), (mid, mid, low))


def flowers(art, a, x, y, z, scale, seed):
    """Low clipped hedge with a loose spray of pink bracts above it."""
    dark, light = lin(0x284426), lin(0x8DB93B)
    for j in range(11):
        x1 = x + scale * (0.345 * math.cos(j + seed) + 0.082 * (j - 5))
        y1 = y + scale * 0.362 * math.sin(j * 2)
        dz = scale * (0.58 + 0.185 * math.sin(seed - 2 * j))
        art.tube(a(x1, y1, z - 0.21 * scale), 0.25 * scale, 0.39 * scale, dz, dark, lin(0x40732C), 5)
        art.tube(
            a(x1, y1, z - 0.21 * scale + dz),
            0.39 * scale,
            0.06 * scale,
            0.31 * scale,
            lin(0x40732C),
            light,
            5,
            light,
        )
        if j % 3:
            c = lin(0xE01D54 if j % 2 else 0xFF738A)
            for t in range(6):
                art.tube(
                    a(
                        x1 + 0.18 * scale * math.sin(t * 1.67),
                        y1 + 0.18 * scale * math.cos(t * 1.69),
                        z + dz - (0.121 + 0.071 * math.sin(j + t)) * scale,
                    ),
                    0.084 * scale,
                    0.079 * scale,
                    0.122 * scale,
                    c,
                    c,
                    5,
                    c,
                )


def shelter(k, art, signs):
    # Tide-side waiting shelter by Hentona High School, with a clear view through
    # two square rear openings and both diagonal side grilles.
    centre, road = site(k, 96, 7.53)
    turn = -0.198
    h = road + turn

    def a(x, y, z):
        return centre(x * math.cos(turn) - y * math.sin(turn), y * math.cos(turn) + x * math.sin(turn), z)

    # Tactile boarding strip and warning tiles in front of the entrance.
    for i in range(12):
        d = 93.86 + i * 0.391
        p, angle = site(k, d, 4.59)
        art.box(p(0, 0, 0.091), (0.376, 0.401, 0.031), angle, YELLOW)
        for j in range(-2, 3):
            art.box(p(0, j * 0.078, 0.121), (0.311, 0.035, 0.011), angle, lin(0xFFDF40))
    art.box(a(0, 0, -0.34), (5.64, 3.52, 0.54), h, LIME)
    art.box(a(0, 0, 0.19), (5.55, 3.46, 0.07), h, lin(0xF3EDD9))
    hip(art, a, h, 5.86, 3.63, 2.97, 1.14, True)
    art.box(a(0, 1.31, 0.23), (4.9, 0.16, 0.94), h, CREAM)
    art.box(a(0, 1.31, 2.42), (4.9, 0.16, 0.4), h, CREAM)
    for x in (-2.32, 0, 2.32):
        art.box(a(x, 1.31, 1.12), (0.78, 0.2, 1.42), h, CREAM)
    for sign in (-1, 1):
        art.box(a(sign * 1.16, 1.31, 1.15), (0.084, 0.16, 1.3), h, CREAM)
        art.box(a(sign * 1.16, 1.31, 1.76), (1.62, 0.16, 0.075), h, CREAM)
        x = 2.45 * sign
        art.box(a(x, 0, 0.22), (0.16, 2.81, 0.92), h, CREAM)
        art.box(a(x, 0, 2.45), (0.16, 2.81, 0.4), h, CREAM)
        for y in (-1.32, 1.32):
            art.box(a(x, y, 0.22), (0.27, 0.23, 2.63), h, CREAM)
            beam(art, a(x, y, 1.09), a(x, -y, 2.49), 0.13, 0.14, CREAM)
        art.box(a(sign * 2.11, 0, 0.675), (0.52, 2.39, 0.09), h, WOOD)
        art.box(a(sign * 2.11, -0.91, 0.24), (0.43, 0.12, 0.45), h, WOOD)
    for x in (-1.62, 0, 1.62):
        art.box(a(x, 0.9, 0.26), (0.116, 0.52, 0.46), h, WOOD)
    art.box(a(0, 0.951, 0.681), (3.76, 0.53, 0.09), h, WOOD)
    p, h = site(k, 92.35, 5.12)
    art.tube(p(0, 0, 0.02), 0.25, 0.26, 0.18, STEEL, STEEL, 10, STEEL)
    art.tube(p(0, 0, 0.16), 0.065, 0.065, 2.47, YELLOW, YELLOW, 10)
    art.box(p(0, 0, 0.71), (0.09, 0.45, 0.86), h, YELLOW)
    art.box(p(-0.059, 0, 0.77), (0.042, 0.396, 0.745), h, CREAM)
    picture(signs, facing(p, -0.084, 0, 2.17, 0.73, 0.73), tile(2, 1))
    for x in range(2):
        for j in range(6):
            art.box(
                p(-0.09, 0.079 - 0.189 * x, 0.862 + j * 0.09), (0.015, 0.143, 0.022), h, RED if j == 5 else STEEL
            )


def marker(k, art, signs, d, left, col, row):
    a, _h = site(k, d, left)
    art.tube(a(0, 0, -0.24), 0.069, 0.057, 3.22, STEEL, STEEL, 8)
    if col == 2:
        beam(art, a(0, 0, 2.94), a(0, -0.87, 2.94), 0.078, 0.088, STEEL)
        picture(signs, facing(a, -0.08, -0.81, 2.44, 1.2, 1.12), tile(2, 0))
        picture(signs, facing(a, -0.08, 0, 1.41, 0.88, 0.88), tile(3, 0))
    else:
        picture(signs, facing(a, -0.075, 0, 2.13, 1.67, 1.17), tile(col, row))


def shisa(art, a, h, x, y, z, opened):
    """A seated clay guardian facing the street. One barks, one keeps quiet."""
    orange = lin(0xFF773B)
    clay = lin(0xAD3F1D)
    black = lin(0x2D2019)

    def knot(dx, dy, dz, r, c=clay):
        art.tube(a(x + dx, y + dy, z + dz), r * 0.77, r, r * 1.19, c, c, 6, c)

    knot(0, -0.08, 0.01, 0.3)
    knot(0, 0.08, 0.18, 0.268)
    for side in (-1, 1):
        knot(side * 0.21, -0.16, 0.03, 0.16)
        knot(side * 0.152, 0.249, 0.02, 0.102, orange)
        knot(side * 0.154, 0.163, 0.113, 0.093)
        art.tube(a(x + 0.17 * side, y + 0.04, z + 0.75), 0.113, 0.019, 0.192, clay, orange, 6, orange)
        knot(side * 0.238, 0.05, 0.442, 0.126)
    knot(0, 0.095, 0.411, 0.31, orange)
    for side in (-1, 1):
        knot(side * 0.1, 0.332, 0.62, 0.052, CREAM)
        knot(side * 0.12, 0.38, 0.63, 0.024, black)
    knot(0, 0.351, 0.54, 0.095, clay)
    art.box(a(x, y + 0.367, z + 0.429), (0.312, 0.063, 0.106 if opened else 0.026), h, black)
    if opened:
        for side in (-1, 1):
            art.box(a(x + side * 0.109, y + 0.412, z + 0.481), (0.041, 0.027, 0.056), h, CREAM)
    beam(art, a(x, y - 0.2, z + 0.08), a(x, y - 0.37, z + 0.62), 0.115, 0.113, clay)
    knot(0.06, -0.37, 0.592, 0.132, orange)


def home(k, art, walls, houses, guardians, d, detail=False):
    a, h = site(k, d, -13.45)
    art.box(a(0, 0, -0.52), (11.87, 6.18, 3.54), h, WOOD)
    art.box(a(0, 3.33, -0.53), (12.12, 2.92, 0.8), h, SHADE)
    art.box(a(0, 4.01, 0.22), (12.14, 1.54, 0.15), h, lin(0x966037))
    hip(art, a, h, 13.28, 10.21, 3.15, 2.39, detail)
    picture(houses, facade(a, 0, 3.12, 0.21, 11.81, 2.61), UV)
    picture(houses, facing(a, -5.957, 0, 0.21, 6.09, 2.63), UV)
    for j in [-4, -2, 0, 2, 4]:
        art.box(a(j * 1.41, 4.39, 0.32), (0.169, 0.164, 2.71), h, WOOD)

    # The outer wall has an open entrance. Set a broad privacy screen inside it.
    def block(x, y, w, t):
        art.box(a(x, y, -0.47), (w, 0.58, t + 0.47), h, LIME)
        picture(walls, facade(a, x, y + 0.32, -0.33, w, t + 0.31), UV)
        art.box(a(x, y, t - 0.014), (w + 0.04, 0.65, 0.108), h, CREAM)

    block(0, 5.53, 3.19, 1.37)
    for side in (-1, 1):
        block(side * 4.89, 6.96, 5.2, 1.04)
        block(side * 1.94, 6.96, 0.86, 1.57)
        if detail:
            flowers(art, a, side * 5.52, 6.14, 0.11, 1.31, side)
            flowers(art, a, side * 3.72, 6.41, 0.18, 1.33, side * 3)
            shisa(art, a, h, side * 1.94, 6.96, 1.635, side > 0)
        else:
            picture(guardians, facade(a, side * 1.94, 6.94, 1.62, 1.05, 0.99), UV)
    for i in range(-3, 4):
        fukugi(art, a, 2.16 * i, -6.9, -0.42, 7.34 + k.rng.uniform(0, 2.37), 2.03)


def machine(art, a, h, x, y, base, colour):
    art.box(a(x, y, base), (0.76, 1.19, 2.11), h, colour)
    art.box(a(x - 0.39, y, base + 0.86), (0.05, 1.07, 1.1), h, CREAM)
    for i in range(3):
        for j in range(7):
            c = (RED, lin(0x3088BF), YELLOW, lin(0x369970))[(i + 2 * j + j // 2) % 4]
            art.box(a(x - 0.446, y + 0.14 * (j - 3), base + 1.01 + 0.32 * i), (0.074, 0.101, 0.193), h, c)
    art.box(a(x - 0.39, y, base + 0.27), (0.061, 0.76, 0.161), h, SHADE)


def banner(n):
    u = 0.502 + n * 0.125
    return ((u, 0.002), (u + 0.119, 0.002), (u + 0.119, 0.248), (u, 0.248))


def market(k, art, signs):
    a, h = site(k, 2788, -10.59)
    wall = lin(0xF1D8AA)
    sea = lin(0x007C83)
    dark = lin(0x315259)
    art.box(a(0, -0.91, -0.33), (11.47, 7.96, 4.73), h, wall)
    art.box(a(0, -0.91, 4.32), (11.84, 8.21, 0.22), h, CREAM)
    for x in range(-5, 6):
        art.box(a(x, 3.11, 0.16), (0.91, 0.11, 2.41), h, dark)
        art.box(a(x, 3.17, 0.44), (0.894, 0.031, 0.054), h, CREAM)
    for y in (1.71, 0.1, -1.51, -3.12):
        art.box(a(-5.78, y, 0.21), (0.094, 1.46, 2.38), h, dark)
    picture(signs, facade(a, 0, 3.19, 2.94, 10.98, 1.29), tile(0, 2, 4))
    picture(signs, facing(a, -5.81, -0.9, 2.94, 7.65, 1.29), tile(0, 2, 4))
    for j in range(-1, 2):
        x = j * 3.73
        beam(art, a(x, 3.1, 2.88), a(x, 4.69, 2.39), 3.69, 0.108, sea)
        for i in range(-4, 5):
            art.box(a(x + i * 0.4, 4.67, 2.086 + 0.018 * (i % 2)), (0.4, 0.089, 0.285), h, lin(0x00AEA9))
        y = j * 2.6 - 0.82
        beam(art, a(-5.8, y, 2.88), a(-7.06, y, 2.37), 2.54, 0.108, sea)
        art.box(a(-7.06, y, 2.08), (0.137, 2.54, 0.29), h, lin(0x00AEA9))
    for j in range(3):
        machine(art, a, h, -6.41, 0.97 - j * 1.23, -0.064, (RED, YELLOW, RED)[j])
    for n in range(3):
        p, h = site(k, 2780.44 + n * 5.06, -5.75)
        art.box(p(0, 0, -0.16), (0.53, 0.32, 0.24), h, LIME)
        art.tube(p(0, 0), 0.027, 0.025, 3.29, STEEL, STEEL, 6)
        if n:
            art.box(p(-0.012, -0.39, 0.71), (0.03, 0.78, 2.37), h, YELLOW if n == 1 else sea)
            # Cloth panels alternate the two shop offerings.
            picture(signs, facing(p, -0.037, -0.39, 0.81, 0.715, 2.17), banner(n))


def village(k, art, signs):
    from iten_landmarks import pictured

    walls = pictured(k, "CoralBlocks")
    houses = pictured(k, "RyukyuHouses")
    guardians = pictured(k, "ShisaGuardians")
    shelter(k, art, signs)
    market(k, art, signs)
    for i, d in enumerate((88, 90, 101, 103)):
        a, h = site(k, d, 7.17)
        art.box(a(0, 0, 0.09), (1.96, 1.25, 0.48), h, LIME)
        art.box(a(0, 0, 0.53), (2.04, 1.34, 0.106), h, CREAM)
        flowers(art, a, 0, 0, 0.61, 1.11, i)
    for i, d in enumerate((88, 91, 93, 100, 101, 111, 2757, 2760, 2763, 2797, 2799)):
        a, h = site(k, d, -7.17)
        flowers(art, a, 0, 0, -0.04, 1.31 if i % 2 else 1.01, i)
    for i, d in enumerate((82, 92, 94, 97, 108, 122, 131, 2756, 2760, 2798, 2802)):
        a, h = site(k, d, -10.29)
        fukugi(art, a, 0, 0, -0.42, 4.52 + 2.21 * math.cos(i), 1.74)
    for d in (145, 173, 212, 1278, 2710, 2733, 2771, 2816, 2842, 2902, 7460, 7491, 10120, 13948, 13976):
        home(k, art, walls, houses, guardians, d, d == 2771)
    for d in (111, 1563, 2741, 7654, 10303, 13545):
        marker(k, art, signs, d, 5.58, 2, 0)
    marker(k, art, signs, 4911, -5.17, 1, 0)
    marker(k, art, signs, 11776, -5.27, 0, 1)
    marker(k, art, signs, 16152, -5.1, 1, 1)

    for start, end in ((33, 449), (2610, 3055), (7360, 7810), (13580, 14080)):
        previous = None
        for d in range(start, end, 34):
            a, h = site(k, d, -5.05)
            art.tube(a(0, 0, -0.36), 0.176, 0.123, 9.88, STEEL, lin(0x8A8F80), 8, STEEL)
            art.box(a(0, 0, 8.84), (0.139, 2.18, 0.17), h, STEEL)
            for j in range(3):
                art.box(a(0, 0, 0.41 + j * 0.35), (0.36, 0.36, 0.16), h, YELLOW)
                art.tube(a(0, j - 0.94, 8.95), 0.08, 0.08, 0.296, STEEL, CREAM, 6)
                if previous:
                    cable = lin(0x33343B)
                    low = a(-17, j - 0.94, 8.48)
                    beam(art, previous(0, j - 0.94, 9.23), low, 0.027, 0.026, cable)
                    beam(art, low, a(0, j - 0.94, 9.23), 0.027, 0.026, cable)
            previous = a
