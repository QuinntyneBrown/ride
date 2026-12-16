"""Dry masonry, volcanic roadside cuts, bridge and memorial for the dam road."""

import math

from worldkit import Painted, lin


def beam(batch, a, b, r, colour, sides=6):
    from mathutils import Vector

    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    v = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized() * r
    u = v.cross(axis)
    last = None
    for k in range(sides + 1):
        angle = k * math.tau / sides
        offset = math.cos(angle) * u + math.sin(angle) * v
        pair = (tuple(a + offset), tuple(b + offset))
        if last:
            batch.face((last[0], pair[0], pair[1], last[1]), (colour,) * 4)
        last = pair


def shelf(rock, x, y, z, radius, rise, angle, colour, *, bias=0.14, top=0.48):
    """Weathered faces taper into an irregular crown. Preserve the ram's ledge."""
    ring = None
    outline = (0.94, 1, 0.81, 0.98, 0.79, 1.13, 0.96, 0.84)
    for f, scale, shear in ((0, 1.13, 0), (0.35, 0.93, 0.16), (0.72, 0.77, -0.17), (1, top, -0.21)):
        rim = []
        for j, size in enumerate(outline):
            a = angle + math.tau * j / len(outline)
            plane = math.cos(a * 2 + 0.4)
            scar = math.sin(a * 3.3 + angle * 5.7)
            r = radius * size * scale * (1 + 0.215 * f * math.cos(3 * a + 7 * f))
            # Limit the relief to a fraction of the slab width so even
            # very tall bluffs read as broad, weathered shelves.
            dz = (
                0
                if bias == 0
                else f * min(radius, rise) * (0.156 * plane + 0.088 * scar - 0.046 * math.sin(7 * a))
            )
            rim.append(
                (
                    x + r * math.cos(a) + radius * bias * shear,
                    y + 0.85 * r * math.sin(a) - radius * bias * 0.42 * f,
                    z + rise * f + dz,
                )
            )
        if ring:
            for j in range(8):
                v = (j + 1) % 8
                gain = 0.58 + 0.54 * max(0, math.cos(angle + j * math.pi / 4 - 1.26))
                tone = tuple(gain * c for c in colour[:3]) + (1.0,)
                shade = tuple(0.79 * c for c in tone[:3]) + (1.0,)
                rock.face((ring[j], ring[v], rim[v]), (shade, shade, tone))
                rock.face((ring[j], rim[v], rim[j]), (tone,) * 3)
        ring = rim
    cornice = tuple(c * 1.372 for c in colour[:3]) + (1.0,)
    centre = (x - 0.21 * radius * bias, y - 0.42 * radius * bias, z + rise)
    for i in range(8):
        rock.face((rim[i - 1], rim[i], centre), (cornice, cornice, colour))


def shoreline(k, art, rock, pos):
    # A low, stranded basalt spur breaks up the straight waterline. Unlike the
    # dry shelves uphill, the bleached band on every rock is at the same height.
    for x, y, radius, h in (
        (9902, -1232, 72, 29),
        (9966, -1197, 32, 17),
        (9842, -1276, 63, 46),
        (9815, -1223, 25, 20),
    ):
        previous = None
        for z, size in ((339, 1), (351, 0.93), (357, 0.71), (357 + h * 0.55, 0.55), (357 + h, 0.29)):
            points = []
            for j in range(15):
                a = math.tau * j / 15
                width = radius * size * (1 + 0.143 * math.sin(a * 6))
                up = 0 if z <= 357 else 0.16 * h * math.cos(4 * a)
                points.append((x + math.cos(a) * width, y + math.sin(a) * width * 0.77, z + up))
            if previous:
                c = lin(0xE1D3B3 if z <= 357 else 0x6B413A)
                for j in range(15):
                    shade = tuple(v * (0.876 + 0.194 * math.cos(j * 1.2)) for v in c[:3]) + (1.0,)
                    rock.face((previous[j - 1], previous[j], points[j], points[j - 1]), (shade,) * 4)
            previous = points
        rock.face(points, (lin(0x95584C),) * 15)
    # Yellow brittlebush flowers above silvery foliage on the gravel verge.
    for d, v in (
        (93, -8.021),
        (101, -6.08),
        (10638, -5.93),
        (10641, -6.56),
        (10635, 6.27),
        (10698, 5.62),
        (5104, 5.72),
        (5133, 6.91),
    ):
        x, y = pos(d, v)
        z = k.height_at(x, y)
        sage = lin(0x829655)
        gold = lin(0xFFD737)
        for j in range(13):
            spread = 0.128 * math.sqrt(j)
            u = x + spread * math.cos(j * 2.4)
            w = y + spread * math.sin(j * 2.4)
            high = 0.27 + 0.096 * math.cos(j * 0.83) - 0.21 * spread
            foot = k.height_at(u, w)
            art.tube((u, w, foot - 0.15), 0.084, 0.177, high + 0.11, sage, lin(0x93AC6B), 6)
            art.tube(
                (u, w, foot + high - 0.04), 0.177, 0.064, 0.147, lin(0x93AC6B), lin(0xB8BD8B), 6, lin(0xAED272)
            )
            tip = (u, w, foot + high + 0.26)
            beam(art, (x, y, z), tip, 0.014, sage, 4)
            art.tube(tip, 0.036, 0.076, 0.052, gold, gold, 7, gold)


def scrub(k, art, rock, pos, direction, elevation):
    rng = k.rng
    stem = lin(0x956538)
    chips = [lin(c) for c in (0x654638, 0x81594A, 0x996648, 0xAB7452, 0xBC9671)]
    heads = [lin(c) for c in (0x656A2F, 0x6F7C2C, 0x737A3C, 0x79803A)]
    # Loose green creosote and compact silver bursage with sand between them.
    for d in range(-36, 13205, 11):
        if 4650 < d < 5200:
            continue
        for sign in (-1, 1):
            station = d + rng.uniform(-4.5, 4.5)
            if (
                sign > 0
                and (4035 < station < 4700 or 93 < station < 141)
                or sign < 0
                and (87 < station < 102 or 2319 < station < 2341 or 10620 < station < 10722)
            ):
                continue
            width = rng.uniform(6.35, 14)
            x, y = pos(station, sign * width)
            z = k.height_at(x, y) - 0.119
            h = rng.uniform(0.42, 1.06)
            if rng.random() < 0.52:
                head = rng.choice(heads)
                for j in range(6):
                    a = j * 1.047 + rng.uniform(-0.24, 0.24)
                    dx, dy = h * math.cos(a), h * math.sin(a)
                    reach = rng.uniform(0.51, 1.04)
                    tip = (x + 0.64 * dx, y + 0.64 * dy, z + reach * h)
                    beam(art, (x, y, z), tip, 0.026, stem, 4)
                    art.tube(
                        (x + 0.49 * dx, y + 0.49 * dy, z + 0.56 * reach * h),
                        0.129 * h,
                        0.24 * h,
                        0.40 * h,
                        head,
                        head,
                        5,
                        head,
                    )
                    if j % 3 == 1:
                        gold = lin(0xEFBD23)
                        art.tube(tip, 0.066 * h, 0.044 * h, 0.069 * h, gold, gold, 5, gold)
            else:
                leaf = lin(rng.choice((0x8B936C, 0x919877, 0x7D8669, 0xB0A783)))
                for j in range(6):
                    dx = 0.28 * h * math.cos(2.4 * j)
                    dy = 0.28 * h * math.sin(2.4 * j)
                    px, py = x + dx, y + dy
                    foot = k.height_at(px, py) - 0.09
                    art.tube((px, py, foot), 0.23 * h, 0.32 * h, 0.35 * h, leaf, leaf, 6)
                    art.tube(
                        (px, py, foot + 0.35 * h),
                        0.32 * h,
                        0.105 * h,
                        h * rng.uniform(0.17, 0.39),
                        leaf,
                        leaf,
                        6,
                        leaf,
                    )
            # Angular chips slumped at the base of the road cut.
            for i in range(4):
                x, y = pos(station + rng.uniform(-5, 5), sign * rng.uniform(5.29, 9.3))
                r = rng.uniform(0.064, 0.39)
                art.tube(
                    (x, y, k.height_at(x, y) - r * 0.43),
                    r,
                    0.55 * r,
                    r * 1.15,
                    rng.choice(chips),
                    rng.choice(chips),
                    5,
                    rng.choice(chips),
                )

    # A handful of open V-shaped shrubs on the turnout shoulders. Split the
    # branch tips into green, waxy leaflets around the much smaller flowers.
    bark = lin(0x846039)
    leaf = lin(0x62742D)
    buds = lin(0x9AAB44)
    petals = lin(0xF7D226)
    for d, off, height in (
        (88, 6.71, 1.11),
        (99, 7.7, 0.81),
        (2316, 6.34, 0.88),
        (2322, 6.84, 0.72),
        (2353, 9.6, 1.27),
        (4347, -6.4, 1.31),
        (4351, -7.3, 1.03),
        (4353, -6.11, 0.63),
        (5096, 6.42, 0.83),
        (5112, 6.5, 0.65),
        (5119, 8.56, 1.17),
        (10638, 6.25, 1.08),
        (10647, 8.01, 1.06),
    ):
        x, y = pos(d, off)
        z = k.height_at(x, y)
        for j in range(9):
            a = d + j * 2.4
            r = height * (0.31 + 0.113 * math.cos(a * 4.56))
            dx, dy = r * math.sin(a), r * math.cos(a)
            fork = (x + dx, y + dy, z + 0.41 * height)
            beam(art, (x + 0.28 * dx, y + 0.28 * dy, z - 0.204), fork, 0.0196 * height, bark, 4)
            for side in (-1, 1):
                tx = x + 1.53 * dx + side * 0.55 * dy
                ty = y + 1.53 * dy - side * 0.55 * dx
                tz = z + height * (0.829 + 0.16 * math.cos(a + side))
                beam(art, fork, (tx, ty, tz), 0.011 * height, bark, 3)
                for t in (0.42, 0.62, 0.88):
                    tip = (
                        fork[0] + (tx - fork[0]) * t,
                        fork[1] + (ty - fork[1]) * t,
                        fork[2] + (tz - fork[2]) * t,
                    )
                    art.tube(tip, height * 0.081, height * 0.044, 0.083 * height, leaf, buds, 4, buds)
                if j % 2:
                    art.tube((tx, ty, tz), 0.031, 0.042, 0.037, petals, petals, 6, petals)

    # Varying slabs make up the rock cuts. Their feet must reach the low side
    # of a steep slope, but their full radius must remain outside the roadway.
    for d in range(-30, 13200, 25):
        for sign in (-1, 1):
            if 4020 < d < 5310 or sign < 0 and (d > 4030 or 2190 < d < 2475):
                continue
            if rng.random() < 0.22:
                continue
            a = direction(d)
            for j in range(rng.randrange(2, 5)):
                radius = rng.uniform(2.3, 7.6)
                offset = sign * (8.6 + 1.53 * radius + rng.uniform(0.4, 8.8))
                station = d + rng.uniform(-8, 8)
                if sign > 0 and 93 < station < 146:
                    offset += 7.5
                x, y = pos(station, offset)
                z = k.height_at(x, y)
                base = min(elevation(station) - 1.13, z - max(radius * 1.53, 4.12))
                lift = rng.uniform(1.03, 4.7) + 0.48 * radius
                shelf(
                    rock,
                    x,
                    y,
                    base,
                    radius,
                    z + lift - base,
                    a + 0.57 * j,
                    rng.choice(chips),
                    bias=0.82,
                    top=rng.uniform(0.34, 0.73),
                )

    # The flat ledge is shared with the animated ram. The little saddle
    # behind it leaves sky between the horns and the far side of the bend.
    x, y = pos(2328, -7.4)
    z = elevation(2328)
    shelf(rock, x, y, z - 1.14, 1.92, 4.62, 0.73, lin(0x704F42), bias=0, top=0.91)
    for i in range(13):
        d = 2321 + 1.27 * i
        x, y = pos(d, -10.75 - 0.36 * math.sin(i))
        shelf(
            rock,
            x,
            y,
            z - 1.73,
            2.1,
            2.95 + 0.56 * math.sin(i) + 1.384 * math.exp(-(((i - 5) / 3) ** 2)),
            i,
            lin(0x84513B),
        )

    # Broken volcanic outcrops at the first pullout. Use a taller silhouette
    # than the much lower apron of broken rock beside the highway.
    for i in range(19):
        d = 126 + i * 3.05
        x, y = pos(d, 23.4 + 4.8 * math.cos(i * 0.53))
        shelf(
            rock,
            x,
            y,
            elevation(d) - 2,
            4.3,
            12.7 + 3.28 * math.sin(i * 0.73) + 4.92 * math.cos(i * 0.3),
            i,
            lin(0x59362D),
            top=0.66,
        )


def masonry(k, art, pos, direction, elevation):
    rng = k.rng
    stones = [lin(c) for c in (0x78594A, 0x97705B, 0x9A765C, 0x6A5142, 0xB48B70, 0x846559)]
    joints = lin(0xC0A27C)
    coping = lin(0xE9CEAA)
    for start, stop, off in (
        (182, 392, -5.65),
        (490, 806, 5.77),
        (1445, 1620, -5.7),
        (2190, 2470, -5.75),
        (3072, 3308, 5.69),
        (4092, 4656, 5.78),
        (5920, 6220, -5.7),
        (7860, 8166, -5.7),
        (9530, 9800, -5.72),
        (11460, 11795, -5.75),
    ):
        sign = 1 if off > 0 else -1
        h = 0.53 if start == 4092 else 0.86
        for d in range(start, stop, 3):
            a = direction(d)
            z = elevation(d)
            x, y = pos(d, off)
            low = min(z - 0.25, k.height_at(x, y) - 0.19)
            art.box((x, y, low), (3.16, 0.54, z + h - 0.09 - low), a, joints)
            art.box((x, y, z + h - 0.09), (3.12, 0.67, 0.143), a, coping)
            if not 2188 < d < 2480:
                continue
            # Three staggered courses of fieldstone on the rider-facing wall.
            for row in range(3):
                u = -1.52
                while u < 1.45:
                    end = min(1.53, u + rng.uniform(0.38, 0.82))
                    px, py = pos(d + (u + end) / 2, off - 0.28 * sign)
                    art.box(
                        (px, py, z + 0.251 * row),
                        (end - u - 0.02, 0.153, rng.uniform(0.209, 0.243)),
                        a,
                        rng.choice(stones),
                    )
                    u = end


def bypass(k, rock, centre):
    bridge = Painted(k, "peaks")
    bridge.b.name = "BypassArch"
    concrete = lin(0xF5E5C9)
    edge = lin(0xE6CDAA)
    shadow = lin(0xB49877)
    cx, cy = centre
    cx += 31
    cy += 306
    foot = 332

    def arch(u):
        return foot + 91 * (1 - (u / 171) ** 2)

    def rib(u, offset, depth):
        return (cx + u, cy + offset, arch(u) + depth)

    # Each rib has a box section. Keep clear air between the beams and
    # through the spandrels, and a narrow shadow below the deck edge.
    for off in (-7.8, 7.8):
        for j in range(60):
            u, v = -171 + 5.7 * j, -171 + 5.7 * (j + 1)
            a, b = off - 2.56, off + 2.56
            top, low = 3.68, -3.67
            for left, right in ((a, b), (b, a)):
                bridge.face(
                    (rib(u, left, low), rib(v, left, low), rib(v, left, top), rib(u, left, top)),
                    (edge, edge, concrete, concrete),
                )
                level = top if left == a else low
                tone = concrete if left == a else shadow
                bridge.face(
                    (rib(u, left, level), rib(u, right, level), rib(v, right, level), rib(v, left, level)),
                    (tone,) * 4,
                )
        for j in range(-4, 5):
            u = j * 34.2
            bottom = arch(u) + 2.71
            bridge.box((cx + u, cy + off, bottom), (3.52, 3.78, 438 - bottom), 0, edge)
            bridge.box((cx + u, cy + off, 434), (6.1, 4.1, 4.2), 0, concrete)
            if j and off < 0:
                bridge.box((cx + u, cy, bottom - 1.46), (4.3, 16.26, 2.22), 0, shadow)
    for side in (-1, 1):
        # Battered rock at each springing and anchored approach piers.
        for j in range(5):
            x = cx + side * (203 + 24 * j)
            y = cy - 8 + 12 * math.sin(3.25 * j)
            shelf(rock, x, y, 164, 46 + 3 * j, 168 + 18 * j, j * 0.82, lin(0x633B35), top=0.6)
        for i in range(18):
            # The west approach disappears into a descending, broken ridge.
            x = cx + side * (289 + i * 13)
            y = cy + 24 * math.sin(i * 0.64) + i * 3
            cap = 267 + 17 * math.cos(i * 0.61) + 6 * math.sin(i * 2.73) - i * 3.12
            shelf(rock, x, y, 161, 72, cap, i * 0.53, lin(0x693E37), top=0.53)
            shelf(rock, x, y - 57, 161, 54, cap * 0.73, i * 0.38, lin(0x724736), top=0.41)
        # Both ribs spring from the same seat buried in the wall.
        x = cx + side * 172
        shelf(rock, x, cy, 158, 43, 153, side * 0.9, lin(0x5F4338), top=0.72)
        bridge.box((x, cy, 261), (14, 27, 72), 0, shadow)
        for u in (171, 206, 241, 276):
            x = cx + side * u
            for off in (-7.8, 7.8):
                low = 331 if u == 171 else min(341, k.height_at(x, cy + off) - 1)
                bridge.box((x, cy + off, low), (3.86, 4.46, 438 - low), 0, edge)
                bridge.box((x, cy + off, 434), (6.1, 4.1, 4.2), 0, concrete)
        bridge.box((cx + side * 291, cy, 281), (15, 27, 157), 0, shadow)
    bridge.box((cx, cy, 436.5), (594, 21, 4.05), 0, shadow)
    bridge.box((cx, cy, 440.5), (597, 26.4, 1.57), 0, concrete)
    for off in (-12.7, 12.7):
        bridge.box((cx, cy + off, 441.9), (597, 0.89, 1.52), 0, edge)
        beam(bridge, (cx - 298, cy + off, 444), (cx + 298, cy + off, 444), 0.147, shadow)


def power_lines(k, art, pos):
    metal = lin(0x605F57)
    foot = lin(0xB49C81)
    previous = None
    for d, u, h in (
        (4210, -39, 33),
        (4420, -56, 41),
        (4625, -80, 39),
        (5095, 79, 43),
        (5260, 118, 46),
        (5420, 112, 40),
        (5760, 105, 39),
    ):
        x, y = pos(d, u)
        piers = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                low = k.height_at(x + sx * 3.5, y + sy * 3.5)
                piers.append((sx, sy, low))
        z = max(f[2] for f in piers) + 0.72
        for sx, sy, low in piers:
            px, py = x + sx * 3.5, y + sy * 3.5
            art.box((px, py, low - 1.7), (1.75, 1.75, z - low + 1.73), 0, foot)
            beam(art, (px, py, z), (x + sx * 0.82, y + sy * 0.82, z + h), 0.218, metal)
        for j in range(6):
            t = j / 6
            end = (j + 1) / 6
            r = 3.5 * (1 - t) + 0.82 * t
            r2 = 3.5 * (1 - end) + 0.82 * end
            for side in (-1, 1):
                for diagonal in (-1, 1):
                    beam(
                        art,
                        (x + diagonal * r, y + side * r, z + t * h),
                        (x - diagonal * r2, y + side * r2, z + end * h),
                        0.103,
                        metal,
                    )
                    beam(
                        art,
                        (x + side * r, y + diagonal * r, z + t * h),
                        (x + side * r2, y - diagonal * r2, z + end * h),
                        0.103,
                        metal,
                    )
        levels = [(x + v, y, z + h - 3) for v in (-8, 0, 8)]
        beam(art, levels[0], levels[-1], 0.35, metal)
        for end in (levels[0], levels[-1]):
            beam(art, (x, y, z + h - 7), end, 0.2, metal)
        if previous:
            for p, q in zip(previous, levels):
                old = p
                for j in range(1, 15):
                    t = j / 14
                    pt = tuple(
                        p[i] * (1 - t) + q[i] * t - (5.85 * math.sin(math.pi * t) if i == 2 else 0)
                        for i in range(3)
                    )
                    beam(art, old, pt, 0.067, lin(0x474447), 4)
                    old = pt
        # The long gap across the inlet has no support. End the line at
        # the Arizona abutment and start a new run above the Nevada plaza.
        previous = None if d == 4625 else levels


def lettering(batch, centre, normal, width, height, uv):
    """One part of the atlas, oriented towards riders approaching from behind."""
    x, y, z = centre
    u, v = normal
    x0, y0, x1, y1 = uv

    def at(t, h):
        return (x - v * t * width, y + u * t * width, z + h * height)

    batch.face((at(-0.5, 0), at(0.5, 0), at(0.5, 1), at(-0.5, 1)), (lin(0xFFFFFF),) * 4)
    batch.b.uvs.extend([(x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)])


def welcome(k, art, signs, pos, direction, elevation):
    brown = lin(0x582D17)
    stone = lin(0xAD8F6A)
    d = 118
    a = direction(d)
    x, y = pos(d, 9.56)
    z = elevation(d)
    for i in (-1, 1):
        px, py = pos(d, 9.56 + i * 2.27)
        bottom = k.height_at(px, py)
        art.box((px, py, bottom - 0.46), (0.53, 0.53, 0.88), a, stone)
        art.box((px, py, bottom - 0.19), (0.256, 0.248, z + 2.28 - bottom), a, brown)
    art.box((x, y, z + 1.32), (0.34, 6.69, 2.46), a, brown)
    face = (x - 0.18 * math.cos(a), y - 0.18 * math.sin(a), z + 1.37)
    lettering(signs, face, (-math.cos(a), -math.sin(a)), 6.59, 2.36, (0, 0.5, 1, 0.85))


def sidewalk(art, signs, pos, direction, elevation):
    stone = lin(0xD1BDA2)
    coping = lin(0xEFE3C9)
    bronze = lin(0x37504C)
    for off in (-7.22, 7.22):
        # Follow both radii of the crest. The rider-side top of the kerb
        # is exactly the level used for the visitor's planted foot.
        sign = -1 if off < 0 else 1
        for d in range(4696, 5092, 4):
            for u, v, base, top, tone in (
                (4.655, 7.38, -0.64, 0.195, stone),
                (4.655, 4.85, 0.183, 0.199, coping),
                (6.88, 7.53, -0.43, 1.154, stone),
                (6.795, 7.59, 1.154, 1.292, coping),
            ):

                def corner(at, side, h, sign=sign):
                    return (*pos(at, side * sign), elevation(at) + h)

                x, y, p, q = corner(d, u, top), corner(d, v, top), corner(d + 4, v, top), corner(d + 4, u, top)
                art.face((x, y, p, q) if sign < 0 else (q, p, y, x), (tone,) * 4)
                shade = tuple(c * 0.71 for c in tone[:3]) + (1.0,)
                for width, a, b in ((u, x, q), (v, y, p)):
                    wall = (corner(d, width, base), corner(d + 4, width, base), b, a)
                    if (width == u) == (sign > 0):
                        art.face(wall, (shade, shade, tone, tone))
                    else:
                        art.face(wall[::-1], (tone, tone, shade, shade))
                if d == 4696:
                    art.face((x, y, corner(d, v, base), corner(d, u, base)), (tone,) * 4)
                if d == 5088:
                    art.face((q, p, corner(d + 4, v, base), corner(d + 4, u, base)), (tone,) * 4)
            # Individual joints and set-back parapet pilasters.
            x, y = pos(d, 5.85 * sign)
            art.box((x, y, elevation(d) + 0.192), (0.038, 1.96, 0.008), direction(d), lin(0x988065))
            if d % 12 == 0:
                art.box((*pos(d, off), elevation(d) + 0.19), (0.65, 0.846, 1.18), direction(d), coping)
        for d in range(4702, 5092, 24):
            x, y = pos(d, off)
            z = elevation(d) + 1.21
            art.tube((x, y, z), 0.249, 0.132, 0.41, bronze, bronze, 8)
            art.tube((x, y, z + 0.37), 0.14, 0.095, 2.6, bronze, bronze, 8)
            art.tube((x, y, z + 2.96), 0.17, 0.21, 0.176, bronze, bronze, 8)
            art.tube((x, y, z + 3.13), 0.186, 0.238, 0.641, lin(0xEDCF96), lin(0xFFF4D1), 8)
            art.tube((x, y, z + 3.77), 0.277, 0.16, 0.157, bronze, bronze, 8, bronze)
            art.tube((x, y, z + 3.926), 0.084, 0.013, 0.251, bronze, bronze, 8, bronze)
        # A narrow line across the pavement marks the state boundary.
        a = direction(4890)
        art.box((*pos(4890, 5.82 * sign), 373.193), (0.134, 2.11, 0.017), a, lin(0xBA8342))
        x, y = pos(4890, off)
        art.box((x, y, 374.25), (0.46, 1.79, 0.916), a, bronze)
        lettering(
            signs,
            (x - 0.24 * math.cos(a), y - 0.24 * math.sin(a), 374.351),
            (-math.cos(a), -math.sin(a)),
            1.72,
            0.659,
            (0, 0.85, 0.5, 1),
        )


def intakes(k, art, signs, pos):
    crown = Painted(k, "neon-lime")
    crown.b.name = "IntakeCrown"
    sun = lin(0xF4E9D0)
    shade = lin(0xBDA488)
    metal = lin(0x48534F)
    glass = lin(0x234253)
    for idx, (d, off) in enumerate(((4752, -24), (4794, -65), (5005, -22), (5028, -51))):
        x, y = pos(d, off)
        art.tube((x, y, 339), 8.14, 7.16, 43, shade, sun, 24, sun)
        for j in range(16):
            a = j * math.tau / 16
            art.box((x + 7.4 * math.cos(a), y + 7.4 * math.sin(a), 340), (1.93, 0.92, 41.03), a, lin(0xE4CCAA))
        cap = crown if idx == 2 else art
        for z, r, h, c in (
            (380.36, 8.47, 0.63, shade),
            (380.96, 8.76, 1.1, sun),
            (382.06, 7.29, 0.39, shade),
            (382.44, 6.56, 4.9, glass),
            (387.3, 6.89, 0.42, metal),
            (387.72, 7.49, 0.38, sun),
            (388.1, 7.16, 1.28, sun),
            (389.38, 5.6, 0.94, lin(0xE9DABE)),
            (390.32, 4.29, 0.551, metal),
        ):
            cap.tube((x, y, z), r, r - 0.031, h, c, c, 32, c)
        for j in range(24):
            a = math.tau * j / 24
            cap.box(
                (x + 6.51 * math.cos(a), y + 6.51 * math.sin(a), 382.34),
                (0.36, 0.14 if j % 2 else 0.41, 5.26),
                a,
                metal if j % 2 else sun,
            )
        cap.tube((x, y, 384.13), 6.631, 6.631, 0.161, metal, metal, 32)
        cap.tube((x, y, 385.96), 6.631, 6.631, 0.121, metal, metal, 32)
        # A sapphire dial on each of the two nearer towers. The two
        # glazed drums further out in the lake have no clock.
        if idx in (0, 2):
            tx, ty = pos(d - 86)
            a = math.atan2(ty - y, tx - x)
            u, v = math.cos(a), math.sin(a)
            art.box((x + 7.49 * u, y + 7.49 * v, 371.23), (2.89, 7.04, 16.3), a, sun)
            for side in (-1, 1):
                art.box(
                    (x + 8.88 * u - 3.13 * v * side, y + 8.88 * v + 3.13 * u * side, 371.27),
                    (0.467, 0.5, 16.83),
                    a,
                    lin(0xE8D3AF),
                )
            art.box((x + 7.734 * u, y + 7.734 * v, 387.5), (3.33, 7.06, 0.71), a, sun)
            x0 = idx / 4
            lettering(signs, (x + 8.97 * u, y + 8.97 * v, 380.42), (u, v), 5.47, 6.66, (x0, 0, x0 + 0.5, 0.5))
            art.box((x + 8.95 * u, y + 8.95 * v, 374.87), (0.07, 3.04, 4.61), a, glass)
            for i in range(-3, 4):
                art.box(
                    (x + 9.03 * u - 0.41 * i * v, y + 9.03 * v + 0.41 * i * u, 374.85),
                    (0.16, 0.124, 4.67),
                    a,
                    metal,
                )
        start = pos(d, -7.3)
        yaw = math.atan2(y - start[1], x - start[0])
        length = math.dist(start, (x, y))
        mx, my = (x + start[0]) * 0.5, (y + start[1]) * 0.5
        art.box((mx, my, 372.35), (length, 3.82, 0.84), yaw, sun)
        for v in (-1.79, 1.79):
            art.box((mx - v * math.sin(yaw), my + v * math.cos(yaw), 373.18), (length, 0.3, 1.18), yaw, sun)
        if length > 34:
            art.tube((mx, my, 340), 1.96, 1.34, 32.4, shade, sun, 12)


def elevators(art, pos, direction):
    stone = lin(0xEDDABC)
    light = lin(0xF8EDD5)
    shade = lin(0xB79F82)
    bronze = lin(0x374B44)
    for d in (4726, 4812, 4966, 5054):
        a = direction(d)
        x, y = pos(d, 11.93)

        def local(u, v, h, x=x, y=y, a=a):
            return (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v, 373 + h)

        def block(u, v, h, length, width, height, c, a=a):
            art.box(local(u, v, h), (length, width, height), a, c)

        # The tall downstream shafts are rectangular in plan. Their
        # elevator entrances are recessed inside the two fluted reveals.
        inner = d in (4812, 4966)
        height = 14.44 if inner else 10.86
        block(0, 0, -144, 10.8, 10.4, 144 + height, stone)
        block(0, 0, height, 11.4, 10.8, 0.72, light)
        block(0, 0.19, height + 0.71, 9.33, 9.64, 0.83, stone)
        block(0, 0.19, height + 1.52, 7.07, 7.66, 0.51, shade)
        block(0, -5.23, 0.21, 4.59, 0.28, 7.14, bronze)
        for i in range(-2, 3):
            block(i * 0.87, -5.41, 0.21, 0.13, 0.24, 5.5, shade)
        block(0, -5.89, 5.63, 6.26, 2.11, 0.38, light)
        if inner:
            for i in range(-2, 3):
                block(i * 1.03, -5.28, 8.13, 0.92, 0.28, 4.45, shade)
                for j in range(5):
                    block(i * 1.03, -5.47, 8.39 + 0.77 * j, 0.86 - 0.113 * j, 0.221, 0.26 + 0.06 * abs(i), light)
        for side in (-1, 1):
            block(side * 3.94, -5.14, -30, 1.67, 0.92, height + 30, stone)
            for j in range(-2, 3):
                block(side * 3.94 + j * 0.3, -5.66, 0.47, 0.104, 0.16, height - 0.67, light)
            block(side * 5.42, -0.38, 1.14, 0.21, 3.32, 6.24, bronze)
            for j in range(5):
                block(side * 5.59, -0.38 + j * 0.64 - 1.28, 1.144, 0.22, 0.153, 6.249, stone)
            block(side * 5.42, 1.55, -133, 0.34, 2.6, 133 + height, shade)
            block(side * 5.42, -4.29, -133, 0.43, 1.26, 133 + height, light)
            block(side * 5.42, -0.38, 7.32, 0.36, 3.86, 0.28, light)


def memorial(k, art, pos, elevation, direction):
    x, y = pos(5146, 15.5)
    z = elevation(5146)
    concrete = lin(0xE7D5B0)
    dark = lin(0x262635)
    glint = lin(0x65534C)
    jade = lin(0x327E76)
    patina = lin(0x58998A)
    deep = lin(0x214846)
    brass = lin(0xCA9250)
    plaza = Painted(k, "neon-cyan")
    plaza.b.name = "Terrazzo"
    plaza.b.uvs = []
    a = direction(5146)

    def slab(u, v, h):
        return (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v, z + h)

    art.box(slab(0, 0, -3), (32, 19.2, 3.39), a, concrete)
    plaza.face(
        (slab(-15.74, -9.39, 0.41), slab(15.74, -9.39, 0.41), slab(15.74, 9.39, 0.41), slab(-15.74, 9.39, 0.41)),
        (concrete,) * 4,
    )
    plaza.b.uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
    for d in range(5129, 5164, 2):
        art.box((*pos(d, 5.26), elevation(d) - 1.93), (2.13, 1.16, 2.143), direction(d), concrete)
    # Rotate the pair across the incoming sightline. Both raised, folded
    # wings remain visible from the bend, with the pole between them.
    b = a - 1.32

    def at(u, v, h):
        return (x + math.cos(b) * u - math.sin(b) * v, y + math.sin(b) * u + math.cos(b) * v, z + h)

    art.tube(at(0, 0, 0.41), 0.95, 0.95, 1.02, dark, dark, 16, glint)
    art.tube(at(0, 0, 1.36), 0.41, 0.22, 1.09, glint, brass, 12, brass)
    art.tube(at(0, 0, 2.4), 0.168, 0.076, 14.13, glint, concrete, 12, brass)
    art.tube(at(0, 0, 16.52), 0.168, 0.046, 0.303, brass, brass, 10, brass)
    for row in (-1, 1):
        u = row * 3.67
        art.box(at(u, 0, 0.41), (3.84, 4.27, 0.42), b, glint)
        art.box(at(u, 0, 0.83), (3.54, 3.89, 1.76), b, dark)
        for j in range(11):
            art.box(at(u + (j - 5) * 0.32, -1.94, 0.93), (0.13, 0.17, 1.54), b, glint)
        art.box(at(u, 0, 2.59), (3.73, 4.13, 0.18), b, glint)
        art.box(at(u, 0.08, 2.75), (1.52, 1.24, 1.04), b, deep)
        art.tube(at(u, 0, 3.65), 0.53, 0.83, 1.52, deep, jade, 10, patina)
        art.tube(at(u, -0.11, 5.03), 0.24, 0.24, 0.39, deep, jade, 7)
        art.tube(at(u, -0.17, 5.27), 0.21, 0.358, 0.54, deep, patina, 8, patina)
        art.tube(at(u, -0.17, 5.81), 0.357, 0.219, 0.139, jade, patina, 8, patina)
        for side in (-1, 1):
            p = u + 0.413 * side
            beam(art, at(p, 0, 3.97), at(p, -1.19, 3.92), 0.288, jade)
            beam(art, at(p, -1.19, 3.92), at(p, -1.26, 2.91), 0.212, jade)
            art.box(at(p, -1.48, 2.77), (0.437, 0.837, 0.294), b, brass)
            beam(art, at(u + 0.49 * side, -0.06, 4.94), at(u + 0.993 * side, -0.357, 4.36), 0.183, jade)
            beam(art, at(u + 0.993 * side, -0.357, 4.36), at(u + 0.614 * side, -1.117, 4.045), 0.147, patina)
            base = u + side * 0.404
            tip = u + side * 1.33
            # Raised ribs on the front of the bronze wing give alternating
            # facets of verdigris and shadow. Close the back at the ridge.
            previous = None
            for i in range(8):
                t = i / 7
                rib = (
                    at(base + 0.526 * t * side, 0.41 - 0.18 * math.sin(t * math.pi), 4.77 - 0.707 * t),
                    at(tip + side * (t - 0.51) * 0.828, 1.21 - 0.56 * math.sin(t * math.pi), 12.89 - 1.86 * t**2),
                )
                if previous:
                    art.face((previous[0], rib[0], rib[1], previous[1]), (deep, jade, patina, jade))
                if i % 2 == 0:
                    beam(art, rib[0], rib[1], 0.048, patina)
                previous = rib
            art.face(
                (
                    at(base, 0.41, 4.77),
                    at(tip - side * 0.422, 1.21, 12.89),
                    at(tip + side * 0.406, 1.21, 11.03),
                    at(base + 0.526 * side, 0.41, 4.063),
                ),
                (deep, jade, jade, deep),
            )
