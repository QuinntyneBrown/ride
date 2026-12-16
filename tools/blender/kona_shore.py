"""Roadside buildings, athletes' support tables and the Aliʻi Drive course dressing."""

import math

from bondi import words
from iten_landmarks import picture, pictured
from worldkit import Painted, lin

CREAM = 0xFFEDCB
STEEL = 0x838C9B
INK = 0x202333
GLASS = 0x20405A
AQUA = 0x0FB5AF
RED = 0xE23343
GOLD = 0xFFD54B


class Site:
    """Place a rigid assembly in a local frame with seaward positive, metres above the road."""

    def __init__(self, k, art, d, yaw=0):
        self.art = art
        self.origin = k.road.pos(d)
        ahead = k.road.pos(d + 1)
        self.a = math.atan2(ahead[1] - self.origin[1], ahead[0] - self.origin[0]) + yaw
        self.cs, self.sn = math.cos(self.a), math.sin(self.a)

    def p(self, x, y, z):
        a, b, c = self.origin
        return a + self.cs * x - self.sn * y, b + self.sn * x + self.cs * y, c + z

    def box(self, x, y, z, l, w, h, tone, turn=0):
        self.art.box(self.p(x, y, z), (l, w, h), self.a + turn, lin(tone))

    def roof(self, x, y, z, l, w, h, tone):
        self.art.roof(self.p(x, y, z), l, w, h, self.a, lin(tone))

    def tube(self, x, y, z, r, s, h, tone, n=8):
        self.art.tube(self.p(x, y, z), r, s, h, lin(tone), lin(tone), n, lin(tone))

    def panel(self, pts, tone):
        self.art.face([self.p(*p) for p in pts], (lin(tone),) * len(pts))

    def text(self, label, x, y, z, h, w, tone=CREAM, side=0):
        direction = (self.sn, -self.cs, 0) if not side else (self.cs * side, self.sn * side, 0)
        words(self.art, label, self.p(x, y, z), direction, (0, 0, 1), h, w, tone)


def airport(k, art):
    s = Site(k, art, 210)
    # Tapered base, flared corbel, service gallery, angled cab and a projecting cap.
    for z, r, top, height, tone in (
        (-5, 4.9, 3.5, 23, 0xE9DFBF),
        (18, 3.5, 6.3, 3, 0xF1E8D3),
        (21, 6.3, 6.3, 3, 0xEDE7D7),
        (24, 6.8, 6.8, 0.55, INK),
        (24.55, 4.8, 5.65, 3.85, GLASS),
        (28.4, 6.25, 6.25, 0.65, INK),
        (29.05, 5.8, 4.8, 1.15, CREAM),
    ):
        s.tube(0, 62, z, r, top, height, tone, 12)
    for j in range(12):
        a = j * math.tau / 12
        s.box(6.14 * math.cos(a), 62 + 6.14 * math.sin(a), 22, 0.16, 1.2, 1.06, GLASS, a)
        s.tube(5 * math.cos(a), 62 + 5 * math.sin(a), 24.55, 0.09, 0.11, 3.86, 0x95B2BD)
        if j % 3 == 0:
            s.tube(3 * math.cos(a), 62 + 3 * math.sin(a), 30, 0.075, 0.04, 2 + j * 0.24, STEEL)
    for d, y, l in ((130, 79, 37), (180, 95, 47), (260, 58, 67), (332, 64, 51), (407, 51, 36)):
        s = Site(k, art, d)
        s.box(0, y, -5, l, 18, 10, 0xE7DABF)
        s.roof(0, y, 5, l, 18, 2, 0xFFF2DF)
        s.box(0, y - 9, 2, l - 1, 0.13, 1.85, GLASS)
        for j in range(-int(l / 2) + 2, int(l / 2), 6):
            s.box(j, y - 9.3, -1, 0.38, 0.5, 6, CREAM)
    s = Site(k, art, 119)
    for y in (8.1, 11.3):
        s.box(0, y, -1, 0.12, 0.12, 5, STEEL)
    s.box(0, 9.7, 2, 0.17, 4.55, 2.35, CREAM)
    s.box(-0.10, 9.7, 2.08, 0.06, 4.39, 2.19, 0x0B6958)
    s.text("KEAHOLE", -0.15, 9.7, 3.65, 0.57, 3.87)
    s.text("AIRPORT", -0.15, 9.7, 2.73, 0.54, 3.87)


def highway(k, art):
    # Keep the reflector buttons flush to within two centimetres of the paint.
    for d in range(0, 9480, 12):
        s = Site(k, art, d)
        for y in (-3.82, 0, 3.82):
            s.box(0, y, 0.018, 0.22, 0.112, 0.018, GOLD if not y else CREAM)
    for d in (104, 824, 2130, 3258, 3932, 5690, 6878, 8090):
        s = Site(k, art, d)
        y = -7.23
        s.box(0, y, -0.5, 0.09, 0.095, 3.92, STEEL)
        s.box(0, y, 1.56, 0.072, 1.22, 1.25, INK)
        s.box(0, y, 2.85, 0.08, 1.19, 0.48, CREAM)
        s.text("NORTH", -0.06, y, 3.08, 0.24, 1.08, INK)
        s.tube(0, y, -0.44, 0.11, 0.09, 0.36, INK)
        # Wind the shield toward the approaching rider and keep it in front of the post.
        rim = [
            (-0.48, 1.69),
            (-0.54, 1.85),
            (-0.15, 2.64),
            (0, 2.70),
            (0.15, 2.64),
            (0.54, 1.85),
            (0.48, 1.69),
        ]
        for a, b in zip(rim, rim[1:] + rim[:1]):
            s.panel([(-0.08, y, 2.01), (-0.08, y + a[0], a[1]), (-0.08, y + b[0], b[1])], 0xF9F4E5)
        s.text("19", -0.11, y, 2.02, 0.49, 0.76, INK)

    # Slack wire spans follow the undulations. Turn the poles inland before Hāwī.
    for start, end, side in (
        (275, 1380, -1),
        (1770, 4290, -1),
        (4400, 4750, -1),
        (5930, 6900, 1),
        (7490, 9090, -1),
    ):
        last = None
        old_y = 0
        for d in range(start, end, 48):
            s = Site(k, art, d)
            y = side * (12.2 + math.sin(d / 114))
            s.tube(0, y, -3, 0.224, 0.135, 13, 0x664431, 6)
            s.box(0, y, 9.1, 0.2, 3.25, 0.22, 0x725343)
            for v in (-1.42, 1.42):
                s.tube(0, y + v, 9.31, 0.09, 0.09, 0.24, 0xA1B3BA, 5)
                if last:
                    a, b = last.p(0, old_y + v, 9.55), s.p(0, y + v, 9.55)
                    p = a
                    for j in range(1, 7):
                        t = j / 6
                        x1, y1, z1 = p
                        x2, y2, z2 = [m * (1 - t) + n * t for m, n in zip(a, b)]
                        z2 -= 4.3 * t * (1 - t)
                        p = (x2, y2, z2)
                        art.face(
                            ((x1, y1, z1 - 0.031), (x2, y2, z2 - 0.031), p, (x1, y1, z1)),
                            (lin(0x352F32),) * 4,
                        )
            last, old_y = s, y
    for start, end in ((3620, 4110), (4210, 4690), (5240, 5540)):
        for d in range(start, end, 6):
            s = Site(k, art, d)
            s.box(0, 10, -0.66, 0.21, 0.19, 1.76, 0x835842)
            for z in (0.44, 0.91):
                s.box(3, 9.87, z, 6.09, 0.12, 0.13, 0xEECE94)
    for start, end in ((6650, 7020), (7170, 7315), (7390, 7670), (8090, 8350), (8700, 9090)):
        for d in range(start, end, 4):
            s = Site(k, art, d)
            s.box(0, 6.99, -0.55, 0.18, 0.2, 1.32, 0x5B504B)
            s.box(2, 6.81, 0.48, 4.06, 0.12, 0.28, STEEL)
            s.box(2, 6.76, 0.72, 4.08, 0.16, 0.07, 0xD1D7D2)
            if d % 5 == 0:
                s.box(-0.12, 6.76, 0.54, 0.09, 0.2, 0.17, GOLD)


def light(k, art):
    s = Site(k, art, 7336)
    # A low promontory carries the light a little out into the bay.
    y = 27
    for x, v, r, z in ((0, y, 8, -0.55), (-4, 23, 6, -0.85), (5, 29, 6, -1.33), (9, 32, 4, -2)):
        s.tube(x, v, -8, r, r * 0.72, 8 + z, 0x3D363C, 9)
    s.box(0, y, -1, 3.6, 3.6, 0.71, 0xB9B2A0)
    for j in range(4):

        def pt(n, r, z):
            a = math.pi / 4 + n * math.pi / 2
            return (math.cos(a) * r, y + math.sin(a) * r, z)

        s.panel(
            [pt(j, 1.8, -0.3), pt(j + 1, 1.8, -0.3), pt(j + 1, 0.77, 4.55), pt(j, 0.77, 4.55)], 0xFFF8E7
        )
    s.box(0, y, 4.5, 2.5, 2.5, 0.18, CREAM)
    s.tube(0, y, 4.68, 0.42, 0.33, 1.1, CREAM)
    s.tube(0, y, 5.78, 0.41, 0.41, 0.53, GLASS)
    s.tube(0, y, 6.31, 0.46, 0.12, 0.23, INK)
    for side in (-1, 1):
        for v in (-1, 0, 1):
            s.box(side * 1.12, y + v, 4.68, 0.054, 0.054, 0.83, INK)
        s.box(side * 1.12, y, 5.5, 0.071, 2.2, 0.078, INK)
        s.box(0, y + side * 1.05, 5.5, 2.28, 0.071, 0.078, INK)
        s.box(-0.93, y + side * 0.26, 1.91, 0.055, 0.055, 2.66, STEEL)
    for i in range(9):
        s.box(-0.93, y, 2 + i * 0.29, 0.062, 0.57, 0.036, STEEL)


def storefronts(k, art, start, count, side, finish=False):
    palette = (0x5498A7, 0xD9AD76, 0xBBE1D4, 0xFFD986, 0xEFE6D6, 0x8DC4B2)
    for i in range(count):
        d = start + i * 16
        s = Site(k, art, d)
        y = side * (17.2 if not finish else 15.3)
        shade = (0x237061, 0x9D3E40, 0x155466)[i % 3]
        tone = palette[i % len(palette)]
        h = 6.7 if i % 3 != 1 else 4.55
        s.box(0, y, -2.3, 15.9, 10, h + 2.3, tone)
        s.roof(0, y, h, 16, 10, 1.65, shade)
        front = y - 5 * side
        s.box(0, front, 0.01, 15.9, 0.25, h + 0.49, tone)
        s.box(0, front, h + 0.4, 16, 0.55, 0.29, shade)
        s.box(0, front, h + 0.12, 16, 0.44, 0.13, CREAM)
        s.box(0, front - 0.97 * side, 2.89, 16, 2.64, 0.24, shade)
        s.box(0, front - 2.31 * side, 2.70, 16, 0.18, 0.25, CREAM)
        s.box(0, front - 1.1 * side, -1.2, 16, 3.64, 1.32, 0xBAA88E)
        for j in (-6, -3, 0, 3, 6):
            s.box(j, front - 0.16 * side, 0.14, 2.66, 0.12, 2.32, GLASS)
            s.box(j, front - 2.14 * side, 0.01, 0.18, 0.18, 2.9, 0xB64338 if i % 2 else CREAM)
            if h > 5:
                s.box(j, front - 0.17 * side, 3.82, 1.96, 0.14, 1.91, 0xFDE9BB)
                s.box(j, front - 0.26 * side, 3.94, 1.7, 0.12, 1.63, 0x24484D)
                s.box(j, front - 0.34 * side, 3.94, 0.085, 0.08, 1.65, CREAM)
                s.box(j, front - 2.1 * side, 3.08, 0.105, 0.105, 1.03, shade)
        if h > 5:
            for up in (3.35, 4.0):
                s.box(0, front - 2.1 * side, up, 16, 0.13, 0.1, shade)
            for j in range(31):
                s.box(j * 0.5 - 7.5, front - 2.1 * side, 3.34, 0.06, 0.052, 0.65, CREAM)
        for j in (-6, -3, 0, 3, 6):
            s.box(j, front - 0.23 * side, 1.78, 2.67, 0.07, 0.082, CREAM)
            s.box(j + 0.21, front - 0.23 * side, 0.14, 0.085, 0.07, 2.31, CREAM)
            s.box(j - 0.95, front - 0.23 * side, 1.9, 0.61, 0.07, 0.42, 0x216478)
        if i % 3 == 0:
            sign = (
                ("KONA", "CAFE", "MARKET")[(i // 3) % 3]
                if finish
                else ("HAWI", "KOHALA", "CAFE")[(i // 3) % 3]
            )
            s.box(0, front - 2.32 * side, 2.54, 6, 0.2, 0.75, shade)
            s.text(sign, 0, front - 2.445 * side, 2.89, 0.48, 5.55, CREAM, side)


def spectator(crowd, s, x, y, z, size, index, staff=False):
    width = 0.48 * size
    dx = width * 0.72
    dy = width * (-0.69 if y > 0 else 0.69)
    corners = [
        s.p(x - dx, y - dy, z),
        s.p(x + dx, y + dy, z),
        s.p(x + dx, y + dy, z + size),
        s.p(x - dx, y - dy, z + size),
    ]
    u = index * 0.25
    v = 0.5 if staff else 0
    picture(crowd, corners, [(u, v), (u + 0.25, v), (u + 0.25, v + 0.5), (u, v + 0.5)])


def aid(k, art, crowd):
    storefronts(k, art, 4814, 17, 1)
    storefronts(k, art, 4822, 16, -1)
    for i, d in enumerate(range(4862, 5023, 20)):
        s = Site(k, art, d)
        shade = (0xE5E9D9, 0xED5832, 0x18819A)[i % 3]
        for y in (7.6, 10.6):
            for x in (-2.2, 2.2):
                s.box(x, y, -0.23, 0.065, 0.065, 2.56, 0xDADBD2)
        s.box(0, 9.1, 2.21, 5.41, 4.36, 0.35, shade)
        s.roof(0, 9.1, 2.52, 5.28, 4.28, 1.08, shade)
        s.box(0, 6.88, 2.07, 4.71, 0.07, 0.52, INK)
        s.text("WATER" if i % 2 == 0 else "ICE", 0, 6.81, 2.3, 0.36, 4.21, CREAM, 1)
        s.box(0, 7.4, 0.69, 4.65, 0.9, 0.12, CREAM)
        s.box(0, 6.93, 0.09, 4.65, 0.06, 0.62, 0x168C91)
        for x in (-1.9, 1.9):
            for y in (7.1, 7.7):
                s.box(x, y, -0.25, 0.11, 0.09, 1, INK)
        for n in range(12):
            x = -1.9 + n * 0.23
            s.tube(x, 7.31, 0.81, 0.078, 0.073, 0.22, 0xFB647D if i % 2 else 0xBADFE9, 6)
            s.tube(x, 7.31, 1.03, 0.05, 0.04, 0.06, CREAM, 6)
        s.box(1.62, 7.42, 0.81, 0.9, 0.65, 0.53, 0x1788B7)
        s.box(1.62, 7.42, 1.34, 0.95, 0.68, 0.09, CREAM)
        for j in range(3):
            spectator(crowd, s, j * 1.4 - 1.7, 8.34, -0.18, k.rng.uniform(1.7, 1.96), (i + j) % 4, True)
            s.tube(4 + j * 0.89, 8, -0.27, 0.31, 0.38, 1, 0x174965, 7)
        for j in range(5):
            x = j * 4 - 1
            s.box(x, 5.42, -0.035, 0.46, 0.46, 0.056, INK)
            s.tube(x, 5.42, 0, 0.17, 0.04, 0.67, 0xFF641B)
            for z in (0.24, 0.43):
                r = 0.18 - 0.19 * z
                s.tube(x, 5.42, z, r, r - 0.016, 0.083, CREAM)


def church(k, art):
    s = Site(k, art, 9470)
    s.box(17, -16, -3.15, 36.6, 14.6, 12.92, 0x625959)
    s.roof(17, -16, 9.77, 36.6, 14.6, 5.82, 0x393744)
    for x in range(2, 35, 4):
        s.box(x, -8.61, 1.41, 2.06, 0.26, 6.18, CREAM)
        s.box(x, -8.46, 1.57, 1.76, 0.12, 5.86, 0x2E4449)
        s.box(x, -8.36, 1.56, 0.12, 0.07, 5.9, 0xF7EAD8)
        for j in range(5):
            s.box(x, -8.34, 2.55 + j, 1.76, 0.05, 0.075, CREAM)
    s.box(-1, -16, -1, 5, 6.6, 14.63, 0x635D5E)
    s.box(-3.61, -16, 0, 0.26, 3.11, 5.23, CREAM)
    s.box(-3.8, -16, 0, 0.13, 2.59, 4.96, 0x4B3930)
    s.box(0, -16, 12.5, 6.2, 6.2, 4.55, 0xFFF5DC)
    for z in (12.61, 16.81):
        s.box(0, -16, z, 6.86, 6.86, 0.44, CREAM)
    for a in (-2.82, 2.82):
        for b in (-2.82, 2.82):
            s.tube(a, -16 + b, 17.25, 0.48, 0.26, 1.29, CREAM, 4)
            s.tube(a, -16 + b, 18.54, 0.36, 0.02, 1.65, 0xFFF9E9, 4)
    s.tube(0, -16, 17, 2.77, 2.58, 5.63, 0xFFFCEF, 8)
    for j in range(8):
        a = math.tau * (j + 0.5) / 8
        x, y = math.cos(a) * 2.57, math.sin(a) * 2.57 - 16
        s.box(x, y, 18, 0.18, 1.45, 3.58, 0x294252, a)
        for h in range(8):
            s.box(x * 1.047, -16 + (y + 16) * 1.047, 18.05 + h * 0.46, 0.085, 1.49, 0.10, CREAM, a)
    s.tube(0, -16, 22.6, 2.97, 2.97, 0.43, CREAM)
    s.tube(0, -16, 23.03, 2.86, 0.18, 10.52, 0xF8EDE2)
    s.tube(0, -16, 33.55, 0.11, 0.1, 0.9, GOLD)


def lei(s, x, y, z, r, seed):
    # Open petals around a contrasting throat, against a fan of split leaves.
    for j in range(6):
        a = j * math.tau / 6 + seed
        b = math.cos(a) * r
        c = math.sin(a) * r
        s.panel(
            [
                (x, y, z),
                (x - 0.09, y + b - c * 0.42, z + c + b * 0.42),
                (x, y + 2 * b, z + 2 * c),
                (x + 0.08, y + b + c * 0.42, z + c - b * 0.42),
            ],
            0x178166 if j % 2 else 0x075A47,
        )
    for j in range(5):
        a = j * math.tau / 5 + seed
        b = math.cos(a) * r
        c = math.sin(a) * r
        s.panel(
            [
                (x - 0.19, y, z),
                (x - 0.26, y + b * 0.65 - c * 0.49, z + c * 0.65 + b * 0.49),
                (x - 0.23, y + b * 1.06, z + c * 1.06),
                (x - 0.13, y + b * 0.65 + c * 0.49, z + c * 0.65 - b * 0.49),
            ],
            (0xFB3765, 0xFFAE28, 0xFFF7CB, 0xFE6D35)[seed % 4],
        )
    s.box(x - 0.27, y, z - r * 0.17, 0.15, r * 0.34, r * 0.34, GOLD)


def finish(k, art, crowd):
    church(k, art)
    storefronts(k, art, 9292, 9, -1, True)
    storefronts(k, art, 9520, 29, -1, True)
    for d in range(9220, 9988, 8):
        s = Site(k, art, d)
        s.box(4, 15, -2.4, 8.14, 1.28, 3.18, 0x635851)
        s.box(4, 15, 0.74, 8.12, 1.48, 0.17, 0xEBDBC5)
        s.box(4, 10.2, -1.42, 8.15, 8.1, 1.46, 0xAD9F90)
        if d % 24 == 4 and d < 9580:
            s.tube(0, 12.4, 0.02, 0.072, 0.072, 2.98, 0x5F4431)
            s.tube(0, 12.4, 2.49, 1.95, 0.1, 0.73, 0xFFE4AF)
            s.tube(0, 12.4, 0.02, 0.36, 0.58, 0.89, 0x735448)

    # Seaward tribune rises away from the chute.
    for i in range(13):
        s = Site(k, art, 9724 + i * 8)
        for j in range(5):
            z = 0.3 + j * 0.58
            y = 8.8 + j * 1.06
            s.box(0, y, -1, 8.18, 1.15, z + 1, 0x283549)
            for a in range(7):
                spectator(crowd, s, a * 1.12 - 3.55, y, z, k.rng.uniform(1.47, 1.84), (a + i + j) % 4)
        for j in (-3.9, 3.9):
            s.tube(j, 13, 0.04, 0.07, 0.07, 5.7, CREAM, 6)
            s.tube(j, 8.25, 0.04, 0.05, 0.05, 5.7, CREAM, 6)
        s.box(0, 11.17, 5.68, 8.1, 6, 0.12, CREAM)
        s.roof(0, 11.17, 5.79, 8.05, 6.18, 0.8, 0x107078)
        s.box(0, 8.15, 5.28, 8.1, 0.13, 0.48, 0x137B83)

    for i, d in enumerate(range(9496, 9920, 4)):
        s = Site(k, art, d)
        for side in (-1, 1):
            y = side * 5.85
            s.box(2, y, -0.24, 4.04, 0.13, 1.33, INK if i % 4 < 3 else 0x147D88)
            s.box(2, y, 1.06, 4.08, 0.154, 0.06, 0xEEE2D5)
            s.box(0, y, -0.04, 0.11, 0.28, 1.18, STEEL)
            if i % 3 == 1:
                s.text("KONA", 1.9, y - side * 0.095, 0.60, 0.45, 3.26, CREAM, side)
            else:
                for j in range(4):
                    x = 0.5 + j * 0.87
                    v = y - side * 0.10
                    s.panel(
                        [(x, v, 0.18), (x + 0.55, v, 0.18), (x + 0.88, v, 0.9), (x + 0.33, v, 0.9)],
                        AQUA if j % 2 else 0xF95A53,
                    )
            if abs(d - 9852) > 5 and abs(d - 9548) > 4:
                for j in range(5):
                    spectator(
                        crowd,
                        s,
                        j * 0.85,
                        side * k.rng.uniform(6.42, 7.44),
                        -0.14,
                        k.rng.uniform(1.63, 1.96),
                        k.rng.randrange(4),
                    )

    # Anchor the runtime pennants by their luff, omitting poles on the finish structure.
    for i in range(32):
        if i == 29:
            continue
        s = Site(k, art, 9503 + i * 12)
        for side in (-1, 1):
            s.tube(0, side * 6.065, -0.22, 0.055, 0.04, 4.08, CREAM, 6)
            s.tube(0, side * 6.065, 3.86, 0.07, 0.048, 0.098, GOLD, 6)

    for station in (9548, 9852):
        s = Site(k, art, station)
        end = station == 9852
        h = 5.3 if end else 4.91
        base = AQUA if end else 0x193453
        for side in (-1, 1):
            y = side * 6.54
            s.box(0, y, -0.4, 2.1, 2.94, h + 1, INK)
            s.box(-0.33, y, 0.1, 1.68, 2.65, h + 0.2, base)
            s.box(-1.21, y - side * 1.15, 0.09, 0.22, 0.17, h, CREAM)
            for i in range(7):
                lei(s, -1.5, y + side * math.sin(i * 2) * 0.46, 0.47 + i * 0.81, 0.57 if end else 0.42, i)
            for i in range(9):
                s.box(-1.6 - i * 0.9, side * 5.45, 0, 0.91, 0.71, 0.45, INK)
                lei(s, -2.05 - i * 0.9, side * 5.46, 0.69, 0.29, i + 2)
        s.box(0, 0, h, 2.4, 16.02, 2.33, base)
        s.box(-1.26, 0, h + 0.11, 0.23, 10.01, 2.05, INK)
        s.text("KONA" if end else "ALIʻI DRIVE", -1.41, 0, h + 1.23, 1.04, 9.32, 0xFFFFF9)
        if end:
            # The display itself counts elapsed ride seconds at runtime.
            s.box(-1.33, 0, h - 0.54, 0.46, 4.88, 1.08, 0xCDB588)
            s.box(-1.53, 0, h - 0.45, 0.18, 4.71, 0.9, 0x121523)
            for side in (-1, 1):
                s.text("FINISH", -1.43, side * 3.73, h + 0.6, 0.44, 2.14, GOLD)
            s.box(0, 0, 0.041, 1.1, 9.93, 0.013, 0xECEBE0)
        for i in range(22):
            lei(
                s,
                -1.53,
                -7.41 + i * 0.706,
                h + 2.76 + 0.095 * math.sin(i),
                0.47 + 0.11 * math.sin(5 * i),
                i,
            )


def scenes(k):
    art = Painted(k)
    crowd = pictured(k, "KonaFans")
    airport(k, art)
    highway(k, art)
    aid(k, art, crowd)
    light(k, art)
    finish(k, art, crowd)
