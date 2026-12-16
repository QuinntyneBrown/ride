"""The Iten shoulders, from a murram pond to the timber balcony at the rim.

Local coordinates are forward, left, up. Heights refer to the road centre.
Road users, coaches, vendor, crake and canopy all live in the ride renderer.
"""

import math

from arenberg import beam
from iten_landmarks import site
from worldkit import lin

BARK = lin(0x604330)
WOOD = lin(0x99623B)
CREAM = lin(0xF5E9C8)
STEEL = lin(0xA5AFB0)
BLACK = lin(0x242C32)


def sisal(k, art, point, scale):
    x, y, z = point
    for j in range(12):
        a = j * 2.41
        dx, dy = math.cos(a), math.sin(a)
        width = 0.089 * scale
        reach = scale * k.rng.uniform(0.29, 0.83)
        height = scale * k.rng.uniform(0.46, 1.18)
        joint = (x + dx * reach * 0.3, y + dy * reach * 0.3, z + height * 0.4)
        art.face(
            (
                (x, y, z),
                (joint[0] + width * dy, joint[1] - width * dx, joint[2]),
                (x + dx * reach, y + dy * reach, z + height),
                (joint[0] - width * dy, joint[1] + width * dx, joint[2]),
            ),
            (lin(0x2A4B3F), lin(0x749380), lin(0xCADEAF), lin(0x508672)),
        )


def wetland(k, art):
    # Level pool with a narrow shelf on the road side and a sloping muddy lip.
    at, _ = site(k, 87.4)
    surface = at(0, 0, -0.97)[2]
    centre = at(-3.4, 14.2, -0.97)

    def edge(i, rise, scale=1):
        angle = math.tau * i / 72
        d = 84 + 17 * math.cos(angle) * scale
        offset = 14.2 + 9.93 * math.sin(angle) * scale
        x, y, _ = k.road.pos(d, offset)
        return x, y, surface + rise

    for i in range(72):
        a, b = edge(i, 0), edge(i + 1, 0)
        # The water reflects the low warm sky on its far bank.
        hue = lin(0xAA8664 if a[1] > centre[1] else 0x755F49)
        art.face((centre, a, b), (lin(0xAA9487), hue, hue))
        for lo, hi, w0, w1, colour in (
            (1, 1.05, 0, 0.13, 0x895839),
            (1.05, 1.18, 0.13, 0.41, 0x9C7036),
            (1.18, 1.62, 0.41, 0.54, 0x7C8B42),
        ):

            def shore(j, s, w):
                if s <= 1.05:
                    return edge(j, w, s)
                x, y, z = edge(j, w, s)
                d = 84 + 17 * math.cos(math.tau * j / 72) * s
                off = 14.2 + 9.93 * math.sin(math.tau * j / 72) * s
                if off < 5.09:
                    return k.road.pos(d, max(3.73, off), -0.245 if s > 1.5 else -0.653)
                return (x, y, k.height_at(x, y) - 0.05) if s > 1.5 else (x, y, z)

            art.face(
                (shore(i, lo, w0), shore(i, hi, w1), shore(i + 1, hi, w1), shore(i + 1, lo, w0)),
                (lin(colour),) * 4,
            )
        if i < 44 or i > 64:
            sisal(k, art, edge(i, 0.005, 1.055), k.rng.uniform(0.84, 1.66))
            if i % 3 == 0:
                sisal(k, art, edge(i, 0.18, 1.09), 0.91)
    for i in range(104):
        a = k.rng.random() * math.tau
        r = math.sqrt(k.rng.random())
        x, y, z = edge(a / math.tau * 72, 0.012, r * 0.9)
        dx = k.rng.uniform(0.13, 1.16)
        art.face(
            ((x - dx, y, z), (x, y - 0.052, z), (x + dx, y, z), (x, y + 0.048, z)),
            (lin(0xA7826A), lin(0xEAD4A7), lin(0xCFB095), lin(0xFBE7C2)),
        )
    # Toe shelf where the black crake stands.
    for j in range(3):
        at, h = site(k, 87.4 + j * 0.17, 5.69 + j * 0.33)
        art.tube(
            at(0, 0, -1.32),
            0.735 - j * 0.18,
            0.6 - j * 0.156,
            0.366 - j * 0.014,
            lin(0x422921),
            lin(0x7A5537),
            10,
            lin(0x916C41),
        )
    # The barrel faces upstream. A pair of flared wings return into the bank.
    at, h = site(k, 92.6, 6.3)
    art.box(at(0.02, 0, -1.39), (0.54, 3.47, 2.13), h, lin(0xDFD6BA))
    art.box(at(0, 0, 0.694), (0.64, 3.65, 0.144), h, CREAM)
    for sign in (-1, 1):
        for j in range(6):
            art.box(
                at(-0.32 - 0.204 * j, sign * (1.538 + 0.128 * j), -1.36),
                (0.34, 0.28, 1.959 - 0.162 * j),
                h,
                lin(0xCAC3AF),
            )

    def circle(r, i, depth):
        a = math.tau * i / 22
        return at(depth, r * math.sin(a), -0.379 + r * math.cos(a))

    for i in range(22):
        art.face(
            (at(-0.27, 0, -0.379), circle(0.685, i, -0.29), circle(0.685, i + 1, -0.29)), (lin(0x211E1B),) * 3
        )
        art.face(
            (
                circle(0.658, i, -0.44),
                circle(0.842, i, -0.44),
                circle(0.842, i + 1, -0.44),
                circle(0.658, i + 1, -0.44),
            ),
            (CREAM,) * 4,
        )
        for r in (0.658, 0.842):
            art.face(
                (circle(r, i, -0.25), circle(r, i, -0.44), circle(r, i + 1, -0.44), circle(r, i + 1, -0.25)),
                (lin(0x969284),) * 4,
            )
    for j in range(12):
        x, y, _ = k.road.pos(94 + j * 0.59, 4.32)
        sisal(k, art, (x, y, k.height_at(x, y) - 0.19), 0.81)


def crown(art, x, y, z, r, h, tint):
    # Offset rings make an irregular crown instead of a straight cone.
    def ring(a, scale, rise):
        reach = r * scale * (1 + 0.21 * math.sin(3 * a + y + rise))
        return x + reach * math.cos(a), y + reach * math.sin(a), z + h * (rise + 0.138 * math.cos(a * 4.1 + x))

    for i in range(7):
        a = math.tau * i / 7
        b = math.tau * (i + 1) / 7
        mid = ring(a, 1, 0.273)
        end = ring(b, 1, 0.273)
        tip = ring(a, 0.624, 0.813)
        edge = ring(b, 0.624, 0.813)
        grass = lin(0x5E843B if i % 3 == 0 else 0x456B3B)
        art.face((ring(a, 0.486, -0.17), ring(b, 0.486, -0.17), end, mid), (tint, tint, tint, grass))
        art.face((mid, end, edge, tip), (tint, grass, lin(0x728B43), grass))
        art.face((tip, edge, (x + r * 0.261, y - r * 0.226, z + h)), (grass, lin(0x668344), lin(0x8D9A51)))


def windbreak(k, art, d, side, h):
    x, y, _ = k.road.pos(d, side)
    z = k.height_at(x, y) - 0.51
    art.tube((x, y, z), 0.218, 0.081, h * 0.91, BARK, lin(0xAB8561), 7)
    for j in range(7):
        angle = j * 2.19 + d
        base = z + h * (0.255 + j * 0.092)
        width = h * (0.133 - 0.0115 * j)
        dx, dy = width * 0.38 * math.cos(angle), width * 0.38 * math.sin(angle)
        tint = lin(k.rng.choice((0x365831, 0x2B4A35, 0x2B4A39, 0x436F45)))
        crown(art, x + dx, y + dy, base, width, h * 0.262, tint)


def training(k, art):
    # Hand-cut palisade and a timber sign on the left. Thin post-and-wire opposite.
    for i in range(84):
        at, _ = site(k, 2839 + i * 0.389, 5.91 + 0.119 * math.cos(i * 0.242))
        beam(
            art,
            at(0, 0, -0.5),
            at(k.rng.uniform(-0.14, 0.14), 0.11, k.rng.uniform(0.93, 1.49)),
            0.163,
            BARK if i % 3 else WOOD,
        )
    for side in (-1, 1):
        at, h = site(k, 2851, 5.07 + side * 0.973)
        art.box(at(0.134, 0, -0.393), (0.168, 0.14, 2.261), h, BARK)
    at, h = site(k, 2851, 5.07)
    art.box(at(0.083, 0, 1.246), (0.129, 2.46, 0.56), h, CREAM)
    for d, side in ((30, -1), (2844, -1), (5573, 1)):
        previous = None
        for j in range(5):
            at, h = site(k, d + j * 37, 6.34 * side)
            beam(art, at(0, 0, -0.62), at(0.385, 0, 7.52), 0.176, BARK)
            art.box(at(0.35, 0, 6.74), (0.174, 2.52, 0.14), h, WOOD)
            for v in (-1.09, 0.96):
                art.tube(at(0.35, v, 6.88), 0.087, 0.087, 0.24, BLACK, STEEL, 6)
                if previous:
                    a = previous(0.35, v, 7.04)
                    b = at(0.35, v, 7.04)
                    mid = tuple((q + t) / 2 for q, t in zip(a, b))
                    mid = (mid[0], mid[1], mid[2] - 0.46)
                    beam(art, a, mid, 0.027, BLACK)
                    beam(art, mid, b, 0.027, BLACK)
            previous = at
    for start, side, n in (
        (68, -9.9, 9),
        (92, 31, 9),
        (2770, 10, 31),
        (2810, -9.5, 17),
        (5587, 18, 18),
        (5625, -21, 18),
        (8680, 116, 22),
        (8837, 55, 6),
    ):
        for j in range(n):
            windbreak(
                k,
                art,
                start + 5.14 * j + k.rng.uniform(-1.29, 1.29),
                side + k.rng.uniform(-2.31, 2.19),
                k.rng.uniform(9.8, 17.74),
            )
    for start, side, span in (
        (47, -5.66, 92),
        (2691, 5.7, 226),
        (2820, -5.8, 81),
        (5610, -12, 54),
        (8730, -7.7, 84),
    ):
        for j in range(0, span, 2):
            if k.rng.random() < 0.128:
                continue
            x, y, _ = k.road.pos(start + j + k.rng.uniform(-0.46, 0.46), side + k.rng.uniform(-0.27, 0.29))
            z = k.height_at(x, y) - 0.34
            tint = lin(k.rng.choice((0x375839, 0x42642F, 0x647A35)))
            crown(art, x, y, z, k.rng.uniform(0.826, 1.18), k.rng.uniform(0.87, 1.48), tint)
            if j % 5 == 0:
                sisal(k, art, (x + 0.751, y + 0.097, z + 0.287), 0.796)


def farm(k, art):
    # A silver gate with shallow flutes. The open pasture is on the opposite verge.
    at, h = site(k, 5624, 6.25)
    for u in (-2.87, 2.87):
        art.box(at(u, 0, -0.55), (0.213, 0.228, 2.13), h, BARK)
    for j in range(32):
        art.box(
            at(j * 0.169 - 2.62, (j % 2) * 0.048, 0.034),
            (0.18, 0.082, 1.166),
            h,
            STEEL if j % 2 else lin(0xCDD0BB),
        )
    for z in (-0.09, 1.183):
        art.box(at(0, -0.06, z), (5.54, 0.126, 0.129), h, WOOD)
    beam(art, at(-2.69, -0.144, -0.094), at(2.69, -0.144, 1.261), 0.112, WOOD)
    for first, last in ((5580, 5621), (5627, 5670)):
        for d in range(first, last, 4):
            at, h = site(k, d, 6.25)
            art.box(at(0, 0, -0.43), (0.117, 0.157, 1.69), h, BARK)
            for n in range(3):
                p = min(last, d + 4)
                beam(art, at(0, 0, 0.28 + n * 0.393), k.road.pos(p, 6.25, 0.28 + n * 0.393), 0.024, STEEL)
    # Densely planted rows with drooping blades, emerging above low bean plants.
    for i in range(31):
        for row in range(4):
            d = 5609 + 0.859 * i
            side = 7.5 + row * 1.164
            if 5619 < d < 5626 and row == 0:
                continue
            side *= 1 if row > 0 or i % 4 else -1
            if side < 0:
                side = -10.19
            x, y, _ = k.road.pos(d + 0.203 * math.sin(i), side)
            z = k.height_at(x, y)
            high = k.rng.uniform(1.775, 2.499)
            art.tube((x, y, z - 0.127), 0.051, 0.023, high + 0.24, lin(0x4A7B39), lin(0x9CBA4A), 4)
            for n in range(7):
                a = n * 2.42 + i * 2.46
                dx, dy = math.sin(a), math.cos(a)
                base = z + (0.147 + n * 0.106) * high
                pts = (
                    (x, y, base),
                    (x + 0.41 * dx + 0.096 * dy, y + 0.41 * dy - 0.096 * dx, base + 0.32),
                    (x + 0.87 * dx, y + 0.87 * dy, base + 0.057),
                    (x + 0.41 * dx - 0.078 * dy, y + 0.41 * dy + 0.078 * dx, base + 0.38),
                )
                art.face(pts, (lin(0x376B28), lin(0x609E38), lin(0x8FBA42), lin(0x539031)))
            for sign in (-1, 1):
                beam(
                    art,
                    (x, y, z + high - 0.103),
                    (x + sign * 0.179, y + 0.173, z + high + 0.221),
                    0.033,
                    lin(0xE4B373),
                )
    for j in range(11):
        at, h = site(k, 5616 + j * 3.87, -11.08)
        for n in range(4):
            art.box(at(0, -n * 1.058, -0.483), (3.7, 0.827, 0.655), h, lin(0x689238 if n % 2 else 0x537A36))
    for d, side in ((5646, 11.55), (5661, 17), (5674, -20), (124, 18), (171, 16), (2913, -16)):
        at, h = site(k, d, side)
        art.box(at(0, 0, -2), (10, 6.06, 5.09), h, lin(0xC98850))
        art.roof(at(0, 0, 3.05), 10.94, 7.183, 1.43, h, lin(0xA34D32))
        art.box(at(0, 0, 2.914), (11, 6.53, 0.17), h, CREAM)
        for sign in (-1, 1):
            for u in (-3.53, 2.93):
                art.box(at(u, 3.1 * sign, 0.738), (1.71, 0.128, 1.67), h, lin(0x214750))
                for y in (0.693, 1.576, 2.423):
                    art.box(at(u, 3.184 * sign, y), (1.959, 0.168, 0.113), h, CREAM)
                for dx in (-0.858, 0, 0.858):
                    art.box(at(u + dx, 3.203 * sign, 0.787), (0.086, 0.128, 1.75), h, CREAM)
            art.box(at(0, 3.11 * sign, -0.49), (1.365, 0.122, 2.87), h, lin(0x22615D))
            art.box(at(-5.1, sign * 1.47, 0.738), (0.149, 1.584, 1.67), h, lin(0x214750))
            for y in (0.654, 1.46, 2.42):
                art.box(at(-5.193, sign * 1.47, y), (0.147, 1.881, 0.117), h, CREAM)
            for dv in (-0.785, 0, 0.785):
                art.box(at(-5.223, sign * 1.47 + dv, 0.792), (0.111, 0.09, 1.715), h, CREAM)
            art.box(at(0, sign * 3.14, -0.69), (9.97, 0.19, 1.113), h, lin(0xB87950))
        art.box(at(-5.061, 0, -0.72), (0.15, 6.197, 1.136), h, lin(0xB87950))


def matatu(k, art):
    on_road, h = site(k, 12831.9, -6.48)
    grade = k.s[k.road.index(12831.9)]["g"] * 0.01

    def at(u, v, w):
        return on_road(u, v, w + grade * u)

    ivory = lin(0xE9EDDF)
    stripe = lin(0xFBBA20)
    green = lin(0x0D7457)
    glass = lin(0x284A58)
    art.box(at(0, 0, 0.03), (5.54, 1.92, 0.873), h, ivory)
    art.box(at(0, 0, 0.903), (5.47, 1.95, 0.164), h, stripe)
    art.box(at(0, 0, 1.06), (5.39, 1.917, 0.87), h, ivory)
    art.box(at(0, 0, 1.932), (5.51, 1.98, 0.097), h, green)
    art.box(at(0, 0, 0.028), (5.55, 1.96, 0.211), h, green)
    for side in (-1, 1):
        for n in range(5):
            art.box(at(-2.076 + n * 1.041, side * 0.962, 1.18), (0.902, 0.047, 0.634), h, glass)
            art.box(at(-2.083 + n * 1.041, side * 0.996, 1.51), (0.9, 0.032, 0.048), h, STEEL)
        for u in (-1.7, 1.7):
            # Concentric twelve-sided tyre and hub on the forward / vertical plane.
            for radius, shade, off in ((0.38, BLACK, 1.025), (0.197, STEEL, 1.042), (0.084, BLACK, 1.071)):

                def point(j, u=u, radius=radius, off=off, side=side):
                    angle = math.tau * j / 12
                    return at(u + radius * math.cos(angle), off * side, 0.069 + radius * math.sin(angle))

                for n in range(12):
                    art.face((at(u, off * side, 0.069), point(n), point(n + 1)), (shade,) * 3)
                    if shade == BLACK and radius > 0.35:
                        art.face(
                            (point(n), point(n + 1), point(n + 1, off=0.783), point(n, off=0.783)), (BLACK,) * 4
                        )
                        art.face(
                            (at(u, 0.783 * side, 0.069), point(n + 1, off=0.783), point(n, off=0.783)),
                            (BLACK,) * 3,
                        )
        for z in (0.74, 1.611):
            art.box(at(1.31, side * 0.986, z), (0.182, 0.043, 0.054), h, BLACK)
        art.box(at(-0.063, 0.81 * side, 2.132), (4.621, 0.057, 0.058), h, BLACK)
        for u in (-2, -0.42, 0.431, 2):
            art.box(at(u, side * 0.81, 1.988), (0.072, 0.067, 0.212), h, BLACK)
        art.box(at(-2.697, 0.432 * side, 1.233), (0.065, 0.775, 0.528), h, glass)
        art.box(at(-2.813, 0.76 * side, 0.602), (0.091, 0.207, 0.292), h, lin(0xBC3428))
        art.box(at(-2.815, 0.76 * side, 0.851), (0.091, 0.207, 0.102), h, stripe)
        for n in range(6):
            v = side * (0.283 + n * 0.105)
            beam(art, at(-2.789, v, 0.25), at(-2.789, v + 0.089, 0.521), 0.099, CREAM if n % 2 else lin(0xC62524))
    art.box(at(-2.813, 0, 0.633), (0.066, 0.512, 0.214), h, stripe)
    art.box(at(-2.834, 0, 0.026), (0.213, 1.99, 0.113), h, STEEL)
    for j, tint in enumerate((0xB79470, 0x715342, 0x286E70)):
        art.box(at(-1.28 + j * 1.26, 0, 2.029), (1.13, 1.283, 0.41 - j * 0.054), h, lin(tint))
        for sign in (-1, 1):
            art.box(at(-1.28 + j * 1.26 + sign * 0.324, 0, 2.032), (0.061, 1.322, 0.443 - j * 0.054), h, BLACK)


def market_arch(k, art):
    at, h = site(k, 12843)
    rust = lin(0xAF492F)
    red = lin(0xC6462E)
    green = lin(0x22764C)
    for sign in (-1, 1):
        v = 5.39 * sign
        for dy in (-0.44, 0.44):
            for dx in (-0.26, 0.26):
                art.box(at(0.55 + dx, v + dy, -0.535), (0.123, 0.122, 5.74), h, BLACK)
                art.box(at(0.55 + dx, v + dy, -0.533), (0.274, 0.273, 0.745), h, CREAM)
        art.box(at(0.539, v, 1.25), (0.892, 1.543, 4.736), h, rust)
        for i, shade in enumerate((green, CREAM, red, CREAM, BLACK)):
            art.box(at(0.541, v, 2.5 + i * 0.39), (0.94, 1.586, 0.393), h, shade)
        beam(art, at(0.534, v, 4.995), at(0.53, v * 0.788, 6.647), 0.874, rust)
    art.box(at(0.405, 0, 4.462), (0.611, 9.769, 1.632), h, green)
    art.box(at(0.371, 0, 6.073), (0.63, 9.874, 0.211), h, red)
    for i in range(18):

        def top(x):
            v = 5.842 * (x / 9 - 1)
            return v, 7.265 - 0.0428 * v * v

        v, z = top(i)
        w, t = top(i + 1)
        beam(art, at(0.41, v, z), at(0.41, w, t), 0.274, rust)
        art.face((at(0.594, v, 6.037), at(0.594, v, z), at(0.594, w, t), at(0.594, w, 6.037)), (rust,) * 4)
    for z, col in ((6.13, CREAM), (6.31, BLACK)):
        art.box(at(0.284, 0, z), (0.367, 9.21, 0.162), h, col)


def stalls(k, art):
    # A raised fruit stand with two banks of produce and hanging bunches.
    at, h = site(k, 12818.7, -5.83)
    for u in (-2.127, 1.932):
        art.box(at(u, -0.79, -0.442), (0.104, 0.104, 2.98), h, BARK)
        art.box(at(u, 0.462, -0.423), (0.104, 0.104, 2.712), h, BARK)
    for i in range(12):
        u = -2.07 + i * 0.376
        shade = lin(0xDC4F30 if i % 2 else 0xF0AA32)
        beam(art, at(u, -1.285, 2.51), at(u, 1.261, 2.19), 0.371, shade)
        art.box(at(u, 1.264, 1.927), (0.377, 0.054, 0.29), h, shade)
    for du, dv in ((-0.941, 0.701), (0.447, 0.769), (1.44, 0.979)):
        art.box(at(du, dv, -0.319), (0.966, 0.644, 0.738), h, WOOD)
        for z in (-0.192, 0.038, 0.266):
            art.box(at(du, dv + 0.33, z), (0.971, 0.055, 0.142), h, lin(0xD29A4A))
        for j in range(5):
            for n in range(4):
                tint = lin(
                    k.rng.choice((0xA4B924, 0x628331)) if du > 1 else k.rng.choice((0xE93F26, 0xCF2322, 0xF4A02C))
                )
                art.tube(
                    at(du + (0.18 * j - 0.36), dv + 0.141 * (n - 1.5), 0.42),
                    0.085,
                    0.065,
                    0.152,
                    tint,
                    tint,
                    7,
                    tint,
                )
        for sign in (-1, 1):
            art.box(at(du, dv + sign * 0.319, 0.388), (0.992, 0.077, 0.12), h, BARK)
            art.box(at(du + sign * 0.48, dv, 0.388), (0.066, 0.663, 0.12), h, BARK)
    for x in (-1.21, 1.377):
        for j in range(6):
            atx = x + math.cos(j * 2.24) * 0.134
            beam(
                art,
                at(atx, 0.686, 2.134 - j * 0.063),
                at(atx - 0.088, 0.736, 1.916 - j * 0.067),
                0.108,
                lin(0xFDCE3A),
            )
    for u in (-2.4, 2.316):
        art.tube(at(u, 0.495, -0.34), 0.289, 0.24, 0.694, lin(0xA47F66), CREAM, 10, lin(0xC49549))
    # Street-side rolling shutters and shallow coloured awnings.
    for side in (-1, 1):
        for j in range(7):
            d = 12804 + j * 8.248
            at, h = site(k, d, side * (11.58 if side < 0 else 9.69))
            paint = lin((0xEA7844, 0x4CB7BC, 0x3C728A, 0xD0A948, 0x306647, 0x2456A5, 0xB35A42)[j])
            art.box(at(0, 0, -1.2), (7.873, 5.499, 4.563), h, paint)
            art.roof(at(0, 0, 3.323), 7.495, 5.636, 0.651, h, STEEL)
            art.box(at(0, -2.84 * side, 2.632), (7.97, 0.23, 1.16), h, paint)
            art.box(at(0, -2.934 * side, 3.581), (8, 0.263, 0.141), h, CREAM)
            for x in (-2.163, 2.119):
                art.box(at(x, -2.822 * side, 0.29), (2.261, 0.146, 1.826), h, BLACK)
                for i in range(5):
                    art.box(at(x - 0.84 + 0.431 * i, -2.927 * side, 0.322), (0.046, 0.049, 1.784), h, STEEL)
            art.box(at(0, -2.811 * side, -0.295), (1.578, 0.166, 2.74), h, STEEL)
            for i in range(11):
                art.box(at(-0.69 + i * 0.134, -2.955 * side, -0.248), (0.055, 0.06, 2.622), h, lin(0x7C8C99))
            art.box(at(0, -3.427 * side, 2.392), (7.71, 1.39, 0.138), h, CREAM)
            for x in (-3.58, 3.58):
                art.box(at(x, -3.812 * side, -0.53), (0.082, 0.088, 2.968), h, paint)
    # Vaulted hall, hanging ribs, timber posts and five skylights.
    at, h = site(k, 12874, -15.85)
    for j in range(24):

        def vault(x, step):
            a = math.pi * step / 24
            return at(x, math.cos(a) * 8.65, 4.558 + 3.924 * math.sin(a))

        for i in range(10):
            a, b = -22 + 4.4 * i, -22 + 4.4 * (i + 1)
            hue = lin(0xC4DDE1 if i % 2 and 5 <= j <= 9 else 0xAD6348)
            pts = (vault(a, j), vault(a, j + 1), vault(b, j + 1), vault(b, j))
            art.face(pts, (hue,) * 4)
            art.face(pts[::-1], (lin(0x76483C),) * 4)
        front = vault(-22, j)
        art.face((at(-22, 0, 4.553), vault(-22, j + 1), front), (lin(0xAB4E33),) * 3)
        for x in (-22, -11, 0, 11, 22):
            beam(art, vault(x, j), vault(x, j + 1), 0.11, STEEL)
    for u in range(-22, 23, 11):
        for v in (-8.65, 8.65):
            art.box(at(u, v, -1.932), (0.276, 0.288, 6.578), h, BARK)
            art.box(at(u, v, -1.932), (0.441, 0.474, 3.432), h, CREAM)
    for v in (-8.55, 8.55):
        art.box(at(0, v, 3.62), (44.15, 0.316, 1.037), h, lin(0x94614A))
        art.box(at(0, v, 4.44), (44.358, 0.498, 0.27), h, CREAM)
    art.box(at(-22, 0, 3.763), (0.303, 17.57, 0.821), h, lin(0xCB7143))
    art.box(at(-22, 0, 4.406), (0.478, 17.77, 0.261), h, CREAM)
    art.box(at(0, -8.532, -2.067), (44, 0.434, 6.257), h, lin(0x804531))
    for j in range(12):
        u = -20 + j * 3.624
        tint = lin((0xDABC41, 0xCF4837, 0x287892, 0x4C744A)[j % 4])
        art.box(at(u, 6.766, -1.811), (3.162, 1.622, 2.841), h, WOOD)
        art.box(at(u, 6.681, 2.313), (3.748, 3.62, 0.281), h, tint)
        for dx in (-1.426, 1.426):
            art.box(at(u + dx, 7.89, 0.512), (0.102, 0.106, 2.047), h, STEEL)
        for n in range(4):
            art.tube(
                at(u - 1.1 + 0.733 * n, 7.08, 1.04), 0.332, 0.207, 0.36, lin(0x829132), lin(0xC9BE37), 6, tint
            )


def escarpment(k, art):
    # At the break in the rail, the path returns along the contour above the drop.
    for start, end in ((16730, 16944), (16953, 17040)):
        for d in range(start, end, 3):
            at, h = site(k, d, -4.783)
            art.box(at(0, 0, -1.14), (0.178, 0.174, 1.88), h, lin(0xA2957D))
            for z in (0.46, 0.702):
                beam(art, at(0, 0.081, z), k.road.pos(d + 3, -4.702, z), 0.146, STEEL)

    def centre(i):
        return (
            16948 + 14 * i / 24,
            -5.82 - 7.524 * math.sin(math.pi * i / 24),
            -0.172 - 0.887 * math.sin(math.pi * i / 24) ** 2,
        )

    # Crossbeams carry the short planks. The handrail follows the changing tangent.
    def deck(t, side, z=0):
        d, v, dz = centre(t)
        tangent = math.atan2(-0.985 * math.cos(math.pi * t / 24), 14 / 24)
        return k.road.pos(d - math.sin(tangent) * side, v + math.cos(tangent) * side, dz + z)

    for i in range(72):
        colour = lin((0xBA8F54, 0x97663E, 0xBE955E, 0xBB7D41)[i % 4])
        pts = (deck(i / 3, -1.21), deck((i + 0.95) / 3, -1.21), deck((i + 0.95) / 3, 1.21), deck(i / 3, 1.21))
        art.face(pts, (colour,) * 4)
    for side in (-1.12, 1.12):
        for i in range(0, 25, 2):
            beam(art, deck(i, side, -0.189), deck(i, side, 1.12), 0.112, BARK)
            if i < 24:
                beam(art, deck(i, side, 1.09), deck(i + 2, side, 1.09), 0.13, WOOD)
                beam(art, deck(i, side, -0.1), deck(i + 2, side, -0.1), 0.194, BARK)
                beam(art, deck(i, side, 0.56), deck(i + 2, side, 0.56), 0.05, STEEL)
            if not i % 4:
                x, y, z = deck(i, side)
                bottom = k.height_at(x, y) - 0.95
                if bottom < z - 0.04:
                    beam(art, (x, y, bottom), (x, y, z), 0.26, BARK)
                if i < 24:
                    beam(art, deck(i, side, -2.07), deck(i + 4, side), 0.118, WOOD)
    # Local stone with white mortar beds, globe lamps and thatch at the launch.
    for d in (16911, 16978):
        at, h = site(k, d, 10.18)
        point = at(0, 0, -0.55)
        art.tube(point, 4.35, 4.35, 1.36, BARK, lin(0xA37551), 16, lin(0xA26D47))
        for i in range(12):
            a = math.tau * i / 12
            art.tube(at(4.02 * math.cos(a), 4.02 * math.sin(a), 0.732), 0.117, 0.117, 2.32, BARK, WOOD, 7)
        for j in range(5):
            art.tube(
                at(0, 0, 2.57 + 0.524 * j),
                5.146 - 0.98 * j,
                4.09 - 0.98 * j,
                0.674,
                lin(0xA88142),
                lin(0xE2BB71),
                22,
            )
        art.tube(at(0, 0, 5.02), 0.704, 0.04, 0.518, WOOD, CREAM, 10)
        for i in range(-5, 6):
            art.box(at(i * 1.13, -4.47, -0.599), (1.099, 0.48, 0.937), h, lin(0xA2614C))
            art.box(at(i * 1.13, -4.47, 0.322), (1.129, 0.55, 0.12), h, CREAM)
            if i % 3 == 0:
                art.tube(at(i * 1.13, -4.47, 0.415), 0.051, 0.051, 0.816, BLACK, BLACK, 6)
                art.tube(at(i * 1.13, -4.47, 1.23), 0.141, 0.211, 0.182, CREAM, CREAM, 8)
                art.tube(at(i * 1.13, -4.47, 1.4), 0.206, 0.036, 0.156, CREAM, CREAM, 8, CREAM)
    # Fringes of scrub below the launch, with a narrow clearing at the steps.
    for j in range(143):
        d = k.rng.uniform(16858, 17036)
        side = k.rng.uniform(-23, -9.62)
        if 16944 < d < 16966 and side > -16:
            continue
        x, y, _ = k.road.pos(d, side)
        z = k.height_at(x, y)
        crown(art, x, y, z - 0.84, k.rng.uniform(0.82, 1.57), k.rng.uniform(1.035, 1.92), lin(0x2A5C3D))


def pad(k, art, d, side, along, across, grade, tint):
    # Long edges of the platform follow the grade. Heights refer to the road itself.
    points = [
        k.road.pos(d + u, side + v, grade)
        for u, v in ((-along, -across), (along, -across), (along, across), (-along, across))
    ]
    art.face(points, (lin(tint),) * 4)


def verges(k, art):
    # Gravel at the outer rut and low tufts where bare clay returns to grass.
    for start, end in ((29, 147), (2770, 2961), (5570, 5680), (8660, 8860), (16816, 17061)):
        for i in range(start, end):
            sign = 1 if i % 2 else -1
            if (67 < i < 105 and sign > 0) or (16946 < i < 16961 and sign < 0):
                continue
            at, _ = site(k, i, 3.989 * sign)
            for j in range(4):
                u = k.rng.uniform(-0.93, 1.34)
                v = k.rng.uniform(0, 0.766) * sign
                high = k.rng.uniform(0.22, 0.46)
                if i > 16000 and sign < 0:
                    high *= 0.56
                shade = lin(k.rng.choice((0x64772F, 0x5D8138, 0x908036)))
                for q in range(3):
                    direction = q * 2.184 + i
                    reach = k.rng.uniform(0.15, 0.27)
                    x = u + math.cos(direction) * reach
                    y = v + math.sin(direction) * reach
                    art.face(
                        (at(u - 0.038, v, -0.357), at(u + 0.038, v + 0.04, -0.357), at(x, y, high - 0.294)),
                        (shade, shade, lin(0xBEBB56)),
                    )
            for j in range(3):
                offset = sign * k.rng.uniform(3.193, 3.518)
                d = i + k.rng.uniform(-0.95, 0.83)
                rad = k.rng.uniform(0.026, 0.078)
                colour = lin(k.rng.choice((0x986035, 0xD9A365, 0xB38845)))
                x, y, z = k.road.pos(d, offset, -0.106)
                art.face(
                    ((x - rad, y, z), (x + rad, y - rad, z), (x + 0.34 * rad, y + 0.24 * rad, z + rad)),
                    (colour,) * 3,
                )
            if i % 3 and math.sin(i / 8.1) + math.cos(i / 6.93) > 0.322:
                for j in range(6):
                    x, y, z = k.road.pos(i + k.rng.uniform(-1.1, 1.17), sign * k.rng.uniform(0.157, 0.242), 0.014)
                    shade = lin(0x7A8A34 if j % 3 else 0x94924A)
                    art.face(
                        (
                            (x - 0.054, y - 0.018, z),
                            (x + 0.052, y + 0.018, z),
                            (x + 0.085, y + 0.041, z + k.rng.uniform(0.04, 0.114)),
                        ),
                        (shade, shade, lin(0xB7BF62)),
                    )
    for sign in (-1, 1):
        # The soil in front of each shop is worn smooth under the awning.
        for d in range(12803, 12854, 3):
            across = 2.13 if sign == -1 else 1.44
            pad(
                k,
                art,
                d,
                sign * (3.94 + across),
                1.497,
                across,
                -0.246,
                k.rng.choice((0xD3A477, 0xC99D70, 0xCCA071)),
            )


def grove(k, art):
    # A second tree line breaks the distant horizon at each field boundary.
    for start, side in (
        (43, 41),
        (83, -28),
        (2777, -38),
        (5606, -49),
        (5640, 59),
        (8654, 131),
        (8852, -54),
        (12740, 35),
        (12825, -32),
    ):
        for i in range(14):
            d = start + 6.319 * i
            left = side + k.rng.uniform(-7.4, 9.4)
            x, y, _ = k.road.pos(d, left)
            z = k.height_at(x, y) - 0.88
            h = k.rng.uniform(7.85, 14.9)
            art.tube((x, y, z), 0.43, 0.19, h * 0.826, BARK, WOOD, 6)
            for j in range(4):
                a = d + j * 2.314
                dx = math.cos(a) * h * 0.194
                dy = math.sin(a) * h * 0.168
                level = z + h * (0.615 + j * 0.095)
                beam(art, (x, y, z + h * 0.56), (x + dx, y + dy, level + 0.48), 0.189, BARK)
                crown(art, x + dx, y + dy, level, h * 0.219, h * 0.213, lin(0x365E43))


def highlands(k, art):
    wetland(k, art)
    training(k, art)
    farm(k, art)
    matatu(k, art)
    market_arch(k, art)
    stalls(k, art)
    escarpment(k, art)
    verges(k, art)
    grove(k, art)
