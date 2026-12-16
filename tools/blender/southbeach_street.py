"""Ocean Drive’s hotel side. Distances run north and positive offsets point west."""

import math
import random
from itertools import pairwise

from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

CREAM, SURF, ROSE, STEEL, INK, SAND, SUN = map(
    lin, (0xFFF4DC, 0x75CAC6, 0xFA8993, 0xBDC4C6, 0x25374B, 0xEFC591, 0xFFCB57)
)
NAVY, GREEN, RUST, FUCHSIA, GLASS = map(lin, (0x244E82, 0x578665, 0xA54B53, 0xEC508E, 0x406281))

# The dimensions of one cell in the working sketch of the 2 x 2 hotel sheet.
W, H = 170, 168


def elevation(front, corners, cell, crop=(1, 1, W - 1, H - 1)):
    """Map a piece of the local elevation to a wall, clockwise from its lower left."""
    x0, y0, x1, y1 = crop

    def uv(x, y):
        return ((cell % 2 + x / W) * 0.5, 1 - (cell // 2 + y / H) * 0.5)

    picture(front, corners, (uv(x0, y1), uv(x1, y1), uv(x1, y0), uv(x0, y0)))


class Block:
    """Local building axes, with y=0 at the east wall."""

    def __init__(self, k, art, d, offset):
        self.art = art
        self.at, self.h = site(k, d, offset)

    def box(self, x, y, z, w, depth, rise, tint):
        self.art.box(self.at(x, y, z), (w, depth, rise), self.h, tint)

    def drum(self, x, y, z, radius, rise, tint, sides=12):
        self.art.tube(self.at(x, y, z), radius, radius, rise, tint, tint, sides, cap=tint)

    def bar(self, from_, to, width, tint):
        beam(self.art, self.at(*from_), self.at(*to), width, tint)

    def wall(self, a, b, z, top):
        return [self.at(*a, z), self.at(*b, z), self.at(*b, top), self.at(*a, top)]

    def fill(self, points, tint):
        self.art.face(points, (tint,) * len(points))


def blade(b, front, hotel):
    """Two separate faces meet along the edge nearest the kerb, legible on approach."""
    colony = hotel == 0
    low, top, half, reach = (4.24, 14.4, 1.25, 2.52) if colony else (5.18, 18.25, 1.13, 2.34)
    trim, side = (NAVY, SURF) if colony else (SUN, NAVY)
    crop = (78, 2, 94, 101) if colony else (79, 2, 92, 103)
    tip = (0, -reach)
    for s in (-1, 1):
        edge = (s * half, -0.9)
        a, c = (edge, tip) if s < 0 else (tip, edge)
        elevation(front, b.wall(a, c, low, top), hotel, crop)
        b.box(s * half, -0.55, low, 0.18, 1.03, top - low, trim)
        # Recessed vertical shoulders distinguish the taller stepped Breakwater.
        for i in range(2):
            high = top - (1.55 + i * 1.15) * (1 if colony else 1.85)
            b.box(
                s * (half + 0.29 + 0.39 * i), -0.36, 3.25, 0.45, 0.91 - 0.28 * i, high - 3.25, CREAM if i else side
            )
        for start, count in ((7.1, 5), (10.94, 8)):
            for i in range(count):
                b.box(s * 3.12, -0.10, start + i * 0.124, 1.83, 0.13, 0.057, trim)
    b.fill([b.at(x, y, top) for x, y in ((-half, -0.9), tip, (half, -0.9))], CREAM)
    if colony:
        b.drum(0, -0.55, 3.07, 2.34, 1.21, CREAM, 20)
        # Bend the horizontal HOTEL line around the projecting blue drum.
        for j in range(10):

            def edge(i):
                a = (i - 5) * 0.165 - 0.73
                return (2.405 * math.sin(a), -0.55 - 2.405 * math.cos(a))

            elevation(
                front, b.wall(edge(j), edge(j + 1), 3.12, 4.23), 0, (53 + 6.2 * j, 104, 53 + 6.2 * (j + 1), 119)
            )
        # Sawtooth painted band just under the parapet.
        for s in (-1, 1):
            for j in range(14):
                x = s * (4 + j * 0.48)
                b.bar(
                    (x, -0.118, 11.77 + 0.14 * (j % 2)),
                    (x + s * 0.48, -0.118, 11.77 + 0.14 * (1 - j % 2)),
                    0.066,
                    NAVY,
                )
    else:
        for x in (-5.9, 5.9):
            for z in (7.82, 11.1):
                b.box(x, -0.53, z, 7.85, 1.17, 0.34, SUN)
            b.box(x, -0.31, 12.12, 8.3, 0.09, 0.11, STEEL)
            for post in (-3, -1, 1, 3):
                b.box(x + post, -0.31, 11.53, 0.08, 0.09, 0.68, STEEL)


def carlyle(b, front):
    for x in (-4.55, 0, 4.55):
        b.box(x, -0.21, 3.01, 1.22, 0.52, 10.58, SAND)
        for flute in range(-2, 3):
            b.drum(x + flute * 0.19, -0.465, 3.2, 0.123, 10.46, CREAM, 6)
        b.drum(x, -0.41, 12.41, 1.09, 0.21, CREAM)
        b.drum(x, -0.41, 12.38, 1.105, 0.065, SURF)
    for x in (-2.28, 2.28):
        # Cut-out grille above the two middle windows.
        b.box(x, -0.111, 10.79, 1.94, 0.09, 1.76, SURF)
        for i in (-1, 1):
            for j in (-1, 1):
                b.bar((x + 0.8 * i, -0.21, 11.63), (x, -0.21, 11.63 + 0.72 * j), 0.09, CREAM)
    b.box(0, -1.04, 3.4, 8.49, 0.46, 1.52, ROSE)
    elevation(front, b.wall((-4.11, -1.287), (4.11, -1.287), 3.47, 4.85), 1, (51, 93, 123, 117))
    for x in (-6.72, 6.72):
        b.box(x, -1.21, 3.22, 7.43, 2.42, 0.23, SUN)
        b.box(x, -2.43, 2.9, 7.44, 0.13, 0.37, SAND)


def hotel_block(b, front, width, height, cell, tint, trim, detail):
    """Split the fronts into independent shop, sash and roof zones. No repeated names."""
    half = width / 2
    b.box(0, 6, -0.62, width, 12, height + 0.62, tint)
    # Each crop stops before the lettering in its cell.
    side = ((1, 8, 58, 98), (7, 6, 55, 95), (2, 5, 70, 106), (1, 4, 84, 110))[cell]
    for s in (-1, 1):
        x = s * (half + 0.035)
        elevation(front, b.wall((x, 0), (x, 11.88), 3.35, height - 0.3), cell, side)
    shop = ((3, 122, 62, 164), (5, 125, 75, 165), (4, 126, 63, 165), (3, 128, 84, 165))[cell]
    for x in (-half - 0.04, half + 0.04):
        for j in (0, 1):
            elevation(front, b.wall((x, j * 5.94), (x, j * 5.94 + 5.94), 0, 3.16), cell, shop)
        b.box(x, 5.94, 3.19, 0.57, 11.96, 0.19, trim)
    for j in range(3):
        x = -half + j * width / 3
        zone = ((x, -0.041), (x + width / 3, -0.041))
        elevation(front, b.wall(*zone, 0, 3.16), cell, shop)
        elevation(front, b.wall(*zone, 3.46, height - 0.22), cell, side)
    b.box(0, -0.72, 3.03, width + 0.15, 1.68, 0.33, trim)
    for z in (3.43, (3.5 + height) * 0.5, height - 0.21):
        b.box(0, -0.23, z, width + 0.19, 0.58, 0.16, CREAM)
    if detail == 0:
        b.box(0, 2.6, height, 8.1, 5.3, 1.06, trim)
        b.box(0, 2.6, height + 0.98, 5.41, 5.4, 0.89, tint)
        b.box(0, -0.43, 3.35, 0.62, 0.35, height - 0.55, trim)
    elif detail == 1:
        for x in (-half + 0.26, half - 0.26):
            b.box(x, -0.275, 0, 0.53, 0.71, height + 0.18, trim)
        b.box(0, -0.026, height - 0.47, width, 0.11, 0.13, trim)
    elif detail == 2:
        # Open roof pavilion and flag staff.
        for x in (-2.3, 2.3):
            b.box(x, 0.43, height, 0.23, 0.26, 1.72, CREAM)
        b.box(0, 1.89, height + 1.6, 5.6, 4.1, 0.21, trim)
        b.box(0, -0.18, height - 0.2, 0.15, 0.16, 3.24, CREAM)
    else:
        for z in (3.46, height - 0.19):
            b.box(0, -0.44, z, width, 0.42, 0.19, trim)


def hotel(b, front, cell, width):
    top = (12.49, 13.03, 11.62)[cell]
    tint = (SURF, CREAM, SAND)[cell]
    half = width / 2
    b.box(0, 6, -0.5, width, 12, top + 0.48, tint)
    side = ((2, 4, 57, 164), (2, 3, 52, 166), (1, 5, 61, 166))[cell]
    for s in (-1, 1):
        x = s * (half + 0.04)
        elevation(front, b.wall((x, 0.07), (x, 11.93), 0.02, top), cell, side)
        # Preserve the local painted windows but remove the flat signs behind the projecting pair.
        a, c = (-half, -1.02) if s < 0 else (1.02, half)
        u0, u1 = (1, 72) if s < 0 else (99, 169)
        # The Carlyle marquee and Colony drum are drawn separately. Their painted
        # counterparts must not peek through the cafe canopies on approach.
        if cell < 2:
            u0, u1 = (2, 52) if s < 0 else (124, 167)
        elevation(front, b.wall((a, -0.045), (c, -0.045), 0.04, top), cell, (u0, 1, u1, 167))
        for z in (3.07, 7.38, 10.51):
            x = s * (half + 2.1) * 0.5
            b.box(x, -0.38, z, half - 2, 0.82, 0.18, CREAM)
            b.box(x, -0.81, z, half - 2, 0.11, 0.115, (NAVY, SURF, SUN)[cell])
            b.drum(s * (half - 0.34), -0.21, z, 0.64, 0.16, CREAM)
    b.box(0, -0.3, 2.99, 5.1, 2.74, 0.31, CREAM)
    elevation(front, b.wall((-1.09, -0.085), (1.09, -0.085), 0.07, 3.12), cell, (67, 123, 103, 166))
    if cell == 1:
        carlyle(b, front)
    else:
        blade(b, front, cell)


def terrace(k, art, d, tint):
    b = Block(k, art, d, 9.14)
    # Alternate strips of canvas meeting under a white button.
    b.drum(0, 0, 0.13, 0.055, 2.8, STEEL, 6)
    b.drum(0, 0, 0.86, 0.68, 0.089, CREAM)
    b.drum(0, 0, 2.8, 0.12, 0.17, CREAM, 8)

    def edge(i, r, z):
        return b.at(math.cos(i * math.pi / 6) * r, math.sin(i * math.pi / 6) * r, z)

    for i in range(12):
        tone = CREAM if i % 2 else tint
        pts = (edge(i, 1.64, 2.37), edge(i + 1, 1.64, 2.37), edge(i + 1, 0.09, 2.91), edge(i, 0.09, 2.91))
        b.fill(pts, tone)
        b.fill(pts[::-1], tone)
        b.fill((edge(i, 1.64, 2.2), edge(i + 1, 1.64, 2.2), pts[1], pts[0]), tone)
    for s in (-1, 1):
        b.box(0, s * 0.95, 0.52, 0.45, 0.49, 0.09, SAND)
        for x in (-0.19, 0.19):
            b.box(x, s * 1.14, 0.14, 0.05, 0.06, 0.95, STEEL)
            b.box(x, s * 0.76, 0.14, 0.05, 0.06, 0.43, STEEL)
        b.box(0, s * 1.14, 0.79, 0.45, 0.07, 0.26, tint)
    b.box(-0.3, 0, 0.948, 0.2, 0.11, 0.265, ROSE)
    # A small freestanding menu and planter at the edge.
    b.box(1.97, -1.17, 0.16, 0.063, 0.073, 1.04, INK)
    b.box(1.97, -1.17, 0.87, 0.084, 0.6, 0.57, CREAM)
    for z in (1.18, 1.08, 0.98):
        b.box(1.92, -1.17, z, 0.019, 0.4, 0.034, INK)
    b.box(-1.94, -1.1, 0.13, 0.76, 0.62, 0.53, RUST)
    b.drum(-1.94, -1.1, 0.59, 0.46, 0.49, GREEN, 8)


def wheel(b, x, y):
    """Dark tyre, cream sidewall and silver hub, seen from the road and between parked cars."""
    s = 1 if y > 0 else -1

    def rim(i, r, out):
        a = math.tau * i / 12
        return b.at(x + r * math.sin(a), y + s * out, 0.377 + r * math.cos(a))

    for i in range(12):
        j = i + s
        for r0, r1, o0, o1, tint in (
            (0.365, 0.365, -0.15, 0, INK),
            (0.365, 0.291, 0, 0.008, INK),
            (0.291, 0.18, 0.008, 0.018, CREAM),
        ):
            b.fill([rim(i, r0, o0), rim(j, r0, o0), rim(j, r1, o1), rim(i, r1, o1)], tint)
        b.fill([rim(i, 0.18, 0.018), rim(j, 0.18, 0.018), rim(i, 0, 0.07)], STEEL)


def coupe(k, art, d, tint, convertible):
    b = Block(k, art, d, 4.41)
    # A low footprint under the chassis, following the road rather than floating above a slope.
    for extent, tone, z in ((0.986, 0x64545B, 0.037), (0.812, 0x4A3F46, 0.039)):
        b.fill(
            [k.road.pos(d + u, 4.41 + v * extent, z) for u, v in ((-2.38, -1), (2.39, -1), (2.39, 1), (-2.38, 1))],
            lin(tone),
        )
    b.box(0, 0, 0.4, 4.55, 1.68, 0.48, tint)
    b.box(-1.46, 0, 0.82, 1.61, 1.57, 0.145, tint)
    b.box(1.63, 0, 0.84, 1.06, 1.57, 0.13, CREAM)
    for s in (-1, 1):
        b.box(s * 2.28, 0, 0.33, 0.19, 1.83, 0.16, STEEL)
        y = s * 0.819
        # The inside of the wheel is recessed into the body. The outside clears the trim.
        for x in (-1.42, 1.43):
            wheel(b, x, s * 0.922)
        b.box(-0.04, y, 0.762, 4.23, 0.12, 0.072, CREAM)
        b.box(-0.055, s * 0.895, 0.729, 4.17, 0.046, 0.044, STEEL)
        b.box(0.14, s * 0.885, 0.834, 0.26, 0.05, 0.05, STEEL)
        b.bar((0.55, y, 0.817), (2.24, y, 1.086), 0.1, STEEL)
        b.bar((0.82, y, 0.841), (2.16, y, 1.014), 0.15, tint)
        b.box(2.15, y, 0.92, 0.16, 0.19, 0.14, ROSE)
        b.box(-2.24, y, 0.663, 0.21, 0.22, 0.207, CREAM)
        b.bar((-0.82, y, 0.92), (-0.49, y, 1.431), 0.07, STEEL)
    b.box(-2.29, 0, 0.51, 0.07, 1.26, 0.23, INK)
    for i in range(-5, 6):
        b.box(-2.332, i * 0.108, 0.521, 0.018, 0.034, 0.193, STEEL)
    b.bar((-0.49, -0.82, 1.428), (-0.49, 0.82, 1.428), 0.066, STEEL)
    b.fill(
        [b.at(-0.82, -0.79, 0.926), b.at(-0.49, -0.79, 1.41), b.at(-0.49, 0.79, 1.41), b.at(-0.82, 0.79, 0.926)],
        GLASS,
    )
    if convertible:
        for x in (0.12, 0.84):
            b.box(x, 0, 0.88, 0.19, 1.45, 0.35, RUST)
    else:
        b.box(0.237, 0, 0.893, 1.44, 1.48, 0.54, GLASS)
        b.box(0.226, 0, 1.406, 1.67, 1.59, 0.119, CREAM)
        for s in (-1, 1):
            b.bar((1.29, s * 0.74, 0.91), (0.96, s * 0.74, 1.473), 0.166, CREAM)
            b.box(0.38, s * 0.745, 0.89, 0.082, 0.058, 0.54, STEEL)


def boulevard(k, art, front):
    """Space out the repeated bays between three unique entrances."""
    rng = random.Random(736)
    blocks = (-48, 120, 1358, 2660, 7040)
    heroes = blocks[1:-1]
    palette = (SURF, ROSE, SAND, CREAM)
    count = 0
    for start, end in pairwise(blocks):
        n = round((end - start) / 24)
        for j in range(n):
            d = start + (end - start) * j / n
            count += 1
            if not j and start in heroes:
                i = heroes.index(start)
                b = Block(k, art, d, 11.72)
                hotel(b, front, i, 22.91)
                for side in (-1, 1):
                    terrace(k, art, d + side * 5.27, (SURF, SUN, ROSE)[i])
                continue
            if count % 9 == 0 and 1 < j < n - 1:
                # A side street opens the otherwise continuous row.
                b = Block(k, art, d, 11.5)
                b.box(0, 14, -0.39, 23.5, 28, 0.46, INK)
                b.box(0, 29, -0.7, 23.46, 9, 13.2, CREAM)
                elevation(front, b.wall((-11.8, 23.92), (11.8, 23.92), 0.1, 12.42), 3)
                continue
            i = rng.randrange(4)
            block = Block(k, art, d, rng.uniform(11.66, 12.29))
            width = rng.uniform(19.92, 22.96)
            hotel_block(
                block,
                front,
                width,
                rng.uniform(9.33, 13.28),
                i,
                palette[i],
                palette[(i + 1) % 4],
                rng.randrange(4),
            )
            if j % 7 == 3:
                terrace(k, art, d - 2, palette[(i + 1) % 3])
    for d in (6817, 6827):
        terrace(k, art, d, SURF)
    for i, d in enumerate((108.3, 1354.8, 2648.45, 6841, *range(245, 6820, 151))):
        if i >= 4 and (min(abs(x - d) for x in heroes) < 50 or 4003 < d < 4038):
            continue
        coupe(k, art, d, (SUN, SURF, ROSE, CREAM)[i % 4], i % 3 != 2)


def finish(k, art):
    """A local skyline on the run-out, beyond the last usable metre."""
    b = Block(k, art, 7071, 0)
    for s in (-1, 1):
        # Glass balcony drum behind an offset solid wing.
        y = s * 21
        levels = 8 if s < 0 else 10
        b.box(8, y, -0.36, 17, 15, levels * 3.15, ROSE if s < 0 else SURF)
        for j in range(levels):
            z = j * 3.15
            b.drum(0, y, z, 6.21, 3.16, GLASS, 18)
            b.drum(0, y, z + 2.82, 6.54, 0.37, CREAM, 18)
        for i in range(-3, 4):
            a = i * math.pi / 7
            b.box(-6.19 * math.cos(a), y + 6.19 * math.sin(a), 0, 0.26, 0.26, levels * 3.15, CREAM)
    for wide, deep, z, ht, c in (
        (28, 16, -0.59, 17, CREAM),
        (21, 14, 16.36, 8, ROSE),
        (15, 13, 24.29, 9, CREAM),
        (11, 11, 33.22, 6, SURF),
    ):
        b.box(0, 0, z, deep, wide, ht, c)
        for j in range(int(ht // 3)):
            b.box(-deep / 2 - 0.06, 0, z + 0.65 + 3 * j, 0.16, wide - 1.35, 1.98, GLASS)
        for x in range(-int(wide // 4), int(wide // 4) + 1):
            b.box(-deep / 2 - 0.26, x * 1.83, z, 0.48, 0.37, ht, c)
        b.box(0, 0, z + ht - 0.29, deep + 0.66, wide + 0.77, 0.37, CREAM)
    for s in (-1, 1):
        for j in range(4):
            b.box(-8.49 + j * 0.46, s * (6.5 + j * 0.31), 0, 0.51, 0.49, 40 + j * 1.42, (SUN, CREAM)[j % 2])
    b.box(-8.7, 0, 0.14, 0.9, 3.62, 38.7, SURF)
    for s in (-1, 1):
        b.box(-9.24, s * 1.65, 0.14, 0.23, 0.28, 39.9, SUN)
    for i in range(4):
        b.drum(0, 0, 39.19 + i * 2.12, 4.96 - i * 1.07, 2.12, CREAM, 18)
        b.drum(0, 0, 39.74 + i * 2.12, 5.01 - i * 1.07, 0.68, NAVY, 18)
    b.art.tube(b.at(0, 0, 47.62), 1.18, 0.1, 6.72, SUN, CREAM, 8)
