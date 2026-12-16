"""Roadside vegetation, fences, summit radio masts and easterly sea views."""

import math
from itertools import pairwise

import isleofman_descent
import isleofman_railway
from isleofman_kit import axes, beam, fence, frame
from worldkit import Painted, lin


def summit(k):
    # The masts need to read from the far side of the valley.
    art = Painted(k, "peaks")
    steel, tip, concrete = map(lin, (0x424955, 0xC55842, 0x89887A))
    px, py, _ = k.road.pos(3180, 820)
    py -= 95
    for offset, span in [(-119, 65), (41, 56)]:
        x = px + offset
        z = k.height_at(x, py) - 1.27
        art.box((x, py, z - 3.2), (15, 13, 5.36), 0.22, concrete)

        def corner(i, level, span=span, x=x, z=z):
            width = 2.95 - 2.4 * level / span
            return (
                x + width * math.cos(i * math.pi / 2),
                py + width * math.sin(i * math.pi / 2),
                z + level,
            )

        for i in range(4):
            beam(art, corner(i, 0), corner(i, span), 1.04, steel)
            for j in range(9):
                start = j * span / 9
                end = (j + 1) * span / 9
                beam(art, corner(i, start), corner(i + 1, start), 0.542, steel)
                beam(art, corner(i, start), corner(i + 1, end), 0.451, steel)
                if j in (4, 7):
                    art.tube(corner(i, start), 0.71, 0.71, 3.26, concrete, concrete, 8)
        art.tube((x, py, z + span - 1.37), 0.573, 0.274, 6.4, steel, tip, 7, tip)
    art.box(
        (px + 13, py - 15, k.height_at(px + 13, py - 15) - 4.9),
        (78, 28, 11.8),
        0.22,
        concrete,
    )
    # Long double cutting on the near face, climbing towards the summit.
    last = None
    for n in range(52):
        v = 156 + 12.55 * n
        x, y, _ = k.road.pos(3645 - 8.23 * n, v)
        z = k.height_at(x, y)
        if last:
            beam(art, last, (x, y, z - 0.42), 4.46, lin(0x6E674F))
            if n % 2 == 0:
                art.tube((x, y, z), 0.45, 0.242, 9.25, steel, steel, 6)
        last = (x, y, z - 0.42)


def field_edges(k, art):
    timber, wire, galv = map(lin, (0x5B503F, 0x847F6F, 0xAEB5AE))
    for side, d in [(1, 76), (-1, 113)]:
        p, h = frame(k, d)
        v = side * 4.47
        for x in [-2.76, 2.76]:
            art.box(p(x, v, -0.29), (0.36, 0.34, 1.74), h, timber)
            art.box(p(x, v, 1.42), (0.395, 0.38, 0.095), h, galv)
        for j in range(6):
            z = 0.19 + j * 0.196
            beam(art, p(-2.79, v, z - 0.134), p(2.79, v, z + 0.134), 0.057, galv)
        beam(art, p(-2.75, v, 0.056), p(2.75, v, 1.27), 0.077, galv)
        beam(art, p(-2.75, v, 1.029), p(2.75, v, 0.317), 0.077, galv)
    for start, end, side in [
        (400, 690, 1),
        (1360, 1980, 1),
        (2200, 2530, -1),
        (2750, 3460, 1),
        (3735, 3880, -1),
        (3960, 4300, 1),
        (4495, 4790, -1),
        (4890, 5240, 1),
        (5610, 6020, -1),
        (6310, 6940, 1),
        (7010, 8120, -1),
    ]:
        points = []
        for d in range(start, end, 4):
            width = 6.55 + 0.55 * math.sin(d * 0.04)
            x, y, _ = k.road.pos(d, width * side)
            points.append((x, y, k.height_at(x, y)))
        fence(art, points, k.s[k.road.index(start)]["h"], timber, wire)
    for d in range(1260, 8140, 14):
        if any(
            a < d < b
            for a, b in [
                (3515, 3650),
                (3890, 3950),
                (4340, 4410),
                (5510, 5590),
                (6010, 6260),
            ]
        ):
            continue
        side = 1 if d % 28 else -1
        p = k.road.pos(d, side * 4.19)
        h = k.s[k.road.index(d)]["h"]
        z = k.height_at(*p[:2])
        for offset, high, tint in [
            (-0.216, 0.926, 0xE6E3CE),
            (0.622, 0.193, 0x161C1D),
            (0.797, 0.064, 0xE1DECA),
        ]:
            art.box((p[0], p[1], z + offset), (0.121, 0.166, high), h, lin(tint))
        x, y, _ = k.road.pos(d - 0.064, side * 4.19)
        art.box(
            (x, y, z + 0.657),
            (0.023, 0.111, 0.096),
            h,
            lin(0xDE3521 if side > 0 else 0xE8D3A1),
        )


def tussocks(k, art):
    # Tufts on the ditch side of the white line. Fold each blade to a point.
    rng = k.rng
    root = lin(0x544426)
    pale, gold = lin(0xFFF1BF), lin(0xFBC441)
    greens = list(map(lin, (0x94A34E, 0xADAC54, 0xC4AD5A, 0x768A40, 0x819044)))
    for d in range(-15, 8160, 2):
        if any(
            abs(d - m) < radius
            for m, radius in [
                (3592, 34),
                (3920, 12),
                (4380, 9),
                (5550, 32),
                (6138, 111),
            ]
        ):
            continue
        side = 1 if rng.random() < 0.5 else -1
        for j in range(rng.choice([1, 2, 3])):
            x, y, _ = k.road.pos(
                d + rng.uniform(-1.41, 1.28), side * rng.uniform(3.935, 5.3)
            )
            z = k.height_at(x, y)
            tip = rng.choice(greens)
            tall = rng.uniform(0.11, 0.38)
            for i in range(5):
                a = math.tau * i / 5
                u, v = math.sin(a) * 0.175, math.cos(a) * 0.175
                end = (
                    x + 0.11 + u * 1.47,
                    y + v * 1.24,
                    z + tall * rng.uniform(0.74, 1.21),
                )
                art.face(
                    [
                        (x + u - v * 0.51, y + v + u * 0.51, z - 0.061),
                        (x + u + v * 0.51, y + v - u * 0.51, z - 0.061),
                        end,
                    ],
                    (root, tip, tip),
                )
                if j == 2 and i == 1 and d % 10 < 5:
                    c = pale if d % 6 < 3 else gold
                    art.tube(end, 0.052, 0.033, 0.075, c, c, 4, c)


def grazing(k, art):
    for centre in (760, 1740, 1845, 2235, 2980, 4510, 5360, 7130, 7440, 7460):
        for j in range(k.rng.randrange(5, 12)):
            d = centre + k.rng.uniform(-45, 50)
            x, y, _ = k.road.pos(d, k.rng.choice((-1, 1)) * k.rng.uniform(8, 22))
            z = k.height_at(x, y)
            h = k.rng.uniform(0, math.tau)

            pt = axes((x, y, z), h)

            fleece = lin(k.rng.choice((0xFFF3CE, 0xF5EAD6, 0xD9D0BD)))
            dark = lin(0x3C362D)
            for u in (-0.36, 0.35):
                for v in (-0.19, 0.19):
                    art.tube(pt(u, v, -0.14), 0.047, 0.067, 0.64, dark, dark, 5)

            def fleece_body(u0, v0, w0, long, wide, high, tint, pt=pt):
                rings = []
                for pos, scale in (
                    (-1, 0.23),
                    (-0.72, 0.8),
                    (0, 1),
                    (0.68, 0.87),
                    (1, 0.24),
                ):
                    ring = []
                    for n in range(8):
                        angle = n * math.tau / 8
                        ring.append(
                            pt(
                                u0 + pos * long,
                                v0 + math.cos(angle) * wide * scale,
                                w0 + math.sin(angle) * high * scale,
                            )
                        )
                    rings.append(ring)
                shade = tuple(value * 0.77 for value in tint[:3]) + (1,)
                for b, a in pairwise(rings):
                    for n in range(8):
                        q = (n + 1) % 8
                        art.face(
                            (a[n], b[n], b[q], a[q]), (shade if n >= 4 else tint,) * 4
                        )
                for cap in (rings[0][::-1], rings[-1]):
                    art.face(cap, (tint,) * 8)

            fleece_body(0, 0, 0.62, 0.60, 0.29, 0.30, fleece)
            head = 0.7 if j % 3 == 0 else 0.39
            fleece_body(0.51, 0, head, 0.209, 0.141, 0.193, dark)
            fleece_body(0.616, 0, head - 0.063, 0.116, 0.145, 0.127, lin(0xD3C6AA))
            for sign in [-1, 1]:
                art.box(
                    pt(0.61, sign * 0.121, head + 0.052),
                    (0.043, 0.051, 0.045),
                    h,
                    lin(0x332B21),
                )
            for side in (-1, 1):
                art.box(
                    pt(0.49, side * 0.15, head + 0.121), (0.11, 0.15, 0.065), h, fleece
                )


def lower_lanes(k, art):
    """Fieldstone boundaries, wind-shaped hawthorn and ash on the approach below the open fell."""
    rng = k.rng

    def crown(x, y, z, rx, ry, rz, tint):
        sides = 8
        rings = []
        angle = rng.random() * math.tau
        for radius, up in ((0.54, -0.74), (1, -0.13), (0.84, 0.42), (0.4, 0.86)):
            ring = []
            for j in range(sides):
                a = angle + math.tau * j / sides
                reach = radius * rng.uniform(0.85, 1.12)
                ring.append(
                    (
                        x + math.cos(a) * rx * reach,
                        y + math.sin(a) * ry * reach,
                        z + rz * (up + rng.uniform(-0.13, 0.13)),
                    )
                )
            rings.append(ring)
        for level, (lower, upper) in enumerate(pairwise(rings)):
            for j in range(sides):
                q = (j + 1) % sides
                shade = (0.72 + 0.08 * level) * rng.uniform(0.94, 1.07)
                c = tuple(value * shade for value in tint[:3]) + (1,)
                art.face((lower[j], lower[q], upper[q], upper[j]), (c, c, tint, tint))
        art.face(rings[-1], (tint,) * sides)

    def bloom(x, y, z, yaw, r):
        # One strip presents a spray of yellow flowers to the road.
        p = axes((x, y, z), yaw)
        orange, golden, sun = map(lin, (0xE49713, 0xFFCC22, 0xFFE36D))
        points = [
            p(-r, 0, 0),
            p(-0.48 * r, -0.31 * r, -0.65 * r),
            p(0.62 * r, -0.18 * r, -0.52 * r),
            p(r, 0, 0.33 * r),
            p(0.26 * r, 0, 0.74 * r),
            p(-0.51 * r, 0, 0.47 * r),
        ]
        art.face(points, (orange, orange, golden, golden, sun, golden))

    for d in range(-28, 1360, 6):
        for side in (-1, 1):
            if (side == 1 and 67 < d < 85) or (side == -1 and 104 < d < 122):
                continue
            if (410 < d < 650 and side == 1) or (710 < d < 900 and side == -1):
                continue
            p = k.road.pos(d, side * 6.3)
            z = k.height_at(p[0], p[1])
            tint = lin(rng.choice((0x485922, 0x52672E, 0x767B32, 0x59602A)))
            crown(p[0], p[1], z + 0.68, 3.7, 1.92, rng.uniform(0.84, 1.43), tint)
            if rng.random() < 0.66:
                for j in range(4):
                    x, y, _ = k.road.pos(
                        d + rng.uniform(-2, 2), side * rng.uniform(5.1, 6.01)
                    )
                    z = k.height_at(x, y)
                    crown(x, y, z + 1.28, 1.33, 1.16, 0.78, lin(0x687430))
                    h = k.s[k.road.index(d)]["h"]
                    for _ in range(9):
                        a = rng.uniform(-1.09, 1.09)
                        rise = rng.uniform(-0.29, 0.21)
                        u = x + a * math.cos(h) + side * 0.87 * math.sin(h)
                        v = y + a * math.sin(h) - side * 0.87 * math.cos(h)
                        bloom(
                            u,
                            v,
                            z + 1.83 - 0.246 * a * a + rise,
                            h + (math.pi if side < 0 else 0),
                            0.137 + 0.13 * rise,
                        )
            if rng.random() > 0.27:
                continue
            x, y, _ = k.road.pos(d + rng.uniform(-2, 2), side * rng.uniform(8, 16))
            z = k.height_at(x, y)
            height = rng.uniform(4.7, 8.5)
            wood = lin(0x675F4E)
            art.tube((x, y, z), 0.20, 0.10, height * 0.59, wood, wood, 7)
            for j in range(4):
                a = j * math.tau / 4 + rng.uniform(-0.4, 0.4)
                branch = height * rng.uniform(0.16, 0.36)
                tip = (
                    x + math.cos(a) * branch,
                    y + math.sin(a) * branch,
                    z + height * rng.uniform(0.63, 0.89),
                )
                beam(art, (x, y, z + height * 0.36), tip, 0.18, wood)
                crown(
                    *tip,
                    height * 0.33,
                    height * 0.29,
                    height * 0.24,
                    lin(rng.choice((0x46552A, 0x4B6938, 0x657B3C, 0x79873C))),
                )

    # Low wind-pruned gorse catches the light on the bank opposite Kate's.
    for start, side, span in [
        (1776, 1, 57),
        (1920, 1, 31),
        (3755, -1, 22),
        (5493, 1, 102),
        (5890, -1, 51),
    ]:
        for _ in range(span // 2):
            d = start + rng.uniform(0, span)
            x, y, _ = k.road.pos(d, side * rng.uniform(6.56, 12.42))
            base = k.height_at(x, y)
            angle = k.s[k.road.index(d)]["h"]
            size = rng.uniform(0.57, 1.1)
            crown(
                x,
                y,
                base + 0.24 * size,
                1.43 * size,
                1.14 * size,
                0.75 * size,
                lin(rng.choice([0x495B2B, 0x5B6A29, 0x526636])),
            )
            for _ in range(7):
                a = rng.uniform(-1.05, 1.05)
                bloom(
                    x + size * a,
                    y - 0.65 * size * side,
                    base + size * (0.83 - 0.21 * a * a + rng.uniform(-0.16, 0.06)),
                    angle + (math.pi if side < 0 else 0),
                    0.109 * size,
                )


def sea(k):
    """Sea and a handful of white sails beyond the eastern headland."""
    # Use the skyline material so the front of the sea stays blue at
    # long range. Blend the far edge into the sky in the vertex colours.
    art = Painted(k, "peaks")
    shallow, channel, far = map(lin, (0x568F99, 0x3A6C84, 0xCBCECA))

    # Let the outer edge follow the viewing distance across the whole bay.
    def point(radius, angle):
        return (6895 + math.cos(angle) * radius, 669 + math.sin(angle) * radius, 0)

    for i in range(64):
        a, b = math.tau * i / 64, math.tau * (i + 1) / 64
        art.face(
            (point(0, 0), point(972, a), point(972, b)), (shallow, shallow, shallow)
        )
        for near, outer, ca, cb in (
            (972, 1760, shallow, channel),
            (1760, 5860, channel, far),
        ):
            art.face(
                (point(near, a), point(outer, a), point(outer, b), point(near, b)),
                (ca, cb, cb, ca),
            )
    shine = lin(0xC6DBDB)
    for i in range(413):
        x, y = k.rng.uniform(6030, 8900), k.rng.uniform(-2610, -244)
        u = k.rng.uniform(5, 36)
        art.face(
            (
                (x - u, y - 1.4, 0.55),
                (x + u, y + 1.41, 0.55),
                (x + u * 0.17, y + 4.6, 0.55),
            ),
            (channel, shine, shine),
        )
    for x, y in [(6830, -603), (6870, -510), (7110, -789), (7430, -870), (7560, -910)]:
        for side in (-1, 1):
            corners = [
                (x + side, y, 3),
                (x + side * 13, y, 3),
                (x + side, y, 30 if side > 0 else 23),
            ]
            if side > 0:
                corners.reverse()
            art.face(corners, (lin(0xF5F1D9),) * 3)
        art.box((x, y, 0.05), (27, 6.5, 2.98), 0, lin(0x2E4F65))
        beam(art, (x, y, 2.79), (x, y, 30), 0.5, lin(0x446272))


def pasture(k, art):
    # Hedges follow the folds of the fields rather than the kerb.
    hedge = lin(0x42562C)
    for start in range(6430, 8240, 137):
        prev = None
        for j in range(29):
            d = min(8310, start + j * 2.95)
            x, y, _ = k.road.pos(d, -11 - j * 16.5)
            z = k.height_at(x, y)
            if z < 5:
                break
            if prev:
                beam(art, prev, (x, y, z + 0.31), 1.94, hedge)
            prev = (x, y, z + 0.31)
    for v in [87, 152, 281, 429, 510]:
        prev = None
        for d in range(6460, 8280, 15):
            x, y, _ = k.road.pos(d, -v - 13 * math.sin(d / 75))
            z = k.height_at(x, y)
            if z < 4:
                prev = None
                continue
            if prev:
                beam(art, prev, (x, y, z + 0.22), 2.51, hedge)
            prev = (x, y, z + 0.22)
    for d, lane in [
        (6530, -53),
        (6860, -95),
        (7175, -125),
        (7490, -105),
        (7740, -112),
        (7900, -77),
        (8120, -152),
        (8220, -116),
    ]:
        x, y, _ = k.road.pos(d, lane)
        z = k.height_at(x, y)
        angle = k.s[k.road.index(d)]["h"] + 0.19
        art.box((x, y, z - 4.5), (15, 7.6, 9.9), angle, lin(0xE3DDC9))
        art.roof((x, y, z + 5.4), 15.2, 7.89, 3.64, angle, lin(0x42484D))
        for i in range(12):
            u = x + 12 + 4 * math.sin(i * 2.47)
            v = y + i * 2.8
            base = k.height_at(u, v)
            height = k.rng.uniform(7, 17)
            for j in range(3):
                art.tube(
                    (u, v, base - 1 + height * j * 0.23),
                    3.84 - 0.71 * j,
                    0.12,
                    height * 0.6,
                    lin(0x253E33),
                    lin(0x455836),
                    7,
                )


def add(k, art):
    lower_lanes(k, art)
    summit(k)
    field_edges(k, art)
    grazing(k, art)
    tussocks(k, art)
    isleofman_railway.crossing(k, art)
    isleofman_railway.footbridge(k, art)
    isleofman_descent.add(k, art)
    pasture(k, art)
    sea(k)
