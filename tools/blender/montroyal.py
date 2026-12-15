"""Autumn repeats up Montréal's Camillien-Houde, the lake, cross and stone lookout."""

import itertools
import math
from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

UV = ((0, 0), (1, 0), (1, 1), (0, 1))

IRON = lin(0x364043)
STEEL = lin(0xADB6B6)
LIME = lin(0xC6B9A2)
COPING = lin(0xE4D9BC)
BARK = lin(0x61412D)
GOLD = lin(0xF9B134)
LAMP = lin(0xFFF6D0)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(d, length))
        # Repeated efforts up the same mountain, with a descent between visits to the park plateau.
        wave = (1 - math.cos(2 * math.pi * (d + 2550) / 6120)) * 0.5
        stage = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        return 68 + 124 * wave + 40 * smooth(22000, 24560, d) + stage * 0.0015

    def heading(d):
        main = -math.radians(40) * math.sin(d / 60) * math.cos(d / 162 + 1)
        return main + 2.71 * (smooth(4390, 4520, d) - smooth(4690, 4860, d))

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
    return rows, stages, length, mean, 0.067


def road(r, st, length, col, bc):
    """One repeatable strip. Duplicate the UV seam only every 32 metres."""
    b = bc.Builder("RoyalRidge", "terrain")
    b.colours = []
    b.uvs = []
    lanes = (-6.55, -5.65, -3.9, -2, 0, 2, 3.9, 5.65, 6.55)
    for i, p in enumerate(r.s[:-1]):
        for lft, rt in itertools.pairwise(lanes):
            v0 = p["d"] % 32 / 32
            for j, y in ((i, lft), (i + 1, lft), (i + 1, rt), (i, rt)):
                d = r.s[j]["d"]
                # Darker margins below the canopy. Break the long repeat.
                c = 202 + 29 * sin(0.104 * d - 0.49 * y) + 13 * sin(0.28 * d + 0.76 * y)
                if 12920 < d < 13186 or 24473 < d < 24700:
                    c = 241 + 8 * cos(0.21 * d + 0.47 * y)
                if abs(y) > 5.3:
                    c -= 21
                b.colours.append(lin(int(c) * 0x010101))
                b.uvs.append((0.5 - y / 13.1, v0 + (j - i) * 0.125))
            b.quad(r.at(i, lft, 0.027), r.at(i + 1, lft, 0.027), r.at(i + 1, rt, 0.027), r.at(i, rt, 0.027))
    b.build(col)


def land(r, col, theme, bc):
    """A low woodland floor with open shelves above the city and around the pond."""
    b = bc.Builder("Mountain slopes", "terrain")
    b.colours = []

    def fall(d, u):
        if u > 0:
            if 12820 < d < 13260:
                shore = 0.54 * max(0, u - 6.6)
                return -0.19 - shore * smooth(12866, 13000, d) * (1 - smooth(13154, 13221, d))
            if 24320 < d < 24910:
                # Grade into the masonry from both sides. Stone extends
                # from the verge to the lowest return at the balusters.
                floor = 11 + 6.5 * smooth(24400, 24544, d) * (1 - smooth(24616, 24730, d))
                return -0.126 - 0.89 * max(0, u - floor)
            if 4470 < d < 4700:
                return -0.12 - max(0, u - 10.8) * 0.86
            return -0.17 + max(0, u - 7) * (0.07 * sin(0.004 * d) - 0.18)
        if 24380 < d < 24840:
            return -0.235
        if 18510 < d < 18830:
            return -0.22 + max(0, -u - 37) * 0.23
        if 7990 < d < 8490:
            # The upper landing continues onto a ledge at the head of the stairs.
            bank = max(0, -u - 12.32)
            flank = bank * (0.22 + 0.28 * smooth(8212, 8256, d))
            ledge = min(17.91, max(0, bank - 1.1) * 1.31)
            shoulder = smooth(8154, 8200, d) * (1 - smooth(8226, 8276, d))
            return -0.16 + flank + (ledge - flank) * shoulder
        return -0.14 + max(0, -u - 7) * (0.14 * cos(0.009 * d) + 0.24)

    def pt(i, v):
        p = r.s[i]
        x, y, z = r.at(i, v)
        return (x, y, z + fall(p["d"], v))

    def sample(x, y):
        _, j, _ = r.tree.find((x, y, 0))
        p = r.s[j]
        return p["z"] + fall(p["d"], (y - p["y"]) * cos(p["h"]) - (x - p["x"]) * sin(p["h"]))

    for i in range(0, len(r.s) - 2, 2):
        d = r.s[i]["d"]
        # At both hairpins the far edge falls away under the opposite carriageway.
        w = 18 if 4070 < d < 5110 else 47
        left = (6, 7.3, 11, 16, 22, 34, w) if 24290 < d < 24934 else (6, 11, w)
        right = (-w, -30, -26, -21, -15, -12.36, -11, -6) if 8110 < d < 8300 else (-w, -11, -6)
        edges = right + left
        for a, e in itertools.pairwise(edges):
            face = (pt(i, a), pt(i + 2, a), pt(i + 2, e), pt(i, e))
            b.quad(*face)
            for x, y, z in face:
                v = int(14 * sin(x * 0.107 + y * 0.03) + 11 * cos(y * 0.061 - x * 0.071))
                c = (109 + v, 116 + v, 65 + v) if abs((a + e) / 2) > 9 else (142 + v, 127 + v, 67 + v)
                b.colours.append(lin(c[0] * 65536 + c[1] * 256 + c[2]))
    b.build(col)
    return None, sample


def orient(a, angle, x=0, y=0, z=0):
    cs, sn = cos(angle), sin(angle)
    return lambda u, v, w=0: a(x + u * cs - v * sn, y + u * sn + v * cs, z + w)


def plate(k, n, points):
    """Four columns of custom artwork in montroyal-paint.ts."""
    u = n % 4 / 4
    v = 1 - (1 + n // 4) / 4
    picture(
        k.labels,
        points,
        ((u + 0.003, v + 0.003), (u + 0.247, v + 0.003), (u + 0.247, v + 0.247), (u + 0.003, v + 0.247)),
    )


def board(k, b, d, off, tile, w, h, base=1.64):
    a, yaw = site(k, d, off)
    for y in (-0.27 * w, 0.27 * w) if w > 1.65 else (0,):
        b.box(a(0.07, y, -0.35), (0.08, 0.08, base + h + 0.29), yaw, STEEL)
    plate(k, tile, (a(0, w / 2, base), a(0, -w / 2, base), a(0, -w / 2, base + h), a(0, w / 2, base + h)))


def bench(b, a, h):
    for y in (-0.83, 0.83):
        b.box(a(0, y, 0), (0.47, 0.07, 0.42), h, IRON)
        beam(b, a(0.17, y, 0.25), a(0.29, y, 0.93), 0.064, 0.061, IRON)
    for j in range(4):
        b.box(a(-0.21 + 0.132 * j, 0, 0.41), (0.115, 2.13, 0.05), h, BARK)
    for z in (0.59, 0.74, 0.89):
        b.box(a(0.15 + 0.114 * (z - 0.54), 0, z), (0.056, 2.13, 0.116), h, BARK)


def lamp(b, a):
    for z, r, t, h, c in (
        (0, 0.19, 0.14, 0.55, IRON),
        (0.55, 0.094, 0.055, 3, IRON),
        (3.49, 0.075, 0.23, 0.21, IRON),
        (3.69, 0.18, 0.32, 0.35, LAMP),
        (4.04, 0.32, 0.12, 0.24, LAMP),
        (4.28, 0.15, 0.025, 0.16, IRON),
    ):
        b.tube(a(0, 0, z), r, t, h, c, c, 8, c)


def sapling(k, a, width, height, n, angle):
    x, y, _z = a(0, 0)
    if k.road.tree.find((x, y, 0))[2] < width + 4.8:
        return
    u = n / 3
    uv = ((u + 0.003, 0.003), (u + 0.330, 0.003), (u + 0.330, 0.993), (u + 0.003, 0.993))
    for h in (angle + 0.22 * sin(x * 0.43), angle + pi / 2 + 0.18 * cos(x * 0.31)):
        w = width * cos(h)
        v = width * sin(h)
        picture(k.trees, (a(-w, -v, -0.3), a(w, v, -0.3), a(w, v, height), a(-w, -v, height)), uv)


def fork(b, p, q, r, t, colour):
    # Unequal radii and three bands of bark keep the stem rounded in profile.
    def ring(point, rad, j):
        theta = tau * j / 7
        return point[0] + rad * cos(theta), point[1] + rad * sin(theta), point[2]

    for j in range(7):
        shade = (0.68, 0.92, 0.81, 1, 0.79, 0.91, 0.73)[j]
        tone = tuple(v * shade for v in colour[:3]) + (1,)
        b.face(
            (ring(p, r, j), ring(p, r, j + 1), ring(q, t, j + 1), ring(q, t, j)), (tone, tone, colour, colour)
        )


def hardwood(k, b, a, size, n):
    """A crooked three-way fork below a crown of overlapping sprays."""
    rng = k.rng
    colour = lin((0x674331, 0xB7AB8F, 0x574031)[n])
    lean = rng.uniform(-1, 1)
    joint = a(lean, 0.33, size * 4.2)
    fork(b, a(0, 0, -0.7), joint, 0.358 * size, 0.223 * size, colour)
    for q in range(3):
        h = q * 2.09 + lean
        x = cos(h) * size
        y = sin(h) * size
        p = a(lean + 2.28 * x, 0.33 + 2.28 * y, 6.14 * size)
        tip = a(lean + 4.3 * x, 0.33 + 4.3 * y, 8.52 * size)
        fork(b, joint, p, 0.22 * size, 0.13 * size, colour)
        fork(b, p, tip, 0.137 * size, 0.061 * size, colour)
        fork(b, p, a(lean + 1.91 * x, 0.33 + 2.31 * y, 10.14 * size), 0.116 * size, 0.053 * size, colour)
        for angle in (h + 0.26, h + 1.9):
            ax = 4.61 * size * cos(angle)
            ay = 4.61 * size * sin(angle)
            mid = orient(a, 0, lean + 3.67 * x, 0.33 + 3.67 * y, (5.62 + q * 0.57) * size)
            plate(
                k,
                12 + n,
                (
                    mid(-ax, -ay),
                    mid(ax, ay),
                    mid(ax * 0.88, ay * 0.88, 8.64 * size),
                    mid(-ax * 0.88, -ay * 0.88, 8.64 * size),
                ),
            )


def forest(k, b):
    r = k.road
    for d in range(-60, 25644, 11):
        for s in (-1, 1):
            if s > 0 and (4480 < d < 4710 or 12886 < d < 13236 or 24320 < d < 24890):
                continue
            if s < 0 and (18524 < d < 18784 or 24432 < d < 24696):
                continue
            for row in (0, 1, 2):
                if 4130 < d < 4365 and row > 0:
                    continue
                if row == 2 and 3900 < d < 5290:
                    continue
                off = s * k.rng.uniform(*((12, 17), (20, 28), (30, 39))[row])
                if s == -1 and 8010 < d < 8430 and abs(off) < 20:
                    continue
                a, h = site(k, d + k.rng.uniform(-4.8, 4.8), off)
                x, y, z = a(0, 0)
                if 3900 < d < 5290 and not r.clear_of_road(x, y, 13, r.index(d), 24):
                    continue
                if s > 0 and (12820 < d < 13260 or 4470 < d < 4700 or 24320 < d < 24910):
                    continue
                base = orient(a, 0, 0, 0, k.height_at(x, y) - z - 0.3)
                n = k.rng.randrange(3)
                width = k.rng.uniform(5.3, 7.95)
                height = k.rng.uniform(13, 21)
                if not row and s < 0 and 4544 < d < 4666:
                    continue
                if row or not any(start < d < end for start, end in ((-70, 270), (7970, 8510), (18552, 18778))):
                    sapling(k, base, width, height, n, h + 0.42)
    # Deliberately place the closest trunks along, rather than across, the views.
    for start, end in ((-22, 235), (4260, 4395), (8020, 8440), (12815, 12986), (18550, 18765), (24360, 24492)):
        for d in range(start, end, 16):
            for s in (-1, 1):
                if s < 0 and 18500 < d < 18800 or s > 0 and 12900 < d < 13200:
                    continue
                if s < 0 and 8170 < d < 8290:
                    continue
                if s > 0 and 24468 < d < 24505:
                    continue
                a, h = site(k, d, s * (12.7 if s < 0 and 8000 < d < 8500 else 9.23))
                hardwood(k, b, a, k.rng.uniform(0.91, 1.36), k.rng.randrange(3))


def road_details(k, b):
    r = k.road
    for d in (87, 4426, *range(0, 25495, 132)):
        if 8000 < d < 8480 or 24410 < d < 24740:
            continue
        for sign in (1, -1):
            # Stencil aligned with the painted lane and the local grade.
            plate(
                k,
                5,
                [
                    r.pos(d + u * sign, (4.63 + v) * -sign, 0.055)
                    for u, v in ((0, -0.58), (0, 0.58), (3.3, 0.58), (3.3, -0.58))
                ],
            )
    for d in list(range(-30, 550, 9)) + list(range(4298, 4500, 13)):
        for sign in (-1, 1):
            a, h = site(k, d, sign * 5.62)
            b.box(a(0, 0, 0.029), (0.29, 0.34, 0.089), h, IRON)
            b.tube(a(0, 0, 0.11), 0.058, 0.046, 0.74, STEEL, COPING, 6, COPING)
            b.box(a(-0.058, 0, 0.66), (0.014, 0.14, 0.13), h, LAMP)
    for d in list(range(18, 535, 42)) + list(range(4254, 4540, 46)):
        a, h = site(k, d, -6.91)
        b.tube(a(0, 0, -0.42), 0.11, 0.061, 8, STEEL, IRON, 7)
        prev = a(0, 0, 7.4)
        for y, z in ((0.33, 8.2), (1.13, 8.67), (2.58, 8.69)):
            beam(b, prev, a(0, y, z), 0.081, 0.085, IRON)
            prev = a(0, y, z)
        b.box(a(0, 2.84, 8.55), (0.38, 0.9, 0.16), h, IRON)
        b.box(a(0, 2.84, 8.52), (0.31, 0.82, 0.055), h, LAMP)
    for d, off, tile, w, h, base in (
        (96, -6.87, 0, 3.6, 1.67, 1.37),
        (129, 7, 4, 1.48, 1.48, 1.4),
        (4384, -6.91, 6, 1.46, 1.46, 1.22),
        (4437, -6.95, 1, 1.55, 1.55, 1.43),
        (4565, -7, 7, 2.99, 1.47, 1.62),
        (8225, -6.77, 2, 1.19, 2.69, 0.08),
        (13048, -6.89, 3, 3.54, 1.64, 1.39),
        (18672, -6.91, 8, 1.15, 2.62, 0.1),
        (24532, -6.88, 9, 1.45, 2.61, 0.13),
    ):
        board(k, b, d, off, tile, w, h, base)
    for d in (4449, 4463, 4477, 4491):
        board(k, b, d, -7.05, 10, 1.08, 1.48)
    # A short dark wall in the shade and a layered limestone face cut by a dyke.
    for sign in (-1, 1):
        for d in range(4368, 4516, 4):
            p, q = site(k, d, sign * 7.46)[0], site(k, d + 4, sign * 7.46)[0]
            for z, w, y, c in (
                (0.16, 0.43, 0.74, lin(0x797874)),
                (0.54, 0.37, 0.29, lin(0x96918A)),
                (0.83, 0.24, 0.55, lin(0xBCBBAC)),
                (1.16, 0.24, 0.11, lin(0xD5D1BA)),
            ):
                beam(b, p(0, 0, z), q(0, 0, z), w, y, c)
            for z in (1.22, 2.9):
                beam(b, p(0, 0, z), q(0, 0, z), 0.052, 0.063, STEEL)
            beam(b, p(0, 0, 1.14), p(0, 0, 3), 0.081, 0.081, IRON)
            plate(k, 11, (p(0, 0, 1.2), q(0, 0, 1.2), q(0, 0, 2.92), p(0, 0, 2.92)))

        # The beds follow the cut around the bend. Jagged ledges catch the sun.
        def seam(d, t, sign=sign):
            z = 2 + smooth(4372, 4420, d) * smooth(0, 72, 4522 - d) * (6.7 + 1.25 * sin(d * 0.152))
            if sign == 1:
                z *= 0.72
            return r.pos(
                d, sign * (8.48 + 2.1 * t + 0.68 * cos(d * 1.33 + 2 * t)), -0.5 + (z + 0.59 * sin(d * 0.72)) * t
            )

        for d in range(4372, 4512, 2):
            for i in range(10):
                t = i / 10
                colour = (0x6D6762, 0x858587, 0x595B5D, 0x96908B, 0x767673)[(i + int(sin(0.37 * d) * 2)) % 5]
                if d - 4 * t < 4424 + t * 4 and d - 4 * t > 4418:
                    colour = 0x724C36
                if sign > 0:
                    colour = (0x514B46, 0x686459, 0x697166)[(d // 2 + i) % 3]
                ps = (seam(d, t), seam(d + 2, t), seam(d + 2, t + 0.1), seam(d, t + 0.1))
                b.face(ps, (lin(0x383839), lin(colour), lin(colour), lin(colour)))
                if i in (1, 3, 6, 8):
                    beam(b, ps[2], ps[3], 0.28, 0.053, lin(0xA29F98))
    for start, end in (
        (352, 984),
        (4156, 4368),
        (4516, 4584),
        (4650, 4862),
        (8650, 8890),
        (15150, 15710),
        (21224, 21912),
    ):
        for d in range(start, end, 6):
            a, h = site(k, d, 6.65)
            b.box(a(0, 0, -0.33), (0.11, 0.24, 1.09), h, IRON)
            beam(b, a(0, 0, 0.7), r.pos(d + 6, 6.65, 0.7), 0.122, 0.298, STEEL)


def east_landing(k, b):
    # Pavers, slatted seats and three rails at the smaller belvedere.
    a, h = site(k, 4616)
    for base, n, height in ((-18, 18, -0.41), (0, 24, 0.65)):
        b.box(a(base + n / 2, 13, height - 5.25), (n, 11.4, 5.25), h, LIME)
        for j in range(base, base + n, 2):
            for m in range(3):
                beam(
                    b,
                    a(j, 18.61, height + 0.48 + m * 0.31),
                    a(j + 2, 18.61, height + 0.48 + m * 0.31),
                    0.056,
                    0.065,
                    IRON,
                )
            b.box(a(j, 18.61, height), (0.097, 0.097, 1.18), h, IRON)
            b.box(a(j + 1, 13, height), (0.066, 11.4, 0.03), h, STEEL)
        for y in (8, 9, 17, 18):
            b.box(a(base + n / 2, y, height), (n, 0.04, 0.035), h, IRON)
        bench(b, orient(a, pi / 2, base + n * 0.69, 15.89, height), h + pi / 2)
        b.box(a(base + n * 0.31, 16.64, height), (1.46, 1.46, 0.85), h, lin(0xA57D4C))
        sapling(k, orient(a, 0, base + n * 0.31, 16.64, height + 0.81), 2.65, 6.31, 0, 0.13)
    for j in range(5):
        b.box(a(-1.62 + 0.34 * j, 12.37, -1.3), (0.36, 8.72, 1.11 + 0.203 * j), h, COPING)
    for j in range(26):
        u = j * 1.64 - 18
        y = 9.98 if u < 0 else 10.74
        top = -0.41 if u < 0 else 0.65
        b.box(a(u, 7.39, top - 0.54), (1.63, 0.32, 0.63), h, lin(0x948475))
        beam(b, a(u, y, top + 0.014), a(u, 18.36, top + 0.014), 0.071, 0.04, lin(0x82796A))
    for x, y, c in ((6, 17.88, 0xC02E28), (7, 17.92, 0x2A6484), (-6, 17.88, 0x754580)):
        sightseeing(b, orient(a, 0, x, y, 0.655 if x > 0 else -0.411), h, c, x > 6, x < 7)
    # The east view looks past the grid of roofs to the oval stadium.
    p, hd = site(k, 4640, 123)
    p = orient(p, 0, 0, 0, -1.3)
    for j in range(52):
        t = tau * j / 52
        e = tau * (j + 1) / 52

        def oval(v, z, r=1):
            return p(19 * cos(v) * r, 15 * sin(v) * r, z + 0.36 * cos(2 * v))

        b.face((oval(t, -2), oval(e, -2), oval(e, 4.7, 1.09), oval(t, 4.7, 1.09)), (IRON, IRON, STEEL, STEEL))
        beam(b, oval(t, -1), oval(t, 4.7, 1.09), 0.73, 0.56, COPING)
        beam(b, oval(t, 4.7, 1.09), oval(e, 4.7, 1.09), 0.56, 0.41, LAMP)
        b.face((oval(t, 4.7, 1.09), oval(e, 4.7, 1.09), p(0, 0, 5)), (STEEL, STEEL, LAMP))
    for i in range(10):

        def mast(t, s):
            return p(-17 + 0.084 * t * t, s * (3.44 - 0.183 * t), t * 2.36)

        lo, hi = mast(i, 0), mast(i + 1, 0)
        beam(b, lo, hi, 6.52 - i * 0.36, 4.1 - i * 0.29, STEEL)
        for side in (1, -1):
            beam(b, mast(i, side), mast(i + 1, side), 0.48, 0.86, LAMP)
    for x in (-1, 3, 6, 9, 12):
        beam(b, mast(10, 0), p(x, 0, 5), 0.123, 0.123, COPING)
    # Montréal's east end forms a continuous lower shelf beneath the stadium.
    # Staggered streets are visible beyond the lip of the first lookout.
    for j in range(-24, 25):
        x = j * 4.84
        # Recede as the earlier leg of the switchback comes around below.
        shift = max(0, x) * 0.66
        b.box(p(x, 15 + shift, -52), (4.87, 86, 41), hd, lin(0x7E7564))
    b.tube(p(0, 0, -20), 17.43, 15.83, 18.39, IRON, STEEL, 32, STEEL)
    for i in range(-22, 24):
        ht = k.rng.uniform(2, 7)
        for row in range(3):
            x = i * 4.85 - 1.35 * row
            y = -22.4 + 35.3 * row + max(x, 0) * 0.66
            if abs(x) < 22 and -17 < y < 29:
                continue
            colour = lin((0xAAA19B, 0x7C7874, 0x977250, 0xBD9D7A, 0x927A68)[(i + row) % 5])
            z = ht - 6.95 + 1.21 * row + 1.62 * cos(i + 3.76 * row)
            b.box(p(x, y, -26), (4.76, 7.35, z + 26), hd, colour)
            b.box(p(x, y, z), (4.95, 7.58, 0.39), hd, COPING)
            for j in range(4):
                b.box(p(x, y - 3.81, z - 1.28 - j * 1.56), (4, 0.26, 0.73), hd, IRON if (j + i) % 3 else STEEL)
    for i in range(-36, 38):
        x = i * 4.25
        y = 69 + 8 * sin(i * 0.31) + max(x, 0) * 0.45
        ht = 13 + 2.8 * cos(i)
        b.box(p(x, y, -33), (4.39, 7, 24), hd, lin(0x64654C))
        sapling(k, orient(p, 0, x, y, -14), 6.41, ht, i % 3, hd + 0.39)


def olmsted(k, b):
    r = k.road
    for d in range(7960, 8500, 4):
        plate(k, 15, [r.pos(d + u, y, 0.142) for u, y in ((0, -6.92), (0, -12.11), (4, -12.11), (4, -6.92))])
        for y, w, z, c in (
            (-9.58, 5.45, 0.117, 0xCCB996),
            (-6.88, 0.37, 0.123, 0x906C38),
            (-12.2, 0.27, 0.13, 0x99703C),
        ):
            b.face(
                [r.pos(d + u, y + v, z) for u, v in ((0, -w / 2), (4, -w / 2), (4, w / 2), (0, w / 2))],
                (lin(c),) * 4,
            )
        for j in range(8):
            y = k.rng.choice((-7.33, -11.8)) + k.rng.uniform(-0.86, 0.86)
            a, h = site(k, d + k.rng.uniform(0, 4), y)
            b.face(
                (a(-0.12, 0, 0.144), a(0, -0.12, 0.149), a(0.18, 0.077, 0.16)),
                (lin(k.rng.choice((0xB96627, 0xFFE78D, 0xA63B17))),) * 3,
            )
        if d % 52 == 0:
            a, h = site(k, d, -12.01)
            lamp(b, orient(a, 0, 0, 0, 0.14))
            bench(b, orient(a, -pi / 2, 2, -0.12, 0.16), h - pi / 2)
    a, h = site(k, 8212, -12)
    for j in range(4):
        side = 1 if j % 2 == 0 else -1
        x = 0 if side == 1 else 8.64
        y = -2.5 - 3.3 * j
        z = 0.77 + 4.24 * j
        b.box(a(x, y, z - 0.38), (2.61, 4.95, 0.38), h, BARK)
        for i in range(24):
            u = x + side * i * 0.36
            b.box(a(u, y, z + i * 0.177), (0.37, 2.58, 0.178), h, lin(0x997456))
            if i % 4 == 0 or i == 23:
                for v in (y - 1.2, y + 1.2):
                    b.box(a(u, v, z + i * 0.177), (0.079, 0.079, 1.22), h, IRON)
                    if i % 12 == 0:
                        b.box(a(u, v, -2), (0.21, 0.21, z + i * 0.177 + 2), h, BARK)
        for v in (y - 1.2, y + 1.2):
            for dz in (0, 1.17):
                beam(b, a(x, v, z + dz), a(x + side * 8.64, v, z + dz + 4.24), 0.11, 0.12, IRON)
            b.box(a(8.64 - x, v, -1), (0.21, 0.21, z + 5.48), h, BARK)
        b.box(a(8.64 - x, y - 1.55, z + 3.85), (2.53, 5.78, 0.39), h, BARK)
        for yr in (y + 1.28, y - 4.34):
            beam(b, a(8.64 - x - 1.2, yr, z + 5.35), a(8.64 - x + 1.2, yr, z + 5.35), 0.084, 0.084, IRON)
        beam(
            b,
            a(8.64 - x + side * 1.19, y + 1.28, z + 5.35),
            a(8.64 - x + side * 1.19, y - 4.34, z + 5.35),
            0.09,
            0.1,
            IRON,
        )
        for yr in (y - 2.6, y - 1.13, y + 0.46):
            b.box(a(8.64 - x + side * 1.19, yr, z + 4.22), (0.083, 0.083, 1.16), h, IRON)
    # Connect the first landing all the way to the carriage track.
    for n in range(4):
        b.box(a(-1.63, -0.17 - 0.39 * n, -0.73), (2.02, 0.42, 1.01 + 0.159 * n), h, lin(0xA69078))
    b.box(a(-0.07, -2.46, -0.65), (2.69, 4.82, 1.38), h, BARK)
    for y in (-0.23, -2.12):
        beam(b, a(-2.73, y, 0.41), a(-2.73, y, 1.36), 0.094, 0.094, IRON)
    beam(b, a(-2.73, -0.23, 1.36), a(-2.73, -2.12, 1.78), 0.098, 0.098, IRON)
    for d in (8192, 8206, 8240, 8263, 8268):
        a, _ = site(k, d, -18)
        x, y, z = a(0, 0)
        hardwood(k, b, orient(a, 0, 0, 0, k.height_at(x, y) - z - 0.32), 1.55, d % 3)


def pavilion(k, b, p, yaw):
    # Four valleys on slender posts. The upper gallery turns the corner
    # in front of the glass, above the five pairs of enamel shutters.
    glass = lin(0x34545D)
    bronze = lin(0xAC7543)
    soffit = lin(0xEEAA53)
    b.box(p(0, 2, -3), (41, 16, 3.59), yaw, LIME)
    b.box(p(0, 2, 0.59), (35.6, 12, 3.12), yaw, glass)
    b.box(p(0, 2, 3.64), (40, 16, 0.31), yaw, COPING)
    b.box(p(0, 2, 3.95), (35.1, 11, 4.55), yaw, glass)
    for j in range(-2, 3):
        x = j * 6.86
        for s in (-1, 1):
            for m, c in enumerate((0xA43016, 0xDB4720, 0xF57620, 0xFFAC28)):
                b.box(p(x + s * (1.18 + 0.39 * m), -4.065, 0.75), (0.43, 0.14, 2.49), yaw, lin(c))
        b.box(p(x, -4.1, 3.24), (2.22, 0.21, 0.14), yaw, LAMP)
    for j in range(-20, 21):
        if j % 5 == 0:
            b.box(p(0.986 * j, -5.84, 3.91), (0.081, 0.12, 1.17), yaw, IRON)
        else:
            b.box(p(0.986 * j, -5.84, 3.93), (0.036, 0.08, 1.11), yaw, IRON)
    b.box(p(0, -5.84, 5.04), (39.65, 0.14, 0.1), yaw, IRON)
    for j in range(-19, 20):
        x = j * 0.92
        peak = 8.41 + 1.73 * abs((x / 4.64) % 2 - 1)
        b.box(p(x, -3.61, 3.96), (0.091, 0.23, peak - 4.26), yaw, STEEL)
        b.box(
            p(x + 0.42, -3.58, 4.06),
            (0.76, 0.12, peak - 4.39),
            yaw,
            lin((0x587578, 0x698881, 0x365F67, 0x497180, 0x35515A)[j % 5]),
        )
    for z in (5.96, 7.38):
        b.box(p(0, -3.69, z), (35.35, 0.16, 0.095), yaw, STEEL)
    for x in (-13.92, -4.64, 4.64, 13.92):
        for y in (-5.6, 9.67):
            b.box(p(x, y, 0.51), (0.38, 0.41, 7.99), yaw, LAMP)
    for j in range(8):
        u = (j - 4) * 4.64
        v = u + 4.64
        z = 10.14 if j % 2 == 0 else 8.41
        q = 18.55 - z
        for y in (-6.69, 10.18):
            beam(b, p(u, y, z), p(v, y, q), 0.25, 0.49, LAMP)
        for dz, c in ((0.22, lin(0x526061)), (-0.2, soffit)):
            b.face((p(u, -6.68, z + dz), p(v, -6.68, q + dz), p(v, 10.2, q + dz), p(u, 10.2, z + dz)), (c,) * 4)
        beam(b, p(u, -6.47, z - 0.34), p(v, -6.47, q - 0.34), 0.54, 0.21, bronze)
        b.face(
            (p(u, -3.49, z - 0.19), p(v, -3.49, q - 0.19), p(v, -3.49, 7.42), p(u, -3.49, 7.42)),
            (soffit, bronze, glass, glass),
        )
    for i in range(6):
        b.box(p(0, -6.2 - i * 0.32, 0.45 - 0.093 * i), (28, 0.34, 0.14), yaw, COPING)
    for x in (-19.25, 19.25):
        lamp(b, orient(p, 0, x, -5.4, 0.62))
        bench(b, orient(p, pi / 2, x * 0.92, -5.35, 0.6), yaw + pi / 2)


def lake(k, b):
    k.B["CastorsWater"] = type(k.B["terrain"])("CastorsWater", "terrain")
    water = Painted(k, "CastorsWater")
    base, h = site(k, 13076, 42)
    a = orient(base, 0, 0, 0, -2.74)
    rocks = lin(0xBEB29D)
    grass = lin(0x969B54)

    def rim(t, scale=1, dz=0):
        r = 1 + 0.071 * sin(t * 4) + 0.035 * cos(7 * t)
        return a(50 * r * cos(t) * scale, 24 * r * sin(t) * scale, dz)

    # Use the nearest course point to stitch the bank down to the fixed water level.
    def back(t):
        x, y, _z = rim(t)
        if sin(t) < -0.05 or cos(t) < -0.76:
            _, i, _ = k.road.tree.find((x, y, 0))
            return k.road.at(i, 6.53, -0.051)
        return rim(t, 2.93, 7.86 + 4 * cos(4 * t))

    # A broad lower bank remains beneath the receding shore through
    # the full camera arc. Keep the whole underlay below the road.
    b.box(a(15, 6, -8), (279, 144, 6.57), h, grass)
    for j in range(120):
        t = j * tau / 120
        v = (j + 1) * tau / 120
        water.face((a(0, 0), rim(t), rim(v)), (lin(0x64959F), lin(0x3C7071), lin(0x3C7071)))
        b.face(
            (rim(t, 1, -0.17), rim(v, 1, -0.17), rim(v, 1, 0.32), rim(t, 1, 0.32)), (IRON, IRON, rocks, rocks)
        )
        b.face((rim(t, 1, 0.32), rim(v, 1, 0.32), rim(v, 1.05, 0.34), rim(t, 1.05, 0.34)), (rocks,) * 4)
        b.face(
            (rim(t, 1.05, 0.34), rim(v, 1.05, 0.34), back(v), back(t)),
            (grass, grass, lin(0x78874A), lin(0x78874A)),
        )
        if sin(t) < -0.08 and j % 11 == 0:
            x, y, z = rim(t, 1.084, 0.43)
            p = lambda u, v, w=0, x=x, y=y, z=z: (x + u, y + v, z + w)
            lamp(b, p)
        if j % 3 == 0 and (0 < sin(t) or cos(t) > 0.72):
            x, y, z = rim(t, 1.87, 2.86)
            off = lambda u, v, w=0, x=x, y=y, z=z: (x + u, y + v, z + w)
            sapling(k, off, 9.8, 17 + 2 * sin(t * 12), j // 3 % 3, 0.23)
    for row in range(2):
        for x in range(-106, 120, 9):
            pos = orient(a, 0, x, 51 + 16 * row + 5 * sin(x), 6 + 3 * row)
            sapling(k, pos, k.rng.uniform(6, 11), k.rng.uniform(16, 26), k.rng.randrange(3), h)
    # Face the terrace back across the water, with the right side receding.
    pavilion(k, b, orient(a, -0.18, 1, 29, 0.33), h - 0.18)
    # Three tilted zinc kiosks occupy a clearing to the east.
    for j in range(3):
        x = 25 + 7.7 * j
        y = 25 - 1.3 * j
        lean = (1.13, -0.64, 0.79)[j]
        pos = orient(a, -0.32, x, y, 1.71)
        for dy in (0, 5.58):
            vs = [
                pos(u, dy, z)
                for u, z in ((-2.85, 0), (2.85, 0), (2.85 + lean, 3.79), (lean, 5.6), (-2.85 + lean, 3.79))
            ]
            b.face(vs[:3] + [vs[4]], (IRON, IRON, STEEL, STEEL))
            b.face(vs[2:], (STEEL,) * 3)
            for m in range(5):
                beam(b, vs[m], vs[(m + 1) % 5], 0.2, 0.16, IRON)
                if dy == 0:
                    beam(
                        b,
                        vs[m],
                        (vs[m][0] - 5.58 * sin(h - 0.32), vs[m][1] + 5.58 * cos(h - 0.32), vs[m][2]),
                        0.19,
                        0.13,
                        IRON,
                    )
            for s in (-1, 0, 1):
                beam(b, pos(s * 1.45, dy, 0.02), pos(s * 1.45 + lean, dy, 3.78), 0.091, 0.09, STEEL)
        for s in (-1, 1):
            for u, v, z1, z2 in ((s * 2.85, s * 2.85 + lean, 0, 3.79), (s * 2.85 + lean, lean, 3.79, 5.6)):
                b.face(
                    (pos(u, 0, z1), pos(u, 5.58, z1), pos(v, 5.58, z2), pos(v, 0, z2)),
                    (IRON, IRON, STEEL, STEEL),
                )
    # Kiosk aprons, a footpath around the near bank and reed clumps.
    for j in range(3):
        b.box(a(25 + j * 7.7, 26 - j * 1.3, -2.21), (8.7, 9.9, 3.94), h - 0.32, rocks)
    for i in range(33, 57):
        t = i * tau / 120
        v = (i + 1) * tau / 120
        b.face(
            (rim(t, 1.05, 0.37), rim(v, 1.05, 0.37), rim(v, 1.14, 0.49), rim(t, 1.14, 0.49)),
            (COPING, COPING, LIME, LIME),
        )
        if i % 6 == 0:
            x, y, z = rim(t, 1.14, 0.49)
            edge = orient(lambda u, v, w, x=x, y=y, z=z: (x + u, y + v, z + w), h + t)
            bench(b, edge, h + t)
    for j in range(120):
        t = j * tau / 120
        if j % 15 > 5 or j in range(7, 48):
            continue
        for m in range(9):
            u = t + 0.008 * m
            y = 0.13 + 0.12 * cos(m * 2)
            beam(b, rim(u, 0.998, -0.07), rim(u, 0.99, y + 0.06 * sin(j)), 0.06, 0.037, lin(0x757A32))
    for j in range(4):
        for i in range(-4, 5):
            x = 46 + j * 1.31
            y = i * 1.33
            b.box(a(x, y, -1), (1.63, 1.48, 1.31 + j * 0.63 + 0.24 * sin(i * 2.72)), h, rocks)
            if abs(i) < 3:
                water.face(
                    (
                        a(x - 0.8, y - 0.7, j * 0.64 + 0.27),
                        a(x - 0.8, y + 0.7, j * 0.64 + 0.27),
                        a(x + 0.78, y + 0.7, j * 0.64 + 0.94),
                        a(x + 0.78, y - 0.7, j * 0.64 + 0.94),
                    ),
                    (LAMP, STEEL, STEEL, LAMP),
                )


def summit(k, b):
    origin, angle = site(k, 18696, -21)
    # Face back along the approach, above the path through the trees.
    a = orient(origin, pi / 2 + 0.18)
    steel = lin(0x8B9497)
    shadow = lin(0x546067)
    for d in range(18562, 18738, 4):
        plate(k, 15, [k.road.pos(d + u, y, 0.081) for u, y in ((0, -6.48), (0, -10), (4, -10), (4, -6.48))])
    for i in range(48):
        t = i * tau / 48
        e = (i + 1) * tau / 48

        def arc(t, r, z):
            return a(cos(t) * r, sin(t) * r, z)

        b.face((arc(t, 5.65, 0.18), arc(t, 10.1, 0.18), arc(e, 10.1, 0.18), arc(e, 5.65, 0.18)), (LIME,) * 4)
        if i % 6 == 0:
            p, q = arc(t, 5.05, 0.25), arc(t + pi / 4, 5.05, 0.25)
            beam(b, p, q, 0.55, 0.78, shadow)
            b.tube(p, 0.58, 0.41, 1.12, shadow, STEEL, 8, STEEL)

            def leg(t, r, z):
                return a(r * cos(t), r * sin(t), z)

            for r1, r2, z1, z2 in ((5.05, 3.11, 1.23, 4.74), (3.11, 1.63, 4.74, 7.12)):
                p, q = leg(t, r1, z1), leg(t, r2, z2)
                beam(b, p, q, 0.245, 0.27, steel)
                beam(b, p, leg(t + pi / 4, r1, z1), 0.171, 0.147, STEEL)
                beam(b, p, leg(t + pi / 4, r2, z2), 0.086, 0.113, shadow)
                beam(b, q, leg(t + pi / 4, r1, z1), 0.086, 0.113, shadow)
                if z1 == 1.23:
                    plate(k, 11, (p, leg(t + pi / 4, r1, z1), leg(t + pi / 4, r2, z2), q))
    b.tube(a(0, 0, -0.33), 5.81, 5.81, 0.58, shadow, STEEL, 8, STEEL)
    for j in range(9):
        walk = a(-10.42 + j * 0.5, -4.8, 0.27)
        b.box(walk, (0.54, 2.51, 0.135), angle + 0.18, LIME)
    b.tube(a(0, 0, 6.84), 2.18, 2.18, 0.37, shadow, STEEL, 8, steel)
    # Square bays on all four faces and open arms with a visible underside.
    for side in (-1, 1):
        for v in (-1, 1):
            beam(b, a(1.22 * side, 1.22 * v, 7.1), a(1.22 * side, 1.22 * v, 31.45), 0.19, 0.164, steel)
        for n in range(10):
            z = 7.1 + 2.435 * n
            for swap in (True, False):
                p = orient(a, pi / 2 if swap else 0, 0, 0, z)
                beam(b, p(-1.22, side * 1.22), p(1.22, side * 1.22), 0.155, 0.118, STEEL)
                if n == 7 and swap:
                    continue
                for s in (-1, 1):
                    beam(b, p(-1.22 * s, side * 1.22), p(1.22 * s, side * 1.22, 2.435), 0.122, 0.11, shadow)
        for z in (24.145, 26.58, 31.45):
            length = 5.32 if z < 30 else 1.23
            beam(b, a(-length, 1.22 * side, z), a(length, 1.22 * side, z), 0.177, 0.18, steel)
        for s in (-1, 1):
            for j in (0, 1):
                x = s * (1.22 + j * 2.05)
                x2 = x + s * 2.05
                p = 1.22 * side
                beam(b, a(x2, p, 24.14), a(x2, p, 26.58), 0.16, 0.17, STEEL)
                beam(b, a(x, p, 24.14), a(x2, p, 26.58), 0.093, 0.106, shadow)
                beam(b, a(x, p, 26.58), a(x2, p, 24.14), 0.093, 0.106, shadow)
                for z in (24.145, 26.58):
                    beam(b, a(x2, p, z), a(x2, -p, z), 0.116, 0.132, steel)
    # Cross-shaped outline. Tiny luminous caps face up and down the path.
    for s in (-1, 1):
        xy = [
            (1.22, 7.2),
            (1.22, 24.145),
            (5.32, 24.145),
            (5.32, 26.58),
            (1.22, 26.58),
            (1.22, 31.45),
            (0, 31.45),
        ]
        for (x, z), (u, v) in itertools.pairwise(xy):
            n = math.ceil(math.hypot(u - x, v - z) / 0.64)
            for i in range(n):
                for t in (-1, 1):
                    b.box(
                        a(s * (x + (u - x) * i / n), t * 1.37, z + (v - z) * i / n - 0.129),
                        (0.244, 0.22, 0.258),
                        angle + 0.18,
                        LAMP,
                    )
    for s in (-1, 1):
        beam(b, a(s * 0.28, 0.45, 7), a(s * 0.28, 0.45, 29), 0.074, 0.074, steel)
    for j in range(52):
        beam(b, a(-0.28, 0.45, 7 + j * 0.43), a(0.28, 0.45, 7 + j * 0.43), 0.057, 0.064, steel)
    for i in range(10):
        pos = orient(a, 0, (-28 if i < 5 else 28), 10 + 9 * (i % 5), -0.27)
        sapling(k, pos, 8, 21 + i % 3, i % 3, 0.22)


def chalet(k, b):
    # Place the long face obliquely so it is visible coming out of the woods.
    o, heading = site(k, 24592, -35)
    h = heading + 0.43
    a = orient(o, 0.43)
    tile = lin(0x685546)
    b.box(a(0, -9, -2), (51.4, 19, 11.78), h, LIME)
    b.box(a(0, -9, 9.36), (55.64, 23.26, 0.51), h, tile)
    b.box(a(0, -9, 9.12), (54.2, 22, 0.26), h, BARK)
    for sign in (-1, 1):
        b.face(
            (
                a(-28, -9 + 12.1 * sign, 9.73),
                a(28, -9 + 12.1 * sign, 9.73),
                a(15, -9, 18.46),
                a(-15, -9, 18.46),
            ),
            (tile, tile, lin(0x987559), tile),
        )
        b.face(
            (a(28 * sign, -21.1, 9.73), a(28 * sign, 3.1, 9.73), a(15 * sign, -9, 18.46)), (BARK, tile, tile)
        )
        for t in range(1, 22):
            s = t / 22
            span = 28 - 13 * s
            beam(
                b,
                a(-span, -9 + 12.1 * sign * (1 - s), 9.76 + 8.73 * s),
                a(span, -9 + 12.1 * sign * (1 - s), 9.76 + 8.73 * s),
                0.098,
                0.08,
                BARK,
            )
        b.box(a(24 * sign, -10, 12), (1.84, 2.23, 3.7), h, LIME)
    for j in range(-3, 4):
        x = j * 6.89
        b.box(a(x, 0.62, 1.24), (4.84, 0.204, 3.71), h, IRON)
        for lane in (-1, 0, 1):
            u = x + lane * 1.52
            b.box(a(u, 0.79, 1.32), (1.4, 0.19, 3.28), h, BARK)
            for shift in (-0.31, 0.31):
                b.box(a(u + shift, 0.91, 2.01), (0.49, 0.068, 2.49), h, lin(0x745039 if lane else 0xDEA054))
        for i in range(16):
            t = i * pi / 16
            q = (i + 1) * pi / 16

            def arch(v, r, y=0.78, x=x):
                return a(x + cos(v) * r, y, 4.84 + sin(v) * r * 0.78)

            b.face((a(x, 0.77, 4.84), arch(t, 2.43), arch(q, 2.43)), (GOLD, IRON, IRON))
            beam(b, arch(t, 2.49), arch(q, 2.49), 0.31, 0.43, COPING if i % 2 else LIME)
            if i % 2 == 0:
                beam(b, a(x, 0.86, 4.84), arch(t, 2.38, 0.86), 0.074, 0.104, BARK)
        for side in (-1, 1):
            b.box(a(x + 2.54 * side, 0.67, 1.13), (0.31, 0.31, 3.79), h, COPING)
            at = x + side * 3.12
            b.box(a(at, 0.69, 5.78), (0.24, 0.36, 3.67), h, BARK)
            beam(b, a(at, 0.69, 6.14), a(at, 2.44, 9.21), 0.21, 0.26, BARK)
        beam(b, a(x, 2.42, 7.94), a(x, 2.42, 9.39), 0.07, 0.071, IRON)
        b.tube(a(x, 2.42, 7.13), 0.33, 0.42, 0.79, LAMP, GOLD, 8, IRON)
    for i in range(9):
        b.box(a(0, 4.84 + 0.44 * i, 0.94 - i * 0.15), (29, 0.51, 0.17), h, COPING)
    b.box(a(0, 2.45, -1.51), (52, 4.25, 2.69), h, LIME)
    for s in (-1, 1):
        for x in (14.9, 20.45):
            b.box(a(x * s, 9, -1), (1.44, 1.44, 1.69), h, LIME)
            b.tube(a(x * s, 9, 0.69), 0.108, 0.063, 11.51, STEEL, LAMP, 8, LAMP)
        for j in range(3):
            x = s * (16.21 + j * 3.36)
            b.box(a(x, 4.84, -0.38), (3.08, 5.7, 0.91), h, lin(0x465025))
            for m in range(23):
                pos = a(x + k.rng.uniform(-1.4, 1.4), k.rng.uniform(2.1, 7.51), 0.47)
                colour = lin((0xE96141, 0xEAAF30, 0xBA427A, 0xFAE493)[(j + m // 5) % 4])
                b.tube(pos, 0.26, 0.13, k.rng.uniform(0.19, 0.58), colour, colour, 5, colour)
            b.tube(a(x, 2.08, 0.48), 0.76, 0.097, 3.55, lin(0x204029), lin(0x43643D), 9)
        for x in (-29, -18, -7, 7, 18, 29):
            sapling(k, orient(a, 0, x, -25, -0.35), 11, 22, k.rng.randrange(3), h)
    # Join the foot of the steps to the curving approach.
    for d in range(24516, 24676, 4):
        for y0, y1 in ((-6.47, -9.73), (-9.73, -15), (-15, -23), (-23, -31), (-31, -43)):
            pale = lin(0xB7AB97)
            b.face(
                [k.road.pos(d + u, y, -0.014) for u, y in ((0, y0), (4, y0), (4, y1), (0, y1))],
                (LIME, LIME, pale, LIME),
            )
        beam(b, k.road.pos(d, -9.73, 0.013), k.road.pos(d + 4, -9.73, 0.013), 0.16, 0.024, COPING)
    for d in (24522, 24542, 24559, 24615, 24631, 24644):
        seat, yaw = site(k, d, -11)
        bench(b, orient(seat, -pi / 2, 0, 0, 0.009), yaw - pi / 2)
        for s in (-1, 1):
            b.tube(seat(1.89 * s, 0, -0.11), 0.39, 0.52, 0.88, lin(0x84472C), lin(0xCB7952), 9, BARK)
            b.tube(seat(1.89 * s, 0, 0.76), 0.47, 0.32, 0.39, lin(0x527025), GOLD, 8, lin(0xD34A2B))


def borders(k, b):
    # Maintain a forest backdrop through the transition from the lawns
    # to the smaller clearings. The distant treeline hides the map edge.
    grass = lin(0x79834A)
    for d, off, depth in ((18696, -21, 5.3), (24592, -35, 4.3), (13076, 42, 9.6)):
        a, h = site(k, d, off)
        s = 1 if off > 0 else -1
        for j in range(-15, 16):
            y = (64 + 6 * sin(2 * j)) * s
            x = j * 8
            if d == 24592:
                b.face(
                    (a(x, -26, -3.5), a(x + 8, -26, -3.5), a(x + 8, s * 76, depth), a(x, s * 76, depth)),
                    (grass, grass, grass, grass),
                )
            for m in (0, 1):
                pos = orient(a, 0, x + m * 3, y + m * s * 9, depth - 3 + 1.5 * m)
                sapling(k, pos, 8.92, k.rng.uniform(16, 27), k.rng.randrange(3), h + 0.28)
    # Restore a wooded rise behind the eastern end of the pond and
    # either side of the summit, well outside the road corridor.
    for d0, d1, side in ((13132, 13291, 1), (18522, 18845, -1), (18435, 18821, 1), (8000, 8510, 1)):
        for d in range(d0, d1, 7):
            height = 0.7 + 1.38 * sin(d * 0.131) + 0.91 * cos(d * 0.061)
            p = k.road.pos
            ground = lin(0x735F39)
            b.face(
                (
                    p(d, side * 23, -21),
                    p(d + 7, side * 23, -21),
                    p(d + 7, side * 57, height),
                    p(d, side * 57, height),
                ),
                (ground, ground, grass, grass),
            )
            a, h = site(k, d, side * 48)
            sapling(k, orient(a, 0, 0, 0, height - 4.87), 10.24, 17 + 3.95 * cos(d * 0.31), d % 3, h)
            sapling(
                k,
                orient(a, 0, 2, side * 8, height - 2.59),
                10.72,
                20 + 5.09 * sin(d * 0.12),
                (d + 1) % 3,
                h + 0.21,
            )
    for start, end in (
        (4030, 4434),
        (4484, 4580),
        (4660, 4740),
        (7990, 8510),
        (13005, 13191),
        (18488, 18596),
        (18737, 18860),
        (24400, 24502),
        (24648, 24882),
    ):
        for d in range(start, end, 12):
            sign = -1 if d < 4484 or 12930 < d < 13200 or 18500 < d < 18900 else 1
            if d < 4484 and d > 4140:
                continue
            a, h = site(k, d, sign * k.rng.uniform(15, 27))
            sapling(
                k, orient(a, 0, 0, 0, -1.45), k.rng.uniform(6, 9), k.rng.uniform(17, 24), k.rng.randrange(3), h
            )
    # Set back the outside edge above the old tram cutting.
    for d in range(4350, 4542, 8):
        a, h = site(k, d, -17.8)
        sapling(k, orient(a, 0, 0, 0, 4.1), 8.41, 17.36, k.rng.randrange(3), h)
    for d in range(18590, 18745, 18):
        a, h = site(k, d, -42)
        sapling(k, a, k.rng.uniform(7, 11), k.rng.uniform(16, 21), k.rng.randrange(3), h)


def sightseeing(b, a, h, colour, light, photograph=False):
    """A visitor holding the viewing rail or framing a photo across town."""
    coat = lin(colour)
    face = lin(0xD69668 if light else 0x885039)
    cloth = lin(0x333948 if light else 0x393932)
    # Two levels of contact shadow and a slightly offset stance.
    for width, height, pigment in ((0.41, 0.007, 0xAB9F8C), (0.26, 0.014, 0x887D70)):
        b.tube(a(0.09, 0.044, height), width, width, 0.006, lin(pigment), lin(pigment), 8, lin(pigment))
    for s in (-1, 1):
        foot = 0.117 * s
        b.box(a(foot, foot, 0.018), (0.16, 0.29, 0.103), h, IRON)
        beam(b, a(foot, foot, 0.073), a(s * 0.097, 0.008, 0.54), 0.13, 0.15, cloth)
        beam(b, a(s * 0.097, 0, 0.5), a(s * 0.087, 0, 0.92), 0.16, 0.18, cloth)
        elbow = a(0.31 * s, 0.28, 1.19 if photograph else 1)
        hand = a(0.106 * s, 0.34, 1.54) if photograph else a(0.195 * s, 0.56, 1.29)
        beam(b, a(0.172 * s, 0.03, 1.39), elbow, 0.14, 0.16, coat)
        beam(b, elbow, hand, 0.14, 0.132, coat)
        b.tube(hand, 0.069, 0.065, 0.094, face, face, 7, face)
    b.tube(a(0, 0, 0.787), 0.22, 0.184, 0.36, cloth, coat, 8)
    b.tube(a(0, 0, 1.14), 0.185, 0.227, 0.277, coat, coat, 9, coat)
    b.tube(a(0, 0, 1.391), 0.113, 0.074, 0.119, face, face, 8)
    b.tube(a(0, 0.038, 1.48), 0.127, 0.144, 0.205, face, face, 9, face)
    b.tube(a(0, 0.038, 1.64), 0.159, 0.119, 0.114, cloth, cloth, 8, cloth)
    b.tube(a(0, 0.038, 1.72), 0.13, 0.035, 0.099, coat, coat, 8, coat)
    b.tube(a(0, 0, 1.375), 0.19, 0.15, 0.117, COPING, COPING, 8, COPING)
    if photograph:
        b.box(a(0, 0.375, 1.532), (0.217, 0.097, 0.138), h, IRON)
        b.box(a(0, 0.464, 1.569), (0.116, 0.142, 0.105), h, STEEL)


def terrace_garden(k, b, a, h, ring):
    # Square ends of the low flight, a circular rose and pots of fall colour.
    for i in range(32):
        t = i * tau / 32
        e = (i + 1) * tau / 32

        def disk(u, r, z):
            return a(r * cos(u), 15.5 + r * sin(u), z + 0.0175 * r * cos(u))

        b.face(
            (disk(t, 0, 0.139), disk(t, 4.84, 0.139), disk(e, 4.84, 0.139)),
            (lin(0x973E28) if i % 2 else lin(0xCA8051),) * 3,
        )
        beam(b, disk(t, 4.88, 0.154), disk(e, 4.88, 0.154), 0.21, 0.032, COPING)
    for i, t in enumerate((0.28, 0.58, 1.24, 2.22, 2.68, 2.86)):
        x, y, z = ring(t, 29.47, 0.045)
        c = orient(
            lambda u, v, w, x=x, y=y, z=z: (x + cos(h) * u - sin(h) * v, y + sin(h) * u + cos(h) * v, z + w), t
        )
        b.box(c(0, 0), (1.88, 3.12, 0.78), h + t, LIME)
        b.box(c(0, 0, 0.73), (2.12, 3.33, 0.2), h + t, COPING)
        b.box(c(0, 0, 0.93), (1.77, 3.05, 0.22), h + t, lin(0x384626))
        for j in range(42):
            u = k.rng.uniform(-0.89, 0.89)
            v = k.rng.uniform(-1.59, 1.59)
            col = lin((0xFFD041, 0xC53254, 0xF06D25, 0xFDC627)[(j // 14 + i) % 4])
            b.tube(c(u, v, 1.09), 0.22, 0.17, 0.17 + k.rng.random() * 0.25, col, col, 5, col)
        if i in (0, 5):
            b.tube(c(0, 0, 1.3), 0.8, 0.07, 3.9, lin(0x234927), lin(0x455D36), 9)
        if i % 2 == 0:
            bench(b, orient(c, pi, -1.33, 3.08, 0), h + t + pi)
    for i in range(5):
        for s in (-1, 1):
            x = s * (36 + i * 6.2)
            p, yaw = site(k, 24580 + x, 20)
            b.box(p(0, 0, -10.18), (8.7, 16.1, 10), yaw, lin(0x818748))
            sapling(k, p, 6.41, 12.29 + 0.8 * i, i % 3, h)
    for d in (24504, 24524, 24538, 24606, 24625, 24641):
        at, _ = site(k, d, -7.57)
        lamp(b, at)

    # The walk across the terrace is clear. Visitors stand at the parapet
    # in small groups separated by the two viewing telescopes.
    for i, (az, coat) in enumerate(
        (
            (0.512, 0x365F6C),
            (0.54, 0xE47812),
            (0.89, 0x9B3444),
            (1.629, 0x1C5142),
            (1.658, 0xBD4836),
            (2.28, 0x574A8B),
            (2.51, 0x3A4F66),
        )
    ):
        x = 34 * cos(az)
        y = 8.37 + 34 * sin(az) + x * x * 0.0021
        sight = orient(a, az - pi / 2, x, y, 0.083 + x * 0.0175)
        sightseeing(b, sight, h + az - pi / 2, coat, i % 2, i in (0, 3, 5))
    for start, end in ((24488, 24521), (24636, 24691)):
        for d in range(start, end, 5):
            p, q = k.road.pos(d, 7.19, 0.02), k.road.pos(d + 5, 7.19, 0.02)
            beam(b, p, q, 0.39, 0.65, LIME)
            for z in (0.51, 0.86):
                beam(b, k.road.pos(d, 7.19, z), k.road.pos(d + 5, 7.19, z), 0.08, 0.091, IRON)
            beam(b, k.road.pos(d, 7.19, 0.02), k.road.pos(d, 7.19, 0.89), 0.13, 0.13, IRON)
    for d in (24491, 24502, 24513, 24524, 24635, 24648, 24660):
        a0, _h0 = site(k, d, 10)
        hardwood(k, b, a0, 0.76 + abs(sin(d)) * 0.39, d % 3)


def terrace(k, b):
    a, h = site(k, 24580)

    def ring(t, r, z=0):
        x = r * cos(t)
        return a(x, 8.37 + r * sin(t) + x * x * 0.0021, 0.076 + z + x * 0.0175)

    for d in range(24528, 24632, 4):
        for y, w, tone in (
            (6.52, 0.38, COPING),
            (6.9, 1.68, LIME),
            (8.58, 2.18, lin(0xB6A894)),
            (10.76, 1.49, LIME),
        ):
            b.face([k.road.pos(d + u, y + v, 0.006) for u, v in ((0, 0), (4, 0), (4, w), (0, w))], (tone,) * 4)
        # Return the exposed edge down the hillside, including the two end faces.
        for x, y, u, v in ((0, 12.25, 4, 12.25), (0, 6.52, 0, 12.25), (4, 12.25, 4, 6.52)):
            b.face(
                [k.road.pos(d + j, q, z) for j, q, z in ((x, y, 0), (u, v, 0), (u, v, -3), (x, y, -3))],
                (LIME, LIME, BARK, BARK),
            )
    for i in range(84):
        t = i * pi / 84
        v = (i + 1) * pi / 84
        for n in range(5):
            r = n * 7.12
            if n == 0:
                b.face((ring(t, 0), ring(t, 7.12), ring(v, 7.12)), (LIME,) * 3)
            else:
                b.face(
                    (ring(t, r), ring(t, r + 7.12), ring(v, r + 7.12), ring(v, r)),
                    (LIME, lin(0xBAB1A1), LIME, LIME),
                )
            beam(b, ring(t, r + 7.1), ring(v, r + 7.1), 0.33, 0.035, COPING)
        if i % 6 == 0:
            beam(b, ring(t, 0), ring(t, 35.5), 0.23, 0.038, COPING)
        for r in (11.65, 18.72, 27.56, 32.83):
            beam(b, ring(t, r), ring(v, r), 0.147, 0.041, lin(0x84746A))
        if i % 2 == 0:
            beam(b, ring(t, 28.5), ring(t, 32.84), 0.055, 0.037, lin(0x9A8778))
        for z, w, vh, c in ((-0.94, 0.97, 2.23, LIME), (0.22, 0.57, 0.18, COPING), (1.21, 0.64, 0.19, COPING)):
            beam(b, ring(t, 35, z), ring(v, 35, z), w, vh, c)
        if i % 7 == 0:
            b.box(ring(t, 35, 0.16), (0.82, 0.82, 1.31), h + t, LIME)
            b.box(ring(t, 35, 1.42), (0.97, 0.97, 0.18), h + t, COPING)
            if i % 14 == 0:
                x, y, z = ring(t, 35, 1.6)
                lamp(b, lambda u, v, w=0, x=x, y=y, z=z: (x + u, y + v, z + w))
        for j in range(3):
            q = t + (v - t) * j / 3
            for z, r1, r2, ht in (
                (0.31, 0.124, 0.172, 0.32),
                (0.63, 0.172, 0.073, 0.27),
                (0.9, 0.073, 0.126, 0.21),
            ):
                b.tube(ring(q, 35, z), r1, r2, ht, LIME, COPING, 6)
    for q in (0.25, 1.79, 2.69):
        b.tube(ring(q, 32), 0.14, 0.097, 1.33, IRON, IRON, 8, STEEL)
        beam(b, ring(q, 31.66, 1.4), ring(q, 32.34, 1.44), 0.39, 0.25, STEEL)
    terrace_garden(k, b, a, h, ring)
    chalet(k, b)


def downtown(k, b):
    a, h = site(k, 24580)
    # A few kilometres compressed in depth. Keep the foothills low enough
    # that the St Lawrence is visible between the separate office towers.
    blue = lin(0x7392AA)
    glazed = lin(0x456175)
    concrete = lin(0xBEBAAC)
    b.box(a(26, 222, -37), (480, 113, 28.44), h, blue)
    b.box(a(35, 110, -54), (391, 142, 23.64), h, lin(0x907D69))
    for n in range(2):

        def ridge(x, n=n):
            y = 277 + n * 42
            ht = sum(
                (10 + j % 2 * 6) * math.exp(-(((x - p) / 24) ** 2)) for j, p in enumerate((-94, 3, 84, 183))
            )
            return a(x, y, ht + 1 + 2.4 * sin(x * 0.036) + 0.38 * sin(x * 0.41) + n * 2)

        for j in range(-610, 612, 5):
            b.face(
                (a(j, 277 + n * 42, -34), a(j + 5, 277 + n * 42, -34), ridge(j + 5), ridge(j)),
                (concrete, concrete, blue, blue),
            )
    # Deck, piers and two high spans, visible in the gap at the east end.
    beam(b, a(-151, 196, -6.24), a(-46, 196, -6.24), 3, 1.67, STEEL)
    for j in range(8):
        x = -146 + j * 12
        b.box(a(x, 196, -32), (1.6, 3, 25.96), h, STEEL)
        beam(b, a(x, 196, -6.24), a(x + 12, 196, -6.24), 2.28, 1.19, STEEL)
        z = 7.4 if j in (2, 4) else 3.32
        beam(b, a(x, 196, -6.24 + z), a(x + 6, 196, -4.49), 0.39, 0.42, IRON)
        beam(b, a(x + 6, 196, -4.49), a(x + 12, 196, -6.24 + z), 0.39, 0.42, IRON)
        beam(b, a(x + 6, 196, -4.49), a(x, 196, -6.24), 0.3, 0.34, STEEL)
        beam(b, a(x + 6, 196, -4.49), a(x + 12, 196, -6.24), 0.3, 0.34, STEEL)
        for m in (0, 12):
            beam(b, a(x + m, 196, -6.24), a(x + m, 196, -6.24 + z), 0.33, 0.34, IRON)
    for j in (2, 4):
        x = -146 + j * 12
        for s in (-1, 1):
            beam(b, a(x, 196 + s * 1.56, -9), a(x, 196 + s * 1.56, 3.79), 0.76, 0.71, concrete)
        beam(b, a(x - 1.2, 196, 3.82), a(x + 1.2, 196, 3.82), 4, 0.52, STEEL)
        for u in range(1, 8):
            for sign in (-1, 1):
                beam(b, a(x + sign * u, 196, 2.43 - u * 0.68), a(x + sign * u, 196, -6.3), 0.125, 0.152, STEEL)
    # Foreground city blocks. The old photograph supplies a narrow belt
    # of windows on the front of each block, never a silhouette in the sky.
    for row in range(4):
        for j in range(-23, 29):
            x = j * 6.4 + row * 2
            y = 64 + 17 * row + 3 * cos(j * 1.5)
            high = -10 + 3.2 * sin(j * 1.1 + row) + k.rng.uniform(-3, 2.47) + 1.07 * row
            if row == 0:
                high += 1
            c = lin(k.rng.choice((0x785F56, 0xAB7954, 0xD2AD78, 0x81756E, 0xD2B598)))
            b.box(a(x, y, -31), (6, 9, high + 31), h, c)
            b.box(a(x + 0.4, y, high), (3.45, 2.6, 0.68), h, STEEL)
            u = k.rng.uniform(0.13, 0.8)
            picture(
                k.windows,
                (
                    a(x - 3, y - 4.56, high - 7.4),
                    a(x + 3, y - 4.56, high - 7.4),
                    a(x + 3, y - 4.56, high),
                    a(x - 3, y - 4.56, high),
                ),
                ((u, 0.302), (u + 0.059, 0.302), (u + 0.059, 0.487), (u, 0.487)),
            )

    # Gaps between the high-rises open onto block roofs and a strip of
    # river. Set back alternating façades to keep both sides visible at speed.
    for i in range(-31, 35):
        x = i * 4.59
        y = 149 + 7 * sin(i * 1.34)
        roof = -4.61 + 1.29 * sin(i * 0.82)
        if i % 4 == 0:
            roof += 3.19
        facade = lin((0x967E65, 0x918883, 0x675D59, 0xD5C6B0, 0xBAA58B)[i % 5])
        b.box(a(x, y, -27), (4.49, 6, roof + 27), h, facade)
        b.box(a(x, y, roof), (4.68, 6.3, 0.32), h, COPING)
        for j in range(4):
            b.box(a(x, y - 3.07, roof - 1.28 * j - 1.18), (4.14, 0.21, 0.67), h, glazed)
    for i in range(-17, 21):
        x = i * 6.61
        y = 81 + (i % 3) * 5
        z = -4.6 + 3.18 * sin(i * 1.85) + 1.8 * cos(i * 0.45)
        body = lin((0x856E5B, 0xBCBAC0, 0x907D76, 0x795345)[i % 4])
        b.box(a(x, y, -21), (5.92, 6.6, 21 + z), h, body)
        for j in range(5):
            b.box(a(x, y - 3.29, z - 1.76 * j - 1.38), (5.53, 0.25, 1), h, glazed if i % 3 else STEEL)
        b.box(a(x, y, z), (6.27, 7, 0.39), h, concrete)
        b.box(a(x - 1, y + 0.4, z + 0.26), (2.18, 3.17, 0.96), h, STEEL)
    for i in range(-46, 40):
        x = i * 5.6
        y = 256 + 6.6 * sin(0.6 * i)
        b.box(a(x, y, -11.4), (5.7, 8, 4.52 + 0.76 * cos(i * 1.5)), h, lin(0xA5A097))
        if i % 2 == 0:
            beam(b, a(x, y - 13, -8.46), a(x + 4.6, y - 13, -8.46), 0.42, 0.27, COPING)

    # Twin KPMG points, McGill College pyramid, cruciform Place Ville
    # Marie, Sun Life, 1000 de La Gauchetière, CIBC and 1250 René-Lévesque.
    for i, (x, y, w, z, c) in enumerate(
        (
            (-36, 133, 8, 7, concrete),
            (-13, 118, 11, 9, glazed),
            (14, 141, 13, 16, STEEL),
            (31, 118, 12, 3, LIME),
            (51, 145, 16, 20, lin(0xB08067)),
            (72, 139, 10, 13, glazed),
            (96, 157, 14, 17, blue),
        )
    ):
        b.box(a(x, y, -30), (w, 9, z + 30), h, c)
        if i == 2:
            b.box(a(x, y, -30), (4.65, 18, z + 30), h, concrete)
            b.box(a(x, y, z), (7.49, 7, 1.46), h, IRON)
            for j in range(-13, z, 2):
                b.box(a(x, y - 9.16, j), (4.3, 0.38, 1.1), h, glazed)
            for dx in (-1, 0, 1):
                b.box(a(x + dx, y - 9.39, -15), (0.24, 0.18, z + 15), h, COPING)
        if i == 4:
            for s in (-1, 1):
                b.box(a(x + 6.97 * s, y - 4, -24), (2.13, 1.74, z + 23.12), h, c)
            b.box(a(x, y, z), (10.38, 7.84, 2.45), h, c)
        if i == 6:
            b.box(a(x - 4.12, y - 2, -23), (5.82, 12, 46), h, glazed)
            for j in range(4):
                b.box(a(x - 6.32 + 1.46 * j, y - 8.06, -15), (0.2, 0.24, 38), h, blue)
            for j in range(-15, 22, 2):
                b.box(a(x - 4.12, y - 8.15, j), (5.65, 0.26, 0.18), h, STEEL)
        if i == 3:
            b.box(a(x, y, z), (10.94, 8.21, 1.16), h, COPING)
            b.box(a(x, y, z + 1.16), (8.63, 7.16, 1.46), h, c)
            for j in range(6):
                b.box(a(x - 5 + j * 2, y - 4.9, -7), (0.64, 0.86, 10), h, COPING)
        if i in (5, 6):
            beam(b, a(x, y, z), a(x, y, z + 9), 0.22, 0.24, IRON)
        if i < 2:
            for dx in (-2.16, 2.16) if not i else (0,):
                half = w / 4 if not i else w / 2
                roof = [a(x + dx + j * half, y + l * 4.45, z) for j, l in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for n in range(4):
                    b.face((roof[n], roof[(n + 1) % 4], a(x + dx, y, z + half)), (c, blue, STEEL))
        for j in range(-15, z, 2):
            b.box(a(x, y - 4.6, j), (w - 0.4, 0.27, 1.04), h, glazed if c != glazed else blue)
        for j in range(-int(w / 2) + 1, int(w / 2), 2):
            b.box(a(x + j, y - 4.81, -16), (0.18, 0.24, z + 16), h, c)
    for m in range(7):
        b.tube(a(3, 88, -10 + 1.23 * m), 5.3, 5.3, 1.24, glazed, STEEL, 18, concrete)
    for j in range(-16, 20):
        pos = orient(a, 0, j * 6.8, 54 + 3 * sin(j * 2.47), -19.5)
        sapling(k, pos, 7.24, 16 + 2.5 * sin(j * 3.3), j % 3, 0.36)


def scenery(k):
    k.B["ParkRoad"] = type(k.B["terrain"])("ParkRoad", "terrain")
    b = Painted(k, "ParkRoad")
    k.trees = pictured(k, "RoyalWoods")
    k.labels = pictured(k, "ParcSigns")
    k.windows = pictured(k, "BelvedereCity")
    forest(k, b)
    road_details(k, b)
    east_landing(k, b)
    olmsted(k, b)
    lake(k, b)
    summit(k, b)
    terrace(k, b)
    downtown(k, b)
    borders(k, b)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 5.65,
    "land": {"mid": 0x939060},
    "sky": [0xFFE6BE, 0xBFD8E4, 0x8EBFDA, 0x5596C4, 0x356DAD],
    "haze": 0xC5CFBF,
    "light": [0xFFE0A9, 1.96],
    "fill": [0xD3E2EB, 0xA89A79],
    "sun_radius": 13,
    "sun_altitude": 0.39,
    "sun_azimuth": -0.68,
}
