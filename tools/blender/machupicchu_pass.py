"""Puente Ruinas, the Urubamba railway, trailhead and cloud forest."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, site
from worldkit import lin

STEEL = lin(0xB7D0CD)
IRON = lin(0x42525A)
YELLOW = lin(0xF5A513)
BARK = lin(0x5B3924)
GRANITE = lin(0xAAA896)
RAIL_TOP = -2.24


def town(k, art, stone):
    # Follow the rising grade under the shopfronts. The pavement returns at
    # each abutment so the buildings do not simply meet a grassy river bank.
    for d in (range(-60, 28, 4), range(132, 460, 4)):
        for a, b in pairwise(d):
            front, back = k.road.pos(a, -3.57, 0.157), k.road.pos(b, -3.57, 0.157)
            stone.face(
                (front, back, k.road.pos(b, -10.85, 0.157), k.road.pos(a, -10.85, 0.157)),
                (GRANITE, GRANITE, IRON, IRON),
            )
            stone.face(
                (front, back, k.road.pos(b, -3.57, -0.244), k.road.pos(a, -3.57, -0.244)),
                (GRANITE, GRANITE, IRON, IRON),
            )
    for i, d in enumerate(range(-51, 454, 14)):
        if 26 <= d <= 128:
            continue
        at, yaw = site(k, d, -10.5)
        style = i % 4
        levels = 2 + (i % 3)
        top = levels * 2.92
        shade = lin((0xD18356, 0xF5B069, 0xCFDDA1, 0xEBBC91)[style])
        stone.box(at(0, 0, -3.46), (9.8, 7.6, 4), yaw, GRANITE)
        art.box(at(0, 0, 0.54), (9.62, 7.28, top), yaw, shade)
        art.roof(at(0, 0, top + 0.54), 10.29, 7.65, 1.66, yaw, lin(0x99432E))
        for n in range(levels):
            base = n * 2.92 + 0.48
            for v in (-2.2, 0, 2.2):
                art.box(at(-4.829, v, base + 0.56), (0.122, 1.46, 1.73), yaw, lin(0x193B40))
                art.box(at(-4.913, v, base + 0.56), (0.117, 0.12, 1.73), yaw, lin(0xE9ECE0))
            for u in (-3.24, 0, 3.24):
                art.box(at(u, 3.67, base + 0.41), (2.37, 0.13, 1.93), yaw, lin(0x183844))
                art.box(at(u, 3.76, base + 0.41), (0.083, 0.07, 1.93), yaw, lin(0xFFFFD3))
                art.box(at(u, 3.74, base + 1.83), (2.36, 0.12, 0.091), yaw, lin(0xFFFAEA))
            art.box(at(0, 4, base), (9.73, 0.84, 0.18), yaw, lin(0x78472F))
            if n:
                art.box(at(0, 4.39, base + 0.94), (9.78, 0.088, 0.117), yaw, lin(0x4E382B))
                for col in range(-6, 7):
                    art.box(at(col * 0.78, 4.38, base + 0.09), (0.077, 0.064, 0.9), yaw, BARK)
        for j in range(2):
            stone.box(at(0, 4.82 - 0.38 * j, 0.04), (1.8, 0.49, 0.28 + 0.18 * j), yaw, GRANITE)
        art.box(at(0, 3.85, 0.54), (1.43, 0.122, 2.196), yaw, lin(0x193543))
        if d < 220:
            clay = lin(0xBF604B)
            for side in (-1, 1):
                art.tube(at(3.4 * side, 4.74, 0.08), 0.196, 0.312, 0.57, clay, clay, 9, BARK)
                rosette(art, at, (side * 3.4, 4.74, 0.61), 0.794, True)
        cloth = lin((0x207169, 0xB84030, 0x24627B, 0xD89C21)[style])
        for band in range(-5, 6):
            art.box(at(band * 0.85, 4.28, 2.95), (0.85, 1.21, 0.213), yaw, cloth if band % 2 else lin(0xFFF0CA))
        art.box(at(0, 0, top + 1.87), (8.69, 1.26, 0.48), yaw, lin(0x6F3823))


def road_bridge(k, art, stone):
    point = k.road.pos
    plate = lin(0x86A4AB)
    for d in range(40, 128, 4):
        # Stagger the paired diagonals, as on the narrow modular truss.
        for side in (-1, 1):
            lane = side * 3.84

            def rail(u, z, offset=lane, start=d):
                return point(start + u, offset, z)

            beam(art, rail(0, -0.47), rail(4, -0.47), 0.39, 0.85, IRON)
            beam(art, rail(0, -0.2), rail(0, 2.91), 0.207, 0.23, STEEL)
            for height in (0.28, 1.47, 2.82):
                beam(art, rail(0, height), rail(4, height), 0.218, 0.164, STEEL)
            for u in (0, 2):
                beam(art, rail(u, 0.26), rail(u + 2, 2.86), 0.147, 0.15, STEEL)
                beam(art, rail(u, 2.86, lane + 0.09), rail(u + 2, 0.26, lane + 0.09), 0.144, 0.143, STEEL)
                x = d + u + 1
                yaw = k.s[k.road.index(x)]["h"]
                art.box(point(x, lane - side * 0.133, 1.25), (0.418, 0.076, 0.478), yaw, plate)
                for z in (1.37, 1.61):
                    art.box(point(x, lane - side * 0.185, z), (0.066, 0.054, 0.067), yaw, IRON)
            for height in (0.51, 0.99):
                beam(
                    art,
                    rail(0, height, lane - side * 0.204),
                    rail(4, height, lane - side * 0.204),
                    0.123,
                    0.071,
                    IRON,
                )
        beam(art, point(d, -3.96, -0.55), point(d, 6.98, -0.55), 0.368, 0.457, IRON)
        beam(art, point(d, 0, -0.21), point(d + 4, 0, -0.21), 7.46, 0.376, IRON)
        beam(art, point(d, 6.12, 0.075), point(d + 4, 6.12, 0.075), 1.69, 0.184, BARK)
        for lane in (5.34, 6.89):
            beam(art, point(d, lane, 0.124), point(d, lane, 1.35), 0.091, 0.086, IRON)
            for z in (0.76, 1.35):
                beam(art, point(d, lane, z), point(d + 4, lane, z), 0.089, 0.085, plate)

            # Sagging suspension cables hang from the taller end portals.
            def height(x):
                return 1.62 + 4.37 * ((x - 84) / 44) ** 2

            beam(art, point(d, lane, height(d)), point(d + 4, lane, height(d + 4)), 0.097, 0.084, IRON)
            beam(art, point(d, lane, 1.32), point(d, lane, height(d)), 0.041, 0.058, IRON)
    for d in (40, 128):
        at, yaw = site(k, d)
        stone.box(at(0, 1, -17), (3, 13, 16.77), yaw, GRANITE)
        for lane in (5.13, 7.1):
            art.box(at(0, lane, -0.21), (0.341, 0.33, 6.53), yaw, plate)
        art.box(at(0, 6.12, 6.24), (0.49, 2.46, 0.41), yaw, STEEL)


def portal(art, stone, point):
    """Arched portal shared by the two ends of the railway bridge."""
    shade = lin(0x303835)
    granite = lin(0x817C6F)
    dark = lin(0x0F191B)
    for s in (-1, 1):
        # The cheek returns at a slight angle into the rock shoulder.
        bottom = point(42.416, s * 2.57, -8)
        high = point(42.416, s * 2.57, 6.01)
        end = point(43.316, s * 5.57, -8)
        cap = point(43.316, s * 5.57, 6.33)
        stone.face((bottom, high, cap, end), (shade, granite, granite, shade))
        for r in range(4):
            beam(
                stone,
                point(42.33, s * 2.57, r * 0.77),
                point(42.33, s * 2.57, (r + 1) * 0.77),
                0.53,
                0.53,
                granite,
            )

    def curve(i, radius):
        t = i * math.pi / 16
        return point(42.25, math.cos(t) * radius, 3.08 + math.sin(t) * radius)

    # The crown and cheeks mask the two ends of a passing train.
    for i in range(16):
        stone.face(
            (curve(i, 2.3), curve(i, 2.87), curve(i + 1, 2.87), curve(i + 1, 2.3)),
            (granite, lin(0xD8CAA0), lin(0xD8CAA0), granite),
        )
        art.face((curve(i, 2.3), curve(i + 1, 2.3), point(42.25, 0, 3.08)), (dark,) * 3)
    art.face(
        (point(42.25, -2.3, -0.346), point(42.25, 2.3, -0.346), point(42.25, 2.3, 3.08), point(42.25, -2.3, 3.08)),
        (dark,) * 4,
    )


def rail_cut(art, far, plants, point, water):
    # The outer railway portal sits high above the river. Sink the foot of
    # the spur into the water even when the road has climbed past the bank.
    shade = lin(0x294024)
    green = lin(0x3C622C)
    ochre = lin(0x54533B)
    previous = None
    for i in range(-26, 27):
        v = 2.8 * i
        front = 42.6 + 3.7 * math.sin(i * 1.15) + 1.81 * math.cos(i * 0.33)
        if abs(i) < 3:
            front = 43.24
        lip = 9.6 + 4.6 * math.cos(0.425 * i) + 1.797 * math.sin(i * 2.22)
        high = lip - (max(0, abs(i) - 14) / 12) ** 1.3 * 79
        top = point(front, v, high)
        lower = min(water + 28 + 4 * math.sin(i * 0.55), high - 8)
        upper = min(-2.34, high - 4)
        row = [
            (point(front - 12, v, water - 7), shade),
            (point(front - 7, v, min(water + 13 + 3 * math.cos(i * 1.58), high - 11)), green),
            (point(front - 4, v, lower), ochre),
            (point(front, v, upper), ochre),
            (top, green),
            (point(front + 11.78, v, high + 7.46), ochre),
            (point(front + 25, v, high + 15 * math.sin(i * 0.24) + 14), green),
            (point(front + 46, v, water - 7), shade),
        ]
        if previous:
            for (a, c), (b, d), (e, f), (g, h) in zip(previous, previous[1:], row[1:], row):
                far.face((a, b, e, g), (c, d, f, h))
        previous = row
        if abs(i) < 17:
            if abs(i) > 2:
                # Clinging foliage on lower, offset shelves of the rail cut.
                for j in range(4):
                    y = v
                    f = (j + 0.46 + 0.34 * math.sin(2.78 * i + j)) * 0.25
                    z = upper + (lower - upper) * f
                    reach = front - 4 * f
                    rosette(art, point, (reach, y, z), 2.18 + 1.143 * math.sin(3.15 * i + j))
                    beam(
                        art,
                        point(reach + 0.23, y, z + 0.98),
                        point(reach - 1.07, y, z - 4.17),
                        0.079,
                        0.073,
                        green,
                    )
                    for t in range(7):
                        z0 = z - 0.419 * t
                        u0 = reach - 0.024 - 0.106 * t
                        side = 0.34 * (-1) ** t
                        art.face(
                            (
                                point(u0, y, z0),
                                point(u0 - 0.39, y + side, z0 - 0.17),
                                point(u0 - 0.17, y, z0 - 0.719),
                            ),
                            (shade, green, lin(0x75A248)),
                        )
            for j in range(4):
                spread = 2.34 + 1.24 * math.sin(3 * i + j * 0.65)
                rosette(art, point, (front + j * 0.27, v + j * 0.106, high - 0.38), spread)
            boulder(art, *point(front - 10.29, v, water), 3.1 + 1.71 * math.sin(i))
            if i % 3:
                span = 9.7 + 2.87 * math.cos(i * 3)
                tip = high + span * 0.72
                trunk = point(front + 0.31, v, high)
                beam(art, trunk, point(front, v, tip - 0.41), 0.276, 0.326, BARK)
                foliage(plants, point, front, v, tip, span)


def foliage(plants, at, x, y, top, span):
    for sx, sy in ((0.49, 0), (0.17, 0.455), (-0.12, 0.495)):
        dx, dy = sx * span, sy * span
        crown = (
            at(x - dx, y - dy, top - span * 0.42),
            at(x + dx, y + dy, top - span * 0.42),
            at(x + dx, y + dy, top + span * 0.32),
            at(x - dx, y - dy, top + span * 0.32),
        )
        picture(plants, crown, ((0.004, 0.678), (0.496, 0.678), (0.496, 0.994), (0.004, 0.994)))


def railway(k, art, stone, water_level, plants, far):
    # The blue passenger train in urubamba-landmarks.ts travels along +u.
    # Its wheel contact is the top of the polished rails.
    at, base = site(k, 1740)
    yaw = base + math.radians(120)
    water = water_level(1740) - at(0, 0, RAIL_TOP)[2]

    def point(u, v, z=0):
        return at(38.5 - 0.5 * u - 0.8660254 * v, 46 + 0.8660254 * u - 0.5 * v, RAIL_TOP + z)

    portal(art, stone, point)
    portal(art, stone, lambda u, v, z: point(-u, -v, z))
    rail_cut(art, far, plants, point, water)
    # The entrance is roofed over by the retaining wall at the bend.
    stone.box(point(-44.289, 0, -3.62), (3.67, 9.78, 9.879), yaw, GRANITE)
    stone.box(point(-44.289, 0, 6.259), (3.97, 10.321, 0.337), yaw, lin(0xD7C99F))
    # A spur wraps over the short portal on the inside of the bend.
    previous = None
    moss = lin(0x477236)
    rock = lin(0x756B63)
    for i in range(11):
        v = 4 - 2.42 * i
        high = 6.11 + 0.451 * math.cos(i * 1.73) - max(0, i - 6) * 2.17
        lip = -42.94 + max(0, i - 3) * 0.65
        row = [
            point(lip + 2, v, water - 2),
            point(lip, v, high),
            point(-45.97, v, high + 0.74),
            point(-46.53, v, water - 2),
        ]
        if previous:
            for (a, b), (c, d) in zip(pairwise(previous), pairwise(row)):
                far.face((a, b, d, c), (rock, moss, moss, rock))
        if 1 < i < 9:
            foliage(plants, point, -43.24, v, high + 0.91, 3.81)
        previous = row
    for v in range(-4, 5):
        rosette(art, point, (-44.036, v, 6.54), 1.81 + 0.52 * math.cos(3 * v))
    for u in (-42, -14, 14, 42):
        boulder(art, *point(u, 0, water), 6.05)
    ochre = lin(0xA55828)
    truss = lin(0x783923)
    for u in (-42, -14, 14, 42):
        stone.box(point(u, 0, water - 4), (4.7, 6.7, -water + 0.37), yaw, GRANITE)
        stone.box(point(u, 0, -4.14), (5.3, 7.03, 0.678), yaw, lin(0xD7C99F))
        for s in (-1, 1):
            art.box(point(u, s * 2.37, -3.58), (1.33, 0.53, 3.33), yaw, IRON)
    for v in (-2.32, 2.32):
        for z in (-0.48, -3.49, 1.14):
            art.box(point(0, v, z), (84, 0.274, 0.227), yaw, truss)
        for u in range(-42, 42, 6):
            for z in (-3.48, 1.16):
                beam(art, point(u, v, -0.49), point(u + 3, v, z), 0.169, 0.177, ochre)
                beam(art, point(u + 3, v, z), point(u + 6, v, -0.49), 0.169, 0.177, ochre)
            art.box(point(u, v, -3.5), (0.234, 0.254, 4.732), yaw, truss)
    for u in range(-42, 43):
        art.box(point(u, 0, -0.43), (0.31, 4.78, 0.25), yaw, BARK)
    for v in (-0.91, -0.73, 0.73, 0.91):
        art.box(point(0, v, -0.19), (84, 0.109, 0.19), yaw, STEEL)
    art.box(point(0, 1.887, -0.245), (84, 0.672, 0.104), yaw, lin(0xB87951))
    for u in (-45, 45):
        stone.box(point(u, 0, water - 4), (6, 6.1, -water + 3.6), yaw, GRANITE)
        art.box(point(u, 0, -0.52), (6.51, 4.9, 0.47), yaw, lin(0x574B3F))


def boulder(art, x, y, z, r):
    ring = []
    for n in range(7):
        a = n * math.tau / 7
        ring.append((math.cos(a) * r, math.sin(a) * r * 0.716))
    shadow, mid, light = lin(0x404947), lin(0x868377), lin(0xC9BC9C)

    def foot(i):
        u, v = ring[i]
        return x + u, y + v, z - 0.46 * r

    def lip(i):
        u, v = ring[i]
        return x + 0.89 * u, y + 0.934 * v, z + r * (0.283 + 0.149 * math.sin(i * 3 + x))

    for n in range(7):
        j = (n + 1) % 7
        art.face((foot(n), foot(j), lip(j), lip(n)), (shadow, shadow, mid, mid))
        art.face((lip(n), lip(j), (x - 0.21 * r, y + 0.08 * r, z + 0.56 * r)), (mid, mid, light))
    for s in (-1, 1):
        head = (x - r * 1.24, y, z + 0.06)
        tail = (x + r * 2.08, y + s * r * 0.533, z + 0.041)
        near = (x - 0.378 * r, y + s * r * 0.70, z + 0.046)
        far = (x - 0.312 * r, y + s * r * 0.95, z + 0.053)
        edge = lin(0xFFF7DC)
        art.face((head, near, far), (light, edge, light))
        art.face((near, tail, far), (edge, mid, light))


def crossing(k, art, stone, water_level, plants, far):
    town(k, art, stone)
    road_bridge(k, art, stone)
    railway(k, art, stone, water_level, plants, far)
    for d in range(-40, 2810, 9):
        x, y, _ = k.road.pos(d)
        z = water_level(d)
        for _ in range(3 if 1590 < d < 1860 else 1):
            boulder(art, x + k.rng.uniform(-4, 4), y + k.rng.uniform(19, 72), z, k.rng.uniform(1.2, 3.33))


def ascent(k, art, stone):
    # Follow the outer radius, including the fall of the road through the bend.
    black = lin(0x242322)
    for n, d in enumerate(range(3844, 3964, 2)):
        point = k.road.pos
        shade = black if n % 2 else YELLOW
        if n % 2 == 0:
            beam(art, point(d, 3.97, -0.8), point(d, 3.97, 0.78), 0.142, 0.128, black)
        for z in (0.432, 0.683):
            beam(art, point(d, 3.9, z), point(d + 2, 3.9, z), 0.135, 0.248, shade)
    at, yaw = site(k, 3892, -5.34)
    stone.box(at(0, 0, -1.73), (7.24, 3.5, 1.79), yaw, GRANITE)
    # Climbing trail with staggered rock risers and timber rails.
    for n in range(22):
        y = -1.85 - 0.426 * n
        h = 0.243 * n + 0.062
        x = 0.093 * n
        stone.box(at(x, y, h - 2.8), (2.185, 0.468, 2.84), yaw, lin(0xC5B9A4 if n % 3 else 0xD2C6A9))
        if n % 3 == 0:
            for side in (-1, 1):
                art.box(at(x + side * 1.038, y, h - 0.214), (0.121, 0.122, 1.32), yaw, BARK)
                if n < 21:
                    beam(
                        art,
                        at(x + side * 1.038, y, h + 1.09),
                        at(x + 0.279 + side * 1.038, y - 1.278, h + 1.819),
                        0.112,
                        0.131,
                        BARK,
                    )
    for n in range(18):
        v = -2 - n * 0.74
        for s in (-1, 1):
            if n % 4:
                rosette(art, at, (s * 2.18 - 0.174 * v, v, max(0, -v * 0.59 - 1.48)), 1.81, n % 3 == 1)
    trail, yaw = site(k, 3897, -5.43)
    # A hand-painted switchback diagram and double trail chevron. Its roof
    # turns in toward the road to face approaching riders.
    green = lin(0x0D4E47)
    for s in (-1, 1):
        art.box(trail(0, s * 0.893, -0.51), (0.15, 0.143, 3.04), yaw, BARK)
    art.box(trail(0, 0, 1.024), (0.183, 1.918, 1.51), yaw, green)
    art.roof(trail(0, 0, 2.52), 0.32, 1.51, 0.23, yaw + math.pi / 2, lin(0x924721))
    art.box(trail(-0.097, 0, 1.149), (0.031, 1.626, 1.00), yaw, lin(0xCFD99B))
    turns = ((-0.54, 1.247), (0.29, 1.307), (-0.32, 1.533), (0.49, 1.65), (-0.21, 1.79), (0.24, 2.046))
    for (x, a), (y, b) in pairwise(turns):
        beam(art, trail(-0.128, x, a), trail(-0.128, y, b), 0.034, 0.046, green)
    for j in range(2):
        for s in (-1, 1):
            start = -0.315 + 0.351 * j
            beam(
                art,
                trail(-0.136, start, 2.32 + s * 0.126),
                trail(-0.137, start + 0.175, 2.32),
                0.04,
                0.068,
                YELLOW,
            )


def rosette(art, at, c, r, red=False):
    """Stiff basal leaves with a narrower tip bending back toward the trunk."""
    for i in range(10):
        angle = 2.4 * i
        x, y = math.cos(angle), math.sin(angle)
        length = r * (0.62 + 0.27 * math.cos(angle * 4))
        spread = length * 0.214

        def p(f, side, h, a=x, b=y, l=length, w=spread):
            return at(c[0] + a * l * f - side * w * b, c[1] + b * l * f + side * w * a, c[2] + h * r)

        dark = lin(0x304D19)
        sun = lin(0x81B334 if i % 2 else 0x579327)
        tint = lin(0xF24117) if red and i < 6 else lin(0xBAC24D)
        knee = 0.34 + 0.29 * math.sin(i * 1.36)
        art.face((p(0, 0, 0), p(0.49, -1, knee), p(1, 0, knee + 0.04), p(0.49, 1, knee)), (dark, sun, tint, sun))


def orchids(art, at):
    """Fuchsia-like pendants over the hummingbird's bill."""
    base = lin(0x436733)
    beam(art, at(0, 6.36, -1), at(0, 6.17, 3.18), 0.143, 0.151, BARK)
    for j in range(6):
        x = -0.665 + 0.307 * j
        y = 5.023 + abs(x) * 0.71
        tip = 2.456 + 0.29 * abs(x)
        flower = lin(0xF1244F if j % 2 else 0xFF552E)
        beam(art, at(0, 6.17, 3.14), at(x, y, 2.98 + 0.144 * math.cos(j)), 0.042, 0.033, base)
        beam(art, at(x, y, 2.98 + 0.144 * math.cos(j)), at(x, y, tip), 0.017, 0.023, base)
        art.tube(at(x, y, tip - 0.113), 0.107, 0.063, 0.144, lin(0x790235), flower, 7, flower)
        for s in (-1, 1):
            beam(art, at(x, y, tip), at(x + s * 0.142, y - 0.063, tip - 0.108), 0.115, 0.082, flower)
        art.tube(at(x, y, tip - 0.241), 0.019, 0.027, 0.185, YELLOW, YELLOW, 5, YELLOW)
        rosette(art, at, (x * 0.83, y + 0.17, 2.99), 0.35)


def frond(art, at, base, yaw, span):
    """Ferns branch into leaflets in opposite pairs along a drooping stem."""
    x, y = math.cos(yaw), math.sin(yaw)

    def p(t, f):
        return at(
            base[0] + (x * t - y * f) * span,
            base[1] + (y * t + x * f) * span,
            base[2] + span * (0.34 * math.sin(math.pi * t) - 0.125 * t - 0.47 * abs(f)),
        )

    dark, green = lin(0x215A35), lin(0x5BAE34)
    for n in range(9):
        a, b = n / 9, (n + 1) / 9
        beam(art, p(a, 0), p(b, 0), 0.041, 0.038, dark)
        for s in (-1, 1):
            f = 0.126 * s * math.sin(math.pi * (a + 0.061))
            art.face(
                (p(a, 0), p(b + 0.057, f), p(b + 0.127, f * 0.93), p(b - 0.014, 0)),
                (dark, green, lin(0x7BA949), dark),
            )


def understory(k, art, plants):
    rng = k.rng
    for side in (-1, 1):
        for d in range(6076, 6376, 8):
            if d == 6220 and side > 0:
                continue
            at, _ = site(k, d, side * rng.uniform(6.3, 7.39))
            trunk = lin(rng.choice((0x563623, 0x362D26, 0x605535)))
            z = rng.uniform(6.8, 10.62)
            beam(art, at(0.28, 0, -4), at(0, 0.03, z), 0.439, 0.437, trunk)
            for s in (-1, 1):
                beam(art, at(0.02, 0, z * 0.53), at(1.97 * s, -1.262 * side, z + 0.287), 0.266, 0.237, trunk)
                beam(art, at(0.018, 0, z * 0.783), at(0.17 * s, 1.98 * s, z + 1.684), 0.185, 0.17, trunk)
            for h in (1.8, 3.9, 5.7):
                rosette(art, at, (0, -0.215 * side, h), rng.uniform(0.71, 1.31), h < 3)
            # Leaves sprout from the upper fork. The atlas remains visible
            # against the opposite slope without adding another material.
            foliage(plants, at, 0, 0, z + 1.73, 8.17)
            if abs(d - 6220) < 64:
                for n in range(7):
                    frond(art, at, (0, 0, z - 0.271), n * math.tau / 7, 2.96)
                rosette(art, at, (1.3, -0.531 * side, -0.16), 1.374, True)
        for d in range(6174, 6294, 4):
            at, _ = site(k, d, 5.41 * side)
            rosette(art, at, (0, 0, -0.15), 1.216, d % 8 == 2)
    orchids(art, site(k, 6224)[0])
