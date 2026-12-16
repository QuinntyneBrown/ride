"""Lake Louise buildings, trails and shoreline details, in the road's longitudinal frame."""

import math

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin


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


def facade(mesh, at, u1, u2, v, lo, hi, tile):
    a, b = tile
    picture(
        mesh,
        (at(u1, v, lo), at(u2, v, lo), at(u2, v, hi), at(u1, v, hi)),
        ((a + 0.003, b + 0.003), (a + 0.497, b + 0.003), (a + 0.497, b + 0.497), (a + 0.003, b + 0.497)),
    )


def chateau(k, art, walls):
    """A long central building with a pair of taller wings and glazed arches on the terrace."""
    at, h = site(k, 142, -31)
    cream = lin(0xE5D0AF)
    slate = lin(0x536D6F)
    trim = lin(0xFFEFD5)
    glass = lin(0x344858)
    stone = lin(0xB0997D)
    for u, v, w, depth, high in (
        (0, 0, 52, 14, 19.4),
        (-29, 1, 10, 17, 23),
        (29, 1, 10, 17, 23),
        (-42, 1, 16, 20, 14),
        (44, -1, 20, 22, 18),
    ):
        art.box(at(u, v, -1.42), (w, depth, high + 1.42), h, cream)
        art.box(at(u, v, high - 0.43), (w + 0.75, depth + 0.84, 0.58), h, trim)
        gable(art, at, u, v, high + 0.15, w + 1.428, depth + 1.526, 4.23, h, slate, slate)
        bays = max(1, round(w / 16))
        lip = v + depth / 2 + 0.073
        for j in range(bays):
            left = u - w / 2 + w * j / bays
            right = left + w / bays
            facade(walls, at, left, right, lip, 3.81, high - 0.46, (0, 0.5))
            facade(walls, at, left, right, lip, 0.068, 3.78, (0.5, 0.5))

        def end(a, b, c, u=u, v=v, w=w):
            return at(u - w / 2 - 0.08, v - a, c)

        facade(walls, end, -depth / 2, depth / 2, 0, 3.80, high - 0.46, (0, 0.5))
        facade(walls, end, -depth / 2, depth / 2, 0, 0.06, 3.8, (0.5, 0.5))
        for j in range(-2, 3):
            art.box(at(u - w / 2 - 0.14, v + j * depth / 5.2, 0), (0.52, 0.36, high - 0.32), h, trim)
        for sill in (3.7, high - 0.81):
            art.box(at(u, lip, sill), (w + 0.4, 0.48, 0.298), h, trim)
            art.box(at(u - w / 2 - 0.13, v, sill), (0.62, depth + 0.13, 0.298), h, trim)
        # Two staggered rows stand clear of the pitched roof.
        for row in (0, 1):
            count = round((w - 1) / 3.12) - row
            for j in range(count):
                along = u + (j - (count - 1) * 0.5) * 3.12
                inset = lip - (0.98 + row * 2.62)
                up = high + 0.23 + row * 1.27
                art.box(at(along, inset - 0.56, up), (1.44, 1.35, 1.47), h, cream)
                art.box(at(along, inset + 0.172, up + 0.217), (0.88, 0.118, 0.993), h, glass)
                gable(art, at, along, inset - 0.56, up + 1.47, 1.655, 1.67, 0.737, h, slate, slate)
    for side in (-1, 1):
        u = side * 23
        art.tube(at(u, 7.4, 0), 2.38, 2.31, 20, stone, cream, 12)
        art.tube(at(u, 7.4, 20), 2.51, 2.51, 0.6, trim, trim, 12)
        art.tube(at(u, 7.4, 20.6), 2.62, 0.089, 5.99, slate, slate, 12)
        for row in (3, 6, 9, 12, 15, 18):
            for n in range(4):
                a = n * math.pi / 5 + math.pi / 5
                art.box(
                    at(u + 2.336 * math.cos(a), 7.4 + 2.336 * math.sin(a), row),
                    (0.76, 0.216, 1.264),
                    h + a + math.pi / 2,
                    glass,
                )
    art.box(at(0, 9, -0.02), (39.9, 3.8, 4.95), h, glass)
    art.box(at(0, 9, 4.82), (40.8, 4.36, 0.636), h, trim)
    for j in range(-5, 6):
        u = j * 3.6
        art.box(at(u - 1.8, 11.14, -0.1), (0.47, 0.523, 3.19), h, cream)
        art.box(at(u, 11.015, 0.19), (0.093, 0.103, 4.52), h, trim)
        for i in range(8):

            def arch(n, u=u):
                return at(u + 1.8 * math.cos(n * math.pi / 8), 11.132, 3 + 1.793 * math.sin(n * math.pi / 8))

            beam(art, arch(i), arch(i + 1), 0.213, 0.236, trim)
    art.box(at(19.8, 11.14, -0.1), (0.47, 0.523, 3.19), h, cream)
    art.tube(at(0, 0, 23), 0.105, 0.089, 6.06, trim, trim)
    art.tube(at(0, 0, 29.06), 0.177, 0.141, 0.24, stone, trim)

    # A continuous low terrace seats the arches on the slight downhill.
    art.box(at(0, 14.02, -1.12), (106, 11.38, 1.217), h, stone)
    art.box(at(0, 14.02, 0.085), (106, 11.46, 0.101), h, lin(0xC2B79C))
    for i in range(4):
        art.box(at(0, 19.93 + 0.382 * i, -0.931), (8.72, 0.412, 1.107 - 0.14 * i), h, trim)
    for side in (-1, 1):
        for i in range(13):
            u = side * (6.5 + i * 3.41)
            art.box(at(u, 19.1, 0.179), (3.37, 1.188, 0.443), h, stone)
            art.box(at(u, 19.1, 0.599), (3.406, 1.228, 0.118), h, trim)
            art.box(at(u, 19.1, 0.702), (3.12, 0.89, 0.084), h, lin(0x464631))
            for j in range(9):
                a = u + k.rng.uniform(-1.53, 1.53)
                b = 18.92 + k.rng.random() * 0.58
                c = k.rng.uniform(0.15, 0.41)
                art.tube(at(a, b, 0.73), 0.14, 0.227, c, lin(0x406433), lin(0x789339), 4)
                shade = lin(k.rng.choice((0xF6BC20, 0xFFDA53, 0xE93533, 0xF7C236, 0xFDF4E7)))
                art.tube(at(a, b, 0.7 + c), 0.115, 0.147, 0.144, shade, shade, 5, cap=shade)
    for i in (-15, -8, 8, 15, 36, -36):
        art.tube(at(i, 16, 0.174), 0.481, 0.748, 1.03, stone, trim, 8)
        art.tube(at(i, 16, 1.205), 0.695, 0.151, 2.28, lin(0x234E3A), lin(0x518151), 9)


def docked(art, at, h, u, n):
    red = lin(0xEC241E)
    rim = lin(0x14191A)
    for side in (-1, 1):

        def hull(j, height, inset=1, side=side):
            t = j / 6 - 1
            return at(
                u + side * (0.456 * (1 - t * t) ** 0.72 + 0.012) * inset,
                0.016 + 2.54 * t,
                0.298 + 0.249 * t**4 + height,
            )

        for j in range(12):
            intervals = (
                (0, 0.51, 0.334, 1, red),
                (0.334, 1, 0.395, 1, rim),
                (0.395, 1, 0.395, 0.853, rim),
                (0.395, 0.853, 0.107, 0, lin(0xB57E4F)),
            )
            for low, a, up, b, colour in intervals:
                outline = (hull(j, low, a), hull(j + 1, low, a), hull(j + 1, up, b), hull(j, up, b))
                art.face(outline[::side], (colour,) * 4)
        art.box(at(u, side * 0.883, 0.625), (0.722, 0.171, 0.058), h, lin(0xBF8D52))
        art.box(at(u, side * 0.92, 0), (0.892, 0.173, 0.305), h, lin(0x65402B))
    words(
        art,
        str(n),
        at(u - 0.487, -0.127, 0.396),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.162,
        0.311,
        0xFEF9ED,
    )


def boathouse(k, art, walls, level):
    site_at, h = site(k, 1231.5, 18.6)
    deck = level - site_at(0, 0)[2] + 0.66

    def at(u, v, z=0):
        return site_at(u, v, z + deck)

    pale = lin(0xD2AE78)
    board = lin(0xAA8D62)
    shade = lin(0x4D392B)
    timber = lin(0x794936)
    strap = lin(0x252628)
    art.box(at(9.8, 0, -0.593), (37, 6.21, 0.445), h, strap)
    for j in range(117):
        art.box(at(-8.53 + j * 0.317, 0, -0.157), (0.307, 6.242, 0.157), h, pale if j % 4 == 1 else board)
    for j in range(11):
        for side in (-1, 1):
            art.tube(at(-8.24 + j * 3.546, side * 2.982, -2.1), 0.15, 0.15, 2.52, shade, timber, 8, cap=pale)
    for i in range(3):
        docked(art, at, h, -3.907 + 1.137 * i, 18 + i)
    for i in range(7):
        docked(art, at, h, 1.786 + 1.136 * i, 21 + i)

    # Pairs of logs meet beyond the corner. Leave the first bay open.
    art.box(at(18.6, -1.16, -0.216), (17.34, 8.21, 0.318), h, timber)
    art.box(at(20.5, -4.98, 0.064), (13.47, 0.227, 4.13), h, shade)
    for i in range(17):
        z = 0.213 + 0.236 * i
        tint = timber if i % 2 else lin(0x985B3A)
        for u in (15.1, 27):
            art.box(at(u, -1.16, z), (0.311, 8.894, 0.224), h, tint)
        for u in (15.1, 27):
            for v in (-5.61, 3.3):
                art.box(at(u, v, z), (0.312, 0.072, 0.224), h, pale)
        art.box(at(21, 2.952, z), (12.964, 0.272, 0.226), h, tint)
        art.box(at(10, -1.03, z), (0.289, 7.963, 0.224), h, tint)
    for u in (10, 15, 21, 27):
        art.box(at(u, -5, 0.057), (0.27, 0.27, 4.268), h, shade)
    for j in range(16):
        art.box(at(13.623 + 0.298 * j, -5.185, 0.098), (0.284, 0.183, 3.33), h, lin(0xD69537))
    art.box(at(21.4, -5.12, 1.395), (4.07, 0.165, 1.615), h, lin(0x29393C))
    for j in range(7):
        art.box(at(19.413 + 0.659 * j, -5.237, 1.288), (0.11, 0.177, 1.847), h, pale)
    gable(art, at, 18.56, -1.13, 4.163, 19.825, 10.338, 3.353, h, lin(0x475553), timber)
    for side in (-1, 1):
        beam(art, at(8.566, -1.13, 7.563), at(8.566, -1.13 + 5.169 * side, 4.151), 0.235, 0.216, pale)
    beam(art, at(8.532, -6.338, 4.093), at(8.532, 4.078, 4.093), 0.213, 0.146, pale)
    art.box(at(8.566, -1.13, 4.218), (0.227, 0.224, 3.366), h, pale)
    art.box(at(8.594, -1.13, 4.69), (0.328, 2.071, 1.26), h, shade)
    for i in (-1, 0, 1):
        art.box(at(8.418, -1.13 + i * 0.614, 4.804), (0.144, 0.493, 1.008), h, lin(0x87A9B2))

    # Store the retired boats where riders see the end wall of the shed.
    def rack(a, b, c):
        return at(9.806, -1.03 - a, c)

    facade(walls, rack, -3.828, 3.828, 0, 0.157, 4.012, (0, 0))

    art.box(at(17.25, -5.386, 3.112), (10.772, 0.149, 0.846), h, lin(0x293630))
    words(
        art,
        "LAKE LOUISE",
        at(17.25, -5.486, 3.231),
        (math.cos(h), math.sin(h), 0),
        (0, 0, 1),
        0.581,
        9.985,
        0xFAF2DD,
    )
    for j in range(5):
        u = 10.58 + j * 0.526
        beam(art, at(u, -4.27, 0.267), at(u - 0.41, -4.592, 2.819), 0.073, 0.094, pale)
        beam(art, at(u, -4.27, 0.267), at(u - 0.103, -4.351, 0.931), 0.189, 0.095, pale)
    for i in range(4):
        art.box(at(12 + i * 4.64, -1, -3.5), (0.242, 7.85, 3.337), h, shade)

    # A rope keeps visitors off the launch lane. Hang it between brass
    # caps at the back of the float with a little sag between each pair.
    for i in range(6):
        u = -3.68 + 2.573 * i
        art.tube(at(u, -2.949, 0), 0.069, 0.067, 0.933, shade, timber, 6)
        art.tube(at(u, -2.949, 0.933), 0.075, 0.075, 0.055, pale, pale, 6, pale)
        if i:
            for a, b in ((0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1)):
                beam(
                    art,
                    at(u - a * 2.573, -2.949, 0.861 - 0.562 * a * (1 - a)),
                    at(u - b * 2.573, -2.949, 0.861 - 0.562 * b * (1 - b)),
                    0.038,
                    0.038,
                    lin(0xF7DCA1),
                )
    # Steps drop from the gravel to the planked float.
    climb = k.road.pos(1226, 4)[2] - level - 0.744
    for i in range(34):
        t = i / 34
        art.box(at(-6, -3.31 - 11.425 * t, climb * t - 0.246), (2.479, 0.363, 0.246), h, board)
    for side in (-1, 1):
        u = -6 + side * 1.18
        for j in range(7):
            t = j / 6
            art.box(at(u, -3.25 - 11.49 * t, climb * t - 0.432), (0.144, 0.152, 1.488), h, shade)
        for z in (0.534, 1.053):
            beam(art, at(u, -3.25, z), at(u, -14.74, z + climb), 0.109, 0.116, pale)


def fleck(art, k, c, size):
    """An irregular rounded boulder. Ring colours give separate facets and a sunlit cap."""
    rx, ry, rz = size
    x, y, z = c
    rim = []
    for i in range(7):
        angle = i * math.tau / 7
        t = k.rng.uniform(0.832, 1.126)
        dx = rx * t * math.cos(angle)
        dy = ry * t * math.sin(angle)
        rim.append(
            ((x + dx, y + dy, z - 0.14 * rz), (x + 0.72 * dx, y + 0.72 * dy, z + rz * k.rng.uniform(0.46, 0.83)))
        )
    crown = (x - 0.142 * rx, y - 0.17 * ry, z + rz)
    low = lin(0x454842)
    for i, (base, top) in enumerate(rim):
        next_base, next_top = rim[i - 1]
        shade = lin((0x878780, 0x666864, 0x998F83)[i % 3])
        art.face((base, top, next_top, next_base), (low, shade, shade, low))
        art.face((next_top, top, crown), (shade, shade, lin(0xC2BDAC)))


def flats(k, art, water, level):
    at, h = site(k, 2701, 65)
    floor = level - at(0, 0)[2]
    # Split the stream into narrow channels between long, low gravel bars.
    for i in range(6):
        strip = 18.4 + i * 22.962
        length = (108, 227, 197, 312, 151, 263)[i]
        outer = strip - 9.53
        lower = []
        for j in range(24):
            t = j / 23
            u = (52, -37, 148, 62, 33, 194)[i] + length * t
            v = (
                strip
                + 5.7 * math.sin(u * 0.044 + i * 0.612)
                + 3.42 * math.cos(u * 0.029 - i * 0.512)
                + k.rng.uniform(-0.77, 0.77)
            )
            w = (7.392 + 2.51 * math.cos(9 * t + i) + 2.015 * math.sin(t * 8)) * math.sin(
                t * math.pi
            ) ** 0.625 + k.rng.uniform(0.023, 1.196)
            row = [
                at(u, v - w, floor - 0.08),
                at(u, v, floor + 0.229 + 1.563 * math.sin(t * math.pi) ** 0.66),
                at(u, v + w, floor - 0.069),
            ]
            if lower:
                for m in (0, 1):
                    art.face(
                        (lower[m], row[m], row[m + 1], lower[m + 1]),
                        (lin(0xADAF9E), lin(0xADAF9E), lin(0xD6CEAF), lin(0xD6CEAF)),
                    )
                if 3 <= j <= 17 and k.rng.random() < 0.317:
                    for _ in range(k.rng.randrange(2, 7)):
                        x, y, z = row[1]
                        fleck(
                            art,
                            k,
                            (x + k.rng.uniform(-3, 3), y + k.rng.uniform(-1.57, 1.57), z - 0.53),
                            (1.536, 1.174, k.rng.uniform(0.928, 1.673)),
                        )
            lower = row
        for j in range(21):
            v = outer + k.rng.uniform(-2, 6)
            u = k.rng.uniform(10, 130)
            water.face(
                (
                    at(u, v, floor + 0.041),
                    at(u + 2.5, v + 0.34, floor + 0.041),
                    at(u + 3, v + 0.63, floor + 0.043),
                ),
                (lin(0xB1EADA),) * 3,
            )
    # A plank crossing on piles angles away from a stair on the steep bank.
    at, h = site(k, 2696, 4.25)
    rise = level + 0.805 - at(0, 0)[2]
    pale = lin(0xD3B78F)
    umber = lin(0x775239)
    # The first level landing is visible over the crest of the bank.
    for i in range(42):
        u = (i - 41) * 0.344
        art.box(at(u, 2.313, -0.196), (0.336, 4.298, 0.295), h, umber if i % 4 == 0 else pale)
        if i % 6 == 0:
            x, y, z = at(u, 4.294)
            low = k.height_at(x, y) - z - 0.712
            art.box(at(u, 4.294, low), (0.161, 0.173, 1.29 - low), h, umber)
            art.box(at(u, 1.084, low), (0.161, 0.172, 0.129 - low), h, umber)
    for level_rail in (0.741, 1.198):
        art.box(at(-7.12, 4.294, level_rail), (14.738, 0.179, 0.144), h, umber)
    # Join the piles with side beams. Keep the path to the stair open.
    for v in (0.322, 4.294):
        art.box(at(-7.044, v, -0.322), (14.447, 0.196, 0.204), h, umber)
    for i in range(81):
        t = i / 81
        art.box(
            at(0.356 * i, 2.3 + 11 * t, rise * t - 0.266),
            (0.375, 2.74, 0.239),
            h,
            lin(0xB7926D if i % 3 else 0xB18C61),
        )
        if i % 5 == 0:
            for side in (-1, 1):
                p = at(0.356 * i, 2.29 + 11 * t + side * 1.247, 0)
                bottom = min(k.height_at(p[0], p[1]), p[2] + rise * t - 0.22)
                art.box((p[0], p[1], bottom - 0.427), (0.136, 0.152, p[2] + rise * t - bottom + 1.47), h, umber)
    for side in (-1, 1):
        beam(
            art,
            at(0, 2.29 + side * 1.247, 1.046),
            at(28.86, 13.29 + side * 1.247, rise + 1.046),
            0.122,
            0.142,
            pale,
        )
    for i in range(184):
        u = 28.828 + 0.297 * i
        v = 13.31 + 0.416 * math.sin(i * 0.037)
        art.box(at(u, v, rise - 0.219), (0.283, 2.58, 0.198), h, pale if i % 3 else lin(0xA48662))
        if i % 6 == 0:
            for side in (-1, 1):
                art.box(at(u, v + 1.232 * side, rise - 2.3), (0.155, 0.155, 2.435), h, umber)
        if i % 3 == 0:
            fleck(art, k, at(u, v - 2.63, rise - 0.93), (0.474, 0.437, k.rng.uniform(0.27, 0.691)))
    # The shoreline opens into the still water beside the cedar crossing.
    for i in range(83):
        d = 2664 + k.rng.uniform(0, 112)
        side = k.rng.uniform(5, 16)
        x, y, _ = k.road.pos(d, side)
        z = max(level - 0.15, k.height_at(x, y)) - 0.157
        fleck(art, k, (x, y, z), (0.62, 0.49, k.rng.uniform(0.35, 1.26)))


def forest(k, art, water):
    at, h = site(k, 4153, 0)
    beam_colour = lin(0x845739)
    cap = lin(0xC79660)
    # Bring the channel out from under the road. Carry the foam under the
    # footbridge and let the water fall away toward the lake beyond it.
    previous = None
    for index in range(40):
        v = 3.888 + index * 0.907
        height = max(
            min(p["z"] for p in k.road.s) - 1.11 - at(0, 0)[2],
            -0.883 - 0.025 * math.sin(index * 1.78) - 0.74 * max(0, v - 17),
        )
        row = []
        for u in (-2.39, -0.821, 0.795, 2.41):
            row.append(at(u + 0.196 * math.sin(index * 1.116 + u), v, height + 0.028 * math.cos(index * u)))
        if previous:
            for a, b, c, e in zip(previous, previous[1:], row[1:], row):
                water.face((a, b, c, e), (lin(0x5EAFB2), lin(0x7BC4BD), lin(0x70B9BF), lin(0x338A87)))
        if index % 3 == 1:
            fleck(art, k, at(k.rng.uniform(-1.83, 1.83), v, height - 0.124), (0.547, 0.349, 0.537))
        previous = row
    for i in range(57):
        v = k.rng.uniform(4.86, 18.35)
        u = k.rng.uniform(2, 4.53) * (1 if i % 2 else -1)
        z = min(-0.266, k.height_at(*at(u, v)[:2]) - at(0, 0)[2] - 0.178)
        fleck(art, k, at(u, v, z), (0.727, 0.621, k.rng.uniform(0.527, 1.109)))
    # A single span with exposed rail ends and diagonal knee braces.
    for j in range(49):
        art.box(at(-7.18 + j * 0.297, 9.44, 0.012), (0.285, 2.72, 0.125), h, cap if j % 3 else lin(0x92643F))
    for side in (-1, 1):
        v = 9.44 + 1.314 * side
        art.box(at(0, v, -0.239), (14.534, 0.249, 0.277), h, beam_colour)
        # Saddle the bridge on a pair of block abutments.
        art.box(at(6.618 * side, 9.44, -1.267), (1.622, 2.692, 1.277), h, lin(0x776C5C))
        art.box(at(7.44 * side, 9.44, -0.724), (0.795, 2.622, 0.702), h, cap)
        art.box(at(9.134 * side, 9.44, -0.615), (2.65, 2.622, 0.48), h, lin(0xB1A284))
        for i in range(-3, 4):
            u = i * 2.24
            art.tube(
                at(u, v, -0.891 if abs(i) > 1 else -0.194),
                0.092,
                0.092,
                (0.891 if abs(i) > 1 else 0.194) + 1.157,
                beam_colour,
                cap,
                8,
                cap,
            )
            beam(art, at(u, v + side * 0.576, -0.089), at(u, v, 0.951), 0.088, 0.133, beam_colour)
            art.box(at(u, 9.44, -0.188), (0.148, 3.956, 0.186), h, beam_colour)
        for level in (0.657, 1.124):
            beam(art, at(-7.475, v, level), at(7.475, v, level), 0.153, 0.143, cap)


def fairview(k, art):
    """The deck sits above a skirt of spruce. A low panel leaves the far peaks clear."""
    at, h = site(k, 5873, 7.1)
    timber = lin(0x754E32)
    pale = lin(0xD1B581)
    brown = lin(0x9B784E)
    for i in range(22):
        art.box(at(-3.41 + i * 0.32, 1.605, -0.072), (0.304, 8.78, 0.204), h, pale if i % 5 else brown)
    for side in (-1, 1):
        u = 3.274 * side
        art.box(at(u, 1.61, -0.329), (0.213, 8.93, 0.257), h, timber)
        for i in range(5):
            v = -2.626 + i * 2.112
            x, y, _ = at(u, v)
            bottom = k.height_at(x, y) - at(0, 0)[2] - 0.458
            art.box(at(u, v, bottom), (0.191, 0.199, 1.262 - bottom), h, timber)
            art.box(at(u, v, 1.245), (0.23, 0.23, 0.082), h, pale)
        for high in (0.611, 1.131):
            art.box(at(u, 1.618, high), (0.146, 8.61, 0.119), h, brown)
        beam(art, at(u, 0.273, -0.322), at(u, 5.822, -3.817), 0.18, 0.183, timber)
    for u in (-1.1, 1.1):
        art.box(at(u, 5.807, -0.303), (0.171, 0.175, 1.571), h, brown)
    for high in (0.611, 1.131):
        art.box(at(0, 5.807, high), (6.756, 0.152, 0.128), h, brown)
    for j in (-1, 1):
        art.box(at(j * 0.684 + 1.296, 3.832, 0.119), (0.132, 0.153, 0.654), h, timber)
    beam(art, at(0.216, 3.446, 0.747), at(2.368, 3.446, 0.747), 0.065, 0.082, timber)
    art.face(
        (at(0.216, 3.446, 0.747), at(2.368, 3.446, 0.747), at(2.368, 4.231, 1.027), at(0.216, 4.231, 1.027)),
        (lin(0xA7D6D0),) * 4,
    )
    for i in range(8):
        u = 0.256 + i * 0.251
        v = 3.727 + 0.125 * math.sin(i * 3.621)
        art.face(
            (at(u, 3.492, 0.789), at(u + 0.245, 3.492, 0.789), at(u + 0.158, v, 0.794 + 0.35 * (v - 3.492))),
            (lin(0x234F47),) * 3,
        )
    words(
        art,
        "FAIRVIEW",
        at(1.269, 3.934, 0.94),
        (math.cos(h), math.sin(h), 0),
        (-math.sin(h), math.cos(h), 0.35),
        0.151,
        1.943,
        0x21302D,
    )
    for i in range(6):
        x, y, _ = k.road.pos(5862 + i * 1.32 if i < 4 else 5875 + i * 1.96, 8.8 + i % 3 * 0.626)
        z = k.height_at(x, y)
        pine(k, art, x, y, z - 0.95, k.rng.uniform(8.5, 11.7))
    bench(art, at, h, -2.475, -0.59, 0.132, math.pi / 2)


def bench(art, at, h, u, v, z, yaw=0):
    pale = lin(0xC09164)
    iron = lin(0x393733)

    def chair(x, y, r):
        return at(u + x * math.cos(yaw) - y * math.sin(yaw), v + x * math.sin(yaw) + y * math.cos(yaw), z + r)

    for side in (-1, 1):
        art.box(chair(0.827 * side, 0, -0.118), (0.132, 0.441, 0.623), h + yaw, iron)
        art.box(chair(0.827 * side, 0.247, 0.354), (0.098, 0.101, 0.653), h + yaw, iron)
    for j in (-1, 0, 1):
        art.box(chair(0, j * 0.166, 0.442), (2.116, 0.146, 0.081), h + yaw, pale)
    for j in (0, 1):
        art.box(chair(0, 0.227, 0.647 + 0.202 * j), (2.116, 0.087, 0.173), h + yaw, pale)


def pine(k, art, x, y, z, tall):
    """Cross two crowns on one trunk so the profile holds through a turn."""
    bark = lin(0x543F2F)
    if tall < 3:
        half = tall * 0.671
        tall *= 0.78
        z -= tall * 0.195
        u = 0.75 if k.rng.randrange(3) else 0.25
    else:
        art.tube((x, y, z), 0.016 * tall, 0.012 * tall, tall * 0.598, bark, bark, 5)
        u = 0.25 * k.rng.randrange(2)
        half = tall * 0.228
    direction = k.rng.uniform(-0.381, 0.345)
    for angle in (direction, direction + math.pi / 2):
        dx = half * math.sin(angle)
        dy = half * math.cos(angle)
        picture(
            k.B["LouiseSpruce"],
            ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + tall), (x - dx, y - dy, z + tall)),
            ((u, 0), (u + 0.25, 0), (u + 0.25, 1), (u, 1)),
        )


def wayfinding(k, art):
    ink = 0xF6F5DE
    timber = lin(0x765337)
    for d, name in ((4164, "BOW VALLEY"), (7543, "MORAINE LAKE")):
        at, h = site(k, d, -6.54)
        right = (math.sin(h), -math.cos(h), 0)
        for v in (-1.48, 1.48):
            art.box(at(0, v, -0.547), (0.195, 0.18, 3.4), h, timber)
        art.box(at(0, 0, 0.916), (0.172, 4.316, 1.808), h, lin(0x382718))
        art.box(at(-0.104, 0, 1.005), (0.091, 4.128, 1.643), h, lin(0x1D4739))
        words(art, name, at(-0.164, 0, 1.776), right, (0, 0, 1), 0.349, 3.782, ink)
        words(art, "PARKWAY" if d < 5000 else "ROAD", at(-0.164, 0, 1.284), right, (0, 0, 1), 0.212, 3.523, ink)
        # Small route arrow above the second timber slat.
        art.face((at(-0.16, 0.296, 2.237), at(-0.16, -0.296, 2.237), at(-0.16, 0, 2.547)), (lin(ink),) * 3)
    at, h = site(k, 7534, 4.862)
    steel = lin(0x939693)
    art.box(at(0, 0, -0.316), (0.117, 0.112, 2.477), h, steel)
    for r, u, tint in ((0.781, 0, 0x2F2928), (0.716, -0.034, 0xFFCC23)):
        art.face(tuple(at(u, v, 2.106 + z) for v, z in ((-r, 0), (0, r), (r, 0), (0, -r))), (lin(tint),) * 4)
    beam(art, at(-0.079, -0.064, 1.836), at(-0.079, -0.064, 2.189), 0.097, 0.093, lin(0x211E1A))
    beam(art, at(-0.079, -0.064, 2.189), at(-0.079, 0.191, 2.341), 0.097, 0.093, lin(0x211E1A))
    art.face((at(-0.103, 0.053, 2.406), at(-0.103, 0.237, 2.377), at(-0.103, 0.169, 2.191)), (lin(0x211E1A),) * 3)
    for i in range(45):
        d = 7512 + 3.68 * i
        p = k.road.pos(d, 4.044, -0.179)
        art.box(p, (0.137, 0.138, 0.956), k.s[k.road.index(d)]["h"], timber)
        if i:
            for z in (0.396, 0.531):
                beam(
                    art,
                    k.road.pos(d - 3.68, 3.977, z),
                    k.road.pos(d, 3.977, z),
                    0.085,
                    0.137,
                    lin(0xBABBB1 if z > 0.5 else 0x777D77),
                )


def shore(k, art, reserved):
    for d in range(0, 6616, 31):
        if 3380 <= d < 5252 or reserved(d, 5.2) or reserved(d + 14, 5.2):
            continue
        at, h = site(k, d, 5.44)
        for j in range(10):
            u = j * 1.043
            p = k.road.pos(d + u, 5.568)
            rock = lin(k.rng.choice((0x726E62, 0x7B7366, 0x655F5A, 0x726B64)))
            art.box((p[0], p[1], p[2] - 1.12), (1.077, 0.722, 1.517), k.s[k.road.index(d + u)]["h"], rock)
            art.box((p[0], p[1], p[2] + 0.39), (1.032, 0.817, 0.143), k.s[k.road.index(d + u)]["h"], lin(0xB5ADA1))
        if d % 93 == 0:
            bench(art, at, h, 3.16, -0.922, -0.142)
    # Lakeside seats and low curbs mark the approach to the stair and lookout.
    for d in (1211, 2670, 5851):
        for i in range(7):
            p = k.road.pos(d + 0.926 * i, 5.229)
            yaw = k.s[k.road.index(d + i)]["h"]
            art.box((p[0], p[1], p[2] - 1.47), (0.945, 0.639, 1.857), yaw, lin(0x746A5D))
            art.box((p[0], p[1], p[2] + 0.373), (0.918, 0.697, 0.176), yaw, lin(0xB49F83))
        at, h = site(k, d + 2.661, -5.242)
        bench(art, at, h, 0, 0, -0.126, math.pi)
    for d in (38, 1192, 2662, 4119, 5844, 7489):
        for i in range(15):
            station = d + k.rng.uniform(-9, 10)
            x, y, _ = k.road.pos(station, -k.rng.uniform(4.384, 6.642))
            z = k.height_at(x, y)
            fleck(art, k, (x, y, z - 0.137), (0.576, 0.471, k.rng.uniform(0.437, 1.116)))


def verge(k, art, reserved):
    # Clusters of small pink flower spikes frame the final bend. Leave the near
    # foreground clear for the eight stems that move in the wind.
    leaf = lin(0x668839)
    stalk = lin(0x76423C)
    for d, side in (
        (7513, -1),
        (7518, -1),
        (7529, -1),
        (7533, -1),
        (7513, 1),
        (7528, 1),
        (7532, 1),
        (7537, 1),
        (7547, -1),
    ):
        for i in range(19):
            x, y, _ = k.road.pos(d + k.rng.uniform(-1.83, 1.83), side * k.rng.uniform(4.38, 5.58))
            z = k.height_at(x, y) - 0.024
            height = k.rng.uniform(0.589, 1.273)
            art.tube((x, y, z), 0.017, 0.008, height, stalk, stalk, 3)
            for j in range(6):
                h = z + (0.126 + j * 0.096) * height
                angle = j * 1.762 + i * 2.169
                blade = (
                    (x - 0.056, y - 0.056, h),
                    (x + 0.062, y + 0.053, h),
                    (x + 0.234 * math.cos(angle), y + 0.234 * math.sin(angle), h + 0.198),
                )
                art.face(blade, (leaf, leaf, lin(0x8DB856)))
                art.face(blade[::-1], (lin(0x789E4F), leaf, leaf))
            for j in range(4):
                angle = 3.62 * j + i
                p = (x + 0.024 * math.cos(angle), y + 0.024 * math.sin(angle), z + (0.638 + 0.076 * j) * height)
                art.tube(
                    p,
                    0.063 - 0.006 * j,
                    0.034 - 0.004 * j,
                    0.107 * height,
                    lin(0xC81D72 if j % 2 else 0xE4439C),
                    lin(0xFFA3D6),
                    4,
                )

    understory(k, art)
    for start in (3387, 3774, 4096, 4301, 4703, 6830, 7176, 7483, 7812):
        for j in range(13):
            d = start + j * 7.17
            off = k.rng.uniform(8.548, 19.46) * (-1 if j % 2 else 1)
            if reserved(d, off):
                continue
            x, y, _ = k.road.pos(d, off)
            pine(k, art, x, y, k.height_at(x, y) - 0.422, k.rng.uniform(8.1, 16.4))


def understory(k, art):
    """Bunchberry, banks of young firs and patches of stone at the forest edge."""
    for start, end, side, near, far, stride in (
        (59, 168, -1, 4.61, 9.44, 1.36),
        (1190, 1288, -1, 5.57, 21.94, 1.276),
        (2653, 2788, -1, 5.64, 22.78, 1.144),
        (4090, 4223, -1, 6.31, 21.328, 0.926),
        (4112, 4144, 1, 5.126, 19.183, 1.124),
        (4162, 4228, 1, 5.126, 20.529, 0.914),
        (5832, 5942, -1, 5.38, 19.42, 1.023),
        (7496, 7588, 1, 5.87, 19.456, 1.281),
        (7487, 7580, -1, 5.33, 21.11, 0.966),
    ):
        for j in range(int((end - start) / stride)):
            d = start + j * stride + k.rng.uniform(-0.3, 0.3)
            lateral = k.rng.uniform(near, far)
            x, y, _ = k.road.pos(d, lateral * side)
            height = k.height_at(x, y)
            if lateral < 7 and any(abs(d - s) < 2.038 for s in (1213.661, 2672.661, 5853.661)):
                continue
            # Keep signs readable and skip tall trees by the gallery windows.
            tall = (lateral > 10.821 or lateral > 8.7 and 4169 < d < 4205) and j % 3 and d > 210
            if tall:
                pine(k, art, x, y, height - 0.77, k.rng.uniform(7.51, 17.13))
            else:
                size = min(
                    (lateral - 3.792) * 0.741,
                    k.rng.uniform(0.832, 2.612) if d > 210 else k.rng.uniform(0.65, 1.223),
                )
                if j % 5 == 0:
                    fleck(art, k, (x, y, height - 0.172), (0.684, 0.579, 0.637))
                for i in (-1, 0, 1):
                    u = x + i * size * 0.414
                    v = y + math.sin(i * 1.57) * size * 0.318
                    pine(k, art, u, v, k.height_at(u, v) - 0.113, size * k.rng.uniform(0.57, 1.038))

    # Soft clusters and grasses fill the last strip of gravel by the fireweed.
    for anchor, side in (
        (7508, 1),
        (7511, -1),
        (1217, -1),
        (2681, -1),
        (5861, -1),
        (4132, -1),
        (4144, 1),
        (4158, 1),
        (7570, -1),
        (7537, 1),
        (7533, -1),
    ):
        for j in range(23):
            d = anchor + j * 0.583
            if side > 0 and 4149 < d < 4158:
                continue
            a = k.rng.uniform(4.555, 5.788)
            x, y, _ = k.road.pos(d, side * a)
            z = k.height_at(x, y)
            pine(k, art, x, y, z - 0.198, k.rng.uniform(0.671, 1.081))
            for blade in range(9):
                t = blade * 2.854
                b = x + 0.29 * math.cos(t)
                c = y + 0.249 * math.sin(t)
                tip = (b + 0.114 * math.cos(t), c + 0.125 * math.sin(t), z + k.rng.uniform(0.264, 0.547))
                art.face(
                    ((b, c + 0.073, z - 0.116), (b, c - 0.05, z - 0.116), tip),
                    (lin(0x30472E), lin(0x536035), lin(0xADC551)),
                )
