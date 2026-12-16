"""Loire Valley architecture. Distances are metres along the lane, offsets positive toward the river."""

import math

from iten_landmarks import picture
from worldkit import lin

STONE = lin(0xE8DABE)
CHALK = lin(0xFFF2D2)
SHADE = lin(0xAD9987)
SLATE = lin(0x364357)
LEAD = lin(0x617384)
IRON = lin(0x26313C)
TURF = lin(0x839957)
COPPER = lin(0xAC8651)


def canopy(art, base, width, height, seed, light=0x839D55, sides=7):
    """Make an irregular crown. A deep undercut and overlapping shoulders catch the light."""
    x, y, z = base
    rings = []
    for radius, rise in ((0.46, 0), (1, 0.39), (0.79, 0.78)):
        ring = []
        for j in range(sides):
            a = seed + math.tau * (j + rise * 0.43) / sides
            r = width * radius * (1 + 0.19 * math.cos(a * 3 + seed))
            ring.append(
                (x + r * math.cos(a), y + r * math.sin(a), z + height * (rise + 0.083 * math.sin(5 * a)))
            )
        rings.append(ring)
    low, mid, high = lin(0x294831), lin(0x496D42), lin(light)
    for i in range(sides):
        for n, (a, b) in enumerate(((low, mid), (mid, high))):
            left, right = rings[n], rings[n + 1]
            art.face([left[i - 1], left[i], right[i], right[i - 1]], (a, a, b, b))
        art.face([rings[-1][i - 1], rings[-1][i], (x, y, z + height)], (high, high, lin(0x98AC60)))
        art.face([rings[0][i], rings[0][i - 1], (x, y, z)], (low, low, low))


def location(k, d, off, z, turn=0):
    x, y, _ = k.road.pos(d, off)
    h = k.s[k.road.index(d)]["h"] + turn
    c, s = math.cos(h), math.sin(h)

    def at(u, v, w=0):
        return (x + u * c - v * s, y + u * s + v * c, z + w)

    return at, h


def elevation(mesh, at, u0, u1, v, base, height, tile):
    u, w = tile
    picture(
        mesh,
        (at(u0, v, base), at(u1, v, base), at(u1, v, base + height), at(u0, v, base + height)),
        ((u + 0.004, w + 0.004), (u + 0.496, w + 0.004), (u + 0.496, w + 0.496), (u + 0.004, w + 0.496)),
    )


class Mason:
    """Local frame for relief work on a château or a quay."""

    def __init__(self, k, art, facades, d, off, z, turn):
        self.at, self.h = location(k, d, off, z, turn)
        self.art = art
        self.windows = facades

    def block(self, x, y, z, width, depth, height, colour=STONE, rotation=0):
        self.art.box(self.at(x, y, z), (width, depth, height), self.h + rotation, colour)

    def round(self, x, y, z, base, top, rise, colour, highlight=None, n=16):
        self.art.tube(self.at(x, y, z), base, top, rise, colour, highlight or colour, n, highlight or colour)

    def polygon(self, points, colour):
        self.art.face([self.at(*p) for p in points], (colour,) * len(points))

    def roof(self, x, y, z, width, depth, rise):
        """Hipped slate roof with a metal ridge and projecting eaves."""
        a, b = width / 2 + 0.28, depth / 2 + 0.28
        end = max(0.16, a - min(a * 0.78, b * 0.76))
        for s in (-1, 1):
            # Face both slopes and the returns away from the ridge for backface culling.
            self.polygon(
                [(x - a, y + s * b, z), (x + a, y + s * b, z), (x + end, y, z + rise), (x - end, y, z + rise)][
                    ::-s
                ],
                SLATE if s < 0 else LEAD,
            )
            self.polygon([(x + s * a, y - b, z), (x + s * a, y + b, z), (x + s * end, y, z + rise)][::s], IRON)
        self.block(x, y, z + rise - 0.07, 2 * end + 0.12, 0.2, 0.18, LEAD)
        self.block(x, y, z - 0.23, width + 0.56, depth + 0.56, 0.26, IRON)

    def wing(self, x, y, z, width, depth, height, rise, bays, front, tile=(0, 0.5)):
        self.block(x, y, z, width, depth, height)
        self.roof(x, y, z + height, width, depth, rise)
        self.block(x, y, z + height - 0.56, width + 0.4, depth + 0.4, 0.32, CHALK)
        self.block(x, y, z, width + 0.35, depth + 0.35, 0.65, SHADE)
        edge = y + front * depth / 2
        for j in range(bays):
            u = x - width / 2 + j * width / bays
            elevation(
                self.windows,
                self.at,
                u + 0.09,
                u + width / bays - 0.09,
                edge + front * 0.07,
                z + 0.64,
                height - 1.19,
                tile,
            )
            self.block(u, edge, z + 0.4, 0.29, 0.32, height - 0.86, CHALK)
        self.block(x, edge, z + height * 0.48, width, 0.45, 0.25, CHALK)
        # Return windows on the upstream end gable.
        for j in (-1, 0, 1):
            for level in (0.12, 0.57):
                w = z + level * height
                self.block(x - width / 2, y + j * depth * 0.28, w, 0.22, 1.15, height * 0.25, IRON)
                self.block(x - width / 2, y + j * depth * 0.28, w, 0.27, 0.12, height * 0.25, STONE)
                self.block(x - width / 2, y + j * depth * 0.28, w + height * 0.16, 0.26, 1.32, 0.12, STONE)

    def dormer(self, x, y, z, side=1, scale=1):
        s = scale
        self.block(x, y, z, 1.89 * s, 1.9 * s, 2.42 * s, CHALK)
        front = y + side * 0.96 * s
        self.block(x, front, z + 0.14 * s, 1.12 * s, 0.14, 1.9 * s, IRON)
        self.block(x, front, z + 0.14 * s, 0.10, 0.23, 1.92 * s, STONE)
        self.block(x, front, z + 1.31 * s, 1.22 * s, 0.23, 0.11, STONE)
        self.art.roof(self.at(x, y, z + 2.43 * s), 2 * s, 1.5 * s, 0.92 * s, self.h + math.pi / 2, SLATE)
        self.polygon(
            [
                (x - 1.12 * s, front, z + 2.43 * s),
                (x + 1.12 * s, front, z + 2.43 * s),
                (x, front, z + 3.43 * s),
            ],
            CHALK,
        )
        self.block(x, front, z + 2.53 * s, 0.4 * s, 0.16, 0.34 * s, IRON, math.pi / 4)
        self.round(x, front, z + 3.3 * s, 0.12, 0.03, 0.87 * s, LEAD, n=5)

    def tower(self, x, y, base, radius, top, spire, levels=3):
        r = radius
        self.round(x, y, base, r, r, top - base, SHADE, STONE, 20)
        for level in range(levels):
            z = base + (top - base) * (level + 0.23) / levels
            self.round(x, y, z - 0.72, r + 0.15, r + 0.15, 0.25, CHALK)
            for j in range(9):
                a = j * math.tau / 9
                p = x + r * math.cos(a)
                q = y + r * math.sin(a)
                width = min(1.64, r * 0.32)
                self.block(p, q, z - 0.16, 0.19, width + 0.31, 2.44, CHALK, a)
                self.block(p, q, z, 0.27, width, 2.06, IRON, a)
                self.block(p, q, z + 1.35, 0.33, width + 0.11, 0.12, STONE, a)
                self.block(p, q, z, 0.35, 0.13, 2.12, STONE, a)
                self.block(p, q, z - 0.19, 0.52, width + 0.52, 0.21, STONE, a)
                self.block(p, q, z + 2.21, 0.51, width + 0.49, 0.17, SHADE, a)
        for z, t, c in ((-0.88, 1.03, CHALK), (-0.64, 1.02, IRON), (-0.46, 1.06, STONE), (-0.18, 1.09, SLATE)):
            self.round(x, y, top + z, r * t, r * t, 0.21, c)
        if spire:
            self.round(x, y, top, r * 1.1, r * 0.91, spire * 0.13, IRON, SLATE, 20)
            self.round(x, y, top + spire * 0.13, r * 0.91, 0.17, spire * 0.87, SLATE, LEAD, 20)
            for j in range(6):
                a = j * math.tau / 6
                p, q = x + r * 0.94 * math.cos(a), y + r * 0.94 * math.sin(a)
                self.block(p, q, top + 0.23, 0.75, r * 0.36, 1.27, CHALK, a)
                self.block(p, q, top + 0.32, 0.78, r * 0.23, 0.95, IRON, a)
                self.round(p, q, top + 1.39, r * 0.23, 0.08, 1.18, SLATE, n=6)
            self.round(x, y, top + spire, 0.17, 0.04, 1.68, LEAD, n=6)
            self.round(x, y, top + spire + 1.3, 0.22, 0.16, 0.3, COPPER, n=6)
        else:
            self.round(x, y, top, r * 1.08, r * 1.08, 0.73, CHALK)


def chambord(k, art, facades, river, reflection):
    z = k.road.pos(2191)[2]
    m = Mason(k, art, facades, 2191, -49, z, -0.13)
    at = m.at
    m.block(0, 0, -2, 116, 32.4, 2.54, SHADE)
    m.block(0, 0, 0.49, 116.4, 32.7, 0.41, CHALK)
    m.wing(0, 0, 0.85, 27, 23, 18.3, 7.65, 3, 1)
    for s in (-1, 1):
        m.wing(33.5 * s, -1, 0.85, 36, 11, 9.6, 4.83, 4, 1)
        m.wing(49 * s, 0, 0.85, 10, 19, 14.1, 6.7, 1, 1)
        m.tower(53 * s, 8, 0.7, 4.7, 17.6, 9)
        for v in (-10, 10):
            m.tower(s * 13, v, 0.8, 5.25, 20.5, 10.2)
        for q in range(5):
            m.dormer(s * (19 + q * 5.35), 3.38, 10.28, scale=0.79)
        for y in (-6, 0, 6):
            m.block(s * 49, y, 18, 1.23, 1.6, 6.4)
            m.block(s * 49, y, 23.87, 1.49, 1.76, 0.55, IRON)
    # The double staircase emerges in the middle of a dense roofscape.
    for i in range(-3, 4):
        m.dormer(i * 2.98, 10.56, 18.91, scale=1.27 if not i else 1.0)
    for side in (-1, 1):
        for i in range(-4, 5):
            x = i * 2.28
            y = side * (3.7 + 1.1 * (i % 2))
            crown = 27.2 + 1.36 * ((i + side) % 3)
            m.block(x, y, 20, 1.4, 1.5, crown - 20)
            for v in (24.1, crown - 0.5):
                m.block(x, y, v, 1.54, 1.64, 0.36, IRON)
            for v in (25.4, crown - 1.25):
                m.block(x, y + 0.73, v, 0.55, 0.12, 0.53, SLATE, math.pi / 4)
            m.round(x, y, crown - 0.14, 0.52, 0.39, 1.55, CHALK, n=8)
            if i % 2:
                m.round(x, y, crown + 1.4, 0.43, 0.05, 1.66, IRON, n=6)
    m.round(0, 0, 24, 3.4, 3, 7.0, STONE, CHALK, 8)
    for i in range(8):
        a = i * math.pi / 4
        x, y = 3 * math.cos(a), 3 * math.sin(a)
        m.round(x, y, 27, 0.51, 0.38, 6.3, CHALK, n=7)
        m.round(x, y, 33, 0.46, 0.06, 2.45, SLATE, n=7)
        m.block(x, y, 28, 0.22, 1.13, 2.8, SLATE, a)
    for base, r, t, h, c in (
        (31, 3.18, 2.86, 0.45, IRON),
        (31.4, 2.85, 1.89, 2.6, STONE),
        (34, 2.16, 1.18, 1.86, SLATE),
        (35.8, 1.22, 1, 2.1, CHALK),
        (37.85, 1.26, 0.19, 2.21, SLATE),
        (40, 0.16, 0.1, 1.74, COPPER),
    ):
        m.round(0, 0, base, r, t, h, c, n=8)
    m.block(0, 0, 41.31, 1.57, 0.22, 0.21, COPPER)
    # An inset pool covers the cut in the terrain, including the far stone revetment.
    river.face(
        [at(u, v, -0.39) for u, v in [(-56, 15), (56, 15), (56, 25), (-56, 25)]],
        (lin(0x5C8580), lin(0x557C72), lin(0x99C3B5), lin(0x8EB3A8)),
    )
    for side in (-1, 1):
        m.block(56 * side, 20, -1.25, 1.0, 10, 0.99, SHADE)
    m.block(0, 25, -1.3, 112, 1, 1.54, STONE)
    m.block(0, 31.75, -1.48, 111, 13.1, 1.62, lin(0xD6C69F))
    for side in (-1, 1):
        for i in range(4):
            u = side * (8.4 + i * 13.09)
            m.block(u, 31.52, 0.15, 11.58, 9.65, 0.09, TURF)
            for j in range(24):
                a = j * math.tau / 24
                m.block(
                    u + 4.7 * math.sin(a), 31.6 + 3.8 * math.cos(a), 0.22, 1.35, 0.67, 0.54, lin(0x3D6436), -a
                )
            for q in (-1, 1):
                m.round(u + q * 1.8, 31.58, 0.22, 1.43, 1.28, 0.4, lin(0xAC5161), n=9)
                m.round(u + q * 1.8, 31.58, 0.62, 0.66, 0.25, 1.69, lin(0x455D2D), n=8)
    for j in range(-24, 25):
        depth = 5.55 + 2.8 * math.cos(j * 0.49)
        for dy, length, colour in ((0, depth, 0xA3A895), (depth, 1.2, 0x44585D)):
            reflection.face(
                [
                    at(j * 2.17 + x, 16.32 + dy + y, -0.335)
                    for x, y in ((-1, 0), (1, 0), (1, length), (-1, length))
                ],
                (lin(colour),) * 4,
            )


def chenonceau(k, art, facades, reflection, level):
    m = Mason(k, art, facades, 6639, 63, level, -0.73)
    at = m.at

    def mirror(vertices, tint):
        # Project only the riverside façade. Invert along the gallery normal.
        reflection.face(
            [at(u, v - max(0, z) * 1.37, 0.065) for u, v, z in vertices], (lin(tint),) * len(vertices)
        )

    for c in (-24, -12, 0, 12, 24):

        def curve(angle, v, r=0.0, c=c):
            return (c - (5.06 + r) * math.cos(angle), v, 0.49 + (3.85 + r) * math.sin(angle))

        for n in range(16):
            a = n * math.pi / 16
            b = (n + 1) * math.pi / 16
            for side in (-1, 1):
                v = side * 4.4
                p, q = curve(a, v), curve(b, v)
                face = [p, q, (q[0], v, 5.65), (p[0], v, 5.65)]
                m.polygon(face, STONE)
                if side < 0:
                    mirror(face, 0x9EA799)
                    # Projecting alternating voussoirs around the open soffit.
                    m.polygon(
                        [curve(a, -4.48), curve(b, -4.48), curve(b, -4.48, 0.53), curve(a, -4.48, 0.53)],
                        CHALK if n % 3 else SHADE,
                    )
            m.polygon([curve(a, -4.4), curve(a, 4.4), curve(b, 4.4), curve(b, -4.4)], lin(0x817466))
    for u in range(-30, 31, 12):
        m.block(u, 0, -0.45, 1.92, 8.87, 6.12)
        for s in (-1, 1):
            m.round(u, 4.4 * s, -0.45, 1.13, 0.84, 3.3, SHADE, STONE, 10)
            m.round(u, 4.4 * s, 2.84, 0.95, 0.10, 1.38, LEAD, n=10)
        mirror([(u - 0.99, -4.5, 0), (u + 0.99, -4.5, 0), (u + 0.99, -4.5, 6), (u - 0.99, -4.5, 6)], 0x84958C)
    m.wing(0, 0, 5.54, 62, 8.88, 7.56, 4.28, 6, -1, (0.5, 0.5))
    m.block(0, 0, 5.27, 62.55, 9.42, 0.37, CHALK)
    for j in range(9):
        m.dormer((j - 4) * 6.88, -3.56, 12.92, -1, 0.92)
    for u in (-18, -6, 6, 18):
        m.block(u, -4.76, 5.81, 1.98, 1.08, 6.98)
        for w in (6.41, 10.08):
            m.block(u, -5.33, w, 1.14, 0.12, 1.89, IRON)
            m.block(u, -5.37, w, 0.13, 0.12, 2, STONE)
        m.roof(u, -4.78, 12.85, 2.23, 1.13, 1.76)
    for i in range(30):
        x = -30 + i * 2
        for z0, z1, t in ((5.27, 12.78, 0xB2B6A2 if i % 2 else 0x929E93), (12.78, 16.8, 0x42646B)):
            mirror([(x, -4.49, z0), (x + 2, -4.49, z0), (x + 2, -4.49, z1), (x, -4.49, z1)], t)
    m.block(-41, 0, -0.72, 20, 20, 2.6, SHADE)
    m.block(-41, 0, 1.68, 20.5, 20.5, 0.45, CHALK)
    m.wing(-41, 0, 2, 18.5, 18.1, 14.85, 7.67, 2, -1)
    for u in (-49.4, -32.6):
        for v in (-8.07, 8.07):
            m.tower(u, v, 1.73, 1.96, 17.25, 5.51, 2)
    for u in (-46, -41, -36):
        m.dormer(u, -8.5, 16.5, -1, 1.14)
        m.block(u, -1.3, 21.6, 1.62, 1.43, 4.88)
        m.block(u, -1.3, 25.99, 1.83, 1.65, 0.39, SHADE)
    # Project the small chapel clear of the château.
    m.wing(-43, -11.12, 2.1, 5.82, 5.4, 10.5, 4.53, 1, -1)
    for u in (-45, -43, -41):
        m.block(u, -13.95, 5.24, 0.74, 0.22, 5.48, SLATE)
    m.round(-43, -11, 16.23, 0.67, 0.04, 5.58, LEAD, n=7)
    mirror([(-51, -10, 0), (-31, -10, 0), (-31, -10, 17), (-51, -10, 17)], 0x909F92)
    # Stone apron, detached Marques tower and the parterre on the north bank.
    m.block(-73, 0, -2, 45, 45, 3.89, SHADE)
    m.block(-73, 0, 1.72, 45.5, 45.5, 0.32, STONE)
    m.block(-73, 0, 2, 43, 43, 0.2, TURF)
    m.tower(-61, -12, 2.04, 4.36, 15.3, 7.96, 2)
    m.tower(-57.55, -14, 2.04, 1.42, 15.31, 4.76, 2)
    m.block(-71, 0, 2.15, 42, 3, 0.12, CHALK)
    for u in (-70, -84):
        for v in (-10, 10):
            m.block(u, v, 2.21, 11, 11, 0.44, lin(0x37603B))
            m.block(u, v, 2.63, 9.63, 9.63, 0.08, lin(0xB66365))
            m.block(u, v, 2.67, 6.31, 6.31, 0.28, TURF, math.pi / 4)
            m.round(u, v, 2.88, 1.14, 0.16, 3.4, lin(0x3D673C), n=8)
    m.block(36, 2, -0.72, 10, 14, 6.14, SHADE)
    m.block(36, 2, 5.3, 10.6, 14.5, 0.42, STONE)
    m.block(43, 6, -1.33, 7, 11, 6.42, SHADE)
    m.block(35.4, -3.68, 0, 8.2, 2.87, 5, SHADE)
    for i in range(8):
        m.block(31.5 + i * 1.12, -5.11, 0, 0.81, 0.21, 1.54 + (i % 3) * 0.46, lin(0x827461))
    for i in range(9):
        canopy(art, at(43 + 1.43 * i, 1 + i % 3, 4.93), 2.21, 4.17 + i % 4, i)


def clifftop(k, art, facades, d, off, chaumont, level):
    z = level + (20 if chaumont else 17.45)
    m = Mason(k, art, facades, d, off, z, -0.45 if chaumont else -0.58)
    garden = lin(0x506D3D)
    # The flanks of the promontory descend from a level stone terrace to the water.
    previous = None
    for i, (a, b, w) in enumerate(
        (
            (41, 15, 0),
            (42, 16, -2),
            (44, 17, -7),
            (56, 21, -13),
            (65, 24, level - z + 0.11),
            (68, 25, level - z - 1),
        )
    ):
        ring = []
        for j in range(44):
            t = j * math.tau / 44
            r = 1 + 0.042 * math.cos(t * 7) + 0.038 * math.sin(t * 3)
            ring.append((a * r * math.cos(t), b * r * math.sin(t), w))
        if previous:
            for j in range(44):
                tint = (STONE, STONE, SHADE, TURF, garden, SHADE)[i]
                m.polygon([previous[j - 1], ring[j - 1], ring[j], previous[j]], tint if j % 5 else garden)
        else:
            m.polygon(ring, TURF)
        previous = ring
    # Terraced street and quayside. The middle flight opens toward the river.
    foot = level - z
    m.block(0, -20, foot - 1, 92, 14, 3.26, SHADE)
    m.block(0, -20, foot + 2, 92.5, 14.54, 0.46, STONE)
    for side in (-1, 1):
        m.block(24.6 * side, -27.14, foot + 2.43, 42.9, 0.54, 0.37, CHALK)
        m.block(24.6 * side, -27.24, foot + 0.27, 43, 0.61, 0.34, lin(0x807364))
        for j in range(10):
            u = side * (4.1 + j * 4.56)
            m.block(u, -27.13, foot + 0.21, 0.36, 0.34, 2.21, SHADE)
            m.block(u, -26.52, foot + 2.37, 0.23, 0.23, 0.62, IRON)
            m.block(u, -26.52, foot + 2.92, 0.36, 0.32, 0.16, IRON)
    for j in range(12):
        m.block(0, -30.7 + j * 0.3, foot - 0.4, 6, 0.34, 0.59 + j * 0.2, CHALK)
    # A mix of houses, shops and the limestone arch under the château.
    for j in range(-6, 7):
        if j == 0:
            continue
        u = j * 6.89
        style = (j + int(chaumont)) % 5
        height = 4.32 + ((j * 7 + int(chaumont)) % 5) * 0.68
        y = -20 - 0.47 * (j % 3)
        street = foot + 2.43
        eave = street + height
        tint = (STONE, lin(0xEFB58B), CHALK, lin(0xCDBA9D), lin(0xE6D3AC))[style]
        m.block(u, y, street - 0.03, 6.78, 6.2, height, tint)
        m.roof(u, y, eave, 6.58, 6.15, 1.98 + 0.34 * style)
        front = y - 3.18
        if style in (0, 3):
            elevation(
                facades,
                m.at,
                u - 3.3,
                u + 3.3,
                front,
                street + 0.04,
                height - 0.24,
                (0, 0) if style == 0 else (0.5, 0.5),
            )
        else:
            shutters = (IRON, lin(0x485C62), lin(0x42644C), IRON, lin(0x853E2F))[style]
            for t in (-2.1, 0, 2.1):
                m.block(u + t, front, eave - 2.19, 1.06, 0.16, 1.53, IRON)
                for s in (-1, 1):
                    m.block(u + t + s * 0.79, front, eave - 2.19, 0.42, 0.19, 1.53, shutters)
                m.block(u + t, front, eave - 2.26, 1.28, 0.33, 0.15, CHALK)
                m.block(u + t, front, eave - 2.19, 0.09, 0.27, 1.6, STONE)
                m.block(u + t, front, street, 1.57, 0.23, 2.61, shutters)
                m.block(u + t, front - 0.11, street + 0.51, 1.29, 0.11, 1.87, IRON)
            m.block(u, front - 0.39, street + 2.69, 5.96, 0.91, 0.19, shutters)
            for i in range(-3, 4):
                m.block(u + i * 0.79, front - 0.39, street + 2.67, 0.32, 0.95, 0.23, CHALK)
        m.block(u + 2, y, eave + 0.86, 0.73, 0.8, 2.91, SHADE)
        m.block(u + 2, y, eave + 3.54, 0.79, 0.95, 0.29, lin(0x874830))
        for v in (-1.7, 1.7) if style % 2 else (0,):
            m.dormer(u + v, y - 2.49, eave - 0.08, -1, 0.54)
        if j % 3:
            m.block(u, -25.39, street, 0.29, 0.31, 2.94, SHADE)
            canopy(art, m.at(u, -25.39, street + 1.76), 1.65, 3.53, j)
        else:
            m.block(u, -26, street, 0.12, 0.12, 3.1, IRON)
            m.block(u, -26, street + 3.09, 0.5, 0.5, 0.68, CHALK)
            m.roof(u, -26, street + 3.78, 0.25, 0.25, 0.38)
    # Rampart returns, arrow slits, ivy and a longer side stair into the upper town.
    for j in range(-4, 5):
        u = j * 5.18
        m.block(u, -16.76, foot + 6.6, 5.29, 1.65, -foot - 6.3, SHADE)
        m.block(u, -16.93, -0.74, 5.38, 1.79, 0.83, STONE)
        m.block(u + 2.31, -17.82, foot + 6.33, 0.63, 0.76, -foot - 6.22, STONE)
        for q in (-1.3, 0, 1.3):
            m.block(u + q, -17.63, -3.38, 0.22, 0.16, 1.36, IRON)
        if j % 3 == 1:
            for p in range(6):
                drop = 2.2 + 3.09 * math.sin(p * 1.16) ** 2
                canopy(art, m.at(u + p * 0.61 - 2.1, -17.89, -drop), 0.79, drop + 0.8, p + j, 0x64823E)
    for step in range(28):
        m.block(-2.2 + step * 0.16, -24.93 + step * 0.28, foot + 2.43, 2.09, 0.32, 0.21 * (step + 1), STONE)
    for side in (-1, 1):
        for j in range(24):
            u = side * (23 + j * 1.23)
            base = min(0, 3.2 - j * 0.67)
            y = -7.45 + 6.15 * math.cos(j * 4.8)
            m.block(u, y, base - 6.5, 0.75, 0.65, 8.9, lin(0x503D31))
            canopy(art, m.at(u, y, base - 2.91), 4.99, 8.37 + j % 4, j, 0x687F45)
            for q in (-1, 1):
                canopy(art, m.at(u + q * 2.02, y - 2.09, base + 0.52), 2.9, 4.69 + (j + q) % 7, q * j, 0x7A9245)
    if chaumont:
        # The northern range was taken down to expose the courtyard to the river.
        m.wing(0, 7.2, 0, 35, 8.8, 10.69, 6.08, 4, -1)
        for s in (-1, 1):
            m.wing(s * 16.45, -2, 0, 8.36, 19.7, 11.23 + s * 0.83, 6.03, 1, -1)
            m.tower(s * 17.35, 8, -1.63, 4.71, 13.86, 9.59)
            m.tower(s * 16.41, -11, -3, 4.05, 12.12 + s * 0.77, 8.77)
            m.tower(s * 4.44, 1.66, 0, 2.9, 12.7, 7.01, 2)
            for i in range(2):
                m.block(s * (15.81 + i * 1.84), 1.61, 12, 1.26, 1.57, 6.98, lin(0x95583D))
                m.block(s * (15.81 + i * 1.84), 1.61, 18.87, 1.46, 1.76, 0.51, CHALK)
            m.dormer(s * 8.64, 3.44, 10.58, -1, 0.96)
        m.dormer(0, 3.44, 10.58, -1, 1.07)
        m.block(0, 2.75, 0.1, 3.8, 0.21, 5.48, IRON)
        m.block(0, -5.95, 0.04, 3.88, 17.29, 0.1, STONE)
        m.block(0, -13.96, 0.03, 28, 0.53, 1.04, STONE)
    else:
        m.wing(-1, 2, -0.3, 39, 11.43, 13.36, 6.73, 4, -1)
        m.wing(15, -2, 0, 11.62, 15.1, 16.94, 6.5, 1, -1)
        for j in range(8):
            m.dormer(j * 4.1 - 18, -3.2, 12.97, -1, 1.09)
        for u in (-16, -9, 1, 9, 18):
            m.block(u, 2.5, 15.67, 1.39, 1.69, 6.64)
            m.block(u, 2.5, 21.74, 1.65, 1.98, 0.49, SLATE)
        m.tower(21, -10.54, foot + 1.3, 6.74, 10, 0, 4)
        m.tower(-22, -6, foot + 2.6, 4.86, 4.3, 0)
        m.wing(-12, -12.51, -0.47, 9.88, 5.03, 6.68, 4.17, 1, -1)
        m.round(-12, -12.51, 9.39, 1.48, 1.1, 2.17, STONE, n=8)
        m.round(-12, -12.51, 11.48, 1.5, 0.08, 8.9, SLATE, n=8)
        m.round(-12, -12.51, 20.2, 0.12, 0.09, 1.65, COPPER, n=5)
        m.block(-12, -12.51, 21.3, 1.07, 0.2, 0.18, COPPER)
