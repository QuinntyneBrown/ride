"""Decorative work on Bay Street. Local X advances along the street, Y runs to its left."""

from itertools import pairwise
from math import cos, hypot, pi, sin, tau

from worldkit import Painted, lin

IVORY, AQUA, GOLD = 0xFFF4DB, 0x28B7BA, 0xFFCB3B
INK, WHITE = 0x243047, 0xFFFCF4
SEATING = ((-40, 300), (2150, 2490), (4590, 4930), (7040, 7150), (9320, 9630))


def seating(d):
    return any(a < d < b for a, b in SEATING)


class BayStreet:
    def __init__(self, k, bearing):
        self.k = k
        self.art = Painted(k)
        self.pos = k.road.pos
        self.bearing = bearing
        self.rng = k.rng

    def atlas(self, name):
        mesh = type(self.k.B["terrain"])(name, "terrain")
        mesh.colours = []
        mesh.uvs = []
        self.k.B[name] = mesh
        return mesh

    def panel(self, mesh, start, end, y, bottom, top, u=0, span=1):
        # Viewers look along +Y on the left, -Y on the right. Keep lettering
        # readable on BOTH sides. The glTF exporter converts V to a top origin.
        if y < 0:
            start, end = end, start
        corners = [self.pos(x, y, z) for x, z in ((start, bottom), (end, bottom), (end, top), (start, top))]
        mesh.faces.append(tuple(mesh.v(q) for q in corners))
        mesh.colours.extend([(1, 1, 1, 1)] * 4)
        mesh.uvs.extend(((u + 0.0008, 0), (u + span - 0.0008, 0), (u + span - 0.0008, 1), (u + 0.0008, 1)))

    def box(self, d, y, z, w, depth, h, colour):
        self.art.box(self.pos(d, y, z), (w, depth, h), self.bearing(d), lin(colour))

    def roof(self, d, y, z, w, depth, rise, colour):
        self.art.roof(self.pos(d, y, z), w, depth, rise, self.bearing(d), lin(colour))

    def post(self, d, y, z, h, r, colour, top=None):
        self.art.tube(
            self.pos(d, y, z), r, top if top is not None else r, h, lin(colour), lin(colour), 8, lin(colour)
        )

    def face(self, colour, *points):
        self.art.face(tuple(self.pos(*pt) for pt in points), (lin(colour),) * len(points))

    def band(self, y, x0, z0, x1, z1, width, colour):
        """A flat brace, diagonal or sloping trim on a building front."""
        scale = width * 0.5 / hypot(x1 - x0, z1 - z0)
        u, v = scale * (z1 - z0), scale * (x0 - x1)
        self.face(colour, (x0 + u, y, z0 + v), (x1 + u, y, z1 + v), (x1 - u, y, z1 - v), (x0 - u, y, z0 - v))

    def gable(self, d, y, z, half, h, colour):
        self.face(colour, (d - half, y, z), (d + half, y, z), (d, y, z + h))
        for side in (-1, 1):
            self.band(y - 0.06 * (1 if y > 0 else -1), d + side * (half + 0.15), z - 0.09, d, z + h, 0.24, WHITE)

    def shops(self):
        shops = self.atlas("BayStreetShops")
        for side in (-1, 1):
            d = -65
            while d < self.k.length + 80:
                width = self.rng.uniform(10.4, 15.6)
                mid = d + width / 2
                d += width
                if side == 1 and (7170 < mid < 7355 or mid > 11600):
                    continue
                tall = self.rng.choice((6.75, 7.7, 8.4))
                front = side * self.rng.uniform(10.7, 11.8)
                colour = self.rng.choice((0xF7B4AB, 0xFFD18F, 0x67BDB3, 0x9FBFCC, 0xFAD292))
                self.box(mid, front + side * 3.5, -0.2, width - 0.09, 7, tall + 0.2, colour)
                self.roof(mid, front + side * 3.5, tall, width - 0.3, 7.2, 1.42, 0x6A7279)
                # The atlas has four upright, narrow two-storey shops. Divide
                # a long wall into adjacent shops and project a gallery over it.
                bays = 3 if width > 13 else 2
                for j in range(bays):
                    x = mid - width / 2 + j * width / bays
                    self.panel(
                        shops,
                        x,
                        x + width / bays - 0.08,
                        front - side * 0.13,
                        0.16,
                        tall,
                        self.rng.randrange(4) / 4,
                        0.25,
                    )
                rail = front - side * 1.86
                self.box(mid, front - side * 0.95, 3.05, width, 2.18, 0.24, IVORY)
                self.box(mid, rail, 4.08, width, 0.17, 0.13, WHITE)
                for j in range(5):
                    x = mid - width * 0.495 + j * width * 0.247
                    self.box(x, rail, 0.15, 0.22, 0.22, 4, IVORY)
                    if j != 4:
                        for a, b in ((3.27, 4.14), (4.14, 3.27)):
                            self.band(rail, x, a, x + width * 0.247, b, 0.12, WHITE)
                if seating(mid) or self.rng.random() < 0.13:
                    self.verandah(mid, width, rail, side, tall, colour)
            for d in range(18, int(self.k.length), 58):
                if side == 1 and (7220 < d < 7295 or 12095 < d < 12185):
                    continue
                self.k.lamp(self.k.road.index(d), side * 5.27, "bulb", 7.4)
                self.k.light(self.pos(d, side * 4.3, 0.19), "bulb", 13, 0.82)

    def verandah(self, d, w, y, side, tall, colour):
        self.box(d, y + side * 0.9, tall - 0.03, w, 2.18, 0.22, WHITE)
        self.gable(d, y, tall, w * 0.42, 2.38, colour)
        self.box(d, y - side * 0.09, tall + 0.49, 1.55, 0.12, 0.84, IVORY)
        for j in range(4):
            self.band(
                y - side * 0.17, d - 0.63, tall + 0.64 + j * 0.18, d + 0.63, tall + 0.64 + j * 0.18, 0.105, INK
            )
        for j in range(5):
            x = d - w * 0.495 + j * w * 0.247
            self.box(x, y, 4.16, 0.16, 0.16, tall - 4.12, WHITE)
            if j == 4:
                continue
            for i in range(8):
                a = i * pi / 8
                b = a + pi / 8
                mid = x + w * 0.1235
                self.band(
                    y,
                    mid + w * 0.1235 * cos(a),
                    tall - 0.9 + 0.86 * sin(a),
                    mid + w * 0.1235 * cos(b),
                    tall - 0.9 + 0.86 * sin(b),
                    0.16,
                    WHITE,
                )

    def stands(self):
        seats = self.atlas("BayStreetStands")
        for start, end in SEATING:
            for d in range(start, end, 11):
                for side in (-1, 1):
                    for row in range(2):
                        base = 0.43 + row * (1.1 + 0.17 * cos(d))
                        y = side * (6.24 + row * 1.36)
                        self.box(d, y + 0.36 * side, 0.16, 10.93, 1.38, base - 0.16, INK)
                        for j in range(2):
                            x = d - 5.45 + j * 5.42
                            self.panel(seats, x, x + 5.41, y, base, base + 2.59 + 0.13 * sin(x))
                    # Alternating cloth panels hang below the rails and hide
                    # the supports without passing through the spectators.
                    self.box(d, side * 5.42, 0.18, 10.95, 0.08, 0.63, AQUA if (d // 11) % 2 else INK)
                    self.box(d, side * 5.42, 0.78, 10.95, 0.1, 0.08, GOLD)
                    self.box(d, side * 5.41, 1.18, 11, 0.09, 0.1, IVORY)
                    for x in (-5.42, -2.73, 0, 2.73, 5.42):
                        self.box(d + x, side * 5.42, 0.15, 0.08, 0.11, 1.1, IVORY)
                    # The stepped seats break every other bay for the stairs.
                    if d % 33 == start % 33 and not 76 < d < 93:
                        for y in (5.44, 6.97):
                            self.box(d, side * y, 0.14, 0.126, 0.14, 3.83, IVORY)
                        for level in (0.16, 1.42, 2.84):
                            self.box(d, side * 6.25, level, 0.11, 1.67, 0.094, INK)
                        for i in range(5):
                            self.box(d, side * (5.53 + 0.278 * i), 0.17 + i * 0.198, 0.78, 0.298, 0.181, 0x578286)
                    for x in (-3.84, 1.64):
                        self.band(side * 5.337, d + x - 0.94, 0.53, d + x + 0.94, 0.53, 0.06, GOLD)
                        self.band(side * 5.337, d + x - 0.71, 0.37, d + x + 0.71, 0.37, 0.061, WHITE)
                if d % 33 == start % 33:
                    self.festoon(d)

    def festoon(self, d):
        # Two ranks of floodlights and a shallow arc of pennants.
        for side in (-1, 1):
            y = side * 5.59
            self.post(d, y, 0.15, 7.35, 0.088, INK)
            self.box(d, y, 6.73, 0.18, 1.48, 0.76, INK)
            for i in range(3):
                for j in range(2):
                    self.box(d - 0.13, y + (i - 1) * 0.44, 6.77 + j * 0.34, 0.12, 0.38, 0.28, WHITE)
            self.k.light(self.pos(d - 0.32, y, 7.12), "bulb", 8, 1.2)

        def drop(y):
            return 5.87 + 0.036 * y * y

        for j in range(16):
            y = -5.6 + j * 0.7
            a, b = (d, y, drop(y)), (d, y + 0.7, drop(y + 0.7))
            self.face(INK, a, b, (d, y + 0.7, b[2] + 0.045), (d, y, a[2] + 0.045))
            self.face((GOLD, AQUA, WHITE, 0xFE5082)[j % 4], a, b, (d + 0.12, y + 0.3, drop(y + 0.3) - 0.61))

    def palm(self, d, y, h):
        self.post(d, y, 0.12, h, 0.29, 0x7D6957, 0.18)
        self.post(d, y, h - 0.98, 1.35, 0.23, 0x709341)
        for j in range(14):
            a = j * 2.4
            ux, uy = cos(a), sin(a)
            length = 3.24 + (j % 4) * 0.33
            droop = 1.8 - (j % 3) * 1.5

            def p(t, w, length=length, ux=ux, uy=uy, droop=droop):
                radius = length * t
                return (
                    d + radius * ux - uy * w,
                    y + radius * uy + ux * w,
                    h + 0.24 + 4.8 * t * (1 - t) - droop * t * t,
                )

            for n in range(4):
                a0, a1 = n / 4, (n + 1) / 4
                for sign in (-1, 1):
                    self.face(
                        (0x248854, 0x4D9945, 0x5EAD58)[j % 3],
                        p(a0, 0),
                        p(a0 + 0.04, 0.49 * sign * sin(a0 * pi)),
                        p(a1 + 0.04, 0.49 * sign * sin(a1 * pi)),
                        p(a1, 0),
                    )
            for n in range(5):
                a0 = 0.3 + n * 0.13
                for sign in (-1, 1):
                    self.face(0x389656, p(a0, 0), p(a0 + 0.1, 0.69 * sign * sin(a0 * pi)), p(a0 + 0.11, 0))

    def roundel(self, d, y, z, r, colour, start=0, end=tau):
        for j in range(24):
            a = start + (end - start) * j / 24
            b = start + (end - start) * (j + 1) / 24
            self.face(colour, (d, y, z), (d + r * cos(a), y, z + r * sin(a)), (d + r * cos(b), y, z + r * sin(b)))

    def planting(self, d, y, z, size):
        """A ring of red hibiscus blooms and contrasting lance-shaped leaves."""
        for i in range(25):
            a = i * 2.4
            reach = size * (0.48 + 0.14 * (i % 4))
            dx, dy = reach * cos(a), reach * sin(a)
            x = d + dx
            off = y + dy
            height = z + size * (0.37 + 0.1 * (i % 5))
            self.face(
                (0x218858, 0x50AA53, 0x3E7746)[i % 3],
                (d, y, z),
                (d + 0.51 * dx + 0.21 * dy, y + 0.51 * dy - 0.21 * dx, height),
                (x, off, height - 0.13),
                (d + 0.49 * dx - 0.2 * dy, y + 0.49 * dy + 0.2 * dx, height - 0.06),
            )
            if i % 3 == 0:
                self.post(
                    d + 0.56 * dx, y + 0.56 * dy, height - 0.05, 0.18 * size, 0.09 * size, 0xF03857, 0.185 * size
                )

    def seat(self, d, y):
        for x in (-0.93, 0.93):
            self.box(d + x, y, 0.15, 0.13, 0.54, 0.44, INK)
            self.box(d + x, y + 0.29, 0.36, 0.1, 0.11, 0.86, INK)
        for j in range(4):
            self.box(d, y - 0.24 + j * 0.169, 0.58, 2.41, 0.136, 0.079, 0xB3653D)
            self.box(d, y + 0.23, 0.79 + j * 0.121, 2.38, 0.072, 0.097, 0xC87C51)
        self.box(d, y + 0.31, 1.22, 2.61, 0.12, 0.04, IVORY)

    def rope(self, d, y, step, height):
        def sag(x):
            return height - 0.226 * sin(pi * x / 8)

        for i in range(8):
            self.band(y, d + i * step / 8, sag(i), d + (i + 1) * step / 8, sag(i + 1), 0.042, INK)

    def festive_tree(self, d, y):
        # A tiered tree decorated for the Boxing Day processions.
        self.box(d, y, 0.15, 3.42, 3.42, 1.07, 0x882440)
        for j in range(8):
            z = 0.93 + j * 0.88
            width = 2.85 - j * 0.32
            self.post(d, y, z, 2.31, width, 0x1B6448, width * 0.25)
            for i in range(18):
                a = i * tau / 18
                x, y0 = d + cos(a) * width * 0.89, y + sin(a) * width * 0.89
                color = (0xF33541, IVORY, GOLD)[(i + j) % 3]
                self.post(x, y0, z + 0.17, 0.24, 0.145, color, 0.122)
                if i % 6 == 1 and j % 2 == 0:
                    self.k.light(self.pos(x, y0, z + 0.28), "bulb", 1.93, 0.5)
        for i in range(5):
            a = i * tau / 5
            self.face(
                GOLD,
                (d + 0.78 * sin(a), y, 9.61 + 0.78 * cos(a)),
                (d + 0.42 * sin(a + 1.57), y, 9.61 + 0.42 * cos(a + 1.57)),
                (d + 0.42 * sin(a - 1.57), y, 9.61 + 0.42 * cos(a - 1.57)),
            )

    def chamber(self, d, y, w, main):
        pink = 0xFF96A2 if main else 0xFFA4AE
        self.box(d, y + 5, 0.08, w, 10, 8.05, pink)
        self.roof(d, y + 5, 8.08, w, 10.2, 2.04, 0x699199)
        for level in (0.4, 4.21, 7.99):
            self.box(d, y - 0.04, level, w + 0.45, 0.43, 0.26, IVORY)
        for side in (-1, 1):
            for x in (w * 0.5 - 0.34, 5.18):
                self.box(d + side * x, y, 0.26, 0.49, 0.62, 8, IVORY)
            for x in (6.72, 9.56, 12.4):
                if x > w * 0.5 - 1.44:
                    continue
                x = d + side * x
                for z in (1.06, 4.97):
                    self.box(x, y - 0.13, z, 1.6, 0.21, 2.22, WHITE)
                    self.box(x, y - 0.22, z + 0.15, 1.37, 0.18, 1.89, 0x243850)
                    for off in (-0.78, 0.78):
                        self.box(x + off, y - 0.37, z + 0.1, 0.45, 0.22, 2, 0x41626A)
                    self.box(x, y - 0.34, z + 0.19, 0.069, 0.08, 1.82, IVORY)
                    self.box(x, y - 0.34, z + 0.96, 1.24, 0.08, 0.07, IVORY)
                    self.box(x, y - 0.24, z - 0.15, 2.04, 0.51, 0.18, WHITE)
        for x in (-3.05, 0, 3.05):
            for z in (0.63, 4.68):
                self.box(d + x, y - 0.25, z, 1.86, 0.4, 2.66, IVORY)
                self.box(d + x, y - 0.36, z, 1.57, 0.31, 2.55, INK)
                self.roundel(d + x, y - 0.25, z + 2.64, 0.94, WHITE, 0, pi)
                self.roundel(d + x, y - 0.28, z + 2.64, 0.78, INK, 0, pi)
                for a in range(1, 6):
                    self.band(
                        y - 0.32,
                        d + x,
                        z + 2.64,
                        d + x + 0.8 * cos(pi * a / 6),
                        z + 2.64 + 0.8 * sin(pi * a / 6),
                        0.05,
                        IVORY,
                    )
        for i in range(4):
            self.box(d, y - 2, 0.13 + 0.16 * i, 11.9 - i * 0.5, 6.58 - i * 0.59, 0.17, IVORY)
        for x in (-4.63, -1.56, 1.56, 4.63):
            self.box(d + x, y - 3.54, 0.74, 0.91, 0.91, 0.51, WHITE)
            self.post(d + x, y - 3.54, 1.22, 6.46, 0.35, WHITE, 0.29)
            self.box(d + x, y - 3.54, 7.56, 0.91, 0.91, 0.41, IVORY)
        self.box(d, y - 2, 7.92, 11.42, 4.43, 0.46, WHITE)
        self.box(d, y - 2, 8.44, 11.74, 4.73, 0.22, IVORY)
        self.gable(d, y - 4.35, 8.59, 5.67, 2.96, pink)
        self.gable(d, y - 0.12, 8.59, 5.67, 2.96, pink)
        for sign in (-1, 1):
            self.face(
                0x719196,
                (d, y - 4.27, 11.55),
                (d, y - 0.12, 11.55),
                (d + sign * 5.67, y - 0.12, 8.59),
                (d + sign * 5.67, y - 4.27, 8.59),
            )
        # A white upper gallery and two rows of panelled doors.
        self.box(d, y - 2.11, 4.13, 9.67, 3.46, 0.28, IVORY)
        self.box(d, y - 3.57, 5.35, 9.12, 0.15, 0.126, WHITE)
        for k in range(32):
            self.box(d - 4.43 + k * 0.285, y - 3.57, 4.41, 0.084, 0.104, 1.01, IVORY)
        for x in (-3.05, 0, 3.05):
            for z in (0.74, 4.76):
                self.box(d + x, y - 0.544, z, 1.29, 0.09, 2.39, 0x724637)
                for u in (-0.31, 0.31):
                    self.box(d + x + u, y - 0.59, z + 0.7, 0.49, 0.05, 1.38, 0x558096)
                    self.box(d + x + u, y - 0.61, z + 1.4, 0.46, 0.07, 0.067, IVORY)
                    self.box(d + x + u, y - 0.61, z + 0.32, 0.47, 0.07, 0.27, 0x9B7257)
        for sign in (-1, 1):
            for j in range(3):
                for z in (1.13, 5.04):
                    x = d + sign * w * 0.5
                    off = y + 1.55 + j * 3.42
                    self.box(x, off, z, 0.35, 1.95, 2.31, WHITE)
                    self.box(x + 0.16 * sign, off, z + 0.15, 0.24, 1.7, 2.03, 0x25455D)
                    self.box(x + 0.27 * sign, off, z + 0.15, 0.09, 0.095, 2.05, WHITE)
                    self.box(x + 0.27 * sign, off, z + 1.12, 0.09, 1.68, 0.089, IVORY)
                    for shift in (-1.03, 1.03):
                        self.box(x + 0.22 * sign, off + shift, z + 0.1, 0.14, 0.57, 2.11, 0x45766A)
        if main:
            self.roundel(d, y - 4.48, 9.74, 1.12, IVORY)
            self.roundel(d, y - 4.55, 9.74, 0.93, INK)
            self.roundel(d, y - 4.62, 9.74, 0.81, WHITE)
            for j in range(12):
                a = j * tau / 12
                self.band(
                    y - 4.7,
                    d + 0.62 * cos(a),
                    9.74 + 0.62 * sin(a),
                    d + 0.78 * cos(a),
                    9.74 + 0.78 * sin(a),
                    0.086,
                    INK,
                )
            self.band(y - 4.76, d, 9.74, d - 0.29, 10.16, 0.11, INK)
            self.band(y - 4.78, d, 9.74, d + 0.58, 10.05, 0.08, INK)
        else:
            self.roundel(d, y - 4.52, 9.56, 0.79, IVORY, 0, pi)
            self.roundel(d, y - 4.57, 9.56, 0.67, INK, 0, pi)
            for sign in (-1, 1):
                for height in (0.2, 0.87):
                    self.band(y - 4.9, d + 5 * sign, 0.71 + height, d + 10 * sign, 0.07 + height, 0.19, WHITE)

    def parliament(self):
        # Rawson Square. Leave sightlines between the palms and through
        # the three porticoes from the approach to the centre of the square.
        for d in range(7160, 7360, 8):
            self.box(d, 32, -0.69, 8.11, 43, 0.798, 0xDBB18A)
        # Stretcher bond at the entrance and radial edging around the monument.
        for i in range(30):
            off = 5.01 + i * 0.6
            for j in range(36):
                x = 7236 + j * 1.2 + (i % 2) * 0.6
                col = (0xCC916B, 0xE3B78D, 0xD6A57A, 0xDAA17E)[(i * i + j + i * j) % 4]
                self.face(
                    col,
                    (x, off, 0.173),
                    (x + 1.17, off, 0.173),
                    (x + 1.17, off + 0.57, 0.173),
                    (x, off + 0.57, 0.173),
                )
        for i in range(32):
            a = i * tau / 32
            b = (i + 1) * tau / 32
            self.face(
                IVORY,
                (7257 + 2.47 * cos(a), 13 + 2.47 * sin(a), 0.202),
                (7257 + 2.84 * cos(a), 13 + 2.84 * sin(a), 0.202),
                (7257 + 2.84 * cos(b), 13 + 2.84 * sin(b), 0.202),
                (7257 + 2.47 * cos(b), 13 + 2.47 * sin(b), 0.202),
            )
        self.chamber(7269, 36, 29, True)
        self.chamber(7238, 32, 23, False)
        self.chamber(7299, 24, 23, False)
        for d, y in ((7229, 14), (7247, 26), (7254, 29), (7284, 28), (7287, 12), (7315, 11), (7329, 10)):
            self.palm(d, y, self.rng.uniform(7.2, 10.35))
            self.box(d, y, 0.15, 3.73, 3.22, 0.56, IVORY)
            self.box(d, y, 0.65, 3.4, 2.92, 0.48, 0x50894C)
        for dx in (-1, 1):
            for j in range(6):
                self.box(7257 + dx * (4 + j * 2), 13, 0.15, 2.2, 1.1, 0.48, 0x43845E)
        for d, y in ((7228, 42), (7252, 48), (7286, 47), (7290, 44), (7302, 42), (7331, 22)):
            self.palm(d, y, self.rng.uniform(9.22, 13.04))
        for d in range(7227, 7334, 11):
            self.box(d, 55, -0.38, 11.07, 8.01, 5.32, 0x675E72)
            self.roof(d, 55, 4.93, 11.11, 8.1, 3.35, 0x425B64)
        for d in (7248, 7252, 7263, 7267, 7271):
            self.seat(d, 11.86)
        for d in range(7243, 7272, 7):
            if d != 7257:
                self.post(d, 8.9, 0.14, 0.52, 0.52, 0xDA7954, 0.63)
                self.planting(d, 8.9, 0.57, 0.96)
        self.festive_tree(7282, 18.03)
        for j in range(16):
            a = j * tau / 16
            self.planting(7257 + 1.99 * cos(a), 13 + 1.99 * sin(a), 0.149, 0.764)
        # Low iron chains define the edge of the formal forecourt.
        for d in range(7240, 7276, 3):
            self.post(d, 15.92, 0.13, 0.7, 0.055, INK)
            self.rope(d, 15.92, 3, 0.812)
        # Small contrasting plaque on the stone step.
        self.box(7257, 12.062, 0.721, 0.69, 0.058, 0.418, 0x75543A)
        # The small seated figure is fixed on the original stepped base.
        for z, w, h, c in ((0.1, 2.6, 0.3, 0xAAA4A0), (0.4, 1.82, 1.1, IVORY), (1.5, 1.47, 0.24, IVORY)):
            self.box(7257, 13, z, w, w, h, c)
        for z, a, b, h in ((1.74, 0.65, 0.35, 1.14), (2.88, 0.36, 0.46, 0.53), (3.41, 0.23, 0.23, 0.41)):
            self.art.tube(self.pos(7257, 13, z), a, b, h, lin(0xA8A39C), lin(IVORY), 10)
        # Victoria sits on a chair above a broad skirt, with sceptre, small crown and armrests.
        for y in (-0.39, 0.39):
            self.box(7257.14, 13 + y, 2.24, 0.72, 0.1, 0.8, 0xC3B9AB)
            self.box(7256.91, 13 + y, 2.85, 0.59, 0.15, 0.17, 0xCEC4B5)
        self.box(7257.38, 13, 2.55, 0.21, 0.92, 1.14, 0xADAAA4)
        self.art.tube(self.pos(7256.77, 12.58, 2.64), 0.029, 0.024, 1.25, lin(0xB5AEA3), lin(IVORY), 6)
        self.art.tube(self.pos(7257, 13, 3.79), 0.19, 0.16, 0.15, lin(0xBDB6A9), lin(IVORY), 8)

    def pier(self):
        for d in range(11603, int(self.k.length) + 87, 10):
            self.box(d, 10.18, -1.42, 10.2, 4.48, 1.49, 0xCBB79F)
            self.box(d, 12.22, 0.13, 10.15, 0.38, 0.12, WHITE)
            self.post(d, 11.58, 0.13, 0.57, 0.17, INK, 0.22)
            self.box(d, 12.45, -0.45, 1.24, 0.35, 0.54, INK)
            for i in range(10):
                x = d + self.rng.uniform(-4.94, 4.94)
                y = self.rng.uniform(12.9, 56)
                w = self.rng.uniform(0.9, 4.3)
                self.face(
                    self.rng.choice((0x80D8D7, 0x299BB6, 0x48D0BB)),
                    (x - w, y, -0.11),
                    (x, y + 0.2, -0.11),
                    (x + w, y, -0.11),
                    (x, y - 0.1, -0.11),
                )
        # Follow the actual road samples so the water below the launch is
        # continuous and follows the quay, including around the bend.
        for d in range(11600, int(self.k.length) + 100, 4):
            for y, c in ((11, 0x26B9B9), (36, 0x2888A3), (124, 0x317191)):
                to = {11: 36, 36: 124, 124: 595}[y]
                self.face(c, (d, y, -0.16), (d + 4, y, -0.16), (d + 4, to, -0.16), (d, to, -0.16))
        for d in range(11662, 12625, 24):
            if 12100 < d < 12188:
                continue
            self.palm(d, 9, self.rng.uniform(5.7, 8.55))
        self.palm(12111, 8.9, 7.3)
        self.palm(12144, 9, 8.16)
        for d in (12116, 12121, 12153, 12158, 12163, 12168, 12173):
            # Peaks in the fabric shade, with Y-shaped supports.
            for side in (-1, 1):
                y = 8.6 + side * 1.82
                self.post(d, y, 0.13, 2.82, 0.084, WHITE)
                for i in (-1, 1):
                    self.band(y, d, 2.29, d + 1.71 * i, 3.88, 0.15, WHITE)
                self.face(IVORY, (d - 2.49, y, 3.81), (d + 2.49, y, 3.81), (d, 8.6, 5.51))
                self.face(WHITE, (d + 2.49 * side, 6.78, 3.81), (d + 2.49 * side, 10.42, 3.81), (d, 8.6, 5.51))
        for d in range(11610, 12594, 5):
            self.post(d, 11.76, 0.153, 0.856, 0.064, WHITE)
            self.rope(d, 11.76, 5, 0.936)
        for d in (12112, 12118, 12139, 12149):
            self.post(d, 7.63, 0.13, 0.68, 0.821, 0x188BA0, 0.776)
            self.planting(d, 7.63, 0.72, 1.04)
        for d in (12116, 12131, 12146, 12160):
            self.seat(d, 8.61)
        for d in (12113, 12136, 12151):
            self.post(d, 10.97, 0.14, 4.54, 0.119, IVORY, 0.077)
            for sign in (-1, 1):
                self.band(10.97, d, 4.14, d + sign * 1.04, 4.963, 0.1, IVORY)
                self.band(10.97, d + sign * 1.04, 4.963, d + sign * 1.74, 4.963, 0.13, WHITE)
            self.box(d, 10.97, 2.53, 1.63, 0.119, 0.672, AQUA)
            self.box(d, 10.85, 2.84, 1.15, 0.14, 0.09, IVORY)
            self.box(d, 10.85, 2.64, 0.61, 0.14, 0.09, IVORY)
        self.amphitheatre(12158, 34)
        self.ship(12103, 87)
        self.ship(12306, 108)
        self.ship(11901, 107)

    def amphitheatre(self, d, y):
        self.box(d, y, -0.92, 32, 18, 1.38, IVORY)
        self.box(d, y - 3, 0.41, 22, 8, 1.5, INK)
        for j in range(5):
            self.box(d, y - 7 - j * 0.44, 1.43 - 0.33 * j, 5, 1.36, 0.37, 0xAD8966)
        for sign in (-1, 1):
            for j in range(5):
                self.box(d + sign * 8.84, y - 7.32, 1.87 + j * 0.94, 1.54, 0.81, 0.87, 0x1B2439)
                self.roundel(d + sign * 8.84, y - 7.78, 2.32 + j * 0.94, 0.36, 0x38445C)
                self.roundel(d + sign * 8.84, y - 7.84, 2.32 + j * 0.94, 0.19, INK)
        for j in range(6):
            half = 13.5 - j * 0.84
            sy = y - 7.83 + j * 2.42

            def rib(n, half=half, j=j):
                a = n * pi / 20
                return d + half * cos(a), 0.45 + (11.6 - j * 0.5) * sin(a)

            for i in range(20):
                x, z = rib(i)
                u, v = rib(i + 1)
                self.band(sy, x, z, u, v, 0.64, WHITE)
                if j == 0:
                    self.band(sy - 0.12, x, z + 0.1, u, v + 0.1, 0.16, 0xF2A032)
                if i % 4 == 0 and j < 5:
                    self.face(
                        AQUA,
                        (x, sy, z),
                        (x, sy, z + 0.37),
                        (x - 0.84 * cos(i * pi / 20), sy + 2.42, z + 0.37 - 0.5 * sin(i * pi / 20)),
                        (x - 0.84 * cos(i * pi / 20), sy + 2.42, z - 0.5 * sin(i * pi / 20)),
                    )

    def ship(self, d, y):
        # Continuous navy flanks below a white, tapered bow. Cut the lower
        # sheer into the water and step the aft cabins up towards the pool.
        stations = ((-74, 7.6), (-67, 11.26), (57, 11.26), (70, 9.7), (83, 6.5), (91, 0.09))
        for (a, wa), (b, wb) in pairwise(stations):
            self.face(
                IVORY, (d + a, y - wa, 5.72), (d + b, y - wb, 5.72), (d + b, y + wb, 5.72), (d + a, y + wa, 5.72)
            )
            for sign in (-1, 1):
                for z1, z2, col in ((-1, 4.75, 0x253B56), (4.75, 5.16, 0xDA7D45), (5.16, 5.72, WHITE)):
                    self.face(
                        col,
                        (d + a, y + sign * wa, z1),
                        (d + b, y + sign * wb, z1),
                        (d + b, y + sign * wb, z2),
                        (d + a, y + sign * wa, z2),
                    )
        for j in range(6):
            h = 5.63 + 2.29 * j
            w = 135 - j * 6
            self.box(d - 3, y, h, w, 19 - j * 0.54, 2.3, IVORY)
            front = y - 9.5 + j * 0.27
            self.box(d - 3, front - 0.1, h + 0.57, w - 1, 0.32, 1.36, 0x25445A)
            for n in range(-int(w * 0.5) + 2, int(w * 0.5), 3):
                self.box(d - 3 + n, front - 0.29, h + 0.54, 0.2, 0.17, 1.42, WHITE)
                self.box(d - 3 + n, front - 0.21, h + 0.73, 1.46, 0.24, 0.91, 0x6198A8)
            self.box(d - 3, front - 0.13, h + 2.12, w + 0.5, 0.86, 0.19, WHITE)
        for n in range(-62, 65, 12):
            x = d + n
            for sign in (-1, 1):
                self.band(y - 11.86, x + sign * 4.84, 6.46, x + sign * 4.84, 8.67, 0.41, IVORY)
                self.face(
                    0xFC7334,
                    (x, y - 12.21, 5.7),
                    (x + sign * 3.67, y - 12.21, 5.7),
                    (x + sign * 4.66, y - 12.21, 7.12),
                    (x, y - 12.21, 7.12),
                )
            self.box(x, y - 11.27, 7.09, 8.92, 2.16, 0.33, IVORY)
            self.box(x, y - 11.27, 7.37, 6.73, 1.88, 0.71, 0xFF8337)
            self.box(x, y - 12.21, 7.54, 5.68, 0.19, 0.4, INK)
        # Bridge wings, radar housings and a pair of raked stacks.
        self.box(d + 42, y, 17.5, 9, 23, 2.31, WHITE)
        self.box(d + 42, y, 18.11, 9.3, 23.28, 1.06, INK)
        self.box(d + 42, y, 19.87, 10.46, 23.9, 0.39, IVORY)
        for x in (-33, 8):
            self.post(d + x, y, 19.19, 5.42, 3.73, 0xC4473B, 3.14)
            self.post(d + x, y, 24.6, 1.22, 3.18, INK)
            self.post(d + x, y, 22, 0.85, 3.68, WHITE)
        for x in (-53, 23, 30, 44):
            self.post(d + x, y - 3, 19.11, 1.84, 0.99, IVORY)
            self.post(d + x, y - 3, 20.61, 1.11, 1.4, WHITE, 1.56)
            self.post(d + x, y - 3, 21.72, 0.91, 1.56, WHITE, 0.49)
        self.post(d + 36, y, 19.11, 8, 0.19, IVORY)
        for h, w in ((22.81, 7.62), (25.4, 4.61)):
            self.box(d + 36, y, h, w, 0.31, 0.28, WHITE)
