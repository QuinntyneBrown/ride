"""Stone, shadow and modern visitor facilities around the Giza Plateau circuit."""

import math
from random import Random

from worldkit import lin

PALE = 0xE4CFAB
SAND = 0xD8B57E
MUD = 0x987156
DARK = 0x453832
STONE = (0xB69568, 0xC39E6F, 0xDDC497, 0xC9AB84, 0xAD8965)
RUST = 0xA54E35
COPPER = 0xC68C46
INK = 0x344E5B
TEAL = 0x21686B
IVORY = 0xF6EDCB
BASALT = 0x53535B


def sun_shadows(thematic, surfaces, azimuth, altitude):
    """Bake the ground shade from the exported solids, including the asphalt.

    Sample three directions within the sun disc and share results at duplicate
    corners so adjoining faces and road chunks don't have discontinuities.
    """
    from mathutils.bvhtree import BVHTree

    vertices, faces = [], []
    for part in thematic:
        start = len(vertices)
        vertices.extend(part.verts)
        faces.extend(tuple(start + i for i in face) for face in part.faces)
    geometry = BVHTree.FromPolygons(vertices, faces)
    rays = [
        (math.cos(angle), math.sin(angle), math.tan(altitude + dy))
        for angle, dy in ((azimuth - 0.005, 0), (azimuth, 0.005), (azimuth + 0.005, -0.003))
    ]
    exposure = {}
    for part in surfaces:
        for index, point in enumerate(part.verts):
            if point not in exposure:
                x, y, z = point
                attenuation = 0
                for ray in rays:
                    distance = geometry.ray_cast((x, y, z + 0.087), ray, 1000)[3]
                    if distance is not None:
                        attenuation += 0.18 - min(distance, 600) * 0.00015
                exposure[point] = attenuation
            shade = exposure[point]
            if shade:
                r, g, b, _ = part.colours[index]
                part.colours[index] = (r * (1 - shade), g * (1 - shade * 0.87), b * (1 - shade * 0.64), 1)


def grade(tint, scale):
    return tuple(scale * c for c in tint[:3]) + (1,)


def stone(b, x, y, z, w, d, h, yaw, tone, scatter):
    """Two irregular rings. Alternate the corner cuts for a chipped edge."""
    cs, sn = math.cos(yaw), math.sin(yaw)

    def tip(a, u, v):
        rx = (w / 2 - min(w * 0.13, 0.31) * a) * u
        ry = (d / 2 - min(d * 0.095, 0.27) * a) * v
        return x + cs * rx - sn * ry, y + sn * rx + cs * ry, z + h * a

    sides = ((-1, -0.82), (-0.84, -1), (0.91, -1), (1, -0.78), (1, 0.91), (0.78, 1), (-0.9, 1), (-1, 0.85))
    lo = [tip(0, u, v) for u, v in sides]
    top = [tip(scatter.uniform(0.691, 1.028), u, v) for u, v in sides]
    base = lin(tone)
    for i, p in enumerate(lo):
        j = (i + 1) % len(lo)
        bright = grade(base, scatter.uniform(0.85, 1.1))
        dull = grade(base, 0.51)
        b.face((p, lo[j], top[j], top[i]), (dull, dull, bright, bright))
    crown = (x, y, z + 0.99 * h)
    for i, p in enumerate(top):
        b.face((p, top[(i + 1) % 8], crown), (base, base, grade(base, 1.22)))


class Platform:
    """All measurements run along and to the left of the road or building."""

    def __init__(self, b, point, yaw):
        self.b = b
        self.x, self.y, self.z = point
        self.yaw = yaw
        self.c, self.s = math.cos(yaw), math.sin(yaw)

    def at(self, u, v=0, w=0):
        return self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c, self.z + w

    def box(self, u, v, w, a, depth, h, colour, turn=0):
        self.b.box(self.at(u, v, w), (a, depth, h), self.yaw + turn, lin(colour))

    def column(self, u, v, w, base, top, h, colour, sides=8):
        tint = lin(colour)
        self.b.tube(self.at(u, v, w), base, top, h, grade(tint, 0.64), tint, sides, grade(tint, 1.14))

    def shade(self, u, v, w, a, depth, colour, reach=0.86):
        # A low sun throws the canopy's shade onto the dusty court.
        b = self.b
        knots = [
            (u - a * 0.5, v - depth * 0.5),
            (u + a * 0.5, v - depth * 0.5),
            (u + a * 0.5 + reach, v + depth * 0.5),
            (u - a * 0.5 + reach, v + depth * 0.5),
        ]
        b.face(tuple(self.at(x, y, w) for x, y in knots), (lin(colour),) * 4)

    def awning(self, u, v, width, depth, h, cloth, level=0):
        for i in (-1, 1):
            for j in (-1, 1):
                self.column(
                    u + i * (width * 0.5 - 0.18), v + j * (depth * 0.5 - 0.17), level, 0.102, 0.074, h, MUD
                )
        for i in (-1, 1):
            self.box(u, v + i * (depth * 0.5 - 0.15), h + level - 0.15, width, 0.142, 0.195, DARK)
        for j in range(10):
            lo = u + width * (j / 10 - 0.5)
            hi = lo + width / 10
            for side in (-1, 1):
                edge = v + side * depth * 0.5
                tint = lin(cloth if j % 3 else IVORY)
                a, c = self.at(lo, edge, h + level), self.at(hi, edge, h + level)
                top = [a, c, self.at(hi, v, h + level + 0.58), self.at(lo, v, h + level + 0.58)]
                self.b.face(top if side == 1 else top[::-1], (tint,) * 4)
                below = [a, c, self.at(hi, edge, h + level - 0.18), self.at(lo, edge, h + level - 0.18)]
                self.b.face(below if side == -1 else below[::-1], (grade(tint, 0.79),) * 4)
        self.box(u, v, h + level + 0.53, width + 0.128, 0.12, 0.128, MUD)
        for at in (-1, 1):
            edge = u + at * width * 0.5
            self.box(edge, v, h + level - 0.17, 0.128, depth, 0.168, DARK)

    def bench(self, u, v, z):
        for j in (-1, 1):
            self.box(u + 0.731 * j, v, z, 0.219, 0.563, 0.432, PALE)
        for i in (-1, 0, 1):
            self.box(u, v + 0.172 * i, z + 0.41, 2.115, 0.152, 0.074, MUD)
        self.box(u, v + 0.247, z + 0.699, 2.11, 0.068, 0.223, COPPER)
        for j in (-1, 1):
            self.box(u + 0.764 * j, v + 0.237, z + 0.38, 0.082, 0.082, 0.47, DARK)


def platform(k, b, station, left, yaw=0):
    p = k.road.pos(station, left)
    return Platform(b, (*p[:2], k.height_at(*p[:2])), k.road.s[k.road.index(station)]["h"] + yaw)


def person(court, u, v, w, shirt, hat, turn=0):
    """A sunhat, bent elbows, a bag and two offset feet on the pavement."""
    p = Platform(court.b, court.at(u, v, w), court.yaw + turn)
    for side in (-1, 1):
        p.box(0.047 * side, 0.112 * side, 0.014, 0.257, 0.14, 0.12, DARK)
        p.column(0.041 * side, 0.111 * side, 0.116, 0.084, 0.117, 0.785, INK)
        p.column(0, 0.244 * side, 1.103, 0.063, 0.094, 0.327, shirt)
        p.column(0.034, 0.238 * side, 0.88, 0.054, 0.059, 0.252, 0x996249)
    p.column(0, 0, 0.827, 0.192, 0.218, 0.591, shirt)
    p.column(0, 0, 1.403, 0.072, 0.071, 0.093, MUD)
    p.column(0, 0, 1.48, 0.097, 0.139, 0.25, 0xA2674A)
    p.column(0, 0, 1.706, 0.25, 0.246, 0.037, hat)
    p.column(0, 0, 1.724, 0.15, 0.115, 0.118, hat)
    p.box(-0.193, 0, 0.938, 0.139, 0.298, 0.376, RUST)


def walkway(k, b, d0, d1, left, width, boards=True):
    """The court follows local grade. Separate a dark basalt path from linked barriers."""
    q = k.road

    def point(d, edge, height):
        x, y, _ = q.pos(d, edge)
        return x, y, k.height_at(x, y) + height

    n = math.ceil((d1 - d0) / 1.7)
    for i in range(n):
        d = d0 + (d1 - d0) * i / n
        e = d0 + (d1 - d0) * (i + 1) / n
        a, edge = left - width / 2, left + width / 2
        tint = lin((0x967655, 0x997855, 0xA47D58)[i % 3] if boards else (0x5D5959, 0x655F59, 0x615B59)[i % 3])
        for y in (a, left):
            pts = [
                point(d, y, 0.045),
                point(e - 0.018, y, 0.045),
                point(e - 0.018, y + width * 0.5, 0.045),
                point(d, y + width * 0.5, 0.045),
            ]
            b.face(pts, (grade(tint, 0.79), tint, tint, grade(tint, 0.79)))
        if i % 2 == 0 and i + 2 <= n:
            x, y, z = point(d, edge, -0.04)
            p = Platform(b, (x, y, z), q.s[q.index(d)]["h"])
            p.column(0, 0, 0, 0.122, 0.096, 0.959, PALE)
            p.column(0, 0, 0.731, 0.125, 0.12, 0.105, COPPER)
            for h in (0.339, 0.811):
                end = point(d0 + (i + 2) * (d1 - d0) / n, edge, h)
                start = point(d, edge, h)
                low = (*start[:2], start[2] - 0.072)
                finish = (*end[:2], end[2] - 0.072)
                b.face((low, start, end, finish), (lin(MUD),) * 4)
                b.face((low, finish, end, start), (lin(MUD),) * 4)


def lookout(k, b, at, left, roof_colour):
    court = platform(k, b, at, left)
    court.box(0, 0, -0.43, 9.401, 4.711, 0.497, 0xAE9072)
    court.shade(0, 0, 0.07, 7.02, 3.1, 0x775C49)
    court.awning(0, 0, 7.86, 3.48, 2.97, roof_colour, 0.072)
    for i in (-1, 1):
        court.bench(i * 1.93, 0.31, 0.075)
    person(court, -1.603, -0.946, 0.076, INK, PALE, -1.26)
    person(court, -2.702, -1.201, 0.076, IVORY, SAND, 0.44)
    person(court, 2.97, 0.81, 0.076, RUST, PALE, 1.64)
    for i in (-1, 1):
        court.column(i * 4.101, -0.14, 0.064, 0.234, 0.223, 0.821, INK)
        court.column(i * 4.101, -0.14, 0.725, 0.246, 0.246, 0.089, COPPER)


def mastabas(k, b, rng):
    # Linked tombs in paired rows. The open aisles are deliberate.
    for j in range(2):
        for i in range(10):
            d = 2992 + i * 25 + 8 * j
            p = platform(k, b, d, 18.4 + 16 * j, -0.175)
            p.box(0, 0, -1.68, 22.301, 10.425, 2.078, 0xA58460)
            rows = rng.randrange(3, 7)
            for row in range(rows):
                h = 0.321 + 0.685 * row
                for side in (-1, 1):
                    p.box(side * 5.405, 0, h, 10.74 - 0.36 * row, 9.92 - 0.544 * row, 0.73, rng.choice(STONE))
                for m in range(-4, 5):
                    if m in (-2, 2) and row < 3:
                        continue
                    p.box(2.321 * m, -5.01 + 0.257 * row, h, 2.301, 0.535, 0.711, rng.choice(STONE))
            for side in (-1, 1):
                p.box(side * 4.628, -4.43, 0.129, 1.64, 0.13, 1.68, DARK)
                p.box(side * 4.628, -4.922, 2.29, 2.968, 0.661, 0.518, PALE)


def monument(b, name, x, y, base, width, height):
    """A framed recess in the visible face at Khufu and a gash at Menkaure."""
    if name == "Khafre":
        return
    rise = height * 0.191
    half = width * 0.5 * (1 - rise / height)
    p = Platform(b, (x - half - 0.731, y, base + rise), math.pi)
    if name == "Menkaure":

        def split(v, w):
            return p.at(-w * width * 0.5 / height + 1.04, v, w)

        for i in range(14):
            w = i * 1.83
            spread = 0.63 + 1.82 * math.sin(i * 0.21)
            p.b.face(
                [
                    split(a, h)
                    for a, h in ((-spread, w), (spread, w), (spread + 0.36, w + 1.86), (-spread + 0.28, w + 1.86))
                ],
                (lin(0x5E463B),) * 4,
            )
        return
    slope = width * 0.5 / height

    def pt(v, h, u=0.54):
        return p.at(-h * slope + u, v, h)

    p.b.face((pt(-4.48, -5.7), pt(4.48, -5.7), pt(4.48, 2.45), pt(-4.48, 2.45)), (lin(0x564435),) * 4)
    for i in range(2):
        for j in (-1, 1):
            points = []
            for depth in (1.71, 3.18):
                points.append(
                    [
                        pt(j * v, h + i * 3.62, depth)
                        for v, h in ((0, 4.54), (9.35, -0.615), (9.35, 2.614), (0, 8.025))
                    ]
                )
            a, c = points
            side = c if j == 1 else c[::-1]
            b.face(side, (lin(PALE),) * 4)
            for k in range(4):
                end = (k + 1) % 4
                edge = [c[k], c[end], a[end], a[k]]
                b.face(edge if j == 1 else edge[::-1], (lin(MUD if k < 2 else SAND),) * 4)
    for j in (-1, 1):
        for i in range(3):
            p.box(3.92 - i * 0.99, j * 5.469, -5.91 + i * 1.732, 2.61, 2.04, 1.67, STONE[i])
    for i in range(15):
        p.box(7.88 + i * 1.23, 0, -6.46 - i * 1.181, 1.51, 6.69, 0.78, STONE[i % 5])


def enclosure(k, b, x, y, z, yaw):
    """Limestone beds, forepaw repairs and granite Dream Stela."""
    p = Platform(b, (x, y, z), yaw)
    p.box(0, 0, -2.35, 72.3, 19.84, 2.337, 0xCAAD84)
    for s in (-1, 1):
        for i in range(11):
            # Courses stop short of the original carved knuckles.
            for row in range(3):
                p.box(
                    8 + i * 1.83,
                    s * (7.48 - row * 0.157),
                    row * 0.564,
                    1.81,
                    0.487,
                    0.56,
                    STONE[(i + 2 * row) % 5],
                )
        for i in range(12):
            row = i // 6
            h = 1.743 - row * 0.317
            p.box(
                -28 + 5.562 * (i % 6),
                s * (10.11 + row * 0.061),
                -1.081 + row * 1.683,
                5.34,
                1.742,
                h,
                STONE[i % 5],
            )
        for i in range(4):
            p.box(26.61, s * (3.408 + i * 1.165), 0.044, 0.39, 0.148, 1.141, 0x967755)
    # A rounded red stone between the paws. Its low stepped plinth remains
    # distinct from the shade beneath the face.
    for i in range(2):
        p.box(17.73, 0, 0.051 + i * 0.42, 4.64 - i * 0.52, 5.04 - i * 0.59, 0.461, STONE[i])
    p.box(17.62, 0, 0.81, 1.035, 2.58, 3.182, 0x9C533A)
    face = lin(0xAB5B3F)
    for j in range(12):
        a = math.pi * j / 12
        c = math.pi * (j + 1) / 12

        def rim(t, u):
            return p.at(u, 1.29 * math.cos(t), 3.991 + 1.29 * math.sin(t))

        b.face((p.at(18.14, 0, 3.99), rim(a, 18.14), rim(c, 18.14)), (face,) * 3)
        b.face((rim(a, 18.14), rim(a, 17.1), rim(c, 17.1), rim(c, 18.14)), (lin(0x8A4D38),) * 4)
    for j in range(6):
        p.box(18.162, 0, 1.231 + j * 0.411, 0.042, 2.058, 0.083, 0x814332)
    # Leave a clear gap beneath the lintels of the Valley Temple.
    temple = platform(k, b, 4644, -42.5, 0.047)
    temple.box(0, 0, -2.71, 56, 18, 3.28, 0xAF775C)
    for row in range(2):
        for i in range(-4, 5):
            temple.box(5.14 * i, row * 6.01, 0, 2.27, 2.391, 5.21, 0xA76753)
            temple.box(5.14 * i, row * 6.01, 5.17, 5.036, 2.442, 1.47, 0xBB7964)
    for a in (-1, 1):
        for i in range(4):
            temple.box(24.88 * a, 0, i * 2.511, 6.8 - 0.21 * i, 16 - 0.32 * i, 2.482, STONE[i])


def courtyard(k, b):
    walkway(k, b, 1399, 1480, -9.57, 2.62)
    walkway(k, b, 2928, 3044, 9.851, 3.12, False)
    court = platform(k, b, 2977, 12.661)
    court.box(0, 0, -0.223, 28.1, 4.8, 0.446, BASALT)
    court.bench(0.18, 1.111, 0.227)
    court.bench(8.18, 1.111, 0.227)
    person(court, 6.68, -1.345, 0.229, RUST, PALE, -2.516)
    person(court, 5.271, -1.102, 0.229, INK, IVORY, -0.731)
    for j in range(4):
        court.box(-10.561 + j * 1.724, -0.638, 0.227, 1.42, 1.91, 0.123, BASALT)
        court.box(-10.561 + j * 1.724, -0.638, 0.35, 1.28, 1.6, 0.762, 0x9A5241)
        court.box(-10.561 + j * 1.724, -0.638, 1.103, 1.451, 1.741, 0.163, 0xB57559)
    coach = platform(k, b, 4582, 8.5)
    coach.box(0, 0, -0.267, 13.93, 4.71, 0.262, 0x928578)
    for i in (1, -1):
        coach.box(5.7 * i, 0, 0.018, 0.124, 4.572, 0.018, IVORY)
    walkway(k, b, 4573, 4627, 11.931, 1.971)
    walkway(k, b, 6805, 6868, 15.874, 3.11)
    kiosk = platform(k, b, 6829, 14.64)
    kiosk.box(0, 0, -0.393, 5.676, 3.25, 0.42, SAND)
    kiosk.awning(0, 0, 5.551, 3.108, 2.795, RUST, 0.04)
    for j in range(5):
        kiosk.box(j * 0.975 - 1.924, -0.622, 0.039, 0.96, 0.633, 0.697, TEAL if j % 2 else RUST)
        kiosk.box(j * 0.975 - 1.924, -0.622, 0.726, 0.974, 0.736, 0.108, PALE)
        kiosk.column(j * 0.975 - 1.924, -0.622, 0.829, 0.182, 0.129, 0.371, STONE[j])
        kiosk.column(j * 0.975 - 1.924, -0.622, 1.172, 0.131, 0.174, 0.115, COPPER)
    person(kiosk, -0.31, 0.453, 0.038, IVORY, INK, -1.353)
    # Geometry of the two tyre paths matches the wheel spacing on the cart.
    point = k.road.pos(6841, -15.7)
    c = Platform(b, (point[0], point[1], point[2] - 0.25), 0)
    for r in (7.77, 9.03):
        for j in range(136):
            a = math.tau * j / 136
            t = math.tau * (j + 1) / 136

            def track(v, u):
                return c.at(v * math.cos(u), v * math.sin(u), 0.017)

            b.face(
                (track(r - 0.089, a), track(r + 0.089, a), track(r + 0.089, t), track(r - 0.089, t)),
                (lin(0xAB8658),) * 4,
            )
            b.face(
                (track(r + 0.089, a), track(r + 0.136, a), track(r + 0.136, t), track(r + 0.089, t)),
                (lin(0xE4C898),) * 4,
            )
    c.column(0, 0, -0.08, 3.3, 3.24, 0.35, 0xC39065, 19)
    c.column(0, 0, 0.26, 3.26, 3.36, 0.16, PALE, 19)
    for s in (-1, 1):
        c.column(2.21 * s, 0, 0.41, 0.49, 0.622, 0.803, 0xAA5535)
        c.column(2.21 * s, 0, 1.177, 0.612, 0.643, 0.107, 0xD38753)
    c.bench(0, -1.655, 0.419)


def palm(p, u, v, w, height):
    """Bent trunks with drooping fronds. Silhouette against the morning haze."""
    p.column(u, v, w, 0.253, 0.162, height, 0x895A39)
    for i in range(7):
        p.column(u, v, w + height * 0.61 + i * 0.27, 0.22, 0.167, 0.18, MUD)
    for j in range(12):
        a = j * math.tau / 12
        length = 2.18 + 0.91 * math.sin(343.541 * j) ** 2

        def leaf(r, s, a=a, j=j, length=length):
            width = 0.367 * math.sin(r * math.pi)
            x = length * r * math.cos(a) - width * s * math.sin(a)
            y = length * r * math.sin(a) + width * s * math.cos(a)
            return p.at(
                u + x, v + y, w + height + 1.28 * math.sin(r * 3.35) - r * (j % 3) * 0.744 - 0.55 * abs(width * s)
            )

        tint = lin((0x545E34, 0x647A43, 0x8D9051, 0x566E3D)[j % 4])
        for i in range(5):
            t = i / 5
            # Separate pointed leaflets and shade either side of the midrib.
            s = t + 0.198
            for side in (-1, 1):
                points = [leaf(t, 0), leaf(s, 0), leaf(s, side), leaf(t, side)]
                if i == 0:
                    points.pop()
                shade = (grade(tint, 0.79), tint, grade(tint, 0.642), grade(tint, 0.684))
                p.b.face(points if side > 0 else points[::-1], shade[: len(points)])


def pigeon_loft(p, u, v, w):
    for x in (-1, 1):
        for y in (-1, 1):
            p.box(u + 1.62 * x, v + 1.62 * y, w, 0.154, 0.154, 9.682, MUD)
    for i in range(4):
        p.box(u, v, w + 3 + i * 1.84, 3.93, 3.93, 0.176, DARK)
        for j in (-1, 1):
            for index in range(6):
                p.box(u - 1.49 + index * 0.619, v + 1.613 * j, w + 2.92 + i * 1.84, 0.249, 0.235, 1.89, 0x8A5A40)
                p.box(u + 1.613 * j, v - 1.49 + index * 0.619, w + 2.92 + i * 1.84, 0.235, 0.249, 1.89, 0x9A6C4B)
    for j in range(4):
        p.box(u, v, w + 9.774 + j * 0.494, 4.02 - 0.819 * j, 4.02 - 0.819 * j, 0.495, RUST)
    p.column(u, v, w + 11.682, 0.126, 0.026, 1.416, DARK)


def city(k, b, far, rng):
    # Streets of narrow tall flats and unfinished roof terraces around Nazlet.
    for i in range(12):
        d = 9217 + i * 14.62
        v = 36.8 + 7.41 * math.sin(d / 31)
        p = platform(k, b, d, v, 0.09 * math.cos(d))
        storeys = rng.randint(3, 6)
        h = 3.12 * storeys + 2.41
        wall = rng.choice((0xB67B5D, 0xBD946E, 0xB39E85, 0xB68159, 0xB59062, 0xAC7B66))
        p.box(0, 0, -7.81, 12.66, 10.73, h + 7.81, wall)
        for row in range(storeys):
            z = 2.56 + 3.12 * row
            p.box(0, -5.418, z - 0.483, 12.79, 0.183, 0.184, SAND)
            for j in (-1, 0, 1):
                p.box(j * 3.963, -5.452, z, 1.94, 0.224, 1.842, DARK)
                p.box(j * 3.963, -5.615, z + 0.91, 1.789, 0.44, 0.897, INK if row % 2 else TEAL)
                p.box(j * 3.963, -5.559, z - 0.13, 2.281, 0.264, 0.171, PALE)
            p.box(0, -6.072, z - 0.243, 7.231, 1.481, 0.202, SAND)
            p.box(0, -6.79, z + 0.782, 7.31, 0.087, 0.085, DARK)
            for j in range(-4, 5):
                p.box(j * 0.88, -6.814, z - 0.093, 0.072, 0.078, 0.86, DARK)
            for j in (-1, 1):
                p.box(-6.397, 2.81 * j, z, 0.121, 1.955, 1.771, DARK)
        for side in (-1, 1):
            p.box(0, 5.32 * side, h - 0.119, 12.629, 0.215, 0.952, MUD)
            p.box(6.241 * side, 0, h - 0.118, 0.215, 10.64, 0.942, MUD)
        p.box(2.44, 2.11, h, 5.113, 4.626, 2.515, wall)
        p.column(2.6, 2.01, h + 2.505, 1.387, 1.358, 1.576, INK)
        p.column(2.6, 2.01, h + 4.072, 1.383, 0.486, 0.245, IVORY)
        for v in (-3.521, -0.271):
            p.column(0.13, v, h, 0.071, 0.069, 1.721, DARK)
            p.column(0.13, v, h + 1.613, 0.11, 1.032, 0.661, IVORY, 11)
        for j in range(2):
            p.column(5.5, -4 + j * 5, h, 0.037, 0.038, 1.54 + j * 0.78, DARK)
        if i in (1, 6, 10):
            pigeon_loft(p, -3.647, -0.318, h)
        if i % 3 == 1:
            palm(p, -3.002, -8.326, -0.418, 8.162 + i * 0.26)
    for i in range(4):
        p = platform(k, far, 9289 + 61 * i, 82 + 29 * i)
        p.box(0, 0, -5.34, 16.216, 18.471, 18.75, 0xB6A387)
        for j in range(9):
            r = math.sqrt(1 - (j / 9) ** 2)
            p.column(
                0, 0, 13 + j * 0.746, 6.416 * r, 6.416 * math.sqrt(1 - ((j + 1) / 9) ** 2), 0.747, 0x817F79, 14
            )
        p.column(0, 0, 19, 0.873, 0.01, 2.388, MUD)
        for side in (-1, 1):
            u = 9.37 * side
            p.column(u, 1.053, -5.2, 1.597, 1.201, 32.516 + 4 * i, PALE)
            for j in (0, 1):
                alt = 24.31 + 3.687 * j + 4 * i
                p.column(u, 1.053, alt, 1.012, 1.994, 0.882, MUD)
                p.column(u, 1.053, alt + 0.874, 1.975, 1.941, 0.39, PALE)
                p.column(u, 1.053, alt + 1.26, 1.12, 0.848, 5.55, PALE)
            p.column(u, 1.053, 34.61 + i * 4, 1.052, 0.071, 5.842, 0x77746E)


def checkpoint(k, b):
    p = platform(k, b, 9154, 9.36)
    p.box(0, 0, -0.617, 6.84, 5.628, 0.814, MUD)
    p.box(0, 0, 0.194, 5.235, 4.461, 3.093, 0xD5BA8E)
    for side in (-1, 1):
        p.box(side * 2.633, 0, 1.252, 0.119, 3.298, 1.501, 0x304454)
        p.box(side * 2.644, 0, 2.349, 0.142, 3.28, 0.253, 0x6A8891)
        for i in range(-2, 3):
            p.box(side * 2.711, i * 0.739, 1.252, 0.099, 0.091, 1.603, MUD)
        p.box(1.864 * side, -2.24, 1.292, 1.348, 0.181, 1.463, INK)
    p.box(0, -2.243, 0.207, 1.182, 0.106, 2.4, DARK)
    p.box(0, -2.309, 0.292, 0.989, 0.057, 2.21, TEAL)
    p.box(0, 0, 3.26, 6.916, 5.535, 0.318, 0x947047)
    p.box(0, 0, 3.547, 6.991, 5.611, 0.151, PALE)
    p.box(0, 0, 3.68, 3.851, 3.751, 0.411, 0xD0AD7F)
    person(p, -2.731, -2.636, 0.201, IVORY, DARK, -1.97)
    for j in range(4):
        q = platform(k, b, 9159.18 + 8.686 * j, 10.729)
        palm(q, 0, 0, -0.21, 6.186 + j * 1.091)


def build(k, b, far):
    rng = Random(2126)
    mastabas(k, b, rng)
    courtyard(k, b)
    checkpoint(k, b)
    city(k, b, far, rng)
    for d, left, cloth in (
        (133, 15.2, SAND),
        (1463, 10.4, TEAL),
        (2991, 12.9, SAND),
        (4597, 9.31, TEAL),
        (6867, -12.81, RUST),
        (9198, 11.47, PALE),
    ):
        lookout(k, b, d, left, cloth)
    # Low stone walls and smooth capping stones beside the climbing lanes.
    for d0, d1, lane in (
        (42, 123, -6.751),
        (1442, 1500, 6.157),
        (2867, 2936, -6.586),
        (4580, 4613, -6.221),
        (6877, 6937, -5.939),
        (9056, 9146, -6.009),
    ):
        for d in range(d0, d1, 4):
            p = platform(k, b, d, lane)
            p.box(0, 0, -0.147, 3.86, 0.71, 0.61, 0xA98964)
            p.box(0, 0, 0.462, 3.901, 0.764, 0.087, PALE)
            p.column(-1.873, 0, -0.13, 0.407, 0.326, 0.93, SAND)
    for start, end, separation in (
        (68, 178, 7),
        (1355, 1526, 9),
        (2886, 3056, 13),
        (4472, 4675, 9),
        (6764, 6901, 10),
        (9026, 9336, 11),
    ):
        for d in range(start, end, separation):
            side = -1 if rng.random() < 0.5 else 1
            if start in (6764, 4472):
                side = 1
            p = platform(k, b, d, side * rng.uniform(20, 32))
            for _ in range(4):
                u, v = rng.uniform(-2.53, 2.53), rng.uniform(-4, 4)
                x, y, _ = p.at(u, v, 0)
                w = rng.uniform(0.663, 2.484)
                stone(
                    b,
                    x,
                    y,
                    k.height_at(x, y) - 0.673,
                    w,
                    w * 0.81,
                    w * 0.722 + 0.462,
                    p.yaw + rng.uniform(-0.45, 0.45),
                    rng.choice(STONE),
                    rng,
                )
    # Long layered ridges where the western edge of the field meets the dunes.
    for i in range(36):
        p = platform(k, b, 6604 + 22 * i, -94 - 14 * math.cos(i * 0.21), 0.27)
        for j in range(3):
            x, y, z = p.at(0, -1.9 * j, j * 2.47 - 1.85)
            stone(b, x, y, z, 24 - j * 0.71, 16.65 - 2.417 * j, 4.117, p.yaw, STONE[(i + j) % 5], rng)
