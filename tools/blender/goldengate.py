"""JFK Drive from the conservatory lawns to the Great Highway, in measured metres."""

import itertools
import math
from math import cos, hypot, pi, sin, tau

from mathutils import Vector
from worldkit import Painted, lin

LENGTH = 6375
PROFILE = (
    (0, 72),
    (520, 77),
    (1010, 66),
    (1680, 70),
    (2100, 62),
    (2460, 68),
    (3040, 52),
    (3460, 55),
    (4020, 44),
    (4610, 46),
    (5550, 15),
    (6000, 7),
    (6375, 6),
)


def elevation(d):
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def direction(d):
    inland = 0.31 * math.sin(d / 221) + 0.22 * math.sin(d / 97) + 0.115 * math.sin(d / 49)

    def smooth(t):
        t = min(1, max(0, t))
        return t * t * (3 - 2 * t)

    # A short bend reveals each landmark on the preceding straight, then passes beside it.
    for at, angle in ((80, 0.54), (1680, -0.43), (3040, 0.44), (4020, -0.43), (5550, -0.37)):
        entry = smooth((d - at + 65) / 50)
        exit = smooth((d - at - 186) / 85)
        if entry > 0 and exit < 1:
            curve = angle * smooth((d - at - 20) / 62)
            weight = entry * (1 - exit)
            inland = inland * (1 - weight) + curve * weight
    coast = smooth((d - 5920) / 195)
    return inland * (1 - coast) + coast * (-0.10 - 1.36 * smooth((d - 6200) / 85))


path = [(-128.0, 0.0)]
for i in range(-127, LENGTH + 501):
    h = direction(i - 0.5)
    x, y = path[-1]
    path.append((x + math.cos(h), y + math.sin(h)))


def pos(d, lane=0):
    n = max(0, min(len(path) - 2, math.floor(d) + 128))
    f = d + 128 - n
    x, y = path[n]
    u, v = path[n + 1]
    h = direction(d)
    return x + (u - x) * f - math.sin(h) * lane, y + (v - y) * f + math.cos(h) * lane


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    samples = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = pos(d)
        samples.append(
            {
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": direction(d),
                "k": (direction(d + 1) - direction(d - 1)) / 2,
                "d": d,
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    return samples, stages, LENGTH, sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH, 0


# All dimensions here are metres. The section plane runs along the drive (u) and left (v).
LAKES = ((1797, 43, 77, 33), (3150, -46, 112, 33))
SAND = pos(6250)[0] + 42
MEADOW = 43.84


def transform(centre, yaw):
    x, y, z = centre
    c, s = cos(yaw), sin(yaw)

    def point(u, v, w):
        return x + c * u - s * v, y + s * u + c * v, z + w

    return point


def frame(d, left, up=0):
    return transform((*pos(d, left), elevation(d) + up), direction(d))


def blend(a, b, v):
    t = min(1, max(0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def land(road, col, theme, bc):
    lakes = [
        (*pos(d, l), cos(direction(d)), sin(direction(d)), length, width, elevation(d) - 1.10)
        for d, l, length, width in LAKES
    ]

    def height(x, y):
        _, idx, gap = road.tree.find((x, y, 0))
        s = road.s[idx]
        dx, dy = x - s["x"], y - s["y"]
        d = s["d"] + cos(s["h"]) * dx + sin(s["h"]) * dy
        left = cos(s["h"]) * dy - sin(s["h"]) * dx
        z = elevation(d) - 0.16
        # Disconnect the ocean from the road frame before the last bend. Leave the
        # full run-out on dry land even where it turns south along Ocean Beach.
        if x > SAND - 40:
            high = max(SAND - 11, SAND - 11 + (-400 - y) * 0.112)
            return z - (z - 0.65) * blend(high, high + 12, x) - 1.8 * blend(high + 12, high + 20, x)
        if 3900 < d < 4280 and left > 8:
            plateau = blend(3900, 3980, d) * blend(4280, 4200, d) * blend(8, 12, left) * blend(65, 40, left)
            z += (MEADOW - z) * plateau
            if plateau > 0.99:
                return MEADOW
        for cx, cy, c, s, length, width, level in lakes:
            if abs(x - cx) > 150:
                continue
            along = (x - cx) * c + (y - cy) * s
            across = -(x - cx) * s + (y - cy) * c
            radius = hypot(along / length, across / width)
            if radius < 1.22:
                return level - 1.3 + (z - level + 1.3) * blend(0.99, 1.19, radius)
        hills = blend(15, 95, gap)
        return z + hills * (
            4.6 * sin(x * 0.028 + y * 0.045) + 2.4 * cos(x * 0.051 - y * 0.007) + min(gap * 0.072, 16)
        )

    # A ground grid, independent of road curvature. Never fold a wide verge back
    # over the asphalt. Keep the detailed grid local to the route.
    b = bc.Builder("Rolling park lawns", "terrain")
    b.colours = []
    highway = pos(6120)[0]

    def point(x, y):
        z = height(x, y)
        _, idx, gap = road.tree.find((x, y, 0))
        d = road.s[idx]["d"]
        tone = 0xA3BB68 if gap < 41 else 0x648450
        if 3900 < d < 4260 and road.s[idx]["y"] + 9 < y < road.s[idx]["y"] + 42:
            tone = 0xB6A264
        if x > highway:
            tone = 0xE9D09F
        c = lin(tone)
        light = 0.89 + 0.099 * sin(0.47 * x + 0.24 * y) + 0.086 * cos(0.18 * x - 0.49 * y)
        if x > highway:
            light = 0.95 + 0.045 * sin(0.32 * x + 0.21 * y)
        return (x, y, z), (light * c[0], light * c[1], light * c[2], 1), gap

    ys = range(-780, 406, 5)
    prev = None
    for x in range(-240, 6101, 5):
        row = [point(x, y) for y in ys]
        if prev:
            for j in range(len(row) - 1):
                quad = prev[j], row[j], row[j + 1], prev[j + 1]
                if min(v[2] for v in quad) > 184:
                    continue
                b.quad(*(v[0] for v in quad))
                b.colours.extend(v[1] for v in quad)
        prev = row
    return b.build(col), height


def road_surface(road, st, length, col, bc):
    tar = bc.Builder("Road", "asphalt")
    paint = bc.Builder("RoadPaint", "paint")
    walks = bc.Builder("Kerbs, crossings and footpaths", "terrain")
    walks.colours = []
    for i in range(road.index(-78), len(road.s) - 1):
        d = road.s[i]["d"]
        crossing = d in (332, 864, 1504, 2076, 2824, 3408, 3904, 4444, 5372, 5832, 6108, 6132)

        def ribbon(builder, left, right, up, colour=None, outer=None, i=i):
            h = up if outer is None else outer
            builder.quad(
                road.at(i, left, up), road.at(i, right, h), road.at(i + 1, right, h), road.at(i + 1, left, up)
            )
            if colour is not None:
                builder.colours.extend([lin(colour)] * 4)

        ribbon(tar, 4.8, -4.8, 0)
        if crossing:
            for j in range(-5, 6):
                ribbon(paint, j * 0.86 + 0.24, j * 0.86 - 0.24, 0.021)
        for side in (-1, 1):

            def band(a, b, h, tone, side=side):
                ribbon(walks, *sorted((side * a, side * b), reverse=True), h, tone)

            if not crossing and d >= 2240:
                for a in (3.03, 3.6):
                    ribbon(paint, a * side + 0.061, a * side - 0.061, 0.021)
                if i % 3 == 0:
                    p = road.at(i, 3.09 * side, 0.019)
                    q = road.at(i, 3.54 * side, 0.019)
                    u = road.at(i + 1, 3.09 * side, 0.019)
                    v = road.at(i + 1, 3.54 * side, 0.019)

                    def stripe(a, b, t):
                        return Vector(a).lerp(Vector(b), t)

                    pts = (stripe(p, u, 0.15), stripe(q, v, 0.4), stripe(q, v, 0.48), stripe(p, u, 0.23))
                    paint.quad(*(pts if side < 0 else reversed(pts)))
                if i % 4 < 2:
                    band(0.035, 0.116, 0.018, 0xF0BE62)
            if crossing:
                band(4.8, 5.33, 0.04, 0xF2BC49)
                ribbon(walks, side * 5.33, side * 5.73, 0.04, 0xD3C9B6, 0.11)
            else:
                ribbon(walks, side * 4.8, side * 4.8, -0.24, 0xADA99D, 0.12)
                band(4.8, 5.11, 0.12, 0xDBD2BB)
                band(5.11, 5.73, 0.11, 0xBAAF9D)
            band(5.73, 8.55, 0.11, 0xB1A997 if d < 6120 else 0xD6C5AD)
            ribbon(walks, side * 8.55, side * 8.55, 0.11, 0xA2947E, -2.6)
    tar.build(col)
    paint.build(col)
    walks.build(col)


class Park:
    def __init__(self, k):
        self.art = Painted(k)
        self.rng = k.rng
        self.height = k.height_at
        self.road = k.road
        self.crowns = Painted(k, "paint")
        self.crowns.b.name = "ParkCrowns"
        self.crowns.b.uvs = []

    def face(self, colour, *pts):
        self.art.face(pts, (lin(colour),) * len(pts))

    def block(self, base, a, b, h, yaw, colour):
        self.art.box(base, (a, b, h), yaw, lin(colour))

    def tower(self, base, r, top, h, colour, n=12):
        self.art.tube(base, r, top, h, lin(colour), lin(colour), n, lin(colour))

    def beam(self, a, b, w, tone):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        side = axis.orthogonal().normalized() * w * 0.5
        end = axis.cross(side)
        corners = [side + end, side - end, -side - end, end - side]
        for j, v in enumerate(corners):
            u = corners[j - 1]
            self.face(tone, a + v, a + u, b + u, b + v)

    def mound(self, p, a, b, z, tone, n=8):
        x, y, h = p
        ring = [(x + a * cos(i * tau / n), y + b * sin(i * tau / n), h) for i in range(n)]
        cap = [
            (x + 0.72 * a * cos(i * tau / n), y + 0.72 * b * sin(i * tau / n), h + 0.74 * z) for i in range(n)
        ]
        for i in range(n):
            self.face(tone, ring[i - 1], ring[i], cap[i], cap[i - 1])
            self.face(tone, cap[i - 1], cap[i], (x, y, h + z))

    def planted(self, d, left):
        x, y = pos(d, left)
        return transform((x, y, self.height(x, y)), direction(d))

    def foliage(self, root, yaw, half, height, tone, cypress):
        # Both species use the original local cutouts. Split the crown between
        # angled boughs so it has depth from a moving camera.
        x, y, z = root
        # Include transparent corners when sizing a crown close to the walk.
        # Keep the large trees overhead and trim the width of the low shrubs.
        _, idx, gap = self.road.tree.find((x, y, 0))
        if gap < half + 9.35:
            level = self.road.s[idx]["z"]
            if z < level + 1.1:
                half = min(half, gap - 9.35)
                if half < 0.3:
                    return
            else:
                z = max(z, level + 3.85)
        for turn in (yaw, yaw + pi * 0.5):
            dx, dy = half * cos(turn), half * sin(turn)
            self.crowns.face(
                (
                    (x - dx, y - dy, z),
                    (x + dx, y + dy, z),
                    (x + dx, y + dy, z + height),
                    (x - dx, y - dy, z + height),
                ),
                (lin(tone),) * 4,
            )
            u, v = (0.505, 0.999) if cypress else (0.001, 0.485)
            self.crowns.b.uvs.extend([(u, 1), (v, 1), (v, 0), (u, 0)])

    def tree(self, d, left, scale, cypress):
        p = self.planted(d, left)
        rng = self.rng
        trunk = 0x5E5441 if cypress else 0xAE9981
        high = (8.2 if cypress else 13.1) * scale
        bend = -2.4 * scale if cypress else 0.38
        self.beam(p(0, 0, -1.3), p(bend * 0.62, 0.5, high * 0.64), 0.59 * scale, trunk)
        tone = (
            rng.choice((0xD6F2D1, 0xDDEABC, 0xFFFEED))
            if cypress
            else rng.choice((0x96B786, 0xABC392, 0xCAE2AD))
        )
        self.foliage(
            p(bend, 0.42, high * 0.24), direction(d) + 0.29 * sin(d), 8.05 * scale, high * 1.32, tone, cypress
        )
        for j in range(3):
            a = j * 2.39 + d
            u = bend + scale * cos(a) * 3.9
            v = scale * sin(a) * 3.51
            h = high * (0.69 + 0.095 * j)
            self.beam(p(0.44 * bend, 0.32, high * 0.44), p(u, v, h), 0.237 * scale, trunk)
            self.foliage(
                p(u, v, h - 0.27 * high), a, scale * 4.35, high * (0.73 if cypress else 0.79), tone, cypress
            )

    def plantings(self):
        # Tie the far banks to the wooded skyline, leaving windows onto the
        # water. Avoid the open approach to the glasshouse and the mill.
        for start, end, bank, width in (
            (40, 320, -1, 82),
            (1530, 1910, 1, 81),
            (3000, 3270, -1, 85),
            (3910, 4320, 1, 44),
            (5430, 5770, 1, 49),
            (5770, 6050, -1, 64),
            (6160, 6224, -1, 43),
            (6290, 6560, -1, 32),
        ):
            for d in range(start, end, 7):
                left = bank * (width + self.rng.uniform(0, 22))
                if d >= 6290:
                    left = -self.rng.uniform(21, 40)
                if d >= 6160 and d < 6230 and pos(d, left)[0] > SAND - 26:
                    continue
                self.tree(d, left, self.rng.uniform(0.73, 1.67), d > 3500 or self.rng.random() < 0.4)
                for k in range(3):
                    q = self.planted(d + 2 * k, left - bank * self.rng.uniform(3, 9))
                    self.foliage(
                        q(0, 0, -1.6), direction(d) + k, 6.75, self.rng.uniform(4, 7.65), 0xC4DC9D, True
                    )
        # Low mixed borders and quieter breaks between the spring flowers.
        for start, end, bank, left in (
            (55, 157, -1, 11.9),
            (237, 325, -1, 13),
            (1560, 1719, 1, 13),
            (1855, 1915, 1, 13),
            (2950, 3045, -1, 12.3),
            (3260, 3320, -1, 15),
            (5410, 5557, 1, 13),
            (5690, 5765, 1, 15),
        ):
            for d in range(start, end, 3):
                q = self.planted(d, bank * left)
                self.foliage(q(0, 0, -0.41), direction(d), 2.8, 1.63 + 0.29 * sin(d), 0xC4D98E, True)
                for i in range(8):
                    u = self.rng.uniform(-1.6, 1.6)
                    v = self.rng.uniform(0.55, 1.87) * -bank
                    for j in range(4):
                        self.face(
                            self.rng.choice((0x73934A, 0x396D4E, 0x72853F)),
                            q(u - 0.23, v, -0.2),
                            q(u + 0.23, v, -0.2),
                            q(u + 0.32 * cos(j), v + 0.23 * sin(j), 0.2 + 0.44 * self.rng.random()),
                        )
                    self.mound(
                        q(u, v, 0.28),
                        0.16,
                        0.18,
                        0.18,
                        self.rng.choice((0xCF6281, 0xF9C738, 0xE57A4D, 0xBDA5C8)),
                        5,
                    )

    def avenues(self):
        rng = self.rng
        reserves = (
            (-1, 0, 345),
            (1, 392, 571),
            (-1, 833, 1050),
            (1, 1440, 2000),
            (-1, 2100, 2390),
            (-1, 2800, 3380),
            (1, 3810, 4350),
            (1, 5330, 5790),
            (-1, 5880, 6120),
        )
        for d in range(-36, 6108, 11):
            for side in (-1, 1):
                open_view = any(side == bank and a <= d <= b for bank, a, b in reserves)
                left = side * (rng.uniform(94, 130) if open_view else rng.uniform(13, 48))
                if (d > 5910 and side < 0) or (d > 5975 and side > 0 and left > 42):
                    continue
                self.tree(d, left, rng.uniform(0.68, 1.44), d > 3850 or rng.random() < 0.34)
                if d % 3 == 0 and d < 5870:
                    self.tree(d, side * rng.uniform(111, 154), rng.uniform(1.3, 2.06), True)
                if open_view:
                    continue
                for j in range(3):
                    q = self.planted(d + 3 * j, side * rng.uniform(13.2, 21))
                    self.foliage(q(0, 0, -0.9), d * 0.33 + j, 3.75, rng.uniform(1.9, 4.83), 0xD8ECA2, True)
        # Fluted acorn standards. The edge of the walk is 8.55 m from the centre.
        for d in range(30, LENGTH, 57):
            q = frame(d, -8.93)
            for r, t, z, h, colour in (
                (0.23, 0.2, -1.5, 1.85, 0x35463E),
                (0.16, 0.085, 0.35, 4.59, 0x44544B),
                (0.16, 0.32, 4.94, 0.24, 0x405447),
                (0.31, 0.23, 5.18, 0.48, 0xFFF5D0),
                (0.24, 0.04, 5.66, 0.21, 0x374A44),
            ):
                self.tower(q(0, 0, z), r, t, h, colour, 8)

    def flowers(self, d, left, long, wide, tones):
        q = self.planted(d, left)

        def ground(u, v, dz):
            x, y, _ = q(u, v, 0)
            return x, y, self.height(x, y) + dz

        for j, tone in enumerate(tones):
            r = (j + 1) / len(tones)
            inner = j / len(tones)

            def petal(t, k, up):
                return ground(long * k * cos(t), wide * k * sin(t), up)

            for i in range(36):
                a, b = i * tau / 36, (i + 1) * tau / 36
                if j:
                    self.face(
                        tone, petal(a, inner, 0.14), petal(b, inner, 0.14), petal(b, r, 0.14), petal(a, r, 0.14)
                    )
                else:
                    self.face(tone, petal(a, 0, 0.14), petal(b, r, 0.14), petal(a, r, 0.14))
                self.face(0x506F3D, petal(a, r, -0.1), petal(b, r, -0.1), petal(b, r, 0.15), petal(a, r, 0.15))
                for k in range(3):
                    t = a + (b - a) * self.rng.random()
                    rad = self.rng.uniform(inner, r)
                    x, y, z = petal(t, rad, self.rng.uniform(0.18, 0.37))
                    self.face(0x547434, (x - 0.055, y, z - 0.27), (x + 0.055, y, z - 0.27), (x, y, z))
                    self.tower((x, y, z), 0.047, 0.109, 0.155, tone, 5)

    def conservatory(self):
        # Eight facets on the drum and lantern. Three glazing bars subdivide each face.
        p = frame(205, -40)
        h = direction(205)
        trim = 0xFCFCF1
        shadow = 0xB6CCC9
        panes = (0xA9C4BE, 0xC0D5D0, 0xB5CCC9, 0xC4D5D2)
        self.block(p(0, 0, -1.35), 15, 60, 2.48, h, 0xDBD4BE)
        self.tower(p(0, 0, 0.8), 8.7, 8.7, 0.6, trim, 8)
        sections = [
            (1.3, 8.3),
            (8.8, 8.3),
            (9.35, 8.64),
            (10, 7.74),
            (11.4, 7.74),
            (12.3, 7.4),
            (14.3, 6.41),
            (16.1, 4.6),
            (17.15, 2.25),
            (18.4, 2.25),
            (19.1, 0.42),
        ]

        def octagon(j, level):
            z, r = sections[level]
            a = (j // 3 + 0.5) * pi / 4
            f = j % 3 / 3
            return p(
                r * (cos(a) * (1 - f) + cos(a + pi / 4) * f), r * (sin(a) * (1 - f) + sin(a + pi / 4) * f), z
            )

        for k in range(1, len(sections)):
            for j in range(24):
                a, b = octagon(j, k - 1), octagon(j + 1, k - 1)
                c, d = octagon(j + 1, k), octagon(j, k)
                tone = trim if k in (2, 3, 5, 10) else panes[(j + k) % 4]
                self.face(tone, a, b, c, d)
                self.beam(a, d, 0.26 if j % 3 == 0 else 0.1, trim)
                self.beam(c, d, 0.21 if k in (1, 2, 4, 8, 9) else 0.112, trim)
        self.tower(p(0, 0, 18.86), 0.43, 0.08, 1.85, trim, 8)
        for side in (-1, 1):
            # Whitewashed barrel vaults stepping down to the narrow linking bays.
            for start, end, rad, wall, rise in ((6, 17, 5.65, 4.6, 2.22), (17, 28, 7.15, 5.5, 3.56)):
                q = range(start * 2, end * 2 + 1, 2)
                for j in q:
                    v = side * j * 0.5
                    for front in (-rad, rad):
                        self.beam(p(front, v, 1), p(front, v, wall), 0.175, trim)
                    if j == end * 2:
                        continue

                    def arc(i, offset, rad=rad, v=v, side=side, wall=wall, rise=rise):
                        return p(rad * cos(i * pi / 14), v + side * offset, wall + rise * sin(i * pi / 14))

                    for i in range(14):
                        a, b, c, d = arc(i, 0), arc(i + 1, 0), arc(i + 1, 1), arc(i, 1)
                        self.face(self.rng.choice(panes), a, b, c, d)
                        self.beam(a, b, 0.116, trim)
                        if j == start * 2 or j == end * 2 - 2:
                            self.face(shadow, a, b, p(0, v, wall - 0.04))
                    for u in (-rad, rad):
                        self.face(0x89A9A3, p(u, v, 1), p(u, v + side, 1), p(u, v + side, wall), p(u, v, wall))
                    if j % 4 == 0:
                        self.tower(p(0, v, wall + rise), 0.14, 0.012, 1, trim, 6)
                        if start == 17:
                            self.block(p(-rad + 0.65, v, wall - 0.28), 2.12, 1.41, 1.38, h, trim)
                            self.face(
                                0x6E8E8D,
                                p(-rad - 0.42, v - 0.51, wall),
                                p(-rad - 0.42, v + 0.51, wall),
                                p(-rad - 0.42, v + 0.51, wall + 0.81),
                                p(-rad - 0.42, v - 0.51, wall + 0.81),
                            )
                            self.art.roof(p(-rad + 0.65, v, wall + 1.1), 2.1, 1.48, 0.8, h, lin(trim))
                mid = side * (start + end) / 2
                for u in (rad, -rad):
                    for z in (1.25, 3.76, wall):
                        self.block(p(u, mid, z), 0.36, end - start + 0.2, 0.185, h, trim)
                self.block(p(0, mid, wall + rise - 0.1), 0.27, end - start + 0.26, 0.44, h, trim)
                self.block(p(0, side * end, 1), rad * 2, 0.17, wall - 1, h, shadow)
            for v in (8, 15, 18, 23, 27):
                self.tower(p(-6.02 if v < 17 else -7.55, side * v, 0.95), 0.54, 0.39, 4.53, trim, 8)
            for v in (1.5, 3.7):
                self.tower(p(-10.4, v * side, 1), 0.26, 0.25, 4.98, trim, 10)
                self.tower(p(-10.4, v * side, 5.66), 0.41, 0.42, 0.49, trim, 10)
        self.block(p(-8.67, 0, 5.98), 4.91, 8.92, 0.54, h, trim)
        self.art.roof(p(-8.67, 0, 6.49), 4.96, 8.96, 2, h, lin(trim))
        self.block(p(-7.77, 0, 1), 0.35, 2.79, 3.79, h, 0x456B66)
        for j in range(9):
            self.block(p(-15 + j * 0.52, 0, -0.8), 0.555, 8.4, 0.83 + 0.14 * j, h, 0xE1DAC5)
        # Planted valley, centred stair and a spring floral clock tilted towards the approach.
        for side in (-1, 1):
            for j in range(3):
                self.flowers(148 + j * 13, -40 + side * 12, 5.8, 6.7, (0xFFCB3C, 0xEEE6CE, 0xDD413F, 0x802A62))
        for d, left in (
            (132, -13),
            (149, -16),
            (176, -16),
            (189, -12),
            (224, -14),
            (238, -18),
            (126, -67),
            (160, -65),
            (185, -71),
        ):
            q = self.planted(d, left)
            size = self.rng.uniform(6.8, 10.35)
            self.tower(q(0, 0, -0.5), 0.52, 0.32, size + 0.6, 0x735136)
            for j in range(16):
                a = j * tau / 16
                end = size + (0.3 if j % 2 else -1.67)

                def leaf(r, w, z, q=q, a=a):
                    return q(r * cos(a) - w * sin(a), r * sin(a) + w * cos(a), z)

                self.face(
                    0x437638,
                    leaf(0, 0, size),
                    leaf(2.19, -0.68, size + 1.23),
                    leaf(4.4, 0, end),
                    leaf(2.19, 0.68, size + 1.23),
                )
                self.beam(leaf(0, 0, size), leaf(2.23, 0, size + 1.26), 0.083, 0xA4A148)
        q = self.planted(169, -14.8)

        def dial(a, r, up=0):
            return q(2.7 * r * cos(a), 4.2 * r * sin(a), 2.34 * r * cos(a) + 2.22 + up)

        for i in range(60):
            a, b = i * tau / 60, (i + 1) * tau / 60
            self.face(0xFFCA4F if i % 5 == 0 else 0x65893F, dial(a, 0.99), dial(b, 0.99), dial(0, 0))
            self.face(0xAD3653, dial(a, 0.99), dial(b, 0.99), dial(b, 1.1), dial(a, 1.1))
            x, y, z = dial(a, 1.1)
            u, v, w = dial(b, 1.1)
            self.face(0x5D713D, (x, y, z), (u, v, w), (u, v, w - 5), (x, y, z - 5))
        for a, r in ((0.93, 0.58), (-1.34, 0.86)):
            self.beam(dial(0, 0, 0.17), dial(a, r, 0.17), 0.155, 0xFCF9F1)

    def promenade(self):
        # Painted grand on a low apron. Lift one side of the lid on a slender prop.
        p = frame(467, 11)
        h = direction(467)
        self.block(p(0, 0.35, -0.72), 10, 4.74, 0.79, h, 0xC1A483)
        gold = 0xEDAB28
        black = 0x262226
        for u, v in ((-0.85, -0.2), (0.85, -0.2), (0.46, 1.6)):
            self.tower(p(u, v, 0.07), 0.074, 0.091, 0.85, black, 7)
        self.block(p(0, 0.12, 0.886), 2.22, 0.85, 0.28, h, gold)
        self.block(p(0.28, 1.1, 0.896), 1.54, 1.17, 0.27, h, gold)
        self.block(p(0.22, 0.67, 1.18), 1.53, 1.67, 0.034, h, black)
        self.beam(p(-0.28, 0.75, 1.21), p(-0.28, 0.75, 2.02), 0.05, black)
        self.face(gold, p(-1, -0.19, 2.36), p(1.04, -0.19, 1.22), p(1.04, 1.64, 1.22), p(-0.64, 1.64, 2.17))
        self.block(p(0, -0.42, 0.98), 2.22, 0.48, 0.13, h, 0xF5F4E8)
        for i in range(35):
            if i % 7 in (2, 6):
                continue
            self.block(p(-1.01 + 0.06 * i, -0.43, 1.1), 0.036, 0.23, 0.055, h, 0x252423)
        for u in (-4.67, 4.67):
            self.tower(p(u, 0, 0.07), 0.47, 0.71, 0.73, 0x306857)
            self.mound(p(u, 0, 0.78), 0.73, 0.73, 0.72, 0x6D933E)
        for u in (-3.45, -2.37, 2.21, 3.46):
            self.block(p(u, 0, 0.46), 0.79, 0.81, 0.083, h, 0xF2B417)
            self.block(p(u, 0.34, 0.51), 0.78, 0.085, 0.68, h, 0xFFCC22)
            for side in (-1, 1):
                self.block(p(u + side * 0.34, 0, 0.07), 0.068, 0.77, 0.42, h, 0xDE8A10)
        p = frame(951, -31)
        self.tower(p(0, 0, -2), 17, 17, 2.24, 0x667F8D, 48)
        for j in range(4):
            for i in range(72):

                def swirl(a, up, j=j):
                    r = 9 + sin(3 * a) * 3 + j + up
                    return p(r * cos(a), r * sin(a), 0.28)

                a, b = i * tau / 72, (i + 1) * tau / 72
                self.face(
                    (0xFDD257, 0xE97452, 0xBE6278, 0xF3EFE4)[j],
                    swirl(a, 0),
                    swirl(b, 0),
                    swirl(b, 0.65),
                    swirl(a, 0.65),
                )
        q = frame(2240, -25)
        for v in range(-10, 11, 4):
            self.mound(q(1, v, -3), 9, 5.4, 10 + 4 * cos(v * 0.19), 0x656456)
            self.mound(q(2, v, 4.33), 5, 4, 6, 0x466744)
        for i in range(32):
            v = i * 0.17 - 2.7
            self.face(
                self.rng.choice((0x9FBCBD, 0xD1DFD8, 0xF4F3DF)),
                q(-3, v, 10.23),
                q(-3, v + 0.16, 10.21),
                q(-9, v + 0.26, 0.18),
                q(-9, v, 0.18),
            )
        self.tower(q(-9, 0, -0.86), 5.3, 5.3, 1.14, 0x73A8AE, 24)

    def lakes(self):
        for d, left, length, width in LAKES:
            p = frame(d, left, -1.1)
            model = d == 3150
            for j in range(144):
                a, b = j * tau / 144, (j + 1) * tau / 144

                def point(t, r, z, p=p, length=length, width=width):
                    return p((length + r) * cos(t), (width + r) * sin(t), z)

                water = 0x509093 if model else 0x487F74
                self.face(water, p(0, 0, 0), point(a, 0.33, 0), point(b, 0.33, 0))
                # Carry the bank into the ground mesh. A narrow concrete coping
                # sits just proud of the model lake. The other shore is rough rock.
                rim = 0.31 if model else self.rng.uniform(0.22, 0.61)
                tone = 0xB8B6A9 if model else self.rng.choice((0x77715F, 0x907F69, 0xACAA97))
                self.face(
                    tone,
                    point(a, -0.33, -0.12),
                    point(b, -0.33, -0.12),
                    point(b, -0.33, rim),
                    point(a, -0.33, rim),
                )
                self.face(
                    tone, point(a, -0.33, rim), point(b, -0.33, rim), point(b, 0.82, rim), point(a, 0.82, rim)
                )
                self.face(
                    0x809052, point(a, 0.77, rim), point(b, 0.77, rim), point(b, 8, 0.21), point(a, 8, 0.21)
                )
                if not model and j % 3:
                    self.mound(point(a, 0.11, 0.02), 1.37, 1.21, rim + 0.33, tone)
                    for _ in range(4):
                        x, y, z = point(a, self.rng.uniform(-0.96, 0.3), -0.14)
                        self.face(
                            0x748031,
                            (x - 0.135, y, z),
                            (x + 0.135, y, z),
                            (x + 0.33, y + 0.24, z + self.rng.uniform(0.67, 1.47)),
                        )
                # Short reflections with tapered ends. Keep the centre open for the sailboats.
                for _ in range(4):
                    r = self.rng.uniform(0.35, 0.95)
                    u, v = r * length * cos(a), r * width * sin(a)
                    self.face(
                        self.rng.choice((0x6AA6A0, 0x9ABCAC, 0x588A86)),
                        p(u - 0.43, v, 0.021),
                        p(u, v + 0.12, 0.021),
                        p(u + 0.85, v, 0.021),
                    )
        self.bridge()
        # Model yacht clubhouse on the west bank, with low hipped roof, porch and flag pole.
        p = frame(3286, -34)
        h = direction(3286)
        self.block(p(0, 0, -2), 9, 22, 6, h, 0xE0D2AB)
        self.art.roof(p(0, 0, 4), 23, 10, 2.5, h + pi / 2, lin(0x974D39))
        self.block(p(-5.1, 0, 3.64), 2.85, 21, 0.29, h, 0x924E3B)
        for i in range(-9, 10, 3):
            self.block(p(-4.55, i, 1.2), 0.15, 1.86, 1.85, h, 0x3B6065)
            self.tower(p(-6, i, -1), 0.124, 0.13, 4.68, 0xEBD8BA)
        self.tower(p(-8, 8, -1), 0.111, 0.052, 12, 0xE7EEE0)
        self.face(0xBC4240, p(-8, 8, 11), p(-8, 8, 9.73), p(-8, 10.88, 10.28))
        q = frame(3150, -46, -1.1)
        self.mound(q(54, -13, -0.28), 7.6, 4.2, 1.29, 0x807A62)
        for j in range(9):
            self.mound(q(51 + j * 0.68, -12 + 0.43 * sin(j), 0.785), 0.33, 0.29, 0.199, 0x3F4932)

    def bridge(self):
        # The line of the two barrels is diagonal across the water. The pantile
        # pavilion and the island are on the far side, away from the boat paths.
        centre = frame(1797, 32)(-9, 0, 0)
        h = direction(1797) - pi / 2 + 0.42
        p = transform(centre, h)
        for centre in (-6, 6):
            for i in range(22):
                a, b = i * pi / 22, (i + 1) * pi / 22

                def arch(t, r, v, centre=centre):
                    return p(centre + (5.11 + r) * cos(t), v, -0.92 + (2.88 + r) * sin(t))

                stone = self.rng.choice((0x8B8975, 0xABA88D, 0x777963, 0xA49170))
                for v in (-2.16, 2.16):
                    self.face(stone, arch(a, 0, v), arch(b, 0, v), arch(b, 0.62, v), arch(a, 0.62, v))
                    self.face(
                        0x776A57,
                        arch(a, 0.62, v),
                        arch(b, 0.62, v),
                        p(centre + 5.73 * cos(b), v, 2.63),
                        p(centre + 5.73 * cos(a), v, 2.63),
                    )
                self.face(
                    (0x99614A, 0xAA735B, 0xB67959)[i % 3],
                    arch(a, 0, -2.16),
                    arch(b, 0, -2.16),
                    arch(b, 0, 2.16),
                    arch(a, 0, 2.16),
                )
        self.block(p(0, 0, -1.52), 1.69, 4.32, 4.2, h, 0x86795F)
        self.block(p(0, 0, 2.62), 27.4, 4.41, 0.21, h, 0xB5A588)
        for side in (-1, 1):
            self.block(p(12.44 * side, 0, -1.26), 2.74, 4.33, 3.91, h, 0x847655)
            self.block(p(0, side * 2.24, 1.91), 1.2, 0.18, 0.74, h, 0xC0B5A2)
            for j in range(31):
                self.block(
                    p(j * 0.9 - 13.5, side * 2.009, 2.69),
                    0.899,
                    0.43,
                    self.rng.uniform(0.79, 1),
                    h,
                    self.rng.choice((0x7E7362, 0x8E816E, 0x918978, 0xAEA18A)),
                )
            for j in range(16):
                self.block(p(side * (14.16 + j * 0.53), 0, -1.28), 0.551, 4.35, 4.11 - 0.18 * j, h, 0x90846D)
        island = p(-23.35, 4, -1.24)
        self.mound(island, 15, 14, 2.39, 0x647C40, 24)
        q = transform(island, h)
        self.tower(q(0, 0, 0.74), 7.44, 6.61, 1.71, 0x9C947D, 16)
        for i in range(8):
            a, b = i * pi / 4, (i + 1) * pi / 4

            def at(t, r, up):
                return q(r * cos(t), r * sin(t), up)

            self.tower(at(a, 4.35, 2.4), 0.235, 0.22, 4.7, 0xAE3321, 10)
            self.beam(at(a, 4.44, 6.55), at(b, 4.44, 6.55), 0.67, 0xA54A25)
            if i:
                self.beam(at(a, 6, 3.54), at(b, 6, 3.54), 0.17, 0xECE4CE)
                for k in range(5):
                    self.tower(at(a + k * pi / 20, 5.84, 2.42), 0.084, 0.099, 1.08, 0xE9DFC9)
            for j in range(6):

                def eave(k, inner, a=a):
                    return at(
                        a + k * pi / 24,
                        2.75 if inner else 6.84,
                        9.2 if inner else 7.05 + 0.86 * ((k - 3) / 3) ** 2,
                    )

                self.face(0x316E66, eave(j, 0), eave(j, 1), eave(j + 1, 1), eave(j + 1, 0))
                self.beam(eave(j, 0), eave(j, 1), 0.128, 0x54918A)
        self.tower(q(0, 0, 9), 2.96, 0.52, 2.35, 0x276656, 8)
        self.tower(q(0, 0, 11.27), 0.37, 0.034, 2.11, 0xC7994B, 8)

    def paddock(self):
        # The low rail is outside the much finer wire enclosure. Follow both
        # bends and the changing grade, including the break at 4,020 m.
        for d in range(3912, 4314, 3):
            for left, top, size in ((9.1, 0.97, 0.19), (11.2, 1.76, 0.082)):
                p = frame(d, left)
                q = frame(d + 3, left)
                timber = left < 10
                self.block(
                    p(0, 0, -0.65), size, size, top + 0.74, direction(d), 0x77553A if timber else 0x43483D
                )
                for z in (0.47, top) if timber else (0.12, 0.43, 0.76, 1.1, 1.44, top):
                    self.beam(
                        p(0, 0, z), q(0, 0, z), 0.141 if timber else 0.034, 0xA58055 if timber else 0x4A5248
                    )
                if not timber:
                    for i in range(1, 6):
                        self.beam(p(i * 0.5, 0, 0.1), p(i * 0.5, 0, 1.77), 0.021, 0x5C6258)
        for d in (4009, 4104, 4184):
            p = frame(d, 36)
            h = direction(d)
            self.block(p(0, 0, -1.1), 5.5, 1.39, 1.39, h, 0x76786D)
            self.block(p(0, 0, 0.29), 5.22, 1.19, 0.026, h, 0x5C9693)
        for d in range(3940, 4270, 9):
            self.tree(d, self.rng.uniform(49, 72), self.rng.uniform(0.81, 1.29), True)
        for _ in range(470):
            p = self.planted(self.rng.uniform(3940, 4270), self.rng.uniform(12.5, 47))
            for i in range(4):
                self.face(
                    0xAF974F,
                    p(0, 0, -0.19),
                    p(0.15, 0, -0.19),
                    p(0.5 * sin(i), 0.22 * cos(i), self.rng.uniform(0.12, 0.47)),
                )

    def windmill(self):
        p = frame(5670, 25)
        h = direction(5670)
        # Alternating shingle courses, a stone base and a recessed doorway.
        self.tower(p(0, 0, -1.3), 6.85, 6.51, 4.04, 0xACA68F, 24)
        for j in range(35):
            r = 6.63 - j * 0.078
            self.tower(
                p(0, 0, 2.72 + j * 0.45),
                r,
                r - 0.215,
                0.46,
                (0x7B6953, 0x917B61, 0x746551, 0x8B7458)[j % 4],
                24,
            )
        for i in range(8):
            a = i * pi / 4
            q = transform(p(0, 0, 0), h + a)
            if i % 2 == 0:
                self.block(q(6.58, 0, 0), 0.31, 1.8, 3, h + a, 0xE8DEC2)
                self.block(q(6.78, 0, 0), 0.11, 1.48, 2.78, h + a, 0x413F36)
            for z in (4.86, 8, 12, 15):
                r = 6.7 - 0.17 * (z - 2.72)
                self.block(q(r - 0.23, 0, z), 0.61, 1.37, 1.71, h + a, 0xEDE2C7)
                self.block(q(r + 0.12, 0, z + 0.18), 0.16, 1.06, 1.33, h + a, 0x33403C)
                self.block(q(r + 0.2, 0, z + 0.18), 0.04, 0.077, 1.33, h + a, 0xF4EAD1)
                self.block(q(r + 0.2, 0, z + 0.86), 0.04, 1.06, 0.08, h + a, 0xF4EAD1)
        self.tower(p(0, 0, 6.69), 8.61, 8.64, 0.51, 0x504237, 32)
        for j in range(32):
            a, b = j * pi / 16, (j + 1) * pi / 16

            def rim(t, r, z):
                return p(r * cos(t), r * sin(t), z)

            self.beam(rim(a, 6.15, 3.82), rim(a, 8.59, 6.83), 0.24, 0x503F2F)
            self.beam(rim(a, 8.4, 7.16), rim(a, 8.4, 8.27), 0.15, 0xEBE0BE)
            for z in (7.71, 8.24):
                self.beam(rim(a, 8.4, z), rim(b, 8.4, z), 0.11, 0xF2E8D3)
        self.tower(p(0, 0, 18.34), 4.41, 4.42, 0.48, 0xEEE8D0, 24)
        self.mound(p(0, 0, 18.75), 4.45, 4.41, 3.86, 0x3F4140, 24)
        self.tower(p(0, 0, 22.39), 0.36, 0.09, 0.87, 0x4E514C)
        self.beam(p(-9.95, 0, 18.83), p(5.26, 0, 18.83), 0.87, 0x68513D)
        for side in (-1, 1):
            self.beam(p(2, side * 3.51, 18.58), p(10.68, 0, 6.75), 0.33, 0xE2D7B4)
            self.beam(p(5, side * 5.5, 16.19), p(10.68, 0, 6.75), 0.27, 0xD9CBA0)
        self.beam(p(5, -5.58, 16.2), p(5, 5.58, 16.2), 0.4, 0xEFDDC2)
        colours = (0xD82645, 0xFFB62D, 0xF4D3CA, 0xB51B57, 0xEEE7EB)
        for j in range(9):
            shade = j % len(colours)
            self.flowers(
                5550 + 11 * j,
                14.15 + (j % 2) * 1.65,
                5.14,
                3.68,
                (colours[shade], colours[shade - 1], colours[shade - 2]),
            )
        for d in (5607, 5628, 5646, 5702):
            self.flowers(d, 27, 8.7, 5.13, (0xD91E55, 0xFFA728, 0xFFEDCD, 0xAF3470))

    def chalet(self):
        # Pale ground-floor arcade, projecting second-storey restaurant glazing
        # and a shallow red tile roof.
        p = frame(6020, -31)
        h = direction(6020)
        for z, w, length, tall, tone in (
            (-2, 30, 15, 6.16, 0xE0CCA7),
            (4.1, 31, 17, 0.42, 0xFFF2CA),
            (4.52, 29, 15, 3.81, 0xEFDCBD),
            (8.29, 31.2, 16.8, 0.34, 0xF5E0B7),
        ):
            self.block(p(0, 0, z), w, length, tall, h, tone)
        self.art.roof(p(0, 0, 8.58), 31, 17, 2.55, h, lin(0xAA513B))
        for s in (-1, 1):
            self.block(p(7.76 * s, 0, 9), 1.7, 1.48, 3.53, h, 0xEBDEBA)
            self.block(p(7.76 * s, 0, 12.5), 2, 1.76, 0.37, h, 0x9F4834)
            for i in range(5):
                self.block(p(14.55 * s, 2.85 * i - 5.7, 4.8), 2, 2.68, 3.1, h, 0x6A999E)
                self.block(p(15.58 * s, 2.85 * i - 5.7, 4.8), 0.16, 0.12, 3.15, h, 0xFAF6D3)
                self.tower(p(15.87 * s, 2.91 * i - 5.82, -1.18), 0.36, 0.26, 5.34, 0xFFF7DB)
        for i in range(-4, 5):
            u = 3.18 * i
            self.block(p(u, 7.45, 0.56), 0.31, 1, 2.76, h + pi / 2, 0x314343)
            self.block(p(u, 7.97, 4.78), 3.06, 1.47, 3.05, h, 0x609096)
            self.block(p(u, 8.75, 4.87), 0.13, 0.11, 2.95, h, 0xFFEDCD)
            self.tower(p(u, 8.42, -1), 0.32, 0.24, 5.19, 0xFFEFCA)
        self.block(p(0, 8.73, 7.16), 29, 0.18, 0.12, h, 0xFFEDCD)

    def seal_rocks(self):
        # Layered, sharp offshore crags. The largest has a low natural arch
        # through it. Stagger strata instead of scaling copies along the beach.
        shore = pos(6250)[1]

        def crag(x, y, rx, ry, height, tilt):
            prev = None
            n = 13
            ribs = [self.rng.uniform(0.78, 1.2) for _ in range(n)]
            for level, r in ((0, 1.36), (0.22, 0.97), (0.75, 0.7), (1, 0.4)):
                ring = []
                for j in range(n):
                    a = tau * j / n
                    ring.append(
                        (
                            x + r * rx * ribs[j] * cos(a) + level * tilt,
                            y + r * ry * ribs[j] * sin(a),
                            -1.6 + level * height * self.rng.uniform(0.94, 1.1),
                        )
                    )
                if prev:
                    for j in range(n):
                        tone = self.rng.choice((0x525B55, 0x394343, 0x6A5948, 0x6C6B56))
                        self.face(tone, prev[j], prev[j - 1], ring[j - 1], ring[j])
                prev = ring
            for i in range(1, n - 1):
                self.face(0x948873, prev[0], prev[i], prev[i + 1])

        for offset, y, rx, ry, z, tilt in (
            (124, 139, 10, 17, 20, -8),
            (119, 161, 11, 13, 10, 4),
            (151, 106, 13, 9, 13, 3),
            (178, 61, 14, 13, 21, -7),
            (179, 29, 12, 13, 18, 5),
            (143, 16, 8, 9, 7, 2),
            (163, -75, 12, 15, 17, -6),
            (158, -97, 12, 10, 9, -3),
        ):
            crag(SAND + offset, shore + y, rx, ry, z, tilt)
        for i in range(14):
            a, b = i * pi / 14, (i + 1) * pi / 14

            def arch(t, r, side):
                return SAND + 177 + side, shore + 45 + (10 + r) * cos(t), 1.1 + (10 + r) * sin(t)

            for side in (-6, 6):
                self.face(0x5B5747, arch(a, 0, side), arch(b, 0, side), arch(b, 7, side), arch(a, 7, side))
            self.face(0x343C3C, arch(a, 0, -6), arch(b, 0, -6), arch(b, 0, 6), arch(a, 0, 6))
            self.face(0x736D56, arch(a, 7, -6), arch(b, 7, -6), arch(b, 7, 6), arch(a, 7, 6))

    def beach(self):
        p = frame(6120, 0)
        h = direction(6120)
        for side in (-1, 1):
            self.block(p(0, side * 88.5, -0.39), 10.06, 159.94, 0.42, h, 0x646767)
            for v in range(12, 164, 8):
                self.block(p(0, side * v, 0.033), 0.15, 3.7, 0.024, h, 0xF8CB74)
            for u in (-6.7, 6.7):
                self.tower(p(u, side * 10.04, -0.45), 0.15, 0.11, 5.86, 0x505B5C, 8)
                self.block(p(u, side * 10.04, 3.72), 0.45, 0.51, 1.53, h, 0xE9A331)
                for j in range(3):
                    self.block(p(u - 0.24, side * 10.04, 4 + j * 0.44), 0.25, 0.33, 0.34, h, 0x31362E)
        # The sea wall follows the beach instead of the fluctuating road heading.
        # Break it at each staircase and carry the lower risers down into the sand.
        for i in range(46):
            y = -544 + i * 12
            x = SAND - 12 + max(0, -400 - y) * 0.112
            a = -0.111 if y < -400 else 0
            q = transform((x, y, 5.88), a)
            if i % 6:
                self.block(q(0, 0, -3.62), 1.26, 12.16, 3.85, a, 0xA89980)
                self.block(q(0, 0, 0.19), 1.57, 12.18, 0.52, a, 0xC4BEAB)
                for v in (-4, 0, 4):
                    self.block(q(-0.81, v, -0.27), 0.19, 0.22, 1.15, a, 0x9E9E91)
                continue
            for n in range(22):
                self.block(q(n * 0.53, 0, -5.45), 0.56, 12, 5.78 - 0.23 * n, a, 0xBCB29A)
                for side in (-5.82, 5.82):
                    self.block(q(n * 0.53, side, -5.45), 0.58, 0.44, 6.55 - 0.23 * n, a, 0xB4BFC1)
            for side in (-5.41, 0, 5.41):
                self.beam(q(0, side, 1.29), q(11.6, side, -3.73), 0.116, 0x535C54)
                for n in range(0, 22, 3):
                    self.tower(q(n * 0.53, side, -0.23 * n), 0.063, 0.063, 1.29, 0x465854, 6)
        for j in range(478):
            d = self.rng.uniform(6135, 6552)
            left = self.rng.uniform(13, 23)
            if j % 2 or d > 6340:
                left = -left
            q = self.planted(d, left)
            x, y, _ = q(0, 0, 0)
            if x > SAND - 16 and d < 6340:
                continue
            if j % 4 == 0:
                # Long low dunes with a windward scarp and thin grass on the ridge.
                self.mound(q(0, 0, -0.36), 4.4, 2.83, 1.14, 0xE2CD9E, 14)
                for blade in range(14):
                    u = self.rng.uniform(-2.2, 2.2)
                    v = self.rng.uniform(-0.77, 0.77)
                    self.face(
                        0x9B9750,
                        q(u, v, 0.32),
                        q(u + 0.13, v, 0.32),
                        q(u - 0.39, v + 0.14, self.rng.uniform(0.78, 1.31)),
                    )
            for i in range(11):
                t = i * 2.39
                self.face(
                    0x9D9652,
                    q(-0.41, 0, -0.25),
                    q(-0.14, 0, -0.26),
                    q(-0.63 + 0.51 * cos(t), 0.61 * sin(t), self.rng.uniform(0.25, 1.16)),
                )


def scenery(k):
    park = Park(k)
    park.avenues()
    park.conservatory()
    park.promenade()
    park.lakes()
    park.paddock()
    park.windmill()
    park.chalet()
    park.beach()
    park.seal_rocks()
    park.plantings()
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road_surface,
    "land": {"mid": 0x84936A},
    "terrain": {"sea": False},
    "wet": 0.08,
    "haze": 0xBECFD2,
    "sky": [0x73ADCB, 0x9FC9D5, 0xE1E8E2, 0xC3D6D5, 0xA7BBC1],
    "light": [0xFFF4DB, 1.84],
    "fill": [0xD7E5EC, 0xADA386],
    "sun_altitude": 0.64,
    "sun_azimuth": 2.48,
    "palette": {"asphalt": 0x696D71, "paint": 0xF0EBDA},
}
