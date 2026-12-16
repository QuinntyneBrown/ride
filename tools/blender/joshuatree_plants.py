"""Joshua woodland on the upper road, teddy-bear cholla in the south-facing wash."""

import math

from worldkit import lin


def branch(art, base, end, w, r, dark, light, sides=5):
    # Rings perpendicular to the limb take an inclined or near-horizontal branch.
    x, y, z = [b - a for a, b in zip(base, end)]
    length = math.hypot(x, y, z)
    direction = (x / length, y / length, z / length)
    base = tuple(b - d * w * 0.74 for b, d in zip(base, direction))
    end = tuple(b + d * r * 0.78 for b, d in zip(end, direction))
    az = math.atan2(y, x)
    slope = math.atan2(z, math.hypot(x, y))
    c, s = math.cos(az), math.sin(az)
    v, h = math.sin(slope), math.cos(slope)

    def vertex(center, radius, j):
        t = math.tau * j / sides
        a = radius * math.cos(t)
        b = radius * math.sin(t)
        return (
            center[0] - a * s - v * b * c,
            center[1] + a * c - v * b * s,
            center[2] + h * b,
        )

    for j in range(sides):
        col = light if math.cos(j * math.tau / sides + az) < 0.07 else dark
        # Close the exposed ends of stout Joshua branches, including the dead tips.
        if w > 0.12:
            art.face(
                (vertex(end, r, j), vertex(end, r, j + 1), end), (dark, dark, light)
            )
            art.face(
                (vertex(base, w, j + 1), vertex(base, w, j), base), (dark, dark, dark)
            )
        art.face(
            (
                vertex(base, w, j),
                vertex(base, w, j + 1),
                vertex(end, r, j + 1),
                vertex(end, r, j),
            ),
            (dark, dark, col, col),
        )


def shade(k, art, x, y, length, width):
    # Follow grades and the gentle wash slopes. Never project the baked shade onto the road.
    def at(u, v):
        px = x - 0.658 * u + 0.753 * v
        py = y + 0.753 * u + 0.658 * v
        return px, py, k.height_at(px, py) + 0.05

    edge = lin(0xAC7357)
    center = lin(0x442F3F)
    mid = at(0.32 * length, 0)
    rim = [
        at(
            length * (0.34 + 0.62 * math.cos(j * math.pi / 4)),
            width * math.sin(j * math.pi / 4),
        )
        for j in range(8)
    ]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        art.face([mid, b, a], [center, edge, edge])


def rosette(art, at, radius, n, phase, bright):
    x, y, z = at
    for j in range(n):
        a = j * 2.39996 + phase
        h = 0.02 + 0.97 * (j % 7) / 6
        w = radius * math.sqrt(1 - h * h)
        t = 0.16 * radius
        s, c = math.sin(a), math.cos(a)
        base = lin(0x203827 if bright else 0x532E20)
        tip = lin((0xCFC24F if c > s and j % 3 else 0x5E9041) if bright else 0xAD6931)
        point = (x + w * c, y + w * s, z + radius * h * (1 if bright else -1.3))
        foot = (x + 0.076 * c, y + 0.076 * s, z)
        # Fold one edge up along each sword.
        a = (foot[0] - s * t, foot[1] + c * t, z)
        b = (foot[0] + s * t, foot[1] - c * t, z - 0.055)
        art.face((a, b, point), (base, base, tip))


def joshua(k, art, d, left, tall, seed):
    x, y, _ = k.road.pos(d, left)
    z = k.height_at(x, y)
    dark = lin(0x51382E)
    fibre = lin(0xCD9855)
    trunk = 0.17 + tall * 0.016
    joint = (
        x + 0.27 * math.sin(seed),
        y + 0.18,
        z + tall * (0.36 + 0.08 * math.cos(seed)),
    )
    branch(art, (x, y, z - 0.28), joint, trunk, trunk * 0.79, dark, fibre, 8)
    shade(k, art, x, y, min(tall * 1.32, abs(left) - 4), tall * 0.17)
    # Shallow ridges of old leaf bases break up the lower trunk.
    for j in range(9):
        a = j * math.tau / 9
        dx = math.cos(a) * trunk
        dy = math.sin(a) * trunk
        end = (joint[0] + dx * 0.78, joint[1] + dy * 0.78, joint[2])
        branch(art, (x + dx, y + dy, z - 0.05), end, 0.067, 0.031, dark, fibre, 4)
    arms = 3 + seed % 3
    for j in range(arms):
        a = seed * 1.44 + j * math.tau / arms
        c, s = math.cos(a), math.sin(a)
        ext = tall * (0.235 + 0.12 * math.sin(seed + 3 * j))
        elbow = (
            joint[0] + c * ext,
            joint[1] + s * ext,
            joint[2] + tall * (0.17 + 0.105 * math.sin(a)),
        )
        shoulder = (
            elbow[0] + c * ext * 0.17,
            elbow[1] + s * ext * 0.17,
            elbow[2] + tall * 0.17,
        )
        branch(art, joint, elbow, 0.185, 0.152, dark, fibre)
        branch(art, elbow, shoulder, 0.153, 0.15, dark, fibre)
        if j == arms - 1 and seed % 4 == 1:
            continue
        for side in (-1, 1) if j % 2 == 0 else (1,):
            reach = (0.33 if j % 2 == 0 else 0.14) * side
            high = z + tall * (0.88 + 0.12 * math.cos(seed + j + side))
            fork = (
                shoulder[0] + reach * s,
                shoulder[1] - reach * c,
                shoulder[2] + 0.16,
            )
            end = (fork[0] + 0.21 * c, fork[1] + 0.21 * s, max(high, fork[2] + 0.36))
            branch(art, shoulder, fork, 0.138, 0.13, dark, fibre)
            branch(art, fork, end, 0.15, 0.209, dark, lin(0x82572F))
            branch(
                art,
                (end[0], end[1], end[2] - 0.52),
                end,
                0.256,
                0.196,
                dark,
                lin(0xA9763E),
                7,
            )
            rosette(art, end, 0.73, 38, seed + j, False)
            rosette(art, end, 0.84, 72, seed + j, True)


def cholla(k, art, d, left, tall, seed):
    x, y, _ = k.road.pos(d, left)
    z = k.height_at(x, y)
    dark = lin(0x322B22)
    gold = lin(0xECA841)
    cream = lin(0xFFE598)
    joint = (x + 0.04, y, z + (0.27 + 0.1 * math.cos(seed)) * tall)
    branch(art, (x, y, z - 0.16), joint, 0.069, 0.052, dark, lin(0x61402A))
    shade(k, art, x, y, tall * 0.79, 0.45)
    for j in range(5):
        az = j * 2.4 + seed
        c, s = math.cos(az), math.sin(az)
        r = tall * (0.19 + 0.138 * math.sin(j + seed))
        elbow = (
            joint[0] + c * r,
            joint[1] + s * r,
            joint[2] + tall * (0.12 + 0.15 * c),
        )
        crown = (
            elbow[0] + c * 0.08,
            elbow[1] + s * 0.08,
            elbow[2] + tall * (0.32 + 0.18 * s),
        )
        branch(art, joint, elbow, 0.041, 0.038, dark, lin(0x774621), 4)
        branch(art, elbow, crown, 0.047, 0.069, dark, gold, 4)
        for p in range(5 if abs(left) < 15 else 3):
            dx = 0.17 * math.cos(az + 2.4 * p)
            dy = 0.17 * math.sin(az + 2.4 * p)
            tip = (
                crown[0] + dx,
                crown[1] + dy,
                crown[2] + 0.14 + 0.12 * math.cos(j + 3 * p),
            )
            branch(art, crown, tip, 0.047, 0.073, gold, cream, 4)
            art.tube(tip, 0.079, 0.026, 0.115, cream, lin(0xFFEEB7), 4)
            if abs(left) < 13:
                # Catch the sun on a few spines at the edge of each pale joint.
                for m in range(5):
                    ox = 0.139 * math.cos(m * 1.257)
                    oy = 0.139 * math.sin(m * 1.257)
                    point = (tip[0] + ox, tip[1] + oy, tip[2] + 0.096)
                    foot = (tip[0] + ox * 0.32, tip[1] + oy * 0.32, tip[2] - 0.12)
                    art.face((tip, foot, point), (gold, cream, lin(0xFFF3C8)))


def beds(k, art):
    rng = k.rng
    # Leave routes into the turnouts and the two belayers' stances clear.
    for d in range(0, int(k.length), 6):
        side = rng.choice((-1, 1))
        left = side * rng.uniform(5.47, 39)
        if abs(left) < 21 and any(
            abs(d - m) < 47 for m in (105, 4272, 9818, 12395, 17652, 22334)
        ):
            continue
        x, y, _ = k.road.pos(d, left)
        z = k.height_at(x, y) - 0.11
        tint = lin(rng.choice((0x79804D, 0x7E8058, 0xA59B69, 0xA0894B)))
        for j in range(3):
            a = j * 2.09 + 0.8
            h = rng.uniform(0.34, 0.82)
            ox = x + 0.31 * math.cos(a)
            oy = y + 0.31 * math.sin(a)
            art.tube((ox, oy, z), 0.11, 0.38, h, lin(0x4C352B), tint, 4)
            art.tube((ox, oy, z + h), 0.38, 0.005, 0.23, tint, lin(0xB4AA68), 4)
            if abs(left) < 15:
                rosette(art, (ox, oy, z + h), 0.46, 9, j, True)
        if abs(left) < 15:
            shade(k, art, x, y, 0.95, 0.6)
    for m in (105, 4272, 9818, 12395, 17652, 22334):
        for j in range(47):
            d = m + rng.uniform(-59, 56)
            left = rng.choice((-1, 1)) * rng.uniform(5.36, 7.18)
            if abs(d - 17652) < 3 or 4264 < d < 4278 and left > 0:
                continue
            x, y, _ = k.road.pos(d, left)
            z = k.height_at(x, y)
            shade(k, art, x, y, 0.84, 0.49)
            if j % 3 == 0:
                rosette(art, (x, y, z - 0.04), 0.81, 27, j, True)
                if j % 9 == 0 and m < 16000 and (d < m - 21 or d > m + 5):
                    art.tube(
                        (x, y, z), 0.043, 0.033, 1.66, lin(0x59523B), lin(0x9C9B55), 6
                    )
                    for n in range(14):
                        stem = (
                            x + 0.11 * math.cos(n * 2.4),
                            y + 0.11 * math.sin(n * 2.4),
                            z + 1.13 + 0.042 * n,
                        )
                        art.tube(
                            stem, 0.074, 0.043, 0.135, lin(0xE3BD84), lin(0xFFF1CE), 5
                        )
            else:
                base = lin(0x62574A)
                for a in range(7):
                    offset = 0.064 * a
                    px = x + offset * math.sin(2.4 * a)
                    py = y + offset * math.cos(2.4 * a)
                    h = rng.uniform(0.16, 0.47)
                    art.tube(
                        (px, py, z - 0.048), 0.084, 0.031, h, base, lin(0x88925A), 4
                    )
                    rosette(art, (px, py, z + h * 0.39), h * 0.67, 8, a, True)
                    if j % 5:
                        colour = lin(0xFF9225 if j % 2 else 0xFAD043)
                        art.tube(
                            (px, py, z + h - 0.06),
                            0.028,
                            0.066,
                            0.076,
                            colour,
                            colour,
                            4,
                            colour,
                        )


def plants(k, art):
    b = type(k.B["terrain"])("MojavePlants", "terrain")
    b.colours = []
    b.uvs = []
    k.B["MojavePlants"] = b
    rng = k.rng
    # Keep crossed atlas cards for the distant grove. Stop the Joshua woodland above the basin.
    for d in range(-50, 23700, 13):
        garden = 16930 < d < 18300
        for i in range(17 if garden else 5):
            if d > 16300 and not garden and rng.random() < 0.8:
                continue
            side = rng.choice((-1, 1))
            off = side * rng.uniform(
                6.1 if garden else 8.2 if i == 0 else 25,
                57 if garden else 38 if i == 0 else 179,
            )
            if abs(off) < 35 and any(
                abs(d - m) < 48 for m in (105, 4272, 9818, 12395, 17652, 22334)
            ):
                continue
            x, y, _ = k.road.pos(d + rng.uniform(-6, 6), off)
            z = k.height_at(x, y) - 0.12
            which = 2 if d > 16300 else rng.randrange(2)
            tall = rng.uniform(0.81, 1.84) if which == 2 else rng.uniform(2.46, 7.2)
            if abs(off) < 36:
                shade(k, art, x, y, min(tall * 0.97, abs(off) - 4), tall * 0.19)
            w = tall * (0.44 if which == 2 else 0.54)
            ang = rng.random() * math.pi
            for a in (ang, ang + math.pi / 2):
                dx = w * math.cos(a)
                dy = w * math.sin(a)
                pts = (
                    (x - dx, y - dy, z),
                    (x + dx, y + dy, z),
                    (x + dx, y + dy, z + tall),
                    (x - dx, y - dy, z + tall),
                )
                b.faces.append(tuple(b.v(p) for p in pts))
                b.colours.extend([(1, 1, 1, 1)] * 4)
                u = which / 3
                b.uvs.extend(((u, 0), (u + 1 / 3, 0), (u + 1 / 3, 1), (u, 1)))
    for i, (d, off, h) in enumerate(
        (
            (34, 12, 6.1),
            (54, -14, 7.1),
            (67, 10, 5.9),
            (85, 11, 5.4),
            (91, -18, 6.3),
            (99, 8.2, 7.2),
            (111, -15, 6.3),
            (117, 15, 4.7),
            (122, -8.6, 5.4),
            (140, 9, 6.9),
            (154, -12, 7),
            (4247, -11, 5.3),
            (4270, -12, 5.7),
            (4289, -9, 4.8),
            (4309, 18, 6.1),
            (9773, -17, 7.1),
            (9807, -9, 5.7),
            (9829, 12, 4.8),
            (9846, -12, 5.7),
            (12372, 11, 5.7),
            (12382, -21, 6.1),
            (12415, 12, 5.8),
            (12433, -11, 6.2),
        )
    ):
        joshua(k, art, d, off, h, i)
    for j in range(189):
        d = rng.uniform(17594, 17715)
        off = rng.choice((-1, 1)) * rng.uniform(6.8, 29)
        if off < 0 and (abs(d - 17652) < 2.5 or (17644 < d < 17659 and off > -10)):
            continue
        cholla(k, art, d, off, rng.uniform(0.86, 1.94), j)
    beds(k, art)
    # Small fragments of fallen exfoliation slabs collect in the fine gravel.
    for centre in (95, 4260, 9807, 12390, 17649, 22327):
        for j in range(185):
            d = centre + rng.uniform(-69, 89)
            left = rng.choice((-1, 1)) * rng.uniform(4.97, 17.2)
            if abs(d - 17652) < 6 or 4264 < d < 4278 and left > 0 or abs(d - 12396) < 5:
                continue
            x, y, _ = k.road.pos(d, left)
            z = k.height_at(x, y)
            size = rng.uniform(0.075, min(0.59, 0.09 + (abs(left) - 4.91) * 0.1))
            art.tube(
                (x, y, z - 0.113),
                size,
                size * 0.56,
                size * 0.68 + 0.079,
                lin(0x79504C),
                lin(0xD59D6F),
                5,
                lin(0xEAB980),
            )
            if j % 4 == 0:
                shade(k, art, x, y, size * 1.68, size)
