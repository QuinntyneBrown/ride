"""Structures along the Pike Place market street and Elliott Bay waterfront.

Local x follows the road, y points left and z is height above the centreline.
Paint and crop in the existing course groups so the GLB still streams by distance.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin

PINE = 0x16473F
GREEN = 0x265E4B
ENAMEL = 0x183331
BRASS = 0xD3A254
IVORY = 0xF3D9A5
PALE = 0xF2E7D8
IRON = 0x292A39
STEEL = 0x536174
GLASS = 0x475465
GLOW = 0xFFF3C9
CRIMSON = 0xB0373A
PAVING = 0x8E7C78
# Small line alphabet for the two illuminated canopies and the hand-lettered prices.
# Each stroke is a polyline on a 4-by-6 grid. The height includes the descender.
STROKES = {
    "A": ["00 26 40", "11 31"],
    "B": ["00 06 36 45 44 33 03", "33 42 41 30 00"],
    "C": ["45 36 16 05 01 10 30 41"],
    "D": ["00 06 26 44 42 20 00"],
    "E": ["46 06 00 40", "03 33"],
    "F": ["00 06 46", "03 33"],
    "G": ["45 36 16 05 01 10 30 41 43 23"],
    "H": ["00 06", "03 43", "46 40"],
    "I": ["10 30", "20 26", "16 36"],
    "K": ["00 06", "46 03 40"],
    "L": ["06 00 40"],
    "M": ["00 06 23 46 40"],
    "N": ["00 06 40 46"],
    "O": ["10 01 05 16 36 45 41 30 10"],
    "P": ["00 06 36 45 44 33 03"],
    "R": ["00 06 36 45 44 33 03", "23 40"],
    "S": ["45 36 16 05 04 13 33 42 41 30 10 01"],
    "T": ["06 46", "26 20"],
    "U": ["06 01 10 30 41 46"],
    "W": ["06 10 23 30 46"],
    "Y": ["06 23 46", "23 20"],
    "2": ["05 16 36 45 44 00 40"],
    "4": ["32 02 36 30", "32 42"],
    "6": ["36 16 05 01 10 30 41 42 33 03"],
    "8": ["13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33"],
    "9": ["03 06 46 40 00", "03 43"],
    " ": [],
}


class Plot:
    """One tangent frame shared by all fittings on a building or pier."""

    def __init__(self, k, art, d, v=0, angle=0, level=None):
        self.at, h = site(k, d, v)
        self.yaw = h + angle
        self.cs = cos(angle)
        self.sn = sin(angle)
        self.z = 0 if level is None else level - k.road.pos(d)[2]
        self.art = art

    def p(self, x, y, z):
        return self.at(x * self.cs - y * self.sn, x * self.sn + y * self.cs, z + self.z)

    def box(self, x, y, z, a, b, h, c, yaw=0):
        self.art.box(self.p(x, y, z), (a, b, h), self.yaw + yaw, lin(c))

    def face(self, points, c, top=None):
        colours = [lin(c)] * len(points)
        if top is not None:
            colours[2:] = [lin(top)] * (len(points) - 2)
        self.art.face([self.p(*p) for p in points], colours)

    def post(self, x, y, z, r0, r1, h, c, top=None, n=8):
        hi = lin(c if top is None else top)
        self.art.tube(self.p(x, y, z), r0, r1, h, lin(c), hi, n, hi)

    def bar(self, a, b, w, c, h=None):
        beam(self.art, self.p(*a), self.p(*b), w, h or w, lin(c))

    def photo(self, m, points, u0=0, v0=0, u1=1, v1=1):
        picture(
            m, [self.p(*p) for p in points], ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        )

    def board(self, m, index, x, y, z, w, h):
        self.photo(
            m,
            (
                (x, y + w / 2, z),
                (x, y - w / 2, z),
                (x, y - w / 2, z + h),
                (x, y + w / 2, z + h),
            ),
            index * 0.25 + 0.002,
            0.003,
            index * 0.25 + 0.248,
            0.997,
        )

    def oval(self, x, y, z, rx, ry, rz, c, hi=None, n=6):
        # Two belts of triangles and a shaded equator keep even small goods legible.
        ring = [
            (x + rx * cos(j * tau / n), y + ry * sin(j * tau / n), z) for j in range(n)
        ]
        for j in range(n):
            a, b = ring[j - 1], ring[j]
            self.face(((x, y, z - rz), b, a), c, hi or c)
            self.face((a, b, (x, y, z + rz)), hi or c, hi or c)

    def label(self, message, x, y, z, w, h, c, across=False, weight=0.12):
        # Flat painted strokes on the board, facing back or across the street.
        unit = w / (len(message) * 6 - 2)

        def point(u, v):
            return (x, y + w / 2 - u, z + v) if across else (x - w / 2 + u, y, z + v)

        for j, char in enumerate(message):
            for stroke in STROKES[char]:
                pts = [
                    ((j * 6 + int(q[0])) * unit, int(q[1]) * h / 6)
                    for q in stroke.split()
                ]
                for (a, b), (e, f) in pairwise(pts):
                    u, v = e - a, f - b
                    scale = h * weight * 0.5 / (u * u + v * v) ** 0.5
                    dx, dy = -v * scale, u * scale
                    self.face(
                        (
                            point(a + dx, b + dy),
                            point(a - dx, b - dy),
                            point(e - dx, f - dy),
                            point(e + dx, f + dy),
                        ),
                        c,
                    )


def people(plot, layer, spots):
    for x, y, z, j, angle in spots:
        a, b = 0.48 * cos(angle), 0.48 * sin(angle)
        plot.photo(
            layer,
            (
                (x - a, y - b, z),
                (x + a, y + b, z),
                (x + a, y + b, z + 1.76),
                (x - a, y - b, z + 1.76),
            ),
            j / 6 + 0.001,
            0,
            (j + 1) / 6 - 0.001,
            1,
        )


def globe_lamp(p, x, y):
    p.post(x, y, 0.02, 0.20, 0.12, 0.69, IRON)
    p.post(x, y, 0.7, 0.09, 0.057, 2.66, ENAMEL)
    p.post(x, y, 3.25, 0.15, 0.19, 0.19, GREEN)
    for j in (-1, 0, 1):
        z = 3.45 if j else 3.91
        p.bar((x, y, 3.05), (x, y + j * 0.42, z), 0.064, IRON)
        p.post(x, y + j * 0.42, z - 0.11, 0.08, 0.16, 0.12, BRASS)
        p.oval(x, y + j * 0.42, z + 0.2, 0.245, 0.245, 0.265, 0xD99454, GLOW, 9)


def pendant(p, x, y, top, bottom):
    p.bar((x, y, top), (x, y, bottom + 0.31), 0.027, IRON)
    p.post(x, y, bottom + 0.08, 0.38, 0.10, 0.27, ENAMEL, GREEN)
    p.post(x, y, bottom, 0.34, 0.37, 0.085, GLOW)
    p.oval(x, y, bottom, 0.125, 0.125, 0.135, BRASS, GLOW)


def roadside(k, art, layers):
    # The atlas is a complete two-storey terrace. Sample one elevation per frontage
    # (apart from the sliver of sky at its left), never a quarter stretched over 22m.
    stalls = [(1795.5, 1), (3385.5, -1)]
    for d in range(-44, 10520, 22):
        for side in (-1, 1):
            if (d > 6920 and side > 0) or d > 9730 or 7580 < d < 7920:
                continue
            if side < 0 and 5200 <= d < 5300:
                continue
            if any(side == s and abs(d - a) < 20.5 for a, s in stalls):
                continue
            if (
                d > 250
                and (d + 33) % 264 < 23
                and not any(abs(d - a) < 75 for a, _ in stalls)
            ):
                # Across a narrow transverse street, see the next row of shops.
                q = Plot(k, art, d, side * 22.4)
                q.box(0, side * 3.4, -2.4, 24, 6.64, 11.4, 0x8D5D4A)
                q.photo(
                    layers["SeattleMarket"],
                    (
                        (-12 * side, 0, -0.6),
                        (12 * side, 0, -0.6),
                        (12 * side, 0, 9),
                        (-12 * side, 0, 9),
                    ),
                    0.081,
                    0.09,
                    0.989,
                    1,
                )
                continue
            p = Plot(k, art, d, side * 9.46)
            j = k.rng.randrange(4)
            high = 8.7 + 0.66 * j
            p.box(
                0,
                side * 4.95,
                -0.32,
                21.95,
                9.72,
                high + 0.28,
                (0x976859, 0xC7A783, 0xB4977B, 0x976859)[j],
            )
            p.photo(
                layers["SeattleMarket"],
                (
                    (-11 * side, 0, -0.23),
                    (11 * side, 0, -0.23),
                    (11 * side, 0, high),
                    (-11 * side, 0, high),
                ),
                0.081,
                0.09,
                0.989,
                0.998,
            )
            tone = (0xEEE3D0, 0xD8B9A2, 0xC8DCDE, 0xFFE9CC)[j]
            layers["SeattleMarket"].colours[-4:] = [lin(tone)] * 4
            p.box(0, side * 4.87, high - 0.23, 22.05, 10.03, 0.42, PINE)
            # A cornice and brick return cover the end walls at intersections.
            p.photo(
                layers["MarketMasonry"],
                (
                    (-11.012, 0, -0.29),
                    (-11.012, 9.69 * side, -0.29),
                    (-11.012, 9.69 * side, high),
                    (-11.012, 0, high),
                ),
                0,
                0,
                2.2,
                4.1,
            )
            for x in (-9.5, -3.34, 3.34, 9.5):
                p.box(x, -side * 2.47, -0.295, 0.17, 0.19, 3.61, PINE)
            # The side of each canopy is in relief. Scarlet edges alternate with
            # quieter striped stretches away from the market square.
            for n in range(15):
                x = side * (11 - n * 22 / 15)
                c = (
                    (PINE if j % 2 else CRIMSON)
                    if n % 2
                    else (0xD2BBA0 if j else GREEN)
                )
                p.face(
                    (
                        (x, 0, 4.22),
                        (x - side * 22 / 15, 0, 4.22),
                        (x - side * 22 / 15, -side * 2.85, 3.32),
                        (x, -side * 2.85, 3.32),
                    ),
                    c,
                )
                p.face(
                    (
                        (x, -side * 2.85, 3.32),
                        (x - side * 22 / 15, -side * 2.85, 3.32),
                        (x - side * 22 / 15, -side * 2.85, 3.09),
                        (x, -side * 2.85, 3.09),
                    ),
                    c,
                )
            p.box(0, -side * 2.65, 3.07, 22, 0.43, 0.152, PINE)
            if j == 1:
                p.box(0, -side * 1.67, 7.67, 9.7, 2.15, 0.28, PINE)
                for q in range(7):
                    x = -4.62 + q * 1.54
                    p.face(
                        (
                            (x, -side * 2.62, 7.86),
                            (x + 0.1, -side * 2.62, 7.86),
                            (x + 0.1, -side * 2.62, 8.5),
                            (x, -side * 2.62, 8.5),
                        ),
                        IRON,
                    )
                p.box(0, -side * 2.62, 8.48, 9.72, 0.08, 0.075, IRON)
            if d in (66, 88, 110, 132, 1760, 3366, 5236) or k.rng.random() < 0.63:
                people(
                    p,
                    layers["MarketShoppers"],
                    [
                        (
                            -7.8 + j * 6.41,
                            -side * k.rng.uniform(0.58, 2.23),
                            0.06,
                            k.rng.randrange(6),
                            0.64 + j * 0.48,
                        )
                        for j in range(3)
                    ],
                )
            if (d // 22 + side) % 8 == 0:
                globe_lamp(p, -4, -side * 3.12)


def crossing(k, art):
    for d in (86, 121, 1774, 3372, 5227, 7560):
        for j in range(-4, 5):
            corners = ((-1.35, -0.32), (1.35, -0.32), (1.35, 0.32), (-1.35, 0.32))
            art.face(
                [k.road.pos(d + x, j * 1.05 + y, 0.087) for x, y in corners],
                (lin(0xEFD6AD),) * 4,
            )


def truck(p):
    # Deep green coachwork, a varnished stake bed and two split windscreens.
    green = 0x165345
    pine = 0x327866
    p.box(0, 0, 0.41, 5.75, 1.94, 0.38, IRON)
    p.box(0.97, 0, 0.85, 3.79, 2.04, 0.15, 0x9B5E3B)
    for s in (-1, 1):
        for j in range(5):
            p.box(-0.8 + j * 0.88, s * 0.98, 0.94, 0.12, 0.115, 1.08, GREEN)
        for j in range(4):
            p.box(1, s * 0.95, 1.01 + j * 0.25, 3.8, 0.095, 0.18, 0xBB7443)
        for x in (-2.16, 1.9):
            for r, t, c in (
                (0.485, 0.89, 0x201F23),
                (0.286, 1.043, CRIMSON),
                (0.143, 1.19, PALE),
            ):
                p.oval(x, s * t, 0.55, r, 0.20, r, c, n=15)
            p.box(x, s * 0.9, 0.979, 1.37, 0.52, 0.13, pine)
    p.box(-1.96, 0, 0.756, 2.34, 1.9, 0.67, green)
    p.box(-1.46, 0, 1.39, 1.26, 1.85, 0.854, 0x3E4A5A)
    p.box(-1.46, 0, 2.217, 1.41, 2.01, 0.15, pine)
    for s in (-1, 1):
        p.box(-1.46, 0.93 * s, 1.387, 1.24, 0.07, 0.11, pine)
        for x in (-0.88, -2.07):
            p.box(x, 0.91 * s, 1.40, 0.10, 0.085, 0.9, pine)
        p.oval(-3.14, s * 0.69, 1.15, 0.109, 0.161, 0.161, BRASS, GLOW, n=10)
    p.box(-2.1, 0, 1.34, 0.07, 0.067, 0.88, GREEN)
    p.box(-3.15, 0, 0.755, 0.11, 0.95, 0.63, IRON)
    for i in range(-4, 5):
        p.box(-3.22, 0.097 * i, 0.779, 0.04, 0.037, 0.54, PALE)
    p.box(-3.22, 0, 0.55, 0.17, 2.13, 0.17, STEEL)


def clock(k, art, layers):
    p = Plot(k, art, 98.4)
    for s in (-1, 1):
        for x in (0, 1.64):
            p.box(x, s * 6.19, -0.145, 0.21, 0.25, 11.37, IRON)
            p.box(x, s * 6.19, -0.16, 0.61, 0.57, 1.23, GREEN)
        for j in range(4):
            p.bar(
                (0, s * 6.19, 4.3 + 1.7 * j),
                (1.64, s * 6.19, 6 + 1.7 * j),
                0.105,
                STEEL,
            )
            p.bar(
                (1.64, s * 6.19, 4.3 + 1.7 * j),
                (0, s * 6.19, 6 + 1.7 * j),
                0.105,
                STEEL,
            )
        p.bar((0, s * 6.19, 3.11), (0, s * 4.24, 4.38), 0.135, IRON)
    for z in (4.34, 6.7, 8.95, 11.19):
        p.box(0.02, 0, z, 0.18, 14.25, 0.123, IRON)
    for j in range(8):
        p.box(0.15, -7 + j * 2, 4.37, 0.12, 0.12, 6.84, STEEL)
        if j < 7:
            p.bar((0.19, -7 + j * 2, 4.37), (0.19, -5 + j * 2, 11.19), 0.072, STEEL)
    p.photo(
        layers["PublicMarketClock"],
        (
            (-0.36, 7.2, 4.26),
            (-0.36, -7.2, 4.26),
            (-0.36, -7.2, 11.33),
            (-0.36, 7.2, 11.33),
        ),
        0.145,
        0,
        0.94,
        1,
    )
    p.box(-0.3, 1.73, 3.44, 0.23, 8.93, 0.84, PINE)
    p.box(-0.43, 1.73, 3.53, 0.036, 8.72, 0.66, IVORY)
    p.label("FARMERS MARKET", -0.47, 1.73, 3.638, 8.1, 0.444, PINE, True, 0.17)
    for d, v in ((93, 5.73), (1765, -5.37), (3411, 5.47), (7110, -5.33)):
        truck(Plot(k, art, d, v))
    for d in (87, 96, 109, 116, 122):
        p = Plot(k, art, d, -5.81)
        p.post(0, 0, 0, 0.073, 0.064, 2.62, ENAMEL)
        p.post(0, 0, 2.432, 1.91, 0.04, 0.677, CRIMSON, 0xF6684B, 10)
        for j in range(10):
            a = j * tau / 10
            p.bar((0, 0, 3.127), (1.9 * cos(a), 1.9 * sin(a), 2.45), 0.031, IVORY)
        p.box(0, 0, 0, 2.34, 0.86, 0.63, PINE)
        p.box(0, 0, 0.56, 2.48, 0.96, 0.096, IVORY)
        for j in range(10):
            x = (j % 5 - 2) * 0.43
            y = (j // 5 - 0.5) * 0.39
            p.oval(x, y, 0.8, 0.32, 0.315, 0.37, 0x2B4D35, 0x88A45D)
            p.oval(x, y, 1.09, 0.156, 0.155, 0.19, CRIMSON, 0xF87C63)


def price(p, x, y, z, msg, side):
    p.box(x, y, z - 0.29, 0.03, 0.03, 0.38, IRON)
    p.box(x, y, z, 0.49, 0.04, 0.31, CRIMSON)
    p.box(x, y - side * 0.024, z + 0.022, 0.445, 0.022, 0.268, GLOW)
    p.label(
        msg, x, y - side * 0.042, z + 0.056, side * 0.32, 0.183, ENAMEL, False, 0.14
    )


def crab(p, x, y, z):
    p.oval(x, y, z, 0.237, 0.181, 0.102, 0xA83717, 0xFF8440, 8)
    for s in (-1, 1):
        for j in range(4):
            p.bar(
                (x + 0.12 * s, y, z),
                (x + s * (0.24 + j * 0.028), y + 0.18 - 0.113 * j, z - 0.052),
                0.04,
                0xF46329,
            )
        p.oval(x + s * 0.25, y - 0.24, z, 0.09, 0.13, 0.065, CRIMSON, 0xF26D42)


def fish(p, shoppers):
    # Counter runs parallel to the street. Crabs and cards stand clear of
    # the throwing lane between the two vendors.
    p.face(
        ((-4, -1.2, 0.67), (4, -1.2, 0.67), (4, 0.9, 1.36), (-4, 0.9, 1.36)),
        0xD6DDE6,
        0xFFF2DC,
    )
    for j in range(13):
        x = -3.61 + j * 0.607
        for t in range(4):
            y = -0.96 + t * 0.49
            p.oval(x, y, 1.077 + 0.32 * y, 0.39, 0.33, 0.171, 0xAEBCCC, 0xF4FAFF)
        if j % 4 == 2:
            price(p, x, -1, 1.11, "24", 1)
        for n in range(2):
            y = -0.65 + n * 0.94
            z = 1.235 + 0.32 * y
            if j % 4 > 1:
                crab(p, x, y, z)
            else:
                p.oval(x, y, z, 0.165, 0.473, 0.11, 0x93371C, 0xFF8E64)
                p.bar((x, y - 0.25, z + 0.068), (x, y + 0.26, z + 0.106), 0.025, IVORY)
        p.oval(x, 0.87, 1.43, 0.39, 0.141, 0.19, PINE, 0x80A35F)
    people(
        p,
        shoppers,
        [
            (-2.54, 1.53, 0.12, 2, -0.45),
            (2.48, -1.54, 0.09, 5, -0.62),
            (3.9, 1.5, 0, 4, -0.45),
        ],
    )


def flowers(p, x, y, c):
    p.post(x, y, 0, 0.21, 0.32, 0.66, 0xADAAA1, PALE)
    for j in range(8):
        a = tau * j / 7
        dx = 0.42 * cos(a) if j < 7 else 0
        dy = 0.42 * sin(a) if j < 7 else 0
        z = 1.22 + 0.36 * abs(sin(j * 11))
        p.bar((x, y, 0.33), (x + dx, y + dy, z), 0.053, GREEN)
        for n in range(7):
            r = n * tau / 7
            p.oval(
                x + dx + 0.1 * cos(r),
                y + dy,
                z + 0.1 * sin(r),
                0.086,
                0.06,
                0.094,
                c,
                0xFFCD78,
                4,
            )
        p.oval(x + dx, y + dy + 0.044, z, 0.079, 0.053, 0.079, IRON, BRASS)


def produce(p, shoppers):
    for j, c in enumerate(
        (0xEF4826, 0xF7C948, 0x86B051, 0xD63745, 0xFF8730, 0xFFC932, 0xA23858)
    ):
        x = j - 3
        p.box(x, 0, 0.635, 0.982, 2.21, 0.168, 0x99603C)
        for i in range(6):
            y = 0.94 - i * 0.35
            p.box(x, y, 0.62, 0.982, 0.35, 0.14 + 0.094 * i, 0x905030)
            for n in range(4):
                p.oval(
                    x + 0.226 * (n - 1.5),
                    y,
                    0.82 + 0.094 * i,
                    0.148,
                    0.17,
                    0.15,
                    c,
                    c,
                    5,
                )
            for n in range(3):
                p.oval(
                    x + 0.23 * (n - 1),
                    y,
                    0.982 + 0.094 * i,
                    0.128,
                    0.148,
                    0.14,
                    c,
                    c,
                    5,
                )
        p.bar((x + 0.5, 1.19, 0.77), (x + 0.5, -1, 1.4), 0.093, IVORY, 0.21)
        if j % 2 == 1:
            price(p, x, 1.19, 1.09, "49", -1)
    for x in (-3.89, 3.87):
        for j, c in enumerate((0xAF335B, 0xFFB415, 0xDD312D)):
            flowers(p, x + 0.76 * (j - 1), 1.51, c)
    for j in range(10):
        x = (1 if j % 2 else -1) * (2.17 + j // 2 * 0.37)
        p.bar((x, 0.83, 3.86), (x, 0.83, 1.82), 0.023, BRASS)
        for n in range(14):
            a = n * 1.981
            p.oval(
                x + 0.098 * cos(a),
                0.83 + 0.098 * sin(a),
                3.35 - n * 0.101,
                0.103,
                0.10,
                0.166,
                0xAA2822 if j % 3 else 0xD9BE93,
                0xF04D22 if j % 3 else PALE,
                5,
            )
    people(
        p,
        shoppers,
        [(-2, -1.48, 0, 1, -0.57), (2, -1.48, 0, 3, -0.78), (3.2, 1.68, 0, 5, -0.52)],
    )


def counters(k, art, layers):
    for d, s in ((1795.5, 1), (3385.5, -1)):
        p = Plot(k, art, d, 7.57 * s, -s * 0.21)
        p.box(0, 5.64 * s, -0.58, 20, 7.1, 8.8, 0xB88768)
        p.box(0, 0.86 * s, -0.45, 20.1, 6.26, 0.49, 0x8A786F)
        p.photo(
            layers["SeattleMarket"],
            (
                (-10 * s, s * 2.08, 0),
                (10 * s, s * 2.08, 0),
                (10 * s, s * 2.08, 8.23),
                (-10 * s, s * 2.08, 8.23),
            ),
            0.081,
            0,
            0.99,
            1,
        )
        p.box(0, 0, 0, 8.2, 2.39, 0.68, GREEN)
        p.box(0, 0, 0.56, 8.28, 2.48, 0.129, 0xB6844C)
        for i in (-1, 0, 1):
            x = i * 5
            p.photo(
                layers["ArcadeCounters"],
                (
                    (x - 2.5, s * 2.04, 0),
                    (x + 2.5, s * 2.04, 0),
                    (x + 2.5, s * 2.04, 3.79),
                    (x - 2.5, s * 2.04, 3.79),
                ),
                0.002 if s == 1 else 0.999,
                0.003,
                0.492 if s == 1 else 0.61,
                0.995,
            )
        for x in (-7.42, -4.35, 4.35, 7.42):
            p.box(x, -s * 1.21, -0.25, 0.261, 0.26, 4.33, PINE)
            p.box(x, -s * 1.21, 3.46, 0.427, 0.39, 0.19, BRASS)
            p.bar((x, -s * 1.21, 2.91), (x, s * 0.42, 4), 0.126, PINE)
        p.box(0, 0, 3.84, 16, 4.46, 0.29, PINE)
        p.face(
            ((-8, -2.23, 3.84), (-8, 2.23, 3.84), (8, 2.23, 3.84), (8, -2.23, 3.84)),
            ENAMEL,
        )
        p.box(0, -s * 2.25, 3.91, 16.02, 0.042, 0.067, IVORY)
        p.box(0, -s * 1.26, 4.15, 8.84, 0.11, 2.04, PINE)
        p.photo(
            layers["MarketLettering"],
            (
                (-4.31 * s, -s * 1.34, 4.22),
                (4.31 * s, -s * 1.34, 4.22),
                (4.31 * s, -s * 1.34, 6.1),
                (-4.31 * s, -s * 1.34, 6.1),
            ),
            0.252 if s == 1 else 0.002,
            0.003,
            0.498 if s == 1 else 0.248,
            0.997,
        )
        for x in (-3.57, -1.81, 0, 1.81, 3.57):
            if not x and s == -1:
                continue
            pendant(p, x, -s * 1.41, 3.82, 3.22 + 0.16 * cos(x))
        (fish if s == 1 else produce)(p, layers["MarketShoppers"])


def cafe(p):
    # The service hatch opens across the street at the near corner.
    y = -5.4
    p.box(-0.12, y, 0.02, 0.27, 4.21, 3.59, PINE)
    p.box(-0.29, y, 1.01, 0.081, 3.9, 2.28, ENAMEL)
    p.box(-0.46, y, 0.991, 0.7, 4.12, 0.124, 0xB66C4A)
    p.box(-0.36, y, 3.08, 0.18, 4.93, 0.95, CRIMSON)
    p.label("COFFEE", -0.48, y, 3.24, 4.09, 0.63, GLOW, True)
    p.box(-0.38, y - 1.24, 1.36, 0.07, 1.23, 1.61, IRON)
    for j in range(9):
        p.box(
            -0.43,
            y - 1.31 + 0.042 * (j % 4),
            1.54 + 0.15 * j,
            0.025,
            0.57 + 0.09 * (j % 4),
            0.035,
            IVORY,
        )
    for j in range(3):
        x = -0.56
        off = y + 0.26 + j * 0.52
        p.post(x, off, 1.10, 0.217, 0.22, 0.62, 0x824429, BRASS)
        p.post(x, off, 1.72, 0.264, 0.031, 0.15, BRASS, IVORY)
        p.post(x, off, 1.86, 0.042, 0.049, 0.08, IRON)
        p.box(x - 0.197, off, 1.22, 0.112, 0.054, 0.069, IRON)
    pendant(p, -0.81, y + 0.19, 3.12, 2.39)
    for off in (y - 0.72, y + 1.68):
        p.post(-0.68, off, 1.10, 0.062, 0.091, 0.171, PALE)
        p.post(-0.68, off, 1.24, 0.092, 0.097, 0.054, IRON)
    for offset in (-5.15, -3.61):
        p.post(-2.2, offset, 0, 0.076, 0.051, 0.78, IRON)
        p.post(-2.2, offset, 0.78, 0.47, 0.47, 0.064, IVORY)
        for s in (-1, 1):
            x = -2.2 + s * 0.69
            p.post(x, offset, 0.49, 0.271, 0.271, 0.057, CRIMSON)
            for i in (-1, 1):
                for j in (-1, 1):
                    p.bar(
                        (x + i * 0.23, offset + j * 0.23, 0.02),
                        (x + i * 0.16, offset + j * 0.16, 0.50),
                        0.041,
                        IRON,
                    )
                p.bar(
                    (x + s * 0.16, offset + i * 0.16, 0.49),
                    (x + s * 0.28, offset + i * 0.22, 1.07),
                    0.045,
                    IRON,
                )
            p.box(x + s * 0.26, offset, 0.84, 0.065, 0.46, 0.20, CRIMSON)


def sash(p, x, y, z, s, lit):
    glass = 0xC68A54 if lit else 0x344051
    p.box(x, y, z, 1.65, 0.19, 1.91, IRON)
    p.box(x, y - 0.113 * s, z + 0.095, 1.48, 0.067, 1.72, glass)
    p.box(x, y - 0.16 * s, z + 0.055, 0.086, 0.058, 1.84, IVORY)
    p.box(x, y - 0.166 * s, z + 1.02, 1.55, 0.057, 0.081, IVORY)
    p.box(x, y - 0.17 * s, z - 0.01, 1.87, 0.34, 0.097, PAVING)


def alley(k, art, layers):
    p = Plot(k, art, 5228, -9.12, -0.63)
    brick = layers["MarketMasonry"]
    p.box(14, 0, -0.28, 28, 6.5, 0.385, 0x745B56)
    p.photo(
        brick,
        ((0, -3.3, 0.12), (30, -3.3, 0.12), (30, 3.3, 0.12), (0, 3.3, 0.12)),
        0,
        0,
        9,
        2.46,
    )
    for side in (-1, 1):
        depth = 5 if side < 0 else 1.89
        y = side * 3.13
        p.box(14, y + side * depth / 2, -0.38, 27.98, depth, 10.46, 0x935443)
        p.photo(
            brick,
            (
                (0, y - side * 0.033, 0),
                (28, y - side * 0.033, 0),
                (28, y - side * 0.033, 10),
                (0, y - side * 0.033, 10),
            ),
            0,
            0,
            7,
            4.7,
        )
        p.photo(
            brick,
            (
                (-0.021, y, -0.3),
                (-0.021, y + side * depth, -0.3),
                (-0.021, y + side * depth, 10),
                (-0.021, y, 10),
            ),
            0,
            0,
            depth / 4,
            4.7,
        )
        p.box(14, y, 9.72, 28, 0.56, 0.38, ENAMEL)
        p.box(14, y, 3.93, 28, 0.39, 0.17, IVORY)
        # Individual windows, recessed entries and radial voussoirs.
        for n in range(7):
            x = 2 + n * 4
            for j in (0, 1):
                sash(p, x, y, 4.59 + j * 2.69, side, (n * 3 + j + side) % 4 == 0)
            p.box(x, y, 0.03, 2.24, 0.151, 2.53, ENAMEL)
            p.box(
                x, y - side * 0.091, 0.91, 1.9, 0.1, 1.41, 0xBC8056 if n % 2 else GLASS
            )
            p.box(x, y - side * 0.138, 0.05, 0.095, 0.102, 2.54, IRON)
            for j in range(9):
                a = j * pi / 9
                b = (j + 1) * pi / 9
                centre = (x, y - 0.145 * side, 2.5)
                left = (x + 1.12 * cos(a), centre[1], 2.5 + 1.12 * sin(a))
                right = (x + 1.12 * cos(b), centre[1], 2.5 + 1.12 * sin(b))
                p.face((centre, left, right), 0x9E7655 if n % 2 else GLASS)
                p.bar(left, right, 0.082, 0xCF9E74, 0.214)
            p.box(x - 1.34, y - side * 0.19, 2.13, 0.11, 0.27, 0.35, IRON)
            p.oval(x - 1.34, y - side * 0.31, 2.62, 0.179, 0.213, 0.258, BRASS, GLOW)
        p.box(-0.104, y, 0, 0.21, 0.19, 5.24, IVORY)
        for i in range(4):
            a = side * (3.15 - i * 0.42)
            z = 4.1 + i * 0.28
            p.box(-0.101, a - side * 0.21, z, 0.235, 0.53, 0.136, PALE)
            p.box(-0.11, a - side * 0.412, z, 0.21, 0.131, 0.36, PALE)
            p.box(-0.115, a - side * 0.16, z - 0.16, 0.278, 0.136, 0.31, PINE)
    for n in range(5):
        x = 2 + 5.5 * n
        for j in range(9):
            t = j / 9
            a = (x, 6 * t - 3, 4.4 - 0.77 * sin(t * pi))
            b = (x, 6 * (t + 1 / 9) - 3, 4.4 - 0.77 * sin((t + 1 / 9) * pi))
            p.bar(a, b, 0.022, IRON)
            p.oval(a[0], a[1], a[2] - 0.097, 0.079, 0.079, 0.115, BRASS, GLOW)
    p.box(28.18, 0, 0, 0.34, 6.4, 9.1, 0x805347)
    p.box(-0.28, 0, 4.43, 0.24, 5.39, 1.53, 0x296F68)
    p.box(-0.43, 0, 4.5, 0.114, 5.29, 1.39, PALE)
    for j in range(19):
        a = (j / 19 - 0.5) * pi
        b = ((j + 1) / 19 - 0.5) * pi
        for x, c, y, z in ((-0.375, PALE, 2.58, 0.54), (-0.41, 0x296F68, 2.53, 0.41)):
            p.face(
                (
                    (x, y * sin(b), 5.74),
                    (x, y * sin(a), 5.74),
                    (x, y * sin(a), 5.91 + z * cos(a)),
                    (x, y * sin(b), 5.91 + z * cos(b)),
                ),
                c,
            )
    p.board(layers["MarketLettering"], 2, -0.516, 0, 4.57, 5.13, 1.24)
    people(
        p,
        layers["MarketShoppers"],
        [
            (1.2, 1.46, 0.12, 1, 1.71),
            (4, -1.92, 0.12, 2, 1.18),
            (11, -1.12, 0.12, 0, 1.83),
            (14, 1.63, 0.12, 4, 1.8),
        ],
    )
    for side, depth in ((-1, 4.95), (1, 1.83)):
        y = side * (3.15 + depth / 2)
        p.box(-0.101, y, 9.79, 0.44, depth + 0.22, 0.354, IRON)
        p.box(-0.123, y, 9.59, 0.33, depth + 0.19, 0.162, IVORY)
    for y in (-6.66, -4.44, 4.1):
        for z in (4.54, 7.14):
            p.box(-0.10, y, z, 0.19, 1.47, 1.98, IRON)
            p.box(-0.217, y, z + 0.11, 0.07, 1.26, 1.76, 0xBE8456 if y < -5 else GLASS)
            p.box(-0.283, y, z + 0.08, 0.076, 0.083, 1.86, PALE)
            p.box(-0.291, y, z + 1.11, 0.068, 1.35, 0.076, PALE)
            p.box(-0.17, y, z - 0.094, 0.445, 1.68, 0.126, IVORY)
    cafe(p)
    globe_lamp(p, -0.81, 2.71)
    # Two ordinary façades carry the lane back to the continuous street front.
    for d, w in ((5212, 27), (5259, 22), (5281, 22)):
        q = Plot(k, art, d, -15.62)
        q.box(0, -5, -0.56, w, 10, 9.4, 0x754839)
        q.photo(
            layers["SeattleMarket"],
            (
                (-w / 2, 0.04, -0.32),
                (w / 2, 0.04, -0.32),
                (w / 2, 0.04, 8.8),
                (-w / 2, 0.04, 8.8),
            ),
            0.081,
            0,
            0.989,
            1,
        )


def market(k):
    art = Painted(k)
    layers = {
        name: pictured(k, name)
        for name in (
            "SeattleMarket",
            "ArcadeCounters",
            "MarketShoppers",
            "MarketLettering",
            "PublicMarketClock",
            "MarketMasonry",
        )
    }
    roadside(k, art, layers)
    crossing(k, art)
    clock(k, art, layers)
    counters(k, art, layers)
    alley(k, art, layers)


def overlook(k, art):
    for d in range(6930, 10458, 12):
        p = Plot(k, art, d, 6.99)
        # A continuous thin railing stays below the horizon from the saddle.
        for x in (-6, -2, 2):
            p.box(x, 0, -0.29, 0.099, 0.083, 1.29, STEEL)
        for h in (0.47, 0.96):
            p.box(0, 0, h, 12.04, 0.092, 0.061, ENAMEL)
        if min(abs(d - 7690), abs(d - 10130)) > 112 or d % 24 == 6:
            continue
        p.box(1.95, -0.13, 0.02, 4.4, 0.99, 0.55, 0xAF5C37)
        p.box(1.95, -0.13, 0.54, 4.44, 1.03, 0.087, 0xBC7953)
        for j in range(35):
            x = 0.01 + j * 0.113
            y = 0.257 * sin(j * 1.61) - 0.13
            height = 1.17 + 0.28 * cos(j * 1.4)
            p.face(
                (
                    (x - 0.099, y, 0.62),
                    (x + 0.089, y, 0.62),
                    (x + 0.197, y + 0.095, height),
                ),
                0x5A773F,
                0xDBC376,
            )
            if j % 4 == 0:
                p.bar((x, y, 0.57), (x - 0.104, y - 0.125, height + 0.10), 0.038, GREEN)
                p.oval(
                    x - 0.104,
                    y - 0.125,
                    height + 0.14,
                    0.125,
                    0.127,
                    0.129,
                    0x5B486D,
                    0xBE8CCA,
                )
        for x in (-4.52, -2.38):
            p.box(x, 0, -0.22, 0.22, 0.69, 0.77, IRON)
        for j in range(4):
            p.box(-3.46, -0.31 + j * 0.19, 0.51, 2.97, 0.17, 0.068, 0xB37B51)


def pier(p, w, h, length):
    p.box(0, -length * 0.5, h - 0.88, w, length, 0.88, 0x927662)
    p.box(0, -length * 0.5, h - 0.29, w + 0.23, length + 0.15, 0.32, 0xCCC2B0)
    for x in range(-w // 2 + 1, w // 2, 3):
        for y in (0, -length):
            p.post(x, y, -0.35, 0.494, 0.494, h + 1.45, ENAMEL, 0x654B3C)
    for x in (-w * 0.5, w * 0.5):
        for j in range(length // 3):
            y = -1 - 3 * j
            p.post(x, y, -0.35, 0.44, 0.44, h + 1.02, IRON, 0x896751)
            p.bar((x, y, h), (x, y - 2.55, 0.34), 0.42, ENAMEL)


def shed(p, y, w, l, h, c):
    p.box(0, y, 3.35, w, l, h, c)
    p.art.roof(p.p(0, y, 3.35 + h), l, w, 2.67, p.yaw + pi / 2, lin(0x6C717C))
    for s in (-1, 1):
        p.box(s * w / 2, y, h + 2.65, 0.29, l, 0.24, PALE)
        for j in range(-l // 2 + 2, l // 2 - 1, 3):
            p.box(s * w / 2, y + j, 4.32, 0.12, 1.81, 1.91, 0x333F51)
            p.box(s * w / 2, y + j, 6.27, 0.25, 2.04, 0.12, IVORY)


def needle(k, art):
    p = Plot(k, art, 10158, 105, level=2.1)
    # Three pairs of curving supports carry the saucer. Their waist is
    # just above three-fifths of the full height, clear of the express lift.
    p.post(0, 0, 0, 1.61, 1.35, 53, 0xBBB6B1, PALE, 12)
    p.post(0, 0, 0.25, 10.74, 9.8, 3.87, GLASS, STEEL, 18)
    p.post(0, 0, 4.11, 11.21, 5.52, 1.28, PALE, None, 18)
    for j in range(3):
        for s in (-1, 1):
            a = j * tau / 3 + s * 0.21

            def leg(t, a=a):
                r = 2.63 + ((t - 37.3) / 14) ** 2 * (1.08 if t < 37.3 else 2.61)
                return (r * cos(a), r * sin(a), t)

            for z in range(3, 51, 4):
                p.bar(leg(z), leg(z + 4), 0.575, PALE, 0.77)
    for z, a, b, h, c in (
        (9.36, 9.63, 9.69, 1.04, STEEL),
        (10.4, 10.32, 10.27, 0.38, PALE),
        (10.78, 9.85, 8, 0.83, IVORY),
        (36.3, 3.09, 3.12, 0.42, IRON),
        (48.4, 1.72, 8.63, 1.85, PALE),
        (50.25, 8.67, 8.82, 0.46, IRON),
        (50.71, 8.94, 9.48, 1.64, GLASS),
        (52.35, 9.93, 10.02, 0.32, IVORY),
        (52.67, 8.77, 9.67, 1.59, 0x263C51),
        (54.26, 9.82, 10.41, 0.49, PALE),
        (54.75, 10.41, 8.47, 0.62, IVORY),
        (55.37, 8.47, 2.18, 1.36, 0xEA9A54),
        (56.73, 2.19, 1.52, 0.59, PALE),
        (57.32, 0.77, 0.22, 5.09, STEEL),
    ):
        p.post(0, 0, z, a, b, h, c, None, 36)
    for j in range(30):
        a = j * tau / 30
        p.bar(
            (8.91 * cos(a), 8.91 * sin(a), 50.7),
            (9.83 * cos(a), 9.83 * sin(a), 54.51),
            0.13,
            IVORY,
        )
    for dx in (-1, 1):
        p.bar((dx, -1.83, 5), (dx, -1.83, 49.09), 0.15, IRON)
    p.oval(0, 0, 62.44, 0.29, 0.29, 0.34, CRIMSON, 0xFA5846)


def smith(p):
    for z, w, h in ((2, 17, 16), (18, 10.62, 21), (39, 8, 2)):
        p.box(0, 0, z, w, w, h, 0xEDD4B1)
        p.box(0, 0, z + h, w + 0.62, w + 0.62, 0.59, PALE)
        for i in range(2, int(h), 3):
            for q in range(-int(w / 2) + 1, int(w / 2), 2):
                b = w / 2 + 0.038
                p.face(
                    (
                        (q - 0.55, -b, z + i),
                        (q + 0.55, -b, z + i),
                        (q + 0.55, -b, z + i + 1.69),
                        (q - 0.55, -b, z + i + 1.69),
                    ),
                    GLASS,
                )
                p.face(
                    (
                        (-b, q - 0.55, z + i),
                        (-b, q + 0.55, z + i),
                        (-b, q + 0.55, z + i + 1.69),
                        (-b, q - 0.55, z + i + 1.69),
                    ),
                    IRON,
                )
    for j in range(4):
        a = pi * (2 * j + 1) / 4
        b = a + pi / 2
        p.face(
            (
                (6 * cos(a), 6 * sin(a), 41.4),
                (6 * cos(b), 6 * sin(b), 41.4),
                (0, 0, 54.15),
            ),
            0x697282 if j % 2 else 0x455773,
            PALE,
        )
    p.post(0, 0, 52.91, 0.69, 0.52, 2.96, PALE)
    p.oval(0, 0, 55.99, 0.62, 0.62, 0.71, BRASS, PALE)


def tower(p, w, l, h, c, diagonal=False):
    p.box(0, 0, 1.99, w, l, h, c)
    p.box(0, 0, h + 2, 0.68 * w, 0.71 * l, 2.14, STEEL)
    # Two-tone glass bands and reflected warm windows on the sunward faces.
    x, y = w * 0.5 + 0.04, l * 0.5 + 0.04
    for z in range(4, int(h), 3):
        shade = 0x545E6A if z % 2 else 0x46586D
        p.face(
            ((-x, -y, z), (x, -y, z), (x, -y, z + 1.67), (-x, -y, z + 1.67)), shade, c
        )
        p.face(
            ((-x, -y, z), (-x, y, z), (-x, y, z + 1.71), (-x, -y, z + 1.71)),
            IRON,
            GLASS,
        )
        if z % 5 in (2, 4):
            a = x * (z % 7 - 3) / 4
            p.face(
                (
                    (a - 1, -y - 0.036, z),
                    (a + 1, -y - 0.036, z),
                    (a + 1, -y - 0.036, z + 1.37),
                    (a - 1, -y - 0.036, z + 1.37),
                ),
                IVORY,
                BRASS,
            )
    if diagonal:
        for j in range(0, h - 17, 17):
            for s in (-1, 1):
                p.bar((s * x, -y, 2 + j), (-s * x, -y, 19 + j), 0.53, 0xA9D7E3)
                p.bar((-x, s * y, 2 + j), (-x, -s * y, 19 + j), 0.4, 0xA9B3BC)
        p.bar((-x, -y, 0), (-x, -y, h + 4), 0.66, PALE)


def skyline(k, art):
    city = Plot(k, art, 10130, 0, level=0)
    city.box(151, 163, -0.73, 289, 156, 2.85, 0x7C706C)
    city.box(151, 85, 1.27, 290, 1.1, 0.95, 0xD5B287)
    for j in range(13):
        for r in range(3):
            d = 10162 + j * 19 + r * 5
            if j < 2 or (r == 0 and j in (6, 8)) or (r == 1 and j == 5):
                continue
            p = Plot(k, art, d, 115 + r * 34 + 6 * sin(j), -0.11 * j, level=0)
            height = 9 + ((13 * j + 17 * r) % 20) + r * 9
            tower(
                p,
                13 + j % 4,
                17,
                height,
                (0x7491A5, 0xC58762, 0x9DA3A4, 0x5F7389)[(j + r) % 4],
            )
    for j in range(6):
        p = Plot(k, art, 10168 + 36 * j, 104, level=0)
        pier(p, 18, 3.37, 41)
        shed(p, -20, 13, 33, 4, 0xA76849 if j % 3 else 0xA29985)
    # Three curved setbacks interlock on the dark Columbia Center.
    p = Plot(k, art, 10262, 151, level=2)
    for x, y, h in ((-5, 0, 80), (3, -7, 86), (9, -1, 92)):
        p.post(x, y, 0, 8.15, 8.15, h, 0x213247, 0x354557, 16)
        for i in range(5, h, 5):
            p.post(x, y, i, 8.26, 8.26, 0.53, STEEL, None, 16)
    smith(Plot(k, art, 10313, 111, level=0))
    tower(Plot(k, art, 10274, 113, 0.23, level=0), 16, 21, 69, 0x7E9AA9, True)
    tower(Plot(k, art, 10224, 154, 0.16, level=0), 14, 15, 55, 0xC29D72, True)
    needle(k, art)


def hillside(k, art):
    # Evergreen clusters separate the open waterfront and its inland blocks.
    for a, b in ((7550, 7950), (9690, 10500)):
        for d in range(a, b, 56):
            p = Plot(k, art, d, -18)
            for j in range(7):
                x = j * 8 - 23 + sin(d + j) * 3
                y = cos(j * 3.13 + d) * 5.26
                high = 6.3 + 2.04 * sin(d * j + 0.57)
                p.post(x, y, -1, 0.27, 0.16, high, 0x634331)
                for q in range(3):
                    p.post(
                        x,
                        y,
                        high * (0.18 + 0.225 * q),
                        2.64 - 0.48 * q,
                        0.096,
                        0.56 * high,
                        0x26473D,
                        0x719172,
                        7,
                    )
            if (d - a) % 112 == 0:
                q = Plot(k, art, d, -35)
                tower(q, 29, 15, 12 + (d % 13), 0x928373)


def waterfront(k):
    art = Painted(k)
    overlook(k, art)
    hillside(k, art)
    for d in (7215, 7472, 7824, 8085, 8357, 8610, 8820, 9041, 9314, 9550, 9838):
        p = Plot(k, art, d, 83, level=0)
        pier(p, 20, 3.37, 53)
        shed(p, -24, 14, 38, 6.63, 0x985440 if d % 2 else 0x70868C)
    pier(Plot(k, art, 7771, 88, level=0), 38, 3.37, 58)
    shed(Plot(k, art, 7771, 70, level=0), -23, 16, 22, 7.62, 0x963D2D)
    skyline(k, art)
    bay = pictured(k, "OlympicRidge")
    # Reuse the exact edge of the previous panel to avoid a break between
    # ridges as the road turns. Mirror every second panel at the seam.
    x0 = k.road.pos(6670)[0]

    def pt(t, q):
        shoreline = k.road.pos(min(10430, 6670 + t * 1450))[1]
        return (
            x0 + t * 1450,
            shoreline + 385 + 25 * cos(t * tau) + q * 19,
            -1.12 + q * 118,
        )

    for i in range(4):
        for j in range(36):
            a = j / 36
            b = (j + 1) / 36
            left, right = (1 - a, 1 - b) if i % 2 else (a, b)
            picture(
                bay,
                (pt(i + a, 0), pt(i + b, 0), pt(i + b, 1), pt(i + a, 1)),
                ((left, 0.216), (right, 0.216), (right, 1), (left, 1)),
            )
