"""J'Ouvert's pavement bands, wall stains, bunting and Frederick Street wiring."""

import math

from worldkit import lin


def aprons(k):
    b = type(k.B["terrain"])("JouvertAprons", "terrain")
    b.colours = []
    b.uvs = []
    k.B["JouvertAprons"] = b
    rng = k.rng
    for d in range(-40, 6320, 4):
        for side in (-1, 1):
            if (side > 0 and 4780 < d < 4960) or rng.random() < 0.33:
                continue
            devils = 1250 < d < 1600
            which = rng.choice((1, 3)) if devils and rng.random() < 0.76 else rng.choice((0, 2))
            h = rng.uniform(1.55, 1.96)
            half = h * 0.46
            dist = d + rng.uniform(-1.3, 1.3)
            off = side * rng.uniform(4.35, 6.5)
            x, y, z = k.road.pos(dist, off, 0.14 if abs(off) > 4.8 else 0)
            yaw = k.road.s[k.road.index(dist)]["h"] + math.pi / 2 + side * rng.uniform(0.05, 0.67)
            dx = half * math.cos(yaw)
            dy = half * math.sin(yaw)
            pts = ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h))
            b.faces.append(tuple(b.v(point) for point in pts))
            b.colours.extend([(1, 1, 1, 1)] * 4)
            u = which / 4
            b.uvs.extend(((u, 0), (u + 0.25, 0), (u + 0.25, 1), (u, 1)))


def street_colour(k, art):
    road = k.road

    def sheet(pts, c):
        art.face(pts, [lin(c)] * len(pts))
        art.face([(x, y + 0.003, z) for x, y, z in pts[::-1]], [lin(c)] * len(pts))

    for d in range(-10, 6280, 38):
        side = 1 if d % 3 else -1
        if (side > 0 and 4678 < d < 4976) or (side < 0 and 5780 < d < 6050):
            continue
        h = 5.4
        for j in range(4):
            a = road.pos(d + j * 9.5, side * 6.3, h - 0.42 * math.sin(j * math.pi / 4))
            b = road.pos(d + (j + 1) * 9.5, side * 6.3, h - 0.42 * math.sin((j + 1) * math.pi / 4))
            sheet((a, b, (b[0], b[1], b[2] + 0.034), (a[0], a[1], a[2] + 0.034)), 0x49434E)
        if d % 3:
            for j in range(8):
                station = d + j * 0.93
                a = road.pos(station, side * 6.32, 5.34)
                b = road.pos(station + 0.59, side * 6.32, 5.28)
                tip = road.pos(station + 0.37, side * 6.17, 4.76)
                sheet((a, b, tip), (0xC15351, 0xF3CC73, 0x528D9A)[j % 3])
        # Red, white and black Trinidad and Tobago flags hang from shop balconies.
        if d % 4 == 0:

            def band(k):
                # The diagonal follows u-v=k from the hoist at top left.
                return (max(0, k), max(0, -k)), (min(1, 1 + k), min(1, 1 - k))

            for l, r, c in (
                (-1, -0.174, 0xDF252F),
                (-0.174, -0.116, 0xFFF6E8),
                (-0.116, 0, 0x131121),
                (0, 0.116, 0x131121),
                (0.116, 0.174, 0xFFF6E8),
                (0.174, 1, 0xDF252F),
            ):
                corners = list(dict.fromkeys((*band(l), *band(r)[::-1])))
                sheet([road.pos(d + u * 1.3 * side, side * 6.27, 4.14 - v * 0.78) for u, v in corners], c)
        # Pigment spatters on the retaining walls in the band sections.
        if 1250 < d < 1610 or 2490 < d < 2920:
            for j in range(8):
                dist = d + k.rng.uniform(0, 27)
                off = side * 6.85
                z = k.rng.uniform(0.4, 1.7)
                art.box(
                    road.pos(dist, off, z), (0.76, 0.31, 0.62), road.s[road.index(dist)]["h"], lin(0x8A7771)
                )
                pts = [
                    road.pos(
                        dist + 0.20 * math.cos(i * math.tau / 9),
                        off - side * 0.169,
                        z + 0.31 + 0.19 * math.sin(i * math.tau / 9),
                    )
                    for i in range(9)
                ]
                sheet(pts, (0xB74E88, 0x498F94, 0xBAA362)[j % 3])


def galleries(k, art):
    """Iron galleries, glazed shop bays and splashes by the gutters."""
    road = k.road
    for base in (91, 1428, 2694, 3693, 4835, 5947):
        for side in (-1, 1):
            if side > 0 and base == 4835 or side < 0 and base == 5947:
                continue
            for offset in range(-22, 46, 11):
                d = base + offset
                yaw = road.s[road.index(d)]["h"]

                def loc(u, v, z, d=d, side=side):
                    return road.pos(d + u, v * side, z)

                def box(u, v, z, w, depth, h, c, yaw=yaw, loc=loc):
                    art.box(loc(u, v, z), (w, depth, h), yaw, lin(c))

                if side < 0 and offset == 0:
                    # Mirrored bay, slim uprights with two-tone glazing.
                    for j in range(7):
                        u = (j - 3) * 1.51
                        for n in range(3):
                            q = 0.19 + 2.96 * n
                            colour = (0x174156, 0x386986, 0x60899B)[n]
                            warm = (0xC86943, 0xFBAC60, 0xFFE39D)[n]
                            corners = (
                                loc(u - 0.75, 6.9, q),
                                loc(u + 0.75, 6.9, q),
                                loc(u + 0.75, 6.9, q + 2.98),
                                loc(u - 0.75, 6.9, q + 2.98),
                            )
                            colors = tuple(
                                lin(c)
                                for c in (0x182038, colour, colour, warm if (n + j) % 5 == 1 else 0x47718F)
                            )
                            art.face(corners[::-1], colors[::-1])
                            art.face([(x, y - 0.006, z) for x, y, z in corners], colors)
                        box(u - 0.76, 6.84, 0.12, 0.052, 0.13, 8.96, 0x86AEAB)
                    for z in (3.08, 6.04, 9.0):
                        box(0, 6.86, z, 10.72, 0.36, 0.22, 0xD2C3AC)
                    box(0, 8.3, 8.7, 10.68, 2.9, 0.39, 0x3B4859)
                elif offset in (-11, 0, 22):
                    accent = 0xF6C887 if side > 0 else 0x5BBDAB
                    box(0, 6.49, 3.1, 10.88, 0.45, 0.15, accent)
                    box(0, 6.42, 4.15, 10.86, 0.16, 0.083, accent)
                    box(0, 6.64, 5.76, 10.94, 1.58, 0.14, 0x70344F)
                    for u in (-5.3, -2.65, 0, 2.65, 5.3):
                        box(u, 6.45, 0.15, 0.14, 0.15, 5.65, 0xD1B490)
                        box(u, 6.45, 0.15, 0.24, 0.23, 0.61, 0x9E5258)
                        box(u, 6.45, 5.45, 0.39, 0.26, 0.26, accent)
                    for j in range(20):
                        u = (j - 9.5) * 0.53
                        for sign in (-1, 1):
                            a = loc(u + sign * 0.229, 6.44, 3.25)
                            b = loc(u, 6.44, 3.68)
                            c = loc(u + sign * 0.229, 6.44, 4.15)
                            for pt, other in ((a, b), (b, c)):
                                art.face(
                                    (
                                        pt,
                                        other,
                                        (other[0], other[1], other[2] + 0.079),
                                        (pt[0], pt[1], pt[2] + 0.079),
                                    ),
                                    [lin(accent)] * 4,
                                )
                        box(u, 6.42, 5.54, 0.29, 0.19, 0.22, accent)
                elif offset == 11:
                    for i in range(5):
                        box((i - 2) * 1.94, 7.501, 0.17, 1.88, 0.09, 2.91, 0x3E5771)
                        box((i - 2) * 1.94, 7.451, 0.29, 1.79, 0.04, 2.60, 0x7D8483)
                    for n in range(21):
                        box(0, 7.42, 0.26 + 0.13 * n, 9.69, 0.035, 0.034, 0x344666)
                for u in range(-5, 6):
                    if offset == 0 and side < 0:
                        continue
                    box(u, 6.34, 3.029, 0.114, 0.114, 0.091, 0xFBC377)
            for i in range(32):
                d = base + 1.76 * i - 17
                yaw = road.s[road.index(d)]["h"]
                art.box(road.pos(d, side * 4.614, 0.013), (1.72, 0.114, 0.011), yaw, lin(0xCCA952))
                if i % 6 == 5:
                    for n in range(6):
                        art.box(
                            road.pos(d + n * 0.093, side * 4.68, 0.03),
                            (0.064, 0.196, 0.006),
                            yaw,
                            lin(0x3B3741),
                        )
