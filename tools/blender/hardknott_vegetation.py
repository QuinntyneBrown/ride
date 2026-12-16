"""From pasture and wooded gills to the broken crags above the tree line."""

import math

from hardknott_stone import SLATE, beam, frame, shade
from worldkit import lin


def farmhouse(f, centre, h, detailed=False):
    art = f.art
    q = frame(centre, h)
    lime = lin(0xE4DFD0)
    slate = lin(0x535D66)
    timber = lin(0x4B4035)
    glass = lin(0x34444A)

    def block(x, y, w, d, high, tone, rise):
        art.box(q(x, y, -2.05), (w, d, high + 2.05), h, tone)
        art.roof(q(x, y, high), w, d, rise, h, slate)
        art.box(q(x, y, high + rise - 0.062), (w + 0.7, 0.24, 0.158), h, lin(0x897165))

    block(0, 0, 12, 6, 5.48, lime, 2.07)
    block(3.7, 4.6, 4.6, 4.3, 4.45, lime, 1.84)
    art.box(q(-5.63, 0, 6.16), (1.08, 0.84, 2.2), h, lime)
    art.box(q(-5.63, 0, 8.31), (1.26, 1, 0.22), h, timber)
    for u in [-5.87, -5.39]:
        art.tube(q(u, 0, 8.5), 0.141, 0.164, 0.422, lin(0x774431), lin(0xA75A47), 7)
    for u, z in [(-3.7, 0.72), (2, 0.72), (4.18, 0.72), (-3.7, 3.23), (3.11, 3.23)]:
        art.box(q(u, -3, z), (1.32, 0.172, 1.7), h, timber)
        art.box(q(u, -3.105, z + 0.056), (1.16, 0.064, 1.473), h, glass)
        if detailed:
            art.box(q(u, -3.155, z + 0.07), (0.069, 0.048, 1.45), h, lime)
            for i in range(3):
                art.box(
                    q(u, -3.154, z + 0.436 * i + 0.23), (1.19, 0.052, 0.069), h, lime
                )
            art.box(q(u, -3.11, z - 0.07), (1.51, 0.32, 0.11), h, slate)
    art.box(q(-0.95, -3.72, -0.5), (2.28, 1.47, 3.19), h, lime)
    art.roof(q(-0.95, -3.72, 2.69), 1.43, 2.28, 0.92, h + math.pi / 2, slate)
    art.box(q(-0.95, -4.47, -0.13), (1.17, 0.19, 2.38), h, lin(0x255275))
    block(-9.13, 0.54, 6.13, 5.07, 3.14, lin(0x9B998E), 1.61)
    block(-19.53, 1.09, 14.7, 6.1, 3.77, lin(0x8E8E82), 2.03)
    for u in (-8.79, -14.39, -19.53, -24.54):
        w, high = (3.16, 3.5) if u == -19.53 else (1.45, 2.15)
        art.box(q(u, -1.96, -0.36), (w, 0.19, high + 0.36), h, timber)
        art.box(q(u, -2.061, high), (w + 0.36, 0.16, 0.193), h, lin(0x34342D))
        if detailed:
            for i in range(1, 7):
                art.box(
                    q(u - w * 0.5 + i * w / 7, -2.064, -0.31),
                    (0.034, 0.048, high + 0.29),
                    h,
                    lin(0x332F29),
                )
    for u in (-8.79, -14.39, -16.47, -22.53, -24.54):
        art.box(q(u, -2.02, 2.61), (0.143, 0.155, 0.524), h, glass)
    if detailed:
        for u in (-26.79, -12.45):
            for j in range(7):
                art.box(
                    q(u, -1.876, 0.52 * j),
                    (0.52 if j % 2 else 0.34, 0.42, 0.412),
                    h,
                    lin(0xADA696),
                )
        for i in range(9):
            art.box(
                q(0, -3.255 + 0.35 * i, 5.485 + 0.216 * i),
                (12.55, 0.23, 0.04),
                h,
                lin(0x64707A),
            )


def fields(f):
    x, y, _ = f.at(161, 17)
    farmhouse(f, (x, y, f.height(x, y)), f.bearing(161) - 0.25, True)
    for start, end, left, height in (
        (12, 94, 4.49, 0.97),
        (20, 68, -4.6, 1.07),
        (111, 121, 4.49, 0.86),
        (135, 186, -4.66, 1.02),
        (195, 255, 4.43, 1),
        (905, 985, -4.44, 0.88),
        (1400, 1465, -4.49, 1.12),
        (1724, 1840, 4.4, 1.11),
        (3150, 3210, 4.45, 1.14),
        (3230, 3273, -4.41, 0.89),
        (5194, 5260, -4.5, 0.85),
        (6975, 7025, -4.6, 0.95),
        (7365, 7394, -4.61, 0.84),
        (8268, 8304, 4.57, 0.84),
        (9490, 9570, 4.59, 0.87),
        (9816, 9910, -4.53, 0.95),
        (9928, 10031, 4.65, 1.06),
        (10140, 10200, -4.55, 1.04),
    ):
        f.boundary(start, end, left, height)
    for d, side in (
        (46, -1),
        (217, 1),
        (660, -1),
        (916, -1),
        (1400, -1),
        (1731, 1),
        (1785, 1),
        (2240, 1),
        (3150, 1),
        (3230, -1),
        (3480, -1),
        (5178, -1),
        (6446, 1),
        (8265, 1),
        (8918, -1),
        (9525, 1),
        (9824, -1),
        (9933, 1),
        (10141, -1),
    ):
        f.field(d, side, f.rng.uniform(34, 59), f.rng.uniform(33, 70))
    for d, left in (
        (366, 34),
        (1810, -39),
        (2252, 63),
        (9915, 32),
        (10074, -37),
        (10205, 28),
    ):
        x, y, _ = f.at(d, left)
        farmhouse(
            f,
            (x, y, f.height(x, y)),
            f.bearing(d) - (math.pi if left < 0 else 0) + 0.21,
        )
    for x, y in (
        (-194, 110),
        (-358, 242),
        (-184, 350),
        (-721, 1370),
        (-870, 1510),
        (-720, 1790),
    ):
        farmhouse(f, (x, y, f.height(x, y)), 0.12)
        for j in range(2):
            yy = y - 20 + 54 * j
            for i in range(12):
                xx = x + 8 * i - 21
                f.art.box(
                    (xx, yy, f.height(xx, yy) - 1.3),
                    (8.2, 0.88, 2.25),
                    0,
                    lin(0x72786C),
                )


def outcrops(f):
    """Stepped Borrowdale volcanic crags, tilted along a shared bedding plane."""
    rng = f.rng
    # A dark gill to one side of the pass. The high ridge is broken into
    # ledges, with fallen blocks below and lichens on the weathered tops.
    for d, side, run in (
        (268, 1, 20),
        (950, 1, 9),
        (1460, 1, 14),
        (1822, -1, 11),
        (2370, -1, 12),
        (3210, 1, 8),
        (3357, 1, 16),
        (3464, 1, 9),
        (4132, -1, 21),
        (4780, 1, 11),
        (5344, 1, 21),
        (5610, -1, 16),
        (6084, 1, 14),
        (6422, 1, 14),
        (7100, 1, 16),
        (7241, -1, 17),
        (7382, 1, 25),
        (7420, 1, 14),
        (7511, -1, 20),
        (7660, 1, 10),
        (7828, 1, 9),
        (8040, -1, 14),
        (8367, -1, 17),
        (8686, 1, 15),
        (9160, -1, 21),
        (9740, 1, 14),
        (9916, 1, 9),
    ):
        for j in range(run):
            at = d + 2.1 * j + rng.uniform(-1, 1)
            if 7408 < at < 7438 and 7419 < d:
                continue
            size = rng.uniform(1.64, 4.42) + 0.64 * math.sin(j / 3)
            off = rng.uniform(10.1, 17.7)
            angle = f.bearing(at) + side * 0.29
            for n in range(3):
                x, y, z = f.at(at + 1.06 * n, (off + 2.24 * n) * side)
                _, _, gap = f.road.tree.find((x, y, 0))
                if gap < 9:
                    continue
                colour = rng.choice((0x60615F, 0x786D68, 0x838181, 0x826D59, 0x72705F))
                f.outcrop(
                    (x, y, z - size * 0.54 + n * 0.29),
                    angle + rng.uniform(-0.29, 0.18),
                    1.68 * size,
                    size * 1.09,
                    size * 1.32,
                    colour,
                )
            for n in range(5):
                x, y, z = f.at(
                    at + rng.uniform(-1.1, 1.1), side * rng.uniform(4.99, 8.65)
                )
                r = rng.uniform(0.13, 0.76)
                f.stone(
                    (x, y, z - 0.38 * r),
                    angle + rng.uniform(-0.56, 0.56),
                    r * 1.26,
                    r,
                    r * 0.88,
                    lean=0.15,
                )
    # The pass has short bare stretches between clusters of fractured stone.
    for d in range(258, 10370, 9):
        if 3242 < d < 3353:
            continue
        side = rng.choice((-1, 1))
        off = rng.uniform(21, 104)
        x, y, z = f.at(d, off * side)
        _, _, gap = f.road.tree.find((x, y, 0))
        if gap < 16:
            continue
        scale = rng.uniform(0.71, 2.26) if d < 6000 else rng.uniform(1.5, 5.82)
        if d % 5 == 0:
            scale *= 1.6
        for i in range(rng.randint(1, 3)):
            point = (x + i * scale * 0.71, y + 0.43 * scale * i, z - 0.55 * scale)
            f.outcrop(
                point,
                0.21 + rng.uniform(-0.54, 0.48),
                scale * 2.53,
                scale * 1.57,
                scale * 1.08,
                rng.choice(SLATE),
            )
            scale *= 0.73


def tree(f, d, off, size):
    """A forked trunk and overlapping lobes of different species and ages."""
    x, y, z = f.at(d, off)
    _, _, gap = f.road.tree.find((x, y, 0))
    if gap < 5 + size * 0.35:
        return
    rng = f.rng
    art = f.art
    q = frame((x, y, z), rng.random() * math.tau)
    c = lin(rng.choice((0x647937, 0x998331, 0x828438, 0x667B3F, 0x9F6F36, 0x566D45)))
    beam(
        art,
        q(0, 0, -size * 0.31),
        q(size * 0.063, 0, size * 0.56),
        size * 0.042,
        0x514234,
        0.024 * size,
        7,
    )
    # Simplify the crowns on the far side of the meadows.
    far = abs(off) > 25
    branches = 3 if far else 5
    sides = 5 if far else 7
    for i in range(branches + 1):
        a = math.tau * i / branches
        tip = i == branches
        dx, dy = (
            (0, 0) if tip else (math.cos(a) * size * 0.243, math.sin(a) * size * 0.243)
        )
        high = size * (0.881 if tip else rng.uniform(0.481, 0.728))
        if not tip:
            beam(
                art,
                q(0.031 * size, 0, size * 0.271),
                q(dx, dy, high),
                size * 0.023,
                0x433832,
                0.02,
                5,
            )
        old = None
        base = c
        radius = rng.uniform(0.195, 0.279) * size
        for up, r in ((-0.76, 0.33), (-0.12, 1), (0.6, 0.8), (1.06, 0.24)):
            ring = []
            for j in range(sides):
                angle = j * math.tau / sides
                s = r * radius * rng.uniform(0.74, 1.23)
                ring.append(
                    q(
                        dx + s * math.cos(angle),
                        dy + s * math.sin(angle),
                        high + radius * (up + rng.uniform(-0.18, 0.18)),
                    )
                )
            t = shade(c, 0.92 + 0.61 * up)
            if old:
                for j in range(sides):
                    glint = shade(t, rng.uniform(0.81, 1.32))
                    art.face(
                        (old[j - 1], old[j], ring[j], ring[j - 1]),
                        (base, base, glint, t),
                    )
            old, base = ring, t
        art.face(ring, (t,) * sides)
        if abs(off) < 23:
            # Ragged smaller sprays around the brighter outside of the crown.
            for j in range(5):
                theta = math.tau * j / 5 + a
                axis = frame(
                    q(
                        dx + 0.84 * radius * math.cos(theta),
                        dy + 0.84 * radius * math.sin(theta),
                        high + rng.uniform(-0.4, 0.51) * radius,
                    ),
                    theta,
                )
                tip = axis(0.21 * radius, 0, 0.54 * radius)
                foot = axis(0, 0, -0.46 * radius)
                edge = [
                    axis(
                        0.43 * radius * math.cos(k * math.tau / 5),
                        0.53 * radius * math.sin(k * math.tau / 5),
                        0,
                    )
                    for k in range(5)
                ]
                for k in range(5):
                    art.face((edge[k - 1], edge[k], tip), (c, c, shade(c, 1.58)))
                    art.face((edge[k], edge[k - 1], foot), (c, c, shade(c, 0.31)))


def bracken(f, q, r):
    """Drooping stems with paired leaflets, russet above olive green."""
    rng = f.rng
    for j in range(5):
        h = j * 2.4
        tone = lin(
            rng.choice((0xAC5729, 0xAB8436, 0xB06A33, 0xC2833F, 0x705924, 0x8F9437))
        )
        root = shade(tone, 0.48)
        tip = shade(tone, 1.49)
        high = r * rng.uniform(0.68, 1.15)

        def p(t, y, h=h, high=high):
            u = 0.88 * high * t
            return q(
                u * math.cos(h) - y * math.sin(h),
                u * math.sin(h) + y * math.cos(h),
                high * (2.3 * t - 1.69 * t * t) - 0.05,
            )

        for i in range(5):
            a, b = i * 0.2, (i + 1) * 0.2
            f.art.face(
                (p(a, -0.016), p(a, 0.016), p(b, 0.014), p(b, -0.014)),
                (root, root, tone, tone),
            )
            if i == 0:
                continue
            for side in [-1, 1]:
                f.art.face(
                    (p(a, 0), p(b, 0), p(b + 0.043, side * (1.18 - a) * high * 0.21)),
                    (tone, tone, tip),
                )


def vegetation(f):
    rng = f.rng
    for d, left in (
        (13, 12),
        (32, 17),
        (45, -15),
        (64, -9),
        (86, -21),
        (103, 12),
        (112, -14),
        (119, 18),
        (144, -9),
        (156, -18),
        (172, 10),
        (183, 15),
        (194, -11),
        (211, -9),
        (226, 7),
        (246, 13),
        (855, -12),
        (1760, -10),
        (1784, -10),
        (1802, -15),
        (2244, 13),
        (2280, -14),
        (2630, -13),
        (9236, 11),
        (9455, -15),
        (9540, -9),
        (9820, 14),
        (9869, 9),
        (9888, 10),
        (9935, -14),
        (10014, 12),
        (10100, -11),
        (10244, 13),
    ):
        for j in range(4):
            tree(
                f, d + rng.uniform(-7, 7), left * (1 + 0.27 * j), rng.uniform(4.8, 9.4)
            )
    for d in (
        480,
        680,
        1580,
        1772,
        1880,
        2358,
        2624,
        8450,
        9124,
        9520,
        9716,
        9858,
        10019,
        10280,
    ):
        side = rng.choice((-1, 1))
        for j in range(10):
            tree(f, d + j * 4, side * rng.uniform(28, 46), rng.uniform(3.9, 7.7))
    for d, side in (
        (92, -1),
        (164, -1),
        (959, -1),
        (1430, 1),
        (1754, -1),
        (1780, 1),
        (2261, 1),
        (3251, 1),
        (3305, -1),
        (3468, 1),
        (4410, 1),
        (5276, -1),
        (5311, 1),
        (5491, 1),
        (6944, -1),
        (7132, 1),
        (7284, -1),
        (7398, -1),
        (7419, 1),
        (7431, 1),
        (7454, -1),
        (7680, -1),
        (7854, 1),
        (7896, -1),
        (8310, 1),
        (9710, 1),
        (9856, 1),
        (9896, 1),
    ):
        for j in range(8):
            p, _ = f.local(d + rng.uniform(-4, 14), side * rng.uniform(4.7, 5.46))
            bracken(f, p, rng.uniform(0.39, 0.78))
    # Narrow blade clumps against the wheels and broken grit from the cuttings.
    for d in range(-39, 10389, 2):
        if 94 <= d <= 136 or 188 <= d <= 198:
            continue
        side = rng.choice((-1, 1))
        at = d + rng.uniform(-0.89, 0.89)
        off = rng.uniform(4.36, 5.29)
        q, h = f.local(at, side * off)
        if rng.random() < 0.19:
            f.stone(q(0, 0, -0.033), h, 0.24, 0.14, 0.113)
        c = lin(
            rng.choice((0x838532, 0xA47633, 0xCAB05D, 0xA3AD55, 0x737A30, 0x839247))
        )
        dark = shade(c, 0.33)
        size = rng.uniform(0.17, 0.38)
        for _ in range(8):
            u, v = rng.uniform(-0.21, 0.21), rng.uniform(-0.15, 0.15)
            x, y = u + rng.uniform(-0.17, 0.17), v + rng.uniform(-0.16, 0.16)
            f.art.face(
                (
                    q(u - 0.034, v, -0.044),
                    q(u + 0.034, v + 0.031, -0.044),
                    q(x, y, size * rng.uniform(0.64, 1.1)),
                ),
                (dark, dark, c),
            )
    # Tawny fronds form banks behind the individual stalks. Short, windblown
    # clumps break up the otherwise straight division between grass and peat.
    for d, side in (
        (75, -1),
        (203, 1),
        (901, -1),
        (1670, 1),
        (1759, -1),
        (2091, 1),
        (3225, -1),
        (3299, -1),
        (3797, 1),
        (5168, 1),
        (5249, -1),
        (5297, 1),
        (5379, -1),
        (5990, -1),
        (6771, 1),
        (7136, -1),
        (7349, -1),
        (7413, 1),
        (7458, -1),
        (7604, -1),
        (7705, 1),
        (7811, 1),
        (7864, -1),
        (8490, 1),
        (8980, 1),
        (9575, -1),
        (9841, -1),
        (9880, 1),
    ):
        for j in range(39):
            at = d + rng.uniform(-5, 19)
            q, _ = f.local(at, side * rng.uniform(4.4, 6.32))
            size = rng.uniform(0.18, 0.51) * (1.0 + 0.27 * math.cos(at))
            c = lin(rng.choice((0x9A6C2C, 0xB5792E, 0x897030, 0x9D5E28, 0x9A893A)))
            bottom = shade(c, 0.32)
            for k in range(6):
                a = k * 2.4 + at
                u, v = math.cos(a) * size, math.sin(a) * size
                rise = size * rng.uniform(0.48, 1.07)
                toe = q(0, 0, -0.11)
                ln = q(u * 0.63 - v * 0.16, v * 0.63 + u * 0.16, rise * 0.83)
                rn = q(u * 0.63 + v * 0.16, v * 0.63 - u * 0.16, rise * 0.83)
                f.art.face((toe, ln, rn), (bottom, c, c))
                f.art.face((ln, q(u, v, rise * 0.79), rn), (c, shade(c, 1.73), c))
