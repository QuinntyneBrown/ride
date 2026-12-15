"""Fall aspen groves, mining remains and the Sawatch skyline, in metres along Highway 82."""

import math
import random
from itertools import pairwise

from mathutils import Vector
from worldkit import lin


class Batch:
    def __init__(self, kit, name):
        self.mesh = type(kit.B["terrain"])(name, "terrain")
        self.mesh.colours = []
        self.mesh.uvs = []
        kit.B[name] = self.mesh

    def face(self, points, colour, coordinates=None):
        self.mesh.faces.append(tuple(self.mesh.v(p) for p in points))
        self.mesh.colours.extend([lin(colour)] * len(points))
        self.mesh.uvs.extend(coordinates or [(0.0, 0.0)] * len(points))


def beam(batch, a, b, diameter, tone, sides=7):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    v = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized() * (diameter * 0.5)
    w = axis.cross(v)
    rings = [
        [point + v * math.cos(i * math.tau / sides) + w * math.sin(i * math.tau / sides) for i in range(sides)]
        for point in (a, b)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        batch.face(
            (rings[0][i], rings[0][j], rings[1][j], rings[1][i]),
            shade(tone, 0.87 + 0.15 * math.cos(i * math.tau / sides)),
        )
    batch.face(rings[1], 0x98775D)
    batch.face(tuple(reversed(rings[0])), 0x897159)


def forest(k, trees):
    rng = random.Random(2140)
    # Two crossed planes retain a crown's volume around a hairpin. Ground the trunks independently.
    for d in range(-55, 10030, 7):
        spruce = d > 3650 and (d > 5620 or rng.random() < 0.68)
        for side in (-1, 1):
            for row in range(3 if d < 7200 else 2):
                if d > 8400 and rng.random() < (d - 8400) / 1850:
                    continue
                off = side * (rng.uniform(6.3, 14.0) if row == 0 else rng.uniform(18, 64))
                if side < 0 and d < 4800 and (12 < abs(off) < 31 or 1900 < d < 2580):
                    continue
                if 5050 < d < 5460 and side < 0:
                    continue
                i = k.road.index(d + rng.uniform(-3, 3))
                x, y, _ = k.road.at(i, off)
                if k.road.tree.find((x, y, 0))[2] < 5.8:
                    continue
                z = k.height_at(x, y) - 0.35
                h = rng.uniform(10, 21) if spruce else rng.uniform(8.4, 15)
                w = min(h * (0.32 if spruce else 0.36), k.road.tree.find((x, y, 0))[2] - 2.3)
                u = 0.5 if spruce else 0
                a = k.s[i]["h"] + rng.uniform(-0.42, 0.42)
                for angle in (a + 0.4, a + 1.93):
                    dx = w * math.cos(angle)
                    dy = w * math.sin(angle)
                    trees.face(
                        (
                            (x - dx, y - dy, z),
                            (x + dx, y + dy, z),
                            (x + dx, y + dy, z + h),
                            (x - dx, y - dy, z + h),
                        ),
                        0xFFFFFF,
                        [(u + 0.002, 0), (u + 0.498, 0), (u + 0.498, 1), (u + 0.002, 1)],
                    )


def boulder(batch, centre, r, high, tone, seed):
    x, y, z = centre
    phase = seed * 0.71
    rings = []
    for frac, lift in ((0.83, -0.24), (1, 0.22), (0.72, 0.68), (0.27, 0.96)):
        ring = []
        for i in range(7):
            ang = i * math.tau / 7 + phase
            radius = r * frac * (1 + 0.13 * math.sin(ang * 3 + seed))
            ring.append(
                (
                    x + radius * math.cos(ang),
                    y + radius * 0.82 * math.sin(ang),
                    z + high * (lift + 0.05 * math.sin(ang)),
                )
            )
        if rings:
            for j in range(7):
                batch.face(
                    (rings[-1][j], rings[-1][(j + 1) % 7], ring[(j + 1) % 7], ring[j]),
                    shade(tone, 0.70 + 0.31 * lift + 0.154 * math.cos(j * 0.897 + phase)),
                )
        rings.append(ring)
    batch.face(ring, shade(tone, 1.17))


def shade(tone, light):
    return sum(min(255, round(((tone >> shift) & 255) * light)) << shift for shift in (0, 8, 16))


def spray(trees, c, r, h, colour):
    # Isolate the top of the aspen plate for sprays of leaves. A second frond sits at right angles.
    x, y, z = c
    for a in (0.67, 2.24):
        dx, dy = r * math.cos(a), r * math.sin(a)
        trees.face(
            (
                (x - dx, y - dy, z - h * 0.73),
                (x + dx, y + dy, z - h * 0.73),
                (x + dx, y + dy, z + h),
                (x - dx, y - dy, z + h),
            ),
            colour,
            [(0.012, 0.37), (0.484, 0.37), (0.484, 0.99), (0.012, 0.99)],
        )


def aspens(k, logs, trees):
    rng = random.Random(2693)
    # Slender stems near the road reveal a dark eye and branch scars below the high sprays.
    for start, span in ((-30, 265), (650, 110), (1320, 110), (2100, 205), (3200, 135), (3980, 105)):
        for side in (-1, 1):
            if start == 2100 and side < 0:
                continue
            for i, d in enumerate(range(start, start + span, 8)):
                station = d + rng.uniform(-2, 2)
                off = side * rng.uniform(4.37, 6.34)
                base = Vector(k.road.pos(station, off, -0.86))
                heading = k.s[k.road.index(station)]["h"]
                along = Vector((math.cos(heading), math.sin(heading), 0))
                left = Vector((-along.y, along.x, 0))
                up = Vector((0, 0, 1))
                slope = along * rng.uniform(-0.1, 0.09) + left * rng.uniform(-0.14, 0.14)
                high = rng.uniform(6.2, 9.1)

                def axis(level, base=base, up=up, slope=slope):
                    return base + (up + slope) * level

                beam(logs, axis(1.05), axis(high), 0.215, 0xE3DEC2, 6)
                beam(logs, base, axis(1.14), 0.239, 0x574937, 6)
                for j in range(12):
                    distance = rng.uniform(1.28, 5.6)
                    eye = axis(distance) - along * 0.107
                    # The black chevron left where a branch fell.
                    w = rng.uniform(0.036, 0.093)
                    logs.face(
                        (
                            eye - left * w + up * 0.034,
                            eye + up * (0.037 if j % 2 else 0.004),
                            eye + left * w + up * 0.048,
                            eye - up * rng.uniform(0.005, 0.055),
                        ),
                        0x322F2E,
                    )
                split = rng.uniform(3.6, 5.0)
                tip = axis(high - 0.3) - left * side * rng.uniform(1.6, 3.3) + along * rng.uniform(-1.9, 2.5)
                elbow = (tip + axis(split)) * 0.5 - up * 0.48
                beam(logs, axis(split), elbow, 0.12, 0x4C4433, 5)
                beam(logs, elbow, tip, 0.081, 0x675033, 4)
                branch = elbow + along * 1.5 + up
                beam(logs, elbow, branch, 0.061, 0x57483A, 4)
                # The tree atlas adds many fine twigs around the three-dimensional scaffold.
                amount = rng.uniform(2, 3.2)
                for center in (axis(high), tip, branch):
                    colour = rng.choice((0xEEB315, 0xFFCB1B, 0xE59510, 0xE3B924, 0xF1C127))
                    spray(trees, center, amount * 0.87, amount * 0.67, 0xFFDD9E if i % 4 == 2 else 0xFFF8E1)
                    # Each spray breaks the edge into triangular leaves, some lit from behind.
                    for _ in range(11):
                        o = (
                            center
                            + along * rng.uniform(-0.95, 0.95)
                            + left * rng.uniform(-1.46, 1.46)
                            + up * rng.uniform(-1, 1.1)
                        )
                        w = rng.uniform(0.06, 0.135)
                        logs.face(
                            (o - left * w, o + left * w + along * w, o + up * w * 1.7),
                            shade(colour, rng.uniform(0.86, 1.27)),
                        )
                # Low branches shed small fans of ochre along the verge. Keep the edge stripe legible.
                for _ in range(38):
                    s = station + rng.uniform(-3.75, 3.75)
                    q = rng.uniform(3.67, 4.79)
                    c = Vector(k.road.pos(s, q * side, -0.093))
                    w = rng.uniform(0.042, 0.15)
                    logs.face(
                        (
                            c + left * w,
                            c + along * 0.23 * w + up * 0.021,
                            c - along * 1.62 * w - left * w * 0.58,
                        ),
                        rng.choice((0xC18523, 0xE29110, 0x976123, 0xEAB82D, 0xF4CD51)),
                    )
                if i % 3 == 1:
                    x, y, z = k.road.pos(station + 1.46, 4.98 * side, -0.16)
                    spray(trees, (x, y, z), 0.58, 0.6, rng.choice((0xC69146, 0xA26433, 0xB16445, 0x8E8644)))


def crossing(k, logs, art):
    d = 2198
    heading = k.s[k.road.index(d)]["h"]

    def point(x, y, h):
        return k.road.pos(d + x, -y, h)

    # Two sills and square braces support the narrow crossing over the chute.
    for y in (5.4, 17.9):
        art.box(point(0, y, -2.7), (3.25, 1.28, 2.88), heading, lin(0x736452))
        art.box(point(0, y, 0.18), (3.4, 1.57, 0.16), heading, lin(0xA59B87))
    for x in (-1.02, 1.02):
        art.box(point(x, 11.6, 0.31), (0.23, 14.5, 0.4), heading, lin(0x523A28))
        for q in range(9):
            y = 4.8 + q * 1.72
            art.box(point(x, y, 0.6), (0.15, 0.18, 1.33), heading, lin(0x6B4930))
            art.box(point(x, y, 1.88), (0.16, 0.19, 0.07), heading, lin(0xB59367))
            if q < 8:
                beam(logs, point(x, y, 0.89), point(x, y + 1.72, 1.75), 0.111, 0x69462C, 4)
                beam(logs, point(x, y + 1.72, 0.89), point(x, y, 1.75), 0.111, 0x986637, 4)
        art.box(point(x, 11.65, 1.8), (0.21, 14.35, 0.14), heading, lin(0x9D6F43))
        art.box(point(x, 11.65, 1.93), (0.21, 14.35, 0.035), heading, lin(0xC29B68))
    for n in range(68):
        art.box(
            point(0, 4.56 + n * 0.211, 0.707),
            (2.52, 0.201, 0.102),
            heading,
            lin((0x69472E, 0x8B5935, 0x986F45)[n % 3]),
        )
    for end, step in ((4.6, -1), (18.69, 1)):
        for n in range(4):
            art.box(
                point(0, end + (n + 0.5) * step * 0.27, -0.52),
                (1.65, 0.3, 1.16 - 0.2 * n),
                heading,
                lin(0x75563E),
            )


def river(k, water, logs, trees):
    rng = random.Random(82)
    last = None
    bank = None
    for d in range(-70, 5620, 4):
        off = -16 - 8 * math.sin(d / 130)
        cascade = 1940 < d < 2560
        if cascade:
            off = -10 - 2 * math.sin(d / 55)
        x, y, grade = k.road.pos(d, off)
        z = grade - 1 if cascade else k.height_at(x, y) + 0.57
        width = 3.55 + 0.45 * math.cos(d / 58)

        def sample(a, h, d=d, z=z):
            x, y, _ = k.road.pos(d, a)
            return (x, y, z + h)

        row = [sample(off + w * width, 0.012 * w) for w in (-1, 0, 1)]
        if last:
            for j in (0, 1):
                water.face((last[j], row[j], row[j + 1], last[j + 1]), 0x22595D if j == 0 else 0x37787C)
        last = row
        if cascade:
            # Join the channel to both banks, avoiding a visible gap over the original coarse grid.
            hem = off - width
            rim = [
                sample(-3.63, 0.874),
                sample(-4.96, 0.835),
                sample(off + width - 0.22, -0.03),
                sample(hem + 0.19, -0.07),
                sample(hem - 1.9, 0.86),
                sample(-24, 2.73),
                sample(-41, 7.18),
                sample(-77, 18 + 5 * math.sin(d * 0.1)),
                sample(-91, -30),
            ]
            if bank:
                for j, col in enumerate(
                    (0x846E51, 0xA39277, None, 0x716245, 0x8F843C, 0x3C5041, 0x30453C, 0x40463F)
                ):
                    if col:
                        logs.face(
                            (bank[j], rim[j], rim[j + 1], bank[j + 1]), shade(col, rng.uniform(0.91, 1.08))
                        )
            bank = rim
            if 2070 <= d < 2350:
                for j in range(4):
                    q = rng.choice((-1, 1))
                    offset = off + q * width * rng.uniform(0.79, 1.105)
                    x, y, _ = k.road.pos(d + rng.uniform(-2, 2), offset)
                    size = rng.uniform(0.31, 1.12)
                    boulder(
                        logs,
                        (x, y, z + 0.01),
                        size,
                        size * 0.81,
                        rng.choice((0x776A57, 0x8A8071, 0x68645C, 0x5A5A4A)),
                        j,
                    )
                for j in range(3):
                    c = sample(hem - rng.uniform(1.4, 4.1), rng.uniform(0.67, 1.05))
                    spray(
                        trees,
                        c,
                        rng.uniform(0.87, 1.97),
                        rng.uniform(0.96, 1.93),
                        rng.choice((0x86A34D, 0xDB7623, 0xA75531, 0xCD6644, 0xA39251)),
                    )
            for a in (-22, -28, -41, -46, -56):
                x, y, base = sample(a + rng.uniform(-1.6, 1.6), 0.78 + (abs(a) - 18) * 0.27)
                h = rng.uniform(10, 22)
                w = h * 0.32
                u = 0.5 if rng.random() > 0.18 else 0
                x += rng.uniform(-2, 2)
                for t in (0.65, 2.38):
                    dx = w * math.cos(t)
                    dy = w * math.sin(t)
                    trees.face(
                        (
                            (x - dx, y - dy, base),
                            (x + dx, y + dy, base),
                            (x + dx, y + dy, base + h),
                            (x - dx, y - dy, base + h),
                        ),
                        0xFFFFFF,
                        [(u + 0.002, 0), (u + 0.498, 0), (u + 0.498, 1), (u + 0.002, 1)],
                    )
        if d % 16 == 2:
            x, y, _ = k.road.pos(d, off + rng.uniform(-2.8, 2.8))
            boulder(
                logs,
                (x, y, z - 0.11),
                rng.uniform(0.45, 1.3),
                rng.uniform(0.48, 1.2),
                rng.choice((0x726656, 0x948978, 0x6C6B60)),
                d,
            )


def cabins(k, logs, art):
    for i, (d, off, length, width, roof) in enumerate(
        (
            (5250, -12, 8, 4.8, True),
            (5277, -24, 6.5, 4.5, False),
            (5310, -16, 9.3, 4.8, True),
            (5355, -33, 5.5, 4, False),
        )
    ):
        x, y, z = k.road.pos(d, off)
        z = k.height_at(x, y)
        angle = k.s[k.road.index(d)]["h"] + (0.2 if i % 2 else -0.36)

        def local(a, b, h, x=x, y=y, z=z, angle=angle):
            return (
                x + a * math.cos(angle) - b * math.sin(angle),
                y + a * math.sin(angle) + b * math.cos(angle),
                z + h,
            )

        for j in range(12 if roof else 5):
            colour = (0x8B715A, 0x796551, 0x776450, 0x9A8167)[j % 4]
            for side in (-1, 1):
                sections = [(-length / 2, length / 2)]
                if side == 1 and j < 8:
                    sections = [(-length / 2, -1.82), (-0.62, length / 2)]
                for a, b in sections:
                    beam(
                        logs,
                        local(a - 0.17, side * width / 2, j * 0.225 + 0.13),
                        local(b + 0.17, side * width / 2, j * 0.225 + 0.13),
                        0.28,
                        colour,
                    )
                beam(
                    logs,
                    local(side * length / 2, -width / 2 - 0.21, j * 0.225 + 0.19),
                    local(side * length / 2, width / 2 + 0.21, j * 0.225 + 0.19),
                    0.25,
                    colour,
                )
        if roof:
            art.roof(
                local(0, 0, 2.7), length + 0.74, width + 0.87, 1.63, angle, lin(0x777B78 if i else 0x8F7568)
            )
            for side in (-1, 1):
                logs.face(
                    (
                        local(side * length / 2, -width / 2, 2.72),
                        local(side * length / 2, width / 2, 2.72),
                        local(side * length / 2, 0, 4.30),
                    ),
                    0x8B7059,
                )


def alpine(k, stone, snow, lake, art):
    rng = random.Random(12095)
    for j in range(180):
        d = rng.uniform(9250, 15200)
        off = rng.choice((-1, 1)) * rng.uniform(6.3, 92)
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y)
        r = rng.uniform(0.7, 3.4)
        boulder(stone, (x, y, z), r, r * 0.63, 0x91857B if j % 2 else 0x77746D, j)
    for start, span, side in (
        (9050, 180, -1),
        (10230, 130, 1),
        (11520, 242, -1),
        (12740, 240, 1),
        (13990, 260, 1),
        (14860, 182, -1),
    ):
        last = None
        for j in range(0, span, 3):
            d = start + j
            t = j / span
            h = math.sin(t * math.pi) ** 0.6 * 1.35
            profile = []
            for q, rise in ((5.8, -0.05), (6.5, h), (8.2, h + 0.2), (11.5, h * 0.45), (14.7, -0.2)):
                x, y, _ = k.road.pos(d, (q + 0.28 * math.sin(j * 0.14)) * side)
                profile.append((x, y, k.height_at(x, y) + rise))
            if last:
                for q, c in enumerate((0xC7D1D0, 0xE8ECE4, 0xDFE6E0, 0xDCE3DC)):
                    snow.face((last[q], profile[q], profile[q + 1], last[q + 1]), c)
            last = profile
    # Only the water and low shore sit below the eastern overlook. Both lake basins have a fixed elevation.
    origin = k.road.pos(12080)
    angle = k.s[k.road.index(12080)]["h"]
    for advance, side, length, width in ((460, 94, 150, 100), (985, 338, 225, 130)):
        cx = origin[0] + advance * math.cos(angle) - side * math.sin(angle)
        cy = origin[1] + advance * math.sin(angle) + side * math.cos(angle)
        z = origin[2] - 116
        points = []
        for j in range(57):
            a = j * math.tau / 56
            r = 1 + 0.13 * math.sin(3 * a) + 0.09 * math.cos(5 * a)
            points.append((cx + r * length * math.cos(a), cy + r * width * math.sin(a), z))
        for l, r in pairwise(points):
            lake.face(((cx, cy, z), l, r), 0x416E89)
    # A fixed ring of original mountain relief stays outside all six road traverses.
    skyline = Batch(k, "SawatchSkyline")
    cx = (max(p["x"] for p in k.s) + min(p["x"] for p in k.s)) / 2
    cy = (max(p["y"] for p in k.s) + min(p["y"] for p in k.s)) / 2
    for i in range(32):
        a, b = i * math.tau / 32, (i + 1) * math.tau / 32
        u = i % 8 / 8
        v = u + 1 / 8
        if i // 8 % 2:
            u, v = 1 - u, 1 - v

        def pt(angle, z):
            return cx + 6900 * math.cos(angle), cy + 6900 * math.sin(angle), z

        skyline.face(
            (pt(a, 2160), pt(b, 2160), pt(b, 4750), pt(a, 4750)), 0xFFFFFF, ((u, 0), (v, 0), (v, 1), (u, 1))
        )


def landmarks(k, art):
    trees = Batch(k, "AspenGrove")
    water = Batch(k, "RoaringFork")
    stone = Batch(k, "SawatchRock")
    snow = Batch(k, "PassSnow")
    logs = Batch(k, "CabinLogs")
    sign = Batch(k, "DivideSign")
    lakes = Batch(k, "TwinLakes")
    forest(k, trees)
    aspens(k, logs, trees)
    crossing(k, logs, art)
    river(k, water, logs, trees)
    cabins(k, logs, art)
    alpine(k, stone, snow, lakes, art)
    # The sign faces the approach, upright on two timber posts at the geographic crest.
    d = 15169
    for offset in (-3.9, -6.85):
        x, y, z = k.road.pos(d, offset)
        art.box((x, y, z - 0.32), (0.22, 0.25, 3.25), k.s[k.road.index(d)]["h"], lin(0x75634D))
    points = [
        k.road.pos(d - 0.19, off, h) for off, h in ((-3.40, 1.06), (-7.34, 1.06), (-7.34, 3.65), (-3.40, 3.65))
    ]
    sign.face(points, 0xFFFFFF, [(0, 0), (1, 0), (1, 1), (0, 1)])
