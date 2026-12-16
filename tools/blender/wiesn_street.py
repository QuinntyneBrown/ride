"""Street furniture, gateways, merchant stalls and parade guests on the Wiesn.

Each shop is modelled facing local -y. A rotated plot places the same shop
on either side of the lane, without reversing the lettering on its fascia.
"""

import itertools
from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin

CREAM = 0xFFF5D5
GOLD = 0xF5AD30
LIGHT = 0xFFE77A
BLUE = 0x1158AB
FIR = 0x155037
PINE = 0x306E36
WOOD = 0x764224
BARK = 0x3C241B
RED = 0xC2282E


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

    def sheet(self, mesh, x0, x1, y, z0, z1, u=0, v=0, r=1, t=1):
        picture(
            mesh,
            [self.p(x, y, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))],
            [(u, v), (r, v), (r, t), (u, t)],
        )

    def dot(self, x, y, z, r, c):
        # Small round points of light face the road.
        self.face(c, (x - r, y, z), (x, y, z - r), (x + r, y, z), (x, y, z + r))

    def circle(self, x, y, z, r, c, n=14):
        rim = [
            (x + r * cos(tau * i / n), y, z + r * sin(tau * i / n)) for i in range(n)
        ]
        for a, b in zip(rim, rim[1:] + rim[:1]):
            self.face(c, (x, y, z), a, b)

    def disc(self, x, y, z, r, h, c, n=10):
        self.art.tube(self.p(x, y, z), r, r, h, lin(c), lin(c), n, lin(c))

    def beamline(self, pts, c, t):
        for a, b in itertools.pairwise(pts):
            self.bar(a, b, t, c)


# Five-column signwriter's capitals. Bits in a column run from the cap down.
LETTERS = {
    "Y": (3, 4, 120, 4, 3),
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
    "F": (127, 9, 9, 9, 1),
    "G": (62, 65, 73, 73, 122),
    "H": (127, 8, 8, 8, 127),
    "K": (127, 8, 20, 34, 65),
    "W": (63, 64, 56, 64, 63),
    "Z": (97, 81, 73, 69, 67),
}


def lettering(p, text, x, y, z, size, ink=CREAM):
    def corner(u, v):
        a = u * size
        b = v * size * 1.25
        return (x + a, y, z - b)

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
                        ink,
                        corner(col, start),
                        corner(col + 1.07, start),
                        corner(col + 1.07, row + 0.07),
                        corner(col, row + 0.07),
                    )
                else:
                    row += 1


def crest(p, x, y, z, w):
    p.circle(x, y, z, w, GOLD, 24)
    p.circle(x, y - 0.03, z, 0.87 * w, BLUE, 24)
    p.circle(x, y - 0.06, z, 0.68 * w, CREAM, 24)
    p.circle(x, y - 0.09, z, 0.53 * w, RED)
    for i in range(7):
        h = w * (0.52 + 0.02 * i)
        p.bar(
            (x, y - 0.13, z - 0.34 * w),
            (x + 0.44 * w * cos(i * 0.5236), y - 0.13, z + h * sin(i * 0.5236)),
            w * 0.085,
            GOLD,
        )


def gate(k, art):
    p = Plot(k, art, 96, turn=-pi / 2)
    for side in (-1, 1):
        x = side * 7.8
        p.block(x, 0, -0.15, 1.36, 1.16, 8.6, FIR)
        for i in range(4):
            p.block(x, 0.0, 1.07 + i * 1.28, 1.47, 1.24, 0.13, PINE)
        p.block(x, -0.63, 2.39, 1.04, 0.21, 2.8, BLUE)
        crest(p, x, -0.77, 3.95, 0.48)
        for j, ink in enumerate((BARK, BLUE)):
            col = GOLD if not j else CREAM
            u = x + side * (j - 0.5) * 1.7
            v = u + side * 0.45
            p.bar((u, -0.14, 1.2), (v, -0.14, 10.65), 0.085, GOLD)
            p.disc(v, -0.14, 10.62, 0.14, 0.19, GOLD)
            for i, c in enumerate((col, ink)):
                p.face(
                    c,
                    (v + side * i * 0.47, -0.22, 10.52),
                    (v + side * (i + 1) * 0.47, -0.22, 10.5),
                    (u + side * (i + 1) * 0.48, -0.23, 5.31),
                    (u + side * i * 0.48, -0.23, 5.32),
                )
    arch = [(x * 0.52, 0, 10.64 - 0.039 * (x * 0.52) ** 2) for x in range(-15, 16)]
    p.beamline(arch, FIR, 1.05)
    for i, (x, y, z) in enumerate(arch):
        p.dot(x, -0.62, z, 0.13, CREAM if i % 3 else GOLD)
        p.dot(x - 0.17, -0.63, z - 0.18, 0.15, PINE)
    for x in (-5, -3, 3, 5):
        p.block(x, 0, 5.7, 0.042, 0.04, 4.9 - 0.039 * x * x, BARK)
    # Suspended upper ribbon and the longer OKTOBERFEST board below it.
    for label, w, z, s in (
        ("WILLKOMMEN ZUM", 9, 7.92, 0.099),
        ("OKTOBERFEST", 12.91, 5.69, 0.178),
    ):
        p.block(0, 0, z, w, 0.29, s * 11.32, 0xC0E5FC)
        p.block(0, -0.157, z, w, 0.05, 0.072, BLUE)
        lettering(
            p, label, -(len(label) * 6 - 1) * s / 2, -0.189, z + s * 10, s, 0x063A88
        )
    crest(p, 0, -0.61, 11.24, 1.17)


def pole(p, x, y, height):
    # Blue and white strips spiral up a timber mast.
    n = 44
    p.block(x, y, 0, 0.29, 0.29, height, CREAM)
    for j in range(n):
        z = height * j / n
        if not j % 2:
            v = (x - 0.148, y - 0.155, z)
            dz = height / n
            up = (x + 0.148, y - 0.155, z + dz * 0.79)
            if j < n - 1:
                p.face(
                    BLUE,
                    v,
                    up,
                    (x + 0.148, y - 0.155, z + dz * 1.78),
                    (x - 0.148, y - 0.155, z + dz),
                )
    p.disc(x, y, height, 0.31, 0.34, GOLD)
    p.disc(x, y, height - 1.05, 0.59, 0.24, FIR, 16)
    for j in range(8):
        w = tau * j / 8
        p.bar(
            (x + 0.5 * cos(w), y + 0.5 * sin(w), height - 0.98),
            (x + 0.48 * cos(w), y + 0.37 * sin(w), height - 2.48 + 0.19 * cos(j)),
            0.062,
            BLUE if j % 2 else CREAM,
        )


def stein_tower(k, art, boards):
    p = Plot(k, art, 116, -20, turn=-pi / 2 + 0.47)
    p.block(0, 0, -0.6, 8.63, 8.4, 20.9, 0xF1CE78)
    for i in (-1, 1):
        x = i * 4.26
        p.block(x, -4.21, 0, 0.33, 0.27, 20.7, 0xDA9839)
        for j in range(11):
            p.block(x, -4.38, 1.88 * j, 0.64, 0.25, 0.32, 0xFCDE89)
        pole(p, 5.97 * i, -4.7, 16.18)
    for z, w, h, c in (
        (0.22, 9, 0.77, WOOD),
        (3.38, 9, 0.36, CREAM),
        (18.31, 8.8, 0.47, CREAM),
        (18.9, 9.15, 0.28, GOLD),
        (19.24, 9.7, 0.43, RED),
    ):
        p.block(0, 0, z, w, w, h, c)
    for i in range(6):
        w = 10.8 - i * 1.44
        p.block(0, 0, 19.75 + i * 0.366, w, w, 0.38, 0xAB402B)
    for i in range(17):
        p.dot(-4.8 + i * 0.6, -5.45, 19.92, 0.13, LIGHT)
    crest(p, 0, -4.3, 14.81, 2.59)
    p.sheet(boards, -3.64, 3.64, -4.27, 9.11, 11.68, 0.001, 0.001, 0.499, 0.499)
    for j in range(-2, 3):
        p.block(j * 1.44, -4.24, 4.49, 1.07, 0.18, 2.7, BARK)
        for i in range(2):
            p.block(
                j * 1.44 + (i - 0.5) * 0.46, -4.35, 4.57, 0.37, 0.08, 2.51, 0xD6A33A
            )
    p.disc(0, 0, 21.86, 1.92, 0.39, CREAM, 24)


def hall(k, art, halls, boards, flags, d, side, brand, full):
    # For the first approach the ridge runs away from the rider into the
    # grounds. The projecting loggia steps down towards the kerb.
    p = Plot(
        k,
        art,
        d,
        side * 14.75,
        turn=(0 if side > 0 else pi) + side * (-0.29 if full else 0),
    )
    width = 11.6
    height = 10.54
    depth = 26
    tint = (BLUE, 0x83432A, 0x26578B, FIR)[brand]
    p.block(0, depth / 2, -0.5, width * 2, depth, height + 0.5, 0xBE9461)
    p.art.roof(
        p.p(0, depth / 2, height), depth, 2 * width, 5.93, p.yaw + pi / 2, lin(0xE8E1CB)
    )
    # Crop to the timber wall. The upper course follows its rafters, so
    # the painted sky above the roofline never appears in the rider view.
    p.sheet(halls, -width, width, -0.05, -0.18, height, 0.008, 0.061, 0.992, 0.634)
    picture(
        halls,
        [
            p.p(x, -0.43, z)
            for x, z in (
                (-width, height),
                (width, height),
                (0.08, 16.32),
                (-0.08, 16.32),
            )
        ],
        [(0.008, 0.634), (0.992, 0.634), (0.503, 0.912), (0.497, 0.912)],
    )
    u = brand % 2 * 0.5
    v = 0.5 if brand < 2 else 0
    p.sheet(
        boards,
        -5.95,
        5.95,
        -0.56,
        10.38,
        12.82,
        u + 0.001,
        v + 0.001,
        u + 0.499,
        v + 0.499,
    )
    for s in (-1, 1):
        p.bar((s * 12.54, -0.45, height - 0.15), (0, -0.45, 16.74), 0.45, WOOD)
        p.bar((s * 12.56, -0.73, height + 0.01), (0, -0.73, 16.87), 0.11, GOLD)
        p.block(s * width, -0.09, -0.33, 0.32, 0.41, height + 0.56, WOOD)
        y = -0.23
        for x in (s * 3.72, s * 9.47):
            p.block(x, y, -0.24, 0.32, 0.33, 5.9, WOOD)
        # Checkered balcony cloth, hand rail, and geranium boxes.
        p.block(s * 7.51, -0.7, 4.87, 7.57, 1.64, 0.34, BARK)
        p.block(s * 7.51, -1.54, 5.2, 7.54, 0.19, 0.63, tint)
        p.sheet(flags, s * 7.5 - 2, s * 7.5 + 2, -1.66, 5.21, 5.86)
        p.block(s * 7.51, -1.56, 5.82, 7.58, 0.22, 0.27, FIR)
        # Glazed side bays are visible for considerably longer than the gable.
        x = s * 11.72
        for j in range(5):
            y = 2.64 + j * 5.15
            p.block(x, y, 1, 0.31, 4.38, 7.92, 0x583727)
            p.block(x + s * 0.14, y, 1.2, 0.19, 3.95, 7.56, 0xEDBA69)
            for z in (3.7, 6.22):
                p.block(x + s * 0.19, y, z, 0.23, 4.18, 0.21, WOOD)
            if full:
                for a in (-0.96, 0.96):
                    p.block(x + s * 0.21, y + a, 1.23, 0.22, 0.17, 7.46, WOOD)
                p.bar(
                    (x + s * 0.34, y - 2.24, 4.15),
                    (x + s * 0.34, y + 2.24, 8.96),
                    0.19,
                    WOOD,
                )
        p.block(x, depth / 2, 9, 0.51, depth, 0.46, CREAM)
        p.block(x, depth / 2, 3.49, 0.61, depth, 0.35, tint)
        if full:
            for j in range(21):
                p.dot(
                    s * (3.95 + j * 0.35),
                    -1.74,
                    6.05 + 0.16 * sin(j),
                    0.17,
                    RED if j % 3 else CREAM,
                )
                p.dot(s * (0.3 + j * 0.58), -0.83, 16.62 - j * 0.288, 0.12, LIGHT)
            pole(p, s * 10.6, -2, 14.7)
    crest(p, 0, -0.86, 14.35, 1.41)


def stall(p, stalls, tint):
    # Absolute texture coordinates trim off trees and the patch of sky.
    p.block(0, 1.57, -0.19, 5.72, 3.08, 3.59, WOOD)
    p.art.roof(p.p(0, 1.58, 3.37), 5.75, 3.15, 1.22, p.yaw, lin(tint))
    p.sheet(stalls, -2.86, 2.86, -0.04, -0.07, 3.39, 0.056, 0.009, 0.943, 0.684)
    # Follow the scalloped trim with contiguous quads and crop the sky at
    # the edge of the carving. The source measures 650 by 534 pixels.
    top_edge = (
        (-2.89, 126),
        (-2.32, 132),
        (-1.91, 94),
        (-1.65, 97),
        (-1.12, 57),
        (-0.59, 64),
        (0, 32),
        (0.59, 64),
        (1.12, 57),
        (1.65, 97),
        (1.91, 94),
        (2.32, 132),
        (2.89, 126),
    )
    for (x, a), (u, b) in itertools.pairwise(top_edge):
        low = 0.5 + x * 0.153
        high = 0.5 + u * 0.153
        picture(
            stalls,
            [
                p.p(i, -0.43, z)
                for i, z in (
                    (x, 3.33),
                    (u, 3.33),
                    (u, 3.33 + 0.0096 * (171 - b)),
                    (x, 3.33 + 0.0096 * (171 - a)),
                )
            ],
            [(low, 0.68), (high, 0.68), (high, 1 - b / 534), (low, 1 - a / 534)],
        )
    for s in (-1, 1):
        p.block(s * 2.82, 1.45, 0.6, 0.31, 2.23, 1.81, tint)
        p.block(s * 2.87, 1.45, 0.91, 0.34, 1.8, 1.32, CREAM)
    p.block(0, -0.21, 1.06, 5.88, 0.53, 0.14, 0xD29653)


def crosswire(p, flags, h, bulbs):
    for s in (-1, 1):
        p.block(s * 9.33, 0, -0.36, 0.18, 0.18, h + 2.3, WOOD)
        p.block(s * 9.33, 0, h + 1.88, 0.24, 0.27, 0.3, GOLD)
    for i in range(12):
        x = -9.33 + i * 1.555
        z = h + 0.017 * x * x
        end = h + 0.017 * (x + 1.555) ** 2
        p.bar((x, 0, z), (x + 1.555, 0, end), 0.031, BARK)
        if bulbs:
            for j in range(4):
                u = x + 0.389 * j
                p.dot(
                    u, 0, h - 0.096 + 0.017 * u * u, 0.094, (LIGHT, CREAM, GOLD, RED)[j]
                )
        else:
            # Swallow-tailed blue and white pennants seen against the sky.
            picture(
                flags,
                [
                    p.p(u, 0, v)
                    for u, v in (
                        (x + 0.19, z - 0.75),
                        (x + 1.39, end - 0.75),
                        (x + 1.39, end),
                        (x + 0.19, z),
                    )
                ],
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
            p.face(
                BLUE,
                (x + 0.19, 0, z - 0.75),
                (x + 0.28, 0, z - 0.96),
                (x + 0.79, 0, (z + end) / 2 - 0.75),
            )
            p.face(
                CREAM,
                (x + 0.79, 0, (z + end) / 2 - 0.75),
                (x + 1.31, 0, end - 0.96),
                (x + 1.39, 0, end - 0.75),
            )


def canopy(p, rng):
    h = rng.uniform(8.3, 13.9)
    p.block(0, 0, -0.51, 0.68, 0.74, h * 0.59, WOOD)
    for i in range(7):
        a = i * 2.4
        size = h * rng.uniform(0.146, 0.243)
        ink = rng.choice((0x627A38, 0x4A6D29, 0x72862B, 0x8B8E2C))
        x = 0.209 * h * cos(a)
        y = 0.191 * h * sin(a)
        z = h * (0.451 + 0.041 * i)
        p.bar((0, 0, 0.26 * h), (x, y, z + 0.12 * h), 0.28, WOOD)
        n = 7
        bottom = []
        crowns = []
        for j in range(n):
            r = 1 + 0.15 * sin(i + j * 4.23)
            u = x + size * r * cos(j * tau / n)
            v = y + size * r * sin(j * tau / n)
            bottom.append(p.p(u, v, z + size * 0.15 * sin(a + j * 3.15)))
            crowns.append(
                p.p(
                    u + 0.42 * cos(a),
                    v + 0.3 * sin(a),
                    z + size * (0.78 + 0.22 * cos(j * 2.41)),
                )
            )
        for j in range(n):
            p.art.face(
                (bottom[j - 1], bottom[j], crowns[j], crowns[j - 1]),
                (lin(FIR), lin(FIR), lin(ink), lin(ink)),
            )
            p.art.face(
                (crowns[j - 1], crowns[j], p.p(x, y, z + 1.43 * size)),
                (lin(ink), lin(ink), lin(ink + 0x151304)),
            )


def locals_at(k, art, crowd, d, side, depth, row):
    # Keep the real aspect ratio of the linked foursome. Multiple shoulder
    # depths thin out towards the entry gaps instead of a single straight row.
    rng = k.rng
    y = side * depth
    p = Plot(
        k, art, d, y, turn=(0 if side > 0 else pi) - side * rng.uniform(0.12, 0.61)
    )
    w = rng.uniform(0.94, 1.01)
    r = 1 if rng.random() < 0.5 else -1
    p.sheet(crowd, -w * r, w * r, 0, 0.05, 1.93 * w)
    if row == 0:
        p.face(
            0x6F604D,
            (-1.03, -0.16, 0.044),
            (1.04, -0.17, 0.044),
            (1.29, 0.45, 0.044),
            (-0.95, 0.48, 0.044),
        )


def guest(p, x, style):
    """A standing figure between the linked groups in the front row."""
    apron = style % 2
    coat = (FIR, RED, 0x2A4D7C, 0x216B89, 0x8C2830, 0x76659E)[style % 6]
    hair = (0xB0732F, 0x472A1A, 0x78432E, 0xE7BB72)[style % 4]
    skin = (0xDE9864, 0xC78759, 0xF2BC87, 0xA55E41)[(style // 3) % 4]
    p.face(
        0x695846,
        (x - 0.21, -0.17, 0.048),
        (x + 0.44, -0.09, 0.048),
        (x + 0.37, 0.32, 0.048),
        (x - 0.32, 0.27, 0.048),
    )
    for side in (-1, 1):
        u = x + side * 0.121
        y = 0.07 * side
        p.block(u, y - 0.038, 0.054, 0.156, 0.292, 0.095, BARK)
        if apron:
            p.block(u, y, 0.139, 0.124, 0.134, 0.317, skin)
        else:
            p.block(u, y, 0.147, 0.129, 0.138, 0.34, CREAM)
            p.block(u, y, 0.483, 0.142, 0.15, 0.121, skin)
            p.block(u, y, 0.58, 0.193, 0.196, 0.41, WOOD)
        raised = side == 1 and style % 3 == 1
        elbow = (
            x + side * (0.291 if apron else 0.37),
            -0.117,
            1.204 if raised else 1.04,
        )
        wrist = (
            x + side * (0.432 if raised else 0.241),
            -0.29,
            1.52 if raised else 1.19 if side < 0 else 0.86,
        )
        p.bar((x + 0.202 * side, 0, 1.364), elbow, 0.124, CREAM)
        p.bar(elbow, wrist, 0.09, skin if apron else CREAM)
        p.disc(wrist[0], wrist[1], wrist[2] - 0.058, 0.061, 0.129, skin, 5)
    if apron:
        p.art.tube(p.p(x, 0, 0.362), 0.328, 0.176, 0.669, lin(coat), lin(coat), 8)
        p.face(
            CREAM,
            (x - 0.149, -0.338, 0.408),
            (x + 0.148, -0.338, 0.408),
            (x + 0.113, -0.181, 1),
            (x - 0.119, -0.181, 1),
        )
    p.art.tube(p.p(x, 0, 0.979), 0.179, 0.217, 0.417, lin(coat), lin(coat), 8)
    p.disc(x, 0, 0.935, 0.191, 0.088, 0x231C1A, 7)
    p.face(
        CREAM,
        (x - 0.118, -0.218, 1.407),
        (x, -0.217, 1.216),
        (x + 0.118, -0.218, 1.407),
    )
    p.disc(x, 0, 1.366, 0.075, 0.13, skin, 6)
    p.disc(x, 0, 1.461, 0.139, 0.243, skin, 8)
    p.disc(x, 0, 1.667, 0.147, 0.086, hair, 8)
    p.block(x, 0.094, 1.496, 0.262, 0.132, 0.196, hair)
    p.block(x, -0.137, 1.539, 0.035, 0.042, 0.056, skin)
    for s in (-1, 1):
        p.dot(x + 0.056 * s, -0.139, 1.619, 0.013, BARK)
    if apron:
        p.disc(x + 0.119, 0.081, 1.371, 0.073, 0.278, hair, 6)
        p.dot(x + 0.123, -0.097, 1.652, 0.048, GOLD)
    else:
        p.disc(x, 0, 1.688, 0.229, 0.04, 0x244332, 8)
        p.disc(x, 0, 1.713, 0.154, 0.147, 0x244332, 8)
        p.bar((x + 0.126, 0, 1.706), (x + 0.19, 0.019, 1.963), 0.038, CREAM)


def waiting_groups(k, art):
    for side in (-1, 1):
        for d in (80, 1860, 3410, 10190):
            if side == 1 and d == 1860:
                continue
            for j in range(6):
                m = d - 14.6 + j * 6.34
                if abs(m - 96) < 2:
                    continue
                p = Plot(
                    k, art, m, side * 7.36, turn=(0 if side > 0 else pi) - side * 0.29
                )
                for i, x in enumerate((-0.68, 0.033, 0.667)):
                    guest(p, x, i + 5 * j + (0 if side > 0 else 3))


def audience(k, art, crowd):
    rng = k.rng
    for side in (-1, 1):
        for d in range(-58, 10721, 3):
            close = any(abs(d - m) < 64 for m in (80, 1860, 3410, 5790, 7710, 10190))
            if side == 1 and abs(d - 5816) < 28:
                continue
            if side == -1 and abs(d - 7715) < 31:
                continue
            if abs(d - 1866) < 23 and side == 1:
                continue
            if rng.random() < (0.09 if close else 0.33):
                continue
            locals_at(
                k,
                art,
                crowd,
                d + rng.uniform(-0.44, 0.41),
                side,
                rng.uniform(7.92, 8.59),
                0,
            )
            for j in range(2 if close else 1):
                if rng.random() < 0.68:
                    locals_at(k, art, crowd, d + 1.4, side, 9.5 + j * 1.3, 1)


def avenue(k, art, stalls):
    halls = pictured(k, "WiesnHalls")
    flags = pictured(k, "BavarianBunting")
    boards = pictured(k, "BeerHallSigns")
    audience(k, art, pictured(k, "WiesnGuests"))
    gate(k, art)
    stein_tower(k, art, boards)
    tents = [
        (108, 1, 0),
        (157, -1, 2),
        (1872, 1, 1),
        (1895, -1, 3),
        (3421, -1, 2),
        (3402, 1, 3),
        (5793, -1, 0),
        (7754, 1, 0),
    ]
    for d, side, brand in tents:
        hall(k, art, halls, boards, flags, d, side, brand, True)
    for i, d in enumerate(range(322, 10600, 367)):
        side = -1 if i % 2 else 1
        if any(abs(d - x) < 115 for x in (80, 1860, 3410, 5790, 7710, 10190)):
            continue
        hall(k, art, halls, boards, flags, d, side, i % 4, False)
        tents.append((d, side, i % 4))
    rng = k.rng
    for side in (-1, 1):
        for d in range(-64, 10711, 18):
            if any(abs(d - x) < 24 and side == s for x, s, _ in tents):
                continue
            if (side == 1 and abs(d - 5810) < 77) or (
                side == -1 and abs(d - 7717) < 32
            ):
                continue
            if (side == -1 and abs(d - 120) < 15) or abs(d - 10227) < 86:
                continue
            yaw = (0 if side > 0 else pi) - side * rng.uniform(0.07, 0.39)
            p = Plot(k, art, d, side * rng.uniform(12.2, 14.4), turn=yaw)
            tint = rng.choice((FIR, RED, BLUE, WOOD))
            stall(p, stalls, tint)
            if d % 54 == 44:
                continue
            # Striped sales awning, a smaller pavilion between booths.
            p.block(9, 2, -0.3, 7.95, 4.21, 3.83, 0xCAA361)
            p.block(9, -0.23, 0.98, 7.49, 0.27, 1.88, 0x854D29)
            p.block(9, -0.41, 1, 7.87, 0.66, 0.28, tint)
            p.sheet(
                stalls, 5.44, 12.56, -0.424, 1.24, 2.811, 0.102, 0.263, 0.916, 0.577
            )
            for x in (5.2, 8.98, 12.8):
                p.face(
                    WOOD,
                    (x - 0.094, -0.537, 1.26),
                    (x + 0.094, -0.537, 1.26),
                    (x + 0.094, -0.537, 3.28),
                    (x - 0.094, -0.537, 3.28),
                )
            for i in range(8):
                x = 5 + i
                p.face(
                    tint if i % 2 else CREAM,
                    (x, -1.3, 2.8),
                    (x + 1, -1.3, 2.8),
                    (x + 1, 0, 3.6),
                    (x, 0, 3.6),
                )
        for d in range(-114, 10791, 46):
            if abs(d - 10251) < 144 or (side == 1 and abs(d - 5812) < 55):
                continue
            p = Plot(k, art, d, side * rng.uniform(38, 48))
            # A second rank of tent roofs closes views into side alleys.
            h = rng.uniform(7, 13)
            p.block(
                0,
                side * 19,
                -0.87,
                44.6,
                28.1,
                h + 0.87,
                rng.choice((WOOD, 0xBB8656, 0xE5BD83)),
            )
            art.roof(p.p(0, side * 19, h), 45, 28, 5.7, p.yaw, lin(0xD2C4AC))
            # Timber framing catches oblique light on the sides of the
            # tents further back. Skip the detail behind the taller halls.
            if any(abs(d - x) < 84 for x in (80, 1860, 3410, 5790, 7710, 10190)):
                front = side * 4.89
                for i in range(8):
                    x = -19.47 + i * 5.56
                    p.block(x, front, -0.12, 0.23, 0.28, h + 0.16, WOOD)
                    p.block(
                        x, front - side * 0.16, 1.61, 4.03, 0.17, h * 0.47, 0x714523
                    )
                    p.block(
                        x, front - side * 0.28, 1.77, 3.76, 0.18, h * 0.43, 0xDB903A
                    )
                    p.block(x, front - side * 0.36, 1.43, 0.126, 0.127, h * 0.5, WOOD)
                    p.bar(
                        (x - 2.78, front, h * 0.632), (x, front, h * 0.975), 0.173, WOOD
                    )
                    p.bar(
                        (x + 2.78, front, h * 0.632), (x, front, h * 0.975), 0.173, WOOD
                    )
                p.block(0, front - side * 0.28, h * 0.667, 44.64, 0.46, 0.34, WOOD)
            canopy(p, rng)
    for d in range(-38, 10712, 64):
        if any(abs(d - x) < 89 for x in (80, 1860, 3410, 5790, 7710, 10190)):
            continue
        crosswire(Plot(k, art, d, turn=-pi / 2), flags, 6.4, d > 7156 and d % 128 < 70)
    for d in (
        47,
        72,
        145,
        1837,
        1876,
        1900,
        3401,
        3424,
        3444,
        5863,
        7755,
        10173,
        10256,
    ):
        crosswire(Plot(k, art, d, turn=-pi / 2), flags, 7.08, d > 7100)


def musician(p, band, x, y, z, cell, mirror=False):
    w = 0.999 if mirror else -0.999
    # Single step clearance above the paving on the parade route.
    u = cell / 3
    p.sheet(band, x - w, x + w, y, z, z + 2.01, u + 0.003, 0.014, u + 0.33, 0.998)


def bandstand(k, art, band):
    # Two ranks on the near side, the red waistcoats facing up the avenue.
    flags = k.B["BavarianBunting"]
    for side in (-1, 1):
        row = Plot(k, art, 1862 + side * 11.4, 7.88, turn=-0.47)
        row.block(0, 0, -0.41, 0.12, 0.12, 6.24, WOOD)
        row.disc(0, 0, 5.81, 0.157, 0.32, GOLD)
        row.sheet(flags, 0.07, 1.86, -0.07, 3.37, 5.66)
        row.block(0.969, 0, 5.625, 1.94, 0.12, 0.11, GOLD)
        for j in range(12):
            row.face(
                GOLD,
                (0.07 + 0.15 * j, -0.07, 3.37),
                (0.21 + 0.15 * j, -0.07, 3.37),
                (0.14 + 0.15 * j, -0.08, 3.197),
            )
    for i in range(8):
        for j in range(2):
            pos = Plot(
                k, art, 1864.39 + i * 1.47 + j * 0.49, 3.34 + j * 1.28, turn=-0.68
            )
            musician(pos, band, 0, 0, 0.064, (i + j) % 2, True)
            pos.face(
                0x665043,
                (-0.44, -0.24, 0.052),
                (0.29, -0.21, 0.052),
                (0.62, 0.28, 0.052),
                (-0.33, 0.41, 0.052),
            )
    # Place the bass drum on a shoulder strap. The drum head faces the lane.
    p = Plot(k, art, 1861.24, 4.26, turn=-0.76)
    for s in (-1, 1):
        p.block(s * 0.14, 0, 0, 0.19, 0.21, 0.86, CREAM)
        p.block(s * 0.14, -0.05, 0.06, 0.196, 0.37, 0.13, BARK)
        p.block(s * 0.14, 0, 0.6, 0.221, 0.23, 0.44, WOOD)
        p.bar((s * 0.22, 0, 1.46), (s * 0.53, -0.18, 1.21), 0.166, CREAM)
        p.bar((s * 0.53, -0.18, 1.21), (s * 0.39, -0.41, 0.99), 0.135, 0xDC9960)
        p.bar((s * 0.39, -0.41, 0.99), (s * 0.2, -0.77, 1.21), 0.036, WOOD)
        p.disc(s * 0.2, -0.77, 1.19, 0.068, 0.12, 0xECDBB7)
        p.bar((s * 0.16, 0, 1.45), (s * 0.26, -0.25, 1.21), 0.08, BARK)
    for z, r, h, c in (
        (0.88, 0.28, 0.56, FIR),
        (1.44, 0.118, 0.26, 0xDF9F70),
        (1.66, 0.252, 0.054, BARK),
        (1.68, 0.145, 0.15, FIR),
    ):
        p.disc(0, 0, z, r, h, c)
    p.face(
        0x625144,
        (-0.52, -0.41, 0.049),
        (0.38, -0.37, 0.049),
        (0.61, 0.36, 0.049),
        (-0.35, 0.32, 0.049),
    )
    p.circle(0, -0.64, 1, 0.42, GOLD, 21)
    p.circle(0, -0.66, 1, 0.37, CREAM, 21)
    crest(p, 0, -0.67, 1, 0.17)

    def point(i, y):
        return 0.41 * cos(tau * i / 16), y, 1 + 0.41 * sin(tau * i / 16)

    for i in range(16):
        p.face(
            RED if i % 2 else CREAM,
            point(i, -0.64),
            point(i + 1, -0.64),
            point(i + 1, -0.18),
            point(i, -0.18),
        )


def column(p, x, y):
    p.art.tube(p.p(x, y, 8.86), 0.622, 0.518, 6.65, lin(0xAC8467), lin(0xFFEABE), 12)
    p.block(x, y, 15.47, 1.43, 1.43, 0.35, CREAM)
    p.disc(x, y, 15.02, 0.628, 0.18, 0xF0D095)


def niche(p, x, y):
    p.block(x, y, 9.09, 1.14, 0.86, 2.45, 0xD79762)
    p.block(x, y, 11.45, 1.29, 0.91, 0.36, CREAM)
    p.block(x, y, 11.8, 1.02, 0.68, 0.57, 0xEDDBC4)
    p.disc(x, y, 12.23, 0.35, 0.72, CREAM)


def concert(k, art, band):
    # The west hill is presented obliquely to the rider. All three arms
    # share the same plinth datum, including the shallow monumental stairs.
    p = Plot(k, art, 5811, 50, turn=-0.31)
    p.block(0, 0, -0.7, 69.56, 32.6, 9.27, 0xAD8E6C)
    p.block(0, 0, 8.52, 69.72, 32.81, 0.37, 0xE2BC88)
    for step in range(48):
        y = -32.06 + step * 0.334
        z = 0.08 + step * 0.1768
        p.block(0, y, -0.44, 35.7, 0.349, z + 0.44, 0xEDCC9B)
        p.block(0, y - 0.177, z - 0.088, 35.75, 0.07, 0.105, 0xD3AA7C)
        if step % 6 == 2:
            for j in range(-13, 14):
                if abs(j) < 2 or abs(j) in (8, 9):
                    continue
                musician(
                    p,
                    band,
                    j * 1.225 + 0.13 * (step % 4),
                    y,
                    z + 0.031,
                    (j + step // 6) % 2,
                    j > 0,
                )
    for side in (-1, 1):
        for x in (18.1, 9.96, 2.25):
            p.bar((x * side, -32, 0.21), (x * side, -16, 8.81), 0.32, 0xF7D999)
        for i in range(10):
            column(p, side * 25.34, -12.76 + i * 2.49)
        for j in range(4):
            column(p, side * (25.32 + j * 2.75), -15)
        x = side * 29.57
        p.block(side * 33.16, 0.26, 8.9, 1.04, 30.68, 6.99, 0x9C412E)
        p.block(x, 7.18, 8.88, 8.91, 1.21, 6.84, 0x863A26)
        p.block(x, 0, 15.8, 10.39, 32.1, 1.14, 0xEBBD78)
        p.art.roof(p.p(x, 0, 16.93), 32.15, 10.4, 2.73, p.yaw + pi / 2, lin(0x935B37))
        p.face(
            0xE6BF90,
            (x - 5.54, -16.49, 16.88),
            (x + 5.54, -16.49, 16.88),
            (x, -16.49, 19.72),
        )
        for j in (-1, 1):
            p.bar((x + 5.85 * j, -16.57, 16.86), (x, -16.57, 19.94), 0.21, CREAM)
            p.disc(x + 4.92 * j, -16.47, 17.09, 0.23, 0.87, 0xD2A96C)
        p.block(x, -16.2, 16.8, 11.65, 0.58, 0.29, CREAM)
        crest(p, x, -16.52, 18, 0.91)
        for j in range(3):
            niche(p, x + 2.71 * (j - 1), 6.45)
        # Flower-bordered conductor's dais.
        if side == 1:
            p.block(0, -31.32, 0.5, 3.81, 2.29, 1.48, FIR)
            p.block(0, -32.42, 1.97, 3.9, 0.43, 0.25, PINE)
        for j in range(10):
            p.dot(
                side * (0.13 + 0.175 * j),
                -32.66,
                2.06 + 0.058 * sin(j),
                0.163,
                (RED, CREAM, BLUE)[j % 3],
            )
        for x, y in ((39, -6), (46, -3), (50, -14), (57, -10)):
            canopy_at = Plot(k, art, 5811 + x * side, 50 + y)
            canopy(canopy_at, k.rng)
        for j in range(4):
            pole(p, side * (18.9 + j * 2), -25 + j * 2.02, 8 + j)
    p.block(0, 15, 8.79, 69, 1.43, 7.4, 0x8B3026)
    p.block(0, 12, 15.77, 50.13, 9.02, 1.09, 0xE4B178)
    p.art.roof(p.p(0, 12, 16.86), 50.41, 9, 2.15, p.yaw, lin(0x954E2D))
    for j in range(20):
        x = -23.16 + j * 2.438
        column(p, x, 9.74)
        niche(p, x, 13.38)
    p.block(0, 7.76, 16.61, 51.22, 0.74, 0.29, CREAM)
    # Alternating triglyphs and shallow coffers outline the portico.
    for i in range(42):
        x = -24.4 + i * 1.19
        p.block(x, 7.41, 15.92, 0.39, 0.18, 0.612, 0xA97452)
        for side in (-1, 1):
            p.block(x + side * 0.126, 7.31, 15.941, 0.051, 0.048, 0.551, CREAM)
    for side in (-1, 1):
        for j in range(12):
            p.block(
                side * 29.61, -16.201, 0.06 + j * 0.703, 9.91, 0.063, 0.072, 0x92633B
            )
        for j in range(9):
            p.block(
                side * (25.28 + j * 1.083),
                -16.13,
                15.939,
                0.382,
                0.151,
                0.591,
                0xA5714D,
            )
        for x in (21.72, 30.94):
            p.block(side * x, -19, 0, 0.282, 0.328, 4.594, BARK)
            p.disc(side * x, -19, 4.51, 0.451, 0.77, LIGHT, 8)
            art.tube(
                p.p(side * x, -19, 5.272), 0.54, 0.032, 0.61, lin(FIR), lin(BARK), 8
            )
    # The existing bronze artwork includes a band of stone below the feet.
    # Cut off that base and seat the bronze directly on the top slab.
    for z, h, w, c in (
        (0, 0.63, 12.29, 0xC89E6F),
        (0.63, 0.71, 11.2, 0xEEC69D),
        (1.34, 6.44, 9.8, 0xD5A47A),
        (7.78, 0.53, 10.33, 0xE4CAA2),
        (8.31, 0.61, 11.53, CREAM),
    ):
        p.block(0, -5.93, 8.88 + z, w, 8, h, c)
    p.block(0, -9.97, 11.56, 6.33, 0.16, 3.1, 0x785543)
    lettering(p, "BAVARIA", -2.44, -10.07, 13.61, 0.119)
    p.sheet(
        pictured(k, "BavariaFigure"), -5.73, 5.73, -6.17, 17.8, 36.32, 0, 0.078, 1, 1
    )


def heart(p, x, y, z, r, icing):
    def edge(t, scale, v=0):
        a = sin(t) ** 3
        b = (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16
        return (x + a * scale * r, y - v, z + b * scale * r)

    for i in range(30):
        a = tau * i / 30
        b = tau * (i + 1) / 30
        p.face(0x864627, (x, y, z), edge(a, 1), edge(b, 1))
        p.face(
            icing,
            edge(a, 0.86, 0.011),
            edge(a, 0.99, 0.011),
            edge(b, 0.99, 0.011),
            edge(b, 0.86, 0.011),
        )
    for i in (-1, 1):
        p.bar((x + i * 0.44 * r, y, z + 0.59 * r), (x, y, 3.86), 0.017, RED)
    for i in range(11):
        p.dot(
            x + 0.119 * r * (i - 5),
            y - 0.03,
            z + 0.085 * r * sin(i * 2),
            0.089 * r,
            CREAM,
        )


def pretzel(p, x, y, z, r):
    # Twist each end across the centre before it joins the outer arc.
    a = [
        (-0.75, -0.45),
        (-0.43, -0.22),
        (0.28, 0.68),
        (0.61, 0.83),
        (0.92, 0.57),
        (1, 0.1),
        (0.76, -0.46),
        (0.38, -0.77),
        (0, -0.83),
    ]
    for side in (-1, 1):
        path = [
            (x + u * r * side, y + (i % 3) * 0.025, z + v * r)
            for i, (u, v) in enumerate(a)
        ]
        p.beamline(path, 0xAB4F19, r * 0.31)
        for i, (u, v, w) in enumerate(path):
            p.dot(u, v - r * 0.164, w + 0.07 * r, 0.036 * r, CREAM)
        p.bar((x + side * 0.27 * r, y, z + r * 0.74), (x, y, 3.86), 0.017, 0xCCA14D)


def market(k, art, stalls):
    p = Plot(k, art, 7713, -6.93, turn=-pi + 0.36)
    p.block(0, 1.81, -0.32, 8.67, 3.7, 4.2, WOOD)
    p.block(0, 0, 0.31, 8.68, 0.27, 3.03, 0x542E24)
    p.art.roof(p.p(0, 0.94, 3.78), 8.68, 5.7, 1.96, p.yaw, lin(FIR))
    p.block(0, -0.63, 0.035, 8.77, 1.45, 0.95, RED)
    p.block(0, -0.65, 0.95, 9.01, 1.73, 0.147, GOLD)
    for x in (-3.74, -2.49, -1.25, 0, 1.25, 2.49, 3.74):
        p.block(x, -1.35, 0.17, 1.13, 0.08, 0.65, CREAM)
        p.dot(x, -1.41, 0.48, 0.263, GOLD)
        p.dot(x, -1.42, 0.48, 0.136, RED)
        for j in (-1, 1):
            p.dot(x + j * 0.412, -1.445, 0.497, 0.047, FIR)
    # Narrow red and white cloth flanks. The front folds just above the
    # long ribbons of the gingerbread hearts and salt-encrusted pretzels.
    for s in (-1, 1):
        p.block(s * 4.3, -1.24, 0, 0.16, 0.21, 3.98, WOOD)
        for i in range(21):
            w = 0.142 * i
            for j in range(5):
                x = s * (3.64 + j * 0.134 + 0.21 * sin(i * 0.17))
                c = (CREAM, 0xFABCAD, 0xFABCAD, RED)[i % 2 * 2 + j % 2]
                p.face(
                    c,
                    (x - 0.076, -1.39, w + 1),
                    (x + 0.075, -1.39, w + 1),
                    (x + 0.075, -1.39, w + 1.147),
                    (x - 0.076, -1.39, w + 1.147),
                )
    p.block(0, -1.94, 3.64, 9.03, 0.34, 0.42, FIR)
    p.block(0, -1.73, 3.41, 8.19, 0.24, 0.07, GOLD)
    for i in range(33):
        p.dot(-4.33 + 0.27 * i, -2.13, 3.8, 0.097, LIGHT)
    p.block(0, -1.81, 4.03, 7.39, 0.32, 1.21, RED)
    p.block(0, -2, 4.11, 7.22, 0.075, 1.05, 0x8D2620)
    lettering(p, "MANDELN", -2.115, -2.062, 5.09, 0.103)
    for s in (-1, 1):
        crest(p, s * 3.02, -2.15, 4.68, 0.46)
    # Trays, boxes, striped paper cones and bags of roasted nuts fill the
    # darker space behind the hanging hearts, just over the service ledge.
    for row in range(2):
        z = 1.23 + row * 0.56
        p.block(0, -0.31, z, 7.52, 0.39, 0.088, 0xAA6A35)
        for i in range(11):
            x = -3.39 + i * 0.673
            p.block(x, -0.32, z + 0.084, 0.56, 0.34, 0.34, 0xE9B769)
            p.block(x, -0.51, z + 0.11, 0.328, 0.05, 0.19, CREAM)
            for j in range(5):
                p.dot(
                    x - 0.21 + j * 0.102,
                    -0.537,
                    z + 0.434 + 0.063 * sin(i + j * 2.44),
                    0.086,
                    (0xBD621B, 0xE5833E, GOLD)[j % 3],
                )
    for i in range(7):
        heart(
            p,
            -3.5 + 0.75 * i,
            -1.65,
            3.03 + 0.22 * cos(3 * i),
            0.33 + 0.033 * cos(i),
            (RED, CREAM, 0xF7789E, 0x189CEA)[i % 4],
        )
    for i in range(3):
        pretzel(p, 1.8 + 0.71 * i, -1.53, 2.87 + 0.18 * sin(3 * i), 0.29)
    for i in range(15):
        x = -3.65 + i * 0.186
        y = -1.17 + 0.18 * (i % 2)
        p.disc(x, y, 1.16, 0.014, 0.58, 0xF5CE95, 5)
        p.disc(x, y, 1.26 + 0.12 * (i % 2), 0.12, 0.166, 0xD91421, 9)
        p.dot(x - 0.047, y - 0.138, 1.38 + 0.12 * (i % 2), 0.03, 0xFFAB8E)
    for i in range(11):
        x = 1.27 + 0.213 * i
        p.art.tube(
            p.p(x, -1, 1.04),
            0.042,
            0.135,
            0.34,
            lin(CREAM),
            lin((0x5FAFE9, CREAM)[i % 2]),
            8,
            lin(0xCA7D19),
        )
    # High lanterns frame the counter at dusk. Shorter runs of lights
    # fan down to the neighbouring sales windows, clear of the sightline.
    for side in (-1, 1):
        x = side * 4.68
        p.block(x, -1.81, 0.04, 0.114, 0.13, 5, BARK)
        p.disc(x, -1.81, 4.95, 0.23, 0.56, LIGHT, 9)
        p.art.tube(p.p(x, -1.81, 5.51), 0.362, 0.02, 0.28, lin(FIR), lin(GOLD), 9)
        pts = [
            (
                x + side * j * 0.401,
                -1.75 + 1.22 * j / 20,
                5.29 - 0.66 * j / 20 - 1.13 * sin(j * pi / 20),
            )
            for j in range(21)
        ]
        p.beamline(pts, BARK, 0.033)
        for j, (u, v, h) in enumerate(pts):
            p.dot(u, v - 0.083, h - 0.092, 0.096, (LIGHT, GOLD, CREAM)[j % 3])
    for i in range(-3, 3):
        shop = Plot(k, art, 7713 + (i + 0.5) * 9.51, -13.86, turn=pi - 0.16)
        stall(shop, stalls, RED if not i % 2 else FIR)
    # The next shop of the row projects into the fairground like the
    # almond stall, exposing its richly carved and painted front obliquely.
    for i in (-2, -1, 1, 2):
        shop = Plot(k, art, 7713 + 8.35 * i, -7.87, turn=-pi + 0.38)
        stall(shop, stalls, FIR if not i % 2 else RED)
        for j in range(-12, 13):
            shop.dot(j * 0.23, -0.53, 3.36, 0.082, LIGHT)


def coaster(k, art):
    # Offset the five loops in depth as well as height. Enter each at rail
    # level and offset the exit laterally, rather than five flat circles.
    p = Plot(k, art, 10271, -59, turn=-1.34)
    colors = (0x155CFD, 0xFFCF1E, 0x282430, 0x25BC56, 0xE71B20)
    for i, c in enumerate(colors):
        r = (8.61, 6.93, 10, 7.16, 8.95)[i]
        cx = (i - 2) * 15
        cy = 11 if i % 2 else -2

        def arc(j, offset, cx=cx, cy=cy, r=r):
            a = tau * j / 32 - pi / 2
            return cx + r * cos(a), cy + offset + 3 * j / 32, 2.1 + r + r * sin(a)

        # The white lattice is sparse at the crest.
        for side in (-1, 1):
            for j in (5, 9, 13):
                x, y, z = arc(j if side > 0 else 32 - j, 0)
                p.bar((x, y, z), (x + side, y + 1.7, 0), 0.29, CREAM)
                p.bar((x, y, z), (x - side, y - 1.7, 0), 0.26, CREAM)
            p.beamline([arc(j, side * 0.63) for j in range(33)], c, 0.41)
        for j in range(32):
            p.bar(arc(j, -0.62), arc(j, 0.62), 0.32, c)
        if i != 2:
            p.dot(cx, cy, 2 * r + 2.3, 0.31, LIGHT)
    lift = []
    for i in range(25):
        x = -43 + 3.56 * i
        h = 7.7 + 24.8 * sin(pi * i / 24) ** 2
        lift.append((x, 19, h))
        p.bar((x, 19, h), (x, 17, 0), 0.27, CREAM)
        if i:
            p.bar(lift[-2], (x, 17, 0), 0.2, CREAM)
        if 7 < i < 17:
            p.block(x, 19, h, 0.07, 0.07, 3.25, GOLD)
            p.face(
                colors[i % 5],
                (x, 19, h + 2.01),
                (x + 2.37, 19, h + 2.14),
                (x + 2.23, 19, h + 3.24),
                (x, 19, h + 3.24),
            )
    p.beamline(lift, 0xFA8221, 0.61)
    p.block(0, -12, -0.91, 71.3, 4.8, 4.27, 0x263375)
    p.block(0, -14.53, 2.35, 72, 0.42, 1.41, 0xBC161A)
    for j in range(108):
        p.dot(-35.67 + j * 0.661, -14.84, 3, 0.21, LIGHT)
    for j in range(17):
        p.block(-33.33 + j * 4.16, -14.5, 0.38, 3.61, 0.23, 1.69, GOLD)
    p.block(0, -14.53, 3.61, 13.21, 0.65, 3.65, 0x1F3C73)
    p.block(0, -14.87, 3.7, 13.22, 0.1, 0.23, GOLD)
    p.block(0, -14.87, 7.1, 13.22, 0.1, 0.18, GOLD)
    lettering(p, "OLYMPIA", -6.27, -14.89, 6.77, 0.29, LIGHT)


def kasse(k, art):
    # The ticket row and signs on the near side of the large wheel.
    p = Plot(k, art, 10238, 16.4, turn=-0.87)
    p.block(0, 1, -0.25, 18.81, 3.4, 3.76, 0x842823)
    for j in range(7):
        x = (j - 3) * 2.561
        p.block(x, -0.76, 0.47, 2.3, 0.264, 2.63, 0xBD751A)
        p.block(x, -0.942, 1.03, 1.96, 0.169, 1.62, 0xFFC96B)
        p.block(x, -1.03, 1.05, 1.19, 0.16, 1.19, 0x5B364B)
        p.block(x, -1.14, 1.05, 2.38, 0.46, 0.13, GOLD)
        for a in (-1, 1):
            p.block(x + a * 1.186, -0.91, 0.12, 0.157, 0.15, 3.34, CREAM)
            p.circle(x + a * 0.473, -1.23, 2.371, 0.092, LIGHT, 6)
    p.block(0, -0.36, 3.49, 20.25, 3.7, 0.43, 0x65312C)
    p.block(0, -2.19, 3.67, 20.04, 0.22, 0.317, RED)
    p.block(0, -2.21, 3.95, 9.07, 0.347, 2.01, 0x293761)
    lettering(p, "KASSE", -2.617, -2.53, 5.78, 0.176, LIGHT)
    for j in range(49):
        p.dot(-9.88 + j * 0.411, -2.413, 3.813, 0.119, LIGHT)
    for s in (-1, 1):
        x = 3.467 * s
        for i in range(16):
            a = i * tau / 16
            p.dot(x + 0.598 * cos(a), -2.436, 4.921 + 0.598 * sin(a), 0.168, GOLD)
        p.circle(x, -2.49, 4.919, 0.509, 0x823411)
        p.circle(x, -2.52, 4.92, 0.338, LIGHT)
        pole(p, s * 9.091, -1.56, 6.919)
    # Coloured lamps run parallel to the lane with a dip in each span.
    for d, side in (
        (10173, -1),
        (10203, -1),
        (10233, -1),
        (10263, -1),
        (10141, 1),
        (10171, 1),
        (10201, 1),
        (10231, 1),
        (10261, 1),
    ):
        p = Plot(k, art, d, side * 8.09, turn=0 if side > 0 else pi)
        p.block(-15, 0, -0.43, 0.174, 0.174, 6.89, 0x483644)
        p.block(15, 0, -0.43, 0.174, 0.174, 6.89, 0x483644)
        for h in (6.41, 5.68):
            pts = [
                (i * 0.75, 0, h - 1.59 + 0.0079 * (i * 0.75) ** 2)
                for i in range(-20, 21)
            ]
            p.beamline(pts, BARK, 0.019)
            for j, (x, y, z) in enumerate(pts):
                p.disc(
                    x,
                    y,
                    z - 0.197,
                    0.088,
                    0.178,
                    (GOLD, LIGHT, 0xFD412A, CREAM)[j % 4],
                    6,
                )


def church(k, art):
    p = Plot(k, art, 10413, -123, turn=-1.32)
    for x, y, apex in ((0, 0, 97), (-25, -5, 76), (26, 11, 76)):
        h = apex * 0.65
        p.block(x, y, -2, 15.4, 15.7, h + 2, 0x8E5546)
        for z in (0.42, 0.71, 0.93):
            p.block(x, y + 0.02, h * z, 16.21, 16.6, 1.48, 0xC08054)
        for j in range(-1, 2):
            p.block(x + j * 3.88, y - 8.03, 0.53 * h, 2.52, 0.48, 0.17 * h, 0x342431)
        p.circle(x, y - 8.11, 0.831 * h, 4.38, GOLD, 24)
        p.circle(x, y - 8.14, 0.831 * h, 3.94, 0x263C4C, 24)
        p.bar(
            (x, y - 8.31, h * 0.831), (x + 2.6, y - 8.31, h * 0.831 + 1.54), 0.39, GOLD
        )
        p.bar((x, y - 8.31, h * 0.831), (x, y - 8.31, h * 0.831 - 2.33), 0.31, GOLD)
        p.art.tube(p.p(x, y, h), 11.63, 6.1, 4.1, lin(0x4C8F83), lin(0x245A5C), 8)
        p.art.tube(
            p.p(x, y, h + 4), 6.13, 0.33, apex - h - 4, lin(0x163235), lin(0x224649), 8
        )
        p.bar((x, y, apex - 0.38), (x, y, apex + 3.23), 0.44, GOLD)
        p.bar((x - 1.16, y, apex + 2.31), (x + 1.16, y, apex + 2.31), 0.44, GOLD)


def scenery(k):
    art = Painted(k, "WiesnStreet")
    stalls = pictured(k, "WiesnStalls")
    band = pictured(k, "Blaskapelle")
    avenue(k, art, stalls)
    waiting_groups(k, art)
    bandstand(k, art, band)
    concert(k, art, band)
    market(k, art, stalls)
    coaster(k, art)
    kasse(k, art)
    church(k, art)
    return {"efforts": 0}
