"""Street furniture and architecture for the Bangkok Songkran circuit.

Distances are metres along the lap. A positive transverse offset is on the
left of a rider. All festival structures leave the middle of the road clear.
"""

import math

from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

IRON, STEEL, SILVER, GOLD, WHITE, CREAM, RED, OXBLOOD = map(
    lin,
    (0x223537, 0x84909A, 0xCFDFEA, 0xE5AE3B, 0xF6F2DE, 0xFFDB92, 0xC93632, 0x7C2727),
)
PINK, JADE, ORANGE, BLUE, INK, TEAL, AQUA = map(
    lin, (0xDA2874, 0x108458, 0xF58120, 0x1957C6, 0x111E31, 0x086F74, 0x5DDBE6)
)


def tile(mesh, points, index, cols=4, rows=4):
    """Atlas cells read left to right from the top, UV origin at the foot."""
    u = index % cols / cols
    v = 1 - (index // cols + 1) / rows
    picture(
        mesh,
        points,
        (
            (u + 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 1 / rows - 0.002),
            (u + 0.002, v + 1 / rows - 0.002),
        ),
    )


def cross_sign(at, signs, index, u, v, z, width, height):
    """Face approaching riders, with v decreasing across the lettering."""
    tile(
        signs,
        [
            at(u, v + a * width * 0.5, z + b * height)
            for a, b in ((1, 0), (-1, 0), (-1, 1), (1, 1))
        ],
        index,
    )


def lamp(k, art, d, side):
    at, h = site(k, d, side * 6.5)
    art.tube(at(0, 0), 0.24, 0.13, 1, IRON, TEAL, 8)
    art.tube(at(0, 0, 0.96), 0.097, 0.074, 4.97, IRON, IRON, 7)
    arm = -side * 1.46
    art.box(at(0, arm * 0.45, 5.41), (0.086, 1.92, 0.085), h, IRON)
    beam(art, at(0, arm * 0.52, 5.43), at(0, 0, 4.91), 0.075, IRON)
    art.tube(at(0, 0, 5.86), 0.136, 0.016, 0.265, IRON, IRON, 7)
    art.tube(at(0, arm, 4.95), 0.328, 0.06, 0.46, IRON, IRON, 10)
    art.tube(at(0, arm, 4.796), 0.125, 0.25, 0.18, CREAM, WHITE, 9)


def posts(k, art):
    # Short runs give way to the splash area and entrances between stalls.
    for side in [-1, 1]:
        for a, b in (
            (66, 109),
            (116, 143),
            (342, 378),
            (462, 481),
            (506, 544),
            (893, 924),
            (946, 955),
            (981, 1014),
            (1401, 1419),
            (1441, 1459),
            (2324, 2351),
            (2372, 2402),
        ):
            for d in range(a, b, 2):
                p = k.road.pos(d, 3.87 * side)
                art.tube(p, 0.057, 0.055, 0.60, STEEL, SILVER, 7)
                art.tube(
                    (p[0], p[1], p[2] + 0.60),
                    0.056,
                    0.056,
                    0.104,
                    WHITE,
                    STEEL,
                    7,
                    SILVER,
                )
    for i, d in enumerate(range(6, 2936, 27)):
        lamp(k, art, d, 1 if i % 2 else -1)


def entrance(k, art, signs):
    at, h = site(k, 105, 4.53)
    art.tube(at(0, 0), 0.095, 0.066, 3.98, IRON, IRON, 9)
    for v in (-1.52, 1.52):
        art.tube(at(0, v, 2.58), 0.062, 0.062, 1.18, IRON, IRON, 7)
        art.tube(at(0, v, 3.76), 0.069, 0, 0.22, IRON, IRON, 7)
    for z in (3.75, 3.95):
        art.tube(at(0, 0, z), 0.175, 0.065, 0.22, IRON, IRON, 8)
    art.box(at(0, 0, 2.69), (0.139, 3.08, 1.02), h, IRON)
    cross_sign(at, signs, 6, -0.079, 0, 2.69, 3.04, 1.02)
    art.box(at(0, 0, 2.28), (0.13, 1.59, 0.42), h, IRON)
    cross_sign(at, signs, 15, -0.076, 0, 2.305, 1.49, 0.391)
    # A photo marker on the opposite pavement, with an original temple silhouette.
    at, h = site(k, 104.55, -4.45)
    art.box(at(0, 0), (1.37, 1.39, 0.55), h, STEEL)
    art.box(at(0, 0, 0.55), (1.4, 1.43, 0.12), h, WHITE)
    art.box(at(0, 0, 0.67), (0.968, 0.968, 1.66), h, WHITE)
    for s in (-1, 1):
        face = [
            at(s * 0.485, y, z) for y, z in ((-0.484, 2.33), (0.484, 2.33), (0, 2.79))
        ]
        art.face(face, (WHITE,) * 3)
        roof = [
            at(x, y, z)
            for x, y, z in (
                (-0.486, 0, 2.79),
                (0.486, 0, 2.79),
                (0.486, s * 0.485, 2.33),
                (-0.486, s * 0.485, 2.33),
            )
        ]
        art.face(roof, (WHITE,) * 4)
        beam(art, at(-0.494, 0, 2.58), at(-0.494, s * 0.32, 2.25), 0.026, IRON)
        beam(art, at(-0.494, s * 0.20, 2.35), at(-0.494, s * 0.20, 2.15), 0.026, IRON)
    cross_sign(at, signs, 7, -0.495, 0, 0.674, 0.95, 1.46)
    tile(
        signs,
        [
            at(x, 0.495, z)
            for x, z in (
                (0.476, 0.674),
                (-0.476, 0.674),
                (-0.476, 2.134),
                (0.476, 2.134),
            )
        ],
        7,
    )


def gantry(k, art, signs, d, night):
    """Lattice truss and lamps. The lamp spacing is shared with animateFestival."""
    at, h = site(k, d)
    for s in (-1, 1):
        v = s * 5.4
        art.box(at(0, v), (0.89, 0.86, 0.45), h, IRON)
        for x in [-0.19, 0.19]:
            for b in [-0.23, 0.23]:
                art.box(at(x, v + b), (0.083, 0.083, 6.91), h, SILVER)
            for j in range(12):
                step = 0.534
                b = 0.23 * (-1 if j % 2 else 1)
                beam(
                    art,
                    at(x, v + b, 0.37 + j * step),
                    at(x, v - b, 0.37 + (j + 1) * step),
                    0.057,
                    STEEL,
                )
        for z in [4.73, 6.58]:
            art.box(at(0.0, 0, z + 0.14 * s), (0.115, 11.26, 0.084), h, SILVER)
            for j in range(19):
                v1 = j * 0.58 - 5.51
                beam(
                    art,
                    at(-0.012, v1, z - 0.14 * s),
                    at(-0.012, v1 + 0.58, z + 0.14 * s),
                    0.045,
                    STEEL,
                )
        cross_sign(at, signs, 14, -0.265, s * 5.38, 2.44, 1.05, 0.65)
    cross_sign(
        at, signs, 9 if night else 8, -0.16, 0, 4.69, 8.06 if night else 7.07, 1.96
    )
    for j in range(21):
        v = (j - 10) * 0.49
        for z in (4.58, 6.76):
            art.box(at(-0.095, v, z - 0.14), (0.29, 0.237, 0.23), h, INK)
            art.box(
                at(-0.25, v, z - 0.093),
                (0.06, 0.174, 0.169),
                h,
                (PINK if j % 2 else AQUA) if night else WHITE,
            )


def strings(k, art):
    rainbow = [PINK, TEAL, ORANGE, BLUE, GOLD, WHITE, JADE]
    for base, end, pitch, squares in (
        (78, 108, 5, True),
        (119, 177, 6, False),
        (349, 553, 6, False),
        (904, 1011, 9, True),
        (1965, 2061, 8, False),
    ):
        for j, d in enumerate(range(base, end, pitch)):
            if 506 < d < 516:
                continue
            at, _ = site(k, d)
            last = None
            for i in range(24):
                v = 8.05 - i * 0.70
                z = 5.75 + 0.014 * v * v + 0.24 * math.sin(j * 0.61)
                point = at(0, v, z)
                if i % 3 == 0:
                    if last:
                        beam(art, last, point, 0.023, IRON)
                    last = point
                width = 0.187 if squares else 0.245
                verts = [
                    point,
                    at(0, v - width * 2, z),
                    at(
                        0.12 * math.cos(i * 0.84 + j),
                        v - width * (1.77 if squares else 1),
                        z - 0.51,
                    ),
                ]
                if squares:
                    verts.append(at(0.05, -0.024 + v, z - 0.50))
                tone = (
                    (GOLD if i % 4 else ORANGE)
                    if squares
                    else rainbow[(i + 3 * j) % len(rainbow)]
                )
                art.face(verts[::-1], (tone,) * len(verts))
    for d in range(5, 2936, 31):
        at, _ = site(k, d)
        prev = None
        for i in range(13):
            v = (i - 6) * 1.37
            z = 7.5 + 0.014 * v * v
            p = at(0, v, z)
            if prev:
                beam(art, prev, p, 0.031, INK)
            if i % 2:
                art.tube(at(0, v, z - 0.225), 0.094, 0.058, 0.209, CREAM, WHITE, 6)
            prev = p


def parasol(art, at, side, color, contrast):
    art.tube(at(0, 0.56 * side), 0.044, 0.034, 2.74, STEEL, WHITE, 7)

    def end(i, drop=0):
        a = i * math.pi / 6
        return at(1.45 * math.cos(a), side * 0.42 + 1.45 * math.sin(a), 2.29 - drop)

    center = at(0, 0.42 * side, 2.94)
    for i in range(12):
        panel = color if i % 3 else contrast
        art.face(
            (end(i), end(i + 1), center), (panel, panel, WHITE if i % 3 == 0 else panel)
        )
        art.face((end(i), end(i + 1), end(i + 1, 0.21), end(i, 0.21)), (panel,) * 4)


def tent(art, at, h, side, color):
    for a in (-1, 1):
        for b in (-1, 1):
            art.box(at(1.39 * a, 1.03 * b), (0.049, 0.049, 2.44), h, SILVER)
    corners = [
        at(a * 1.63, b * 1.29, 2.34) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    for j, a in enumerate(corners):
        b = corners[(j + 1) % 4]
        art.face((a, b, at(0, 0, 3.37)), (color, color, color))
    for j in [-1, 1]:
        art.box(at(0, 1.27 * j, 2.04), (3.25, 0.061, 0.31), h, color)
        art.box(at(1.6 * j, 0, 2.04), (0.061, 2.54, 0.31), h, color)
    art.box(at(0, -side * 1.26, 2.04), (3.21, 0.078, 0.047), h, WHITE)


def water(k, art):
    for side in [-1, 1]:
        for d in (361, 404, 439, 471, 476, 482, 489, 495, 502, 517, 532, 925, 1760):
            at, h = site(k, d, side * 6.46)
            if d % 2:
                tent(art, at, h, side, RED if d % 3 else TEAL)
            else:
                parasol(art, at, side, JADE if side == 1 else PINK, WHITE)
            # A blue refill drum and an orange barrier alongside the crowd.
            if 465 < d < 535 or d == 404:
                v = -2.03 * side
                art.tube(at(0.61, v), 0.30, 0.343, 0.92, lin(0x122BA5), BLUE, 12)
                for z in (0.19, 0.75, 0.915):
                    art.tube(at(0.61, v, z), 0.35, 0.35, 0.041, BLUE, AQUA, 12)
                art.tube(at(0.61, v, 0.923), 0.31, 0.312, 0.008, TEAL, AQUA, 12, AQUA)
                for z in [0.15, 0.9]:
                    art.box(at(-0.934, v, z), (1.62, 0.052, 0.061), h, ORANGE)
                for j in range(7):
                    art.box(at(-1.73 + j * 0.266, v), (0.038, 0.04, 0.926), h, ORANGE)
    at, _ = site(k, 502.2)
    last = at(0, -7.5, 7.35)
    for j in range(-10, 11):
        anchor = at(0, j * 0.49, 5.07 + 0.012 * j * j)
        beam(art, last, anchor, 0.032, INK)
        last = anchor
        art.tube(
            at(0, j * 0.49, 4.92 + 0.012 * j * j),
            0.105,
            0.077,
            0.15,
            CREAM,
            WHITE,
            7,
            WHITE,
        )
    beam(art, last, at(0, 7.5, 7.35), 0.032, INK)


def stall(k, art, signs, d, side, noodles):
    # Wok of the right-hand cart at 962.7 m is also the steam emitter.
    at, h = site(k, d, side * 4.81)
    art.box(at(0, 0, 0.307), (2.01, 0.836, 0.66), h, STEEL)
    art.box(at(0, 0, 0.953), (2.21, 1.02, 0.063), h, SILVER)
    art.box(at(0, 0, 0.414), (2.053, 0.863, 0.061), h, BLUE)
    for s in [-1, 1]:
        beam(art, at(1, s * 0.39, 0.63), at(1.34, s * 0.39, 0.942), 0.037, STEEL)
        art.box(at(1.2, s * 0.39, 0.921), (0.48, 0.043, 0.051), h, STEEL)
        for j in range(12):
            a = j * math.pi / 6

            def spoke(t, s=s):
                return at(
                    -0.36 + 0.318 * math.sin(t), s * 0.46, 0.326 + 0.318 * math.cos(t)
                )

            beam(art, spoke(a), spoke(a + math.pi / 6), 0.058, INK)
            beam(art, spoke(a), at(-0.36, s * 0.46, 0.326), 0.016, SILVER)
        art.box(at(0.738, 0.33 * s, 0.026), (0.148, 0.101, 0.299), h, IRON)
        for x in (-1.02, 1.02):
            art.tube(at(x, s * 0.43, 0.99), 0.029, 0.029, 1.38, SILVER, STEEL, 6)
    art.box(at(1.41, 0, 0.92), (0.04, 0.806, 0.051), h, STEEL)
    art.box(at(0, -side * 0.48, 1.169), (2.2, 0.031, 0.036), h, SILVER)
    if noodles:
        art.box(at(0, 0, 2.36), (2.38, 1.593, 0.125), h, RED)
        art.box(at(0, 0, 2.472), (2.48, 1.631, 0.099), h, GOLD)
        art.tube(at(0, -side * 0.31, 1.01), 0.21, 0.235, 0.11, RED, GOLD, 13)
        art.tube(at(0, -side * 0.31, 1.125), 0.152, 0.37, 0.16, IRON, INK, 13, GOLD)
        beam(
            art, at(0, -side * 0.31, 1.27), at(0.35, 0.072 * side, 1.66), 0.037, SILVER
        )
        for i in range(7):
            art.tube(
                at(-0.76 + 0.071 * i, 0.02, 1.04),
                0.031,
                0.026,
                0.35 + abs(i - 3) * 0.055,
                CREAM,
                GOLD,
                6,
                WHITE,
            )
    else:
        parasol(art, at, side, ORANGE if d < 946 else PINK, TEAL)
        for j in range(4):
            for i in range(6 - j):
                x = -0.835 + i * 0.204 + j * 0.102
                y = side * (-0.30 + 0.07 * j)
                art.tube(
                    at(x, y, 1.053 + 0.14 * j),
                    0.103,
                    0.076,
                    0.16,
                    ORANGE,
                    CREAM if i % 2 else GOLD,
                    7,
                    GOLD,
                )
    for i, c in enumerate((RED, JADE, ORANGE, GOLD)):
        x = 0.38 + i * 0.144
        art.tube(at(x, -side * 0.31, 1.02), 0.06, 0.059, 0.307, c, c, 6)
        art.tube(
            at(x, -side * 0.31, 1.325), 0.058, 0.027, 0.063, WHITE, WHITE, 6, WHITE
        )
    for i in [-1, 1]:
        art.tube(at(i * 0.56, 0, 2.04), 0.091, 0.04, 0.315, WHITE, CREAM, 7, WHITE)
    panel = 3 if noodles else 13
    cross_sign(at, signs, panel, -1.037, 0, 0.335, 1.14, 0.64)
    cross_sign(at, signs, panel, -1.075, 0.397 * side, 1.718, 0.935, 0.52)
    tile(
        signs,
        [
            at(side * u, -side * 0.458, z)
            for u, z in ((0.038, 0.47), (0.944, 0.47), (0.944, 0.918), (0.038, 0.918))
        ],
        panel,
    )


def market(k, art, signs, carts):
    # Keep detailed carts in the close view. Recess the older printed carts
    # between canopies to give the stalls a second row and depth.
    for d, s, wok in (
        (86, 1, True),
        (912, -1, False),
        (939, -1, True),
        (947, 1, False),
        (953.5, 1, False),
        (963, 1, True),
        (962.7, -1, True),
        (967, 1, False),
        (965.4, -1, False),
        (969.2, -1, True),
        (980, 1, True),
        (1004, -1, False),
        (1972, 1, False),
    ):
        stall(k, art, signs, d, s, wok)
    for i, d in enumerate(
        (
            84,
            217,
            389,
            876,
            942,
            944,
            956,
            954,
            963,
            966,
            969,
            973,
            975,
            985,
            992,
            1130,
            1455,
            2030,
            2210,
            2690,
        )
    ):
        side = -1 if i % 2 else 1
        at, _ = site(k, d, side * (6.51 if 935 <= d < 980 else 5.58))
        tile(
            carts,
            [
                at(u * 1.12 * side, -v * 0.86, z)
                for u, v, z in (
                    (-1, -1, 0.04),
                    (1, 1, 0.04),
                    (1, 1, 2.76),
                    (-1, -1, 2.76),
                )
            ],
            i % 2,
            2,
            1,
        )
    for i, d in enumerate(range(912, 1022, 7)):
        side = 1 if i % 2 else -1
        at, h = site(k, d, side * 6.87)
        if i % 4:
            tent(art, at, h, side, (JADE, BLUE, PINK, ORANGE)[i % 4])
        else:
            parasol(art, at, side, JADE, WHITE)
    for d, s in ((1412, 1), (1425, -1), (1433, 1), (1442, -1)):
        at, h = site(k, d, s * 6.48)
        art.tube(at(0, 0), 0.074, 0.074, 3.78, IRON, STEEL, 8)
        art.box(at(0, 0, 2.64), (0.141, 2.041, 1.123), h, IRON)
        cross_sign(at, signs, 11, -0.091, 0, 2.68, 2, 1.046)


def stupa(art, at, h, x, y, unit):
    def place(z):
        return at(x, y, z * unit)

    art.box(place(0), (3.7 * unit, 3.7 * unit, 1.19 * unit), h, WHITE)
    for z, w in ((0.21, 4.04), (0.92, 3.91), (1.12, 3.98)):
        art.box(
            place(z), (w * unit, w * unit, 0.12 * unit), h, CREAM if z < 0.3 else WHITE
        )
    for i in range(6):
        r = (1.68 - i * 0.15) * unit
        art.tube(
            place(1.23 + i * 0.316),
            r,
            r * 0.97,
            0.329 * unit,
            lin(0xBEB8B2),
            WHITE,
            16,
            WHITE,
        )
    art.tube(
        place(3.12), 0.867 * unit, 0.616 * unit, 1.46 * unit, WHITE, WHITE, 16, WHITE
    )
    art.box(place(4.56), (1.16 * unit, 1.16 * unit, 0.37 * unit), h, WHITE)
    for j in range(11):
        r = (0.51 - j * 0.041) * unit
        art.tube(
            place(4.93 + j * 0.168),
            r,
            r * 0.73,
            0.178 * unit,
            lin(0xDFDCD2),
            WHITE,
            11,
            WHITE,
        )
    art.tube(place(6.75), 0.129 * unit, 0.012 * unit, 1.06 * unit, WHITE, GOLD, 10)


def belfry(art, at, h, x, y):
    # The upper two tiers remain open. Recess the hanging bell in the arches.
    art.box(at(x, y), (4.68, 4.68, 3.4), h, WHITE)
    for level, (z, width, rise) in enumerate(
        ((3.39, 5.35, 0.81), (8.33, 4.36, 1.63), (12.36, 2.47, 1.13))
    ):
        art.box(at(x, y, z), (width, width, 0.206), h, WHITE)
        art.box(at(x, y, z + 0.19), (width + 0.104, width + 0.104, 0.125), h, GOLD)
        for slope in range(2):
            art.roof(
                at(x, y, z + 0.32 + slope * 0.39),
                width - 0.56 * slope,
                width - 0.54 * slope,
                rise,
                h + slope * math.pi * 0.5,
                RED,
            )
        spread = width * 0.45
        for i in [-1, 1]:
            for j in [-1, 1]:
                beam(
                    art,
                    at(x + i * (spread + 0.24), y + j * (spread - 0.21), z + 0.33),
                    at(x + i * (spread + 0.69), y + j * (spread + 0.52), z + 1.06),
                    0.118,
                    GOLD,
                )
        if level == 2:
            break
        bottom = z + 1.09
        high = 8.34 if level == 0 else 12.37
        radius = 1.58 if level == 0 else 0.756
        art.box(at(x, y, bottom), (radius * 2 + 0.7, radius * 2 + 0.7, 0.36), h, WHITE)
        for i in [-1, 1]:
            for j in [-1, 1]:
                u, v = x + i * radius, y + j * radius
                art.box(at(u, v, bottom), (0.389, 0.389, high - bottom), h, WHITE)
                art.box(at(u, v, high - 0.46), (0.49, 0.49, 0.48), h, GOLD)
                for bend in [0, 1]:
                    beam(
                        art,
                        at(u, v, high - 0.89),
                        at(
                            u - i * radius * 0.57 * bend,
                            v - j * radius * 0.57 * (1 - bend),
                            high,
                        ),
                        0.19,
                        GOLD,
                    )
        art.tube(
            at(x, y, high - 1.69),
            radius * 0.471,
            radius * 0.307,
            1.04,
            lin(0x895128),
            GOLD,
            12,
        )
        art.tube(
            at(x, y, high - 1.71),
            radius * 0.52,
            radius * 0.492,
            0.152,
            GOLD,
            CREAM,
            12,
            GOLD,
        )
        art.tube(at(x, y, high - 0.69), 0.066, 0.066, 0.704, INK, GOLD, 8)
    for z, r in ((13.67, 0.88), (14.03, 0.66), (14.34, 0.45)):
        art.tube(at(x, y, z), r, r * 0.49, 0.532, RED, GOLD, 11)
    art.tube(at(x, y, 14.87), 0.32, 0.008, 2.68, GOLD, CREAM, 9)


def tree(art, at, x, y, size):
    # Layered, forked shade trees along the enclosed courtyard.
    bark = lin(0x715444)
    art.tube(at(x, y), 0.29 * size, 0.193 * size, 4.95 * size, bark, bark, 8)
    for j in range(6):
        a = math.tau * j / 6
        s = 1.42 * size
        u = x + s * math.cos(a)
        v = y + s * math.sin(a)
        z = size * (4.4 + 0.6 * math.sin(j * 5) + 0.27 * j)
        beam(art, at(x, y, 2.9 * size), at(u, v, z), 0.18 * size, bark)
        tone = lin((0x3A762E, 0x588F42, 0x407837)[j % 3])
        art.tube(
            at(u, v, z - size), 0.76 * size, s, 1.14 * size, lin(0x214934), tone, 8
        )
        art.tube(
            at(u, v, z + 0.13 * size),
            s,
            0.24 * size,
            0.97 * size,
            tone,
            lin(0x739B48),
            8,
            tone,
        )


def compound(k, art, signs, temple):
    at, h = site(k, 2351, -8.18)
    art.box(at(0, -28, -0.85), (129, 60, 0.87), h, lin(0xB09D7F))
    art.box(at(0, -47, -0.61), (133, 20, 5.74), h, lin(0x99735B))
    # Bell tower, chedis and tiled ranges stand at different depths so the
    # skyline changes as the bike passes through the open frontage.
    belfry(art, at, h, 17, -5)
    for x, y, size in (
        (-7, -5, 1.0),
        (-12, -6, 1.36),
        (10, -5, 1.23),
        (25, -6, 1.27),
        (31, -6, 1.1),
        (38, -7, 0.87),
    ):
        stupa(art, at, h, x, y, size)
    for i, x in enumerate((-34, -29, -23, -17, -14, -1, 8, 19, 27, 33, 39, 46, 50, 57)):
        tree(art, at, x, -7.5 - 4.3 * (i % 4), 1.22 + 0.36 * math.sin(i * 4.69))
    for x in range(-46, 61, 6):
        tree(art, at, x, -31, 1.64 + 0.52 * math.sin(x))
    for x in (-25, 32):
        art.box(at(x, -17), (24, 9, 3.94), h, WHITE)
        art.roof(at(x, -17, 3.88), 25, 9, 2.95, h, OXBLOOD)
        for v in range(-11, 12, 2):
            art.box(at(x + v, -12.48, 1.09), (1.13, 0.08, 1.87), h, OXBLOOD)
        art.box(at(x, -12.25, 3.8), (25, 0.37, 0.188), h, GOLD)
    # Original painted carving recessed behind the wall. Keep it flat,
    # off the road and tied to the stone plinth at both ends.
    art.box(at(1, -23), (26.5, 9.39, 7.7), h, WHITE)
    for j in range(3):
        art.roof(
            at(1, -23, 7.39 + 0.67 * j), 23 - 1.2 * j, 10 - 0.84 * j, 2.17, h, OXBLOOD
        )
        art.box(
            at(1, -17.62 - 0.42 * j, 7.32 + 0.67 * j),
            (27 - 1.2 * j, 0.48, 0.24),
            h,
            GOLD,
        )
    picture(
        temple,
        [
            at(u, v, z)
            for u, v, z in (
                (12, -8, 0.36),
                (-9, -16, 0.36),
                (-9, -16, 14.12),
                (12, -8, 14.12),
            )
        ],
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    # White wall and capped piers with a break for the red nameplate gate.
    for a, b in ((-49, 0), (4, 56)):
        art.box(at((a + b) * 0.5, 0), (b - a, 0.45, 1.34), h, WHITE)
        for z in (0.22, 1.31):
            art.box(at((a + b) * 0.5, 0, z), (b - a, 0.61, 0.111), h, WHITE)
        for x in range(a, b, 3):
            art.box(at(x, 0), (0.52, 0.68, 1.59), h, WHITE)
            art.tube(at(x, 0, 1.59), 0.39, 0.247, 0.211, WHITE, WHITE, 8)
            art.tube(at(x, 0, 1.797), 0.246, 0.03, 0.32, WHITE, WHITE, 8)
    for x in (0, 4):
        art.box(at(x, 0), (0.65, 0.869, 4.74), h, WHITE)
        art.box(at(x, 0, 4.71), (0.877, 0.986, 0.261), h, WHITE)
    art.box(at(2, 0, 3.24), (4.16, 0.657, 1.651), h, WHITE)
    for y in [0, 0.42]:
        art.face((at(0, y, 4.82), at(2, y, 7.12), at(4, y, 4.82)), (WHITE,) * 3)
        for i in [-1, 1]:
            beam(
                art,
                at(2, y + 0.057, 7.12),
                at(2 + i * 2.16, y + 0.057, 4.82),
                0.238,
                WHITE,
            )
            for j in range(5):
                art.tube(
                    at(2 + i * (0.24 + 0.41 * j), y, 6.63 - 0.432 * j),
                    0.18,
                    0.01,
                    0.678,
                    WHITE,
                    WHITE,
                    8,
                )
    tile(
        signs,
        [
            at(x, 0.491, z)
            for x, z in ((3.65, 3.43), (0.35, 3.43), (0.35, 4.61), (3.65, 4.61))
        ],
        10,
    )


def storefronts(k, art, shops, signs):
    """Stagger the sign rails. The two frontages read in opposite directions."""
    plaster = lin(0xA78F74)
    awnings = list(map(lin, (0x2B626A, 0xCBA473, 0xA34242, 0x546675, 0xA65537)))
    for i, d in enumerate(range(0, 2937, 13)):
        for side in (-1, 1):
            if side < 0 and 2300 < d < 2408:
                continue
            w = k.rng.uniform(11.51, 12.96)
            ht = k.rng.uniform(8.06, 12.64)
            dep = k.rng.uniform(7, 10)
            at, h = site(k, d, side * (8.86 + dep * 0.5))
            v = -side * (dep / 2 + 0.048)
            art.box(at(0, 0, -0.38), (w, dep, ht + 0.36), h, plaster)
            panel = (i * 3 + (side + 1) // 2) % 4
            tile(
                shops,
                [
                    at(side * a, v, z)
                    for a, z in (
                        (-w * 0.5, 0),
                        (w * 0.5, 0),
                        (w * 0.5, ht),
                        (-w * 0.5, ht),
                    )
                ],
                panel,
                2,
                2,
            )
            for face in (-1, 1):
                a = face * (w * 0.5 + 0.03)
                tile(
                    shops,
                    [
                        at(a, face * b, z)
                        for b, z in (
                            (-dep * 0.5, 0),
                            (dep * 0.5, 0),
                            (dep * 0.5, ht),
                            (-dep * 0.5, ht),
                        )
                    ],
                    (i + face) % 4,
                    2,
                    2,
                )
            fabric = awnings[(i + side) % 5]
            art.box(at(0, v - 0.57 * side, 2.86), (w + 0.08, 1.43, 0.143), h, fabric)
            art.box(at(0, v - 1.22 * side, 2.66), (w, 0.153, 0.224), h, fabric)
            # A second storey ledge and dark seams separate contiguous plaster fronts.
            art.box(at(0, v - 0.233 * side, 0.668 * ht), (w, 0.56, 0.125), h, STEEL)
            if 2292 < d < 2420 and side < 0:
                continue
            for j in range(2 if i % 3 else 1):
                index = (i + (0 if side == 1 else 3) + 2 * j) % 6
                a = side * (w * 0.27 if not j else -w * 0.25)
                width = (2.92, 3.68, 2.94, 3.23, 3.8, 3.38)[index]
                height = width * (0.38 if index % 2 else 0.435)
                z = 3.94 + 0.53 * ((i + side) % 3) + j * 1.64
                arm = width + 0.12
                for top in (0.00, height):
                    art.box(
                        at(a, v - arm * side * 0.5, z + top),
                        (0.065, arm, 0.067),
                        h,
                        IRON,
                    )
                beam(art, at(a, v, z - 0.6), at(a, v - 1.16 * side, z), 0.077, IRON)
                at_sign = v - side * (width * 0.5 + 0.122)
                cross_sign(at, signs, index, a - 0.05, at_sign, z, width, height)


def people(k, crowd):
    for i, d in enumerate(range(0, 2938, 3)):
        dense = 306 < d < 629 or 67 < d < 162 or 876 < d < 1009
        if i % 3 and not dense:
            continue
        for side in (-1, 1):
            if 100 < d < 108 or 1400 < d < 1459 or side == -1 and 2312 < d < 2391:
                continue
            if 935 < d < 993 and i % 3:
                continue
            layers = 3 if 413 < d < 535 else 2 if dense else 1
            for row in range(layers):
                station = d + k.rng.uniform(-1.36, 1.36)
                distance = (
                    k.rng.uniform(3.46, 4.47) + row * 1.12
                    if dense
                    else k.rng.uniform(5.05, 6.28)
                )
                if 935 < d < 993:
                    distance = 5.94 + row
                at, _ = site(k, station, side * distance)
                angle = -side * (0.56 + 0.31 * math.sin(i * 1.38))
                dx = 0.794 * math.cos(angle)
                dy = 0.794 * math.sin(angle)
                ht = k.rng.uniform(1.64, 2.06)
                tile(
                    crowd,
                    [
                        at(-dx, -dy, 0.043),
                        at(dx, dy, 0.043),
                        at(dx, dy, ht),
                        at(-dx, -dy, ht),
                    ],
                    (i * 3 + row + 3 * side) % 8,
                    4,
                    2,
                )
