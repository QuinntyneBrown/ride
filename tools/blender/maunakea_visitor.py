"""Onizuka visitor area, native silverswords, warning signs and the gravel works."""

import math

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import lin, smooth

WHITE = lin(0xFFF7DC)
BLACK = lin(0x302A27)
WOOD = lin(0x764629)
GLASS = lin(0x264D5D)
STONE = lin(0x746150)


def silversword(k, art, d, off, h):
    x, y, _ = k.road.pos(d, off)
    z = k.height_at(x, y) - 0.048
    for i in range(36):
        angle = i * 2.4
        radial = math.sqrt((i + 1) / 36)
        cs, sn = math.cos(angle), math.sin(angle)

        def point(r, w, up, cs=cs, sn=sn):
            return (x + cs * r * h - sn * w * h, y + sn * r * h + cs * w * h, z + up * h)

        base = point(radial * 0.08, 0, 0.05)
        u = 0.73 * (1 - radial**2) + 0.148
        p = point(radial * 0.26, 0.041, u * 0.75)
        q = point(radial * 0.26, -0.041, u * 0.75)
        end = point(radial * 0.45, 0, u)
        tip = lin(0xE5ECE6 if i < 33 else 0x9D7241)
        mid = lin(0x8DA99B if i < 33 else 0xB99468)
        art.face((base, q, end, p), (STONE, mid, tip, tip))
        art.face((p, end, q, base), (mid, tip, tip, STONE))


def van(k, art):
    a, h = site(k, 8994, -11)

    # Bay rises across the lot. Rest all four tyres on its painted surface.
    def at(u, v, z):
        return a(u, v, z + 0.127 * u)

    # Model the tyres on horizontal axles and leave the wheel lips visible
    # beyond the van body. Make the two side faces point out from the chassis.
    for u in (-1.68, 1.73):
        for side in (-1, 1):

            def circle(j, width, r, u=u, side=side):
                t = j * math.pi / 6
                return at(u + r * math.cos(t), side * width, 0.379 + r * math.sin(t))

            for j in range(12):
                n = j - side
                art.face(
                    (
                        circle(n, 0.882, 0.369),
                        circle(j, 0.882, 0.369),
                        circle(j, 1.137, 0.369),
                        circle(n, 1.137, 0.369),
                    ),
                    (BLACK,) * 4,
                )
                art.face(
                    (
                        circle(j, 1.137, 0.369),
                        circle(n, 1.137, 0.369),
                        circle(n, 1.137, 0.2),
                        circle(j, 1.137, 0.2),
                    ),
                    (BLACK,) * 4,
                )
                art.face(
                    (circle(j, 1.139, 0.2), circle(n, 1.139, 0.2), circle(n, 1.139, 0)), (STONE, WHITE, STONE)
                )
    art.face(
        [at(u, v, 0.052) for u, v in ((-2.51, -1.13), (2.55, -1.13), (2.55, 1.13), (-2.51, 1.13))], (BLACK,) * 4
    )
    for u, w, z, hgt, paint in [
        (0, 5.46, 0.391, 0.78, WHITE),
        (0.39, 4.49, 1.151, 1.27, WHITE),
        (0.39, 4.69, 2.402, 0.11, WHITE),
    ]:
        for s in (-1, 1):
            v = 1.087 * s
            pts = [at(u + i * w / 2, v, z + j * hgt) for i, j in [(-1, 0), (1, 0), (1, 1), (-1, 1)]]
            art.face(pts if s < 0 else pts[::-1], (paint,) * 4)
            x = u + s * w / 2
            pts = [at(x, i * 1.087, z + j * hgt) for i, j in [(-1, 0), (1, 0), (1, 1), (-1, 1)]]
            art.face(pts if s > 0 else pts[::-1], (paint,) * 4)
        art.face(
            [at(u + i * w / 2, j * 1.087, z + hgt) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], (paint,) * 4
        )
    for s in (-1, 1):
        art.box(at(-2.756, 0.794 * s, 0.917), (0.12, 0.51, 0.237), h, GLASS)
        art.box(at(-2.793, 0.791 * s, 0.936), (0.11, 0.393, 0.177), h, WHITE)
        beam(art, at(-2.719, s * 1.108, 0.972), at(2.519, s * 1.108, 0.972), 0.027, 0.156, lin(0x325777))
        beam(art, at(-2.308, s * 1.113, 0.931), at(-2.126, s * 1.113, 1.117), 0.031, 0.158, lin(0xF7A221))
        art.box(at(-1.76, s * 1.193, 1.784), (0.181, 0.142, 0.314), h, BLACK)
    art.box(at(-1.881, 0, 1.346), (0.053, 1.974, 0.861), h, GLASS)
    art.box(at(-2.749, 0, 0.713), (0.064, 0.947, 0.329), h, BLACK)
    art.box(at(-2.758, 0, 0.403), (0.099, 2.18, 0.182), h, BLACK)
    for j in range(3):
        u = -1.73 + j * 1.415
        art.face(
            [at(x, 1.101, z) for x, z in [(u, 1.31), (u, 2.144), (u + 1.309, 2.144), (u + 1.309, 1.31)]],
            (GLASS,) * 4,
        )


def lodge(k, art):
    walls = pictured(k, "VisitorMasonry")
    ends = pictured(k, "VisitorGable")
    a, h = site(k, 9011, -17.42)
    # Retain the uphill side of the pad. The deck stairs descend with the approach.
    art.box(a(0, 0, -2.25), (23.284, 15.242, 3.823), h, STONE)
    art.box(a(0.1, 0, 1.56), (23.594, 15.642, 0.204), h, lin(0xB99C78))
    art.box(a(0, 0, 1.761), (21, 8, 3.85), h, STONE)
    for sign in (-1, 1):
        points = [a(-11.35, 0, 7.74), a(11.35, 0, 7.74), a(11.35, sign * 4.85, 5.61), a(-11.35, sign * 4.85, 5.61)]
        art.face(points if sign > 0 else points[::-1], (lin(0x824324),) * 4)
        art.face(points[::-1] if sign > 0 else points, (WOOD,) * 4)
        gable = [a(sign * 11.35, -4.85, 5.61), a(sign * 11.35, 4.85, 5.61), a(sign * 11.35, 0, 7.74)]
        art.face(gable if sign > 0 else gable[::-1], (WOOD,) * 3)
    uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    picture(
        walls, (a(-10.46, 4.079, 1.81), a(10.46, 4.079, 1.81), a(10.46, 4.079, 5.52), a(-10.46, 4.079, 5.52)), uv
    )
    for side in (-1, 1):
        picture(
            ends,
            (
                a(side * 10.57, -3.971, 1.78),
                a(side * 10.57, 3.971, 1.78),
                a(side * 10.57, 3.971, 5.609),
                a(side * 10.57, -3.971, 5.609),
            ),
            uv,
        )
        beam(art, a(-11.394, 0, 7.764), a(-11.394, 4.874 * side, 5.609), 0.18, 0.218, WOOD)
        for z in (2.014, 5.464):
            art.box(a(0, 4.697 * side, z), (22.637, 0.17, 0.156), h, WOOD)
        for v in (-3.75, -1.52, 1.52, 3.75):
            art.box(a(10.62 * side, v, 1.719), (0.196, 0.166, 3.81), h, WOOD)
    # Timber porch along the road, with skylights on the long roof.
    art.box(a(0, 5.621, 5.1), (22.352, 3.76, 0.278), h, WOOD)
    art.face([a(u, v, 5.1) for u, v in ((-11, 4), (-11, 7.43), (11, 7.43), (11, 4))], (WOOD,) * 4)
    for u in (-10, -6.666, -3.333, 0, 3.333, 6.666, 10):
        art.box(a(u, 6.97, 1.66), (0.197, 0.234, 3.57), h, WOOD)
        beam(art, a(u, 6.97, 4.125), a(u, 5.72, 5.137), 0.117, 0.134, WOOD)
        for sign in (-1, 1):
            beam(art, a(u, 6.97, 4.381), a(u + 0.8 * sign, 6.97, 5.13), 0.112, 0.157, WOOD)
    for u in range(-10, 11):
        beam(art, a(u, 0, 7.741), a(u, 4.872, 5.631), 0.068, 0.062, lin(0x573C2E))
    for u in (-8, -3, 2, 7):
        for j in range(2):
            art.box(a(u, 1.903 + j * 0.534, 6.731 - j * 0.22), (2.3, 0.57, 0.32), h, GLASS)
    art.box(a(-10.648, 0, 5.349), (0.18, 7.52, 0.754), h, WOOD)
    words(
        art,
        "VISITOR INFORMATION",
        a(-10.776, 0, 5.536),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.534,
        7.1,
        0xFFF6CD,
    )
    # Front door beneath the sheltered gable.
    for v in (-0.6, 0.6):
        art.box(a(-10.654, v, 1.769), (0.108, 1.135, 2.211), h, GLASS)
        art.box(a(-10.73, v * 0.386, 2.49), (0.071, 0.044, 0.57), h, WHITE)
    art.box(a(-11.464, 0, 4.276), (1.942, 4.44, 0.202), h, WOOD)
    for v in (-2, 2):
        art.box(a(-11.902, v, 1.622), (0.185, 0.212, 2.712), h, WOOD)
    for j in range(21):
        art.box(a(-11.965 - 0.34 * j, 0, -2.79), (0.369, 2.99, 4.554 - 0.195 * j), h, lin(0xB69A76))
    for side in (-1, 1):
        for j in range(0, 21, 4):
            art.box(a(-11.965 - 0.34 * j, 1.355 * side, 1.71 - 0.195 * j), (0.082, 0.094, 1.041), h, WOOD)
        beam(art, a(-11.965, 1.355 * side, 2.74), a(-18.765, 1.355 * side, -1.16), 0.126, 0.126, WOOD)


def apron(k, art):
    asphalt = lin(0x56565A)
    for d in range(8982, 9028, 2):
        for v, w in [(-4.18, -9.49), (-9.49, -15.267), (-15.267, -25.91)]:
            art.face([k.road.pos(d + j, r, 0.012) for j, r in [(0, v), (0, w), (2, w), (2, v)]], (asphalt,) * 4)
    for off in (-8.243, -12.68, -15.84, -19.03, -22.28):
        beam(art, k.road.pos(8990, off, 0.029), k.road.pos(8998, off, 0.029), 0.096, 0.024, WHITE)
    for d in range(8964, 9046, 4):
        a, h = site(k, d, 4.66)
        art.box(a(0, 0, -0.243), (0.386, 0.386, 0.107), h, BLACK)
        art.tube(a(0, 0, -0.168), 0.176, 0.043, 0.754, lin(0xFF5E0D), lin(0xFF7A17), 8)
        art.tube(a(0, 0, 0.213), 0.124, 0.105, 0.127, WHITE, WHITE, 8)
    for i in range(30):
        a, h = site(k, 8976 + i * 0.49, 5.82)
        art.box(a(0, 0, -0.293), (0.515, 0.333, 0.427 + 0.059 * math.sin(i)), h, STONE)
    for i in range(27):
        silversword(k, art, 8982 + i * 0.692, 6.81 + i % 3 * 1.13, 0.87 + 0.51 * math.sin(i * 0.739))


def cut(k, art):
    # Ocher seams lie between loose black ash bands. Keep a clean turnout below the bucket.
    tints = (
        0x502C26,
        0x915336,
        0xF28B47,
        0x683120,
        0x4D2825,
        0xB65628,
        0xDB7D41,
        0x773523,
        0x3E2728,
        0x683C2C,
        0xB55D3A,
    )
    profile = (
        (1, -0.661),
        (1.5, 0.821),
        (1.73, 1.115),
        (2.11, 1.482),
        (2.15, 2.284),
        (2.47, 2.78),
        (2.85, 3.042),
        (3.4, 3.303),
        (4.014, 4.91),
        (5.41, 5.324),
        (9, 6.1),
        (17, -6.91),
    )
    for front, back in (
        (9730, 9920),
        (11540, 11682),
        (13236, 13570),
        (14669, 14874),
        (16368, 16550),
        (18280, 18520),
        (19913, 20030),
    ):
        previous = None
        for d in range(front, back, 3):
            row = []
            scale = smooth(front, front + 34, d) * (1 - smooth(back - 31, back, d))
            pullout = 7.1 * (1 - smooth(8, 29, abs(d - 14756)))
            for i, (offset, h) in enumerate(profile):
                distance = offset + 4.687 + pullout + 0.241 * math.sin(d * 0.692 + offset)
                j = 0.343 * math.sin(d * 0.17 + i * 0.182) + 0.67 * math.cos(0.053 * d)
                row.append(k.road.pos(d, -distance, scale * (h + j) - 0.58 * (1 - scale)))
            if previous:
                for i, (s, t, u, v) in enumerate(zip(previous, previous[1:], row[1:], row)):
                    paint = lin(tints[i])
                    shadow = tuple(x * 0.78 for x in paint[:3]) + (1,)
                    art.face((s, t, u, v), (shadow, paint, paint, shadow))
            previous = row
    a, h = site(k, 14756, -8.82)
    art.box(a(0, 0, -1.565), (12.092, 7.88, 1.493), h, lin(0x956650))
    art.box(a(0.202, 0, -0.066), (5.647, 3.58, 0.028), h + 0.358, lin(0x3A2721))
    for i in range(47):
        t = i * 2.4
        x, y, _ = a(4.719 * math.cos(t), 3.627 * math.sin(t), 0)
        c = lin(0xA66A4B if i % 3 else 0x5B3729)
        art.tube((x, y, k.height_at(x, y) - 0.049), 0.537, 0.214, 0.372 + 0.197 * math.cos(t), c, c, 5, c)


def visitor(k, art):
    apron(k, art)
    lodge(k, art)
    van(k, art)
    cut(k, art)
    signs = pictured(k, "MaunaSigns")
    for d, tile in (
        (8954, 0),
        (9040, 1),
        (10610, 2),
        (13566, 1),
        (14814, 2),
        (16800, 1),
        (18500, 2),
        (20344, 2),
        (25244, 3),
    ):
        a, h = site(k, d, -10.36 if tile == 3 else -5.04)
        art.box(a(0, 0, -0.377), (0.133, 0.129, 2.713), h, STONE)
        half = 1.08 if tile == 3 else 0.796
        bottom = 0.69 if tile == 3 else 1.23
        u = tile % 2 * 0.5
        v = (1 - tile // 2) * 0.5
        picture(
            signs,
            (a(-0.103, half, bottom), a(-0.103, -half, bottom), a(-0.103, -half, 2.47), a(-0.103, half, 2.47)),
            ((u + 0.004, v + 0.004), (u + 0.496, v + 0.004), (u + 0.496, v + 0.496), (u + 0.004, v + 0.496)),
        )
