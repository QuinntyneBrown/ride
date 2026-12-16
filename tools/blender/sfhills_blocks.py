"""San Francisco street blocks. Local x follows the street and positive y is left."""

import math

from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin

IVORY = lin(0xF5E5C9)
STONE = lin(0xB0A492)
IRON = lin(0x29313B)
GLASS = lin(0x35475A)
GOLD = lin(0xE7AE52)
BARK = lin(0x635446)
HEDGE = lin(0x46632B)
LEAF = lin(0x71904B)
SHADOW = lin(0x242734)
ROAD = lin(0x535059)
WALL = [lin(c) for c in (0x9AAC94, 0xC58772, 0xE1AF65, 0xB9C5CB)]
# Horizontal breaks (within a 512px elevation) at the two cheeks and face
# of each bay. Upper storeys in the last two elevations project above garages.
BAYS = (
    ((33, 65, 183, 215),),
    ((30, 73, 202, 249),),
    ((46, 82, 218, 259), (325, 355, 437, 474)),
    ((34, 61, 144, 177), (339, 371, 447, 480)),
)


class Frame:
    def __init__(self, origin, yaw):
        self.x, self.y, self.z = origin
        self.yaw = yaw
        self.c, self.s = math.cos(yaw), math.sin(yaw)

    def __call__(self, x=0, y=0, z=0):
        return (
            self.x + x * self.c - y * self.s,
            self.y + x * self.s + y * self.c,
            self.z + z,
        )

    def shift(self, x, y, z=0, turn=0):
        return Frame(self(x, y, z), self.yaw + turn)


def face(art, points, colour):
    art.face(points, (colour,) * len(points))


def pane(art, f, x, y, z, w, h, colour):
    """Elevation in local x/z facing negative y."""
    a, b = x - w / 2, x + w / 2
    face(art, (f(a, y, z), f(b, y, z), f(b, y, z + h), f(a, y, z + h)), colour)


def leafy(art, p, r, h, colour, shade, sides=7):
    x, y, z = p
    art.tube((x, y, z), r * 0.32, r, h * 0.47, shade, colour, sides)
    art.tube((x, y, z + h * 0.47), r, r * 0.48, h * 0.53, colour, colour, sides, colour)


def tree(art, f, size=1, detailed=True, cypress=False):
    """Branching pollards, or broader windswept crowns on Telegraph Hill."""
    a = lin(0x203E35 if cypress else 0x334F2D)
    b = lin(0x4F7664 if cypress else 0x688340)
    art.tube(f(), 0.17 * size, 0.095 * size, 2.2 * size, BARK, STONE, 6)
    if not detailed:
        leafy(art, f(0, 0, 2 * size), 1.92 * size, 2.95 * size, b, a, 7)
        return
    for j in range(4):
        t = 2.4 * j + 0.6
        u, v = math.cos(t) * size, math.sin(t) * size
        if cypress:
            u = u * 1.8 + 0.6 * size
        p = f(u, v, size * (2.7 + 0.22 * j))
        beam(art, f(0, 0, 1.56 * size), p, 0.165 * size, BARK)
        leafy(
            art,
            p,
            (1.8 if cypress else 1.36) * size,
            (1.58 if cypress else 2.23) * size,
            (a, b, LEAF if not cypress else b, a)[j],
            a,
        )


def rail(art, a, b, posts=6):
    for h, w in ((0.6, 0.035), (0.97, 0.06)):
        beam(art, (*a[:2], a[2] + h), (*b[:2], b[2] + h), w, IRON)
    for i in range(posts + 1):
        x, y, z = (u + (v - u) * i / posts for u, v in zip(a, b))
        art.box((x, y, z - 0.08), (0.055, 0.055, 1.06), 0, IRON)


def wire(art, a, b, sag, width=0.03):
    last = a
    for i in range(1, 6):
        t = i / 5
        x, y, z = (u + (v - u) * t for u, v in zip(a, b))
        p = (x, y, z - sag * 4 * t * (1 - t))
        beam(art, last, p, width, IRON)
        last = p


def street_lamp(art, f):
    art.tube(f(), 0.15, 0.058, 6.4, IRON, IRON, 7)
    art.tube(f(), 0.24, 0.18, 0.48, IRON, IRON, 8)
    beam(art, f(0, 0, 6.1), f(0, -1.82, 6.95), 0.085, IRON)
    beam(art, f(0, -1.82, 6.95), f(0, -2.7, 6.95), 0.085, IRON)
    art.box(f(0, -2.85, 6.78), (0.29, 0.7, 0.18), f.yaw, IRON)
    art.box(f(0, -2.85, 6.73), (0.24, 0.54, 0.06), f.yaw, IVORY)


def power_line(art, sites):
    last = None
    for f in sites:
        art.tube(f(), 0.165, 0.108, 9, BARK, BARK, 7)
        for h in (6.65, 8.35):
            art.box(f(0, 0, h), (0.16, 3, 0.17), f.yaw, BARK)
        for v, h in (
            (-1.31, 8.68),
            (-0.49, 8.68),
            (0.49, 8.68),
            (1.31, 8.68),
            (-1, 6.97),
            (0.87, 6.97),
        ):
            art.tube(f(0, v, h - 0.25), 0.07, 0.096, 0.23, GLASS, GLASS, 6, GLASS)
            if last:
                wire(
                    art,
                    last(0, v, h),
                    f(0, v, h),
                    0.6 + 0.16 * abs(v),
                    0.029 if h > 8 else 0.046,
                )
        last = f


class Blocks:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.homes = pictured(k, "RussianHillBays")
        self.flowers = pictured(k, "LombardFlowers")
        self.signs = pictured(k, "HillStreetSigns")

    def site(self, d, v=0):
        return Frame(self.k.road.pos(d, v), self.k.s[self.k.road.index(d)]["h"])

    def label(self, f, index, w, h):
        # The matching sign atlas has two columns of eight panels.
        u, v = index % 2 * 0.5, 1 - (1 + index // 2) * 0.125
        pts = (f(-w / 2), f(w / 2), f(w / 2, 0, h), f(-w / 2, 0, h))
        picture(
            self.signs,
            pts,
            (
                (u + 0.001, v + 0.001),
                (u + 0.499, v + 0.001),
                (u + 0.499, v + 0.124),
                (u + 0.001, v + 0.124),
            ),
        )

    def street_name(self, f, index):
        self.art.tube(f(), 0.062, 0.057, 3.82, IRON, IRON, 7)
        self.label(f.shift(0, -0.072, 3.05), index, 1.53, 0.336)
        if index in (0, 1):
            self.label(f.shift(0, -0.072, 3.4), 2 + index, 0.65, 0.217)

    def elevation(self, f, w, h, index):
        """Wrap one elevation onto the actual angled bays, preserving sash widths."""
        u = index % 2 * 0.5
        v = 0.5 - index // 2 * 0.5

        def panel(a, b, z=0, top=1, dx=0, dy=0):
            x1 = w * (a / 512 - 0.5)
            x2 = w * (b / 512 - 0.5)
            pts = (
                f(x1, -dx, h * z),
                f(x2, -dy, h * z),
                f(x2, -dy, h * top),
                f(x1, -dx, h * top),
            )
            u1 = u + 0.002 + a / 512 * 0.496
            u2 = u + 0.002 + b / 512 * 0.496
            bot = v + 0.002 + z * 0.496
            end = v + 0.002 + top * 0.496
            picture(self.homes, pts, ((u1, bot), (u2, bot), (u2, end), (u1, end)))

        step = (0.155, 0.125, 0.284, 0.175)[index]
        panel(0, 512, 0, step)
        edge = 0
        for a, b, c, d in BAYS[index]:
            panel(edge, a, step)
            panel(a, b, step, 1, 0, 0.83)
            panel(b, c, step, 1, 0.83, 0.83)
            panel(c, d, step, 1, 0.83, 0)
            self.art.box(
                f(((a + d) / 1024 - 0.5) * w, -0.39, h * step - 0.14),
                ((d - a) * w / 512, 0.91, 0.14),
                f.yaw,
                STONE,
            )
            edge = d
        panel(edge, 512, step)

    def lot(self, f, w, h, index, end=False):
        # The front faces -y. Run stepped foundations below the steepest curb.
        self.art.box(f(0, 4.07, -5), (w, 8, h + 5), f.yaw, WALL[index])
        self.elevation(f, w, h, index)
        self.art.box(f(0, 3.51, h - 0.19), (w + 0.22, 9, 0.26), f.yaw, IVORY)
        self.art.box(f(0, 3.51, h + 0.06), (w + 0.26, 9.08, 0.15), f.yaw, IRON)
        if end:
            for sign in (-1, 1):
                side = f.shift(sign * (w * 0.5 + 0.015), 4.06, 0, sign * math.pi / 2)
                self.elevation(side, 7.88, h, (index + 1) % 4)
        self.art.box(f(w * 0.28, 4.3, h), (0.62, 0.84, 1.25), f.yaw, lin(0xA56048))

    def garden(self, f, r=1):
        for a in (0.34, 2.0):
            dx, dy = r * math.cos(a), r * math.sin(a)
            picture(
                self.flowers,
                [f(-dx, -dy), f(dx, dy), f(dx, dy, r * 1.63), f(-dx, -dy, r * 1.63)],
                ((0, 0), (1, 0), (1, 1), (0, 1)),
            )

    def painted_row(self):
        art = self.art
        # From the tower house at 722 to the smaller gables up the hill.
        paints = (0x495874, 0xD3A969, 0x8D9E92, 0xE9BD68, 0xF0D4B5, 0x89BBD3, 0xC4AD98)
        trims = (0xE3DEA8, 0xF1D99A, 0xCFE8D9, 0xF6F0E4, 0xF0E9D3, 0xD8EBEA, 0xEDE9CE)
        edges = (0xA66D57, 0x926346, 0x6E6353, 0xA54642, 0x875541, 0x435C74, 0x8E6953)
        for i, tint in enumerate(paints):
            f = self.site(118.5 + 8.25 * i, 11.65)
            c, trim, edge = lin(tint), lin(trims[i]), lin(edges[i])
            h = 11.85 if not i else 9.25 + 0.15 * (i % 3)
            art.box(f(0, 4.6, -4), (8.08, 9.2, h + 4), f.yaw, c)
            art.box(f(0, -0.04, -1), (8.05, 0.1, 3.03), f.yaw, edge)
            pane(art, f, -1.55, -0.13, 0.14, 4.06, 1.9, trim)
            for z in range(5):
                pane(art, f, -1.55, -0.14, 0.4 + 0.34 * z, 3.9, 0.033, edge)
            for z in range(12):
                pane(art, f, 0, -0.013, 2.4 + z * 0.54, 8.01, 0.018, edge)
            # Upper sash extends over the garage and returns at 45 degrees.
            for level in range(2):
                z = 2.22 + level * (h - 2.22) / 2
                ch = (h - 2.22) / 2
                art.box(f(-1.42, -0.58, z), (4.44, 1.21, 0.22), f.yaw, trim)
                for x, y, w, a in (
                    (-3.18, -0.54, 1.45, -math.pi / 4),
                    (-1.42, -1.05, 2.53, 0),
                    (0.34, -0.54, 1.45, math.pi / 4),
                ):
                    wall = f.shift(x, y, z, a)
                    pane(art, wall, 0, 0, 0, w, ch, c)
                    pane(art, wall, 0, -0.03, 0.6, w - 0.13, ch - 1, trim)
                    pane(
                        art,
                        wall,
                        0,
                        -0.049,
                        0.72,
                        w - 0.38,
                        ch - 1.28,
                        GLASS if (i + level) % 4 else lin(0xAF8871),
                    )
                    for s in (-1, 1):
                        art.box(
                            wall(s * (w / 2 - 0.04), -0.04, 0.04),
                            (0.11, 0.16, ch),
                            wall.yaw,
                            trim,
                        )
                    pane(art, wall, 0, -0.09, ch * 0.51, w, 0.073, trim)
                    pane(art, wall, 0, -0.09, 0.71, 0.064, ch - 1.27, trim)
                    pane(art, wall, 0, -0.09, ch - 0.65, w, 0.075, edge)
                    art.box(wall(0, -0.08, 0.49), (w, 0.18, 0.12), wall.yaw, trim)
                if level:
                    pane(art, f, 2.38, -0.05, z + 0.37, 2.5, ch - 1, trim)
                    pane(art, f, 2.38, -0.07, z + 0.54, 2.15, ch - 1.3, GLASS)
                    pane(art, f, 2.38, -0.1, z + 0.54, 0.13, ch - 1.29, trim)
            art.box(f(2.4, -0.64, 5.36), (2.92, 1.55, 0.23), f.yaw, trim)
            for j in range(12):
                art.box(
                    f(1.13 + 0.23 * j, -1.34, 5.56), (0.066, 0.086, 0.88), f.yaw, trim
                )
            art.box(f(2.39, -1.35, 6.37), (2.8, 0.18, 0.09), f.yaw, edge)
            pane(art, f, 2.38, -0.049, 2.15, 2, 2.98, trim)
            pane(art, f, 2.38, -0.07, 2.15, 1.68, 2.77, edge)
            for sign in (-1, 1):
                art.box(
                    f(2.38 + sign * 1.19, -1.1, 2.17), (0.16, 0.19, 3.28), f.yaw, trim
                )
                pane(art, f, 2.38 + sign * 0.38, -0.091, 3.27, 0.53, 1.38, GLASS)
                rail(art, f(2.38 + sign, -3.43, 0.31), f(2.38 + sign, -0.32, 2.25), 7)
            for j in range(11):
                art.box(
                    f(2.38, -3.42 + 0.303 * j, 0.06),
                    (2, 0.315, 0.35 + j * 0.18),
                    f.yaw,
                    STONE,
                )
            for j in range(17):
                art.box(
                    f(-3.78 + j * 0.465, -0.19, h - 0.35),
                    (0.23, 0.39, 0.28),
                    f.yaw,
                    trim,
                )
            art.box(f(0, -0.15, h - 0.12), (8.31, 1.9, 0.28), f.yaw, trim)
            art.roof(f(0, 4, h + 0.08), 10, 7.65, 3.7, f.yaw + math.pi / 2, IRON)
            for inset, t in ((0, trim), (0.37, edge), (0.7, c)):
                y = -1.36 - 0.015 * inset
                face(
                    art,
                    (
                        f(-4 + inset, y, h + 0.11),
                        f(4 - inset, y, h + 0.11),
                        f(0, y, h + 3.96 - inset),
                    ),
                    t,
                )
            for sign in (-1, 1):
                beam(
                    art, f(sign * 4.06, -1.42, h + 0.17), f(0, -1.42, h + 4), 0.21, trim
                )
                beam(
                    art,
                    f(sign * 3.61, -1.46, h + 0.21),
                    f(0, -1.46, h + 3.61),
                    0.082,
                    trim,
                )
            pane(art, f, 0, -1.42, h + 0.3, 1.71, 1.86, trim)
            pane(art, f, 0, -1.45, h + 0.51, 1.34, 1.37, GLASS)
            pane(art, f, 0, -1.48, h + 1.36, 1.42, 0.12, trim)
            for j in range(11):
                t = j * math.pi / 10
                beam(
                    art,
                    f(0, -1.45, h + 2.28),
                    f(0.83 * math.cos(t), -1.45, h + 2.28 + 0.78 * math.sin(t)),
                    0.062,
                    GOLD,
                )
            art.tube(f(0, -1.42, h + 3.86), 0.12, 0.025, 0.83, trim, trim, 8)
            art.box(f(2.55, 4.3, h), (0.75, 0.87, 3.38), f.yaw, edge)
            art.box(f(2.55, 4.3, h + 3.34), (0.93, 1.04, 0.31), f.yaw, trim)
            if i == 0:
                corner = f.shift(-3.1, 1.4)
                art.tube(corner(), 2.28, 2.28, h + 1.75, c, c, 8)
                for z in (2.16, 5.4, 8.58, 11.8, 13.37):
                    art.tube(corner(0, 0, z), 2.43, 2.45, 0.25, trim, trim, 8, trim)
                for j in range(8):
                    a = math.pi * (j + 0.5) / 4
                    side = corner.shift(
                        2.115 * math.cos(a), 2.115 * math.sin(a), 0, a + math.pi / 2
                    )
                    for z in (2.48, 5.73, 8.91):
                        pane(art, side, 0, -0.03, z, 1.58, 2.38, trim)
                        pane(art, side, 0, -0.06, z + 0.13, 1.27, 2.09, GLASS)
                        pane(art, side, 0, -0.08, z + 1.15, 1.3, 0.07, trim)
                art.tube(corner(0, 0, 13.6), 2.67, 0.11, 5.11, IRON, GLASS, 8)
                art.tube(corner(0, 0, 18.6), 0.15, 0.021, 1.39, GOLD, GOLD, 8)
            if i % 2:
                self.garden(f.shift(-3.4, -2.31, 0.24), 0.65)
            if i in (0, 3, 6):
                tree(art, f.shift(-2.64, -3.99, 0.23), 0.67 + 0.035 * i)
            art.box(f(0, -1.5, -4.02), (8.28, 3.11, 4.17), f.yaw, lin(0x909B5B))
            for s in (-1, 1):
                art.box(f(s * 4.038, -1.78, 0.141), (0.129, 3.32, 0.54), f.yaw, IVORY)
            # Trim at the edge of each shallow raised front garden.
            rail(art, f(-3.82, -3.18, 0.193), f(0.92, -3.18, 0.19), 8)
            for j in range(5):
                leafy(
                    art, f(-3.25 + j * 0.809, -2.21, 0.218), 0.54, 0.99, LEAF, HEDGE, 5
                )
        # The park side leaves the skyline visible above a rising lawn.
        for d in range(40, 201, 8):
            a, b = self.site(d), self.site(d + 8)
            art.face(
                (a(0, -52, 6.1), b(0, -52, 6.1), b(0, -8, 0.19), a(0, -8, 0.19)),
                (HEDGE, HEDGE, LEAF, LEAF),
            )
        for d in range(50, 197, 18):
            f = self.site(d, -12)
            tree(art, f.shift(-4, -5, 1.13), 1.1 + 0.14 * (d % 4))
            tree(art, f.shift(2, -14, 2.53), 1.74, True, True)
            fpath = f.shift(0, 2.34, 0.51)
            art.box(fpath(0, 0, -0.74), (18.09, 1.85, 0.755), f.yaw, lin(0xD1BE9B))
            for j in range(3):
                leafy(art, f(-3 + j * 1.15, -1.29, 1.03), 0.83, 1.13, LEAF, HEDGE, 6)
                self.garden(f.shift(-3.46 + j * 1.14, -0.886, 1.33), 0.76)
            for j in range(5):
                art.box(f(0, 0.081 * j, 1.2), (2.72, 0.075, 0.078), f.yaw, BARK)
                art.box(f(0, -0.09, 1.3 + j * 0.1), (2.72, 0.09, 0.08), f.yaw, BARK)
            for s in (-0.96, 0.96):
                art.box(f(s, 0, 0.51), (0.115, 0.41, 0.72), f.yaw, IRON)
                art.box(f(s, -0.1, 1.2), (0.1, 0.085, 0.65), f.yaw, IRON)

    def powell(self):
        art = self.art
        brick = lin(0x994E3F)
        # A block of tall brick arches, a dark blue awning and a line of flags.
        f = self.site(1398, -10).shift(0, 0, 0, math.pi)
        art.box(f(0, 7, -3), (26, 14, 16.8), f.yaw, brick)
        for z in (4.4, 13.55, 13.9):
            art.box(f(0, 7, z), (26.62, 14.92, 0.2), f.yaw, STONE)
        for plane, count in ((f, 8), (f.shift(13, 7, 0, math.pi / 2), 4)):
            for j in range(count):
                x = (j - (count - 1) * 0.5) * 3
                for level in range(3):
                    z = 1.25 + 4.03 * level
                    pane(art, plane, x, -0.06, z, 1.62, 2.28, GLASS)
                    pane(art, plane, x, -0.07, z, 0.075, 2.24, IRON)
                    for q in range(6):
                        a, b = q * math.pi / 6, (q + 1) * math.pi / 6
                        left = plane(
                            x + 0.82 * math.cos(a), -0.06, z + 2.28 + 0.82 * math.sin(a)
                        )
                        right = plane(
                            x + 0.82 * math.cos(b), -0.06, z + 2.28 + 0.82 * math.sin(b)
                        )
                        face(art, (plane(x, -0.06, z + 2.28), left, right), GLASS)
                        beam(art, left, right, 0.11, STONE)
                beam(art, plane(x, 0, 4.31), plane(x, -2.12, 6.11), 0.046, IVORY)
                # A light stone sill, slender mullions and cloth visible from both directions.
                for level in range(3):
                    z = 1.25 + 4.03 * level
                    art.box(
                        plane(x, -0.156, z - 0.14),
                        (1.96, 0.371, 0.149),
                        plane.yaw,
                        STONE,
                    )
                    for y in (z + 1.25, z + 2.22):
                        art.box(
                            plane(x, -0.078, y),
                            (1.63, 0.083, 0.073),
                            plane.yaw,
                            lin(0x8F9A8E),
                        )
                    for dx in (-0.82, 0.82):
                        art.box(
                            plane(x + dx, -0.084, z),
                            (0.082, 0.136, 2.23),
                            plane.yaw,
                            STONE,
                        )
                cloth = (
                    plane(x, -2.11, 6.11),
                    plane(x, -1.49, 5.58),
                    plane(x + 0.16, -1.74, 4.77),
                    plane(x + 0.22, -2.23, 5.42),
                )
                face(art, cloth, (brick, GOLD, GLASS, IVORY)[j % 4])
                face(art, cloth[::-1], (brick, GOLD, GLASS, IVORY)[j % 4])
            art.box(plane(0, -1.31, 3.38), (6.02, 2.86, 0.67), plane.yaw, lin(0x173A62))
        # Planting tubs and a striped awning extend from the club's recessed entrance.
        for sign in (-1, 1):
            p = f.shift(sign * 3.18, -1.76)
            art.box(p(), (1.16, 1.06, 0.97), p.yaw, lin(0x584E42))
            leafy(art, p(0, 0, 0.92), 0.84, 1.46, LEAF, HEDGE)
            art.box(f(5.31 * sign, -0.22, -1), (0.31, 0.52, 14.48), f.yaw, STONE)
        for i in range(5):
            x = (i - 2) * 1.03
            pane(art, f, x, -0.331, 0, 0.74, 3.34, GLASS)
            art.box(f(x - 0.47, -0.31, 0.11), (0.097, 0.31, 3.51), f.yaw, IVORY)
            art.box(f(x, -2.79, 3.43), (0.45, 0.12, 0.51), f.yaw, lin(0x44537A))
        for i, d in enumerate(range(1272, 1475, 24)):
            for side in (-1, 1):
                if d == 1392 and side == 1:
                    continue
                p = self.site(d, 7.48 * side)
                art.tube(p(), 0.145, 0.079, 5.64, IRON, IRON, 8)
                art.tube(p(), 0.26, 0.16, 0.8, IRON, IRON, 8)
                art.box(p(0, 0, 5.28), (0.16, 1.14, 0.145), p.yaw, IRON)
                for y in (-0.52, 0.52):
                    art.tube(p(0, y, 4.91), 0.052, 0.16, 1.04, IRON, IRON, 8, IRON)
                    art.tube(p(0, y, 5.95), 0.19, 0.3, 0.35, IVORY, IVORY, 8)
                    art.tube(p(0, y, 6.3), 0.3, 0.2, 0.32, IVORY, IVORY, 8, IVORY)
                    art.tube(p(0, y, 6.6), 0.32, 0.07, 0.23, IRON, IRON, 8, IRON)
                art.tube(p(0, 0, 5.45), 0.23, 0.04, 0.54, GOLD, GOLD, 6)
                if i % 3 == 1:
                    self.garden(p.shift(0, 0, 2.94), 0.56)
        # Modern octagonal signal station, with a painted dark-green waist,
        # brass mullions and a copper roof that can be read against the sky.
        hut = self.site(1391, 7.57)
        green = lin(0x185441)
        roof = lin(0xBA7046)
        for z, a, b, h, c in (
            (0, 1.88, 1.77, 0.49, IRON),
            (0.49, 1.46, 1.47, 1.76, green),
            (2.25, 1.51, 1.51, 0.17, IVORY),
            (2.42, 1.38, 1.38, 1.68, GLASS),
            (4.1, 1.62, 1.67, 0.29, green),
            (4.39, 1.95, 0.25, 2.17, roof),
            (6.56, 0.26, 0.11, 0.52, GOLD),
            (7.08, 0.17, 0.04, 0.53, green),
        ):
            art.tube(hut(0, 0, z), a, b, h, c, c, 8, c)
        for j in range(8):
            a = math.pi * j / 4
            x, y = math.cos(a), math.sin(a)
            art.box(hut(1.45 * x, 1.45 * y, 0.43), (0.119, 0.11, 3.88), a, GOLD)
            beam(
                art,
                hut(1.99 * x, 1.99 * y, 4.37),
                hut(0.24 * x, 0.24 * y, 6.61),
                0.086,
                IRON,
            )
            b = a + math.pi / 4
            beam(
                art,
                hut(2 * x, 2 * y, 1.27),
                hut(2 * math.cos(b), 2 * math.sin(b), 1.27),
                0.083,
                IRON,
            )
            art.box(hut(2 * x, 2 * y, 0.21), (0.098, 0.096, 1.08), a, IRON)
        f = self.site(1387, 6.84).shift(0, 0, 0, -math.pi / 2)
        self.street_name(f, 4)
        self.label(f.shift(0, -0.093, 1.86), 6, 1.4, 0.71)

    def filbert(self):
        art = self.art
        for sign in (-1, 1):
            for j in range(200):
                at = self.site(2740 + j * 0.6, sign * 7.43)
                art.box(
                    at(0, 0, 0.09),
                    (0.613, 1.25, 0.265),
                    at.yaw,
                    lin(0xCBC2AF) if j % 2 else STONE,
                )
            for d in range(2740, 2860, 6):
                rail(
                    art,
                    self.site(d, sign * 7.96)(0, 0, 0.24),
                    self.site(d + 6, sign * 7.96)(0, 0, 0.24),
                    3,
                )
                if sign == 1:
                    f = self.site(d, 9.41)
                    for j in range(3):
                        leafy(
                            art,
                            f(2 * j, 0, j * 0.63 - 0.22),
                            1.41,
                            1.85 + j * 0.54,
                            (LEAF, HEDGE, HEDGE)[j],
                            HEDGE,
                        )
                    if d % 18 == 4:
                        tree(art, f.shift(0, 2), 1.55)
            for i, d in enumerate(range(2747, 2862, 11)):
                f = self.site(d, sign * 11.87).shift(
                    0, 0, 0, 0 if sign > 0 else math.pi
                )
                if i % 3 == 0:
                    # Gabled shingle houses alternate with cream stucco and fire escapes.
                    pine = lin(0x405652)
                    accent = lin(0x91B3C1)
                    art.box(f(0, 4, -4), (10.71, 8, 14), f.yaw, pine)
                    art.roof(f(0, 4, 10), 8.3, 10.78, 2.91, f.yaw + math.pi / 2, IRON)
                    pane(art, f, 0, -0.06, -0.6, 5.1, 3.56, lin(0x33443E))
                    for j in range(18):
                        pane(art, f, 0, -0.019, 3 + j * 0.38, 10.7, 0.036, IRON)
                    for z in (3.7, 6.98):
                        pane(art, f, 0, -0.055, z, 4.53, 2.34, accent)
                        pane(art, f, 0, -0.078, z + 0.18, 4.13, 1.98, GLASS)
                        for x in (-1.21, 0, 1.21):
                            pane(art, f, x, -0.116, z + 0.11, 0.12, 1.99, accent)
                        pane(art, f, 0, -0.116, z + 1.46, 4.46, 0.095, accent)
                    for x in (-3.62, 3.62):
                        pane(art, f, x, -0.071, 6.92, 1.54, 2.17, accent)
                        pane(art, f, x, -0.093, 7.07, 1.26, 1.89, GLASS)
                    for x in (-5.46, 5.46):
                        beam(art, f(x, -0.64, 10), f(0, -0.64, 13), 0.18, accent)
                elif i % 3 == 1:
                    self.lot(f, 10.46, 13.2, 3, True)
                    for z in (3.5, 7.31, 11.11):
                        art.box(f(0, -1.69, z), (4.77, 1.72, 0.14), f.yaw, IRON)
                        rail(art, f(-2.33, -2.52, z), f(2.33, -2.52, z), 14)
                        for x in (-1.62, 1.62):
                            beam(
                                art,
                                f(x, -2.46, z - 0.18),
                                f(x, -0.11, z - 0.18),
                                0.156,
                                IRON,
                            )
                            beam(
                                art,
                                f(x, -2.46, z - 0.18),
                                f(x, -0.11, z - 1.36),
                                0.116,
                                IRON,
                            )
                        if z > 11:
                            continue
                        for y in (-1.83, -2.42):
                            beam(art, f(-1.47, y, z), f(1.51, y, z + 3.84), 0.09, IRON)
                        for j in range(12):
                            art.box(
                                f(-1.47 + j * 0.25, -2.13, z + 0.32 * j),
                                (0.29, 0.72, 0.075),
                                f.yaw,
                                IRON,
                            )
                else:
                    self.lot(f, 10.7, 10.15, i % 2, True)
        self.street_name(self.site(2828, 6.53).shift(0, 0, 0.17, -math.pi / 2), 0)
        for j, d in enumerate(range(2747, 2858, 3)):
            if j % 8 not in (1, 3, 6):
                parked_car(art, self.site(d, -3.79), j, True)
        power_line(art, [self.site(d, -6.42) for d in range(2736, 2882, 32)])
        for d in (2778, 2818, 2858):
            a, b = self.site(d, -7), self.site(d + 6, 8)
            wire(art, a(0, 0, 8.5), b(0, 0, 7.4), 0.7)


def parked_car(art, f, i, cross=False, slope=0):
    """The four tyre contact points are on the same incline as the body."""
    tint = lin(
        (0x8A3330, 0xD7D5C5, 0x305575, 0x949C98, 0x404249, 0xC29656, 0x5D786E)[i % 7]
    )
    if cross:
        slope = 0.315

    def at(u, v, z):
        x, y = (v, -u) if cross else (u, v)
        return f(x, y, z + 0.104 + slope * x)

    def ring(z, hx, hy, dx=0):
        return [
            at(dx + x * hx, y * hy, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    def belt(low, high, c):
        for j in range(4):
            n = (j + 1) % 4
            face(art, (low[j], low[n], high[n], high[j]), c)

    van = i % 4 == 1
    base = ring(0.19, 2.04, 0.887)
    hood = ring(0.75, 2.11, 0.92)
    waist = ring(0.87, 2.03, 0.864)
    top = ring(1.66 if van else 1.43, 1.34 if van else 1.04, 0.753, -0.23)
    belt(base, hood, tint)
    belt(hood, waist, tint)
    face(art, waist, tint)
    belt(ring(0.86, 1.62, 0.84, -0.16), top, GLASS)
    face(art, top, tint)
    belt(
        ring((1.66 if van else 1.43) - 0.044, 1.367 if van else 1.073, 0.778, -0.23),
        top,
        tint,
    )
    if cross:
        # The side glass wraps to the tail lamps. Keep the chrome and
        # registration clear of the body on this unusually steep crossfall.
        for s in (-1, 1):
            for x1, x2 in (
                (-1.786, -1.561 if van else -1.28),
                (1.47, 1.127 if van else 0.822),
            ):
                beam(
                    art,
                    at(x1, s * 0.846, 0.873),
                    at(x2, s * 0.76, 1.66 if van else 1.43),
                    0.093,
                    tint,
                )
            beam(
                art,
                at(-1.84, s * 0.889, 0.824),
                at(1.74, s * 0.889, 0.824),
                0.044,
                STONE,
            )
            beam(
                art, at(-1.73, s * 0.94, 0.286), at(1.76, s * 0.94, 0.286), 0.094, IRON
            )
            for x in (-0.71, 0.815):
                beam(
                    art,
                    at(x, s * 0.94, 0.752),
                    at(x + 0.122, s * 0.94, 0.752),
                    0.049,
                    STONE,
                )
            art.box(at(0.795, s * 0.964, 0.884), (0.14, 0.24, 0.147), f.yaw, tint)
    for sign in (-1, 1):
        x = sign * 2.126
        lamps = IVORY if sign > 0 else lin(0xFF4130)
        for side in (-1, 1):

            def patch(x, y, z, w, h, c, sign=sign):
                a, b = y - sign * w / 2, y + sign * w / 2
                face(
                    art, (at(x, a, z), at(x, b, z), at(x, b, z + h), at(x, a, z + h)), c
                )

            patch(x, side * 0.59, 0.538, 0.43, 0.178, lamps)
            if side == 1:
                patch(x, 0, 0.298, 1.75, 0.118, IRON)
                patch(x, 0, 0.45, 0.493, 0.138, IVORY)
            beam(
                art,
                at(-0.14, side * 0.864, 0.82),
                at(-0.14, side * 0.766, 1.43),
                0.083,
                IRON,
            )
            yaw = f.yaw + (-math.pi / 2 if cross else 0) + (0.36 if sign > 0 else 0)
            if cross:
                tyre = Frame(at(sign * 1.38, side * 0.856, 0.334), yaw)

                def circle(v, r, tyre=tyre):
                    return [
                        tyre(
                            r * math.cos(j * math.pi / 6),
                            v,
                            r * math.sin(j * math.pi / 6),
                        )
                        for j in range(12)
                    ]

                inside = circle(-0.13, 0.334)
                outside = circle(0.13, 0.334)
                for j in range(12):
                    face(
                        art,
                        (inside[j - 1], inside[j], outside[j], outside[j - 1]),
                        SHADOW,
                    )
                face(art, outside if side < 0 else outside[::-1], SHADOW)
                hub = circle(side * 0.134, 0.194)
                face(art, hub if side < 0 else hub[::-1], STONE)
                boss = circle(side * 0.139, 0.071)
                face(art, boss if side < 0 else boss[::-1], IRON)
            else:
                art.box(
                    at(sign * 1.38, side * 0.837, 0.017), (0.58, 0.182, 0.56), yaw, IRON
                )
    face(art, ring(0.009, 2.097, 0.925), SHADOW)


def tudor(art, f):
    blue = lin(0x98BBD3)
    art.box(f(0, 6, -4), (11.91, 12, 19.43), f.yaw, blue)
    for x in (-5.92, -3.12, 0, 3.12, 5.92):
        art.box(f(x, -0.09, 0), (0.17, 0.18, 15.57), f.yaw, IRON)
    for z in (3.64, 7.74, 11.74, 15.47):
        art.box(f(0, 0, z), (12.2, 0.47, 0.21), f.yaw, IRON)
    for x in (-4.56, -1.53, 1.53, 4.56):
        for sign in (-1, 1):
            beam(
                art,
                f(x - 1.41 * sign, -0.11, 11.77),
                f(x + 1.41 * sign, -0.11, 13.01),
                0.12,
                IRON,
            )
            beam(art, f(x, -0.11, 3.68), f(x + 1.41 * sign, -0.11, 5.48), 0.12, IRON)
        for z in (5.4, 8.43, 13.31):
            pane(art, f, x, -0.14, z, 2.52, 1.91, IVORY)
            pane(art, f, x, -0.17, z + 0.13, 2.29, 1.66, GLASS)
            pane(art, f, x, -0.21, z + 0.88, 2.32, 0.1, IVORY)
            for dx in (-0.57, 0, 0.57):
                pane(art, f, x + dx, -0.21, z + 0.11, 0.072, 1.7, IVORY)
    pane(art, f, 0, -0.22, 0.22, 5.28, 3.35, IVORY)
    rail(art, f(-6, 0, 15.56), f(6, 0, 15.56), 17)
    for u in (-5.9, -3.12, 3.12, 5.9):
        art.box(f(u, -0.212, 0), (0.34, 0.46, 3.88), f.yaw, lin(0x395369))
    for j in range(5):
        pane(art, f, 0, -0.232, 0.46 + 0.528 * j, 4.95, 0.047, STONE)
    for z in (2.86, 3.44):
        pane(art, f, 0, -0.233, z, 5.16, 0.09, IRON)
    pink = lin(0xDC387C)
    for i in range(24):
        z = 1 + i * 0.58
        x = -4.89 + 0.74 * math.sin(i * 0.37)
        leafy(art, f(x, -0.68, z), 1.27, 1.66, HEDGE, SHADOW)
        if i > 3:
            leafy(art, f(x, -1.13, z + 0.19), 0.93, 1.33, pink, HEDGE, 6)


def lombard(b):
    art = b.art

    # The crooked street oscillates about a fixed street grid. Keep the
    # houses and flights of steps on its outside edges, never on the bends.
    def grid(x, side, z):
        c, s = math.cos(0.14), math.sin(0.14)
        return Frame((c * x - s * side, s * x + c * side, z), 0.14)

    for sign in (-1, 1):
        y = -30.45 + 29.5 * sign
        for i in range(20):
            x = 3226 + 13 * i
            z = 87.2 - (x - 3220) * 0.086
            f = grid(x, y, z).shift(0, 0, 0, 0 if sign > 0 else math.pi)
            if (sign, i) in ((1, 11), (-1, 10)):
                tudor(art, f)
            else:
                b.lot(f, 12.26, 10.9 + 2.1 * (i % 3), (i + sign) % 4, True)
            if i % 2:
                tree(art, f.shift(2.44, -2.18), 1.15)
            # Linear flights beside the sinuous road with two curved rails.
            for j in range(7):
                step = grid(x - 5.55 + 1.857 * j, y - 4 * sign, z + 0.61 - 0.16 * j)
                art.box(step(0, 0, -3), (1.87, 2.58, 3.07), step.yaw, STONE)
            for off in (3.17, 5.14):
                rail(
                    art,
                    grid(x - 6.5, y - off * sign, z + 0.69)(),
                    grid(x + 6.5, y - off * sign, z - 0.43)(),
                    4,
                )
    for side in (-1, 1):
        for d in range(6540, 6968, 2):
            # Sweep walls and hedge along the same interpolated edge as the road.
            def p(s, y, z, side=side):
                return b.k.road.pos(s, side * y, z)

            for inner, outer, lo, hi, tint in (
                (3.58, 3.98, -2, 0.47, STONE),
                (3.96, 4.59, 0.4, 0.94, HEDGE),
            ):
                a, c = p(d, inner, hi), p(d + 2, inner, hi)
                q, r = p(d + 2, outer, hi), p(d, outer, hi)
                lower, other = p(d, inner, lo), p(d + 2, inner, lo)
                if side > 0:
                    face(art, (lower, other, c, a), tint)
                    face(art, (a, c, q, r), tint)
                else:
                    face(art, (other, lower, a, c), tint)
                    face(art, (c, a, r, q), tint)
            if d % 6 == 0:
                at = b.site(d, 6.91 * side)
                leafy(art, at(0, 0, -1.43), 2.226, 2.72, HEDGE, LEAF)
                b.garden(at.shift(0, 0, 0.68), 0.86)
            if (d // 2) % 2 == 0:
                f = b.site(d, 5.61 * side)
                leafy(art, f(0, 0, 0.22), 1.74, 1.63, LEAF, HEDGE, 7)
                b.garden(f.shift(0.32, -0.35 * side, 0.64), 1.17 + 0.17 * math.sin(d))
                for j in range(4):
                    a = d * 0.31 + 1.31 * j
                    head = (0xFAE7D1, 0xCC82A7, 0xF198B8, 0xCC8EB4, 0xB0A0D6)[
                        (j + d) % 5
                    ]
                    leafy(
                        art,
                        f(
                            1.02 * math.cos(a),
                            1.04 * math.sin(a),
                            1.43 + 0.16 * math.cos(a * 3),
                        ),
                        0.196,
                        0.276,
                        lin(head),
                        LEAF,
                        5,
                    )
                if d % 24 == 0:
                    b.garden(f.shift(1.78, 0.98 * side, 0.41), 1.56)
    b.street_name(b.site(6555, 4.13).shift(0, 0, 0, -math.pi / 2), 1)
