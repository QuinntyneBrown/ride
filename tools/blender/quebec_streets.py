"""Street-scale details for the six Old Québec views.

A façade frame faces the approach. Horizontal coordinates read from left to
right, depth runs into the building and height is measured above the setts.
"""

from math import cos, pi, sin, sqrt, tau

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin

STONE, BOND, PALE, LIGHT, BRASS, IRON, GREEN, VERDIGRIS, INK, SLATE, CLARET, WOOD = map(
    lin,
    (
        0xADA293,
        0x857A71,
        0xEAD9B8,
        0xFFF2C9,
        0xCE9034,
        0x193437,
        0x175447,
        0x419286,
        0x222335,
        0x485165,
        0xAF3127,
        0xB57843,
    ),
)
AMBER, GLOW, GLASS, TEAL = map(lin, (0xFFAC49, 0xFFECAC, 0x3376CA, 0x075758))


class Front:
    def __init__(self, k, d, v, turn=0, above=0.14):
        self.at, h = site(k, d, v)
        self.angle = h + turn - pi / 2
        self.cs, self.sn = cos(turn), sin(turn)
        self.above = above

    def __call__(self, x, y, z):
        return self.at(
            y * self.cs + x * self.sn, -x * self.cs + y * self.sn, self.above + z
        )

    def box(self, art, x, y, z, w, depth, height, colour):
        art.box(self(x, y, z), (w, depth, height), self.angle, colour)

    def lettering(self, art, label, x, y, z, size, width, colour):
        right = (cos(self.angle), sin(self.angle), 0)
        words(art, label, self(x, y, z), right, (0, 0, 1), size, width, colour)


def flat(art, points, colour):
    art.face(points, (colour,) * len(points))


def glazing(art, p, x, y, z, w, height, colour):
    flat(
        art,
        [
            p(x + i * w, y, z + j * height)
            for i, j in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
        ],
        colour,
    )


def fieldstone(mesh, p, x, y, z, w, height):
    # Continuous coordinates preserve the courses of stone through the gate piers.
    coords = [
        (x - w / 2, z),
        (x + w / 2, z),
        (x + w / 2, z + height),
        (x - w / 2, z + height),
    ]
    picture(
        mesh, [p(i, y, j) for i, j in coords], [(i / 4.2, j / 4.2) for i, j in coords]
    )


def bench(art, p, x, y, z, colour):
    for dx in (-0.82, 0.82):
        p.box(art, x + dx, y, z, 0.085, 0.53, 0.42, IRON)
        p.box(art, x + dx, y + 0.24, z + 0.42, 0.085, 0.07, 0.57, IRON)
    for i in range(4):
        p.box(art, x, y - 0.18 + 0.12 * i, z + 0.41, 2.18, 0.10, 0.06, colour)
        p.box(art, x, y + 0.19, z + 0.52 + 0.125 * i, 2.18, 0.07, 0.10, colour)


def lamp(art, light, p, x, y, z=0, arms=2):
    def pole(dx, dy, up, base, r, h, c):
        art.tube(p(x + dx, y + dy, z + up), base, r, h, c, c, 7, c)

    pole(0, 0, 0, 0.2, 0.15, 0.67, GREEN)
    pole(0, 0, 0.61, 0.112, 0.073, 3.38, IRON)
    for up, r in ((0.07, 0.22), (0.59, 0.19), (3.05, 0.14), (3.52, 0.14)):
        pole(0, 0, up, r, r, 0.084, BRASS)
    for i in range(arms + 1):
        a = tau * i / arms
        dx, dy, h = (0.58 * cos(a), 0.58 * sin(a), 3.64) if i < arms else (0, 0, 4.08)
        beam(art, p(x, y, z + 3.11), p(x + dx, y + dy, z + h), 0.066, 0.07, IRON)
        pole(dx, dy, h - 0.11, 0.085, 0.17, 0.12, IRON)
        light.tube(p(x + dx, y + dy, z + h), 0.145, 0.226, 0.19, AMBER, GLOW, 8)
        light.tube(
            p(x + dx, y + dy, z + h + 0.19), 0.226, 0.11, 0.19, GLOW, LIGHT, 8, LIGHT
        )


def harvest(art, p, x, y, z):
    p.box(art, x, y, z, 2.05, 0.83, 0.49, WOOD)
    for corner in (-0.93, 0.93):
        p.box(art, x + corner, y - 0.419, z, 0.075, 0.038, 0.51, IRON)
    for j, colour in enumerate((0xE75511, 0xFFA126, 0xE2D8A1, 0xE86809, 0x619068)):
        r = 0.186 + (j % 3) * 0.041
        at = p(x - 0.81 + 0.404 * j, y - 0.15 + 0.31 * (j % 2), z + 0.48)
        tint = lin(colour)
        art.tube(at, 0.57 * r, r, 0.8 * r, tint, tint, 8)
        art.tube(
            (at[0], at[1], at[2] + 0.8 * r), r, 0.54 * r, 0.7 * r, tint, tint, 8, tint
        )
        art.tube((at[0], at[1], at[2] + 1.5 * r), 0.031, 0.02, 0.093, IRON, GREEN, 5)


def church(k, art, light, masonry):
    p = Front(k, 115, -17.5, -0.42)
    p.box(art, 0, 11.5, -4, 13.6, 23, 14.1, STONE)
    fieldstone(masonry, p, 0, -0.02, 0, 13.6, 10.1)
    art.roof(p(0, 11.5, 10.1), 22.4, 13.65, 6.2, p.angle + pi / 2, SLATE)
    gable = [(-6.8, 10.1), (6.8, 10.1), (0.07, 16.31), (-0.07, 16.31)]
    picture(
        masonry,
        [p(x, -0.11, z) for x, z in gable],
        [(x / 4.2, z / 4.2) for x, z in gable],
    )

    # Twin oculi. The lower wheel is larger. Both have eight muntins.
    def wheel(x, z, r, y, count, glass):
        for i in range(count):
            a, b = tau * i / 32, tau * (i + 1) / 32

            def edge(t, rad):
                return p(x + rad * cos(t), y, z + rad * sin(t))

            flat(light, (p(x, y, z), edge(a, r), edge(b, r)), glass)
            flat(
                art, (edge(a, r), edge(a, r + 0.2), edge(b, r + 0.2), edge(b, r)), PALE
            )
            if i % 4 == 0:
                beam(
                    art,
                    p(x, y - 0.04, z),
                    p(x + r * cos(a), y - 0.04, z + r * sin(a)),
                    0.075,
                    0.07,
                    LIGHT,
                )

    wheel(0, 9.74, 1.07, -0.13, 32, GLASS)
    wheel(0, 13.73, 0.735, -0.13, 32, GLASS)
    for side in (-1, 1):
        x = side * 4.33
        wheel(x, 6.46, 0.62, -0.11, 16, AMBER)
        glazing(light, p, x, -0.11, 2.4, 1.24, 4.06, AMBER)
        for edge in (-1, 1):
            p.box(art, x + edge * 0.72, -0.13, 2.2, 0.2, 0.24, 4.3, PALE)
        for j in range(5):
            glazing(art, p, x, -0.167, 2.58 + 0.806 * j, 1.34, 0.066, INK)
        glazing(art, p, x, -0.171, 2.4, 0.075, 4.06, INK)
        p.box(art, x, -0.16, 2.15, 1.88, 0.32, 0.28, PALE)
        # Keyed corners, then the sloping dentil course.
        for j in range(16):
            p.box(
                art,
                side * 6.55,
                -0.09,
                j * 0.63,
                0.46 + 0.22 * (j % 2),
                0.19,
                0.605,
                PALE,
            )
            u = (j + 0.4) / 16
            p.box(
                art,
                side * 6.88 * u,
                -0.255,
                15.96 - 6.16 * u,
                0.193,
                0.23,
                0.216,
                LIGHT,
            )
        beam(art, p(0, -0.2, 16.46), p(side * 7.06, -0.2, 10.12), 0.48, 0.32, LIGHT)
        p.box(art, side * 1.97, -0.29, 0.46, 0.49, 0.57, 6.45, PALE)
        for up in (0.45, 1.12, 6.48):
            p.box(art, side * 1.97, -0.31, up, 0.71, 0.7, 0.26, LIGHT)
        for j in range(3):
            p.box(art, side * 0.795, -0.195, 0.71 + j * 1.26, 1.49, 0.12, 1.12, WOOD)
            p.box(
                art,
                side * 0.795,
                -0.27,
                0.82 + j * 1.26,
                1.26,
                0.08,
                0.89,
                lin(0x693B29),
            )
        p.box(art, side * 0.12, -0.345, 1.73, 0.08, 0.11, 0.57, BRASS)
        for j in range(4):
            # Light spilling through arched nave windows on both sides.
            y = 3.6 + j * 5
            p.box(art, side * 6.81, y, 2.4, 0.11, 2.15, 5.26, PALE)
            p.box(light, side * 6.87, y, 2.64, 0.11, 1.84, 4.72, AMBER)
            p.box(art, side * 6.93, y, 2.62, 0.11, 0.12, 4.76, INK)
    glazing(art, p, 0, -0.09, 0.41, 3.46, 4.12, INK)
    wheel(0, 4.45, 1.55, -0.18, 16, GLOW)
    p.box(art, 0, -0.27, 4.35, 3.48, 0.24, 0.16, PALE)
    p.box(art, 0, -0.26, 6.75, 5.44, 0.72, 0.36, LIGHT)
    p.box(art, 0, -0.26, 6.13, 4.61, 0.52, 0.61, PALE)
    p.lettering(art, "N.-D. DES VICTOIRES", 0, -0.56, 6.32, 0.315, 4.25, 0x352D29)
    for j in range(3):
        p.box(art, 0, -0.5, 0.155 * j, 5.72, 0.95 + 0.74 * (3 - j), 0.16, PALE)
    # A square bell chamber with open corners and flared flashing below the spire.
    for up, w, t in ((14.5, 2.71, 2.14), (16.55, 3, 0.33), (19.06, 2.96, 0.29)):
        p.box(art, 0, 1.63, up, w, w, t, PALE)
    p.box(light, 0, 1.63, 16.85, 1.36, 1.36, 2.28, AMBER)
    for x in (-1.07, 1.07):
        for y in (0.56, 2.7):
            p.box(art, x, y, 16.78, 0.32, 0.32, 2.41, LIGHT)
    art.tube(p(0, 1.63, 19.32), 1.95, 0.93, 0.87, SLATE, STONE, 8)
    art.tube(p(0, 1.63, 20.18), 0.94, 0.055, 4.93, SLATE, LIGHT, 8)
    p.box(art, 0, 1.63, 25.06, 0.117, 0.12, 1.57, BRASS)
    p.box(art, 0, 1.63, 26.02, 0.99, 0.12, 0.12, BRASS)
    for side in (-1, 1):
        lamp(art, light, p, side * 6.35, -2.43)
        bench(art, p, side * 4.66, -2.17, 0, WOOD)
        harvest(art, p, side * 8.09, -2.35, 0)
    # Fragment of a round tower traced into the paving away from the rider.
    for i in range(38):

        def mark(j, r):
            return p(1.8 + r * cos(j * 0.15), -7.6 + r * sin(j * 0.15), 0.054)

        flat(
            art,
            (mark(i, 3.2), mark(i + 1, 3.2), mark(i + 1, 3.44), mark(i, 3.44)),
            SLATE,
        )
        if i % 5 == 0:
            flat(
                light,
                (
                    mark(i, 3.22),
                    mark(i + 0.35, 3.22),
                    mark(i + 0.35, 3.42),
                    mark(i, 3.42),
                ),
                AMBER,
            )


def cafe(art, p, x, y, z):
    art.tube(p(x, y, z), 0.074, 0.074, 3.25, IRON, IRON, 6)
    art.tube(p(x, y, z + 0.78), 0.71, 0.71, 0.08, WOOD, WOOD, 10, WOOD)
    for i in (-1, 1):
        p.box(art, x + i * 0.79, y, z + 0.39, 0.48, 0.45, 0.09, WOOD)
        for j in (-1, 1):
            p.box(art, x + i * 0.79, y + j * 0.19, z, 0.35, 0.048, 0.39, IRON)
        p.box(art, x + i * 0.99, y, z + 0.45, 0.07, 0.45, 0.44, WOOD)
    for i in range(8):

        def edge(j, dz):
            return p(
                x + 1.8 * cos(j * pi / 4), y + 1.8 * sin(j * pi / 4), z + 2.53 + dz
            )

        shade = CLARET if i % 2 else lin(0xE73E2D)
        flat(art, (edge(i, 0), edge(i + 1, 0), p(x, y, z + 3.23)), shade)
        flat(
            art, (edge(i, 0), edge(i, -0.18), edge(i + 1, -0.18), edge(i + 1, 0)), shade
        )
        beam(art, p(x, y, z + 3.25), edge(i, 0.016), 0.025, 0.03, PALE)


def station(k, art, light, masonry, maples):
    # Match the transform in QuebecTerrace. Guideways rise one metre for
    # every metre into the bank. Each cab follows a separate pair of rails.
    p = Front(k, 1112, 17, 0.56)
    p.box(art, 0, 2, -5, 13, 4, 10.58, STONE)
    fieldstone(masonry, p, 0, -0.017, 0, 13, 5.58)
    art.roof(p(0, 2, 5.58), 13, 4, 2.54, p.angle, SLATE)
    p.box(art, 0, -0.09, 2.67, 12.95, 0.19, 1.02, PALE)
    p.lettering(art, "FUNICULAIRE", 0, -0.208, 2.805, 1.02, 11, 0x28252C)
    for side in (-1, 1):
        p.box(art, side * 6.32, 2, 5.54, 0.43, 4.32, 0.32, BOND)
        p.box(art, side * 6.22, 2, 5.57, 0.57, 1.15, 3.61, STONE)
        p.box(art, side * 6.22, 2, 9.17, 0.73, 1.31, 0.22, BOND)

    def sash(x, y, z, w, h):
        p.box(art, x, y, z, w, 0.21, h, BRASS)
        glazing(light, p, x, y - 0.116, z + 0.13, w - 0.24, h - 0.24, AMBER)
        for dx in (-1, 0, 1):
            glazing(
                art, p, x + dx * w * 0.212, y - 0.145, z + 0.1, 0.045, h - 0.16, INK
            )
        for j in range(1, 4):
            glazing(art, p, x, y - 0.156, z + h * j / 4, w - 0.21, 0.044, INK)
        p.box(art, x, y - 0.123, z - 0.048, w + 0.14, 0.23, 0.12, PALE)

    for j in range(-2, 3):
        sash(j * 2.53, -0.115, 3.89, 1.46, 1.53)
        if j == 0:
            p.box(art, 0, -0.13, 0, 2.32, 0.19, 2.64, BRASS)
            for dx in (-0.515, 0.515):
                glazing(art, p, dx, -0.265, 0.02, 0.9, 2.39, IRON)
                glazing(light, p, dx, -0.289, 0.6, 0.73, 1.63, GLOW)
        else:
            sash(j * 2.53, -0.11, 0.42, 1.99, 2.04)
    for x in (-3.83, 0, 3.83):
        p.box(art, x, 0.74, 5.6, 1.48, 1.89, 1.37, STONE)
        sash(x, -0.223, 5.77, 1.11, 1.12)
        art.roof(p(x, 0.74, 6.96), 1.61, 1.22, 0.71, p.angle + pi / 2, SLATE)
    # A stepped rock bank falls away beneath the truss.
    for j in range(8):
        y = 4.54 + 3 * j
        p.box(art, 0, y + 1.5, -8, 35, 3.14, y + 6.67, BOND)
        for side in (-1, 1):
            p.box(art, side * 4.23, y, 0, 0.21, 0.23, y - 0.36, IRON)
            beam(
                art,
                p(side * 4.23, y, y - 0.52),
                p(side * 4.23, y + 3, y - 0.52),
                0.17,
                0.22,
                SLATE,
            )
            beam(
                art,
                p(side * 4.23, y, y - 0.59),
                p(side * 4.23, y + 3, y + 2.02),
                0.21,
                0.19,
                TEAL,
            )
    for x in (-3.06, -0.68, 0.68, 3.06):
        beam(art, p(x, 4, 4), p(x, 24, 24), 0.26, 0.19, SLATE)
        beam(art, p(x, 4, 4.128), p(x, 24, 24.128), 0.12, 0.113, LIGHT)
    for j in range(22):
        y = 4.18 + 0.915 * j
        p.box(art, 0, y, y - 0.33, 8.54, 0.2, 0.23, IRON)
    for j in range(8):
        for side in (-1, 1):
            # Crossed crowns either side of the incline. The centre stays clear.
            x, y = side * (10 + j % 3), 5 + 3.3 * j
            for theta in (0.08, 1.56):
                dx, dy = 5.64 * cos(theta), 5.64 * sin(theta)
                z = y - 3
                i = (j + (1 if side == 1 else 0)) % 3
                picture(
                    maples,
                    [
                        p(x - dx, y - dy, z),
                        p(x + dx, y + dy, z),
                        p(x + dx, y + dy, z + 15),
                        p(x - dx, y - dy, z + 15),
                    ],
                    [
                        (i / 3 + 0.002, 0.502),
                        ((i + 1) / 3 - 0.002, 0.502),
                        ((i + 1) / 3 - 0.002, 0.998),
                        (i / 3 + 0.002, 0.998),
                    ],
                )
    for side in (-1, 1):
        fieldstone(masonry, p, side * 11.51, 4.07, -4, 10, 8.21)
        for j in range(3):
            x = side * (8.12 + j * 3.46)
            y = 4.46 + j * 1.42
            z = 1.64 - j * 0.46
            picture(
                maples,
                [
                    p(x - 5, y, z),
                    p(x + 5, y, z),
                    p(x + 5, y, z + 12),
                    p(x - 5, y, z + 12),
                ],
                [
                    (j / 3 + 0.002, 0.502),
                    ((j + 1) / 3 - 0.002, 0.502),
                    ((j + 1) / 3 - 0.002, 0.998),
                    (j / 3 + 0.002, 0.998),
                ],
            )
    # Upper pavilion, its two shadowed portals behind the station name.
    p.box(art, 0, 26, 20.8, 11.8, 4.7, 9.63, LIGHT)
    p.box(art, 0, 23.51, 23.16, 9.74, 0.38, 5.46, IRON)
    p.box(art, 0, 23.18, 23.16, 0.53, 0.32, 5.48, PALE)
    p.box(art, 0, 26, 30.4, 12.41, 5.62, 0.68, SLATE)
    p.lettering(art, "FUNICULAIRE", 0, 23.6, 29.02, 1.03, 9.44, 0x233B40)
    # Tall end wall frames the upper landing of the stairs.
    p.box(art, 14.58, 15, -3, 5.9, 21, 17.9, BOND)
    fieldstone(masonry, p, 14.58, 4.46, -2.91, 5.9, 17.71)
    for up in (2.2, 5.4, 8.6, 11.8):
        for x in (13.11, 15.90):
            sash(x, 4.28, up, 1.51, 2.2)
    art.roof(p(14.58, 15, 14.91), 21, 5.93, 2.76, p.angle + pi / 2, SLATE)
    p.box(art, 9.04, 20, -3, 5.85, 6.38, 12.75, STONE)
    # Café terraces climb beside the 59 treads. A centre handrail carries the lamps.
    for j in range(59):
        y, up = -4.8 + j * 0.368, j * 0.166
        p.box(art, 9.05, y, -2, 5.34, 0.375, up + 2, STONE if j % 2 else PALE)
        for x in (6.52, 9.05, 11.58):
            p.box(art, x, y, up, 0.057, 0.057, 1.026, GREEN)
        if j in (1, 21, 41):
            lamp(art, light, p, 9.05, y, up, 4)
    for x in (6.52, 9.05, 11.58):
        for up, colour in ((0.17, GREEN), (0.96, GREEN), (1.067, BRASS)):
            beam(art, p(x, -4.8, up), p(x, 16.56, up + 9.64), 0.088, 0.083, colour)
    for j in range(3):
        y, up = -6.79 + 2.37 * j, j * 0.66
        p.box(art, 4.21, y, -2, 4.38, 2.77, up + 2, STONE)
        cafe(art, p, 4.18, y, up)
        harvest(art, p, 4.31, y - 1.27, up)
    harvest(art, p, -3, -0.85, 0)
    lamp(art, light, p, -5.95, -0.9)
    # The walk between the road and the station is level with its doors.
    p.box(art, -0.28, -4.87, -5.6, 13.61, 10.44, 5.57, BOND)
    p.box(art, 9.05, -5.55, -5.6, 5.51, 1.56, 5.57, BOND)


def festoon(k, art, light, d):
    at, _ = site(k, d, 0)

    def cord(i):
        x = i / 12
        return at(3 * x, -5.13 + 10.26 * x, 4.82 + 4 * (x - 0.5) ** 2)

    for j in range(12):
        beam(art, cord(j), cord(j + 1), 0.032, 0.032, IRON)
        x, y, z = cord(j)
        light.tube((x, y, z - 0.17), 0.065, 0.104, 0.101, AMBER, GLOW, 6)
        light.tube((x, y, z - 0.069), 0.104, 0.055, 0.086, GLOW, LIGHT, 6)
    for j in (0, 12):
        x, y, z = cord(j)
        art.tube((x, y, z - 6.11), 0.057, 0.057, 6.28, IRON, IRON, 6, BRASS)


def hip(art, p, x, y, z, w, h):
    """Steep copper pyramid with an eave kick, raised seams and a brass finial."""

    def rim(i, r, up):
        a = i * pi / 2 + pi / 4
        return p(x + cos(a) * r * 1.4142, y + sin(a) * r * 1.4142, z + up)

    p.box(art, x, y, z - 0.16, w + 0.19, w + 0.19, 0.16, IRON)
    for i in range(4):
        for r0, r1, z0, z1 in (
            (w * 0.5, w * 0.389, 0, 0.63),
            (w * 0.389, 0.045, 0.63, h),
        ):
            a, b, c, d = (
                rim(i, r0, z0),
                rim(i + 1, r0, z0),
                rim(i + 1, r1, z1),
                rim(i, r1, z1),
            )
            art.face((a, b, c, d), (GREEN, GREEN, VERDIGRIS, VERDIGRIS))
            beam(art, a, d, 0.069, 0.066, TEAL)
            for j in (0.25, 0.5, 0.75):

                def lerp(f, t, fraction=j):
                    return tuple(u + fraction * (v - u) for u, v in zip(f, t))

                beam(art, lerp(a, b), lerp(d, c), 0.041, 0.048, TEAL)
    art.tube(p(x, y, z + h - 0.18), 0.105, 0.045, 1.5, BRASS, LIGHT, 6)
    art.tube(p(x, y, z + h + 0.17), 0.217, 0.18, 0.31, BRASS, LIGHT, 8, BRASS)


def rampart(k, art, light, masonry, station):
    """Kent enters from outside. Saint-Louis leaves from the Upper Town."""
    p = Front(k, station, 0)
    kent = station == 5580
    side = 1 if kent else -1
    span = 5.06 if kent else 5.52
    top = 8.09 if kent else 8.52
    foot = side * (span + 2.63)

    def opening(x, r, spring, rise, n):
        # A segment of a circle with the observed spring-to-crown rise.
        radius = (r * r + rise * rise) / (2 * rise)
        centre = spring + rise - radius
        for j in range(n):

            def edge(f):
                dx = (2 * f / n - 1) * r
                return (x + dx, centre + sqrt(max(0, radius * radius - dx * dx)))

            a, b = edge(j), edge(j + 1)
            # Recessed soffit. Amber at either entrance, cool in the middle.
            for t in (-1, 1):
                art.face(
                    (
                        p(a[0], 0, a[1]),
                        p(b[0], 0, b[1]),
                        p(b[0], 3 * t, b[1]),
                        p(a[0], 3 * t, a[1]),
                    ),
                    (BOND, BOND, PALE, PALE),
                )
                coords = [a, b, (b[0], top), (a[0], top)]
                picture(
                    masonry,
                    [p(u, 3 * t, z) for u, z in coords],
                    [(u / 4.2, z / 4.2) for u, z in coords],
                )
                stone = 0.62 if r > 2 else 0.31

                def block(i, height, t=t):
                    u, z = edge(i)
                    return p(
                        u + (u - x) * height / radius,
                        3.061 * t,
                        z + (z - centre) * height / radius,
                    )

                width = stone * (1.32 if j == n // 2 else 1)
                flat(
                    art,
                    (
                        block(j + 0.025, 0),
                        block(j + 0.975, 0),
                        block(j + 0.975, width),
                        block(j + 0.025, width),
                    ),
                    LIGHT if j == n // 2 else (PALE if j % 2 else lin(0xDBC5A2)),
                )
        for edge in (-1, 1):
            u = x + edge * r
            for face in (-1, 1):
                for j in range(round(spring / 0.5) + 1):
                    dz = (spring + 0.5) / (round(spring / 0.5) + 1)
                    w = (0.45 if r > 2 else 0.31) + 0.12 * (j % 2)
                    p.box(
                        art,
                        u + edge * w / 2,
                        face * 3.036,
                        -0.5 + j * dz,
                        w,
                        0.152,
                        dz - 0.015,
                        PALE,
                    )
                p.box(
                    art,
                    u + 0.22 * edge,
                    face * 3.019,
                    spring - 0.16,
                    0.62,
                    0.31,
                    0.186,
                    LIGHT,
                )
            # Soft amber colour at the base of the passage.
            art.face(
                (p(u, -3, -1), p(u, 3, -1), p(u, 3, spring), p(u, -3, spring)),
                (BRASS, BRASS, BOND, BOND),
            )
            for v in (-1.84, 1.84):
                p.box(art, u - edge * 0.068, v, 2.13, 0.171, 0.319, 0.81, IRON)
                p.box(light, u - edge * 0.098, v, 2.21, 0.199, 0.325, 0.61, GLOW)

    opening(0, span, 4.69 if kent else 5.05, 1.99, 27)
    opening(foot, 1.04, 3.17, 0.96, 13)
    outer = span + 5.69
    for a, b in ((span, abs(foot) - 1.04), (abs(foot) + 1.04, outer), (-outer, -span)):
        x, w = side * (a + b) / 2, b - a
        p.box(art, x, 0, -2, w, 5.99, top + 2, STONE)
        for t in (-1, 1):
            fieldstone(masonry, p, x, t * 3.013, -1.8, w, top + 1.8)
    p.box(art, 0, 0, top - 0.14, 2 * outer + 0.5, 6.51, 0.39, BOND)
    p.box(art, 0, 0, top + 0.22, 2 * outer + 0.5, 6.44, 0.21, PALE)
    for i in range(-5, 6):
        if side * i > 2:
            continue
        h = 1.02 if i else 1.66
        w = 1.36 if i else 2.42
        p.box(art, i * 1.94, 0, top + 0.43, w, 6.1, h, STONE)
        p.box(art, i * 1.94, 0, top + h + 0.39, w + 0.12, 6.23, 0.14, PALE)
    p.box(art, 0, -3.118, top + 0.61, 1.76, 0.27, 1.16, PALE)
    p.box(art, 0, -3.271, top + 0.74, 1.52, 0.06, 0.91, IRON)
    p.lettering(
        light,
        "KENT" if kent else "ST-LOUIS",
        0,
        -3.31,
        top + 1.038,
        0.37,
        1.34,
        0xFFDA95,
    )

    for t in (-1, 1):
        x = t * (outer + 15.1)
        p.box(art, x, 1, -4, 30.31, 4.3, 10.83, STONE)
        fieldstone(masonry, p, x, -1.18, -3.8, 30.31, 10.74)
        p.box(art, x, 1, 6.85, 30.43, 4.64, 0.35, GREEN)
        for j in range(14):
            p.box(art, t * (outer + 1.22 + j * 2.15), 1, 7.13, 1.28, 4.51, 0.79, STONE)
    # The Kent footway runs under a single square tower. The Saint-Louis
    # cylinder is in front of the square tower, on the other side of the road.
    apex = 14.42 if kent else 13.94
    p.box(art, foot, 0, top + 0.42, 4.96, 5.95, apex - top - 0.42, STONE)
    fieldstone(masonry, p, foot, -3.007, top + 0.425, 4.96, apex - top - 0.425)
    for edge in (-1, 1):
        for j in range(23):
            p.box(
                art,
                foot + edge * 2.25,
                -3.058,
                j * 0.621,
                0.44 + 0.22 * (j % 2),
                0.18,
                0.591,
                PALE,
            )
    for i in (-1, 0, 1):
        x = foot + i * 1.26
        p.box(art, x, -3.104, apex - 2.84, 0.78, 0.33, 1.89, PALE)
        p.box(art, x, -3.292, apex - 2.71, 0.46, 0.087, 1.58, INK)
        glazing(light, p, x, -3.34, apex - 2.54, 0.175, 1.26, AMBER)
    for h in (top + 0.67, apex - 0.27):
        p.box(art, foot, 0, h, 5.46, 6.22, 0.283, PALE)
    hip(art, p, foot, 0, apex, 6.42, 5.52)
    if kent:
        p.box(art, foot, -3.62, top + 0.63, 4.01, 1.56, 0.848, STONE)
        hip(art, p, foot, -3.11, top + 1.5, 4.09, 1.17)
        x = -span - 2.91
        for i in range(4):
            u = x - 1.56 + i * 1.04
            for j in range(3):
                p.box(
                    art,
                    u,
                    -3.15 - 0.139 * j,
                    top - 2.07 + 0.45 * j,
                    0.49,
                    0.62 + j * 0.41,
                    0.49,
                    PALE,
                )
        p.box(art, x, -3.69, top - 0.79, 4.89, 1.81, 0.52, PALE)
        p.box(art, x, -4.21, top - 0.31, 4.72, 0.65, 1.56, STONE)
        fieldstone(masonry, p, x, -4.546, top - 0.26, 4.72, 1.51)
        p.box(art, x, -4.21, top + 1.19, 4.87, 0.8, 0.21, PALE)
    else:
        x, y = foot - 4.01, -3.01
        art.tube(p(x, y, -2), 2, 2, 14.39, BOND, STONE, 18)
        for h in (0.11, 5.66, 8.53, 11.99, 12.31):
            art.tube(p(x, y, h), 2.13, 2.13, 0.29, STONE, PALE, 18, PALE)
        for i in range(7):
            a = i * pi / 7
            for h in (3.83, 9.67):
                pt = p(x + 2 * cos(a), y - 2 * sin(a), h)
                art.box(pt, (0.42, 0.17, 1.76), p.angle + pi / 2 - a, INK)
                light.box(pt, (0.19, 0.225, 1.54), p.angle + pi / 2 - a, AMBER)
        art.tube(p(x, y, 12.58), 2.39, 0.075, 6.28, GREEN, VERDIGRIS, 18)
        for i in range(18):
            a = i * tau / 18
            beam(
                art,
                p(x + 2.41 * cos(a), y + 2.41 * sin(a), 12.58),
                p(x, y, 18.96),
                0.071,
                0.085,
                TEAL,
            )
        art.tube(p(x, y, 18.78), 0.12, 0.044, 1.88, BRASS, LIGHT, 6)
    for d in (station - 42, station - 16, station + 16):
        for v in (-5.21, 5.21):
            lamp(art, light, Front(k, d, v), 0, 0)


def kiosk(k, art, light, d, v):
    p = Front(k, d, v, 0.24, 0.21)

    def circle(i, r, z):
        angle = (i + 0.5) * pi / 4
        return p(r * sin(angle), -r * cos(angle), z)

    for i in range(8):
        # Each octagonal roof bay is striped across the slope. The shallow
        # skirt breaks into a domed cap and a neck below the flag staff.
        arc = (
            (3.64, 3.41),
            (3.11, 3.59),
            (2.43, 4.42),
            (1.74, 4.99),
            (0.87, 5.38),
            (0.26, 5.46),
        )
        for j in range(len(arc) - 1):
            (r, h), (rr, hh) = arc[j : j + 2]
            a, b, c, e = (
                circle(i, r, h),
                circle(i + 1, r, h),
                circle(i + 1, rr, hh),
                circle(i, rr, hh),
            )
            m = tuple((s + t) / 2 for s, t in zip(a, b))
            n = tuple((s + t) / 2 for s, t in zip(c, e))
            flat(art, (a, m, n, e), GREEN)
            flat(art, (m, b, c, n), LIGHT)
            beam(art, a, e, 0.039, 0.035, TEAL)
        for height, radius, width, colour in (
            (0, 0.185, 0.57, TEAL),
            (0.53, 0.147, 0.18, PALE),
            (0.64, 0.076, 2.09, GREEN),
            (2.67, 0.123, 0.19, PALE),
            (2.86, 0.144, 0.5, TEAL),
        ):
            art.tube(
                circle(i, 3.06, height),
                radius,
                radius,
                width,
                colour,
                colour,
                8,
                colour,
            )

        def along(f, z, r=3.06, i=i):
            return tuple(
                x + f * (y - x) for x, y in zip(circle(i, r, z), circle(i + 1, r, z))
            )

        for z in (2.92, 3.32):
            beam(art, along(0, z), along(1, z), 0.103, 0.116, TEAL)
        for j in range(4):
            for end in (0, 1):
                beam(
                    art,
                    along((j + end) / 4, 2.92),
                    along((j + 1 - end) / 4, 3.32),
                    0.038,
                    0.046,
                    GREEN,
                )
        # Ornamental braces and scalloped fascia.
        for j in range(8):
            a, b = j / 8, (j + 1) / 8
            beam(
                art,
                along(a, 2.19 + 0.65 * sin(pi * a)),
                along(b, 2.19 + 0.65 * sin(pi * b)),
                0.063,
                0.098,
                GREEN,
            )
            mid = (a + b) / 2
            flat(
                art,
                (
                    along(a, 3.42, 3.64),
                    along(b, 3.42, 3.64),
                    along(b, 3.31, 3.64),
                    along(mid, 3.16, 3.64),
                    along(a, 3.31, 3.64),
                ),
                LIGHT,
            )
    p.box(art, 0, -2.93, 2.51, 1.87, 0.126, 0.461, IRON)
    p.box(art, 0, -3.013, 2.55, 1.79, 0.06, 0.383, PALE)
    if d == 4644:
        p.lettering(art, "VICTORIA", 0, -3.064, 2.612, 0.36, 1.66, 0x163C32)
    else:
        p.lettering(
            art,
            {4555: "LOUISE", 4735: "LORNE", 4824: "PLESSIS"}[d],
            0,
            -3.064,
            2.612,
            0.36,
            1.66,
            0x163C32,
        )
    art.tube(p(0, 0, 5.41), 0.281, 0.093, 0.42, TEAL, GREEN, 9, GREEN)
    art.tube(p(0, 0, 5.78), 0.074, 0.049, 2.38, IRON, GREEN, 8, GREEN)
    art.tube(p(0, 0, 8.11), 0.116, 0.085, 0.17, BRASS, LIGHT, 8, LIGHT)
    bench(art, p, 0, 0.5, 0, GREEN)
    light.tube(p(0, 0, 2.77), 0.127, 0.22, 0.24, AMBER, GLOW, 8)
    light.tube(p(0, 0, 3.01), 0.22, 0.106, 0.23, GLOW, LIGHT, 8, LIGHT)


def promenade(k, art, light, side, deck):
    for d in range(4490, 4890, 3):
        a, _ = site(k, d)
        b, _ = site(k, d + 3)
        edge = side * 11.23
        picture(
            deck,
            (
                a(0, -9.2 * side, 0.21),
                b(0, -9.2 * side, 0.21),
                b(0, edge, 0.21),
                a(0, edge, 0.21),
            ),
            ((0, 0), (1.4, 0), (1.4, 4.2), (0, 4.2)),
        )
        # The inner edge sits against a planted embankment. Join the bank
        # at deck level so there is no exposed edge on the outside bend.
        a0, b0 = a(0, -9.14 * side, 0.218), b(0, -9.14 * side, 0.218)
        a1, b1 = a(0, -16 * side, 2.6), b(0, -16 * side, 2.6)
        art.face((a0, a1, b1, b0), (BOND, STONE, STONE, BOND))
        beam(art, a0, b0, 0.23, 0.25, PALE)
        for h, t in ((0.34, 0.08), (1.17, 0.064), (1.33, 0.098)):
            beam(art, a(0, edge, h), b(0, edge, h), t, t, GREEN)
        for i in range(8):
            f = i / 8
            here = tuple(
                u + f * (v - u) for u, v in zip(a(0, edge, 0.21), b(0, edge, 0.21))
            )
            art.box(here, (0.04, 0.04, 1.13) if i else (0.094, 0.094, 1.24), 0, GREEN)
    for d in (4555, 4644, 4735, 4824):
        kiosk(k, art, light, d, 7.31 * side)
    for d in range(4502, 4886, 19):
        p = Front(k, d, -5.23 * side, 0, 0.22)
        lamp(art, light, p, 0, 0)
        if d % 2:
            bench(art, Front(k, d, -5.98 * side, -pi / 2, 0.22), 3.32, 0, 0, GREEN)
        if min(abs(d - u) for u in (4555, 4644, 4735, 4824)) > 8:
            bench(art, Front(k, d, 10.12 * side, pi / 2, 0.22), 0, 0, 0, GREEN)
    for d in (4603, 4662, 4702, 4777):
        lamp(art, light, Front(k, d, 10.12 * side, 0, 0.22), 0, 0)


def levis(shore):
    # Lift the wooded crest in layers behind the folded white roof of the
    # passenger terminal. Muted colours mimic the river haze at this distance.
    def cliff(i):
        return (
            1580 + 21 * sin(i * 0.57),
            -1230 + i * 28,
            72 + 8 * sin(i * 0.29) + 5 * sin(i * 0.13),
        )

    for i in range(86):
        x, y, h = cliff(i)
        xx, yy, hh = cliff(i + 1)
        shade = lin(0x9B8093)

        # Distant foothills above Lévis. Lower the contrast towards the sky.
        def crest(j):
            return 116 + 16 * sin(j * 0.4) + 30 * sin(j * 0.19) + 4.7 * sin(j)

        shore.face(
            (
                (2011, y, 8),
                (2011, yy, 8),
                (2011, yy, crest(i + 1)),
                (2011, y, crest(i)),
            ),
            (lin(0x5C526B), lin(0x5C526B), shade, shade),
        )
        for dx, dz, w, col in (
            (0, 6, 14, 0x82706F),
            (50, 17, h - 17, 0x99766B),
            (168, h, 49, 0x81748B),
        ):
            za = dz if dx < 168 else h
            zb = dz if dx < 168 else hh
            shore.face(
                (
                    (x + dx, y, za - 0.99),
                    (xx + dx, yy, zb - 0.99),
                    (xx + dx + 87, yy, zb + w),
                    (x + dx + 87, y, za + w),
                ),
                (lin(0x4B5064), lin(0x4B5064), lin(col), lin(col)),
            )
        # Narrow stone riverfront houses on the first shelf, with a broken roofline above.
        for j in range(2):
            for k in range(2):
                roof_h = (22 if j == 0 else h + 1) + 7 * k + i % 11
                px, py = x + 68 + j * 67, y + k * 14
                shade = lin(
                    (0xAF9292, 0xB99E87, 0x826E79, 0x897684)[(i + k + 2 * j) % 4]
                )
                # Only the river elevation is visible from Québec. The two
                # gables and one roof plane still read in perspective.
                flat(
                    shore,
                    (
                        (px - 8, py - 6.7, roof_h - 31),
                        (px - 8, py + 6.7, roof_h - 31),
                        (px - 8, py + 6.7, roof_h),
                        (px - 8, py - 6.7, roof_h),
                    ),
                    shade,
                )
                flat(
                    shore,
                    (
                        (px - 8.6, py - 6.9, roof_h),
                        (px - 8.6, py + 6.9, roof_h),
                        (px, py + 6.9, roof_h + 5),
                        (px, py - 6.9, roof_h + 5),
                    ),
                    SLATE if i % 3 else BOND,
                )
                for end in (-6.7, 6.7):
                    flat(
                        shore,
                        (
                            (px - 8, py + end, roof_h),
                            (px + 8, py + end, roof_h),
                            (px, py + end, roof_h + 5),
                        ),
                        shade,
                    )
                if -810 < y < 340:
                    for n in range(3):
                        flat(
                            shore,
                            [
                                (px - 8.34, py - 4 + n * 4 + u, roof_h - 5 + v)
                                for u, v in ((-1, 0), (1, 0), (1, 3.27), (-1, 3.27))
                            ],
                            AMBER if (i + 2 * k + n) % 5 == 0 else SLATE,
                        )
            for n in range(3):
                tint = lin(
                    (0x915848, 0xAF814B, 0x6D6758, 0x8C4B3A)[(i + n + 2 * j) % 4]
                )
                base = h - 32 + j * 16
                peak = base + 17 + (5 * i + 7 * n + 3 * j) % 15
                cx, cy = x + 89 + j * 40, y + 9 * n + 4 * sin(i * n + j)
                shadow = lin(0x685254)
                middle = (cx - 5, cy, peak - 3)
                left, right = (cx, cy - 11, peak - 6), (cx, cy + 10, peak - 7)
                bottom = (cx, cy, base)
                crown = (cx, cy - 2, peak + 4)
                shore.face((bottom, right, middle, left), (shadow, tint, tint, shadow))
                shore.face((left, middle, crown), (shadow, tint, tint))
                flat(shore, (middle, right, crown), tint)
    # Notre-Dame-de-la-Victoire. Two lanterns beneath a single sharp spire.
    x, y = 1748, -187
    shore.box((x, y, 48), (63, 37, 51), 0, PALE)
    shore.roof((x, y, 99), 65, 40, 17, 0, GREEN)
    shore.box((1718, y, 72), (12, 13, 54), 0, PALE)
    for z in (124, 138):
        shore.tube((1718, y, z), 8, 6, 9, BOND, PALE, 8)
        shore.tube((1718, y, z + 9), 8, 4, 6, GREEN, VERDIGRIS, 8)
    shore.tube((1718, y, 152), 5, 0.07, 29, SLATE, TEAL, 8)
    for px, py, w, h in ((1780, -327, 119, 118), (1768, -60, 84, 104)):
        shore.box((px, py, 51), (39, w, h - 51), 0, BOND)
        shore.roof((px, py, h), w, 42, 15, pi / 2, SLATE)
        for j in range(16):
            shore.box(
                (px - 20, py - w / 2 + 3 + j * w / 16, h - 23), (1.5, 2.77, 18), 0, PALE
            )
    shore.box((1560, -163, 3), (117, 258, 7), 0, SLATE)
    for j in range(17):
        shore.box((1501, -284 + j * 14, 4), (2.04, 2.91, 6.91), 0, INK)
    for side in (-1, 1):
        y = -163 + side * 89
        shore.box((1470, y, 3.8), (76, 4.3, 5.62), 0, BOND)
        for j in range(3):
            shore.box((1435 + j * 24, y, 4), (4.72, 8, 8.5), 0, IRON)
            shore.box((1435 + j * 24, y, 12.5), (4.72, 8, 0.85), 0, PALE)
        for j in range(7):
            shore.box((1512, y + j * 4, 9.1), (0.53, 0.49, 6.32), 0, INK)
            shore.box((1512, y + j * 4, 15.42), (0.77, 0.78, 0.8), 0, GLOW)

    shore.box((1540, -148, 9), (35, 84, 17), 0, TEAL)
    for j in range(13):
        shore.box(
            (1522, -188 + j * 6.62, 10), (1, 4.24, 13), 0, AMBER if j % 3 else PALE
        )
    for j in range(3):
        y = -197 + j * 32
        flat(
            shore,
            ((1510, y, 29), (1511, y + 34, 23), (1576, y + 32, 28), (1576, y, 29)),
            LIGHT,
        )
        flat(
            shore,
            ((1510, y, 29), (1510, y, 26), (1511, y + 34, 20), (1511, y + 34, 23)),
            PALE,
        )


def mountain(k, art, light, masonry, tree, building):
    # Looking uphill the rail is at the right. Both cornice and coping
    # follow the changing gradient, even at the transition onto level ground.
    for d in range(2060, 2510, 4):
        a, h = site(k, d, -5.94)
        b, _ = site(k, d + 4, -5.94)

        def at(f, offset, up, a=a, b=b):
            return tuple(
                u + f * (v - u) for u, v in zip(a(0, offset, up), b(0, offset, up))
            )

        picture(
            masonry,
            (a(0, 0, -2), b(0, 0, -2), b(0, 0, 4.25), a(0, 0, 4.25)),
            ((0, 0), (1, 0), (1, 1.56), (0, 1.56)),
        )
        flat(
            art,
            (a(0, 0, 4.26), b(0, 0, 4.26), b(0, -18, 1.26), a(0, -18, 1.26)),
            lin(0x71663E),
        )
        beam(art, a(0, 0, 4.25), b(0, 0, 4.25), 0.49, 0.26, PALE)
        beam(art, a(0, 0, 5.39), b(0, 0, 5.39), 0.107, 0.095, GREEN)
        beam(art, a(0, 1.51, 1.09), b(0, 1.51, 1.09), 0.087, 0.082, GREEN)
        for j in range(6):
            art.box(at(j / 6, 0, 4.36), (0.052, 0.064, 1.03), h, GREEN)
            if j % 3 == 0:
                art.box(at(j / 6, 1.51, -0.22), (0.058, 0.067, 1.39), h, GREEN)
    for d in range(2060, 2510, 11):
        tree(d, -10 - d % 11, d % 3, 17 + d % 6)
    for d in range(2080, 2480, 24):
        lamp(art, light, Front(k, d, -5.04), 0, 0)
    for d in range(2080, 2425, 13):
        if 2250 <= d <= 2325:
            continue
        building(d, 11.57, 12.3, 8.52, 9.44 + d % 4, d % 3)
    # Keep the thresholds above the slope and line the exposed edge with
    # low guard stones and a narrow flight of steps.
    for d in range(2232, 2338, 3):
        a, h = site(k, d, 5.51)
        b, _ = site(k, d + 3, 5.51)
        flat(art, (a(0, 0, 0.11), b(0, 0, 0.11), b(0, 12, 0.06), a(0, 12, 0.06)), BOND)
        beam(art, a(0, 0, 0.19), b(0, 0, 0.19), 0.21, 0.29, PALE)
        if d % 4:
            art.box(a(0, 0.38, 0.11), (0.32, 0.32, 0.67), h, STONE)
    for d in (2265, 2288, 2315):
        lamp(art, light, Front(k, d, 6.35), 0, 0)
    for d in (2269, 2282, 2301, 2323):
        tree(d, 12 + (d % 4), d % 3, 7 + d % 4)
    # Recess the houses on the bend to leave an uninterrupted view to the château.
    for i, d in enumerate((2254, 2269, 2284, 2299, 2314)):
        building(d, 15 + 3.91 * i, 13.46, 8.5, 8.36 + i * 0.86, i % 3)


def frontenac(art, light, at, angle, floor):
    # Cornice and dormers on the projecting roof above the existing elevation.
    for side in (-1, 1):
        art.box(at(0, side * 13.72, floor + 62.69), (34.8, 1.43, 1.41), angle, PALE)
        for x in (-13.75, 13.75):
            art.tube(at(x, side * 13.46, floor + 52), 2.18, 2.18, 13.5, STONE, PALE, 10)
            art.tube(
                at(x, side * 13.46, floor + 65.5),
                2.71,
                0.089,
                10.26,
                GREEN,
                VERDIGRIS,
                10,
            )
        for x in range(-15, 16, 3):
            beam(
                art,
                at(x, side * 14.43, floor + 64.3),
                at(x * 0.74, 0, floor + 82.19),
                0.17,
                0.21,
                TEAL,
            )
        for x in (-7.4, 0, 7.4):
            art.box(at(x, side * 9.67, floor + 67.23), (2.8, 4.36, 4.5), angle, PALE)
            art.box(at(x, side * 11.92, floor + 68.32), (1.61, 0.26, 2.87), angle, IRON)
            art.roof(
                at(x, side * 9.67, floor + 71.72),
                4.53,
                2.91,
                2.93,
                angle + pi / 2,
                VERDIGRIS,
            )
        art.tube(at(side * 10.11, 0, floor + 81.32), 0.32, 0.15, 6.49, BRASS, LIGHT, 6)
        art.tube(
            at(side * 10.11, 0, floor + 81.21), 1.29, 0.074, 3.32, GREEN, VERDIGRIS, 7
        )
        # Match the lit panes to the authored 1240 × 552 elevation atlas.
        for row, xs in (
            (217, [523, 570, 592, 670, 716]),
            (243, [543, 570, 644, 691]),
            (271, [523, 592, 619, 670]),
            (298, [543, 619, 644]),
            (324, [523, 592, 644]),
            (
                399,
                [110, 267, 285, 343, 358, 539, 588, 631, 649, 747, 822, 879, 945, 978],
            ),
            (
                427,
                [55, 151, 263, 341, 355, 391, 475, 551, 620, 650, 823, 907, 980, 1091],
            ),
            (
                458,
                [54, 153, 201, 286, 314, 364, 475, 539, 569, 605, 750, 855, 945, 975],
            ),
            (490, [54, 121, 202, 287, 314, 391, 475, 569, 631, 746, 855, 975, 1090]),
        ):
            for u in xs:
                x = (u / 1240 - 0.5) * 159
                z = floor + (1 - row / 552) * 75
                tint = (AMBER, GLOW, lin(0xE1812D))[(row + u) % 3]
                flat(
                    light,
                    [
                        at(x + dx, side * 20.114, z + dz)
                        for dx, dz in (
                            (-0.52, -0.8),
                            (0.52, -0.8),
                            (0.52, 0.8),
                            (-0.52, 0.8),
                        )
                    ],
                    tint,
                )


def shops(k, art, light):
    for d, v in (
        (73, 13.56),
        (93, 13.67),
        (93, -23.79),
        (1072, -7.33),
        (1091, 12.66),
        (1135, -6.68),
    ):
        p = Front(k, d, v, pi / 2 if v > 0 else -pi / 2)
        for j in range(-5, 6):
            x = j * 0.46
            colour = CLARET if j % 2 else LIGHT
            flat(
                art,
                (
                    p(x - 0.23, 0.65, 3.41),
                    p(x + 0.23, 0.65, 3.41),
                    p(x + 0.23, -1.69, 2.87),
                    p(x - 0.23, -1.69, 2.87),
                ),
                colour,
            )
            glazing(art, p, x, -1.69, 2.64, 0.46, 0.24, colour)
        p.box(art, 0, 0.53, 3.4, 5.39, 0.29, 0.13, IRON)
        for x in (-2.37, 2.37):
            p.box(art, x, -1.601, -0.41, 0.068, 0.071, 3.22, GREEN)
        for x in (-2, -1, 0, 1, 2):
            light.tube(p(x, -1.39, 2.63), 0.061, 0.112, 0.134, AMBER, GLOW, 6, GLOW)
        harvest(art, p, -1.25, -1.076, -0.21)


def warm_windows(
    at, angle, art, light, side, floor, width, depth, height, kind, station
):
    """Match the upper casements to the three 455 by 450 façade tiles."""
    tint = (AMBER, GLOW, lin(0xF89353))
    for j, centre in enumerate(((122, 345), (121, 343), (138, 319))[kind]):
        x = (centre / 455 - 0.5) * width
        if (int(station) + j) % 4 == 0:
            continue
        bottom = floor + height * 0.65
        for col in (-1, 1):
            for row in range(3):
                px = x + col * 0.034 * width
                y = side * (depth / 2 + 0.057)
                z = bottom + 0.057 * row * height
                a = 0.025 * width
                b = 0.051 * height
                pane = tint[(int(station) + j + row // 2) % 3]
                light.face(
                    (
                        at(px - a, y, z),
                        at(px + a, y, z),
                        at(px + a, y, z + b),
                        at(px - a, y, z + b),
                    ),
                    (pane, pane, AMBER, AMBER),
                )
        if kind == 0:
            for dx in (-1, 1):
                xx = x + dx * width * 0.122
                shade = BRASS if station % 2 else CLARET
                art.box(
                    at(xx, side * (depth / 2 + 0.079), floor + 0.61 * height),
                    (0.066 * width, 0.085, 0.24 * height),
                    angle,
                    shade,
                )
                for h in (0.636, 0.806):
                    art.box(
                        at(xx, side * (depth / 2 + 0.142), floor + h * height),
                        (0.062 * width, 0.061, 0.083),
                        angle,
                        IRON,
                    )
        if kind == 1:
            art.box(
                at(x, side * (depth / 2 + 0.165), floor + 0.578 * height),
                (0.21 * width, 0.31, 0.18),
                angle,
                TEAL,
            )
            for n in range(6):
                u = x + width * (n - 2.5) * 0.031
                art.tube(
                    at(u, side * (depth / 2 + 0.165), floor + 0.579 * height + 0.16),
                    0.091,
                    0.163,
                    0.22,
                    GREEN,
                    CLARET,
                    6,
                    CLARET,
                )
