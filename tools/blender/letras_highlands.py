"""Coffee rows, páramo silhouettes and the ridges between them."""

import math

from iten_landmarks import site
from letras_landmarks import bar, sign
from worldkit import lin


def leaf(art, root, angle, length, spread, tip, midpoint, low, high):
    """Fold a leaf along its vein. Fronds droop below a much higher midpoint."""
    x, y, z = root
    dx, dy = math.cos(angle), math.sin(angle)
    centre = (x + 0.52 * dx * length, y + 0.52 * dy * length, z + midpoint)
    end = (x + dx * length, y + dy * length, z + tip)
    for side in (-1, 1):

        def side_point(u, z0, w, side=side):
            return (x + dx * u - dy * side * w, y + dy * u + dx * side * w, z + z0)

        a = side_point(0.3 * length, 0.78 * midpoint - 0.39 * spread, 0.75 * spread)
        b = side_point(
            0.71 * length, 0.7 * midpoint + 0.28 * tip - 0.59 * spread, spread
        )
        # Both folded halves have an upper sunlit surface and a shady back.
        quad = (root, centre, b, a)
        tip_face = (centre, end, b)
        if side < 0:
            quad = (root, a, b, centre)
            tip_face = (centre, b, end)
        art.face(quad, (low, high, low, low))
        art.face(tip_face, (high, high, low))
        art.face(quad[::-1], (low,) * 4)
        art.face(tip_face[::-1], (low,) * 3)


def finca(k, art, d, off):
    at, h = site(k, d, off)
    red = lin(0xA42B19)
    cedar = lin(0x723F1F)
    cream = lin(0xFCE6BB)
    art.box(at(0, 0, -1.86), (10.3, 11.53, 2.14), h, cedar)
    art.box(at(0.64, -0.6, 0.28), (8.28, 8.95, 6.08), h, cream)
    art.roof(at(0, 0, 6.39), 11.68, 12.17, 2.11, h, lin(0xA83D20))
    for x in (-4.85, 4.7):
        for y in (-5.36, -2.64, 0, 2.66, 5.36):
            art.box(at(x, y, 0.25), (0.17, 0.17, 6.22), h, red)
    for x in (-2.4, 0, 2.4):
        art.box(at(x, 5.36, 0.25), (0.17, 0.17, 6.22), h, red)
    for z in (0.23, 3.27):
        art.box(at(0, 0, z), (10.05, 11.24, 0.24), h, red)
        for y in (-3.74, -1.5, 0.73, 2.83):
            art.box(at(-3.56, y, z + 0.35), (0.16, 1.34, 2.22), h, red)
            art.box(at(-3.65, y, z + 0.47), (0.15, 1.13, 1.96), h, lin(0x2C4D45))
        for i in range(27):
            art.box(at(-4.81, -5.32 + 0.41 * i, z + 0.2), (0.063, 0.067, 0.79), h, red)
        art.box(at(-4.81, 0, z + 1), (0.096, 10.93, 0.087), h, red)
        art.box(at(0, 5.36, z + 1), (9.75, 0.12, 0.087), h, red)
        for i in range(18):
            art.box(at(-4.3 + 0.5 * i, 5.36, z + 0.2), (0.065, 0.07, 0.79), h, red)
        for x in (-2, 0, 2):
            art.box(at(x, 3.92, z + 0.69), (1.35, 0.12, 1.66), h, lin(0x205648))
    for j in range(-13, 14):
        for side in (-1, 1):
            bar(
                art,
                at(j * 0.43, 0, 8.54),
                at(j * 0.43, side * 6.04, 6.43),
                0.086,
                0xD25F28,
            )
    sign(art, at, h, "CAFE", 4.62, 4.05, 1.04, 0x6C2717, 0xFFF3AB, -4.99)


def coffee(k, art, plant):
    finca(k, art, 103, -12.91)
    # Shallow timber-framed drying racks on the forecourt opposite the finca.
    wood = lin(0x965226)
    for j in range(4):
        at, h = site(k, 89 + j * 3.3, 9.64)
        for x in (-1.16, 1.16):
            for y in (-2.59, 0, 2.59):
                art.box(at(x, y, -0.33), (0.096, 0.1, 1.14), h, wood)
            art.box(at(x, 0, 0.73), (0.091, 5.51, 0.21), h, wood)
        for y in (-2.68, 2.68):
            art.box(at(0, y, 0.73), (2.38, 0.084, 0.21), h, wood)
        art.box(
            at(0, 0, 0.67), (2.23, 5.32, 0.17), h, lin(0xC54619 if j % 2 else 0xD8A467)
        )
        for i in range(-5, 6):
            art.box(
                at(i * 0.2, 0, 0.83),
                (0.066, 5.25, 0.026),
                h,
                lin(0x922B15 if j % 2 else 0xAE7C45),
            )
    for d in range(-32, 8410, 7):
        if abs(d - 3660) < 142:
            continue
        for side in (-1, 1):
            if 84 <= d <= 110:
                continue
            for row in range(3):
                off = side * (6.62 + 4.31 * row + k.rng.uniform(-0.38, 0.38))
                plant(d + row * 1.46, off, k.rng.uniform(1.58, 2.39), 1.02, 2)
            if k.rng.random() < 0.28:
                plant(
                    d + 1.9,
                    side * k.rng.uniform(11, 24),
                    k.rng.uniform(4.7, 6.38),
                    0.94,
                    1,
                )
            if k.rng.random() < 0.17:
                plant(
                    d + 3.3,
                    side * k.rng.uniform(21, 34),
                    k.rng.uniform(8.67, 15.11),
                    1.06,
                    4,
                )
    # Planted contours, with a clear gap at the picker's right elbow.
    for j in range(7):
        for i in range(44):
            d = 19 + 3.24 * i + 1.6 * (j % 2)
            for side in (-1, 1):
                if j < 4 and 81 < d < 111:
                    continue
                plant(d, side * (5.94 + j * 2.97), 2.17 + 0.26 * math.sin(d), 1.17, 2)
    for d, off in (
        (87, -8.86),
        (113, -7.27),
        (85, 12.7),
        (122, 7.7),
        (79, -10),
        (68, 7.54),
        (119, -16.6),
    ):
        plant(d, off, 7.5, 1.06, 1)
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y) + 4.11
        for j in range(7):
            leaf(
                art,
                (x, y, z),
                j * 2.36,
                2.39,
                0.38,
                0.18 + 0.27 * j,
                1.4 + 0.13 * j,
                lin(0x164725),
                lin(0x88BB44),
            )
    for d in (84, 87.7, 90.4, 93.2, 96):
        for off in (5.69, -6.52):
            plant(d, off, 1.71, 1.32, 2)
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y)
            for j in range(17):
                a = 2.4 * j
                p = (
                    x + 0.39 * math.cos(a),
                    y + 0.38 * math.sin(a),
                    z + 0.65 + 0.051 * j,
                )
                leaf(art, p, a, 0.52, 0.125, 0.06, 0.17, lin(0x1F5024), lin(0x83AF31))
                art.tube(
                    p,
                    0.058,
                    0.062,
                    0.13,
                    lin(0x8F1411),
                    lin(0xEF3619),
                    5,
                    lin(0xDB2F0F),
                )
    # Smaller drying sheds and windbreaks punctuate the rows above the approach.
    for d in range(412, 8030, 487):
        if abs(d - 3650) < 160:
            continue
        at, h = site(k, d, -17.3)
        x, y, _ = at(0, 0)
        z = k.height_at(x, y)
        art.box((x, y, z - 3), (8.2, 6.54, 6.8), h, lin(0xE3D1AB))
        art.roof(
            (x, y, z + 3.8), 9.78, 7.88, 1.5, h, lin(0x467184 if d % 2 else 0xA14D30)
        )
        for yy in (-1.77, 0, 1.77):
            a, b, _ = at(-4.11, yy)
            art.box((a, b, z + 0.46), (0.09, 1.11, 2.22), h, lin(0x924937))


def palms(k, art, plant):
    for d in range(4910, 16650, 32):
        if abs(d - 11880) < 140:
            continue
        for side in (-1, 1):
            off = side * k.rng.uniform(11, 78)
            plant(d + k.rng.uniform(0, 12), off, k.rng.uniform(22, 41), 0.74, 0)
    grey = lin(0xC9C7B1)
    ring = lin(0x787463)
    for q, (d, off, height) in enumerate(
        (
            (7706, 14, 16),
            (7718, -15, 24),
            (7732, 19, 23),
            (7740, 31, 26),
            (7750, -30, 19),
            (7758, 22, 22),
            (7783, 26, 31),
            (7801, -15, 32),
            (7818, 19, 35),
            (7672, 14, 25),
            (7646, -19, 28),
            (7693, 19, 13),
        )
    ):
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y) - 0.52
        art.tube((x, y, z), 0.269, 0.135, height, lin(0x847C64), grey, 9)
        for j in range(1, int(height * 1.62)):
            r = 0.273 - 0.125 * j / (height * 1.62)
            art.tube((x, y, z + j * 0.6), r, r, 0.039, ring, ring, 7)
        p = (x, y, z + height)
        for j in range(22):
            a = 2.4 * j + 0.36 * q
            extent = 3.47 + 0.97 * math.sin(j)
            end = 1.24 - 3.93 * (j / 22)
            middle = 1.55 - 2.34 * (j / 22)
            leaf(art, p, a, extent, 0.43, end, middle, lin(0x2F542F), lin(0x79993E))
            if j >= 5:
                continue
            # Orange fruit clusters hang under the youngest leaves.
            for t in range(4):
                r = 0.34 + 0.061 * t
                art.tube(
                    (
                        x + r * math.cos(a),
                        y + r * math.sin(a),
                        z + height - 0.81 + 0.159 * t,
                    ),
                    0.128,
                    0.17,
                    0.17,
                    lin(0x72260C),
                    lin(0xD64B18),
                    6,
                )


def forest(k, art, plant):
    for d in range(8030, 18300, 12):
        if abs(d - 11880) < 136:
            continue
        for side in (-1, 1):
            plant(d + 3, side * k.rng.uniform(16, 39), k.rng.uniform(12, 23), 1.17, 4)
            plant(d, side * k.rng.uniform(9, 21), k.rng.uniform(4.3, 9.46), 0.95, 5)
            if 11900 < d < 17900:
                plant(
                    d + 8, side * k.rng.uniform(41, 68), k.rng.uniform(18, 31), 1.24, 4
                )
                plant(
                    d + 9, side * k.rng.uniform(12, 19), k.rng.uniform(7, 12), 0.97, 4
                )
    # Lichen-darkened cuts with room for the wire fence and the drain.
    dark = lin(0x303D38)
    green = lin(0x6C8442)
    for i in range(13440, 17430, 199):
        if abs(i - 16900) < 180:
            i = 16890
        prev = None
        for j in range(44):
            d = i + j * 3.2
            x, y, z = k.road.pos(d, -6.9)
            h = 3.86 + 1.39 * math.sin(j * 0.84) + 1.43 * math.cos(j * 0.44)
            row = [
                (x, y, z - 0.41),
                k.road.pos(d, -7.52 + 0.24 * math.sin(j), h * 0.52),
                k.road.pos(d, -8.3, h),
                k.road.pos(d, -12.7, h + 2.2),
            ]
            if prev:
                for a in range(3):
                    tint = lin(0x646559 if (j + a) % 4 == 0 else 0x515747)
                    art.face(
                        (row[a], prev[a], prev[a + 1], row[a + 1]),
                        (
                            dark,
                            tint,
                            green if a == 2 else tint,
                            green if a == 2 else dark,
                        ),
                    )
            prev = row
            if j % 3 == 1:
                plant(d, -9.1, 6.87 + 0.88 * math.sin(d), 0.94, 5)
        if i == 16890:
            break
    for d in range(16877, 17058, 9):
        for side in (-1, 1):
            off = side * (7.1 + 1.02 * math.sin(d))
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y) - 0.21
            h = 1.9 + 0.42 * math.sin(d * 3)
            art.tube((x, y, z), 0.17, 0.23, h, lin(0x372E26), lin(0x80643B), 7)
            for q in range(14):
                leaf(
                    art,
                    (x, y, z + h),
                    2.4 * q,
                    1.2 + 0.65 * math.sin(q) ** 2,
                    0.22,
                    -0.32 + 0.42 * math.cos(q),
                    0.55 + 0.16 * math.cos(q),
                    lin(0x1F5539),
                    lin(0x81B842),
                )
            plant(d + 1.5, side * 17, 17.2, 1, 4)
            plant(d + 4, side * 27, 21.6, 0.99, 4)


def rosette(k, art, d, off, h):
    x, y, _ = k.road.pos(d, off)
    z = k.height_at(x, y) - 0.14
    art.tube((x, y, z), 0.226, 0.14, h, lin(0x3B3925), lin(0x74533B), 8)
    for j in range(28):
        angle = 2.4 * j
        low = lin(0x67542E if j < 9 else 0x738356)
        high = lin(0x957954 if j < 9 else 0xDEF1CD)
        leaf(
            art,
            (x, y, z + h),
            angle,
            0.61 + 0.16 * math.sin(j),
            0.119,
            -0.58 + 0.045 * j,
            0.04 + 0.019 * j,
            low,
            high,
        )
    for j in range(3):
        a = 2.4 * j
        v = 0.26 * math.sin(a)
        w = 0.24 * math.cos(a)
        end = z + h + 0.84 + 0.106 * j
        bar(art, (x, y, z + h), (x + v, y + w, end), 0.035, 0x859243)
        for q in range(5):
            f = (
                x + v + 0.067 * math.cos(2.4 * q),
                y + w + 0.072 * math.sin(2.4 * q),
                end + 0.035 * (q % 3),
            )
            art.tube(
                f, 0.062, 0.078, 0.126, lin(0xC87311), lin(0xFFE447), 6, lin(0xF6BC23)
            )


def pasture(k, art, d, off):
    chestnut = lin(0x8C4322)
    pale = lin(0xECE9D5)
    for j in range(3):
        x, y, _ = k.road.pos(d + 4.31 * j, off + 3.4 * math.cos(j))
        z = k.height_at(x, y)
        h = k.s[k.road.index(d)]["h"] + j * 1.33
        c, s = math.cos(h), math.sin(h)

        def at(a, b, u=0, x=x, y=y, z=z, c=c, s=s):
            return x + c * a - s * b, y + s * a + c * b, z + u

        for a in (-0.7, 0.7):
            for b in (-0.25, 0.25):
                art.tube(at(a, b, -0.52), 0.075, 0.102, 1.27, pale, chestnut, 6)
        art.box(at(0, 0, 0.63), (1.88, 0.71, 0.76), h, pale)
        art.box(at(-0.56, 0, 0.59), (0.56, 0.737, 0.813), h, chestnut)
        art.box(at(0.76, 0, 0.59), (0.44, 0.747, 0.83), h, chestnut)
        bar(art, at(0.85, 0, 1.21), at(1.33, 0, 0.71), 0.43, 0x8C4322)
        art.box(at(1.43, 0, 0.37), (0.44, 0.43, 0.51), h, pale)
        art.box(at(1.65, 0, 0.41), (0.18, 0.37, 0.23), h, lin(0x41352B))
        for b in (-0.22, 0.22):
            art.box(at(1.31, b, 0.77), (0.18, 0.24, 0.09), h, chestnut)


def paramo(k, art, plant):
    for d in range(17400, 22338, 4):
        for side in (-1, 1):
            for j in range(4):
                off = side * (6.72 + 8 * j + 1.1 * math.sin(d + j))
                if off < 0 and (21488 < d < 21518 or 22109 < d < 22122):
                    continue
                plant(d + j * 2.45, off, k.rng.uniform(1.27, 2.42), 1.07, 3)
                if j > 1 or d % 8:
                    continue
                x, y, _ = k.road.pos(d + 4, off)
                z = k.height_at(x, y) - 0.072
                for i in range(6):
                    a = 2.4 * i
                    leg = (x + 0.093 * math.cos(a), y + 0.093 * math.sin(a), z)
                    tip = (
                        x + 0.39 * math.cos(a),
                        y + 0.39 * math.sin(a),
                        z + 0.35 + 0.096 * (i % 4),
                    )
                    art.face(
                        (
                            tip,
                            (
                                leg[0] - 0.19 * math.sin(a),
                                leg[1] + 0.19 * math.cos(a),
                                z,
                            ),
                            leg,
                        ),
                        (lin(0xE9C564), lin(0x746933), lin(0x73683B)),
                    )
    for d in range(21423, 21645, 4):
        off = (1 if d % 12 != 7 else -1) * (6.1 + 1.04 * math.sin(d))
        if off < 0 and 21487 < d < 21518:
            continue
        rosette(k, art, d, off, 0.93 + 0.39 * math.sin(d))
    rosette(k, art, 21496, -5.31, 1.09)
    for d in (18124, 18874, 19712, 20910, 21180):
        pasture(k, art, d, 12.5)
        prev = None
        for i in range(-7, 13):
            a = d + i * 4
            x, y, _ = k.road.pos(a, 6.19)
            z = k.height_at(x, y) - 0.32
            art.tube((x, y, z), 0.083, 0.079, 1.44, lin(0x614935), lin(0x74593B), 5)
            if prev:
                for height in (0.68, 1.06):
                    bar(
                        art,
                        (prev[0], prev[1], prev[2] + height),
                        (x, y, z + height),
                        0.03,
                        0x372F27,
                    )
            prev = (x, y, z)
