"""Reconstruct the outlines of the upper terraces and roofless urban sector."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import site
from worldkit import lin

STONE = lin(0xC4BEAE)
SHADE = lin(0x767568)
CAP = lin(0xD5CDB3)
LAWN = lin(0x88BE35)
DARK = lin(0x355F12)
WALL = 0.54


def align(at, x, y, z, angle):
    sn, cs = math.sin(angle), math.cos(angle)

    def point(u, v, w=0):
        return at(x + u * cs - v * sn, y + u * sn + v * cs, z + w)

    return point


def tuft(art, center, size):
    x, y, z = center
    for n in range(7):
        a = n * 2.46
        dx = size * math.cos(a)
        dy = size * math.sin(a)
        tip = (x + dx, y + dy, z + size * (0.743 + 0.33 * math.cos(n * 2.1)))
        left = (x + 0.153 * dy, y - 0.153 * dx, z - 0.03)
        right = (x - 0.153 * dy, y + 0.153 * dx, z - 0.03)
        art.face((left, right, tip), (DARK, DARK, lin(0xB9CA48)))


def gable(art, stone, at, yaw, length, width, thatch=False):
    """Open doorway at the end facing the terraces. The jambs lean inward."""
    a, b = length / 2, width / 2
    top = 2.88
    rise = 2.8 if thatch else 2.25
    for sign in (-1, 1):
        stone.box(at(0, sign * b, -0.06), (length + WALL, WALL, top + 0.06), yaw, STONE)
        # Shallow trapezoidal niches face into the open court.
        for n in (-1, 1):
            centre = n * length * 0.238
            wall = sign * (b + WALL * 0.5 + 0.024)
            niche = (
                at(centre - 0.433, wall, 1.46),
                at(centre + 0.433, wall, 1.46),
                at(centre + 0.32, wall, 2.248),
                at(centre - 0.32, wall, 2.248),
            )
            art.face(niche, (lin(0x473729),) * 4)
            stone.box(at(centre, wall, 2.23), (1.178, 0.139, 0.174), yaw, CAP)
        # Lintel and sloped jamb of the splayed opening.
        stone.box(at(-a, sign * (b + 0.77) / 2, -0.06), (WALL, b - 0.77, 2.35), yaw, STONE)
        beam(stone, at(-a, sign * 0.88, 0.03), at(-a, sign * 0.666, 2.29), 0.57, 0.326, CAP)
        for x in (-a - WALL / 2, a - WALL / 2):
            outer = x + WALL
            for u in (x, outer):
                stone.face((at(u, sign * b, top), at(u, 0, top + rise), at(u, 0, top)), (STONE, CAP, STONE))
            stone.face(
                (at(x, sign * b, top), at(outer, sign * b, top), at(outer, 0, top + rise), at(x, 0, top + rise)),
                (STONE, STONE, CAP, CAP),
            )
    stone.box(at(a, 0, -0.06), (WALL, width, top + 0.06), yaw, STONE)
    stone.box(at(-a, 0, 2.29), (WALL, width, top - 2.29), yaw, CAP)
    stone.box(at(-a, 0, 2.228), (0.665, 2.34, 0.284), yaw, STONE)
    art.box(at(-a + 0.28, 0, 0.015), (0.18, 1.56, 2.292), yaw, lin(0x221F1B))
    if not thatch:
        return
    # A small unlit opening in the gable and a timber tie under a deep straw ridge.
    art.box(at(-a - 0.28, 0, top + 0.28), (0.124, 0.894, 0.74), yaw, lin(0x241C10))
    art.box(at(-a - 0.31, 0, top + 0.94), (0.094, 1.091, 0.118), yaw, lin(0x754625))
    art.box(at(0, 0, top + rise - 0.1), (length + 1.52, 0.56, 0.36), yaw, lin(0xAC7229))
    for side in (-1, 1):
        for j in range(39):
            x = (j / 38 - 0.5) * (length + 1.03)
            hue = lin((0xC48132, 0xE4A944, 0xEDB857, 0xC99A46, 0xE2B05A)[j % 5])
            beam(
                art,
                at(x, 0, top + rise + 0.064),
                at(x, side * (b + 0.819), top - 0.524 + 0.083 * math.sin(j)),
                0.403,
                0.394,
                hue,
            )


def plinth(stone, at, heading, length, width, height):
    stone.box(at(0, 0, -height), (length, width, height), heading, STONE)
    stone.box(at(0, 0, -0.195), (length + 0.18, width + 0.18, 0.211), heading, CAP)


def ledges(k, art, stone):
    at, h = site(k, 8400)
    # Bend each retaining wall in sections, leaving one narrow stair
    # between them. The grass on top is a separate, continuous face.
    corners = (-16, -9, -2, 2.26, 3.92, 12, 22, 30)

    def point(x, d, z):
        return at(x, 6.7 + 0.008 * x * x + d, z)

    for i in range(8):
        front = i * 2.87
        back = front + 2.87
        z = 0.171 + i * 0.72
        for x, u in pairwise(corners):
            if x == 2.26:
                continue
            a, b = point(x, front, z), point(u, front, z)
            c, d = point(u, back, z), point(x, back, z)
            low = z - (1.16 if i else 58.45)
            stone.face(
                (point(x, front - 0.21, low), point(u, front - 0.21, low), b, a), (SHADE, SHADE, STONE, STONE)
            )
            art.face((a, b, c, d), (LAWN, LAWN, DARK, DARK))
            for n in range(3):
                q = x + 0.27 * (n + 1) * (u - x)
                if (n + i + int(x)) % 3:
                    tuft(art, point(q, front + 0.31, z), 0.181 + 0.052 * math.sin(q))
            for t in (x, u):
                if t in (-16, 2.26, 3.92, 30):
                    stone.face(
                        (point(t, front, z), point(t, back, z), point(t, back, -28), point(t, front, -28)),
                        (STONE, STONE, SHADE, SHADE),
                    )
            # The exposed caps and a narrow shadow underneath emphasise the batter.
            beam(stone, a, b, 0.214, 0.154, CAP)
            beam(
                art,
                point(x, front - 0.089, z - 0.113),
                point(u, front - 0.089, z - 0.113),
                0.071,
                0.075,
                lin(0x554F41),
            )
        for j in range(5):
            up = z + j * 0.144
            stone.box(point(3.09, front + 0.287 + 0.574 * j, up - 0.33), (1.68, 0.584, 0.34), h, STONE)
    # Carry the ground behind the upper wall so the reverse view isn't hollow.
    crown = 5.931
    for x, u in pairwise(corners):
        a, b = point(x, 22.96, crown), point(u, 22.96, crown)
        c, d = at(u, 51, crown), at(x, 51, crown)
        stone.face(
            (point(x, 22.84, crown - 1.1), point(u, 22.84, crown - 1.1), b, a), (SHADE, SHADE, STONE, STONE)
        )
        art.face((a, b, c, d), (LAWN, LAWN, DARK, DARK))
        art.face((c, d, at(x - 18, 93, -118), at(u + 8, 93, -118)), (DARK, DARK, SHADE, SHADE))
    # Return the steps around the flanks so riders also see fields
    # on the approach and when leaving the overlook.
    for x, side in ((-16, -1), (30, 1)):
        for j in range(7):
            u = x + side * 0.971 * j
            v = u + side * 0.971
            for i in range(8):
                z = 0.171 + i * 0.72 - 0.795 * j - 0.024
                front = 2.87 * i
                back = front + 2.87
                a = point(u, front, z)
                b = point(v, front, z)
                c = point(v, back, z)
                d = point(u, back, z)
                art.face((a, b, c, d), (DARK, LAWN, LAWN, DARK))
                # The last wall wraps down to the hillside. On the inside
                # faces the lower course hides everything below the batter.
                drop = z - 0.832 if j < 6 else -97
                base = z - 0.827 if i else -97
                stone.face((b, c, point(v, back, drop), point(v, front, drop)), (STONE, CAP, SHADE, SHADE))
                stone.face((a, b, point(v, front, base), point(u, front, base)), (STONE, CAP, SHADE, SHADE))
                if i == 7:
                    stone.face((c, d, point(u, back, -97), point(v, back, -97)), (CAP, STONE, SHADE, SHADE))
                if j == 6:
                    bottom = point(v, front + 0.37, z - 1.2 * i - 1.71)
                    tuft(art, bottom, 0.78 + 0.3 * math.sin(i))
                if (i + j) % 3 == 0:
                    tuft(art, point(v - 0.326 * side, front + 1.34, z), 0.47)
        for j in range(7):
            a = x + side * 0.971 * j
            b = a + 0.971 * side
            z = crown - 0.795 * j
            drop = z - 0.83 if j < 6 else -97
            edge = point(a, 22.96, z), point(b, 22.96, z), at(b, 51, z), at(a, 51, z)
            art.face(edge, (DARK, LAWN, DARK, LAWN))
            stone.face((edge[1], edge[2], at(b, 51, drop), point(b, 22.96, drop)), (CAP, STONE, SHADE, SHADE))
            stone.face(
                (edge[0], edge[1], point(b, 22.96, z - 0.87), point(a, 22.96, z - 0.87)),
                (CAP, STONE, SHADE, SHADE),
            )
            stone.face((edge[2], edge[3], at(a, 51, -97), at(b, 51, -97)), (STONE, STONE, SHADE, SHADE))
    angle = 0.186
    house = align(at, 14.33, 36.88, crown + 0.183, angle)
    plinth(stone, house, h + angle, 11.945, 7.781, 0.294)
    gable(art, stone, house, h + angle, 10.73, 6.52, True)
    gable(art, stone, align(at, -1.24, 38, crown, 0.193), h + 0.193, 7.9, 5.45)
    # Low grazing shelf tied to the same station as the llama in the ride.
    shelf, yaw = site(k, 8408, 6.14)
    stone.box(shelf(0, 0, -2.79), (5.3, 3.89, 2.84), yaw, STONE)
    art.box(shelf(0, 0, 0.05), (5.31, 3.91, 0.114), yaw, LAWN)
    art.box(shelf(0, -0.421, 0.166), (1.52, 0.59, 0.015), yaw, DARK)
    for j in range(17):
        tuft(art, shelf(-2.42 + 0.286 * j, -1.51 + 0.136 * math.sin(j), 0.166), 0.22 + 0.119 * math.cos(j))


def forecourt(k, art, stone):
    origin, heading = site(k, 10370)
    turn = math.pi / 3
    at = align(origin, 0, 0, 0, turn)
    h = heading + turn
    # Widen the saddle gradually. Keep both flanking precincts out of the
    # road below, which turns left around the right side of this overlook.
    for n, (u, wide) in enumerate(
        ((8, 6.66), (10.45, 10.86), (12.9, 14.9), (15.35, 18.49), (17.8, 21.8), (20.25, 25.9))
    ):
        z = -2.13 + 0.6 * n
        stone.box(at(u, 0, z - 41), (2.46, wide, 41), h, STONE)
        art.box(at(u, 0, z), (2.46, wide, 0.132), h, LAWN)
        for j in range(3):
            stone.box(at(u - 0.821 + j * 0.81, 0, z + 0.2 * j - 0.145), (0.846, 1.82, 0.31), h, CAP)
    plaza = 1.608
    stone.box(at(38.92, 0, plaza - 58), (34.89, 27.85, 57.864), h, STONE)
    art.box(at(38.92, 0, plaza - 0.15), (34.925, 27.866, 0.15), h, LAWN)
    # Lower fields wrap around the outer houses on the valley side.
    for n in range(6):
        across = 15.8 + 3.16 * n
        height = 0.51 - 1.14 * n
        u = 32 + n * 0.95
        stone.box(at(u, across, height - 78), (24, 3.16, 78), h, SHADE)
        art.box(at(u, across, height), (24.08, 3.19, 0.09), h, DARK if n % 2 else LAWN)
        stone.box(at(u - 12, across, height - 0.01), (0.26, 3.35, 0.18), h, STONE)
    for sign in (-1, 1):
        stone.box(at(39.18, sign * 5.68, plaza), (30.74, 0.492, 0.518), h, STONE)
        stone.box(at(41.28, sign * 12, plaza - 58), (32.82, 8.616, 59.06), h, STONE)
        art.box(at(41.28, sign * 12, plaza + 1.06), (32.85, 8.59, 0.103), h, DARK)
        for n in range(3):
            u = 29.85 + 10.52 * n + (1.42 if sign > 0 else 0)
            v = sign * (10.81 + 0.39 * n)
            angle = 0.109 * sign if n % 2 else -0.073 * sign
            base = align(at, u, v, plaza + 1.174, angle)
            gable(art, stone, base, h + angle, 7.93, 5.83)
            if n:
                for j in range(6):
                    stone.box(
                        at(u - 4.693, sign * (6.23 + 0.37 * j), plaza + 0.161 * j), (1.147, 0.4, 0.238), h, CAP
                    )
        # A second row climbs in steps along the court.
        for n in range(3):
            u = 36.2 + n * 7.85
            v = sign * 18
            z = plaza + 1.98 + n * 2.06 + (1.155 if sign > 0 else 0)
            base = align(at, u, v, z, 0)
            plinth(stone, base, h, 7.98, 6.179, 61)
            gable(art, stone, base, h, 6.56, 4.81)
    stone.box(at(61.66, 0, plaza - 67), (10.93, 30.8, 69), h, STONE)
    art.box(at(61.66, 0, plaza + 2), (10.89, 30.845, 0.175), h, LAWN)
    for v in (-10, 0, 10):
        gable(art, stone, align(at, 61, v, plaza + 2.178, 0), h, 7.78, 6.18)
    for i in range(24):
        tuft(art, at(22.1 + i * 1.27, 5.01 * 0.894 * (-1) ** i, plaza + 0.027), 0.292 + math.sin(i) * 0.12)
    # Leave a shaded gap in the roadside wall for the viscacha.
    shelf, yaw = site(k, 10376, 4.94)
    stone.box(shelf(0, 0, -1.2), (5.55, 1.88, 2.112), yaw, STONE)
    for sign in (-1, 1):
        stone.box(shelf(1.354 * sign, 0, 0.912), (1.014, 1.86, 0.519), yaw, CAP)
        stone.box(shelf(2.192 * sign, 0.09, 0.912), (0.824, 1.64, 0.536), yaw, SHADE)
    art.box(shelf(0, 0.636, 0.915), (1.655, 0.392, 0.819), yaw, lin(0x322F1E))
    for x in (-2.27, 2.17, -2.38):
        tuft(art, shelf(x, -0.41, 1.452), 0.376)


def overlooks(k, art, stone):
    ledges(k, art, stone)
    forecourt(k, art, stone)
