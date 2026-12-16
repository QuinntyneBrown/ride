"""Parisian terraces and the six separate foreground clearings."""

from math import cos, pi, sin, tau

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin

IRON = lin(0x17443F)
LIME = lin(0xEAD8AF)
WINE = lin(0x99222B)
RED = lin(0xEE372F)
ZINC = lin(0x46546B)
GOLD = lin(0xF6B43B)
WOOD = lin(0x87512F)
LEAF = lin(0x437534)
GLASS = lin(0x526A7C)
WHITE = lin(0xFFFADE)


def frame(k, d, left, turn=0):
    """Coordinates in a storefront. Across goes right, depth goes inside."""
    base, h = site(k, d, left)

    def p(x, y, z=0):
        return base(y * cos(turn) + x * sin(turn), y * sin(turn) - x * cos(turn), z)

    return p, h + turn


def rectangle(mesh, p, x, y, z, w, h, uv):
    u, v, right, top = uv
    picture(
        mesh,
        (
            p(x - w / 2, y, z),
            p(x + w / 2, y, z),
            p(x + w / 2, y, z + h),
            p(x - w / 2, y, z + h),
        ),
        ((u, v), (right, v), (right, top), (u, top)),
    )


def text(art, p, x, y, z, label, size, width, tint):
    a, b = p(0, 0), p(1, 0)
    words(
        art,
        label,
        p(x, y, z),
        (b[0] - a[0], b[1] - a[1], 0),
        (0, 0, 1),
        size,
        width,
        tint,
    )


class Village:
    def __init__(self, k):
        self.k, self.a, self.rng = k, Painted(k), k.rng
        self.windows = pictured(k, "ParisFronts")
        self.leaves = pictured(k, "PlaneTrees")
        self.metro = pictured(k, "MetroSign")
        self.church = pictured(k, "BasilicaFront")

    def tree(self, d, offset, width=7, height=9):
        # Crossed foliage above the broad foot of each plane tree.
        a, _ = site(self.k, d, offset)
        if 5 < abs(offset) < 13:
            self.shade(d, offset, 1.03, 1.61)
        self.canopy(a, width, height)

    def canopy(self, a, width, height):
        self.a.tube(a(0, 0, -0.25), 0.172, 0.114, 2.77, WOOD, WOOD, 7)
        for angle in (0.23, 1.8):
            x, y = width * 0.5 * cos(angle), width * 0.5 * sin(angle)
            picture(
                self.leaves,
                (a(-x, -y, 0.11), a(x, y, 0.11), a(x, y, height), a(-x, -y, height)),
                ((0, 0), (1, 0), (1, 1), (0, 1)),
            )

    def lamp(self, point, tall=3.18):
        x, y, z = point

        def stem(a, b, rise, height, col, n):
            self.a.tube((x, y, z + rise), a, b, height, col, col, n, col)

        stem(0.19, 0.13, 0, 0.51, IRON, 8)
        stem(0.089, 0.047, 0.5, tall - 0.5, IRON, 7)
        stem(0.18, 0.22, tall, 0.115, IRON, 6)
        stem(0.21, 0.345, tall + 0.11, 0.47, WHITE, 4)
        stem(0.39, 0.08, tall + 0.58, 0.22, IRON, 4)
        stem(0.069, 0.017, tall + 0.80, 0.14, GOLD, 6)

    def flowers(self, p, h, x, y, z, width):
        self.a.box(p(x, y, z), (0.27, width, 0.17), h, WOOD)
        for i in range(8):
            dx = width * (i / 7 - 0.5)
            self.a.tube(p(x + dx, y, z + 0.12), 0.16, 0.19, 0.21, IRON, LEAF, 5, LEAF)
            color = (RED, WHITE, RED, WINE)[i % 4]
            self.a.tube(
                p(x + dx, y - 0.061, z + 0.29), 0.12, 0.08, 0.09, color, color, 6, color
            )

    def wall(self, d, off, w, high, depth=7.1, tile=3, angle=None):
        # A quieter adjoining house uses a cropped slice of the existing
        # generic window sheet. Hero fronts face the approach, not the gutter.
        k, a = self.k, self.a
        p, h = frame(
            k, d, off, angle if angle is not None else (pi / 2 if off > 0 else -pi / 2)
        )
        base = self.rng.choice([0xDAC2A4, 0xF2D1B1, 0xFFE2B7, 0xDED3C0])
        color = lin((0xF2E5CC, 0xF49285, 0xD5774C, base)[tile])
        a.box(p(0, depth / 2, -2.1), (depth, w, high + 2.1), h, color)
        a.box(p(0, depth / 2, high - 0.1), (depth + 0.18, w + 0.23, 0.21), h, LIME)
        a.roof(
            p(0, depth / 2, high + 0.07),
            w,
            depth,
            min(2.1, high * 0.23),
            h + pi / 2,
            ZINC,
        )
        a.box(p(w * 0.32, depth * 0.58, high), (1, 0.65, 2.46), h, lin(0xC77B5A))
        special = [
            (0.061, 0.501, 0.443, 0.992),
            (0.512, 0.503, 0.988, 0.968),
            (0.002, 0.001, 0.496, 0.494),
        ]
        if tile < 3:
            rectangle(
                self.windows, p, 0, -0.068, 0.13, w - 0.09, high - 0.26, special[tile]
            )
            if tile == 0:
                for x in (-1.6, 1.6):
                    self.flowers(p, h, x, -0.21, 0.44 * high, 1.24)
            if tile == 1:
                for x in (-1.92, 1.92):
                    self.flowers(p, h, x, -0.22, 0.638 * high, 1.37)
        else:
            floors = min(4, max(2, round(high / 3)))
            rectangle(
                self.windows,
                p,
                0,
                -0.035,
                -0.63,
                w - 0.21,
                high + 0.63,
                (0.545, 0.012, 0.95, 0.03 + 0.103 * floors),
            )
        # Exposed return walls have their own windows, even at the fork.
        for side in (-1, 1):

            def end(x, y, z, side=side):
                return p(side * (w * 0.5 - y), depth * 0.5 + x * side, z)

            rectangle(
                self.windows,
                end,
                0,
                -0.045,
                -0.41,
                depth - 0.19,
                high + 0.22,
                (0.556, 0.018, 0.945, 0.448),
            )
        return p, h

    def shopfront(self, p, h, w, tone):
        # Narrow timber shopfronts step back at the neighbouring bay.
        # Keep the lettering for the largest corners only.
        a = self.a
        shade = (IRON, WINE, lin(0x284F83), lin(0x2F7772), WOOD)[tone]
        shop = min(10.8, w - 0.61)
        a.box(p(0, -0.13, -0.78), (0.19, shop, 3.73), h, shade)
        for side in (-1, 1):
            a.box(
                p(side * shop * 0.292, -0.247, 0.69),
                (0.061, 0.339 * shop, 1.59),
                h,
                GLASS,
            )
            for i in (-1, 0, 1):
                x = side * shop * (0.291 + 0.081 * i)
                a.box(p(x, -0.292, 0.69), (0.089, 0.073, 1.59), h, shade)
        a.box(p(0, -0.237, 0.0), (0.153, 1.38, 2.34), h, lin(0x25202B))
        a.box(p(0, -0.349, 2.223), (0.481, shop + 0.056, 0.43), h, shade)
        a.box(p(0, -0.372, 2.189), (0.498, shop + 0.138, 0.05), h, LIME)
        a.box(p(0, -0.279, 2.724), (0.63, shop + 0.37, 0.17), h, shade)
        if tone == 1:
            text(a, p, 0, -0.604, 2.363, "BOULANGERIE", 0.383, shop - 0.3, 0xFFDD93)

    def balcony(self, p, h, w, high):
        a = self.a
        floor = high * 0.561
        width = w * 0.702
        for z, size in ((0, 0.2), (0.387, 0.048), (0.979, 0.09)):
            a.box(
                p(0, -0.49, floor + z),
                (0.14 if z else 1.04, width, size),
                h,
                IRON if z else LIME,
            )
        for i in range(-11, 12):
            x = i * width / 22
            a.box(p(x, -0.493, floor + 0.18), (0.054, 0.054, 0.85), h, IRON)
        for x in (-width / 2, width / 2):
            a.box(p(x, -0.24, floor + 0.98), (0.52, 0.078, 0.091), h, IRON)

    def streets(self):
        a, k = self.a, self.k
        # Reserve a smaller opening than the old empty lots. A second rank
        # closes the skyline where a shop or courtyard meets a side street.
        gaps = [
            (63, 131),
            (1559, 1620),
            (2878, 2984),
            (4355, 4423),
            (5996, 6076),
            (7892, 8016),
        ]
        for i, d in enumerate(range(-52, 8530, 15)):
            reserved = any(l <= d <= r for l, r in gaps)
            for side in (-1, 1):
                if not reserved:
                    high = self.rng.choice([7.4, 8.7, 11.15, 12.2, 13.5])
                    off = side * self.rng.uniform(7.5, 8.71)
                    w = self.rng.uniform(12.93, 15.12)
                    p, h = self.wall(d, off, w, high)
                    if (i + side) % 4 == 1:
                        self.shopfront(p, h, w, (i // 4 + side) % 5)
                    if (i + side) % 6 == 0:
                        self.balcony(p, h, w, high)
                    if (i - side) % 8 == 1:
                        self.lamp(k.road.pos(d, side * 4.93, 0.145))
                if i % 2 == 0 and not (5980 < d < 6160 or 7890 < d < 8060):
                    self.wall(d + 5, side * 21, 23, self.rng.uniform(12, 17))
            if not reserved and i % 2:
                self.tree(d + 6, -7.19 if i % 4 == 1 else 7.17, 5.2, 8.5)
        for l, r in gaps:
            for d in range(l - 8, r + 9, 6):
                for side in (-1, 1):
                    if (side == 1 and 6020 <= d <= 6029) or (
                        side == -1 and 84 <= d <= 90
                    ):
                        continue
                    a.tube(
                        k.road.pos(d, side * 4.45, 0.142),
                        0.088,
                        0.081,
                        0.69,
                        IRON,
                        IRON,
                        7,
                        IRON,
                    )
                    a.tube(
                        k.road.pos(d, side * 4.45, 0.826),
                        0.095,
                        0.03,
                        0.115,
                        IRON,
                        IRON,
                        7,
                        IRON,
                    )
        for d, side in [
            (84, 1),
            (113, -1),
            (1580, 1),
            (1608, -1),
            (2906, 1),
            (4387, 1),
            (4377, -1),
            (6012, -1),
            (7906, -1),
            (7931, -1),
            (7971, -1),
        ]:
            self.lamp(k.road.pos(d, side * 4.93, 0.145))
        for d in (65, 112, 1570, 1613, 2894, 2949, 4372, 4414, 6013, 6059, 7883, 7947):
            self.bunting(d)

    def bunting(self, d):
        a, k = self.a, self.k

        def flag(t):
            return k.road.pos(d, 6.72 * t, 5.37 + 1.03 * t * t)

        for side in (-1, 1):
            a.tube(k.road.pos(d, 6.72 * side, 0.1), 0.048, 0.051, 6.43, IRON, IRON, 6)
        for i in range(25):
            t = (i - 12) / 12.5
            left, right = flag(t + 0.04), flag(t - 0.04)
            beam(a, left, right, 0.019, 0.019, IRON)
            x, y, z = flag(t)
            col = (lin(0x2267BA), WHITE, RED)[i % 3]
            a.face((right, left, (x + 0.16, y, z - 0.64)), (col,) * 3)

    def awning(self, p, h, w, tint, z, label):
        a = self.a
        for i in range(21):
            x = w * (i / 21 - 0.5)
            col = tint if i % 2 == 0 else IRON
            a.face(
                (
                    p(x, -2.24, z - 0.68),
                    p(x + w / 21, -2.24, z - 0.68),
                    p(x + w / 21, 0, z),
                    p(x, 0, z),
                ),
                (col,) * 4,
            )
        a.box(p(0, -2.23, z - 1.14), (0.12, w + 0.14, 0.48), h, tint)
        a.box(p(0, -2.24, z - 1.16), (0.16, w + 0.17, 0.051), h, GOLD)
        text(a, p, 0, -2.31, z - 1.045, label, 0.41, w - 0.47, 0xFFF8D5)
        for s in (-1, 1):
            beam(
                a,
                p(w * 0.48 * s, -2.2, z - 0.81),
                p(w * 0.48 * s, 0, z - 1.4),
                0.07,
                0.055,
                IRON,
            )

    def table(self, d, off):
        p, h = frame(self.k, d, off)
        a = self.a
        self.shade(d, off, 0.559, 1.06)
        a.tube(p(0, 0, 0.145), 0.25, 0.058, 0.08, IRON, IRON, 10)
        a.tube(p(0, 0, 0.21), 0.057, 0.044, 0.63, IRON, IRON, 8)
        a.tube(p(0, 0, 0.839), 0.37, 0.37, 0.063, GOLD, WHITE, 12, WHITE)
        for s in (-1, 1):
            if (int(d) + s) % 5 in (0, 1, 3):
                self.patron(p, s, (int(d) + 2 * s) % 5)
            a.tube(p(0.07, s * 0.164, 0.91), 0.051, 0.062, 0.108, WHITE, WHITE, 8, WOOD)
            a.tube(p(0.13, s * 0.643, 0.58), 0.204, 0.207, 0.055, WOOD, GOLD, 10, LIME)
            for x in (-0.017, 0.276):
                for z in (0.52, 0.76):
                    beam(
                        a,
                        p(x, s * z, 0.59),
                        p(x, s * (z * 1.23 - 0.146), 0.142),
                        0.032,
                        0.032,
                        WOOD,
                    )
                beam(a, p(x, s * 0.79, 0.58), p(x, s * 0.85, 1.09), 0.038, 0.038, WOOD)
            for y in (0.76, 0.92, 1.035):
                a.box(
                    p(0.13, s * 0.831, y),
                    (0.054, 0.31, 0.075),
                    h,
                    WINE if y == 0.92 else LIME,
                )

    def shade(self, d, off, w, length):
        """A soft patch follows the actual grade below the furniture."""
        pos = self.k.road.pos
        edge = lin(0x716B73) if abs(off) > 7.57 else lin(0x968880)
        for i in range(14):

            def q(j):
                t = j * tau / 14
                return pos(d + length * cos(t), off + w * sin(t), 0.168)

            self.a.face(
                (pos(d, off, 0.168), q(i), q(i + 1)), (lin(0x373138), edge, edge)
            )

    def patron(self, p, s, tone):
        """A reader or diner sits on a bistro chair, turned to the tabletop."""
        a = self.a
        fabric = (WINE, ZINC, LEAF, lin(0x2D5E9E), lin(0xE4A64D))[tone]
        hair = (WOOD, IRON, LIME, ZINC, IRON)[tone]
        skin = lin((0xC88659, 0xF3B975, 0xEBA764, 0x9E5937, 0xD88952)[tone])
        dark = lin(0x2C2735)

        def q(x, y, z):
            return p(0.126 + x, s * (0.667 - y), z)

        for side in (-1, 1):
            x = side * 0.108
            beam(a, q(x, 0.004, 0.739), q(x, 0.316, 0.672), 0.145, 0.16, dark)
            beam(a, q(x, 0.316, 0.686), q(x, 0.338, 0.248), 0.139, 0.126, dark)
            beam(a, q(x, 0.312, 0.213), q(x, 0.471, 0.193), 0.147, 0.104, WOOD)
            x = side * 0.209
            beam(
                a,
                q(x * 0.74, 0.045, 1.135),
                q(x * 1.27, 0.214, 0.987),
                0.136,
                0.145,
                fabric,
            )
            beam(
                a,
                q(x * 1.27, 0.214, 0.987),
                q(x * 0.79, 0.422, 0.97),
                0.111,
                0.114,
                fabric,
            )
            a.tube(q(x * 0.78, 0.442, 0.927), 0.076, 0.059, 0.069, skin, skin, 7, skin)
        a.tube(q(0, 0.027, 0.669), 0.173, 0.195, 0.472, dark, fabric, 9, fabric)
        a.tube(q(0, 0.028, 1.128), 0.19, 0.084, 0.096, fabric, LIME, 8, LIME)
        a.tube(q(0, 0.055, 1.193), 0.078, 0.139, 0.229, skin, skin, 10, skin)
        a.tube(q(0.011, 0.031, 1.357), 0.151, 0.126, 0.108, hair, hair, 9, hair)
        a.tube(q(0.011, 0.031, 1.463), 0.126, 0.068, 0.044, hair, hair, 9, hair)
        if tone in (1, 3):
            a.tube(q(0, 0.05, 1.433), 0.215, 0.21, 0.041, LIME, LIME, 12, LIME)
            a.tube(q(0, 0.038, 1.464), 0.141, 0.108, 0.07, LIME, WHITE, 10, WHITE)

    def tubs(self, stops):
        for d, off in stops:
            p, h = frame(self.k, d, off, pi / 2)
            self.shade(d, off, 0.45, 1.19)
            self.a.box(p(0, 0, 0.108), (0.566, 1.73, 0.51), h, IRON)
            self.a.box(p(0, 0, 0.526), (0.583, 1.74, 0.056), h, LIME)
            self.flowers(p, h, 0, 0, 0.591, 1.41)

    def cafes(self):
        a, k = self.a, self.k
        self.tubs(
            [
                (86, 5.31),
                (91, -5.3),
                (97, -5.37),
                (1589, -6.1),
                (1588, 5.5),
                (1592, 5.51),
                (1610, 5.57),
            ]
        )
        p, h = self.wall(95, -9.93, 7.54, 10.6, 10.8, 0, -0.32)
        self.awning(p, h, 7.45, WINE, 4.09, "RESTAURANT    LE CONSULAT    CAFÉ")
        for side in (-1, 1):
            x = side * 3.18
            a.box(p(x, -1.57, 0.1), (0.22, 0.86, 1.49), h, WOOD)
            a.box(p(x, -1.71, 0.24), (0.1, 0.73, 1.24), h, IRON)
            text(a, p, x, -1.79, 1.16, "MENU", 0.195, 0.58, 0xFFF8E5)
            for i in range(4):
                a.box(
                    p(x, -1.782, 0.48 + 0.13 * i),
                    (0.021, 0.41 + 0.09 * (i % 2), 0.02),
                    h,
                    WHITE,
                )
        for d in (93, 96, 99, 102):
            self.table(d, -6.32)
        p, h = self.wall(98, 10.21, 9.72, 11.65, 10, 3, 0.35)
        self.awning(p, h, 9.4, IRON, 3.79, "LA BONNE FRANQUETTE")
        for d in (89, 92, 95):
            self.table(d, 6.47)
        self.wall(120, -8.3, 15, 9)
        self.wall(121, 8.17, 16, 11)
        self.tree(92, -15.73, 7.33, 11.44)
        for d in (72, 85, 110):
            self.tree(d, 7.62 if d != 110 else -7.9)
        # Low pink corner, a narrow zinc cornice and two pairs of shutters.
        p, h = self.wall(1594, -10.31, 8.29, 7.47, 10.2, 1, -0.23)
        a.box(p(0, -0.12, 7.34), (0.49, 8.8, 0.24), h, ZINC)
        # Narrow louvres sit proud of the limewashed front.
        shade = lin(0x417958)
        for mid in (-1.92, 1.89):
            for side in (-1, 1):
                x = mid + 0.963 * side
                a.box(p(x, -0.111, 4.594), (0.112, 0.503, 1.57), h, shade)
                for i in range(12):
                    a.box(
                        p(x, -0.162, 4.664 + i * 0.118), (0.061, 0.413, 0.062), h, LEAF
                    )
        self.tree(1593, -16.58, 7.39, 10.53)
        for d in (1595, 1598, 1601):
            self.table(d, -5.75)
        self.awning(*frame(k, 1597, -7.29, -pi / 2), 6.83, IRON, 3.68, "LA MAISON ROSE")
        for d in range(1564, 1626, 4):
            p, h = frame(k, d, 6.63)
            a.box(p(0, 0, -0.42), (4.48, 0.85, 3.15), h, lin(0xBEAA86))
            a.box(p(0, 0, 2.71), (4.61, 0.947, 0.19), h, LIME)
            a.box(p(-0.41, 0, 0.078), (4.37, 0.121, 0.411), h, lin(0x95896E))
            for i in range(15):
                y = self.rng.uniform(-2, 2)
                top = self.rng.uniform(2.21, 2.88)
                shade = self.rng.choice((IRON, LEAF, lin(0x769633)))
                a.tube(
                    p(0.302, y, top - 0.572), 0.13, 0.479, 0.966, IRON, shade, 6, shade
                )
                for j in range(self.rng.randrange(2, 8)):
                    x, y2, z = 0.79, y + 0.08 * sin(j * 1.43), top - j * 0.117
                    width = 0.17 + 0.076 * cos(j * 2.91)
                    tip = p(x - 0.035, y2, z - 0.152)
                    a.face(
                        (
                            tip,
                            p(x, y2 + width, z),
                            p(x + 0.015, y2, z + 0.172),
                            p(x, y2 - width, z),
                        ),
                        (IRON, shade, LEAF, shade),
                    )
        for d in (1574, 1584, 1591, 1598, 1607, 1616):
            self.tree(d, 8.06, 9.2, 11.2)
        self.wall(1614, -8.5, 12.7, 9.39)
        self.tree(1605, -8.5)

    def harvest(self):
        a, k, rng = self.a, self.k, self.rng
        p, h = self.wall(2925, 10.7, 9.75, 7.98, 11.35, 2, 0.3)
        # The gate rises and falls towards the old chestnut. Most of
        # the climbing front stays above it from the approaching rider.
        for i in range(42):
            x = i * 0.237 - 4.87
            y = -3 + 0.041 * x * x
            top = 1.41 + 0.52 * cos(x * 0.69)
            a.box(p(x, y, -0.33), (0.105, 0.183, top + 0.31), h, lin(0x048653))
            a.tube(p(x, y, top - 0.06), 0.127, 0.018, 0.22, GOLD, GOLD, 4, GOLD)
        for x in (-4.3, 4.3):
            a.box(p(x, -2.24, -0.15), (0.51, 0.5, 3.23), h, lin(0xBF6540))
            a.box(p(x, -2.24, 3), (0.74, 0.64, 0.21), h, LIME)
        a.box(p(-2.23, -2.8, 1.21), (0.27, 3.83, 1.86), h, WOOD)
        a.box(p(-2.23, -2.974, 1.3), (0.14, 3.61, 1.68), h, IRON)
        for z, label in [(2.44, "CABARET"), (1.984, "AU LAPIN"), (1.546, "AGILE")]:
            text(a, p, -2.23, -3.07, z, label, 0.544, 3.12, 0xFFD04C)
        self.tree(2922, 16.41, 12.08, 12.91)
        for d in (2895, 2906, 2937, 2943, 2957, 2966):
            self.tree(d, 7.77, 9.65, 11.43)
        for d in (2908, 2948, 2971):
            self.wall(d, 12.56, 13.2, 7.7)
        # Four terraces. Each row sits on a solid riser. The hand-tied
        # vines leave small gaps through which the posts and wires read.
        autumn = [lin(c) for c in (0xD8B62E, 0xC4A535, 0xD78421, 0x96A432, 0x788C23)]
        grape = lin(0x47243A)
        p, h = frame(k, 2931, -8.36, -0.29)
        for x in (-1.581, 1.581):
            a.box(p(x, 0, 0.816), (0.126, 0.108, 2.579), h, IRON)
        a.box(p(0, 0, 2.129), (0.24, 3.87, 1.339), h, LIME)
        a.box(p(0, -0.13, 2.204), (0.144, 3.71, 1.211), h, IRON)
        for label, z, size in [("CLOS", 2.9, 0.519), ("MONTMARTRE", 2.351, 0.461)]:
            text(a, p, 0, -0.213, z, label, size, 3.468, 0xFFF8CF)
        for d in range(2876, 2988, 4):
            p, h = frame(k, d, -7.18)
            a.box(p(0, 0, -0.54), (4.29, 0.7, 1.38), h, lin(0xAF8969))
            a.box(p(0, 0, 0.81), (4.32, 0.79, 0.138), h, LIME)
            for row in range(4):
                x, z = 1.36 + row * 2.27, 0.81 + 0.55 * row
                a.box(p(x, 0, -0.48), (4.35, 2.31, z + 0.48), h, lin(0x92784A))
                a.tube(p(x, 0, z), 0.088, 0.072, 1.36, WOOD, WOOD, 6, WOOD)
                for rise in (0.48, 1.09):
                    beam(
                        a,
                        p(x, -2.04, z + rise - 0.108),
                        p(x, 2.04, z + rise + 0.108),
                        0.034,
                        0.035,
                        IRON,
                    )
                for j in range(-3, 4):
                    y = j * 0.578
                    growth = rng.uniform(0.398, 1.132)
                    # Silhouettes carry the distant rows. Reserve individual
                    # stems, berries and leaves for the terrace at eye level.
                    if row:
                        a.tube(
                            p(x, y, z + 0.309),
                            0.354,
                            0.459,
                            0.93 * growth,
                            LEAF,
                            rng.choice(autumn),
                            5,
                            rng.choice(autumn),
                        )
                        continue
                    a.tube(p(x, y, z), 0.055, 0.039, 0.72, WOOD, WOOD, 5)
                    for dx in (-0.148, 0.141):
                        tint = rng.choice(autumn)
                        shade = rng.choice(autumn)
                        z0 = z + 0.417 + 0.052 * y
                        a.tube(
                            p(x + dx, y, z0),
                            0.21,
                            0.363,
                            0.413 * growth,
                            LEAF,
                            tint,
                            5,
                        )
                        a.tube(
                            p(x + dx, y, z0 + 0.412 * growth),
                            0.364,
                            0.146,
                            0.417 * growth,
                            tint,
                            shade,
                            5,
                            shade,
                        )
                    for i in range(8):
                        u = x - 0.493 - 0.079 * cos(2.418 * i)
                        v = y + 0.288 * sin(i * 2.741)
                        t = z + 0.562 + growth * (0.412 + 0.296 * cos(2.387 * i))
                        c = rng.choice(autumn)
                        a.face(
                            (
                                p(u, v, t - 0.168),
                                p(u + 0.071, v - 0.169, t),
                                p(u + 0.054, v, t + 0.162),
                                p(u + 0.103, v + 0.18, t),
                            ),
                            (LEAF, c, c, tint),
                        )
                    if j % 2 == 0:
                        a.tube(
                            p(x - 0.459, y, z + 0.252),
                            0.038,
                            0.127,
                            0.337,
                            grape,
                            grape,
                            6,
                            grape,
                        )
                        for i in range(7):
                            a.tube(
                                p(
                                    x - 0.556,
                                    y + 0.093 * cos(i * 2.42),
                                    z + 0.344 + 0.035 * i,
                                ),
                                0.026,
                                0.051,
                                0.079,
                                grape,
                                lin(0x75406B),
                                6,
                                grape,
                            )
        for d in range(2880, 2984, 12):
            self.tree(d, -18.7, 12, 12.65)
        for d in (2924, 2934, 2935):
            p, h = frame(k, d, -6.041)
            self.shade(d, -6.04, 0.426, 0.442)
            for base, r1, r2, rise in (
                (0.14, 0.377, 0.465, 0.563),
                (0.703, 0.465, 0.371, 0.539),
            ):
                a.tube(p(0, 0, base), r1, r2, rise, WOOD, lin(0xB27038), 16, LIME)
            for z, r in ((0.213, 0.41), (0.524, 0.469), (0.809, 0.47), (1.117, 0.418)):
                a.tube(p(0, 0, z), r, r, 0.044, ZINC, ZINC, 16)
        for d in (2902, 2923, 2927, 2930):
            p, h = frame(k, d, -5.91)
            a.box(p(0, 0, 0.14), (0.71, 1.02, 0.52), h, WOOD)
            for j in range(4):
                a.box(
                    p(0, 0, 0.16 + j * 0.131), (0.764, 1.052, 0.095), h, lin(0xE0A14B)
                )
            for j in range(8):
                x, y = (j % 4) * 0.221 - 0.33, (j // 4) * 0.245 - 0.12
                a.tube(p(x, y, 0.666), 0.16, 0.083, 0.104, grape, grape, 7, grape)

    def parasol(self, d, off, color):
        p, _ = frame(self.k, d, off)
        a = self.a
        a.tube(p(0, 0, 0.142), 0.17, 0.155, 0.16, IRON, IRON, 7, IRON)
        a.tube(p(0, 0, 0.25), 0.044, 0.039, 3.16, WOOD, WOOD, 8, WOOD)
        for j in range(18):

            def edge(i, z):
                return p(1.89 * cos(i * tau / 18), 1.89 * sin(i * tau / 18), z)

            rim = color if j % 2 else (RED if color == WINE else WHITE)
            a.face((p(0, 0, 3.35), edge(j + 1, 2.75), edge(j, 2.75)), (rim,) * 3)
            a.face(
                (edge(j, 2.52), edge(j + 1, 2.52), edge(j + 1, 2.75), edge(j, 2.75)),
                (rim,) * 4,
            )
            a.face((p(0, 0, 3.35), edge(j, 2.75), edge(j + 1, 2.75)), (rim,) * 3)
            beam(a, p(0, 0, 3.29), edge(j, 2.73), 0.022, 0.022, LIME)
        a.tube(p(0, 0, 3.3), 0.09, 0.067, 0.16, GOLD, GOLD, 6, GOLD)

    def square(self):
        # Put the painters close to the edge, then step back through
        # café tables and the shaded wall to the far side of the square.
        self.tubs([(4382, 5.28), (4401, -5.79), (4383, -6.58), (4395, 5.4)])
        for d, off in (
            (4375, 7.2),
            (4384, 7.2),
            (4399, 8.7),
            (4407, 7.4),
            (4415, -6.98),
        ):
            self.tree(d, off, 9, 11.6)
        for d in range(4364, 4428, 14):
            self.wall(d, 12.6, 14.1, 10.32)
            self.wall(d, -15, 14.25, 11.67)
        for d in (4387, 4391, 4396, 4401):
            self.parasol(d, -7.59, WINE)
            self.table(d, -9.88)
            self.table(d + 1.5, -11.15)
        for d in (4384, 4388, 4392):
            self.table(d, 5.78)
            self.parasol(d, 6.57, IRON)
        for d, side, tint, name in (
            (4389, 1, WINE, "LA MÈRE CATHERINE"),
            (4396, -1, IRON, "LE TERTRE"),
        ):
            p, h = frame(self.k, d, 11.87 * side, side * pi / 2)
            self.awning(p, h, 10.5, tint, 3.8, name)
        for d in (4377, 4384, 4393, 4402, 4412):
            self.tree(d, -12.5, 8.26, 11.4)

    def stairs(self):
        # Face the incline towards the rider at the outside of the bend.
        # Track origins and station decks are shared with the two car poses.
        p, h = frame(self.k, 6036, -12.88, -0.39)
        a = self.a
        run, rise = 100 / 9, 36.2 / 9
        for floor in range(9):
            y, z = run * floor, rise * floor
            a.box(
                p(0, y + run / 2, -2.31), (run + 0.08, 7.5, z + 2.46), h, lin(0x9C927E)
            )
            for i in range(23):
                a.box(
                    p(0, y + 0.201 + i * 0.392, z + 0.1),
                    (0.409, 7.51, (i + 1) * rise / 23 + 0.06),
                    h,
                    LIME if i % 2 else lin(0xD4C5AA),
                )
            a.box(p(0, y + 10.07, z + 0.09), (2.17, 7.51, rise + 0.07), h, LIME)
            for x in (-3.44, 0, 3.44):
                for i in range(5):
                    a.tube(
                        p(x, y + i * 2.262, z + i * rise / 4 + 0.131),
                        0.052,
                        0.052,
                        1.07,
                        IRON,
                        IRON,
                        6,
                        IRON,
                    )
                for bar in (0.69, 1.18):
                    beam(
                        a,
                        p(x, y, z + bar),
                        p(x, y + 9.04, z + rise + bar),
                        0.074,
                        0.06,
                        IRON,
                    )
                    beam(
                        a,
                        p(x, y + 9.04, z + rise + bar),
                        p(x, y + run, z + rise + bar),
                        0.074,
                        0.06,
                        IRON,
                    )
            self.lamp(p(0, y + 10.4, z + rise + 0.15))
            # Push the bank out on either side, leaving a ledge for trees.
            for side in (-1, 1):
                edge = -5.81 if side < 0 else 13.46
                for j in range(3):
                    b = y + run * (j + 0.5) / 3
                    top = z + rise * (j + 0.55) / 3
                    a.box(
                        p(edge, b, -3.87),
                        (run / 3 + 0.04, 4.36, top + 3.89),
                        h,
                        lin(0x98927C),
                    )
                    a.box(p(edge, b, top), (run / 3 + 0.16, 4.42, 0.164), h, LEAF)
                    a.box(
                        p(edge + side * 2.11, b - run / 6, -3.78),
                        (0.437, 0.472, top + 4.27),
                        h,
                        LIME,
                    )
                    if side < 0:
                        for m in range(-2, 3):
                            a.tube(
                                p(edge - 2.02, b + 0.63 * m, top - 0.7),
                                0.276,
                                0.449,
                                1.21,
                                IRON,
                                LEAF,
                                5,
                                LEAF,
                            )
                    if j == 1:
                        self.canopy(
                            lambda u, v, w, edge=edge, b=b, top=top: p(
                                edge + v, b + u, top + w
                            ),
                            9 if floor > 0 else 5,
                            10.42,
                        )
        slope = 36.2 / 100
        for i in range(52):
            y = i * 1.94
            a.box(p(7.92, y, -2.9), (2.08, 7.31, 2.6 + y * slope), h, lin(0x67655B))
            beam(
                a,
                p(4.72, y, 0.28 + slope * y),
                p(11.11, y, 0.28 + slope * y),
                0.199,
                0.107,
                WOOD,
            )
        for x in (6.25, 9.65):
            beam(a, p(x, 0, 0.045), p(x, 100, 36.245), 3.32, 0.43, ZINC)
            for off in (-0.86, 0.86):
                beam(a, p(x + off, 0, 0.34), p(x + off, 100, 36.54), 0.121, 0.16, LIME)
            for j in range(28):
                y = 1.12 + j * 3.68
                a.box(p(x, y, -2.2), (0.64, 1.91, 2.32 + y * slope), h, ZINC)
        for y in (-1, 96):
            for x in (4.37, 11.45):
                a.box(p(x, y + 2.42, y * slope - 0.79), (5.09, 0.279, 2.92), h, LIME)
                a.box(p(x, y + 2.42, y * slope + 2.11), (5.09, 0.139, 4.54), h, GLASS)
                for q in (2.14, 3.08, 5.37, 6.64):
                    a.box(p(x, y + 2.42, y * slope + q), (5.09, 0.248, 0.106), h, IRON)
            for x in (5.24, 7.03, 8.73, 10.53):
                a.box(p(x, y - 0.17, y * slope - 0.15), (0.188, 1.65, 3.83), h, GLASS)
                a.box(p(x, y - 0.18, y * slope + 1.81), (0.28, 1.723, 0.099), h, GOLD)
                a.box(
                    p(x - 0.82, y - 0.15, y * slope - 0.21),
                    (0.29, 0.112, 5.96),
                    h,
                    IRON,
                )
            a.box(p(7.92, y - 0.197, y * slope + 3.68), (0.34, 7.17, 1.17), h, IRON)
            text(
                a,
                p,
                7.92,
                y - 0.404,
                y * slope + 4.03,
                "FUNICULAIRE",
                0.63,
                6.79,
                0xFFFEEC,
            )
            a.box(p(7.92, y - 0.211, y * slope + 4.871), (0.137, 7.112, 1.92), h, GLASS)
            for x in range(5, 12):
                a.box(p(x, y - 0.33, y * slope + 4.759), (0.289, 0.11, 2.137), h, IRON)
            for i in range(6):
                for x in (4.42, 11.39):
                    a.tube(
                        p(x, y + i * 0.978, y * slope - 0.1),
                        0.076,
                        0.076,
                        6.89,
                        IRON,
                        IRON,
                        7,
                        IRON,
                    )
                a.box(
                    p(7.9, y + i * 0.978, y * slope + 6.76),
                    (1.001, 7.22, 0.239),
                    h,
                    lin(0x9CBCCC),
                )
        # Open-sided Abbesses canopy. The enamel fascia hangs just below
        # the continuous arch, away from the stairs across the street.
        self.tubs([(6028, 5.58), (6031, -6.05), (6048, -6.32), (6044, 7.04)])
        p, h = frame(self.k, 6040, 8.13, 0.28)
        for side in (-1, 1):
            for y in (0, 2.26, 4.52):
                self.a.tube(
                    p(side * 2.05, y, 0.122), 0.134, 0.066, 3.32, IRON, IRON, 8, IRON
                )
                beam(
                    a,
                    p(side * 2.05, y, 2.32),
                    p(side * 2.61, y, 3.61),
                    0.112,
                    0.108,
                    IRON,
                )
            a.box(p(side * 2.05, 2.3, 0.131), (4.84, 0.184, 0.824), h, IRON)
            a.box(p(side * 2.05, 2.3, 0.975), (4.85, 0.22, 0.08), h, GOLD)

        def arch(i, depth):
            t = i / 12
            return p(5.6 * (t - 0.5), depth, 3.42 + 0.97 * sin(pi * t))

        for i in range(12):
            a.face(
                (arch(i, 4.9), arch(i + 1, 4.9), arch(i + 1, -0.8), arch(i, -0.8)),
                (lin(0x69ABB1),) * 4,
            )
            beam(a, arch(i, -0.8), arch(i, 4.9), 0.077, 0.124, IRON)
            beam(a, arch(i, -0.8), arch(i + 1, -0.8), 0.11, 0.12, IRON)
        a.box(p(0, -0.193, 2.39), (0.26, 4.35, 0.929), h, IRON)
        rectangle(self.metro, p, 0, -0.329, 2.445, 4.16, 0.808, (0, 0, 1, 1))
        for d in (6013, 6054, 6066, 6078):
            self.tree(d, 8.5, 7, 9.73)
        for d in (6014, 6053, 6063):
            self.tree(d, -8.45, 7.5, 10.28)
        for d in (6003, 6018, 6033, 6048, 6063, 6078):
            self.wall(d, 14.74, 16, 10.48)
