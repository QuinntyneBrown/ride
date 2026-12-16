"""Close landmarks of the Pehoé road in metres along, left and up.

Only the water and the far side of the lake have an absolute datum. In particular
the bridge lands on the sloping shore, and the mirador follows the gravel grade.
"""

from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin

LAKE = 84
CREAM = 0xFFF3D3
BARK = 0x4E3828


class Plot:
    def __init__(self, k, art, d, left=0, base=None, turn=0):
        self.art = art
        self.origin, self.heading = site(k, d, left)
        self.z = 0 if base is None else base - k.road.pos(d)[2]
        self.yaw = self.heading + turn
        self.cs = cos(turn)
        self.sn = sin(turn)

    def p(self, x, y, z=0):
        return self.origin(
            self.cs * x - self.sn * y, self.sn * x + self.cs * y, self.z + z
        )

    def block(self, x, y, z, width, depth, height, c):
        self.art.box(self.p(x, y, z), (width, depth, height), self.yaw, lin(c))

    def bar(self, a, b, w, c, h=None):
        beam(self.art, self.p(*a), self.p(*b), w, h or w, lin(c))

    def face(self, c, *points):
        self.art.face(tuple(self.p(*p) for p in points), [lin(c)] * len(points))

    def knoll(self, x, y, z, w, d, h, c, top, seed, n=7):
        # A broken rim, a displaced crown and darker low faces give the low
        # tussocks and moraine blocks some depth even at grazing angles.
        def point(i, r, t):
            phi = tau * i / n
            r *= 1 + 0.18 * sin(i * 2.44 + seed)
            return self.p(
                x + w * (r * cos(phi) + 0.15 * t), y + d * r * sin(phi), z + h * t
            )

        bottom = [point(j, 1, 0) for j in range(n)]
        lip = [point(j, 0.72, 0.71 + 0.19 * sin(j * 4.5 + seed)) for j in range(n)]
        tip = point(0, 0, 1)
        for i in range(n):
            j = (i + 1) % n
            shade = lin(top + int(9 * cos(i * 2.7 + seed)) * 0x10101)
            self.art.face(
                (bottom[i], bottom[j], lip[j], lip[i]), (lin(c), lin(c), shade, shade)
            )
            self.art.face((lip[i], lip[j], tip), (shade, shade, lin(top)))


# Five-column signwriter's capitals. Bits in a column run from the cap down.
LETTERS = {
    "A": (126, 9, 9, 9, 126),
    "C": (62, 65, 65, 65, 34),
    "D": (127, 65, 65, 34, 28),
    "E": (127, 73, 73, 73, 65),
    "I": (65, 65, 127, 65, 65),
    "L": (127, 64, 64, 64, 64),
    "M": (127, 2, 12, 2, 127),
    "N": (127, 4, 8, 16, 127),
    "O": (62, 65, 65, 65, 62),
    "P": (127, 9, 9, 9, 6),
    "Q": (62, 65, 81, 33, 94),
    "R": (127, 9, 25, 41, 70),
    "S": (38, 73, 73, 73, 50),
    "T": (1, 1, 127, 1, 1),
    "U": (63, 64, 64, 64, 63),
    "V": (31, 32, 64, 32, 31),
    "B": (127, 73, 73, 73, 54),
    " ": (0, 0, 0, 0, 0),
}


def lettering(p, text, x, y, z, size, turn=False):
    def corner(u, v):
        a = u * size
        b = v * size * 1.25
        return (x - b, y, z - a) if turn else (x + a, y, z - b)

    for i, letter in enumerate(text):
        for j, bits in enumerate(LETTERS[letter]):
            col = 6 * i + j
            row = 0
            while row < 7:
                if bits & (1 << row):
                    start = row
                    while bits & (1 << row):
                        row += 1
                    p.face(
                        CREAM,
                        corner(col, start),
                        corner(col + 1.07, start),
                        corner(col + 1.07, row + 0.07),
                        corner(col, row + 0.07),
                    )
                else:
                    row += 1


def gateway(k, art):
    # Looking against travel at the slatted Sarmiento totem. The small welcome
    # panel reads vertically, the park name in four horizontal lines.
    p = Plot(k, art, 89, -5.95, turn=-pi / 2 - 0.39)
    for i in range(9):
        x = (i - 4) * 0.232
        p.block(
            x,
            0,
            -0.62,
            0.208,
            0.17,
            5.97,
            (0xBD8356, 0xA86C3C, 0xDC995A, 0xCD915A)[i % 4],
        )
        p.block(x - 0.085, -0.088, 0.2, 0.012, 0.01, 5.1, 0xEBB775)
    for z in (0.36, 3.19, 5):
        p.block(0, 0.14, z, 2.01, 0.16, 0.12, BARK)
    p.block(0, -0.146, 3.08, 2.05, 0.118, 1.93, 0x422B23)
    p.block(0, -0.15, 2.55, 2.05, 0.126, 0.43, 0x50362B)
    p.block(-0.61, -0.15, 0.24, 0.64, 0.134, 2.27, 0x087B82)
    for i, line in enumerate(("PARQUE", "NACIONAL", "TORRES", "DEL PAINE")):
        lettering(p, line, -0.93, -0.212, 4.885 - i * 0.45, 0.034)
    lettering(p, "SARMIENTO", -0.90, -0.22, 2.91, 0.03)
    lettering(p, "BIENVENIDOS", -0.44, -0.225, 2.395, 0.030, True)
    for x in (-0.94, 0.94):
        for z in (3.16, 4.96):
            p.block(x, -0.225, z, 0.05, 0.04, 0.05, 0x938573)


def wind_tree(p, x, y, z, h, leaves, seed):
    wood = 0x544231
    for i in range(3):
        p.bar(
            (x + 0.062 * h * i * i, y, z + 0.27 * h * i),
            (x + 0.062 * h * (i + 1) ** 2, y, z + 0.27 * h * (i + 1)),
            h * (0.069 - 0.015 * i),
            wood,
        )
    for k in range(4):
        a = k * 1.57 + seed
        p.bar(
            (x + 0.08 * h, y, z + 0.29 * h),
            (x + 0.109 * h * cos(a), y + 0.123 * h * sin(a), z - 0.11 * h),
            h * 0.035,
            wood,
        )
    for j in range(6):
        a = j * 0.91 + seed
        u = x + (0.26 + 0.51 * cos(a)) * h
        v = y + 0.26 * h * sin(a)
        w = z + h * (0.62 + 0.17 * cos(2 * a))
        p.bar((x + 0.06 * h, y, z + h * 0.32), (u, v, w), h * 0.027, wood)
        p.bar((u, v, w), (u + 0.29 * h, v + 0.07 * h, w + 0.14 * h), h * 0.016, wood)
        # Fine dead twigs project beyond the broken canopy on the lee side.
        for i in range(4):
            f = (i - 1.5) * 0.049
            joint = (u + h * (0.19 + 0.066 * cos(i)), v + h * f, w + h * (f + 0.076))
            p.bar((u, v, w), joint, 0.011 * h, wood)
            p.bar(
                joint,
                (u + h * 0.31, v + 1.4 * h * f, w + h * (f + 0.142)),
                0.007 * h,
                wood,
            )
        if leaves:
            for l in range(5):
                q = a + l * 2.41
                pale = leaves + int(13 * cos(q)) * 0x10101
                size = 0.14 + 0.091 * abs(sin(seed + j + l))
                p.knoll(
                    u + h * 0.27 * cos(q),
                    v + h * 0.16 * sin(q),
                    w + h * (0.092 * cos(3 * q) - 0.068),
                    size * h,
                    0.139 * h,
                    0.166 * h,
                    0x25362A,
                    pale,
                    j + l + seed,
                    5,
                )


def steppe(k, art):
    rng = k.rng
    # Random coarse masses are placed *below* the root line, so that an exposed
    # shoulder never shows the bottom of a bush against the sky.
    for i, d in enumerate(range(-55, 13167, 37)):
        v = rng.choice((-1, 1)) * rng.uniform(6.8, 24)
        if (
            abs(d - 4580) < 31
            or abs(d - 7220) < 27
            or abs(d - 12540) < 40
            or abs(d - 89) < 21
        ):
            continue
        p = Plot(k, art, d, v)
        x, y, z = p.p(0, 0)
        p.knoll(
            0,
            0,
            k.height_at(x, y) - z - 0.33,
            1.75,
            0.95,
            1.18,
            0x504638,
            0x8A8E3F,
            i,
            6,
        )

    for d, left in (
        (68, -9),
        (90, -8),
        (95, -6),
        (97, 6),
        (117, 12),
        (2191, 8),
        (2249, -6),
        (2266, 11),
        (4566, -7),
        (4572, -8),
        (4581, -11),
        (4585, -6),
        (7227, 6),
        (7229, -8),
        (9808, 7),
        (9836, 6),
        (12548, 7),
        (12557, -8),
    ):
        p = Plot(k, art, d, left)
        for j in range(13):
            x, y = rng.uniform(-3, 3), rng.uniform(-0.75, 0.75)
            u, v, z = p.p(x, y)
            base = k.height_at(u, v) - z
            r = rng.uniform(0.27, 0.59)
            p.knoll(
                x,
                y,
                base - 0.16,
                r,
                r * 0.74,
                0.17 + r * 0.86,
                0x545029,
                0xA6A342,
                j,
                5,
            )
            for _ in range(6):
                a = rng.random() * tau
                w = base + r * 0.71
                b = x + 0.42 * r * cos(a)
                c = y + 0.36 * r * sin(a)
                p.face(
                    rng.choice((0xFFC733, 0xF69A19, 0xFFF26B)),
                    (b - 0.06, c, w),
                    (b, c - 0.025, w + 0.085),
                    (b + 0.085, c, w + 0.028),
                )
    for i, d in enumerate(range(191, 13120, 417)):
        v = (-1 if i % 4 else 1) * k.rng.uniform(12, 23)
        p = Plot(k, art, d, v)
        x, y, z = p.p(0, 0)
        wind_tree(
            p,
            0,
            0,
            k.height_at(x, y) - z - 0.23,
            3.8 + 0.9 * sin(i),
            0 if i % 4 == 0 else 0x798330,
            i,
        )

    for i, (d, v, h, leaves) in enumerate(
        (
            (111, -14, 4.9, 0x808539),
            (139, 16, 4.2, 0),
            (4559, -19, 5.1, 0),
            (4586, -31, 8.44, 0x787C38),
            (4596, -34, 5.4, 0x68713E),
            (4542, -42, 6.3, 0x938D41),
            (4507, -61, 8.33, 0x847F3B),
            (7211, 9, 3.48, 0),
            (9787, 12, 4.53, 0),
            (12621, 9, 4.7, 0xB75E31),
        )
    ):
        p = Plot(k, art, d, v)
        x, y, z = p.p(0, 0)
        wind_tree(p, 0, 0, k.height_at(x, y) - z - 0.29, h, leaves, i + 0.6)

    # In the near verge, combs of individual blades follow the same wind as
    # the moving coirón. Keep the ground clear beneath the grazing animals.
    for d in (86, 2237, 4570, 7224, 9820, 12540):
        p = Plot(k, art, d)
        for j in range(161):
            u = rng.uniform(-15, 27)
            v = rng.choice((-1, 1)) * rng.uniform(4.91, 10.38)
            if d == 4570 and -6 < u < 12 and -8.4 < v < -4.71:
                continue
            if d in (9820, 7224, 12540) and v > 0 and abs(u) < 7:
                continue
            x, y, z = p.p(u, v)
            root = k.height_at(x, y) - z
            size = rng.uniform(0.19, 0.58)
            for i in range(10):
                a = i * 2.41
                dx = 0.19 * cos(a)
                dy = 0.19 * sin(a)
                tip = (
                    u + 1.41 * dx + 0.61 * size,
                    v + 1.51 * dy,
                    root + size * (0.78 + 0.26 * cos(i + j)),
                )
                art.face(
                    (
                        p.p(u + dx, v + dy, root - 0.12),
                        p.p(u + dx + 0.093, v + dy + 0.041, root - 0.11),
                        p.p(*tip),
                    ),
                    (lin(0x664126), lin(0x99682B), lin(0xF1BE51)),
                )
    # Gravel scatters at the shoulders. The two pale wheel tracks remain clear.
    for d in (80, 2240, 4570, 7220, 9820, 12540):
        for i in range(170):
            s = d + rng.uniform(-9, 21)
            lane = rng.choice((-1, 1)) * rng.uniform(2.58, 4.16)
            w = rng.uniform(0.022, 0.118)
            pts = [
                k.road.pos(s + u * w, lane + v * w, 0.052)
                for u, v in ((-1, -0.39), (0.71, -0.46), (1, 0.28), (-0.4, 0.7))
            ]
            c = rng.choice((0x8D734D, 0x856344, 0xD4B583, 0xDCC8AA))
            art.face(pts, (lin(c),) * 4)


# Poses in paine-wildlife.ts use this same plot for the downhill jet and the
# boat. The waterfall face bends back at the edges of the cleft.
SALTO = (7244, 59)
ISLAND = (12586, 87)


def mirador(k, art):
    def point(d, v, h):
        return k.road.pos(d, v, h)

    wood = lin(0x6A3F27)
    cap = lin(0xB76535)
    # The sightline at the lookout passes over the gap between the two wings.
    for start, lane, step in ((7203, 5.3, 1), (7230, 5.5, 1), (7230, 6.8, 0)):
        n = 6 if step else 2
        for i in range(n + 1):
            d = start + i * 2 * step
            v = lane if step else lane + i * 1.34
            art.tube(point(d, v, -1.3), 0.131, 0.124, 2.23, wood, wood, 8, cap)
            if i:
                for z, r, c in (
                    (0.37, 0.082, wood),
                    (0.75, 0.11, wood),
                    (0.94, 0.182, cap),
                ):
                    beam(
                        art,
                        point(d - 2 * step, v if step else v - 1.34, z),
                        point(d, v, z),
                        r,
                        r * 0.61,
                        c,
                    )
    # The return railing stands on a timber platform over the steep slope.
    p = Plot(k, art, 7230, 7)
    for j in range(18):
        p.block(
            (j - 8.5) * 0.215,
            0,
            -0.162,
            0.204,
            4.7,
            0.17,
            0x9F764C if j % 2 else 0xBC8852,
        )
    for i in (-1, 1):
        p.block(1.7 * i, 2, -3.2, 0.17, 0.2, 3.1, BARK)
    for u in (-0.5, 0.5):
        p.block(u, 0.28, -0.23, 0.085, 0.085, 0.99, BARK)
    p.bar((-0.82, 0.3, 0.78), (0.82, 0.3, 0.78), 0.67, 0xA55D39, 0.093)
    p.block(0, 0.25, 0.83, 1.41, 0.41, 0.025, 0x286361)


def salto(k, art):
    p = Plot(k, art, *SALTO, base=LAKE)
    falls = pictured(k, "SaltoCurtain")

    def jet(u, v):
        f = 2 * u - 1
        depth = -4 * (1 - v) ** 2 + 2.6 * f * f + 0.58 * cos(27 * u)
        z = 0.04 + 13 * v + v * (0.33 * sin(14 * u) + 0.28 * cos(22 * u))
        return p.p(18 * f, depth, z)

    for i in range(30):
        u = i / 30
        for j in range(6):
            v = j / 6
            uv = ((u, v), (u + 1 / 30, v), (u + 1 / 30, v + 1 / 6), (u, v + 1 / 6))
            picture(falls, tuple(jet(a, b) for a, b in uv), uv)
        # Tie the upper river surface to the lip of each segment. Narrow bands
        # of pale water slide diagonally toward the falls between exposed rocks.
        a = jet(u, 1)
        b = jet(u + 1 / 30, 1)
        d = p.p(36 * u - 18, 78, 13.32)
        c = p.p(36 * u - 16.8, 78, 13.32)
        art.face(
            (a, b, c, d), (lin(0x75CBBA), lin(0x82D7C4), lin(0x398991), lin(0x398991))
        )
        art.face(
            (c, d, p.p(36 * u - 18, 78, -0.5), p.p(36 * u - 16.8, 78, -0.5)),
            (lin(0x47575D),) * 4,
        )
        if i % 3:
            p.face(
                0xBADCD3,
                (36 * u - 18, 6, 13.64),
                (36 * u - 17.57, 8, 13.64),
                (36 * u - 19, 29, 13.47),
            )

    # Hard broken promontories frame the softer river, with the two banks of
    # different heights. Avoid a visible vertical slab under the river.
    rng = k.rng
    for side in (-1, 1):
        for j in range(10):
            for row in range(3):
                u = side * (22.2 + 7.6 * j + 3.7 * row)
                v = 13 + 24 * row + 5 * cos(3 * j)
                h = 14.2 + 2.95 * row + 2.27 * sin(j + row)
                p.knoll(
                    u,
                    v,
                    -2,
                    11.5,
                    21,
                    h,
                    0x232630,
                    (0x3A4140, 0x545940, 0x434841)[j % 3],
                    j * side,
                    9,
                )
        for i in range(32):
            x = side * rng.uniform(14.5, 51)
            y = rng.uniform(-13, 4)
            r = rng.uniform(1.3, 5)
            z = max(1.1, 14 + y * 0.92 + rng.uniform(-2, 3))
            p.knoll(
                x,
                y,
                -1,
                r,
                r * 0.88,
                z,
                0x282933,
                rng.choice((0x534F42, 0x545546, 0x645849, 0x8A8149)),
                i,
            )
        for i in range(13):
            p.knoll(
                side * rng.uniform(6, 17),
                rng.uniform(7, 45),
                12.6,
                rng.uniform(0.74, 2.6),
                1.66,
                2.18,
                0x262C32,
                0x4F4840,
                i,
            )

    for j in range(7):
        for i in range(38):
            # Back-eddies stretch on the downstream side, then dissolve into the lake.
            def foam(n, r, band=j):
                a = pi * n / 38
                return (
                    r * cos(a) * 1.29 - 2,
                    -2 - 0.81 * r * sin(a),
                    0.108 + 0.007 * band,
                )

            r = 5 + 2.01 * j + 0.67 * sin(i * 2.36)
            c = (0xC7E8E0, 0xE8F0E1, 0xB8E4DD, 0x9FDEDA, 0xCAE4E4, 0x77CCBC, 0x9CDAD6)[
                j
            ]
            if j < 2 or rng.random() > 0.22 * j - 0.4:
                p.face(
                    c,
                    foam(i, r),
                    foam(i + 1, r - 0.1),
                    foam(i + 1, r + 0.44),
                    foam(i, r + rng.uniform(0.22, 1.61)),
                )
    for i in range(39):
        p.knoll(
            rng.uniform(-15, 15),
            rng.uniform(-8, -4),
            -0.42,
            1.8,
            2,
            1.36,
            0x78BCBD,
            0xE1F1E5,
            i,
            6,
        )

    for side in (-1, 1):
        for j in range(68):
            x = side * rng.uniform(16.8, 41)
            v = rng.uniform(-8, 59)
            z = 13.1 + v * 0.067 + rng.uniform(-1.31, 1.45)
            r = rng.uniform(0.71, 2.35)
            p.knoll(
                x,
                v,
                z - 5,
                r * 1.54,
                r,
                rng.uniform(5, 6.1),
                0x292A2E,
                rng.choice((0x3A4342, 0x35393C, 0x505435, 0x7C7A3E)),
                j,
                6,
            )
        # Stratified ledges break up the near bank.
        for j in range(19):
            x = side * (18 + j * 1.67)
            y = -4 - rng.uniform(3, 9)
            h = rng.uniform(7.2, 13.1)
            for i in range(4):
                z = h * i * 0.22
                col = rng.choice((0x424445, 0x343532, 0x5C5748, 0x393737))
                top = rng.choice((0x76713F, 0x5F613C, 0x454A32)) if i == 3 else 0x636052
                p.knoll(
                    x, y + i * 1.39, z - 0.19, 5.05, 2.46, h * 0.267, col, top, j + i
                )
    mirador(k, art)


RED = 0xBF3B23
CHERRY = 0x8C291F
SLATE = 0x282B31
GLASS = 0x4D8795


def bays(p, x, y, z, width, height, count):
    p.block(x, y, z, width, 0.17, height, 0x321D1C)
    n = width / count
    for i in range(count):
        u = x - width * 0.5 + (i + 0.5) * n
        p.block(
            u,
            y - 0.121,
            z + 0.12,
            n - 0.105,
            0.1,
            height - 0.24,
            0x25414B if i % 4 else GLASS,
        )
        p.block(
            u,
            y - 0.2,
            z + 0.41,
            n - 0.116,
            0.045,
            height * 0.37,
            0xB07447 if i % 3 else 0x74452F,
        )
        p.block(u, y - 0.204, z + 0.83 * height, n - 0.168, 0.045, 0.105, 0x8FA88C)
        if i % 2:
            p.bar(
                (u, y - 0.272, z + height * 0.73),
                (u, y - 0.272, z + height * 0.92),
                0.028,
                SLATE,
            )
            p.block(u, y - 0.26, z + height * 0.61, 0.24, 0.107, 0.16, 0xFFD37B)
            p.block(u, y - 0.26, z + height * 0.58, 0.33, 0.107, 0.105, 0xFDEBC0)
    p.block(x, y - 0.08, z, width + 0.11, 0.25, 0.104, CREAM)
    p.block(x, y - 0.11, z + height, width + 0.11, 0.19, 0.105, CREAM)


def lodge_roof(p, x, y, width, depth, z, h, paint):
    # Gable runs towards the shore, projecting over the deck at the front.
    p.art.roof(p.p(x, y, z), depth, width, h, p.yaw + pi / 2, lin(SLATE))
    front = y - depth / 2 - 0.432
    p.face(
        paint, (x - width / 2, front, z), (x + width / 2, front, z), (x, front, z + h)
    )
    for side in (-1, 1):
        p.bar(
            (x, front - 0.18, z + h + 0.1),
            (x + side * (width / 2 + 0.58), front - 0.18, z - 0.15),
            0.225,
            CREAM,
        )
        p.bar(
            (x + side * (width / 2 + 0.35), front, z),
            (x + side * (width / 2 + 0.35), front + depth + 0.72, z),
            0.17,
            0x4D5156,
        )
    p.block(x, front - 0.11, z - 0.12, width + 0.47, 0.24, 0.16, CREAM)


def hosteria(p):
    ground = 4.45
    p.block(0, 0, ground - 1.21, 28, 13.4, 1.24, 0x534536)
    p.block(0, 0, ground, 27, 12, 4.17, CHERRY)
    # Recessed two-storey centre, squared chimney, two low dining-room gables.
    p.block(-2.4, 0.4, ground + 4.16, 11.93, 10.6, 3.63, RED)
    lodge_roof(p, -2.4, 0.4, 11.93, 10.6, ground + 7.79, 2.4, RED)
    bays(p, -4.81, -5.03, ground + 5.05, 3.2, 2.07, 2)
    bays(p, 0.035, -5.03, ground + 5.05, 3.2, 2.07, 2)
    p.block(2.6, 1.3, ground + 7.36, 0.75, 0.75, 2.84, 0xADA499)
    p.block(2.6, 1.3, ground + 10.2, 1.2, 1.2, 0.21, 0x574E48)
    p.block(0, -8, ground - 0.23, 28, 5.6, 0.24, 0xB68D63)
    for i in range(9):
        p.block(-13.35 + i * 3.34, -10.32, ground - 3.64, 0.25, 0.25, 3.49, 0x534031)
    for x in (-6.75, 6.75):
        p.block(x, -4.86, ground, 13.49, 7.7, 4.13, RED)
        lodge_roof(p, x, -4.86, 13.49, 7.7, ground + 4.13, 2.39, RED)
        for i in range(27):
            u = x - 6.5 + i * 0.5
            p.block(u, -8.74, ground, 0.087, 0.064, 4.09, CHERRY)
        # The upper glazing follows the slope below the white fascia.
        bays(p, x, -8.88, ground + 0.93, 11.43, 2.76, 9)
        for j in range(-4, 5):
            h = 1.82 - abs(j) * 0.344
            p.block(
                x + 1.14 * j,
                -9.255,
                ground + 4.25,
                1.017,
                0.11,
                h,
                GLASS if j % 3 else 0x35596B,
            )
    p.block(14.6, 1.67, ground, 6, 15.16, 3.25, RED)
    lodge_roof(p, 14.6, 1.67, 6, 15.16, ground + 3.25, 2.62, CHERRY)
    p.block(14.84, -6, ground, 1.44, 0.21, 2.46, 0x302F28)
    for side in (-1, 1):
        for j in range(6):
            p.block(
                side * 13.54, -6 + j * 1.47, ground + 1.14, 0.096, 1.25, 1.98, GLASS
            )
    # Long white guest wings behind the restaurant.
    for x, y in ((-13, 13), (11, 19), (-26, 1)):
        p.block(x, y, ground - 1.32, 13, 6, 4.75, CREAM)
        p.art.roof(p.p(x, y, ground + 3.43), 13, 6, 2, p.yaw, lin(0x43413D))
        for i in range(5):
            p.block(
                x - 5 + i * 2.47, y - 3.1, ground + 0.51, 1.37, 0.18, 1.86, 0x553827
            )
            p.block(
                x - 5 + i * 2.47, y - 3.23, ground + 0.65, 1.14, 0.1, 1.53, 0x327188
            )


def crossing(k, art, p):
    edge = p.p(-10, -16, 3.05)
    x, y, _ = k.road.pos(12506, 21)
    sx = x - edge[0]
    sy = y - edge[1]
    span = (sx * sx + sy * sy) ** 0.5
    ux = sx / span
    uy = sy / span

    def point(d, v, z):
        return (edge[0] + ux * d - uy * v, edge[1] + uy * d + ux * v, edge[2] + z)

    def rod(a, b, w, c, depth=None):
        beam(art, point(*a), point(*b), w, depth or w, lin(c))

    # White-painted deck with two oxide rails, X panels and the much deeper
    # load-bearing truss reflected beneath it. Arrows point to the mainland.
    rod((0, 0, 0), (span, 0, 0), 2.31, CREAM, 0.265)
    for side in (-1, 1):
        v = side * 1.07
        for z, c in ((1.2, CREAM), (0.11, RED), (-0.23, 0x583526), (-1.34, 0x453B36)):
            rod((0, v, z), (span, v, z), 0.161, c)
        for i in range(36):
            d = span * i / 36
            end = span * (i + 1) / 36
            rod((d, v, -0.2), (d, v, 1.2), 0.151, RED)
            rod((d, v, 0.18), (end, v, 1.13), 0.111, RED)
            rod((end, v, 0.18), (d, v, 1.13), 0.107, RED)
            rod((d, v, -0.24), (end, v, -1.32), 0.125, 0x5E4438)
            if not i % 4:
                rod((d, v, -3.61), (d, v, -0.2), 0.38, 0x473A35)
                rod((d, -1.46, -0.45), (d, 1.46, -0.45), 0.39, 0x5F584D)
    p.knoll(-10, -16, -0.41, 6.5, 5.5, 3.7, 0x36413E, 0x968754, 5)
    for i in range(8):
        p.block(-10, -15.4 + i * 0.37, 2.87 + i * 0.19, 2.9, 0.39, 0.35, 0x996E45)
    landing = Plot(k, art, 12506, 21, LAKE)
    landing.knoll(0, 0, -0.75, 7, 9, 4.08, 0x463C34, 0x8A7647, 4)


def pehoe(k, art):
    p = Plot(k, art, *ISLAND, base=LAKE, turn=-0.23)
    rng = k.rng
    p.knoll(0, 4, -1.36, 38, 25, 6.23, 0x4A4236, 0x8B8A4B, 1, 19)
    for i in range(92):
        a = tau * i / 92
        u, v = 30 * cos(a), 18 * sin(a) + 3.5
        p.knoll(
            u,
            v,
            -0.68,
            rng.uniform(2.5, 6.75),
            4.2,
            rng.uniform(2.21, 5.1),
            0x3D4843,
            0x7F7B62,
            i,
        )
        if i % 4 and (u > 12 or u < -14 or v > 9):
            p.knoll(
                u, v, 1.12, 4.3, 2.83, rng.uniform(2.5, 6.32), 0x33392D, 0x667934, i
            )
    for i, (x, y, leaves) in enumerate(
        (
            (-31, 7, 0x918744),
            (-19, 2, 0xB44623),
            (23, -6, 0x667639),
            (27, -2, 0x657D36),
            (13, 11, 0x6C813E),
            (-17, -9, 0x506938),
            (-24, 14, 0x74783E),
        )
    ):
        wind_tree(p, x, y, 2.21, 8.3 + sin(i) * 2.42, leaves, 3 * i)
    hosteria(p)
    crossing(k, art, p)


def landmarks(k):
    # Leave the coloured detail on a single double-sided material. The tiny
    # lettering and truss braces would otherwise disappear against the shadows.
    name = "PaineDetails"
    k.B[name] = type(k.B["terrain"])(name, "terrain")
    art = Painted(k, name)
    gateway(k, art)
    steppe(k, art)
    salto(k, art)
    pehoe(k, art)
