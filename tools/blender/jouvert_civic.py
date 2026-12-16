"""Original architectural miniatures for J'Ouvert's two civic openings."""

import math

from worldkit import lin

IVORY = 0xFFEDCD
SLATE = 0x363242
IRON = 0x27213B
PALE = 0xFFF9E4
RED = 0xE54136
RUBY = 0xAC1732
GOLD = 0xFFAF44


class Facade:
    """The local front faces negative v. Heights are measured from the forecourt."""

    def __init__(self, road, art, station, lane, angle):
        self.art = art
        self.x, self.y, self.z = road.pos(station, lane)
        self.yaw = road.s[road.index(station)]["h"] + angle
        self.cs, self.sn = math.cos(self.yaw), math.sin(self.yaw)

    def point(self, u, v, h):
        return self.x + u * self.cs - v * self.sn, self.y + u * self.sn + v * self.cs, self.z + h

    def box(self, u, v, h, w, depth, high, c):
        self.art.box(self.point(u, v, h), (w, depth, high), self.yaw, lin(c))

    def post(self, u, v, z, radius, h, c, n=10):
        self.art.tube(self.point(u, v, z), radius, radius, h, lin(c), lin(c), n, lin(c))

    def panel(self, v, points, c):
        self.art.face([self.point(u, v, h) for u, h in points], [lin(c)] * len(points))

    def arch(self, u, v, base, width, straight, c, rim):
        """Rounded heads and contrasting archivolts, in the face of a wall."""
        r = width / 2
        spring = base + straight
        self.box(u, v, base, width, 0.109, straight, c)
        for sign in (-1, 1):
            self.box(u + sign * (r + 0.085), v - 0.051, base, 0.17, 0.135, straight, rim)
        for n in range(10):
            a, b = n * math.pi / 10, (n + 1) * math.pi / 10

            def point(theta, r):
                return u + math.cos(theta) * r, spring + math.sin(theta) * r

            self.panel(v - 0.055, [(u, spring), point(a, r), point(b, r)], c)
            self.panel(v - 0.128, [point(a, r), point(a, r + 0.185), point(b, r + 0.185), point(b, r)], rim)

    def ring(self, x, v, z, r, w, c, n=32):
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n

            def pt(theta, r):
                return x + math.cos(theta) * r, z + math.sin(theta) * r

            points = [pt(a, r), pt(b, r)]
            if w < r:
                points.extend([pt(b, r - w), pt(a, r - w)])
            else:
                points.append((x, z))
            self.panel(v, points, c)

    def gable(self, x, v, h, width, rise, trim, fill):
        self.panel(v, [(x - width / 2, h), (x + width / 2, h), (x, h + rise)], trim)
        self.panel(
            v - 0.049,
            [(x - width * 0.394, h + 0.289), (x + width * 0.394, h + 0.289), (x, h + rise - 0.417)],
            fill,
        )
        self.box(x, v - 0.036, h - 0.249, width + 0.4, 0.39, 0.28, trim)

    def clock(self, x, v, h):
        self.ring(x, v, h, 1.28, 1.28, PALE)
        self.ring(x, v - 0.019, h, 1.282, 0.135, GOLD)
        for n in range(12):
            a = math.tau * n / 12
            self.box(
                x + math.cos(a) * 0.988, v - 0.081, h + math.sin(a) * 0.988 - 0.058, 0.099, 0.065, 0.118, IRON
            )
        self.box(x, v - 0.126, h - 0.818, 0.093, 0.091, 0.927, IRON)
        self.panel(
            v - 0.178,
            [(x + 0.07, h + 0.03), (x - 0.04, h - 0.067), (x - 0.51, h + 0.46), (x - 0.45, h + 0.56)],
            IRON,
        )


def parliament(k, art):
    f = Facade(k.road, art, 4875, 46, -0.84)
    box = f.box
    box(0, 0, -1.9, 73, 13, 11.15, RUBY)
    box(0, 0, 9.249, 73.4, 13.3, 0.363, IVORY)
    art.roof(f.point(0, 0, 9.61), 73.18, 13.1, 2.41, f.yaw, lin(SLATE))
    for j in range(-10, 11):
        x = j * 3.4
        box(x, -6.57, 0.34, 3.25, 0.26, 8.76, RED)
        for z, high in ((0.54, 2.05), (5.05, 2.45)):
            f.arch(x, -6.764, z, 1.79, high, 0x4C354A, IVORY)
            box(x, -6.856, z + 0.113, 1.413, 0.125, high - 0.11, 0xF7AB60 if j % 3 else 0x776872)
            box(x, -6.936, z, 0.092, 0.111, high, IRON)
            box(x, -6.939, z + high * 0.497, 1.51, 0.121, 0.09, IRON)
        for z in (0.132, 4.338, 8.91):
            box(x, -6.785, z, 3.393, 0.596, 0.259, IVORY)
        box(x - 1.652, -6.802, 0.175, 0.315, 0.609, 8.778, 0xF57046)
    # Three separate temple fronts, with projected bays and lit pilasters.
    for bay in (-28.5, 0, 28.5):
        span = 12.51 if bay == 0 else 10.063
        for i in range(6):
            box(bay, -10.97 + i * 0.55, -0.482 + i * 0.182, span + 0.521 - i * 0.251, 0.699, 0.245, IVORY)
        for step in (-0.404, -0.15, 0.15, 0.404):
            x = bay + span * step
            box(x, -9.245, 0.238, 0.95, 0.91, 0.71, IVORY)
            art.tube(f.point(x, -9.245, 0.924), 0.413, 0.314, 7.977, lin(0xCB5439), lin(0xFF7651), 14)
            for z, w in ((0.982, 0.793), (4.283, 0.759), (8.486, 0.781), (8.762, 0.91)):
                box(x, -9.245, z, w, w, 0.204, IVORY)
        box(bay, -8.681, 8.917, span, 4.381, 0.916, RED)
        f.gable(bay, -10.92, 9.866, span + 0.712, 3.118, PALE, RED)
        f.ring(bay, -11.05, 10.951, 0.59, 0.59, IVORY, 16)
    # Perforated parapet above the columns, then the octagonal lantern.
    box(0, -1, 9.624, 12.35, 10.72, 5.39, RED)
    for x in (-4, -2, 0, 2, 4):
        f.arch(x, -6.485, 11.019, 1.19, 2.451, SLATE, IVORY)
    box(0, -1, 14.86, 13.01, 11.202, 0.5, IVORY)
    for radius, z, h, c in (
        (5.5, 15.34, 0.68, SLATE),
        (4.95, 16.02, 0.682, IVORY),
        (4.16, 16.72, 3.737, RUBY),
        (5.03, 20.243, 0.66, IVORY),
    ):
        f.post(0, -1, z, radius, h, c, 8)
    for n in range(16):
        a = math.tau * n / 16
        f.post(4.511 * math.cos(a), -1 + 4.511 * math.sin(a), 16.68, 0.178, 3.656, PALE)
    art.tube(f.point(0, -1, 20.887), 5.062, 1.34, 2.28, lin(SLATE), lin(0x837D83), 8, lin(IVORY))
    f.post(0, -1, 23.12, 1.04, 1.617, PALE, 8)
    art.tube(f.point(0, -1, 24.72), 1.31, 0.103, 0.96, lin(0x71616C), lin(IRON), 8)
    f.post(0, -1, 25.612, 0.073, 1.44, GOLD, 6)

    road = k.road
    for d in range(4730, 4966, 4):
        h = road.s[road.index(d)]["h"]
        if not 4854 < d < 4868:
            for level in (0.368, 1.256):
                art.box(road.pos(d + 2, 7.59, level), (4.021, 0.093, 0.067), h, lin(IRON))
            for i in range(8):
                p = road.pos(d + i * 0.5, 7.59, 0.107)
                art.tube(p, 0.034, 0.038, 1.321, lin(IRON), lin(IRON), 5)
                art.tube((p[0], p[1], p[2] + 1.295), 0.082, 0.006, 0.225, lin(IRON), lin(GOLD), 5)
        if d % 12 == 2 or d in (4854, 4866):
            art.box(road.pos(d, 7.59, 0.121), (0.431, 0.431, 1.64), h, lin(RUBY))
            art.box(road.pos(d, 7.59, 1.764), (0.57, 0.57, 0.192), h, lin(IVORY))

    # A clipped octagon roofed in scarlet, with an open perimeter.
    gazebo = Facade(road, art, 4843, 28, 0)
    gazebo.post(0, 0, -0.54, 4.217, 1.674, RUBY, 8)
    gazebo.post(0, 0, 1.126, 4.273, 0.224, PALE, 8)
    for i in range(8):
        a = i * math.tau / 8
        gazebo.post(3.711 * math.cos(a), 3.711 * math.sin(a), 1.344, 0.114, 3.989, IRON, 8)
    gazebo.post(0, 0, 5.327, 4.48, 0.31, PALE, 8)
    art.tube(gazebo.point(0, 0, 5.631), 4.614, 0.761, 1.975, lin(RED), lin(RUBY), 8, lin(IVORY))
    gazebo.post(0, 0, 7.587, 0.14, 0.966, GOLD)


def cathedral(k, art):
    f = Facade(k.road, art, 5979, -42, -2.333)
    box = f.box
    stone, ochre = 0xD4A58B, 0xE0AE73
    box(0, 12, -1.57, 27.25, 24, 13.941, stone)
    art.roof(f.point(0, 12, 12.368), 24, 26.34, 6.551, f.yaw + math.pi / 2, lin(SLATE))
    f.gable(0, -0.692, 12.632, 24, 6.758, IVORY, stone)
    for i in range(8):
        box(0, -5 + i * 0.447, -0.802 + i * 0.185, 23 - i * 0.51, 0.52, 0.257, IVORY)
    box(0, -0.68, 0.2, 24, 1.22, 0.601, IVORY)
    for d in (-6.179, 0, 6.179):
        width = 4.007 if not d else 3.003
        spring = 4.084 if not d else 3.289
        f.arch(d, -0.68, 0.718, width, spring, IRON, IVORY)
        box(d, -0.754, 0.752, width - 0.246, 0.192, spring - 0.05, 0x673B35)
        for i in (-0.394, -0.297, -0.176, 0, 0.176, 0.297, 0.394):
            box(d + width * i, -0.879, 0.752, 0.045, 0.094, spring - 0.062, ochre)
    for x in (-7.926, -4.187, 4.187, 7.926):
        box(x, -0.601, 0.874, 0.623, 0.781, 11.36, IVORY)
        box(x, -0.651, 11.73, 0.85, 0.837, 0.57, PALE)
    for x in (-6.11, 6.11):
        f.arch(x, -0.239, 6.53, 2.102, 3.442, SLATE, PALE)
        box(x, -0.316, 6.636, 0.191, 0.253, 4.018, IVORY)
    # Central rose. Twelve lobes around one jewel and a serrated outer ring.
    f.ring(0, -0.646, 10.292, 3.14, 3.14, SLATE)
    f.ring(0, -0.688, 10.292, 3.262, 0.328, IVORY)
    f.ring(0, -0.711, 10.292, 2.875, 0.144, ochre)
    for j in range(12):
        a = j * math.tau / 12
        x = 2.09 * math.cos(a)
        z = 10.292 + 2.09 * math.sin(a)
        f.ring(x, -0.747, z, 0.539, 0.52, 0x76B4D1 if j % 2 else 0xE7B955, 10)
        f.ring(x, -0.757, z, 0.533, 0.096, IVORY, 10)
    f.ring(0, -0.761, 10.292, 1.318, 1.318, 0x6F8FAB)
    f.ring(0, -0.784, 10.292, 1.326, 0.18, IVORY)
    f.ring(0, -0.805, 10.292, 0.714, 0.716, GOLD)
    f.ring(0, -0.821, 15.326, 0.86, 0.86, SLATE)
    f.ring(0, -0.841, 15.326, 0.886, 0.256, IVORY)
    box(0, -0.603, 18.742, 0.152, 0.181, 2.541, IRON)
    box(0, -0.603, 20.442, 1.641, 0.181, 0.175, IRON)
    for side in (-1, 1):
        x = side * 11.919
        box(x, 0, -1.26, 6.422, 6.431, 13.859, ochre)
        box(x, 0, 12.522, 6.811, 6.845, 0.504, IVORY)
        box(x, 0, 13, 5.823, 5.824, 10.521, PALE)
        box(x, 0, 17.448, 6.155, 6.152, 0.421, IVORY)
        box(x, 0, 23.249, 6.614, 6.619, 0.569, IVORY)
        for sign in (-1, 1):
            box(x + sign * 2.578, -2.954, 13.042, 0.272, 0.374, 10.118, ochre)
            box(x + sign * 2.611, -3.226, 0, 0.434, 0.411, 12.483, IVORY)
        for z in (2.56, 8.346):
            f.arch(x, -3.284, z, 2.131, 2.34, SLATE, IVORY)
            for j in range(6):
                box(x, -3.412, z + j * 0.4, 2.038, 0.183, 0.115, 0xBA9B84)
        for j in (-1, 1):
            u = x + j * 1.057
            f.arch(u, -3.038, 18.604, 1.447, 2.97, IRON, ochre)
            for n in range(7):
                box(u, -3.218, 18.927 + n * 0.351, 1.391, 0.184, 0.103, 0xA6836F)
        f.clock(x, -3.071, 15.255)
        for q in (-1, 1):
            for r in (-1, 1):
                box(x + q * 2.717, r * 2.732, 23.714, 0.447, 0.447, 1.447, IVORY)
                art.tube(
                    f.point(x + q * 2.717, r * 2.732, 25.15), 0.376, 0.038, 0.713, lin(ochre), lin(PALE), 4
                )
        art.tube(f.point(x, 0, 23.792), 3.806, 0.781, 3.707, lin(0x6A776E), lin(0x514C5D), 8, lin(PALE))
        f.post(x, 0, 27.42, 0.113, 1.926, IRON, 6)
        box(x, 0, 28.555, 1.196, 0.187, 0.161, IRON)


def palm(art, base, height, phase):
    x, y, z = base
    art.tube(base, 0.326, 0.191, height - 1.04, lin(0x5E4F46), lin(0xB8A18A), 9)
    art.tube((x, y, z + height - 1.05), 0.276, 0.179, 1.308, lin(0x415449), lin(0x97B345), 8)
    for i in range(7):
        h = height - 1.44 - i * 0.61
        art.tube((x, y, z + h), 0.245 + i * 0.012, 0.245 + i * 0.012, 0.045, lin(0xEAB483), lin(0x6B5244), 9)
    for i in range(15):
        a = i * 2.401 + phase
        length = 3.56 + 0.561 * math.sin(a * 3)
        shade = (0x354536, 0x215442, 0x527238, 0x759338)[i % 4]
        for j in range(8):
            t = j / 8

            def leaf(t, w, angle=a, frond=i, reach=length):
                r = reach * t
                top = z + height + t * (2.552 - (frond % 4) * 0.316) - t * t * (1.68 + (0.75 * (frond % 5)))
                return (
                    x + math.cos(angle) * r + math.sin(angle) * w,
                    y + math.sin(angle) * r - math.cos(angle) * w,
                    top - 0.464 * abs(w),
                )

            for sign in (-1, 1):
                w = sign * (0.112 + 0.32 * math.sin(t * math.pi))
                vertices = (leaf(t, 0), leaf(t + 0.081, w), leaf(t + 0.142, w * 0.736), leaf(t + 0.128, 0))
                cols = (lin(shade), lin(shade), lin(0x769440), lin(shade))
                art.face(vertices if sign > 0 else vertices[::-1], cols)
                back = vertices[::-1] if sign > 0 else vertices
                art.face([(u, v, h - 0.007) for u, v, h in back], cols)


def civic(k, art):
    parliament(k, art)
    cathedral(k, art)
    road = k.road
    palm(art, road.pos(5947, -30, 0.165), 11.66, 3)
    palm(art, road.pos(5950, -33, 0.165), 8.48, 5)
    for start, end, side in ((4728, 4968, 1), (5844, 6044, -1)):
        for d in range(start + 1, end, 11):
            if (side < 0 and d < 5965) or (side > 0 and d < 4822):
                background(road, art, d, side)
        # Pedestrian paths and planting beds follow the kerb and the local grade.
        for d in range(start, end, 4):
            for l, r, c in (
                (7.2, 10.8, 0xE5C09F),
                (10.8, 14.21, 0x64804B),
                (14.21, 17.11, 0xDAAB88),
                (17.11, 78, 0x4D7747),
            ):
                v = [road.pos(s, side * lane, 0.163) for s, lane in ((d, l), (d + 4, l), (d + 4, r), (d, r))]
                art.face(v if side > 0 else v[::-1], [lin(c)] * 4)
        for j, d in enumerate(range(start + 3, end - 4, 13)):
            # Leave the twin towers and central lantern visible from the road.
            if 4826 < d < 4858 or 5933 < d < 5963:
                continue
            palm(art, road.pos(d, side * (12.091 + 0.33 * math.sin(d)), 0.143), 9.6 + 2.61 * math.sin(d), j)
            for n in range(4):
                p = road.pos(d + n, side * 11.95, 0.152)
                art.tube(p, 0.327, 0.44, 0.69, lin(0x415D36), lin(0x679B5B), 8, lin(0x879743))
            if j % 3 == 0:
                h = road.s[road.index(d)]["h"]
                art.box(road.pos(d - 3, side * 10, 0.487), (2.52, 0.489, 0.113), h, lin(0xD9A16C))
                art.box(road.pos(d - 3, side * 10.21, 0.581), (2.52, 0.106, 0.439), h, lin(0xBE7E5A))
                for sign in (-1, 1):
                    art.box(
                        road.pos(d - 3 + sign * 0.891, side * 10, 0.151), (0.129, 0.467, 0.381), h, lin(IRON)
                    )


def background(road, art, d, side):
    """Layered profiles stop the parks reading as open ground out to the ridge."""
    heading = road.s[road.index(d)]["h"]
    base = road.pos(d, side * 62.1, -1.82)
    height = 7.4 + 3.74 * math.sin(d)
    ochre = (0xC0947E, 0xB07363, 0x877179, 0xADA595, 0xD99973)[int(d) % 5]
    art.box(base, (11.534, 8.975, height), heading, lin(ochre))
    art.roof((base[0], base[1], base[2] + height), 11.54, 9.04, 1.32, heading, lin(SLATE))
    for n in range(4):
        for j in range(2):
            pos = road.pos(d + n * 2.55 - 3.93, side * 57.512, height - j * 1.932 - 3.82)
            art.box(pos, (1.485, 0.325, 1.43), heading, lin(0x453D57 if n % 3 else 0xF7A866))
    for i in range(3):
        loc = road.pos(d + 3.3 * i, side * (36 + 4 * math.sin(d)), 0.08)
        art.tube(
            loc, 0.849 + 0.435 * math.sin(i + d), 0.99, 0.979, lin(0x384534), lin(0x5C7841), 7, lin(0x779E4D)
        )
    if d % 4 == 1:
        palm(art, road.pos(d, side * 32, 0.13), 11.6 + 2.68 * math.sin(d), d)
