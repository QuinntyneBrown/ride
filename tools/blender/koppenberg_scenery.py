"""Details along Steengat. Local x points uphill and positive y is on the rider's left."""

import math

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin

WHITE = lin(0xFFF7DD)
BLACK = lin(0x242936)
GLASS = lin(0x31404A)
ZINC = lin(0xBCC6BA)
TILE = lin(0xAA4729)
SLATE = lin(0x404657)
BRICK = lin(0xA45338)
OAK = lin(0x61412F)
YELLOW = lin(0xFFD129)


def gable(art, at, u, v, z, width, depth, rise, h, slate, ends):
    """Outward-wound slate above a timber eave, with a closed end at each ridge."""
    a = width / 2
    b = depth / 2
    art.box(at(u, v, z - 0.212), (width, depth, 0.241), h, ends)
    for side in (-1, 1):
        left = at(u + a * side, v + b * side, z)
        right = at(u - a * side, v + b * side, z)
        peak = at(u + a * side, v, z + rise)
        other = at(u - a * side, v, z + rise)
        art.face((left, right, other, peak), (slate,) * 4)
        art.face((at(u + a * side, v - b * side, z), left, peak), (ends,) * 3)


def front(art, at, h, u, v, z, dx, dy, dz, color):
    """Thin faces on a wall perpendicular to the lane."""
    art.box(at(u, v, z), (dx, dy, dz), h, color)


def arch(art, at, u, v, z, rise, radius, c):
    """An arched recess or its contrasting border, facing down the road."""
    a = at(u, v + radius, z)
    b = at(u, v - radius, z)
    art.face((a, b, at(u, v - radius, z + rise), at(u, v + radius, z + rise)), (c,) * 4)
    for i in range(9):
        a = math.pi * i / 9
        b = math.pi * (i + 1) / 9

        def point(angle):
            return at(u, v + radius * math.cos(angle), z + rise + radius * math.sin(angle))

        art.face((point(b), point(a), at(u, v, z + rise)), (c,) * 3)


def rosette(art, k, x, y, z, rise, width, tone, n=7):
    """Low, uneven clusters of spring foliage with lighter tips."""
    a = lin(tone)
    b = (0.51 * a[0], 0.55 * a[1], 0.45 * a[2], 1)
    top = (x + 0.18 * width, y, z + rise)
    pts = []
    for j in range(n):
        t = math.tau * j / n
        radius = width * k.rng.uniform(0.78, 1.11)
        pts.append((x + math.sin(t) * radius, y + math.cos(t) * radius, z + rise * k.rng.uniform(0.33, 0.79)))
    for p, q in zip(pts, pts[1:] + pts[:1]):
        art.face((q, p, top), (a, b, a))
        art.face((p, q, (x, y, z)), (b, a, b))


def pollard(k, art, d, v, tall):
    """Thick trimmed willow heads and a fan of thin new shoots."""
    p = k.road.pos(d, v)
    base = k.height_at(*p[:2]) - 0.27
    x, y = p[:2]
    art.tube((x, y, base), 0.21, 0.32, tall, OAK, lin(0x473B29), 7)
    rosette(art, k, x, y, base + tall - 0.54, 0.74, 0.54, 0x513F27)
    for _ in range(11):
        a = k.rng.random() * math.tau
        b = k.rng.uniform(0.7, 1.7)
        end = (x + math.cos(a) * b, y + math.sin(a) * b, base + tall + k.rng.uniform(2, 4.2))
        beam(art, (x, y, base + tall * 0.92), end, 0.054, 0.063, OAK)
        # Two fine forks and the first shoots on each whip.
        for sign in (-1, 1):
            tip = (
                end[0] + 0.226 * sign,
                end[1] + k.rng.uniform(-0.352, 0.35),
                end[2] + k.rng.uniform(0.237, 0.711),
            )
            beam(art, end, tip, 0.021, 0.018, OAK)
            if k.rng.random() > 0.18:
                rosette(art, k, *tip, 0.634, 0.298, k.rng.choice((0x95A64D, 0x718135, 0x989E42)), 5)


def hedge(k, art, start, off, length, ht):
    for j in range(length):
        d = start + j
        at, h = site(k, d, off)
        x, y, base = at(0, 0)
        z = k.height_at(x, y) - base - 0.35
        tone = k.rng.choice((0x526629, 0x627D37, 0x4C692C))
        art.box(at(0, 0, z), (1.06, 0.72, ht + 0.32), h, lin(tone))
        rosette(art, k, x, y, base + z + ht - 0.2, 0.81, 0.684, tone)


def house(k, art, d, off, facade, roof, bays=5):
    ground, h = site(k, d, off)
    x, y, base = ground(0, 0)
    floor = k.height_at(x, y) - base

    def at(u, v, z):
        return ground(u, v, floor + z)

    w = bays * 2.33 + 1.27
    side = -1 if off > 0 else 1
    edge = 3.42 * side
    art.box(at(0, 0, -1.24), (w, 6.73, 5.61), h, facade)
    gable(art, at, 0, 0, 4.4, w + 0.48, 7.16, 3.063, h, roof, facade)
    art.box(at(0, 0, -1.268), (w + 0.061, 6.793, 1.878), h, BLACK)
    art.box(at(w * 0.282, 0, 6.49), (0.774, 0.72, 2.018), h, BRICK)
    art.box(at(w * 0.282, 0, 8.491), (0.931, 0.864, 0.167), h, SLATE)
    # Downpipes, slate ledge and shutters sit proud of the wall.
    for s in (-1, 1):
        art.tube(at(s * (w / 2 - 0.27), edge, 0.053), 0.069, 0.071, 4.466, ZINC, ZINC, 6)
        for y in (-1.27, 1.27):
            front(art, at, h, s * w / 2, y, 1.26, 0.06, 1.28, 1.91, WHITE)
            front(art, at, h, s * (w / 2 + 0.034), y, 1.39, 0.047, 1, 1.6, GLASS)
            front(art, at, h, s * (w / 2 + 0.079), y, 1.24, 0.087, 1.42, 0.156, SLATE)
        front(art, at, h, s * (w / 2 + 0.262), 0, 4.743, 0.049, 0.821, 1.138, GLASS)
        for y in (-1.27, 1.27):
            front(art, at, h, s * (w / 2 + 0.089), y, 1.398, 0.044, 0.055, 1.592, WHITE)
            front(art, at, h, s * (w / 2 + 0.095), y, 2.376, 0.044, 0.969, 0.056, WHITE)
            for t in (-1, 1):
                front(art, at, h, s * (w / 2 + 0.088), y + t * 0.768, 1.393, 0.064, 0.415, 1.585, lin(0x63786B))
        for j in range(1, 10):
            v = 3.58 * j / 10
            beam(
                art,
                at(-w / 2 - 0.29, s * v, 7.47 - 3.063 * j / 10),
                at(w / 2 + 0.29, s * v, 7.47 - 3.063 * j / 10),
                0.031,
                0.021,
                lin(0x6D352D),
            )
    for i in range(bays):
        u = (i - (bays - 1) / 2) * 2.33
        door = i == bays // 2
        lo = 0.08 if door else 1
        art.box(at(u, edge, lo), (1.38, 0.18, 3.12 - lo), h, WHITE)
        art.box(at(u, edge + side * 0.073, lo + 0.074), (1.154, 0.097, 2.945 - lo), h, GLASS)
        if door:
            art.box(at(u, edge + side * 0.126, 0.147), (1.12, 0.092, 2.21), h, lin(0x5C4A43))
            art.box(at(u, edge + side * 0.31, -0.291), (1.64, 0.51, 0.425), h, SLATE)
        else:
            art.box(at(u, edge + 0.17 * side, 1.034), (1.389, 0.24, 0.11), h, BLACK)
            art.box(at(u, edge + 0.15 * side, 1.1), (0.063, 0.044, 1.99), h, WHITE)
            art.box(at(u, edge + 0.15 * side, 2.29), (1.16, 0.044, 0.076), h, WHITE)
            for s in (-1, 1):
                art.box(at(u + 0.874 * s, edge, 1.165), (0.382, 0.183, 1.824), h, lin(0x53685C))
        art.box(at(u, edge, 3.82), (0.064, 0.071, 0.495), h, BLACK)
        art.box(at(u, edge, 3.94), (0.279, 0.074, 0.051), h, BLACK)


def pasture(k, art):
    house(k, art, 122, 12, BRICK, TILE, 6)
    house(k, art, 145, 18, lin(0xBE8B63), SLATE, 4)
    house(k, art, 173, -21, BRICK, TILE, 5)
    hedge(k, art, 108, 5.3, 22, 1.12)
    hedge(k, art, 121, -5.9, 15, 1.43)
    for d in (89, 104, 115, 126, 137, 148):
        pollard(k, art, d, -5.08, k.rng.uniform(2.19, 2.66))

    # A shallow water-filled ditch and a gate wide enough for a tractor.
    for d in range(40, 116, 2):
        for v, r, c in ((3.51, 0.58, 0x65553D), (3.51, 0.392, 0x536E70)):
            z = -0.137 if r > 0.4 else -0.123
            art.face(
                (
                    k.road.pos(d, v - r, z),
                    k.road.pos(d + 2, v - r, z),
                    k.road.pos(d + 2, v + r, z),
                    k.road.pos(d, v + r, z),
                ),
                (lin(c),) * 4,
            )
    for d in range(50, 127, 3):
        if d == 86:
            continue
        art.tube(k.road.pos(d, 4.22, -0.21), 0.083, 0.081, 1.167, OAK, OAK, 6, lin(0x907258))
        if d in (83, 86):
            continue
        for z in (0.32, 0.72):
            beam(art, k.road.pos(d, 4.22, z), k.road.pos(d + 3, 4.22, z), 0.018, 0.016, ZINC)
    for z in (0.053, 0.41, 0.883):
        beam(art, k.road.pos(83, 4.166, z), k.road.pos(89, 4.166, z), 0.074, 0.061, ZINC)
    for d in range(83, 90):
        art.tube(k.road.pos(d, 4.166, 0.022), 0.029, 0.029, 0.889, ZINC, ZINC, 6)
    # The pair of young trees and the steep gable come from Hevelweg.
    at, h = site(k, 96, 5.57)
    art.box(at(0, 0, -0.44), (4.15, 4.37, 0.358), h, lin(0xCBC4AE))
    art.box(at(0, 0, -0.132), (2.34, 2.18, 3.057), h, WHITE)
    art.box(at(0, 0, -0.15), (2.48, 2.29, 0.563), h, SLATE)
    gable(art, at, 0, 0, 2.951, 3.04, 2.85, 1.663, h, TILE, WHITE)
    arch(art, at, -1.193, 0, 0.576, 1.427, 0.689, lin(0xB29B75))
    arch(art, at, -1.208, 0, 0.647, 1.36, 0.544, GLASS)
    for s in (-1, 1):
        front(art, at, h, -1.236, s * 0.327, 0.647, 0.044, 0.045, 1.79, ZINC)
    front(art, at, h, -1.236, 0, 0.654, 0.044, 0.04, 1.902, ZINC)
    front(art, at, h, -1.26, 0, 1.312, 0.045, 1.063, 0.041, ZINC)
    front(art, at, h, 0, 0, 4.54, 0.079, 0.094, 0.763, BLACK)
    front(art, at, h, 0, 0, 4.973, 0.083, 0.481, 0.097, BLACK)
    for v in (3.615, 7.542):
        pollard(k, art, 96, v, 2.5)


def signpost(k, art, width, pavement):
    # The black plinth follows the lower edge of the whitewashed brick.
    house(k, art, 1083, -7.79, WHITE, TILE, 7)
    house(k, art, 1097, -12.64, BRICK, SLATE, 6)
    hedge(k, art, 1059, 4.926, 33, 1.31)
    hedge(k, art, 1088, -3.95, 9, 1.526)
    at, h = site(k, 1068, 3.31)
    for side in (-1, 1):
        art.tube(at(0, side * 0.856, -0.21), 0.057, 0.054, 3.632, ZINC, ZINC, 8)

    def arrow(u, left, right, top, bottom, tip, color):
        def paint(pts):
            art.face(tuple(at(u, v, z) for v, z in pts), (color,) * len(pts))

        paint(((left, bottom), (right, bottom), (right, top), (left, top)))
        paint(((right, bottom), (tip, (bottom + top) / 2), (right, top)))

    arrow(-0.087, 1.732, -1.033, 3.41, 2.63, -1.519, WHITE)
    arrow(-0.109, 1.675, -0.996, 3.356, 2.684, -1.426, lin(0x7D3820))
    words(
        art,
        "KOPPENBERG",
        at(-0.135, 0.29, 2.882),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.492,
        2.45,
        0xFFF1C7,
    )
    front(art, at, h, -0.084, 0.093, 2.148, 0.029, 1.95, 0.419, WHITE)
    words(
        art,
        "Steengat",
        at(-0.112, 0.074, 2.256),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.295,
        1.511,
        0x212C33,
    )
    at, h = site(k, 1070, -3.74)
    art.tube(at(0, 0, -0.561), 0.092, 0.062, 5.97, ZINC, ZINC, 7)
    beam(art, at(0, 0, 5.343), at(0, 1.197, 5.726), 0.103, 0.118, ZINC)
    art.box(at(0, 1.204, 5.592), (0.47, 0.952, 0.194), h, BLACK)
    # Level with the adjacent stone margins, set across the lane.
    for d in (976, 1062, 5040):

        def p(u, v, d=d):
            return k.road.pos(d + u, v, 0.022 + pavement(v / width(d)))

        for a, b in ((-1.564, -0.45), (-0.45, 0.45), (0.45, 1.564)):
            art.face((p(0, a), p(0.087, a), p(0.087, b), p(0, b)), (WHITE,) * 4)
    d = 1064
    for u, v, z, c in ((0.698, 0.811, 0.049, ZINC), (0.643, 0.773, 0.056, BLACK)):
        art.face(tuple(k.road.pos(d + r, s, z) for r, s in ((-u, -v), (u, -v), (u, v), (-u, v))), (c,) * 4)
    _, yaw = site(k, d)
    for text, shift in (("22%", 0.067), ("550 m", -0.464)):
        words(
            art,
            text,
            k.road.pos(d + shift, 0, 0.063),
            (math.sin(yaw), -math.cos(yaw), 0),
            (math.cos(yaw), math.sin(yaw), 0.03),
            0.453,
            1.26,
            0xEFDFC0,
        )


def edge_stones(k, art, width, pavement):
    # Tumbled granite shoulders. The glints follow the bevels while the
    # middle stays flat and the rider's contact height stays constant.
    tones = (0x7F8991, 0x7C7368, 0x685D54, 0x6F6E5C, 0x6B6F70, 0x92755A)
    for station in (1060, 2390, 3740, 4900):
        for side in (-1, 1):
            u = station - 13.0
            while u < station + 32:
                span = k.rng.uniform(0.212, 0.435)
                f = k.rng.uniform(0.827, 0.899)

                def p(dx, a, h, u=u, side=side):
                    return k.road.pos(u + dx, side * width(u + dx) * a, pavement(a) + h)

                low = lin(0x413A2D)
                high = lin(k.rng.choice(tones))
                art.face(
                    (
                        p(0.011, f, 0.016),
                        p(span - 0.01, f, 0.013),
                        p(span - 0.03, 0.996, 0.026),
                        p(0.024, 0.988, 0.021),
                    ),
                    (high, high, low, high),
                )
                art.face(
                    (
                        p(0.011, f, 0.016),
                        p(0.015, f - 0.021, 0.007),
                        p(span - 0.018, f - 0.019, 0.008),
                        p(span - 0.01, f, 0.013),
                    ),
                    (high, low, low, high),
                )
                if k.rng.random() < 0.58:
                    # Small sheaves of grass growing through the broken rim.
                    for n in range(3):
                        art.face(
                            (
                                p(0.055, 0.982, 0.028),
                                p(0.094, 0.986, 0.034),
                                p(k.rng.uniform(-0.05, 0.173), 0.945 + 0.039 * n, k.rng.uniform(0.099, 0.24)),
                            ),
                            (low, low, lin(0x9CAF41)),
                        )
                u += span
        if station != 2390:
            continue
        # Small wet spots and streaks from the mud trapped outside the crown.
        for _ in range(531):
            d = station + k.rng.uniform(-9, 32)
            lane = k.rng.choice((-1, 1)) * k.rng.uniform(0.565, 1.498)
            f = lane / width(d)
            reach = k.rng.uniform(0.039, 0.217)

            def streak(a, v, d=d, lane=lane, f=f):
                return k.road.pos(d + a, lane + v, 0.014 + pavement(f + v / width(d)))

            color = lin(k.rng.choice((0x858A94, 0x8A8F8B, 0x4E3B27, 0x785C39)))
            art.face(
                (streak(0, 0), streak(reach, 0.009), streak(0.68 * reach, 0.039), streak(0.11 * reach, 0.033)),
                (color,) * 4,
            )


def screens(k, art):
    """Short spans of draped cloth leave gaps to see the rack legs and the muddy verge."""
    for station in (2277, 2374, 3505, 3614, 3729, 3848):
        for side in (-1, 1):
            for i in range(12):
                d = station + i * 3
                if i % 4 == 1:
                    continue
                color = lin((0x2B648D, 0xF4B500, 0x34556C, 0x5A377A)[(i // 3 + side + station) % 4])

                def cloth(u, h, inset=0, d=d, side=side):
                    x, y, _ = k.road.pos(d + u, side * 2.26)
                    px, py, _ = k.road.pos(d + u, side * (2.186 - inset - 0.05 * math.sin(u * 1.1037)))
                    return px, py, k.height_at(x, y) + h - 0.092 * math.sin(u * 1.1037)

                # On the opposite bank the same cloth faces the other way.
                def panel(points, colors, side=side):
                    art.face(points if side > 0 else points[::-1], colors)

                for j in range(4):
                    a = 0.715 * j
                    b = a + 0.712
                    panel((cloth(a, 0.384), cloth(b, 0.384), cloth(b, 1.039), cloth(a, 1.039)), (color,) * 4)
                    panel((cloth(a, 0.98), cloth(b, 0.98), cloth(b, 1.047), cloth(a, 1.047)), (WHITE,) * 4)
                for z in (0.61, 0.976, 1.342, 1.708):
                    panel(
                        (
                            cloth(z, 0.524, 0.035),
                            cloth(z + 0.211, 0.524, 0.035),
                            cloth(z + 0.44, 0.873, 0.035),
                            cloth(z + 0.229, 0.873, 0.035),
                        ),
                        (BLACK if color == lin(0xF4B500) else WHITE,) * 4,
                    )

    # Leaning poles and small hand flags step up the hill behind the front row.
    for d in range(3505, 3905, 7):
        for s in (-1, 1):
            v = s * k.rng.uniform(3.89, 5.24)
            at, h = site(k, d, v)
            x, y, z = at(0, 0)
            diff = k.height_at(x, y) - z
            high = diff + k.rng.uniform(2.26, 3.64)
            tilt = k.rng.uniform(-0.56, 0.56)
            beam(art, at(0, 0, diff - 0.17), at(0.103, tilt, high), 0.024, 0.024, OAK)
            for i, paint in enumerate((BLACK, YELLOW, lin(0xD12922))):
                a = tilt - s * 0.264 * i
                b = a - s * 0.264
                art.face(
                    (
                        at(0.103, a, high - 0.509),
                        at(0.19, b, high - 0.459),
                        at(0.178, b, high + 0.053),
                        at(0.103, a, high),
                    )[::s],
                    (paint,) * 4,
                )
    for d in (3522, 3605, 3758, 3768, 3815):
        at, h = site(k, d, 8.2)
        for u in (-2.8, 2.8):
            for v in (-2, 2):
                art.tube(at(u, v, 0.878), 0.053, 0.049, 3.817, ZINC, ZINC, 6)
        art.box(at(0, 0, 4.427), (6.47, 4.49, 0.321), h, lin(0xB6914A))
        art.roof(at(0, 0, 4.74), 6.45, 4.68, 1.46, h, WHITE)
    at, h = site(k, 4640, -3.2)
    art.tube(at(0, 0, -0.1), 0.055, 0.049, 3.69, ZINC, ZINC, 7)
    front(art, at, h, 0, 0, 2.66, 0.083, 2, 0.99, YELLOW)
    words(art, "1 km", at(-0.074, 0, 2.88), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 0.79, 1.793, 0x343126)


def spring(k, art, trees):
    # Fill the slopes with rooted layered trees. The leafless edge oaks
    # carry individual moss-dark limbs above the rider.
    for start, count, spacing in (
        (47, 7, 19),
        (1090, 10, 8),
        (2312, 20, 9),
        (3680, 16, 10),
        (4480, 85, 7),
        (5360, 13, 11),
    ):
        for j in range(count):
            for s in (-1, 1):
                d = start + j * spacing + k.rng.random() * 4
                if s > 0 and 5320 < d < 5428:
                    continue
                grove = 4450 < d < 5060
                close = 4871 < d < 4967
                lane = s * k.rng.uniform(*((4.34, 6.94) if close else (5.06, 9.73) if grove else (15, 29)))
                x, y, z = k.road.pos(d, lane)
                z = k.height_at(x, y) - 0.16
                h = k.s[k.road.index(d)]["h"]
                if close:
                    tree_color = lin(0x4C3829)
                    at, h = site(k, d, lane)
                    base = z - at(0, 0)[2]
                    art.tube((x, y, z - 0.18), 0.439, 0.268, 5.67, tree_color, OAK, 8)
                    for a in (-1, 1):
                        reach = k.rng.uniform(1.19, 3.2)
                        up = k.rng.uniform(3.7, 5.69)
                        elbow = at(a * 1.1, -s * 1.267, base + up + 1.038)
                        beam(art, at(0, 0, base + up - 0.778), elbow, 0.36, 0.32, tree_color)
                        for t in (-1, 1):
                            top = at(a * 2.236, -s * (reach + 1.79 * t), base + up + 3.667)
                            beam(art, elbow, top, 0.189, 0.17, tree_color)
                            rosette(art, k, *top, 2.97, 2.65, k.rng.choice((0x415F27, 0x748638, 0x5B7637)))
                    for n in range(3):
                        q = at(n - 1, -s * min(k.rng.uniform(1, 2.6), abs(lane) - 2.349))
                        beam(
                            art,
                            at(0, 0, base + 0.389),
                            (q[0], q[1], k.height_at(*q[:2]) + 0.056),
                            0.133,
                            0.104,
                            lin(0x4D3423),
                        )
                # Keep even the transparent corners of the atlas out of
                # the riding envelope. Broad trees stand behind the
                # near trunks to keep the crowns joined above the road.
                tall = k.rng.uniform(11.2, 17.9)
                if grove:
                    x, y, _ = k.road.pos(d, lane + s * 5.7)
                    z = k.height_at(x, y) - 0.326
                w = min(abs(lane) - 2 + (5.7 if grove else 0), tall * (0.51 if grove else 0.479))
                u = 0.5 * k.rng.randrange(2)
                v = 0 if grove else 0.5
                for a in (h, h + 1.392):
                    dx, dy = -w * math.sin(a), w * math.cos(a)
                    picture(
                        trees,
                        (
                            (x - dx, y - dy, z),
                            (x + dx, y + dy, z),
                            (x + dx, y + dy, z + tall),
                            (x - dx, y - dy, z + tall),
                        ),
                        ((u, v), (u + 0.5, v), (u + 0.5, v + 0.499), (u, v + 0.499)),
                    )
    # Flower spikes lean one way, bells hang from the same side of a stalk.
    for side in (-1, 1):
        for _ in range(85):
            d = k.rng.uniform(4893, 4934)
            v = k.rng.uniform(2.36, 4.93) * side
            at, _ = site(k, d, v)
            _, _, z = at(0, 0)
            for _ in range(7):
                u = k.rng.uniform(-0.41, 0.41)
                a = k.rng.uniform(-0.31, 0.339)
                stem = k.height_at(*at(u, a)[:2]) - z
                top = stem + k.rng.uniform(0.387, 0.753)
                # A turned leaf at the base and a continuous fine stem
                # through the bells. The reverse side reads uphill too.
                left = at(u, a - 0.018, stem - 0.173)
                right = at(u, a + 0.018, stem - 0.173)
                top_left = at(u + 0.132, a - 0.014, top)
                top_right = at(u + 0.132, a + 0.014, top)
                dark, bright = lin(0x37522D), lin(0x86A133)
                for pts in ((left, top_left, top_right, right), (right, top_right, top_left, left)):
                    art.face(pts, (dark, bright, bright, dark))
                for t in (-1, 1):
                    leaf = at(u + 0.06 * t, a + t * 0.124, stem + 0.202)
                    tip = at(u - 0.063 * t, a + t * 0.222, stem + 0.194)
                    art.face(
                        (left, leaf, tip, right) if t > 0 else (right, tip, leaf, left),
                        (dark, bright, bright, dark),
                    )
                tone = lin(k.rng.choice((0x6755F0, 0x9880FF, 0x5540C4, 0x887AFF)))
                for j in range(3):
                    high = top - j * 0.078
                    y = a + side * 0.039 * math.sin(j * 2.27 + u)
                    tip = at(u + 0.132, y, high)
                    for orientation in (-1, 1):
                        art.face(
                            (
                                at(u + 0.086, y + orientation * 0.081, high - 0.106),
                                at(u + 0.115, y - orientation * 0.071, high - 0.126),
                                tip,
                            ),
                            (tone, tone, lin(0xDACFFF)),
                        )


def ring(art, at, u, v, z, radius, color, width=0.049):
    def point(a):
        return at(u, v + radius * math.cos(a), z + radius * math.sin(a))

    for j in range(24):
        beam(art, point(math.tau * j / 24), point(math.tau * (j + 1) / 24), width, width, color)


def church(k, art):
    """Sint-Martinuskerk, with a grey stone base and a red brick belfry."""
    at, h = site(k, 5405, 43)
    wall = lin(0xA45A42)
    ashlar = lin(0x8E8A7D)
    for u, v, w, depth, high in ((11, 0, 19, 11.2, 9.13), (10, -4, 17, 5.71, 5.94), (13, 4.19, 9, 7.13, 8.65)):
        art.box(at(u, v, -3.3), (w, depth, high + 3.3), h, wall)
        gable(art, at, u, v, high, w + 0.52, depth + 0.579, 4.21, h, SLATE, wall)
    for u in (4, 8, 12, 16):
        art.box(at(u, -6.89, -2.11), (0.68, 0.82, 7.85), h, ashlar)
        if u == 16:
            continue
        for a in (-1, 1):
            art.box(at(u + 2 + 0.691 * a, -6.91, 0.879), (1.32, 0.31, 4.19), h, WHITE)
            art.box(at(u + 2 + 0.691 * a, -7.03, 0.958), (0.916, 0.136, 3.858), h, GLASS)
    for z, color, span, high in (
        (-3.727, ashlar, 7.52, 15.32),
        (11.5, wall, 7.44, 6.22),
        (17.7, SLATE, 7.79, 0.46),
    ):
        art.box(at(0, 0, z), (span, span, high), h, color)
    for v in (-3.62, 3.62):
        front(art, at, h, -3.709, v, -2.6, 0.86, 0.84, 17.78, ashlar)
    for z in (3.36, 8.39, 11.38, 16.89, 17.3):
        art.box(at(0, 0, z), (7.93, 7.93, 0.245), h, lin(0xC0AF94))
    arch(art, at, -3.81, 0, 0.041, 5.13, 1.467, BLACK)
    for v in (-1.375, 1.375):
        arch(art, at, -3.84, v, 12, 3.176, 1.079, WHITE)
        arch(art, at, -3.952, v, 12.22, 3.018, 0.756, BLACK)
        for j in range(4):
            front(art, at, h, -4.01, v, 12.63 + j * 0.696, 0.122, 1.45, 0.119, ashlar)
    front(art, at, h, -3.92, 0, 8.81, 0.141, 2.331, 2.23, BLACK)
    ring(art, at, -4.105, 0, 9.92, 1.079, YELLOW, 0.13)
    for v, z in ((0.267, 10.71), (-0.551, 9.654)):
        beam(art, at(-4.207, 0, 9.92), at(-4.207, v, z), 0.123, 0.14, YELLOW)

    def point(i):
        a = math.pi / 2 * i + math.pi / 4
        return at(5.64 * math.cos(a), 5.64 * math.sin(a), 18.107)

    for j in range(4):
        art.face((point(j), point(j + 1), at(0, 0, 27.12)), (SLATE,) * 3)
    art.tube(at(0, 0, 26.77), 0.089, 0.069, 2.437, BLACK, BLACK, 6)
    art.box(at(0, 0, 28.27), (0.115, 1.282, 0.127), h, BLACK)
    # Low gables and a dark belt of trees reveal the clock tower above them.
    for i in range(63):
        d = 5356 + 24 * (i % 9) + k.rng.random() * 9
        v = 16 + (i // 9) * 17 + k.rng.random() * 5
        if 5385 < d < 5438 and 31 < v < 63:
            continue
        x, y, _ = k.road.pos(d, v)
        z = k.height_at(x, y)
        angle = h + k.rng.uniform(-0.5, 0.5)
        roof = k.rng.choice((TILE, SLATE, BLACK))
        color = k.rng.choice((wall, ashlar, WHITE, lin(0xC4887D)))
        if i < 4:
            house(k, art, d, v, color, roof, 4)
            continue
        art.box((x, y, z - 2.65), (12, 6.4, 6.77), angle, color)
        art.roof((x, y, z + 4.1), 12, 6.4, 2.97, angle, roof)
        rosette(art, k, x + 6, y, z, 7.56, 3.28, k.rng.choice((0x639154, 0x657D3D, 0x9FAA32)))
    for d in range(5311, 5385, 4):
        x, y, z = k.road.pos(d, 4.3)
        art.tube((x, y, z - 0.238), 0.077, 0.081, 1.18, OAK, OAK, 6)
        for j in range(3):
            beam(art, (x, y, z + 0.195 + 0.328 * j), k.road.pos(d + 4, 4.3, 0.195 + 0.328 * j), 0.024, 0.019, ZINC)
    for i in range(25):
        x, y, _ = k.road.pos(5432 + 6 * i, 65 + 0.91 * i)
        z = k.height_at(x, y)
        art.tube((x, y, z - 0.44), 0.339, 0.149, 9, OAK, OAK, 5)
        rosette(art, k, x, y, z + 4, k.rng.uniform(10, 19), 2.143, 0x778A41)
    for d in range(5330, 5370, 2):
        for v in range(7, 32, 3):
            x, y, _ = k.road.pos(d, v)
            z = k.height_at(x, y)
            rosette(
                art,
                k,
                x,
                y,
                z - 0.24,
                k.rng.uniform(0.61, 1.08),
                2.13,
                k.rng.choice((0xC8AB2F, 0xAD9A25, 0xC4A92B)),
                5,
            )


def terrace(art, at, v):
    """Octagonal café parasol with a short contrasting valance and a central brass cap."""
    u = -3.148
    dark = lin(0x1A2C2F)
    art.tube(at(u, v, 0.953), 0.044, 0.034, 1.923, OAK, OAK, 7)
    art.tube(at(u, v, 2.795), 0.065, 0.032, 0.13, YELLOW, YELLOW, 6)

    def p(j, z):
        t = j * math.tau / 10
        return at(u + 1.567 * math.cos(t), v + 1.567 * math.sin(t), z)

    for j in range(10):
        c = dark if j % 2 else lin(0x324441)
        cap = (p(j, 2.217), p(j + 1, 2.217), at(u, v, 2.86))
        art.face(cap, (c, c, lin(0x475E60)))
        art.face(cap[::-1], (BLACK,) * 3)
        for a, b, color in ((2.021, 2.24, c), (1.984, 2.024, lin(0xE9B54B))):
            art.face((p(j, a), p(j + 1, a), p(j + 1, b), p(j, b)), (color,) * 4)
    # Red checked cloth, with the stoneware mugs left on top.
    for i in range(-4, 5):
        length = (0.633**2 - (0.13 * abs(i) + 0.047) ** 2) ** 0.5
        art.face(
            tuple(
                at(u + x, v + 0.13 * i + y, 0.99)
                for x, y in ((-length, -0.034), (length, -0.034), (length, 0.034), (-length, 0.034))
            ),
            (lin(0xC35133),) * 4,
        )
    for s in (-1, 1):
        art.tube(at(u + s * 0.295, v + 0.216, 0.991), 0.052, 0.062, 0.142, WHITE, WHITE, 7, BLACK)


def cafe(k, art):
    """The turning rim sits above warm shop windows and the terrace."""
    at, h = site(k, 5332, -6.22)
    ink = lin(0x1D2227)
    wall = lin(0xD5D1C4)
    art.box(at(-2.786, -0.86, -0.426), (6.48, 8.04, 0.604), h, lin(0xA49280))
    art.box(at(5.81, -0.94, -1.48), (11.2, 8.06, 6.28), h, wall)
    art.box(at(5.81, -0.94, -1.32), (11.26, 8.08, 2.08), h, ink)
    gable(art, at, 5.81, -0.94, 4.793, 11.66, 8.6, 2.81, h, TILE, wall)
    for v in (1.313, -3.205):
        front(art, at, h, 0.168, v, 0.716, 0.162, 2.68, 2.046, ink)
        front(art, at, h, 0.079, v, 0.844, 0.082, 2.46, 1.776, lin(0x668387))
        for s in (-1, 1):
            front(art, at, h, 0.046, v + s * 0.42, 0.839, 0.082, 0.093, 1.829, ink)
        front(art, at, h, 0.038, v, 2.171, 0.084, 2.481, 0.106, ink)
        front(art, at, h, -0.041, v, 0.714, 0.473, 2.331, 0.234, BRICK)
        for j in range(11):
            x, y, z = at(-0.091, v + j * 0.19 - 1, 0.936)
            rosette(art, k, x, y, z - 0.073, 0.267, 0.15, 0xB62246 if j % 3 else 0x4C6F2B, 5)
        for j in range(3):
            ring(art, at, 0.12 - j * 0.052, v + (j - 1) * 0.659, 3.52 + j * 0.169, 0.514, ink)
    front(art, at, h, 0.124, -0.942, 0.168, 0.207, 1.509, 2.623, ink)
    front(art, at, h, 0.009, -0.942, 1.31, 0.044, 1.109, 1.157, GLASS)
    for v in (-1.805, -0.094):
        front(art, at, h, -0.019, v, 2.303, 0.324, 0.239, 0.437, YELLOW)
        for z in (2.263, 2.735):
            front(art, at, h, -0.023, v, z, 0.439, 0.364, 0.086, ink)
    front(art, at, h, 0.084, -0.938, 5.31, 0.225, 4.87, 0.946, ink)
    words(
        art,
        "KOPPENBERG",
        at(-0.057, -0.934, 5.479),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.775,
        4.67,
        0xFFECC7,
    )
    for u in (2.645, 5.02, 7.395, 9.77):
        art.box(at(u, 3.126, 0.684), (1.846, 0.128, 2.244), h, ink)
        art.box(at(u, 3.201, 0.862), (1.532, 0.094, 1.871), h, GLASS)
    for v in (1.467, -2.937):
        terrace(art, at, v)
        art.tube(at(-3.148, v, 0.166), 0.076, 0.068, 0.797, ink, ink, 7)
        art.tube(at(-3.148, v, 0.907), 0.636, 0.647, 0.077, WHITE, WHITE, 16, WHITE)
        for s in (-1, 1):
            u = -3.148 + s * 0.914
            art.box(at(u, v, 0.591), (0.417, 0.49, 0.114), h, ink)
            for a in (-1, 1):
                for b in (-1, 1):
                    art.tube(
                        at(u + s * a * 0.184, v + b * 0.184, 0.158),
                        0.027,
                        0.027,
                        0.893 if a > 0 else 0.481,
                        ink,
                        ink,
                        5,
                    )
            art.box(at(u + s * 0.198, v, 0.893), (0.056, 0.494, 0.165), h, ink)


def concrete(k, art, width, pavement):
    """Slab joints, broken verge and the bar grates beside the fields."""
    for start, end in ((0, 950), (5090, 5680)):
        for d in range(start, end, 6):
            half = width(d)
            for a, b in ((-1, -0.78), (-0.78, -0.26), (-0.26, 0.26), (0.26, 0.78), (0.78, 1)):
                points = tuple(
                    k.road.pos(d + u, v * half, pavement(v) + 0.012)
                    for u, v in ((0, a), (0.022, a), (0.028, b), (-0.005, b))
                )
                art.face(points, (lin(0x666758),) * 4)
    for start in (82, 157, 512, 5324, 5452):
        for side in (-1, 1):
            # Transverse drain slots flush with the outer strip.
            for u, length, color in [(0, 0.58, SLATE)] + [(i * 0.071, 0.047, BLACK) for i in range(1, 8)]:

                def end(advance, fraction, start=start, u=u, side=side):
                    return k.road.pos(
                        start + u + advance,
                        side * fraction * width(start),
                        pavement(fraction) + (0.027 if u else 0.018),
                    )

                pts = (end(0, 0.81), end(length, 0.81), end(length, 0.966), end(0, 0.966))
                art.face(pts if side > 0 else pts[::-1], (color,) * 4)
    for d in (75, 84, 93, 102, 5311, 5321, 5334, 5345):
        for i in range(183):
            side = k.rng.choice((-1, 1))
            p = d + k.rng.random() * 10
            off = k.rng.uniform(0.826, 0.986) * side
            size = k.rng.uniform(0.019, 0.126)
            tone = k.rng.choice((lin(0x8E8166), lin(0xB9AC85), lin(0x6F6357)))
            pts = tuple(
                k.road.pos(p + u, v * width(d), pavement(v) + 0.011)
                for u, v in ((0, off), (size, off + 0.005), (size * 0.53, off + 0.013))
            )
            art.face(pts, (tone,) * 3)


def verge(k, art):
    """Rushes and spring leaves break the long straight edges of the field."""
    for i in range(310):
        d = k.rng.uniform(70, 127)
        side = k.rng.choice((-1, 1))
        offset = k.rng.choice((3.84, 2.981)) if side == 1 else k.rng.uniform(-6.28, -2.82)
        at, _ = site(k, d, offset)
        for j in range(6):
            a = k.rng.uniform(-0.17, 0.18)
            b = k.rng.uniform(-0.094, 0.108)
            tip = at(a + 0.117, b + 0.173, k.rng.uniform(0.063, 0.39))
            art.face(
                (at(a, b + 0.076, -0.18), at(a, b, -0.18), tip), (lin(0x49582E), lin(0x536E24), lin(0xA5B247))
            )
    # Soft grass under the cow at the gate.
    dark = lin(0x35401D)
    verge = lin(0x788639)
    at, _ = site(k, 85.5, 5.88)

    def edge(i):
        t = i * math.tau / 18
        return at(1.39 * math.cos(t) + 0.271 * math.sin(t), 0.976 * math.cos(t) + 0.979 * math.sin(t), -0.138)

    for i in range(18):
        art.face((edge(i), edge(i + 1), at(0, 0, -0.137)), (verge, verge, dark))
    hedge(k, art, 84, -9.65, 33, 1.34)
    hedge(k, art, 5282, -9.17, 39, 1.02)
    hedge(k, art, 5322, -12.23, 34, 1.72)
    for start in (2310, 3685):
        for side in (-1, 1):
            hedge(k, art, start, side * 6.948, 104, 1.5 if side < 0 else 1.14)


def field_edges(k, art):
    """Between the race crowds, the climb passes clipped hedgerows and iron gates."""
    for start, side in (
        (188, -1),
        (713, 1),
        (1347, -1),
        (1728, 1),
        (2084, -1),
        (2458, 1),
        (2850, -1),
        (3139, 1),
        (3356, -1),
        (4010, 1),
        (4214, -1),
        (5518, 1),
    ):
        off = 5.616 * side
        hedge(k, art, start, off, 32, 1.27)
        at, h = site(k, start + 35, off)
        for s in (-1, 1):
            x, y, z = at(s * 2.651, 0)
            floor = k.height_at(x, y) - z
            art.box(at(s * 2.651, 0, floor - 0.247), (0.546, 0.631, 2.11), h, BRICK)
            art.box(at(s * 2.651, 0, floor + 1.86), (0.63, 0.737, 0.159), h, ZINC)
            art.box(at(s * 2.651, 0, floor + 0.49), (0.56, 0.663, 0.101), h, SLATE)

        def post(u, lift, at=at):
            x, y, _ = at(u, 0)
            return x, y, k.height_at(x, y) + lift

        for j in range(19):
            u = -2.312 + 4.624 * j / 18
            art.tube(post(u, 0.125), 0.024, 0.022, 1.437, BLACK, BLACK, 5)
            if j:
                for z in (0.208, 1.392):
                    beam(art, post(u - 4.624 / 18, z), post(u, z), 0.068, 0.059, BLACK)
        hedge(k, art, start + 38, off, 23, 1.09)


def steengat(k, art, trees, width, pavement):
    pasture(k, art)
    signpost(k, art, width, pavement)
    edge_stones(k, art, width, pavement)
    screens(k, art)
    spring(k, art, trees)
    church(k, art)
    cafe(k, art)
    concrete(k, art, width, pavement)
    verge(k, art)
    field_edges(k, art)
