"""Through arches, volcanic headlands, the mission and beach towers."""

import math

from bondi import beam
from haleiwa import painted
from iten_landmarks import site
from worldkit import lin

LIME = lin(0xE7DAC4)
WHITE = lin(0xFFF1CE)
OAK = lin(0x845539)
STEEL = lin(0x7F918A)


def anahulu(k, art, plant):
    # Work in bridge station coordinates to keep both 80-foot spans on the grade.
    def p(x, y, z):
        return k.road.pos(1340 + x, y, z)

    for side in (-1, 1):
        v = side * 4.05
        for x in (0, 24.4, 48.8):
            a, h = site(k, 1340 + x, v)
            bottom = -a(0, 0)[2] - 0.23
            art.box(a(0, 0, bottom), (2.28, 1.78, -bottom - 1.16), h, lin(0x94866F))
            art.box(a(0, 0, -1.37), (2.49, 2.04, 0.67), h, LIME)
            art.box(a(0, 0, -2.3), (1.19, 0.87, 4.32), h, LIME)
            art.box(a(0, 0, 1.97), (1.27, 0.94, 0.14), h, WHITE)
            if x == 0:
                art.box(a(-0.606, 0, 1.13), (0.071, 0.566, 0.54), h, lin(0x796343))
                for z in (1.243, 1.333, 1.422, 1.516):
                    art.box(a(-0.655, 0, z), (0.03, 0.366, 0.026), h, LIME)
        for start in (0, 24.4):
            for j in range(12):
                x = start + j * 24.4 / 12
                y = start + (j + 1) * 24.4 / 12

                def height(n):
                    return 1.56 + 3.57 * (1 - (n / 6 - 1) ** 2)

                a, h = site(k, 1340 + x, v)
                beam(art, p(x, v, height(j)), p(y, v, height(j + 1)), 0.53, 0.62, LIME)
                if j:
                    art.box(a(0, 0, 0.63), (0.22, 0.33, height(j) - 0.73), h, LIME)
                for z, w, r, c in ((0.51, 0.28, 0.85, LIME), (0.98, 0.35, 0.12, WHITE)):
                    beam(art, p(x, v, z), p(y, v, z), w, r, c)
                # Walkways outside the tied arches have a thinner open parapet.
                for z in (0.56, 1.04):
                    beam(
                        art,
                        p(x, side * 5.44, z),
                        p(y, side * 5.44, z),
                        0.08,
                        0.105,
                        STEEL,
                    )
                art.box(a(0, side * 1.39, -0.17), (0.1, 0.12, 1.23), h, STEEL)
                if side == 1 and j in (4, 6, 8):
                    beam(art, p(x, v, height(j)), p(x, -v, height(j)), 0.31, 0.24, LIME)
        for x in range(0, 49, 4):
            a, h = site(k, 1340 + x, v)
            art.box(a(0, 0, -0.43), (4.18, 2.96, 0.42), h, lin(0xBCB8A6))
    for x in (0, 24.4, 48.8):
        beam(art, p(x, -4.67, -1.117), p(x, 4.67, -1.117), 2.046, 1.473, LIME)
    # Boulder revetments and clumps of hau either side of the timber shop.
    for i in range(18):
        off = 6.82 + 1.192 * i
        size = 2.1 if i < 11 else 1.524
        for d, side in ((1339.25, 1), (1388.39, 1), (1340.1, -1), (1389, -1)):
            lava(
                k,
                art,
                d,
                off * side,
                size,
                size * 0.883,
                max(0.77, (k.road.pos(d)[2] - 0.331) * min(1, (31 - off) / 17)),
            )
    for d in (1324, 1394, 1402, 1408):
        plant(d, 23.7, 1, 11.21, 8.73)
        plant(d + 1.47, 25, 0, 9.72, 14)
    # Thin broken strips catch the sky either side of the span.
    for i in range(173):
        d = k.rng.uniform(1343, 1382)
        off = (1 if i % 4 else -1) * k.rng.uniform(6, 33)
        a, h = site(k, d, off)
        z = 0.153 - a(0, 0)[2]
        glaze = lin(k.rng.choice((0x59ABA4, 0x396061, 0x53AE98, 0x77C3AF)))
        width = k.rng.uniform(0.591, 2.83)
        art.face(
            (
                a(-width, 0.051, z),
                a(-0.114, -0.081, z),
                a(width, -0.114, z),
                a(0.074, 0.075, z),
            ),
            (glaze,) * 4,
        )
    for i in range(14):
        d = 1343 + 3 * i
        a, h = site(k, d, 7.4 + 2.8 * (i % 6))
        z = 0.169 - a(0, 0)[2]
        art.box(a(0, 0, z), (0.16, 3.24, 0.027), h, lin(0x8CC4AF))


def paumalu(k, art):
    a, h = site(k, 6590)
    art.box(a(0, 0, -0.77), (24, 10.91, 0.56), h, STEEL)
    for x in (6578, 6602):
        end, h = site(k, x)
        art.box(end(0, 0.563, -8), (1.571, 12.393, 7.987), h, lin(0x9B8366))
        art.box(end(0, 7.36, -5), (1.62, 2.764, 4.973), h, lin(0x8D7F64))
    for d in (6554, 6558, 6562, 6566, 6570, 6574, 6602, 6606, 6610, 6614, 6618):
        for lane, level in ((6.1, 0.009), (8.58, 0.011)):
            beam(
                art,
                k.road.pos(d, lane, level),
                k.road.pos(d + 4, lane, level),
                0.131,
                0.07,
                lin(0x907D58),
            )
        art.face(
            (
                k.road.pos(d, 6.1),
                k.road.pos(d + 4, 6.1),
                k.road.pos(d + 4, 8.58),
                k.road.pos(d, 8.58),
            ),
            (lin(0xAB9168),) * 4,
        )
        for v in (6.15, 8.48):
            beam(
                art,
                k.road.pos(d, v, -2.4),
                k.road.pos(d + 4, v, -2.4),
                0.38,
                4.72,
                lin(0x69523E),
            )
    for side in (-1, 1):
        for j in range(10):
            d = 6578 + j * 2.4
            a, h = site(k, d, 4.45 * side)
            art.box(a(0, 0, -0.46), (0.23, 0.27, 1.38), h, LIME)
            art.box(a(1.2, 0, 0.51), (2.46, 0.24, 0.28), h, LIME)
            art.box(a(1.2, 0, 0.92), (2.46, 0.23, 0.16), h, STEEL)
            if side == 1:
                # The bicycle and foot path is a separate crossing on the beach side.
                art.box(a(1.2, 2.87, -0.31), (2.42, 2.48, 0.31), h, OAK)
                for v in (1.7, 4.03):
                    art.box(a(0, v, -0.17), (0.12, 0.13, 1.27), h, OAK)
                    for z in (0.48, 1.08):
                        art.box(a(1.2, v, z), (2.48, 0.12, 0.13), h, OAK)
                    beam(art, a(0, v, 0.137), a(2.4, v, 1.039), 0.077, 0.114, OAK)


def lava(k, art, d, off, width, length, height):
    a, _ = site(k, d, off)
    z = -a(0, 0)[2]
    corners = []
    for n in range(9):
        t = n * math.tau / 9
        x = math.cos(t) * k.rng.uniform(0.8, 1.15) * width
        y = math.sin(t) * k.rng.uniform(0.71, 1.24) * length
        corners.append(
            (
                a(x, y, z),
                a(0.91 * x, 0.81 * y, z + height * k.rng.uniform(0.5, 0.86)),
                a(0.64 * x, 0.68 * y, z + height * k.rng.uniform(0.85, 1.13)),
            )
        )
    for n, (f, m, p) in enumerate(corners):
        g, u, q = corners[n - 1]
        low = lin(0x353239)
        mid = lin(k.rng.choice((0x574339, 0x514339, 0x51443F, 0x3A3337)))
        light = lin(k.rng.choice((0x89705C, 0x7B6757, 0x755443)))
        art.face((g, f, m, u), (low, low, mid, mid))
        art.face((u, m, p, q), (mid, mid, light, light))
        art.face((q, p, a(0, 0, z + height)), (light,) * 3)


def waimea(k, art, plant, shore):
    # Jump Rock's stepped edge runs across the beach into shallow water.
    for i in range(13):
        lava(
            k,
            art,
            2881 + 0.56 * i,
            14 + 1.62 * i,
            3.48,
            2.35,
            5.56 - 0.097 * i + k.rng.uniform(-0.46, 0.54),
        )
    for i in range(12):
        lava(
            k,
            art,
            2881 + k.rng.uniform(-5, 14),
            k.rng.uniform(31, 39),
            1.27,
            0.92,
            k.rng.uniform(0.35, 1.06),
        )
    for i in range(16):
        d = 2921 + 3.1 * i
        lava(k, art, d, shore(d) + 2, 3.54, 4.85, k.road.pos(d)[2] * 0.91)
    a, h = site(k, 2941, 17.4)
    bot = -a(0, 0)[2]
    art.tube(
        a(0, 0, bot),
        19.7,
        14.62,
        -bot + 0.54,
        lin(0x6A573F),
        lin(0x647136),
        14,
        lin(0x647C36),
    )
    # Sts Peter and Paul was built around the tall, square former crushing plant.
    stucco = lin(0xE19B78)
    buff = lin(0xEDCA95)
    louvre = lin(0x4B443A)
    art.box(a(0, 0, 0.42), (16, 8.7, 6.53), h, stucco)
    art.roof(a(0, 0, 6.91), 16.47, 9.33, 2.66, h, lin(0x874936))
    art.box(a(2, 2, 0.45), (5.11, 5.2, 27.83), h, buff)
    for z in (13, 22, 27.78):
        art.box(a(2, 2, z), (5.34, 5.46, 0.29), h, LIME)
    for v in (0.39, 2, 3.61):
        for level in (14, 23.2):
            art.box(a(-0.59, v, level), (0.11, 0.74, 2.55), h, louvre)
        art.box(a(1.08 + v, -0.63, 23.2), (0.71, 0.12, 2.55), h, louvre)
    # Masonry bands and small upper cornices distinguish the former mill
    # from the modern arcade around its base.
    for z in (10.3, 18.7, 26.88):
        art.box(a(2, 2, z), (5.25, 5.321, 0.138), h, lin(0xAD8556))
    for u in range(-7, 9, 3):
        art.box(a(u, -4.37, 1.14), (1.49, 0.121, 3.779), h, louvre)
        for z in (1.11, 4.82, 3.09):
            art.box(a(u, -4.455, z), (1.755, 0.136, 0.159), h, LIME)
        for x in (-0.71, 0, 0.71):
            art.box(a(u + x, -4.471, 1.14), (0.105, 0.135, 3.75), h, LIME)
    art.box(a(2, 2, 28.19), (0.56, 0.57, 4.11), h, WHITE)
    art.box(a(2, 2, 30.88), (0.59, 3.19, 0.55), h, WHITE)
    for v in (-3.12, 0, 3.12):
        art.box(a(-8.03, v, 0.52), (0.16, 1.87, 3.18), h, lin(0x553D2A))
        for i in range(8):

            def point(j, v=v):
                return a(
                    -8.14,
                    v + math.cos(j * math.pi / 8),
                    3.7 + math.sin(j * math.pi / 8),
                )

            art.face((a(-8.14, v, 3.7), point(i), point(i + 1)), (louvre,) * 3)
            beam(art, point(i), point(i + 1), 0.16, 0.22, WHITE)
    for j in range(14):
        d = 2925 + j * 1.52
        lava(k, art, d, 26.2, 3, 4, k.road.pos(d)[2] + 0.78)
        plant(d, 26.24, 2, 4, 0.983 + j % 3 * 0.239, 1.06)
        plant(d, 10.7, 2, 3.81, 1.64, 0.77)
    for d, off, rise in (
        (2932, 22.4, 14),
        (2937, 24.41, 12),
        (2945, 11.317, 10),
        (2948, 25.613, 17),
    ):
        plant(d, off, 0, 10, rise, 0.582)
    for j in range(22):
        plant(2949 + j * 2, 7 + 3.2 * (j % 3), j % 2, 9.8, 11 + j % 8)
    for d in range(2834, 2881, 3):
        a, h = site(k, d, 4.62)
        art.box(a(0, 0, -0.29), (0.16, 0.18, 1.13), h, STEEL)
        art.box(a(1.5, 0, 0.64), (3.04, 0.13, 0.25), h, LIME)


def watch(k, art, d, off, number):
    a, h = site(k, d, off)
    red = lin(0xCB2F23)
    glass = lin(0x184452)
    for u in (-1, 1):
        beam(art, a(1.5, u, -1.3), a(-1, u, 2.7), 0.11, 0.12, STEEL)
        for v in (-1, 1):
            art.box(a(u, v, -1.95), (0.17, 0.18, 4.57), h, LIME)
    art.box(a(0, 0, 2.51), (3.58, 3.17, 0.16), h, LIME)
    art.box(a(0, 0, 2.65), (2.47, 2.25, 1.09), h, WHITE)
    art.box(a(0, 0, 3.74), (2.45, 2.21, 0.97), h, glass)
    art.box(a(0, 0, 4.72), (3.27, 2.94, 0.17), h, LIME)
    art.box(a(0, 0, 4.84), (3.32, 3, 0.13), h, red)
    for v in (-1.09, 0, 1.09):
        art.box(a(-1.21, v, 3.74), (0.13, 0.1, 1.2), h, WHITE)
    painted(art, lambda x, z: a(-1.246, -x, 2.92 + z), number, 0.64, 0xC83124)
    painted(art, lambda x, z: a(x, -1.16, 2.92 + z), number, 0.64, 0xC83124)
    for i in range(7):
        art.box(a(1.36 + i * 0.3, 0, 2.33 - i * 0.44), (0.42, 0.9, 0.12), h, STEEL)
    for v in (-0.52, 0.52):
        beam(art, a(1.25, v, 2.59), a(3.38, v, -0.66), 0.11, 0.15, LIME)
    art.box(a(-1.67, -1.32, 2.66), (0.05, 0.05, 3.34), h, OAK)
    art.face(
        (
            a(-1.67, -1.32, 5.33),
            a(-1.67, -1.32, 6),
            a(-1, -1.95, 5.89),
            a(-1, -1.95, 5.22),
        ),
        (red,) * 4,
    )


def shore_landmarks(k, art, plant, shore):
    anahulu(k, art, plant)
    paumalu(k, art)
    waimea(k, art, plant, shore)
    watch(k, art, 4529, 9.8, "26")
    watch(k, art, 6621, 10.4, "25")
    for d in (4460, 4475, 4540, 4545, 4552, 6562, 6611, 6628, 6637):
        plant(d, 9.3, d % 2, 8, 13)
        plant(d + 1.2, 6.75, 2, 2.5, 1.4)
    # Sun-bleached timber rails in the sand at the entrance to the beach.
    for d0, off in ((4519, 7.34), (4533, 7.5)):
        for row in range(8):
            d = d0 + row * 0.561
            p, h = site(k, d, off)
            art.box(p(0, 0, -0.65), (0.092, 0.078, 1.268), h, OAK)
            if row:
                beam(art, p(-0.561, 0, 0.56), p(0, 0, 0.56), 0.065, 0.084, OAK)
            if row % 3 == 0:
                plant(d, off + 1.13, 2, 2, 1.134)
    for d in (4481, 4485, 4497, 4508, 4511, 4543):
        plant(d, 6.621, 2, 2.73, 1.113)
    # Beach paths follow the shoulders through the groves. No rails across the sand.
    for base in (1842, 3344, 3920, 4200, 4710, 4970, 6100, 6352, 7030, 7460, 7940):
        for i in range(14):
            d = base + 8 * i
            a, h = site(k, d, 6.4)
            art.box(a(0, 0, -0.135), (8.12, 1.31, 0.17), h, lin(0x9C8966))
            if i % 4:
                plant(d, 8.4, 2, 3.16, 1.3)
