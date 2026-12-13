"""Roadside masonry and structures for the Ovaro ascent of Monte Zoncolan."""

import math
import random
from arenberg import beam
from iten_landmarks import site
from worldkit import lin

STONE, CAP, SHALE, SOOT, ROCK, MOSS, GRASS = map(
    lin, (0xA29984, 0xDED5BC, 0x716D62, 0x36383A, 0x868376, 0x516137, 0x839458)
)
WOOD, BARK, IRON, PAINT, PINK, RED = map(
    lin, (0x966443, 0x4B3226, 0x47474C, 0xFFF9E5, 0xFA4A92, 0xB52B3A)
)


def sheet(art, points, colours, flip=False):
    # Face each strip towards the rider. The assembly welds coincident faces.
    if flip:
        points, colours = points[::-1], colours[::-1]
    art.face(points, colours)


def gallery(k, art, mural, panel, index, start, length):
    """Wrap the road in a barrel, rock and grass, closing both ends against the portal."""
    rng = random.Random(start)
    pos = k.road.pos
    radius, spring, count = 2.92, 2.18, 16
    angles = [i * math.pi / count for i in range(count + 1)]

    def arch(d, a, r):
        return pos(d, r * math.cos(a), spring + r * math.sin(a))

    def cut(d):
        # The valley wall falls quickly, the bank continues up into the slope.
        ridge = 8.8 + rng.uniform(-0.4, 0.9)
        section = [
            (-14, -0.6),
            (-9, 2.6),
            (-6, 6.8),
            (-3, ridge - 1),
            (0, ridge),
            (5, ridge + 1.5),
            (10, ridge + 2.2),
            (18, 6),
            (27, -0.8),
        ]
        return [pos(d, y, z) for y, z in section]

    last = cut(start)
    for off in range(0, length, 4):
        d, e = start + off, start + min(off + 4, length)
        for a, b in zip(angles, angles[1:]):
            grey = SOOT if rng.random() < 0.7 else lin(0x424445)
            sheet(art, [arch(t, v, radius) for t, v in ((d, a), (e, a), (e, b), (d, b))], [grey] * 4)
        for side in (-1, 1):
            wall = [
                pos(t, radius * side, z) for t, z in ((d, -0.3), (e, -0.3), (e, spring), (d, spring))
            ]
            sheet(art, wall, [SHALE, SHALE, SOOT, SOOT], side < 0)
            if off % 12 == 0 and off + 4 <= length:
                panel(
                    mural,
                    [
                        pos(t, side * (radius - 0.1), z)
                        for t, z in (
                            ((d, 0.42), (e, 0.42), (e, 2.05), (d, 2.05))
                            if side > 0
                            else ((e, 0.42), (d, 0.42), (d, 2.05), (e, 2.05))
                        )
                    ],
                    (index / 3, 0, (index + 1) / 3, 1),
                )
        if off % 8 == 0:
            at, h = site(k, d + 1)
            art.box(at(0, 0, 4.88), (0.40, 1.25, 0.14), h, IRON)
            # Lit face points at the cyclist instead of the roof.
            sheet(
                art,
                [
                    at(u, v, 4.87)
                    for u, v in ((-0.15, -0.53), (0.15, -0.53), (0.15, 0.53), (-0.15, 0.53))
                ],
                [lin(0xFFE5A4)] * 4,
                True,
            )
        end = cut(e)
        for n, (a, b, c, f) in enumerate(zip(last, last[1:], end[1:], end)):
            base = MOSS if 1 < n < 7 else SHALE
            top = rng.choice((MOSS, GRASS, lin(0x758546))) if 1 < n < 7 else ROCK
            sheet(art, [a, b, c, f], [base, top, top, base], True)
        if not off:
            face_start = last
        last = end

    for d, outward, outline in ((start, -1, face_start), (start + length, 1, last)):
        # Close each vertical strip up to the irregular ridge. Across the arch
        # use the same spring and angle samples as the bore to avoid daylight.
        at, h = site(k, d)
        for a, b in zip(angles, angles[1:]):
            pts = [arch(d, t, radius) for t in (a, b)]
            for t in (b, a):
                v = radius * math.cos(t)
                lo, hi = outline[3:5] if v < 0 else outline[4:6]
                f = (v + 3) / 3 if v < 0 else v / 5
                pts.append(tuple(x + (y - x) * f for x, y in zip(lo, hi)))
            sheet(art, pts, [SHALE, SHALE, MOSS, MOSS], outward > 0)
            tint = rng.choice((CAP, STONE, lin(0xCBC2A8)))
            # Recess each separate wedge slightly at both edges.
            face = [
                arch(d + 0.42 * outward, t, r)
                for r, t in (
                    (radius - 0.04, a + 0.009),
                    (radius + 0.72, a + 0.009),
                    (radius + 0.72, b - 0.009),
                    (radius - 0.04, b - 0.009),
                )
            ]
            sheet(art, face, [STONE, tint, tint, STONE], outward < 0)
            for j in (0, 1, 3):
                x, y = face[j], face[(j + 1) % 4]
                inner = [
                    tuple(
                        p[i] - (0.42 * outward * math.cos(h), 0.42 * outward * math.sin(h), 0)[i]
                        for i in range(3)
                    )
                    for p in (y, x)
                ]
                sheet(art, [x, y, *inner], [SHALE] * 4, outward > 0)
        for side, bank, limit in ((-1, outline[3::-1], 3), (1, outline[5:], 5)):
            left = at(0, radius * side, -0.4)
            top = bank[0]
            top = tuple(x + (y - x) * radius / limit for x, y in zip(outline[4], top))
            for p, v in zip(bank, ((3, 6, 9, 14) if side < 0 else (5, 10, 18, 27))):
                bottom = at(0, v * side, -0.4)
                sheet(art, [left, bottom, p, top], [SHALE, STONE, MOSS, ROCK], side != outward)
                left, top = bottom, p
            for n in range(6):
                art.box(
                    at(0.18 * outward, 3.29 * side, -0.26 + n * 0.41),
                    (0.78, 0.78, 0.40),
                    h,
                    STONE if n % 2 else CAP,
                )
            # Step the retaining wall into the grass beside the cut.
            for n in range(6):
                for row in range(7 - n):
                    art.box(
                        at(outward * (0.76 + 0.17 * n), side * (4.18 + 0.95 * n), -0.31 + row * 0.48),
                        (1.06, 0.96, 0.47),
                        h,
                        rng.choice((STONE, SHALE, ROCK)),
                    )


def mound(art, at, u, v, z, w, l, h, tone, rng):
    """A fractured shoulder with a compact cap, sunk into the bank."""
    rings = []
    for size, height in ((1.06, -0.16), (0.89, 0.64), (0.59, 1)):
        rings.append(
            [
                at(
                    u + w * size * rng.uniform(0.81, 1.08) * math.cos(t * math.tau / 7),
                    v + l * size * rng.uniform(0.86, 1.07) * math.sin(t * math.tau / 7),
                    z + h * (height + rng.uniform(-0.12, 0.09)),
                )
                for t in range(7)
            ]
        )

    def tint(a):
        return tuple(c * a for c in tone[:3]) + (1,)

    for i, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for n in range(7):
            t = (n + 1) % 7
            foot = tint(0.48 + 0.36 * i)
            top = tint(rng.uniform(0.82, 1.18))
            art.face((lo[n], lo[t], hi[t], hi[n]), (foot, foot, top, top))
    for n in range(7):
        art.face((rings[-1][n], rings[-1][(n + 1) % 7], at(u, v, z + h * 1.04)), (tone,) * 3)


def cuttings(k, art, start, length, trees, panel):
    """Place individual rock strata and dwarf pines around each stone portal."""
    rng = random.Random(600 + start)
    for d, sign in ((start, -1), (start + length, 1)):
        at, h = site(k, d)
        for side, extent in ((1, 19), (-1, 11)):
            for j in range(5, extent):
                offset = side * j
                height = (9.7 - abs(j - 8) * 0.5) if side > 0 else 9 - (j - 5) * 0.88
                for layer in range(3):
                    u = sign * ((2 - layer) * 2 + rng.uniform(-0.5, 0.7))
                    z = height * layer * 0.29 - 0.22
                    w = 1.96 + rng.random()
                    mound(
                        art,
                        at,
                        u,
                        offset,
                        z,
                        w,
                        1.4,
                        height * 0.44,
                        rng.choice((SHALE, STONE, ROCK)),
                        rng,
                    )
                    if layer == 2 or j % 3 == 1:
                        mound(
                            art,
                            at,
                            u,
                            offset,
                            z + height * 0.39,
                            w * 0.90,
                            1.31,
                            0.68,
                            rng.choice((MOSS, GRASS, lin(0x3F5936))),
                            rng,
                        )
                if j % 3 == 1:
                    ht = rng.uniform(4, 8)
                    panel(
                        trees,
                        [
                            at(0, offset + q * ht, z + height - 0.3)
                            for q, z in ((0.28, -0.54), (-0.28, -0.54), (-0.28, ht), (0.28, ht))
                        ],
                        (0.255, 0, 0.44, 1),
                    )
        # Rough stone cap above the dressed ring.
        for j in range(-4, 5):
            mound(art, at, sign * 0.14, j, 6.03, 1.21, 1.35, rng.uniform(2.3, 3.7), ROCK, rng)
            mound(art, at, sign * 0.6, j, 8.04, 1.54, 1.25, rng.uniform(1.26, 2.1), MOSS, rng)
    for d in range(start - 46, start + length + 43, 6):
        at, h = site(k, d)
        for side in (-1, 1):
            offset = side * rng.uniform(12, 18)
            ht = rng.uniform(7, 16)
            panel(
                trees,
                [
                    at(0, offset + v * ht, z)
                    for v, z in ((0.20, -0.64), (-0.20, -0.64), (-0.20, ht), (0.20, ht))
                ],
                (0.258, 0, 0.438, 1),
            )
    for d in range(start - 52, start + length + 46, 4):
        at, h = site(k, d)
        for side in (-1, 1):
            # Curbs fill the gap between asphalt and lining.
            for y, z, c in ((2.4, 0.075, CAP), (2.78, 0.18, SHALE)):
                pts = [
                    k.road.pos(t, side * v, z)
                    for t, v in ((d, y - 0.04), (d + 4, y - 0.04), (d + 4, y + 0.37), (d, y + 0.37))
                ]
                sheet(art, pts, [c] * 4, side < 0)
        if d < start - 4 or d > start + length + 3:
            # The exposed outer edge and low shrubs on the other side.
            at, h = site(k, d)
            art.box(at(0, -2.96, -0.25), (0.15, 0.19, 1.14), h, IRON)
            beam(art, at(0, -2.96, 0.77), k.road.pos(d + 4, -2.96, 0.77), 0.19, CAP)
            mound(art, at, 0, 7, -0.20, 4.2, 3.1, rng.uniform(1, 3.7), MOSS, rng)
            mound(art, at, 0, 4.5, -0.10, 2, 1.3, rng.uniform(0.48, 1.3), ROCK, rng)


def meadow(k, art):
    """A level plot under the animated herd, framed by timber, a barn and low flowers."""
    rng = random.Random(1641)
    for d, v in ((10955, 18), (10976, 22), (11244, 16)):
        at, h = site(k, d, v)
        art.box(at(0, 0, -1), (11, 6.7, 4.85), h, STONE)
        art.box(at(0, 0, 3.85), (11, 6.7, 1.6), h, WOOD)
        art.roof(at(0, 0, 5.43), 11.6, 7.3, 2.06, h, lin(0x8C5141))
        art.box(at(-5.54, 0, 1.12), (0.1, 2.4, 3.32), h, BARK)
        for q in (-1, 1):
            art.box(at(-5.54, 2.17 * q, 3.04), (0.14, 0.79, 0.8), h, SOOT)
        for j in range(-4, 5, 2):
            art.box(at(j, -3.38, 2.66), (0.85, 0.12, 1.06), h, SOOT)
    for a, b in ((10882, 10958), (10966, 11020), (11180, 11266)):
        for d in range(a, b, 4):
            at, h = site(k, d)
            art.box(at(0, 3.72, -0.28), (0.18, 0.16, 1.3), h, BARK)
            for level in (0.38, 0.86):
                beam(art, at(0, 3.71, level), k.road.pos(d + 4, 3.71, level), 0.116, WOOD)
    for d in range(10856, 11261, 5):
        at, h = site(k, d)
        side = (-1) ** d
        if d % 4 == 0:
            mound(art, at, 0, side * 6.6, -0.26, 2.4, 1.3, 0.82, MOSS, rng)
        for j in range(9):
            u = rng.uniform(-2, 2)
            v = side * rng.uniform(3.10, 4.83)
            p = at(u, v, rng.uniform(0.10, 0.41))
            for t in (-0.16, 0.16):
                art.face([at(u, v, -0.21), at(u, v + t, -0.17), p], [MOSS, GRASS, GRASS])
            if j % 3 == 0:
                colour = rng.choice((PAINT, lin(0xFCCE51), lin(0xD488AB)))
                art.face(
                    [
                        p,
                        at(u, v + 0.065, p[2] - at(0, 0)[2] + 0.08),
                        at(u, v - 0.065, p[2] - at(0, 0)[2] + 0.08),
                    ],
                    [colour] * 3,
                )


def disc(art, at, u, v, z, r, col, count=16):
    centre = at(u, v, z)
    rim = [
        at(u, v + r * math.cos(n * math.tau / count), z + r * math.sin(n * math.tau / count))
        for n in range(count)
    ]
    for n in range(count):
        art.face((centre, rim[n], rim[n - 1]), (col,) * 3)


def warning(art, at, h, v):
    art.box(at(0, v, -0.28), (0.088, 0.088, 2.8), h, IRON)
    for u, w, c in ((-0.06, 0.61, RED), (-0.08, 0.44, PAINT)):
        art.face(
            (at(u, v - w, 2.03 - w * 0.56), at(u, v, 2.03 + w * 1.13), at(u, v + w, 2.03 - w * 0.56)),
            (c,) * 3,
        )
    art.face(
        (at(-0.10, v - 0.25, 1.83), at(-0.10, v - 0.18, 2.09), at(-0.10, v + 0.29, 1.83)), (SOOT,) * 3
    )


def ledge(k, art, d):
    at, h = site(k, d)
    art.box(at(0, -3.01, -0.31), (0.08, 0.08, 2.62), h, IRON)
    disc(art, at, -0.055, -3.01, 2.12, 0.44, RED)
    disc(art, at, -0.071, -3.01, 2.12, 0.344, PAINT)
    for sign in (-1, 1):
        y = -3.01 + sign * 0.205
        art.face(
            (at(-0.085, y, 2.02), at(-0.085, y, 2.22), at(-0.085, y - 0.16 * sign, 2.12))[::-sign],
            (SOOT,) * 3,
        )


def balcony(art, at, h, x, y):
    art.box(at(x - 0.49, y, 3.24), (1.12, 4.97, 0.21), h, BARK)
    for offset in (-2.34, -1.17, 0, 1.17, 2.34):
        beam(art, at(x, y + offset, 2.64), at(x - 0.88, y + offset, 3.29), 0.14, WOOD)
        art.box(at(x - 0.97, y + offset, 3.43), (0.13, 0.13, 0.96), h, WOOD)
    for z in (3.58, 3.90, 4.31):
        art.box(at(x - 1.01, y, z), (0.13, 4.94, 0.12), h, BARK)
    for q in (-1.38, 1.38):
        art.box(at(x - 1.21, y + q, 3.76), (0.33, 1.42, 0.28), h, WOOD)
        for j in range(-3, 4):
            art.box(
                at(x - 1.23, y + q + 0.19 * j, 4.02),
                (0.33, 0.22, 0.21 + 0.08 * (j % 2)),
                h,
                (lin(0xCE2541), MOSS, PAINT, lin(0xF04A6E))[j % 4],
            )


def tower(k, art, d, v):
    at, h = site(k, d, v)
    art.box(at(0, 0, -0.52), (4.07, 4.07, 13.46), h, PAINT)
    for z in (0, 1.2, 8, 12.64, 16.23):
        art.box(at(0, 0, z), (4.41, 4.41, 0.38), h, STONE)
    # Two open bell lights on each face, with a stone pier between.
    for x in (-1.86, 0, 1.86):
        for y in (-1.86, 0, 1.86):
            if x or y:
                art.box(at(x, y, 12.96), (0.42, 0.42, 3.31), h, PAINT)
    for x in (-0.92, 0.92):
        art.tube(at(x, 0, 14.17), 0.63, 0.27, 1.37, BARK, WOOD, 8)
    art.box(at(0, 0, 16.59), (4.83, 4.83, 0.36), h, PAINT)
    for edge in range(4):
        b = math.pi / 2 * edge

        def face(u, v, z):
            return at(u * math.cos(b) - v * math.sin(b), u * math.sin(b) + v * math.cos(b), z)

        disc(art, face, -2.06, 0, 10.51, 1.74, WOOD, 24)
        disc(art, face, -2.09, 0, 10.51, 1.51, PAINT, 24)
        for j in range(12):
            t = j * math.tau / 12
            beam(
                art,
                face(-2.12, 1.20 * math.cos(t), 10.51 + 1.20 * math.sin(t)),
                face(-2.12, 1.41 * math.cos(t), 10.51 + 1.41 * math.sin(t)),
                0.092,
                SOOT,
            )
        for y, z in ((-0.88, 0.68), (0.56, 0.49)):
            beam(art, face(-2.16, 0, 10.51), face(-2.16, y, 10.51 + z), 0.135, SOOT)
        for u in (-0.93, 0.93):
            for sign in (-1, 1):
                beam(art, face(-1.86, u, 16.15), face(-1.86, u + 0.81 * sign, 15.56), 0.31, PAINT)
        art.face(
            (face(-2.51, 2.51, 16.96), face(-2.51, -2.51, 16.96), at(0, 0, 23.67)), (SHALE, IRON, IRON)
        )
    art.tube(at(0, 0, 23.55), 0.07, 0.06, 1.18, IRON, IRON, 6)
    beam(art, at(0, -0.46, 24.28), at(0, 0.46, 24.28), 0.11, IRON)


def route_furniture(k, art, mural, panel):
    # Leave the northern tower freestanding, with a paved apron.
    tower(k, art, 202, 6.87)
    tower(k, art, 1243, -6.66)
    for d in range(-40, 2200, 4):
        for side in (-1, 1):
            w = 3.05 if d <= 2100 else 2.36
            for a, b, z, c in ((w - 0.12, w + 0.25, 0.070, CAP), (w + 0.25, 5.33, 0.071, STONE)):
                pts = [k.road.pos(t, side * v, z) for t, v in ((d, a), (d + 4, a), (d + 4, b), (d, b))]
                sheet(art, pts, [c] * 4, side < 0)
            if (d + 12 * side) % 56 == 0:
                at, h = site(k, d, side * 4.47)
                art.tube(at(0, 0, 0.08), 0.17, 0.13, 0.56, IRON, IRON, 6)
                art.tube(at(0, 0, 0.56), 0.08, 0.054, 3.15, IRON, IRON, 6)
                art.tube(at(0, 0, 3.71), 0.18, 0.34, 0.62, CAP, PAINT, 6)
                art.tube(at(0, 0, 4.33), 0.43, 0.04, 0.34, IRON, IRON, 6)
                for v in (-1, 1):
                    beam(art, at(0, v * 0.155, 3.71), at(0, v * 0.303, 4.33), 0.056, IRON)
    warning(art, *site(k, 2173), -3.32)
    # Break the village edges into short walled gardens and open drives.
    rng = random.Random(810)
    for d in range(-32, 2190, 22):
        for side in (-1, 1):
            if abs(d - 202) < 20 or abs(d - 1243) < 18:
                continue
            y = side * 5.62
            for n in range(3):
                station = d + n * 4
                at, h = site(k, station, y)
                z = 0.48
                for u, v, c in ((-0.23, z, STONE), (z, z + 0.10, CAP)):
                    strip = [
                        k.road.pos(t, y - side * 0.14, up)
                        for t, up in ((station, u), (station + 4, u), (station + 4, v), (station, v))
                    ]
                    sheet(art, strip, [c] * 4, side < 0)
                beam(art, at(0, 0, z + 0.08), k.road.pos(station + 4, y, z + 0.08), 0.28, CAP)
                art.box(at(0, 0, -0.24), (0.27, 0.34, 1.23), h, STONE)
                if n == 1:
                    for v in (-1, 1):
                        mound(
                            art,
                            at,
                            v,
                            side * 0.85,
                            -0.16,
                            1.59,
                            0.78,
                            rng.uniform(1.10, 1.57),
                            MOSS,
                            rng,
                        )
    for j in range(18):
        d = 2182 + 392 * j
        at, h = site(k, d, -3.86)
        # Original cycling illustrations on the climb's interval boards.
        for y in (-0.63, 0.63):
            art.box(at(0, y, -0.72), (0.13, 0.13, 3.08), h, IRON)
        art.box(at(0, 0, 0.67), (0.18, 2.11, 1.62), h, BARK)
        idx = j % 3
        panel(
            mural,
            [at(-0.14, v, z) for v, z in ((1, 0.74), (-1, 0.74), (-1, 2.13), (1, 2.13))],
            (idx / 3, 0, (idx + 1) / 3, 1),
        )
        for i, c in enumerate((RED, PAINT, MOSS)):
            art.box(at(-0.135, (i - 1) * 0.66, 2.14), (0.04, 0.66, 0.096), h, c)
    for d in (9723, 9883, 10055):
        ledge(k, art, d)
    rng = random.Random(250)
    for d in range(2280, 9035, 57):
        at, h = site(k, d)
        for n in range(4):
            v = rng.uniform(3.38, 4.09)
            art.tube(k.road.pos(d + n * 1.77, v, -0.27), 0.28, 0.23, 0.84, BARK, WOOD, 7, CAP)
        for n in range(4):
            a = d + 4 * n
            p = k.road.pos(a, -2.98, 0.47)
            q = k.road.pos(a + 4, -2.98, 0.47)
            beam(art, p, q, 0.42, SHALE)
            beam(art, k.road.pos(a, -2.98, 0.72), k.road.pos(a + 4, -2.98, 0.72), 0.09, STONE)


# Compact block lettering on physical signs, with no texture or font dependency.
LETTERS = dict(
    A="25755", R="65655", I="72227", V="55552", O="75557", Z="71247", N="57775", C="74447", L="44447"
)


def letters(art, at, h, text, centre, z, size, u):
    for index, char in enumerate(text):
        for row, mask in enumerate(LETTERS[char]):
            for col in range(3):
                if int(mask) & (4 >> col):
                    v = centre + ((len(text) - 1) * 2 - 4 * index + 1 - col) * size
                    art.box(
                        at(u, v, z + (4 - row) * size),
                        (size * 0.22, size * 1.035, size * 1.02),
                        h,
                        PAINT,
                    )


def destination(k, art, d):
    at, h = site(k, d, -4.85)
    for off in (-1, 1):
        art.box(at(0, off, -0.30), (0.11, 0.11, 2.89), h, IRON)
    art.box(at(-0.08, 0, 1.53), (0.15, 3.44, 1.07), h, PAINT)
    art.box(at(-0.16, 0, 1.59), (0.11, 3.35, 0.94), h, lin(0x784023))
    letters(art, at, h, "ZONCOLAN", 0.23, 1.855, 0.081, -0.237)
    for a, b in (
        ((-1.03, 2.07), (-1.46, 2.07)),
        ((-1.25, 1.85), (-1.46, 2.07)),
        ((-1.25, 2.29), (-1.46, 2.07)),
    ):
        beam(art, at(-0.24, *a), at(-0.24, *b), 0.077, PAINT)


def summit(k, art, fans, panel):
    rng = random.Random(12308)
    vivid = lin(0xEB246F)
    plum = lin(0x8E154C)
    # A narrow banner corridor, with staggered, oblique groups behind it.
    for side in (-1, 1):
        for i, d in enumerate(range(11932, 12372, 4)):
            v = 2.72 * side
            for base, top, col in (
                (0.02, 0.19, plum),
                (0.19, 0.91, (PINK, vivid, vivid, plum)[i % 4]),
                (0.91, 0.99, PAINT),
            ):
                face = [
                    k.road.pos(t, v, z) for t, z in ((d, base), (d + 4, base), (d + 4, top), (d, top))
                ]
                sheet(art, face, [col] * 4, side < 0)
            at, h = site(k, d, v)
            art.box(at(0, 0, -0.31), (0.088, 0.12, 1.36), h, IRON)
            # A tricolour band breaks up the direction of the slope.
            if i % 4 == 2:
                for a, col in enumerate((lin(0x168053), PAINT, RED)):
                    x = d + 0.52 * a
                    face = [
                        k.road.pos(t, v - 0.028 * side, z)
                        for t, z in ((x, 0.22), (x + 0.51, 0.22), (x + 0.75, 0.89), (x + 0.24, 0.89))
                    ]
                    sheet(art, face, [col] * 4, side < 0)
        for row in range(3):
            for d in range(11938 + row * 3, 12362, 4 if row == 0 else 6):
                v = side * (3.84 + row * 2.71 + rng.uniform(-0.1, 0.38))
                at, h = site(k, d + rng.uniform(-0.8, 0.8), v)
                idx = rng.randrange(4)
                # Turn each group towards the climb instead of stretching it across the tarmac.
                width = rng.uniform(1.08, 1.38)
                height = rng.uniform(1.72, 2.14)
                z = -0.11 + row * 0.34
                panel(
                    fans,
                    [
                        at(-side * u, vv, z + up)
                        for u, vv, up in (
                            (width, 0.71, 0),
                            (-width, -0.71, 0),
                            (-width, -0.71, height),
                            (width, 0.71, height),
                        )
                    ],
                    (idx / 4, 0, (idx + 1) / 4, 1),
                )
        # Striped canopy peaks above the spectator lines.
        for i, d in enumerate(range(11973 + side * 9, 12358, 29)):
            at, h = site(k, d, side * 12.6)
            for x in (-2.6, 2.6):
                for y in (-2.2, 2.2):
                    art.box(at(x, y, -3.8), (0.12, 0.12, 7.57), h, IRON)
            art.box(at(0, 0, 3.34), (5.55, 4.86, 0.42), h, (plum, PINK, RED)[i % 3])
            for n in range(4):
                edge = [(-2.83, -2.44), (2.83, -2.44), (2.83, 2.44), (-2.83, 2.44)]
                art.face(
                    (at(*edge[n], 3.76), at(*edge[(n + 1) % 4], 3.76), at(0, 0, 5.56)),
                    (CAP, PAINT, PAINT),
                )
    # The gantry marks the workout's last metre. The course continues into its run-out.
    at, h = site(k, k.length)
    for side in (-1, 1):
        v = 3.5 * side
        art.box(at(0, v, -0.32), (1.02, 1.18, 6.45), h, vivid)
        for z in (0.17, 1.31, 2.45, 3.59):
            art.box(at(-0.56, v, z), (0.09, 1, 0.85), h, plum)
            for sign in (-1, 1):
                beam(
                    art,
                    at(-0.64, v - 0.32, z + 0.36 + sign * 0.28),
                    at(-0.64, v + 0.32, z + 0.36 - sign * 0.28),
                    0.09,
                    PAINT,
                )
    art.box(at(0, 0, 4.5), (1.15, 8.26, 1.88), h, plum)
    art.box(at(-0.57, 0, 4.75), (0.13, 8.3, 1.39), h, vivid)
    letters(art, at, h, "ARRIVO", 0, 4.92, 0.21, -0.695)
    for n, col in enumerate((lin(0x168053), PAINT, RED)):
        art.box(at(-0.59, (1 - n) * 2.74, 4.5), (0.13, 2.74, 0.21), h, col)
    for i in range(20):
        for row in range(2):
            y = -2.35 + i * 0.235
            pts = [
                k.road.pos(t, v, 0.083)
                for t, v in (
                    (k.length + 0.24 * row, y),
                    (k.length + 0.24 * row + 0.24, y),
                    (k.length + 0.24 * row + 0.24, y + 0.235),
                    (k.length + 0.24 * row, y + 0.235),
                )
            ]
            art.face(pts, [PAINT if (i + row) % 2 else SOOT] * 4)
