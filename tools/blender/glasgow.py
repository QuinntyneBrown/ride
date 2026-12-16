"""The championship street circuit through Glasgow, in metres with 48 linked grid turns."""

import itertools
import math
from bisect import bisect_right

from worldkit import Painted, lin

LENGTH = 13100
PROFILE = (
    (0, 25),
    (1380, 40),
    (2540, 55),
    (3540, 31),
    (4820, 49),
    (6180, 27),
    (7680, 57),
    (9240, 39),
    (10700, 52),
    (12100, 38),
    (13100, 25),
)
# Grid junctions are rounded into circular corners. The finish straight crosses the lap seam.
GRID = [
    (3, 0),
    (3, 2),
    (5, 2),
    (5, 0),
    (7, 0),
    (7, 3),
    (8, 3),
    (8, 4),
    (6, 4),
    (6, 6),
    (9, 6),
    (9, 5),
    (11, 5),
    (11, 3),
    (13, 3),
    (13, 1),
    (12, 1),
    (12, -1),
    (10, -1),
    (10, -3),
    (12, -3),
    (12, -6),
    (10, -6),
    (10, -7),
    (8, -7),
    (8, -5),
    (7, -5),
    (7, -3),
    (5, -3),
    (5, -4),
    (3, -4),
    (3, -6),
    (4, -6),
    (4, -8),
    (2, -8),
    (2, -7),
    (0, -7),
    (0, -5),
    (-2, -5),
    (-2, -6),
    (-5, -6),
    (-5, -4),
    (-6, -4),
    (-6, -2),
    (-4, -2),
    (-4, -1),
    (-3, -1),
    (-3, 0),
]
RADIUS = 16
perimeter = sum(math.dist(p, GRID[i - 1]) for i, p in enumerate(GRID))
unit = (LENGTH + len(GRID) * RADIUS * (2 - math.pi / 2)) / perimeter
streets = [(x * unit, y * unit) for x, y in GRID]
pieces = []
ends = []


def make_grid():
    for i, (x, y) in enumerate(streets):
        prev = streets[i - 1]
        nx, ny = streets[(i + 1) % len(streets)]
        h = math.atan2(y - prev[1], x - prev[0])
        out = math.atan2(ny - y, nx - x)
        sign = 1 if math.sin(out - h) > 0 else -1
        entry = (x - RADIUS * math.cos(h), y - RADIUS * math.sin(h))
        centre = (
            entry[0] - sign * RADIUS * math.sin(h),
            entry[1] + sign * RADIUS * math.cos(h),
        )
        pieces.append((True, *centre, h, sign))
        ends.append((ends[-1] if ends else 0) + math.pi * RADIUS / 2)
        pieces.append(
            (False, x + RADIUS * math.cos(out), y + RADIUS * math.sin(out), out, 0)
        )
        ends.append(ends[-1] + math.dist((x, y), (nx, ny)) - 2 * RADIUS)


make_grid()


def position(d):
    # The last 115 m of the home straight lead from the start to the east end of the square.
    at = (d - 115) % LENGTH
    i = min(len(pieces) - 1, bisect_right(ends, at))
    u = at - (ends[i - 1] if i else 0)
    turn, x, y, h, sign = pieces[i]
    if not turn:
        return x + u * math.cos(h), y + u * math.sin(h), h, 0
    h += sign * u / RADIUS
    return (
        x + sign * RADIUS * math.sin(h),
        y - sign * RADIUS * math.cos(h),
        h,
        sign / RADIUS,
    )


def elevation(d):
    d %= LENGTH
    for (a, h), (b, k) in itertools.pairwise(PROFILE):
        if d <= b:
            return h + (k - h) * (d - a) / (b - a)
    return PROFILE[0][1]


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    samples = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, h, k = position(d)
        samples.append(
            {
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": h,
                "k": k,
                "d": d,
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH
    return samples, stages, LENGTH, mean, 0


def land(road, col, theme, bc):
    def ground(x, y):
        return road.s[road.tree.find((x, y, 0))[1]]["z"] - 3.8

    district = bc.Builder("Glasgow city ground", "terrain")
    district.colours = []
    xs = [s["x"] for s in road.s]
    ys = [s["y"] for s in road.s]
    for x in range(math.floor(min(xs)) - 250, math.ceil(max(xs)) + 250, 32):
        for y in range(math.floor(min(ys)) - 250, math.ceil(max(ys)) + 250, 32):
            corners = [
                (a, b, ground(a, b))
                for a, b in ((x, y), (x + 32, y), (x + 32, y + 32), (x, y + 32))
            ]
            district.quad(*corners)
            district.colours.extend([lin(0x716F67)] * 4)
    return district.build(col), ground


def road_surface(road, st, length, col, bc):
    tar = bc.Builder("Road", "asphalt")
    paint = bc.Builder("RoadPaint", "paint")
    pavement = bc.Builder("Kerbstones and sandstone pavement", "terrain")
    pavement.colours = []
    # The lead-in and run-out double back over the finish straight. Nearest
    # sample lookup there can interpolate 13 km of wet asphalt in one panel.
    # Use this panel's actual stations, including both sides of the lap seam.
    for batch in (tar, paint, pavement):
        batch.uvs = []

    def band(batch, i, left, right, z, colour=None):
        pts = (
            road.at(i, left, z),
            road.at(i, right, z),
            road.at(i + 1, right, z),
            road.at(i + 1, left, z),
        )
        batch.quad(*pts)
        a, b = road.s[i]["d"], road.s[i + 1]["d"]
        batch.uvs.extend(((left, a), (right, a), (right, b), (left, b)))
        if colour:
            batch.colours.extend([lin(colour)] * 4)

    for i in range(road.index(0), road.index(length)):
        d = road.s[i]["d"]
        band(tar, i, 5.2, -5.2, 0)
        if i % 3 == 0:
            band(paint, i, 0.075, -0.075, 0.021)
        for side in (-1, 1):
            a, b = sorted((side * 5.2, side * 13.5), reverse=True)
            band(pavement, i, a, b, 0.14, 0x827E79)
            a, b = sorted((side * 5.2, side * 5.55), reverse=True)
            band(pavement, i, a, b, 0.154, 0xC2BCAB if i % 3 else 0xACA89C)
            a, b = sorted((side * 4.87, side * 4.91), reverse=True)
            band(paint, i, a, b, 0.016)
            a, b = sorted((side * 5.68, side * 5.93), reverse=True)
            band(pavement, i, a, b, 0.145, 0x655F59)
            a, b = sorted((side * 5.015, side * 5.086), reverse=True)
            band(pavement, i, a, b, 0.019, 0xD5B648)
        # Stop bars and broken Give Way paint before the apex of a junction.
        if abs(position(d + 9)[3]) > 0.01 and abs(position(d + 5)[3]) < 0.01:
            for n in range(4):
                a, c = (
                    road.at(i, 1 + n * 0.92, 0.029),
                    road.at(i, 1.58 + n * 0.92, 0.029),
                )
                x, y, h, _ = position(d)
                vx, vy = 0.24 * math.cos(h), 0.24 * math.sin(h)
                paint.quad(
                    c, a, (a[0] + vx, a[1] + vy, a[2]), (c[0] + vx, c[1] + vy, c[2])
                )
                lo, hi = 1 + n * 0.92, 1.58 + n * 0.92
                paint.uvs.extend(((hi, d), (lo, d), (lo, d + 0.24), (hi, d + 0.24)))
    x, y, h, _ = position(0)
    for row in range(2):
        for tile in range(20):
            if (tile + row) % 2:
                continue
            pts = [
                (x + u, y + v, elevation(u) + 0.031)
                for u, v in (
                    (row * 0.49, -5 + tile * 0.5),
                    ((row + 1) * 0.49, -5 + tile * 0.5),
                    ((row + 1) * 0.49, -4.5 + tile * 0.5),
                    (row * 0.49, -4.5 + tile * 0.5),
                )
            ]
            paint.quad(*pts)
            paint.uvs.extend((py - y, px - x) for px, py, _ in pts)
    for b in (tar, paint, pavement):
        b.build(col)


class Front:
    """A building with a local frame. Positive depth is behind its street face."""

    def __init__(self, art, texture, origin, yaw, side):
        self.art = art
        self.texture = texture
        self.x, self.y, self.z = origin
        self.yaw, self.side = yaw, side
        self.c, self.s = math.cos(yaw), math.sin(yaw)

    def p(self, u, d, z):
        return (
            self.x + u * self.c - d * self.s * self.side,
            self.y + u * self.s + d * self.c * self.side,
            self.z + z,
        )

    def box(self, u, d, z, width, depth, height, tint):
        self.art.box(self.p(u, d, z), (width, depth, height), self.yaw, lin(tint))

    def tube(self, u, d, z, r1, r2, height, tint, sides=10):
        colour = lin(tint)
        self.art.tube(self.p(u, d, z), r1, r2, height, colour, colour, sides, colour)

    def quad(self, points, colour):
        order = points if self.side > 0 else reversed(points)
        self.art.face([self.p(*point) for point in order], (lin(colour),) * len(points))

    def window(self, a, b, d, low, high, tint):
        self.quad([(a, d, low), (b, d, low), (b, d, high), (a, d, high)], tint)

    def elevation(self, a, b, da, db, z0, z1, atlas, u0=0, u1=1, v0=0, v1=1):
        """Wrap the original window sheet over the planes of a projecting bay."""
        if self.side < 0:
            u0, u1 = 1 - u0, 1 - u1
        lo, hi = ((atlas + 0.001 + 0.998 * u) / 4 for u in (u0, u1))
        corners = [
            self.p(a, da, z0),
            self.p(b, db, z0),
            self.p(b, db, z1),
            self.p(a, da, z1),
        ]
        self.texture.face(corners, (lin(0xFFFFFF),) * 4)
        self.texture.b.uvs.extend(
            ((lo, 1 - v0), (hi, 1 - v0), (hi, 1 - v1), (lo, 1 - v1))
        )

    def arch(self, u, d, z, r, thickness, tint, glass):
        # The fanlight and each voussoir share an edge.
        centre = (u, d, z)

        def curve(i, radius):
            return (
                u + radius * math.cos(i * math.pi / 12),
                d,
                z + radius * math.sin(i * math.pi / 12),
            )

        for i in range(12):
            a, b = curve(i, r), curve(i + 1, r)
            self.quad([centre, a, b], glass)
            self.quad(
                [a, curve(i, r + thickness), curve(i + 1, r + thickness), b], tint
            )
        self.box(
            u,
            d - 0.05,
            z + r - 0.04,
            thickness * 1.45,
            0.19,
            thickness + 0.12,
            0xE5CEAA,
        )

    def lantern(self, u, d, z, r, tint=0xEBD49B):
        for offset, low, high, h in (
            (0, 0.41, 0.94, 0.48),
            (0.48, 0.94, 0.96, 0.79),
            (1.27, 0.96, 0.25, 0.48),
        ):
            self.tube(u, d, z + offset * r, low * r, high * r, h * r, tint, 8)


def terrace(front, width, height, sheet, colour, detail, variant):
    w = width * 0.5
    f = front
    f.box(0, 5, -5, width, 10, height + 5, colour)
    f.box(0, 5, height - 0.13, width + 0.18, 10.5, 0.36, 0x87776A)
    f.art.roof(f.p(0, 5, height + 0.23), width, 10, 2.45, f.yaw, lin(0x4E5259))
    shop = height * 0.266
    if detail:
        # Project window bays at the same intervals as their frames in
        # glasgow-tenements.webp. The paired red bays have two splayed cheeks.
        cuts = (
            [
                (0, 0),
                (0.063, 0),
                (0.139, 1.05),
                (0.292, 1.05),
                (0.365, 0),
                (0.642, 0),
                (0.711, 1.05),
                (0.882, 1.05),
                (0.949, 0),
                (1, 0),
            ]
            if sheet == 0
            else [(0, 0), (0.302, 0), (0.384, 1.23), (0.608, 1.23), (0.705, 0), (1, 0)]
            if sheet == 3
            else [(0, 0), (1, 0)]
        )
        f.elevation(-w, w, -0.105, -0.105, -0.32, shop, sheet, v1=0.266)
        for (a, da), (b, db) in itertools.pairwise(cuts):
            lo, hi = (a - 0.5) * width, (b - 0.5) * width
            f.elevation(
                lo, hi, -da - 0.105, -db - 0.105, shop, height, sheet, a, b, 0.266
            )
            if da == db and da > 0:
                for level in (0.27, 0.499, 0.72, 1.0):
                    f.box(
                        (lo + hi) / 2,
                        -da * 0.51,
                        level * height - 0.123,
                        hi - lo + 0.45,
                        da + 0.49,
                        0.151,
                        0x86766C,
                    )
        f.box(0, -0.25, shop - 0.06, width, 0.58, 0.20, 0x544E48)
        f.box(0, -0.21, height - 0.09, width + 0.08, 0.65, 0.19, 0xBDA995)
        # A narrow painted shop fascia and a projecting canvas awning.
        tint = (0x1D584B, 0x933F35, 0x204F6F, 0x4C4543)[sheet]
        f.box(0, -0.125, -0.45, width, 0.29, 0.85, tint)
        if variant % 3:
            for sign in (-1, 1):
                middle = sign * 0.288 * width
                a, b = middle - 0.181 * width, middle + 0.181 * width
                z = shop - 0.59
                f.quad(
                    [
                        (a, -1.83, z - 0.49),
                        (b, -1.83, z - 0.49),
                        (b, -0.12, z),
                        (a, -0.12, z),
                    ],
                    tint,
                )
                f.box(middle, -1.83, z - 0.78, b - a, 0.08, 0.30, tint)
                f.window(a, b, -1.88, z - 0.74, z - 0.693, 0xE3CD9C)
        # Cast iron shop sign, mounting bracket and a hanging lamp.
        if variant % 4 != 2:
            u = w - 0.46
            f.box(u, -0.91, shop + 0.13, 0.073, 1.82, 0.078, 0x313634)
            f.box(u, -1.41, shop - 0.71, 0.138, 0.86, 0.89, tint)
            f.box(u, -1.41, shop - 0.52, 0.154, 0.55, 0.52, 0xDBC597)
            f.box(u, -1.41, shop - 0.45, 0.185, 0.42, 0.39, tint)
        for u in (-w + 0.33, w - 0.33):
            f.box(u, -0.22, 0.15, 0.13, 0.14, height - 0.1, 0x343A3B)
    else:
        f.elevation(-w, w, -0.105, -0.105, -0.25, height, sheet)
    # Exposed gables carry a narrower return of the window sheet.
    for u in (-w - 0.04, w + 0.04):
        points = [
            f.p(u, d, z) for d, z in ((0, -0.2), (10, -0.2), (10, height), (0, height))
        ]
        f.texture.face(points, (lin(0xD6CDC6),) * 4)
        f.texture.b.uvs.extend(
            [
                (sheet / 4 + 0.001, 1),
                (sheet / 4 + 0.249, 1),
                (sheet / 4 + 0.249, 0),
                (sheet / 4 + 0.001, 0),
            ]
        )
    u = w - 1.54
    f.box(u, 5, height + 1.53, 1.05, 2.15, 2.12, 0x936D56)
    if detail:
        f.box(u, 5, height + 3.63, 1.21, 2.41, 0.21, 0x67564D)
        for t in (-0.76, 0, 0.76):
            f.tube(u, 5 + t, height + 3.84, 0.229, 0.179, 0.74, 0xAB7659, 7)


def avenue(r, art, face, rng):
    def at(d, side, distance=12.8):
        return Front(
            art, face, r.pos(d % LENGTH, side * distance), position(d)[2], side
        )

    # Whole blocks meet at a shared party wall. Leave the gallery, the
    # market and the square their own streets, on the same course samples.
    for i in range(0, len(pieces), 2):
        lo, hi = 115 + ends[i], 115 + ends[i + 1]
        rich = i // 2 in (4, 12, 21, 33, 47)
        for side in (-1, 1):
            start = lo + (9 if pieces[i][4] == side else 0)
            following = (i + 2) % len(pieces)
            end = hi - (9 if pieces[following][4] == side else 0)
            if i == 0:
                start = 207
            if i == 94:
                end = LENGTH - 164 if side > 0 else LENGTH + 93
            runs = [(start, end)]
            if i == 42 and side < 0:
                runs = [(start, 6153), (6309, end)]
            elif i == 24 and side > 0:
                runs = [(start, 3551), (3605, end)]
            for a, b in runs:
                n = max(1, round((b - a) / (12.6 if rich else 19.4)))
                width = (b - a) / n
                for j in range(n):
                    d = a + (j + 0.5) * width
                    sheet = rng.randrange(4)
                    colour = (0xA46750, 0xCBAE83, 0xAA7357, 0x989284)[sheet]
                    height = rng.choice(
                        (15.1, 16.2, 17.4, 19.2) if rich else (15.4, 17.4, 18.9, 20.5)
                    )
                    bank = at(d, side)
                    if not r.clear_of_road(bank.x, bank.y, 11, r.index(d % LENGTH), 54):
                        continue
                    terrace(bank, width, height, sheet, colour, rich, j)

        # Close the view at each junction with the opposite street, leaving
        # both the incoming and outgoing lanes clear at the inside of the turn.
        if i in (0, 2, 94):
            continue
        _, _, _, h, turn = pieces[i]
        x, y = streets[i // 2]
        yaw = h + turn * math.pi / 2
        outside = -turn
        for j in range(4):
            along = 7.5 - j * 17
            px = x + 15 * math.cos(h) + along * math.cos(yaw)
            py = y + 15 * math.sin(h) + along * math.sin(yaw)
            if not r.clear_of_road(px, py, 11, r.index(lo), 60):
                continue
            f = Front(art, face, (px, py, elevation(lo)), yaw, outside)
            terrace(
                f,
                17,
                15.4 + (j % 2) * 2.5,
                (i // 2 + j) % 4,
                0xA97958,
                rich or i == 68,
                j,
            )


def street_lamp(f, u, d, z=0.14):
    stem = 0x2C4247
    f.tube(u, d, z, 0.235, 0.159, 0.73, stem)
    f.tube(u, d, z + 0.73, 0.112, 0.072, 3.83, stem)
    f.tube(u, d, z + 4.47, 0.25, 0.165, 0.17, 0x997643)
    f.box(u, d, z + 4.04, 1.8, 0.10, 0.104, stem)
    for offset in (-0.85, 0, 0.85):
        y = z + (4.64 if offset == 0 else 4.09)
        f.tube(u + offset, d, y, 0.092, 0.222, 0.22, stem)
        f.lantern(u + offset, d, y + 0.22, 0.321, 0xF5E4B7)


def station(f):
    # A glazed concourse. The folded gold roof projects over the pavement.
    f.box(0, 9, -6, 62, 18, 23, 0x344B59)
    for q in range(22):
        u = -31 + q * 62 / 22
        for j, tone in enumerate((0x486573, 0x84A1AC, 0x6991A0)):
            f.window(u, u + 2.76, -0.061, 1.13 + 4.89 * j, 5.92 + 4.89 * j, tone)
        f.box(u, -0.21, 0.1, 0.13, 0.48, 15.88, 0x233F4B)
    for q in range(5):
        f.box(0, -0.27, q * 3.67 + 0.9, 62, 0.45, 0.12, 0xA6B4B3)
    for q in range(11):
        a = -31 + q * 62 / 11
        b = -31 + (q + 1) * 62 / 11
        ha = 16 + q * 0.43
        hb = ha + 0.43
        va = -5.6 - q * 0.39
        vb = va - 0.39
        gold = 0xE3AC44 if q % 2 else 0xCE9234
        f.quad([(a, va, ha), (b, vb, hb), (b, vb, hb + 1.62), (a, va, ha + 1.62)], gold)
        f.quad([(a, va, ha), (a, 6, ha - 1.8), (b, 6, hb - 1.8), (b, vb, hb)], 0xB28347)
        f.quad(
            [
                (a, va, ha + 1.62),
                (b, vb, hb + 1.62),
                (b, 6, hb - 0.22),
                (a, 6, ha - 0.22),
            ],
            0xBD8E4D,
        )
        f.box(a, -0.62, 0.04, 0.22, 1.3, ha - 0.68, 0xB88A46)
    f.box(0, -1.32, 4.27, 62, 2.7, 0.31, 0xD8A653)


def square(art, face, r):
    def row(d, l, side=1):
        return Front(art, face, r.pos(d % LENGTH, l), 0, side)

    # Queen Street station and the pale hotel stand beyond the line of trees.
    station(row(-24, 48))
    for d in (-139, -119, -99, -79):
        terrace(row(d, 49), 20, 20.3, 1, 0xC5A882, False, 0)
    for i, d in enumerate((18, 34, 50, 66, 82, 98)):
        hotel = row(d, 47)
        terrace(hotel, 16, 20.8, 3, 0xCABCA5, False, 0)
        hotel.box(0, -0.34, 5.63, 16, 0.94, 0.32, 0xE1D8C8)
        hotel.box(0, -0.31, 20.3, 16, 1.01, 0.95, 0xD3C9BA)
        for u in (-7.55, 7.55):
            hotel.box(u, -0.52, 0.2, 0.75, 1.13, 20.27, 0xC5BCAA)
        if i % 3 == 0:
            hotel.tube(0, 3.6, 20, 3, 3, 4.8, 0xC6BBAA, 12)
            hotel.tube(0, 3.6, 24.8, 3.6, 0.48, 5.92, 0x3C4B50, 12)
            hotel.tube(0, 3.6, 30.68, 0.24, 0.11, 1.33, 0xAF844C)
    # The ramp, deep base and flared capital of the central column.
    col = row(-4, 25)
    for z, w, h, tone in (
        (0.1, 8, 0.65, 0xA49F99),
        (0.75, 6.9, 0.68, 0xB7B4A9),
        (1.43, 5.8, 0.42, 0x8C897F),
        (1.85, 4.7, 4.33, 0xACAAA0),
        (6.18, 5.28, 0.56, 0xC6BDB0),
    ):
        col.box(0, 0, z, w, w, h, tone)
    col.tube(0, 0, 6.74, 2.13, 1.45, 1.2, 0xB7ADA1, 24)
    col.tube(0, 0, 7.94, 1.44, 1.01, 14.8, 0xBBB5AB, 24)
    col.tube(0, 0, 22.74, 1.15, 1.71, 0.85, 0xADA593, 20)
    col.box(0, 0, 23.59, 3.5, 3.5, 0.51, 0xD2CABA)
    col.tube(0, 0, 24.1, 0.91, 0.60, 2.9, 0x454B45)
    col.tube(0, 0, 27.0, 0.41, 0.38, 0.77, 0x44524D)
    for d in (-76, -37, 6, 53):
        for lane in (10.2, 39.2):
            street_lamp(row(d, lane), 0, 0, 0.27)
    # The memorial backs onto the municipal building. Keep the road to its east clear.
    granite = row(98, 22.5)
    for z, w, depth, h, tint in (
        (-0.1, 24, 9, 0.85, 0x888581),
        (0.75, 22, 8, 0.36, 0xB8B1AC),
        (1.11, 20, 5, 1.37, 0x868686),
        (2.48, 21, 5.44, 0.45, 0xB4AEAA),
    ):
        granite.box(0, 0, z, w, depth, h, tint)
    for u in (-8.24, 8.24):
        granite.box(u, 0, 2.93, 2.73, 3.37, 6.41, 0xADA7A1)
        granite.box(u, 0, 9.34, 2.94, 3.72, 0.52, 0xC3BFB9)
        granite.box(u, 0, 9.86, 2.39, 2.95, 0.48, 0x969492)
        granite.box(u, -1.75, 4.1, 0.27, 0.128, 3.66, 0x887447)
        granite.box(u, -1.76, 6.68, 1.59, 0.128, 0.24, 0x887447)
    granite.box(0, 0, 2.93, 6, 4.65, 0.56, 0x5F605D)
    granite.box(0, 0, 3.49, 5.68, 4.1, 1.86, 0x9F9B95)
    granite.box(0, 0, 5.35, 6.04, 4.66, 0.34, 0xB2B0A3)
    # Close the east and south edges of the square behind the central facade.
    near = row(122, -43)
    for j in range(4):
        terrace(
            Front(art, face, near.p(-20 + j * 18, 0, 0), 0, -1),
            18,
            19.8,
            1 + j % 3,
            0xB4A78E,
            False,
            j,
        )
    civic = Front(art, face, (streets[0][0] + 52, 14, elevation(110)), math.pi / 2, -1)
    civic.box(0, -16, -5, 99, 35, 5.12, 0xA5A093)
    for u in (-44, -28, -12, 12, 28, 44):
        street_lamp(civic, u, -7, 0.15)
    for offset in (-1, 1):
        for j in range(5):
            wing = Front(
                art, face, civic.p(offset * (57 + 16 * j), 4, 0), math.pi / 2, -1
            )
            terrace(wing, 16, 18.5 - 1.9 * (j % 2), j % 4, 0xAE9D88, False, j)
    for height, width in ((0.16, 24), (0.42, 22), (0.68, 20)):
        civic.box(0, -1.66, height, width, 6.3 - height * 6, 0.26, 0xB7B2AD)


def market(art, face, r):
    # Merchant Square, with fanlights in a deep rhythm of arched shopfronts.
    f = Front(art, face, r.pos(3578, 13.7), position(3578)[2], 1)
    stone, cream = 0xAD8364, 0xDBB590
    f.box(0, 7, -5, 54, 14, 23, stone)
    f.art.roof(f.p(0, 7, 18.19), 54, 15, 3.1, f.yaw, lin(0x454E58))
    for j in range(9):
        u = (j - 4) * 6
        f.elevation(
            u - 2.48, u + 2.48, -0.12, -0.12, 0, 4.85, 1 if j % 2 else 0, 0, 1, 0, 0.23
        )
        f.arch(u, -0.12, 4.84, 2.48, 0.35, cream, 0x4A626B)
        for v in (-1.25, 0, 1.25):
            f.box(u + v, -0.18, 0.18, 0.11, 0.16, 4.6, 0x293C3B)
        f.box(u, -0.34, 4.63, 5.12, 0.57, 0.29, 0x60403A)
        for q in (-1, 1):
            f.box(u + 2.75 * q, -0.37, -0.24, 0.42, 0.78, 4.98, cream)
            f.box(u + 2.75 * q, -0.37, 4.73, 0.62, 0.96, 0.26, 0xDBC5A7)
        f.elevation(u - 3, u + 3, -0.17, -0.17, 8.5, 15.4, 1, 0.07, 0.59, 0.29, 0.94)
        f.arch(u, -0.19, 16.74, 0.72, 0.23, cream, 0x394A53)
        f.window(u - 0.72, u + 0.72, -0.19, 16.02, 16.74, 0x394A53)
        f.box(u, -0.23, 16.74, 1.48, 0.19, 0.118, 0xB5926E)
        f.box(u, -0.23, 16, 0.128, 0.19, 1.49, 0xB5926E)
    for level in (8.1, 8.5, 15.4, 17.9):
        f.box(0, -0.49, level, 54, 0.99, 0.28, cream)
    for u in (-24, 24):
        f.box(u, 0.52, -0.25, 4.32, 5.9, 1.41, 0x805B42)
        f.tube(u, 1.3, 0.56, 2.9, 2.9, 15.7, stone, 16)
        f.tube(u, 1.3, 16.26, 2.94, 3.21, 0.65, cream, 16)
        f.tube(u, 1.3, 16.91, 3.2, 3.12, 2.84, 0x78594B, 16)
        f.tube(u, 1.3, 19.75, 3.33, 0.28, 5.84, 0x394A55, 16)
        f.tube(u, 1.3, 25.59, 0.12, 0.096, 1.91, 0xBC9854)
    # A turret clock and a slender steeple down the street.
    tower = Front(art, face, f.p(224, -16, -3.2), f.yaw, -1)
    tower.box(0, 0, -5, 10, 10, 37, stone)
    for z, span in ((24.8, 11), (31.8, 10.9), (33.2, 9.8)):
        tower.box(0, 0, z, span, span, 0.62, cream)
    for z, bottom, top, height, tone in (
        (32, 5, 4, 3.1, cream),
        (35.1, 4, 4, 4.2, stone),
        (39.3, 4.3, 3.38, 1.14, cream),
        (40.44, 3.48, 0.21, 15.1, 0x414B52),
        (55.54, 0.24, 0.14, 2.2, 0x956A3F),
    ):
        tower.tube(0, 0, z, bottom, top, height, tone, 8)
    for offset in (-1.75, 1.75):
        tower.window(offset - 0.42, offset + 0.42, -4, 35.42, 38.8, 0x473832)
    clock(tower, -5.16, 0, 28.58, 2.32)
    clock(
        Front(art, face, tower.p(0, 0, 0), tower.yaw + math.pi / 2, -1),
        -5.16,
        0,
        28.58,
        2.32,
    )


def clock(f, d, u, z, radius):
    for layer, tint, scale in (
        (0, 0x503F38, 1),
        (0.045, 0xD7AD64, 0.94),
        (0.092, 0xF0EAD6, 0.89),
    ):
        for j in range(24):

            def rim(i, scale=scale, layer=layer):
                angle = i * math.pi / 12
                return (
                    u + math.cos(angle) * radius * scale,
                    d - layer,
                    z + math.sin(angle) * radius * scale,
                )

            f.quad([(u, d - layer, z), rim(j), rim(j + 1)], tint)
    for j in range(12):
        x = math.cos(j * math.pi / 6) * radius * 0.756
        y = math.sin(j * math.pi / 6) * radius * 0.756
        f.window(
            u + x - radius * 0.033,
            u + x + radius * 0.033,
            d - 0.12,
            z + y - radius * 0.052,
            z + y + radius * 0.052,
            0x40352E,
        )
    f.box(u, d - 0.169, z, radius * 0.065, 0.09, radius * 0.638, 0x382E25)
    f.box(
        u - radius * 0.22, d - 0.166, z, radius * 0.44, 0.09, radius * 0.082, 0x382E25
    )


def gallery(art, face, r):
    # Turn the entrance toward the incoming road with the plinth clear of the lamp standards.
    f = Front(art, face, r.pos(6249, -24.5), position(6249)[2] + 0.66, -1)
    ash, cap = 0xB5ACA0, 0xDFD6C5
    f.box(0, 6, -5, 36, 26, 5.14, 0x8C8783)
    for d in range(6159, 6308, 8):
        fore = Front(art, face, r.pos(d, -16), position(d)[2], -1)
        fore.box(0, 4, -4.12, 8.02, 18, 4.22, 0x807E7B)
    for i in range(6):
        f.box(
            0,
            6 + i * 0.45,
            0.14 + i * 0.192,
            33.7 - 0.28 * i,
            20,
            0.192,
            ash if i % 2 else 0xC7BFB6,
        )
    f.box(0, 15, -4, 34, 20, 18.31, ash)
    f.art.roof(f.p(0, 16, 14.38), 35, 19, 3, f.yaw, lin(0x545B65))
    # Ionic side elevation, behind the front line of columns.
    for sign in (-1, 1):
        flank = Front(art, face, f.p(17.04 * sign, 15, 0), f.yaw + math.pi / 2, sign)
        for j in range(5):
            u = -8 + j * 4
            for z in (1.9, 7.6):
                flank.elevation(
                    u - 1.25,
                    u + 1.25,
                    -0.055,
                    -0.055,
                    z,
                    z + 4.49,
                    1,
                    0.375,
                    0.625,
                    0.51,
                    0.69,
                )
                flank.box(u, -0.24, z, 2.96, 0.52, 0.22, cap)
                flank.box(u, -0.25, z + 4.46, 2.96, 0.52, 0.21, cap)
            flank.box(u + 1.9, -0.195, 0.18, 0.49, 0.41, 13.91, 0xBCB6AE)
        for z in (0.17, 6.84, 12.56, 13.48):
            flank.box(0, -0.26, z, 20, 0.69, 0.36, cap)
    for i in range(7):
        u = 4.09 * (i - 3)
        f.window(u - 1.41, u + 1.41, 4.85, 1.25, 8.1, 0x524F4A)
        f.window(u - 1.12, u + 1.12, 4.78, 1.28, 7.68, 0x314652)
        f.box(u, 4.72, 1.32, 0.12, 0.15, 6.48, 0x1D292F)
        f.box(u, 4.72, 6.54, 2.24, 0.15, 0.14, 0x907C54)
        f.arch(u, 4.70, 8.05, 1.32, 0.25, cap, 0x425560)
    f.box(0, 4.02, 1.35, 7.84, 1.2, 6.43, 0x584A42)
    for s in (-1, 1):
        f.window(1.64 * s - 1.26, 1.64 * s + 1.26, 3.36, 1.35, 7.21, 0x2B393E)
        f.box(1.64 * s, 3.26, 1.42, 0.12, 0.065, 5.86, 0xA17D53)
        f.box(1.64 * s, 3.26, 5.23, 2.41, 0.065, 0.13, 0xA17D53)
    for i in range(8):
        u = (i - 3.5) * 4.09
        f.box(u, 0, 1.28, 2.18, 2.18, 0.33, ash)
        for z, low, high, h, tint in (
            (1.61, 1.01, 0.93, 0.44, cap),
            (2.05, 0.846, 0.677, 8.46, 0xC8BFAF),
            (10.51, 0.81, 0.88, 0.35, ash),
            (10.86, 0.99, 1.01, 0.22, cap),
        ):
            f.tube(u, 0, z, low, high, h, tint, 14)
        f.box(u, 0, 11.08, 2.1, 2.1, 0.52, cap)
    for z, w, h, d, tint in (
        (11.6, 32.4, 0.33, 7, cap),
        (11.93, 31.9, 1.34, 6.8, ash),
        (13.27, 33.1, 0.37, 7.4, cap),
    ):
        f.box(0, 1.86, z, w, d, h, tint)
    f.quad([(-16.8, -1.72, 13.64), (16.8, -1.72, 13.64), (0, -1.72, 18.42)], 0x948D83)
    f.quad([(-15.1, -1.8, 13.89), (15.1, -1.8, 13.89), (0, -1.8, 18.02)], 0xC4BDAF)
    for s in (-1, 1):
        f.quad(
            [
                (0, -1.97, 18.04),
                (16.93 * s, -1.97, 13.49),
                (16.93 * s, -1.97, 13.93),
                (0, -1.97, 18.62),
            ][::s],
            cap,
        )
        f.quad(
            [
                (0, -1.97, 18.62),
                (16.93 * s, -1.97, 13.93),
                (16.93 * s, 8, 13.93),
                (0, 8, 18.62),
            ][::-s],
            0x615F59,
        )
        street_lamp(f, s * 15.6, -4.97)
    # Alternating facets catch pale light inside the pediment.
    for i in range(7):
        for j in range(-11 + i, 11 - i):
            c = (0x869CA2, 0xABB9C2, 0xA9B1AA, 0x788C96, 0xBFCED1)[(i + j * 7) % 5]
            a, b = 1.13 * j, 1.13 * (j + 1)
            z = 14.08 + 0.36 * i
            f.quad([(a, -1.827, z), (b, -1.83, z), (a + 0.565, -1.836, z + 0.35)], c)
    for n in range(25):
        f.box((n - 12) * 1.296, -1.62, 12.77, 0.56, 0.49, 0.45, cap)
    # A drum and an open lantern are visible over the pediment.
    for z, b, t, h, tint in (
        (14, 5, 5, 5.4, ash),
        (19.4, 5.5, 5.5, 0.69, cap),
        (20.09, 3.43, 3.43, 4.86, 0x565554),
        (24.95, 4.97, 4.97, 0.6, cap),
        (25.55, 4.91, 3.74, 1.68, 0x3B5659),
        (27.23, 3.74, 0.62, 1.62, 0x54777A),
        (28.85, 0.43, 0.27, 2.25, 0x996D42),
    ):
        f.tube(0, 10, z, b, t, h, tint, 16)
    for i in range(12):
        theta = math.tau * i / 12
        f.tube(
            4.04 * math.sin(theta),
            10 + 4.04 * math.cos(theta),
            20.09,
            0.27,
            0.243,
            4.86,
            cap,
            8,
        )
    for u in (-60, -44, -28, 28, 44):
        terrace(
            Front(art, face, f.p(u, 21, 0), f.yaw, -1), 16, 17.2, 1, 0xAA8669, False, 0
        )
    mount(art, r, 6219, -11.1)


def street_furniture(art, face, r):
    steel = 0x223D48
    for station in (
        1329,
        1367,
        1391,
        1428,
        1462,
        1511,
        3501,
        3533,
        3558,
        3586,
        3628,
        3662,
        3716,
        6148,
        6197,
        6287,
        6333,
        9169,
        9210,
        9253,
        9278,
        9326,
        12862,
        12923,
        12966,
        13031,
        13076,
    ):
        for side in (-1, 1):
            d = station + 4.0 * side
            if (side < 0 and 6153 < d < 6307) or (side > 0 and d > 12970):
                continue
            f = Front(art, face, r.pos(d, 8.43 * side), position(d)[2], side)
            if side == -1 or station % 2:
                street_lamp(f, 0, 0)
                continue
            # Merchant City gateways and the street blades at intersections
            # face the approaching riders, each one behind the safety fence.
            blade = Front(art, face, f.p(0, 0, 0), f.yaw + math.pi / 2, -1)
            blade.box(0, 0, 0.14, 0.53, 0.41, 5.84, steel)
            blade.box(0, 0, 5.98, 0.58, 0.48, 0.24, 0xC7995C)
            blade.box(0, 0, 6.22, 0.48, 0.36, 0.64, steel)
            if 3500 < station < 3670:
                blade.box(0, -0.27, 2.16, 1.53, 0.19, 3.62, 0x185769)
                for j in range(5):
                    blade.box(
                        0,
                        -0.39,
                        2.43 + j * 0.165,
                        0.64 + 0.11 * j,
                        0.08,
                        0.081,
                        0xE8D3A2,
                    )
                blade.arch(0, -0.39, 4.19, 0.46, 0.12, 0xCEAE74, steel)
                for x in (-0.52, 0.52):
                    blade.box(x, -0.41, 3.68, 0.12, 0.09, 0.54, 0xC7B28C)
            else:
                blade.box(0, -0.28, 3.52, 2.36, 0.15, 1.43, 0x18589B)
                for v in (-1, 1):
                    saltire = [
                        (-1.16, -0.371, 4.235 - v * 0.69),
                        (-0.86, -0.371, 4.235 - v * 0.69),
                        (1.16, -0.371, 4.235 + v * 0.69),
                        (0.86, -0.371, 4.235 + v * 0.69),
                    ]
                    blade.quad(saltire if v > 0 else saltire[::-1], 0xF2F0E5)
    for station, side in ((1407, -1), (3556, -1), (3651, 1), (9268, -1), (12920, -1)):
        frame = Front(
            art,
            face,
            r.pos(station, side * 9.72),
            position(station)[2] + math.pi / 2,
            -1,
        )
        frame.tube(0, 0, 0.14, 0.16, 0.119, 6.02, steel)
        frame.box(0, 0, 6.16, 2.46, 0.73, 2.49, steel)
        frame.box(0, 0, 8.65, 2.71, 0.88, 0.15, 0xC49655)
        clock(frame, -0.391, 0, 7.39, 1.14)
        frame.tube(0, 0, 8.8, 0.44, 0.1, 0.59, steel)


def scenery(k):
    art = Painted(k)
    rng = k.rng
    r = k.road

    def block(d, l, z, w, dep, h, colour):
        art.box(r.pos(d % LENGTH, l, z), (w, dep, h), position(d)[2], lin(colour))

    # The grass islands, warm gravel and black railings of George Square.
    for d in range(-110, 97, 12):
        block(d, 24.75, 0.1, 12, 36.5, 0.18, 0x9A907C)
        block(d, 24, 0.30, 11.8, 27, 0.12, 0x62794D)
    for d in range(-148, 111, 9):
        x, y, z = r.pos(d % LENGTH, 42, 0.18)
        art.tube((x, y, z), 0.24, 0.15, 4.4, lin(0x574943), lin(0x706054), 9)
        for j, (off, high, radius) in enumerate(
            ((-1.25, 3.7, 2.1), (1.05, 4.25, 2.3), (0, 5.8, 2.05))
        ):
            low, high_tint = lin((0x57684D, 0x5E7552, 0x697C58)[j]), lin(0x82906B)
            art.tube(
                (x + off, y, z + high), radius * 0.43, radius, 1.35, low, high_tint, 10
            )
            art.tube(
                (x + off, y, z + high + 1.35),
                radius,
                0.32,
                1.55,
                high_tint,
                high_tint,
                10,
            )
        for l in (10.5, 38.5):
            block(d, l, 0.27, 0.11, 0.11, 1.15, 0x495250)
            block(d + 4.5, l, 1.13, 9, 0.08, 0.08, 0x495250)
        if d % 3 == 2:
            block(d, 9, 0.12, 0.15, 0.15, 4.7, 0x505553)
            block(d, 9, 4.76, 0.46, 0.46, 0.6, 0xE2D9B9)
    for d, l in ((-89, 16), (72, 28)):
        x, y, z = r.pos(d % LENGTH, l, 0.41)
        art.box((x, y, z), (4.3, 4.1, 0.62), 0, lin(0x9F9990))
        art.box((x, y, z + 0.62), (3.1, 2.95, 0.50), 0, lin(0xB6B0A5))
        art.box((x, y, z + 1.12), (2.4, 2.25, 2.8), 0, lin(0x908C82))
        art.tube((x, y, z + 3.9), 0.72, 0.55, 1.42, lin(0xA8A297), lin(0xBCB4A6), 12)
        h = z + 5.32
        art.tube((x, y, h), 0.46, 0.32, 1.5, lin(0x39483E), lin(0x465147), 8)
        art.tube((x, y, h + 1.45), 0.22, 0.18, 0.43, lin(0x48564C), lin(0x455346), 8)
    frontage_art = Painted(k, "asphalt")
    frontage_art.b.name = "Tenements"
    frontage_art.b.uvs = []

    avenue(r, art, frontage_art, rng)
    square(art, frontage_art, r)
    market(art, frontage_art, r)
    gallery(art, frontage_art, r)
    street_furniture(art, frontage_art, r)
    # City Chambers stands across the east end of the square with a tower and projecting pavilions.
    # Its architectural elevation is placed against this volume by the race's lazy renderer.
    cx = streets[0][0] + 52
    cy = 14
    base = elevation(110) + 0.12
    art.box((cx + 13, cy, base), (26, 94, 14.3), 0, lin(0x998F82))
    art.roof((cx + 13, cy, base + 14.1), 95, 27, 2.95, math.pi / 2, lin(0x596066))
    for offset, high in ((-41.5, 17.9), (0, 24.7), (41.5, 17.9)):
        art.box((cx + 7, cy + offset, base + 13), (10, 9, high - 13), 0, lin(0xA49888))
        art.tube(
            (cx + 7, cy + offset, base + high),
            4.15,
            1.32,
            4.8,
            lin(0x5B6969),
            lin(0x87938B),
            12,
        )
    # Steel barriers backed by rainbow panels near the finish and at championship viewing areas.
    sponsors = Painted(k, "paint")
    sponsors.b.name = "RaceBoards"
    sponsors.b.uvs = []
    for start, end in (
        (-190, 170),
        (1320, 1490),
        (3460, 3670),
        (6090, 6285),
        (9120, 9370),
        (12680, 12890),
    ):
        for d in range(start, end, 3):
            for side in (-1, 1):
                l = side * 5.65
                block(d, l, 0.15, 2.80, 0.11, 0.88, 0xD0D4CE)
                for j, tone in enumerate(
                    (0x4180B6, 0xB74145, 0x3F4246, 0xCCA13C, 0x4F885B)
                ):
                    block(
                        d, l - side * 0.064, 0.36 + j * 0.085, 2.65, 0.036, 0.08, tone
                    )
                if (d - start) // 3 % 3 == 0:

                    def panel(u, h, d=d, l=l, side=side):
                        return r.pos((d + u) % LENGTH, l - side * 0.10, h)

                    pts = [
                        panel(-1.35, 0.60),
                        panel(1.35, 0.60),
                        panel(1.35, 0.98),
                        panel(-1.35, 0.98),
                    ]
                    sponsors.face(pts, (lin(0xFFFFFF),) * 4)
                    u = ((d - start) // 9 % 2) * 0.5
                    v = u + 0.5
                    if side < 0:
                        u, v = v, u
                    sponsors.b.uvs.extend([(u, 1), (v, 1), (v, 0), (u, 0)])
                block(d, l, 0.99, 2.94, 0.10, 0.075, 0x737B7D)
                block(d + 1.4, l, 0.1, 0.07, 0.13, 0.96, 0x7C8181)
    for d in range(236, 12915, 105):
        x, y, z = r.pos(d, 2.85, 0.009)
        art.tube(
            (x, y, z),
            0.36,
            0.36,
            0.017,
            lin(0x393C3C),
            lin(0x3D4141),
            14,
            lin(0x505456),
        )
        for j in (-0.17, 0, 0.17):
            block(d + j, 2.85, 0.027, 0.023, 0.45, 0.005, 0x333737)
    return {"efforts": 0}


def mount(art, r, station, side):
    """Wellington’s bronze horse, rider and the traffic cone on the raised stone plinth."""
    yaw = position(station)[2] + 1.22
    x, y, z = r.pos(station, side, 0.14)
    bronze, light, stone = lin(0x384A43), lin(0x536158), lin(0x938C82)

    def pt(u, v, h):
        return (
            x + u * math.cos(yaw) - v * math.sin(yaw),
            y + u * math.sin(yaw) + v * math.cos(yaw),
            z + h,
        )

    def oval(u, v, h, a, b, c, tone):
        rings = []
        for band in range(9):
            angle = -math.pi / 2 + band * math.pi / 8
            rings.append(
                [
                    pt(
                        u + a * math.cos(angle) * math.cos(i * math.tau / 14),
                        v + b * math.cos(angle) * math.sin(i * math.tau / 14),
                        h + c * math.sin(angle),
                    )
                    for i in range(14)
                ]
            )
        for low, high in itertools.pairwise(rings):
            for i in range(14):
                j = (i + 1) % 14
                art.face((low[i], low[j], high[j], high[i]), (tone,) * 4)

    for base, w, l, h in (
        (0, 5.6, 2.8, 0.45),
        (0.45, 4.9, 2.45, 0.4),
        (0.85, 4.45, 2.1, 2.1),
        (2.95, 4.85, 2.45, 0.32),
    ):
        art.box(pt(0, 0, base), (w, l, h), yaw, stone)
    for leg in (-1, 1):
        for foot in (-1, 1):
            oval(leg * 0.77, foot * 0.27, 4.02, 0.13, 0.12, 0.78, bronze)
            oval(leg * 0.77 + 0.04, foot * 0.27, 3.38, 0.19, 0.12, 0.10, bronze)
    oval(0, 0, 4.74, 1.25, 0.42, 0.54, bronze)
    oval(0.87, 0, 5.18, 0.49, 0.32, 0.74, light)
    oval(1.21, 0, 5.71, 0.53, 0.24, 0.26, bronze)
    oval(-1.16, 0, 4.53, 0.14, 0.16, 0.59, bronze)
    for v in (-0.13, 0.13):
        oval(1.05, v, 5.99, 0.07, 0.055, 0.16, light)
    oval(-0.14, 0, 5.73, 0.31, 0.26, 0.50, bronze)
    oval(-0.07, 0, 6.34, 0.18, 0.16, 0.22, light)
    for v in (-0.34, 0.34):
        oval(-0.12, v, 5.13, 0.18, 0.12, 0.43, bronze)
    art.tube(pt(-0.07, 0, 6.50), 0.24, 0.038, 0.54, lin(0xE76C2F), lin(0xE5672B), 12)
    art.tube(pt(-0.07, 0, 6.72), 0.154, 0.124, 0.08, lin(0xDDDCD0), lin(0xE7E5D9), 12)


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road_surface,
    "land": {"mid": 0x74716D},
    "terrain": {"sea": False},
    "wet": 0.79,
    "rain": 0.47,
    "sky": [0x94A9BB, 0xBBC8D0, 0x91A3B6, 0x798BA0, 0x657C93],
    "haze": 0xA7B9C6,
    "light": [0xFFF0D8, 1.51],
    "fill": [0xD5DEE3, 0x8C8A82],
    "sun_altitude": 0.75,
    "palette": {"asphalt": 0x505456, "paint": 0xDDDAD1},
    "sun_azimuth": -0.65,
}
