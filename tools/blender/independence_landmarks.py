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
                if 8610 < d < 8960 and (side < 0 or d < 8813):
                    continue
                if 5050 < d < 5460 and side < 0:
                    continue
                i = k.road.index(d + rng.uniform(-3, 3))
                x, y, _ = k.road.at(i, off)
                if k.road.tree.find((x, y, 0))[2] < 5.8:
                    continue
                z = k.height_at(x, y) - 0.35
                h = rng.uniform(10, 21) if spruce else rng.uniform(8.4, 15)
                # Keep even the transparent edge of each crossed plate outside both white lines
                # at full wind deflection, including inside a returning arm of the hairpin.
                w = min(h * (0.32 if spruce else 0.36), k.road.tree.find((x, y, 0))[2] - 4.16)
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


def meadow(k, logs, trees):
    rng = random.Random(5210)
    last = None
    for station in range(5100, 5451, 4):
        fade = min(1, (station - 5100) / 39, (5450 - station) / 36)
        row = []
        for distance, height in (
            (3.62, -0.12),
            (5.15, -0.08),
            (7, -0.005),
            (17, -0.09),
            (31, -0.54),
            (46, 2.8),
            (69, 13),
            (124, 32),
            (145, -24),
        ):
            x, y, z = k.road.pos(station, -distance)
            row.append((x, y, z + height * fade - 10 * (1 - fade)))
        if last:
            for j, tone in enumerate(
                (0x887157, 0x847635, 0x8B7E3B, 0x746A32, 0x525C28, 0x354633, 0x293E39, 0x415440)
            ):
                logs.face((last[j], row[j], row[j + 1], last[j + 1]), shade(tone, rng.uniform(0.93, 1.05)))
        last = row
        for distance, hill in ((38, 0.32), (46, 1.5), (55, 4.8), (78, 11.3), (90, 17), (106, 22)):
            x, y, z = k.road.pos(station + rng.uniform(-2.1, 2.1), -distance + rng.uniform(-2, 2))
            z += hill * fade - 2
            h = rng.uniform(10, 23)
            w = h * 0.35
            u = 0.5 if distance > 42 or rng.random() < 0.67 else 0
            trees.face(
                ((x - w, y - w, z), (x + w, y + w, z), (x + w, y + w, z + h), (x - w, y - w, z + h)),
                0xBECFC8 if distance > 40 else 0xE4E6D6,
                [(u + 0.002, 0), (u + 0.498, 0), (u + 0.498, 1), (u + 0.002, 1)],
            )
        if 5190 <= station <= 5350:
            for q in (3, 9, 16):
                side = -q - 12.8
                pos = k.road.pos(station + 0.9, side, -0.33)
                spray(trees, pos, 1.94, 1.46, 0xEF8226 if q == 9 else 0xBD9332)
            if station % 8 == 0:
                for side in (-5.4, -7.7):
                    spray(trees, k.road.pos(station - 1.6, side, -0.13), 0.59, 0.57, 0xC98336)
            # Low bronze seed heads sit outside the old cabin walls, alongside the foot trail.
            for _ in range(4):
                x, y, z = k.road.pos(station + rng.uniform(-2, 2), -rng.uniform(4.62, 7.5), -0.09)
                for j in range(7):
                    side = 0.1 * math.sin(j * 2.4)
                    logs.face(
                        (
                            (x, y + side - 0.022, z),
                            (x, y + side + 0.022, z),
                            (x + side, y + side * 2, z + rng.uniform(0.18, 0.54)),
                        ),
                        rng.choice((0xEEC666, 0xB18A2C, 0x8D621E, 0x756022)),
                    )


def wheel(k, logs, art):
    centre = Vector(k.road.pos(5221.6, -6.44, 0.94))
    # The iron rim and its radial arms are all that remain of the drive.
    yaw = 0.73
    along = Vector((math.cos(yaw), math.sin(yaw), 0))
    axis = Vector((-along.y, along.x, 0))
    up = Vector((0, 0, 1))

    def rim(j, width=0):
        a = j * math.tau / 32
        return centre + axis * width + (along * math.cos(a) + up * math.sin(a)) * 1.04

    beam(logs, centre - axis * 0.47, centre + axis * 0.32, 0.24, 0x693421, 10)
    for j in range(32):
        beam(logs, rim(j), rim(j + 1), 0.12, 0x8C4B24 if j % 3 else 0x6A3622, 5)
        if j % 4 == 0:
            beam(logs, centre, rim(j), 0.082, 0x814128, 4)
    for i in (-0.27, 0.27):
        art.box(centre + axis * i - up * 1.31, (0.22, 0.16, 1.33), yaw, lin(0x514131))
    for i in range(2):
        beam(
            logs,
            k.road.pos(5216 + i * 0.57, -5.5, -0.08),
            k.road.pos(5221, -7.2 + i * 0.17, 0.23),
            0.26,
            0x6B5842,
        )
    # A dark interpretive board, etched map and short rows of print at the edge of the trail.
    board = Vector(k.road.pos(5226.9, -4.69, 1.48))
    for t in (-0.49, 0.49):
        art.box(board + along * t - up * 1.91, (0.093, 0.077, 1.93), yaw, lin(0x423528))

    def panel(x, z, w, h, front, tone):
        art.box(board + along * x + up * z + axis * front, (w, 0.022, h), yaw, lin(tone))

    panel(0, -0.66, 1.21, 0.72, 0, 0x362B21)
    panel(0, -0.58, 1.11, 0.58, 0.019, 0xD4B683)
    panel(-0.021, -0.131, 0.98, 0.051, 0.031, 0x57381C)
    panel(-0.261, -0.49, 0.45, 0.28, 0.031, 0x604A30)
    for j in range(6):
        panel(0.25, -0.232 - j * 0.049, 0.42 - 0.02 * (j % 2), 0.019, 0.036, 0x735438)


def cabins(k, logs, trees, art):
    meadow(k, logs, trees)
    wheel(k, logs, art)
    for i, (d, off, length, width, roof, yaw) in enumerate(
        (
            (5228.1, -10.45, 8.6, 4.94, True, 0.32),
            (5242, -15.9, 7.9, 4.6, False, -0.02),
            (5254, -9.94, 7.7, 4.62, True, -0.13),
            (5279, -18, 7.4, 4.8, True, 0.19),
            (5308, -8.4, 6, 4.2, False, -0.29),
        )
    ):
        x, y, z = k.road.pos(d, off, 0.24)
        angle = k.s[k.road.index(d)]["h"] + yaw

        def local(a, b, h, x=x, y=y, z=z, angle=angle):
            return (
                x + a * math.cos(angle) - b * math.sin(angle),
                y + a * math.sin(angle) + b * math.cos(angle),
                z + h,
            )

        def box(a, b, h, length, width, rise, tone, angle=angle, local=local):
            art.box(local(a, b, h), (length, width, rise), angle, lin(tone))

        box(0, 0, -1.35, length + 0.09, width + 0.19, 1.41, 0x4B4337)
        for j in range(12 if roof else 5):
            colour = (0x814926, 0x64381D, 0x795236, 0x935D34)[j % 4]
            elevation = j * 0.225 + 0.128
            for side in (-1, 1):
                sections = [(-length / 2, length / 2)]
                if side == 1 and j < 9:
                    sections = [(-length / 2, -2.12), (-0.82, length / 2)]
                for a, b in sections:
                    beam(
                        logs,
                        local(a - 0.17, side * width / 2, elevation),
                        local(b + 0.17, side * width / 2, elevation),
                        0.28,
                        colour,
                        6,
                    )
                beam(
                    logs,
                    local(side * length / 2, -width / 2 - 0.21, elevation + 0.062),
                    local(side * length / 2, width / 2 + 0.21, elevation + 0.062),
                    0.25,
                    colour,
                    6,
                )
        for a in (-length * 0.45, length * 0.45):
            box(a, width / 2 + 0.19, -0.08, 0.14, 0.15, 2.83 if roof else 1.26, 0x593624)
        for a in (-length * 0.5 - 0.062, length * 0.5 + 0.062):
            for j in range(7):
                b = width * (j / 6 - 0.48)
                box(a, b, -0.53, 0.21, width / 6 - 0.02, 0.54, 0x635646 if j % 2 else 0x796C5D)
        if not roof:
            beam(
                logs,
                local(-length * 0.52, width * 0.52, 1.24),
                local(0.43, -width * 0.73, -0.3),
                0.247,
                0x7A6650,
            )
            beam(
                logs,
                local(0.43, -width * 0.73, -0.3),
                local(length * 0.41, -width * 0.26, 1.24),
                0.257,
                0x66533E,
            )
            continue
        for j in range(4):
            a = -length / 2 - 0.89
            b = -width * 0.33 + 0.26 * j
            for n in range(5 - j):
                beam(
                    logs,
                    local(a - 0.45, b + 0.217 * n, -0.4 + 0.205 * j),
                    local(a + 0.37, b + 0.217 * n, -0.4 + 0.205 * j),
                    0.22,
                    0x72491C,
                    6,
                )
        # Recess the doorway. The nearest gable has dark window glass with crossed muntins.
        box(-1.47, width / 2 - 0.17, 0.04, 1.36, 0.05, 2.16, 0x191B19)
        for edge in (-2.06, -0.88):
            box(edge, width / 2 + 0.15, 0, 0.12, 0.18, 2.14, 0xB6804A)
        box(-1.47, width / 2 + 0.15, 2.06, 1.49, 0.18, 0.18, 0xC0955C)
        box(-1.47, width / 2 + 0.42, -0.31, 1.41, 0.81, 0.38, 0x90764E)
        box(1.31, width / 2 + 0.17, 0.96, 1.41, 0.059, 1.27, 0x1E2C2C)
        box(-length / 2 - 0.16, 0.23, 0.89, 0.05, 1.18, 1.32, 0x192733)
        for t in (-1, 0, 1):
            box(1.31 + 0.68 * t, width / 2 + 0.22, 0.92, 0.087, 0.07, 1.36, 0xB0864D)
            box(1.31, width / 2 + 0.23, 1.55 + 0.63 * t, 1.46, 0.09, 0.086, 0xD2AC71)
            box(-length / 2 - 0.22, 0.23 + 0.57 * t, 0.83, 0.077, 0.085, 1.41, 0xC59361)
            box(-length / 2 - 0.235, 0.23, 1.52 + 0.64 * t, 0.1, 1.33, 0.08, 0xCFB886)
        for side in (-1, 1):
            for n in range(6):
                span = width * (6 - n) / 6
                beam(
                    logs,
                    local(side * length * 0.5, -span * 0.5, 2.8 + n * 0.245),
                    local(side * length * 0.5, span * 0.5, 2.8 + n * 0.245),
                    0.24,
                    0x754327 if n % 2 else 0x955B2F,
                    6,
                )
            end = side * length / 2
            logs.face(
                (local(end, -width / 2, 2.72), local(end, width / 2, 2.72), local(end, 0, 4.31)), 0x995E2F
            )
            if side == 1:
                beam(
                    logs,
                    local(-length * 0.5 - 0.22, 0.0, 4.3),
                    local(length * 0.5 + 0.22, 0, 4.3),
                    0.22,
                    0x815735,
                )
            box(0, side * (width / 2 + 0.415), 2.57, length + 1.11, 0.13, 0.17, 0x482619)
            # Corrugated tin catches the light in alternating ribs.
            half = width * 0.5 + 0.51
            for j in range(36):
                x0 = (j / 36 - 0.5) * (length + 1.15)
                x1 = x0 + (length + 1.15) / 36
                colour = (0xB9CAD0, 0x899DA8, 0x9CAFB8, 0x738E9D)[j % 4]
                for a, b, tone in ((x0, x0 + 0.027, 0x4B6571), (x0 + 0.027, x1, colour)):
                    logs.face(
                        (
                            local(a, 0, 4.41),
                            local(a, side * half, 2.69),
                            local(b, side * half, 2.69),
                            local(b, 0, 4.41),
                        ),
                        shade(tone, 1 if side == 1 else 0.75),
                    )
            beam(
                logs,
                local(-length * 0.5 - 0.53, side * half, 2.66),
                local(-length * 0.5 - 0.53, 0, 4.407),
                0.14,
                0xE3D3A6,
                4,
            )
        box(0, 0, 4.369, length + 1.2, 0.19, 0.097, 0xE4E0D5)
        box(1.91, -0.61, 3.68, 0.43, 0.43, 1.6, 0x5C5049)
        box(1.91, -0.61, 5.24, 0.51, 0.51, 0.13, 0x2E302F)


def safety_rail(k, logs, art):
    # Continuous runs of galvanized steel. On a right bend the metal follows the outside edge.
    # Both ends of a span share the flanges at the same post, including changes of grade.
    for start, stop, side in (
        (7348, 7672, -1),
        (7712, 8076, 1),
        (8276, 8536, 1),
        (8632, 8932, 1),
        (9160, 9396, -1),
        (9680, 9860, -1),
        (10220, 10588, -1),
        (10708, 10816, 1),
        (11264, 11452, 1),
        (11828, 12180, 1),
        (12432, 12628, -1),
        (13288, 13476, -1),
        (13772, 14056, -1),
        (14424, 14732, 1),
        (14908, 15040, -1),
    ):
        previous = None
        offset = side * 4.03
        for d in range(start, stop + 1, 4):
            heading = k.s[k.road.index(d)]["h"]
            art.box(k.road.pos(d, offset, -0.36), (0.15, 0.14, 1.11), heading, lin(0x715844))
            rib = [
                k.road.pos(d, offset - side * inset, h)
                for inset, h in (
                    (0.076, 0.43),
                    (0.15, 0.51),
                    (0.085, 0.58),
                    (0.15, 0.68),
                    (0.099, 0.754),
                    (0.05, 0.75),
                )
            ]
            if previous:
                for j, colour in enumerate((0x635D58, 0xB3B7B6, 0x807F7D, 0xCECFCA, 0xE2E0D4)):
                    logs.face((previous[j], rib[j], rib[j + 1], previous[j + 1]), colour)
            previous = rib
            if (d - start) % 24 == 0:
                art.box(k.road.pos(d, offset, 0.70), (0.052, 0.13, 0.17), heading, lin(0x413B35))
                art.box(k.road.pos(d - 0.031, offset, 0.75), (0.016, 0.113, 0.094), heading, lin(0xFFBC32))
            if d in (start, stop):
                art.box(k.road.pos(d, offset - side * 0.113, 0.415), (0.13, 0.17, 0.35), heading, lin(0x928F84))


def bend_sign(k, logs, art):
    # Narrow right switchback marker followed by the advisory speed panel.
    d = 8740
    offset = -4.74
    heading = k.s[k.road.index(d)]["h"]
    origin = Vector(k.road.pos(d, offset))
    right = Vector((math.sin(heading), -math.cos(heading), 0))
    behind = Vector((math.cos(heading), math.sin(heading), 0))
    up = Vector((0, 0, 1))

    def plate(x, z, w, h, delta, colour):
        art.box(origin + right * x + up * z - behind * delta, (0.019, w, h), heading, lin(colour))

    plate(0, -0.54, 0.104, 3.61, 0, 0x767971)

    def emblem(coords, tone, depth):
        logs.face([origin + right * x + up * h - behind * depth for x, h in coords], tone)

    for a, tone, depth in (
        (0.84, 0x292421, 0.02),
        (0.782, 0xFCB316, 0.031),
        (0.735, 0x312926, 0.043),
        (0.703, 0xFFB516, 0.057),
    ):
        emblem(((0, 2.7 + a), (-a, 2.7), (0, 2.7 - a), (a, 2.7)), tone, depth)
    # Turning arrow, black on yellow.
    ink = 0x141410
    plate(-0.202, 2.34, 0.107, 0.543, 0.082, ink)
    plate(0.202, 2.574, 0.107, 0.31, 0.082, ink)
    for j in range(9):
        a = j * math.pi / 9
        b = (j + 1) * math.pi / 9
        emblem(
            [
                (r * math.cos(t), 2.882 + r * math.sin(t))
                for r, t in ((0.15, a), (0.26, a), (0.26, b), (0.15, b))
            ],
            ink,
            0.082,
        )
    emblem(((0.067, 2.64), (0.336, 2.64), (0.202, 2.426)), ink, 0.092)
    plate(0, 1.23, 0.82, 0.646, 0.038, ink)
    plate(0, 1.272, 0.75, 0.563, 0.065, 0xFEB921)
    for x in (-0.16, 0.16):
        for z in (1.37, 1.555, 1.737):
            plate(x, z, 0.219, 0.056, 0.092, ink)
        step = 0.085 if x < 0 else -0.085
        plate(x + step, 1.578, 0.058, 0.173, 0.092, ink)
        plate(x - step, 1.397, 0.058, 0.171, 0.092, ink)


def road_cut(k, logs, trees, art):
    # Keep open sightlines to the returning ribbon of pavement and its retaining wall.
    rng = random.Random(8820)
    last = None
    # Following the outside rail, each chevron faces the approaching tangent.
    for d in (8788, 8800, 8812, 8824, 8836, 8848):
        bearing = k.s[k.road.index(d - 17)]["h"]
        centre = Vector(k.road.pos(d, 4.69, 1.94))
        left = Vector((-math.sin(bearing), math.cos(bearing), 0))
        forward = Vector((math.cos(bearing), math.sin(bearing), 0))
        up = Vector((0, 0, 1))
        art.box(centre - up * 2.22, (0.11, 0.11, 2.23), bearing, lin(0x71614B))
        art.box(centre - up * 0.55, (0.052, 0.80, 1.1), bearing, lin(0xEDAC19))
        for h in (1, -1):
            logs.face(
                [
                    centre + up * (h * z) + left * off - forward * 0.032
                    for off, z in ((0.33, 0.51), (0.006, 0.51), (-0.35, 0), (-0.025, 0))
                ],
                0x171819,
            )
    for d in range(8772, 8966, 4):
        row = []
        for off, h in ((4.77, -0.15), (5.5, -0.36), (6.12, -1.97), (9.5, -4.62), (11.5, -7)):
            row.append(k.road.pos(d, -off, h))
        if last:
            for j, tone in enumerate((0xB49259, 0x746251, 0x5F4637, 0x3A3C2E)):
                logs.face((last[j], row[j], row[j + 1], last[j + 1]), shade(tone, rng.uniform(0.87, 1.094)))
        last = row
    for d in range(8660, 8910, 2):
        a = d + rng.uniform(-1.05, 1.05)
        side = 1 if d > 8755 else -1
        offset = rng.uniform(5.83, 10.8) * side
        x, y, z = k.road.pos(a, offset)
        r = min(abs(offset) - 4.47, rng.uniform(0.46, 1.71))
        high = r * (1.2 if d > 8780 else 0.72)
        boulder(logs, (x, y, z - 0.53), r, high + 0.26, rng.choice((0x998473, 0x797978, 0x826E5F, 0x656159)), d)
        if d % 8 == 0:
            spray(trees, (x, y, z - 0.22), rng.uniform(0.38, 0.86), rng.uniform(0.39, 0.84), 0x916744)


def twin_lakes(k, lake, stone):
    # Coordinates in the fixed tangent frame of the lookout. Each waterline is planar,
    # with separate shore faces outside it so the upper basin reads past the nearer spit.
    origin = Vector(k.road.pos(12080))
    theta = k.s[k.road.index(12080)]["h"]
    ahead = Vector((math.cos(theta), math.sin(theta), 0))
    left = Vector((-ahead.y, ahead.x, 0))
    up = Vector((0, 0, 1))
    rng = random.Random(12080)

    def pine(c, h):
        for i in range(4):

            def corner(j, c=c, h=h):
                a = j * math.pi * 0.5
                return c + (ahead * math.cos(a) + left * math.sin(a)) * 0.241 * h

            stone.face((corner(i), corner(i + 1), c + up * h), [0x24443A, 0x2F5643, 0x486046, 0x16352F][i])

    for advance, side, long, wide, depth in ((339, 211, 127, 120, 59), (734, 184, 222, 202, 49)):
        centre = origin + ahead * advance + left * side - up * depth
        rows = []
        for j in range(69):
            a = j * math.tau / 68
            r = 1 + 0.071 * math.sin(3 * a) + 0.11 * math.cos(5 * a)
            arm = (ahead * math.cos(a) * long + left * math.sin(a) * wide) * r
            hill = (0.54 + 0.47 * math.sin(a * 4.0)) * 6
            rim = [
                centre + arm * factor + up * height
                for factor, height in (
                    (0.55, 0),
                    (0.943, 0),
                    (1, 0),
                    (1.038, 1),
                    (1.063, 2),
                    (1.14, 2 + hill),
                    (1.39, -85),
                )
            ]
            rows.append(rim)
            if j % 5 != 1:
                for _ in range(3):
                    base = rim[4] + ahead * rng.uniform(-2, 2) + left * rng.uniform(-2, 2) - up * 0.51
                    pine(base, rng.uniform(4.6, 12.2))
        for a, b in pairwise(rows):
            lake.face((centre, a[0], b[0]), 0x0B4D85 if side < 200 else 0x125C84)
            for j, tone in enumerate((0x176894, 0x298A9E, 0xB99155, 0xB7A34A, 0x425333, 0x344B35)):
                part = lake if j < 2 else stone
                part.face((a[j], a[j + 1], b[j + 1], b[j]), tone)
    # Cold, dark isthmus between the two bodies of water.
    last = None
    for q in range(-80, 430, 7):
        p = origin + ahead * (495 + 14 * math.sin(q * 0.028)) + left * q - up * (52 + 5 * math.sin(0.051 * q))
        row = [p - ahead * 31 - up * 67, p - ahead * 14, p + ahead * 12 + up * 2, p + ahead * 31 - up * 67]
        if last:
            for i, tone in enumerate((0x37482A, 0x8B763A, 0x364333)):
                stone.face((last[i], row[i], row[i + 1], last[i + 1]), tone)
        last = row
        pine(p + ahead * 7, rng.uniform(5, 14))
        if q % 5:
            pine(p - ahead * 6 + left * rng.uniform(-4, 4), rng.uniform(4, 11))
    # Lichen and sun-bleached seed heads below the rock outcrop at the turn.
    for n in range(64):
        s = 12080 + n * 0.67
        x, y, z = k.road.pos(s, -rng.uniform(5.7, 8.1))
        if n % 2:
            size = rng.uniform(0.65, 1.33)
            boulder(stone, (x, y, z - 0.82), size, size * 1.16, rng.choice((0x766862, 0x7C6F62, 0xA39980)), n)
        x, y, z = k.road.pos(s, -rng.uniform(4.19, 5.3))
        for _ in range(7):
            w = rng.uniform(-0.21, 0.21)
            stem = Vector((x + w * 0.37, y + w, z - 0.217))
            head = stem + up * rng.uniform(0.28, 0.77) + left * w + ahead * 0.1
            stone.face(
                (stem - left * 0.024, head, stem + left * 0.024),
                rng.choice((0xA48C43, 0x9B7435, 0xD39A47, 0x654632)),
            )


def touring_bike(k, logs):
    # A touring bike leans towards the lower timber rail. Dimensions are in metres.
    origin = Vector(k.road.pos(15149.1, -4.88, -0.063))
    grade = (k.road.pos(15151)[2] - k.road.pos(15147)[2]) * 0.25
    yaw = k.s[k.road.index(15149)]["h"] + 0.57
    forward = Vector((math.cos(yaw), math.sin(yaw), 0))
    normal = Vector((-forward.y, forward.x, 0))
    up = Vector((0, 0, 1)) - normal * 0.12

    def pt(a, h, side=0):
        return origin + forward * a + up * h + normal * side + Vector((0, 0, grade * a * math.cos(0.57)))

    def tube(a, b, r=0.044, c=0x187B7E):
        beam(logs, pt(*a), pt(*b), r, c, 6)

    for x in (-0.531, 0.531):
        hub = pt(x, 0.334)
        last = None
        for q in range(29):
            angle = q * math.tau / 28
            outer = pt(x + 0.334 * math.cos(angle), 0.334 + 0.334 * math.sin(angle))
            if last is not None:
                beam(logs, last, outer, 0.041, 0x211E1F, 5)
            if q % 2 == 0:
                beam(logs, hub, outer, 0.006, 0xDDD9D1, 3)
            last = outer
        tube((x, 0.334, -0.068), (x, 0.334, 0.068), 0.047, 0x4A4F4E)
    bb = (-0.054, 0.292)
    seat = (-0.238, 0.833)
    front = (0.357, 0.839)
    for a, b in (
        (bb, seat),
        (bb, front),
        (seat, front),
        (front, (0.531, 0.334)),
        ((-0.531, 0.334), bb),
        ((-0.531, 0.334), seat),
    ):
        tube(a, b, 0.042, 0x1EC4B6)
    tube((-0.23, 0.812), (-0.273, 0.949), 0.034, 0x15222A)
    tube((-0.387, 0.949), (-0.142, 0.962), 0.075, 0x25211E)
    tube((0.348, 0.807), (0.317, 0.959), 0.035, 0x233235)
    tube((0.317, 0.959), (0.461, 0.958), 0.032, 0x233235)
    tube((0.461, 0.958, -0.209), (0.461, 0.958, 0.209), 0.038, 0x21211F)
    for side in (-1, 1):
        tube((0.461, 0.958, side * 0.201), (0.505, 0.907, side * 0.201), 0.036, 0x25211E)
        tube((0.505, 0.907, side * 0.201), (0.432, 0.82, side * 0.201), 0.035, 0x25211E)
        tube((-0.737, 0.689, side * 0.059), (-0.341, 0.689, side * 0.059), 0.033, 0x23272B)
        tube((-0.737, 0.689, side * 0.059), (-0.531, 0.334, side * 0.059), 0.024, 0x23272B)
        # Paired burnt-orange panniers with folded lids and contrasting webbing.
        for x, z, w, h, tone in (
            (-0.541, 0.512, 0.302, 0.30, 0xB34519),
            (-0.541, 0.641, 0.338, 0.078, 0xF19523),
            (-0.57, 0.509, 0.043, 0.313, 0x3C291D),
        ):
            offset = side * (0.205 if w < 0.05 else 0.20 if z > 0.6 else 0.18)
            logs.face(
                (
                    pt(x - w * 0.5, z - h * 0.5, offset),
                    pt(x + w * 0.5, z - h * 0.5, offset),
                    pt(x + w * 0.5, z + h * 0.5, offset),
                    pt(x - w * 0.5, z + h * 0.5, offset),
                ),
                tone,
            )
    tube((-0.09, 0.326, -0.11), (0, 0.225, 0.11), 0.025, 0x252727)


def summit(k, logs, sign, lake, snow, art):
    rng = random.Random(15140)
    d = 15153.4
    yaw = k.s[k.road.index(d)]["h"]
    # The gravel turnout continues to the crest and slopes towards the tarn.
    floor = k.road.pos(15140)[2] - 1.1
    last = None

    def shore(s):
        size = 1.6 * math.sin(s * 0.32) + 0.9 * math.cos(s * 0.49)
        bank = 2.8 * math.cos(s * 0.117) + 2.1 * math.sin(s * 0.19)
        return size + 11.5, bank + 51.2

    for s in range(15066, 15270, 3):
        near, far = shore(s)
        h = 4.9 + 1.07 * math.sin(s * 0.112) + 0.51 * math.cos(s * 0.245)
        crest = far + 26.5 + 7.5 * math.sin(s * 0.105)
        edge = max(0, min(1, max(15125 - s, s - 15246) / 20))
        rise = k.road.pos(s)[2] - floor
        brim = edge * (rise - 0.45)
        specs = (
            (3.61, rise - 0.078),
            (5.6, rise - 0.078),
            (7.4, rise - 0.078),
            (near, brim),
            (near + 4, brim),
            (far - 5, brim),
            (far, brim),
            (far + 1.65, brim + 0.49),
            (far + 9, brim + 0.81 + h * 0.092),
            (crest, brim + h),
            (crest + 22, brim - 2),
            (crest + 45, brim - 41),
        )
        row = [(*k.road.pos(s, -lane)[:2], floor + height) for lane, height in specs]
        if last:
            for j, tone in enumerate(
                (
                    0x89745B,
                    0x918166,
                    0x9C792B,
                    0x517779,
                    0x2E6679,
                    0x366675,
                    0xBD9461,
                    0x856629,
                    0x776247,
                    0x634E2D,
                    0x50432D,
                )
            ):
                part = lake if 3 <= j <= 5 and 15129 <= s <= 15246 else logs
                if 3 <= j <= 5 and part is logs:
                    tone = 0x897638
                bank_tone = shade(tone, rng.uniform(0.9, 1.09))
                part.face((last[j], row[j], row[j + 1], last[j + 1]), tone if part is lake else bank_tone)
        last = row
    for s in range(15129, 15243, 2):
        near, far = shore(s)
        for off in (near + 0.36, far + 0.35):
            x, y, _ = k.road.pos(s, -off)
            size = rng.uniform(0.23, 1.63 if off > 30 else 0.71)
            boulder(logs, (x, y, floor), size, size * 0.71, rng.choice((0x908072, 0x6D625A, 0x635345)), s)
    # Small remnants in hollows above the north shoulder.
    for start in (15083, 15128, 15152, 15187):
        last = None
        for n in range(13):
            s = start + n * 1.67
            t = math.sin(math.pi * n / 12)
            h = 0.64 + t * (0.95 + rng.random() * 0.4)
            q = 8.6 + rng.uniform(-0.42, 0.57) - 1.2 * t
            row = [
                k.road.pos(s, off, z)
                for off, z in (
                    (q - 2.4, -2.3),
                    (q - 1.11, h * 0.48 - 1.13),
                    (q, h * 0.72 - 0.84),
                    (q + 2, h - 0.81),
                    (q + 4.9, h - 0.98),
                    (q + 8, -2.34),
                )
            ]
            if last:
                for j, tone in enumerate((0x726859, 0x747570, 0xABC2C8, 0xE5E5DD, 0xCFDADE)):
                    snow.face((last[j], row[j], row[j + 1], last[j + 1]), shade(tone, rng.uniform(0.91, 1.05)))
            last = row
    for n in range(62):
        s = 15085 + n * 2.2 + rng.uniform(-0.41, 0.47)
        off = rng.uniform(5.5, 9.5)
        x, y, z = k.road.pos(s, off)
        size = min(off - 4.53, rng.uniform(0.26, 1.95))
        boulder(logs, (x, y, z - 0.58), size, size * 0.77, rng.choice((0x908072, 0x6D645A, 0x57493D)), n)
    # The bicycle and the foot of the board darken the gravel underneath.
    for st, half, centre, w in ((15149.1, 1.1, 4.88, 0.24), (d, 0.56, 5.48, 1.48)):
        for n in range(14):

            def patch(m, st=st, half=half, centre=centre, w=w):
                a = math.tau * m / 14
                return k.road.pos(
                    st + half * math.cos(a),
                    -centre + (half * 0.56 if half > 1 else 0) * math.cos(a) + w * math.sin(a),
                    -0.058,
                )

            logs.face((k.road.pos(st, -centre, -0.058), patch(n), patch(n + 1)), 0x69533C)
    # Rough split rails at the viewing point. The opening between them frames the sign.
    for start, count in ((15140, 5), (15159, 11)):
        for n in range(count):
            station = start + n * 2.44
            art.box(k.road.pos(station, -5.64, -0.37), (0.17, 0.19, 1.55), yaw, lin(0x734A32))
            if n:
                for h in (0.38, 0.84):
                    beam(
                        logs,
                        k.road.pos(station - 2.53, -5.64, h),
                        k.road.pos(station + 0.11, -5.64, h),
                        0.114,
                        0x704329,
                        5,
                    )
    for offset in (-5.29, -7.63):
        art.box(k.road.pos(d, offset, -0.36), (0.208, 0.225, 3.92), yaw, lin(0x835631))
    for j in range(11):
        stone = k.road.pos(d + rng.uniform(-0.46, 0.46), -4.48 - 0.391 * j, -0.14)
        boulder(
            logs, stone, 0.44, 0.47 + rng.uniform(0.03, 0.33), rng.choice((0x625141, 0x73685D, 0x8E8570)), j
        )
    points = [
        k.road.pos(d - 0.151, off, h) for off, h in ((-4.05, 1.02), (-8.87, 1.02), (-8.87, 4.32), (-4.05, 4.32))
    ]
    sign.face(points, 0xFFFFFF, [(0, 0), (1, 0), (1, 1), (0, 1)])
    touring_bike(k, logs)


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
    twin_lakes(k, lake, stone)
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
            angle += 0.76
            # The eastern rim is nearest at the finish. Lower the crest there to keep sky above the rock.
            if z > 5000:
                z -= 1480 * math.exp(-(((math.cos(angle - 0.32) - 1) / 0.14) ** 2))
            return cx + 6900 * math.cos(angle), cy + 6900 * math.sin(angle), z

        skyline.face(
            (pt(a, 2350), pt(b, 2350), pt(b, 6690), pt(a, 6690)), 0xFFFFFF, ((u, 0), (v, 0), (v, 1), (u, 1))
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
    cabins(k, logs, trees, art)
    safety_rail(k, logs, art)
    bend_sign(k, logs, art)
    road_cut(k, logs, trees, art)
    alpine(k, stone, snow, lakes, art)
    summit(k, logs, sign, lakes, snow, art)
