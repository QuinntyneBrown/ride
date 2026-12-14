"""Two laps through the Hachikō scramble and up Dogenzaka."""

import math
from functools import lru_cache
from itertools import pairwise

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

LAP = 4075
PROFILE = [(0, 19), (590, 17), (810, 17), (1480, 21), (2200, 33), (2650, 41), (3050, 39), (3600, 27), (4075, 19)]
TAU = math.tau
rgb = lru_cache(maxsize=144)(lin)


def altitude(d):
    s = d % LAP
    for (a, z), (b, h) in pairwise(PROFILE):
        if s <= b:
            return z + (h - z) * (s - a) / (b - a)


def heading(d):
    q = LAP / 4
    turn = math.floor(d / q)
    t = d / q - turn
    return (turn + smooth(0.83, 0.97, t)) * math.pi / 2 + 0.08 * math.sin(2 * math.pi * t)


def route(course, theme, bc):
    # Periodic integral of the bearing. Quarter-turn symmetry closes the circuit exactly.
    positions = [(0.0, 0.0)]
    for i in range(LAP):
        h = heading(i + 0.5)
        x, y = positions[-1]
        positions.append((x + math.cos(h), y + math.sin(h)))
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = d % LAP
        j = math.floor(s)
        f = s - j
        x, y = (positions[j][n] * (1 - f) + positions[j + 1][n] * f for n in (0, 1))
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": altitude(d),
                "h": heading(d),
                "g": (altitude(d + 0.5) - altitude(d - 0.5)) * 100,
                "k": math.sin(heading(d + 0.5) - heading(d - 0.5)),
            }
        )
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    """Metres across and along survive in the UV, even on the bends."""
    wet = bc.Builder("TokyoWetRoad", "terrain")
    wet.colours = []
    wet.uvs = []
    kerb = bc.Builder("TokyoStreet", "terrain")
    kerb.colours = []

    def band(i, a, b, h, c):
        a, b = sorted((a, b))
        kerb.quad(r.at(i, a, h), r.at(i + 1, a, h), r.at(i + 1, b, h), r.at(i, b, h))
        kerb.colours.extend((rgb(c),) * 4)

    def width(d):
        return 12 + 8 * (1 - smooth(28, 61, abs(d - 745)))

    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        if not 0 <= d < LAP:
            continue
        end = r.s[i + 1]["d"]
        near, far = width(d), width(end)
        picture(
            wet,
            [r.at(i, -near), r.at(i + 1, -far), r.at(i + 1, far), r.at(i, near)],
            [(-near, d), (-far, end), (far, end), (near, d)],
        )
        for side in (-1, 1):
            # Miter the pavement into both flares, without a step at a sample boundary.
            a, b = side * near, side * far

            def paving(x, y, up, tint, i=i, a=a, b=b, side=side):
                pts = [
                    r.at(i, a + side * x, up),
                    r.at(i + 1, b + side * x, up),
                    r.at(i + 1, b + side * y, up),
                    r.at(i, a + side * y, up),
                ]
                kerb.quad(*(pts if side > 0 else pts[::-1]))
                kerb.colours.extend((rgb(tint),) * 4)

            opening = abs(d - 745) < 15 or (side == 1 and 1472 <= d < 1500)
            if opening:
                band(i, a, side * 56, 0.012, 0x303343)
                continue
            paving(0, 9, 0.119, 0x635868 if d < 860 else 0x4F4859)
            paving(9, 60, 0.078, 0x342F40)
            paving(0, 0.23, 0.13, 0xA7ADBF)
            if d < 880 or 1430 < d < 1560 or 2590 < d < 2740:
                paving(2.25, 2.59, 0.13, 0xF9BF59)
                paving(0.73, 0.79, 0.13, 0x9599A1)
            if abs(d - 745) > 30:
                band(i, a - side * 0.35, a - side * 0.20, 0.025, 0xD7DBDC)
                if i % 4 == 0:
                    band(i, side * 5.5 - 0.08, side * 5.5 + 0.08, 0.024, 0xD5D6DD)
                if 640 < d < 844:
                    band(i, side * 8.7, side * 11.4, 0.012, 0x813948)
            if 724 <= d <= 764:
                continue
            if side == 1 and i % 3 == 1:
                band(i, -0.062, 0.062, 0.02, 0xC3BFAE)
    wet.build(col)
    kerb.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("TokyoGround", "terrain")
    b.colours = []
    b.quad((-2000, -2000, -2), (3000, -2000, -2), (3000, 3000, -2), (-2000, 3000, -2))
    b.colours.extend((rgb(0x232536),) * 4)
    return b.build(col), lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.4


STEEL = 0x92A0BA
INK = 0x181B2A
IVORY = 0xEBEBE0
GOLD = 0xFFBB69
PEARL = 0xFFFDEB
ROSE = 0xFF4279
GREEN = 0x35E29A
CYAN = 0x5AC2FE


class City:
    """All structures share the original land, frontage and screen batches."""

    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        k.B["shibuya-lights"] = type(k.B["terrain"])("LandmarkLights", "glow-window")
        self.lights = Painted(k, "shibuya-lights")
        self.front = pictured(k, "TokyoFrontages")
        self.screens = pictured(k, "TokyoScreen")
        self.logo = pictured(k, "Tokyo109")

    def at(self, d, left=0):
        return Block(self, d, left)


class Block:
    """Local metres forward, left and up from a station on the road."""

    def __init__(self, city, d, left):
        self.city = city
        self.art = city.art
        self.at, self.h = site(city.k, d, left)

    def box(self, x, y, z, w, b, h, c, angle=0, foot=0.8):
        self.art.box(self.at(x, y, z), (w, b, h), self.h + angle, rgb(c), foot=foot)

    def tube(self, x, y, z, r, h, c, top=None, sides=8):
        self.art.tube(self.at(x, y, z), r, r if top is None else top, h, rgb(c), rgb(c), sides, cap=rgb(c))

    def line(self, a, b, size, c):
        beam(self.art, self.at(*a), self.at(*b), size, rgb(c))

    def face(self, points, c):
        self.art.face([self.at(*p) for p in points], (rgb(c),) * len(points))

    def luminous(self, points, c):
        # The renderer already has an unlit vertex-colour pass for small illuminated areas.
        self.city.lights.face([self.at(*p) for p in points], (rgb(c),) * len(points))

    def glow(self, x, y, z, w, h, c):
        self.luminous([(x, y + w / 2, z), (x, y - w / 2, z), (x, y - w / 2, z + h), (x, y + w / 2, z + h)], c)

    def flat(self, x, y, z, w, b, c, angle=0):
        cs, sn = math.cos(angle), math.sin(angle)
        self.face(
            [
                (x + u * cs - v * sn, y + u * sn + v * cs, z)
                for u, v in ((-w / 2, -b / 2), (w / 2, -b / 2), (w / 2, b / 2), (-w / 2, b / 2))
            ],
            c,
        )

    def panel(self, a, b, z, top, tile=None, crop=(0, 0, 1, 1), mesh=None):
        # Endpoints run left to right as seen from the street.
        u, v, s, t = crop
        uv = [(u, v), (s, v), (s, t), (u, t)]
        if tile is not None:
            uv = [((tile % 2 + i * 0.992 + 0.004) / 2, (1 - tile // 2 + j * 0.992 + 0.004) / 2) for i, j in uv]
        picture(mesh or self.city.front, [self.at(*a, z), self.at(*b, z), self.at(*b, top), self.at(*a, top)], uv)

    def front(self, x, y, z, w, height, tile, crop=(0, 0, 1, 1)):
        self.panel((x, y + w / 2), (x, y - w / 2), z, z + height, tile, crop)

    def windows(self, x, y, z, w, h, columns, rows, seed=0, warm=False):
        """Long lit office floors alternate with closed and partly occupied floors."""
        dw, dh = w / columns, h / rows
        for i in range(rows):
            tint = (0x31394E, 0xA6CDEF, 0x566A86, 0xFFDFAD, 0x49667B, 0xD7F6FF, 0x242B41)[(seed + i * 3) % 7]
            if warm:
                tint = (0xFFAC51, 0xE6BE86, 0x77432D, 0xF8DEB7)[(i + seed) % 4]
            for j in range(columns):
                if (j * 7 + i * 13 + seed) % 17 < 3 and not warm:
                    continue
                start = y - w / 2 + j * dw
                level = z + i * dh
                (self.luminous if warm or (seed + i + j) % 5 == 0 else self.face)(
                    [
                        (x, start + 0.88 * dw, level + 0.14 * dh),
                        (x, start, level + 0.14 * dh),
                        (x, start, level + 0.78 * dh),
                        (x, start + 0.88 * dw, level + 0.78 * dh),
                    ],
                    tint,
                )

    def lamp(self, x, y, z, side):
        """Bell lantern, wrap and warm underside at the edge of Dōgenzaka."""
        self.tube(x, y, z, 0.093, 4.9, INK, 0.074)
        self.tube(x, y, z, 0.21, 0.42, STEEL, 0.15)
        self.tube(x, y, z + 2.14, 0.18, 0.86, 0xAA3153)
        self.tube(x, y, z + 3, 0.18, 0.22, PEARL)
        self.line((x, y, z + 4.42), (x, y - 0.64 * side, z + 4.82), 0.082, INK)
        self.line((x, y + 0.53 * side, z + 4.82), (x, y - 0.64 * side, z + 4.82), 0.092, INK)
        for direction in (-1, 1):
            self.tube(x, y + 0.36 * direction, z + 4.61, 0.16, 0.33, 0x494E5D, 0.08)
            self.tube(x, y + 0.36 * direction, z + 4.58, 0.29, 0.11, INK, 0.21)
            self.city.lights.tube(
                self.at(x, y + 0.36 * direction, z + 4.25), 0.11, 0.23, 0.33, rgb(0xFFBB55), rgb(0xFFFBCE), 8
            )

    def lettering(self, x, y, z, text, height, tint, width=None):
        """Draw the narrow wayfinding strokes once in the baked mesh."""
        unit = height / 12
        advance = (width / len(text)) if width else height * 0.74
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            left = y + (len(text) * 0.5 - i - 0.09) * advance
            for stroke in STROKES[ch]:
                for (u, v), (p, q) in pairwise(stroke):
                    y0 = left - u * 0.068 * advance
                    y1 = left - p * 0.068 * advance
                    z0 = z + v * unit
                    z1 = z + q * unit
                    size = unit * 0.665 / math.hypot(y1 - y0, z1 - z0)
                    dy, dz = (z1 - z0) * size, (y0 - y1) * size
                    self.luminous(
                        [
                            (x, y0 + dy, z0 + dz),
                            (x, y0 - dy, z0 - dz),
                            (x, y1 - dy, z1 - dz),
                            (x, y1 + dy, z1 + dz),
                        ],
                        tint,
                    )


# Stroke axes point right and up on the façade. Use these only for permanent place names.
STROKES = {
    "道": [
        [(0, 10), (2, 8)],
        [(0.2, 6), (2.2, 6), (2.2, 2), (0, 0.4)],
        [(2.2, 2), (5, 0.6), (12, 0.6)],
        [(4, 12), (5, 10)],
        [(10, 12), (9, 10)],
        [(3, 10), (12, 10)],
        [(7, 10), (6, 8)],
        [(4, 2.5), (4, 8), (11, 8), (11, 2.5), (4, 2.5)],
        [(4, 6.1), (11, 6.1)],
        [(4, 4.4), (11, 4.4)],
    ],
    "玄": [
        [(6, 12), (6, 10)],
        [(0.6, 10), (11.4, 10)],
        [(6.2, 10), (2.9, 6.4), (6.4, 4.4)],
        [(9, 8), (2.5, 1.6)],
        [(0.6, 1.4), (10.5, 2.6)],
        [(8.5, 5), (11.6, 0.1)],
    ],
    "坂": [
        [(0, 8), (4, 8)],
        [(2, 11), (2, 2.6)],
        [(0, 2), (4, 3.4)],
        [(3, 0.1), (4.5, 3), (5, 11), (12, 11)],
        [(5, 7.9), (11, 7.9), (9, 3.8), (7, 1.9), (5, 0)],
        [(6, 7), (8, 3), (12, 0.2)],
    ],
    "百": [
        [(0, 11), (12, 11)],
        [(6, 11), (5, 8)],
        [(1.8, 0.4), (1.8, 8), (10.2, 8), (10.2, 0.4), (1.8, 0.4)],
        [(1.8, 4.3), (10.2, 4.3)],
    ],
    "軒": [
        [(0, 10), (6, 10)],
        [(3, 12), (3, 0)],
        [(0.6, 4.2), (0.6, 8), (5.3, 8), (5.3, 4.2), (0.6, 4.2)],
        [(0.6, 6.1), (5.3, 6.1)],
        [(0, 2.2), (6, 2.2)],
        [(6.6, 10.6), (11.7, 10.6)],
        [(6.4, 6), (12, 6)],
        [(9.1, 10.6), (9.1, 0)],
    ],
    "店": [
        [(6.4, 12), (6.4, 10)],
        [(0, 0.1), (1.6, 3), (1.6, 10), (12, 10)],
        [(6.7, 9), (6.7, 4.9)],
        [(6.7, 7.3), (11.5, 7.3)],
        [(3.6, 0.3), (3.6, 4.9), (10.7, 4.9), (10.7, 0.3), (3.6, 0.3)],
    ],
    "渋": [
        [(0, 11), (2, 9)],
        [(0, 8), (2, 6)],
        [(0, 1), (2, 5)],
        [(3, 7), (12, 7)],
        [(5, 7), (5, 11)],
        [(8, 7), (8, 12)],
        [(8, 10), (12, 10)],
        [(8, 6), (8, 0)],
        [(4, 6), (6, 4)],
        [(3, 1), (6, 3)],
        [(10, 4), (12, 6)],
        [(10, 3), (12, 1)],
    ],
    "谷": [
        [(1, 9), (4, 12)],
        [(8, 12), (11, 9)],
        [(0, 5), (6, 9), (12, 5)],
        [(3, 0), (3, 5), (9, 5), (9, 0), (3, 0)],
    ],
    "駅": [
        [(5, 11), (1, 11), (1, 5), (5, 5), (5, 0), (4, 0)],
        [(1, 9), (5, 9)],
        [(1, 7), (5, 7)],
        [(3, 11), (3, 5)],
        [(0.8, 4), (0.2, 1)],
        [(2, 4), (2, 2)],
        [(3, 4), (3.5, 2.5)],
        [(6, 0), (7, 4), (7, 11), (11, 11), (11, 6), (7, 6)],
        [(9, 6), (10, 3), (12, 0)],
    ],
    "Q": [[(3, 0), (0, 3), (0, 9), (3, 12), (9, 12), (12, 9), (12, 3), (9, 0), (3, 0)], [(7, 4), (12, -1)]],
    "F": [[(0, 0), (0, 12), (12, 12)], [(0, 6), (10, 6)]],
    "R": [[(0, 0), (0, 12), (10, 12), (12, 10), (12, 7), (10, 5), (0, 5)], [(6, 5), (12, 0)]],
    "O": [[(2, 0), (0, 2), (0, 10), (2, 12), (10, 12), (12, 10), (12, 2), (10, 0), (2, 0)]],
    "N": [[(0, 0), (0, 12), (12, 0), (12, 12)]],
    "T": [[(0, 12), (12, 12)], [(6, 12), (6, 0)]],
    "A": [[(0, 0), (5, 12), (7, 12), (12, 0)], [(2, 5), (10, 5)]],
    "E": [[(12, 0), (0, 0), (0, 12), (12, 12)], [(0, 6), (10, 6)]],
    "H": [[(0, 0), (0, 12)], [(0, 6), (12, 6)], [(12, 0), (12, 12)]],
    "C": [[(12, 12), (3, 12), (0, 9), (0, 3), (3, 0), (12, 0)]],
    "I": [[(6, 0), (6, 12)], [(1, 0), (11, 0)], [(1, 12), (11, 12)]],
    "B": [
        [(0, 0), (0, 12), (9, 12), (12, 10), (12, 8), (10, 6), (0, 6)],
        [(10, 6), (12, 4), (12, 2), (9, 0), (0, 0)],
    ],
    "K": [[(0, 0), (0, 12)], [(12, 12), (0, 5)], [(5, 7), (12, 0)]],
    "D": [[(0, 0), (0, 12), (8, 12), (12, 9), (12, 3), (8, 0), (0, 0)]],
    "G": [[(12, 11), (10, 12), (2, 12), (0, 10), (0, 2), (2, 0), (12, 0), (12, 6), (7, 6)]],
    "S": [[(12, 12), (2, 12), (0, 10), (0, 8), (2, 6), (10, 6), (12, 4), (12, 2), (10, 0), (0, 0)]],
    "P": [[(0, 0), (0, 12), (10, 12), (12, 10), (12, 7), (10, 5), (0, 5)]],
    "U": [[(0, 12), (0, 2), (2, 0), (10, 0), (12, 2), (12, 12)]],
    "Y": [[(0, 12), (6, 6), (12, 12)], [(6, 6), (6, 0)]],
}


def side_blocks(city):
    """Keep the night atlas at shop scale. Dark offices and side alleys break up the ribbons of neon."""
    random = city.k.rng
    for i, d in enumerate(range(0, LAP, 20)):
        for side in (-1, 1):
            if (
                76 < d < 232
                or 657 < d < 877
                or (side == 1 and (1436 < d < 1572 or 2615 < d < 2729))
                or (side == -1 and d == 2660)
            ):
                continue
            width = random.uniform(14.5, 19.5)
            depth = random.uniform(9, 16)
            scale = random.uniform(14, 25)
            high = scale + random.uniform(3, 17)
            tile = (i // 3 + int(side > 0) * 2 + i) % 3 + 1
            b = city.at(d, side * random.uniform(17, 19.2))
            # Recess the upper floors on some blocks, and face the blade sign into the ride.
            b.box(0, side * depth / 2, -1, width, depth, high + 1, 0x252735 if i % 4 else 0x3C3E53)
            b.box(0, side * depth / 2, high - 0.23, width + 0.2, depth + 0.24, 0.28, 0x586278)
            b.box(1, side * depth * 0.55, high, width * 0.54, depth * 0.61, 2 + (i % 5), 0x34374B)
            if (i + side) % 5:
                b.panel((-side * width / 2, -side * 0.04), (side * width / 2, -side * 0.04), -0.4, scale, tile)
            else:
                b.panel(
                    (-side * width / 2, -side * 0.04),
                    (side * width / 2, -side * 0.04),
                    -0.4,
                    scale * 0.5,
                    tile,
                    (0, 0, 1, 0.5),
                )
                for level in range(int(scale * 0.5) + 2, int(high), 3):
                    b.box(
                        0, -side * 0.06, level, width * 0.87, 0.11, 1.27, (0x444F69, 0x917955, 0x647485)[level % 3]
                    )
            shade = (0xADAAC1, 0x77C5D4, 0xD3698E, 0x807997)[(i + side) % 4]
            for j in range(int(scale + 1), int(high) - 1, 3):
                z = j + 0.15
                b.box(0, -side * 0.15, z, width * 0.94, 0.22, 0.35, 0x6B778B)
                b.box((i % 3 - 1) * 2, -side * 0.05, z + 0.51, width * 0.42, 0.1, 1.04, shade)
            if i % 4:
                b.windows(-width / 2 - 0.026, side * depth * 0.53, 3, depth * 0.77, high - 5, 3, 6, i)
            else:
                b.front(-width / 2 - 0.06, side * depth * 0.5, 0, depth, min(scale, depth * 1.64), tile)
            x = -width * 0.35
            if i % 3:
                b.box(x, -side * 0.69, 4, 0.33, 1.19, scale * 0.46, 0x303347)
                crop = [(0.015, 0.24, 0.191, 0.99), (0.745, 0.32, 0.97, 0.875), (0.837, 0.16, 0.994, 0.93)][
                    tile - 1
                ]
                b.front(x - 0.18, -side * 0.69, 4.06, 1.15, scale * 0.45, tile, crop)
            # Ground-level entrance light and a short canopy, clear of traffic and the shoulder.
            b.box(1, -side * 0.55, 3.15, 5.8, 1.1, 0.39, INK)
            b.box(1, -side * 1.13, 3.16, 5.7, 0.062, 0.105, (GOLD, ROSE, PEARL)[tile - 1])
    # The upper skyline is set back far enough to remain visible through gaps between blocks.
    for i, d in enumerate(range(4, LAP, 56)):
        for side in (-1, 1):
            if 42 < d < 235:
                continue
            w = random.uniform(22, 38)
            h = random.uniform(27, 80)
            b = city.at(d, side * random.uniform(58, 95))
            b.box(0, 0, -5, w, 28, h + 5, 0x2F3243)
            b.windows(-w / 2 - 0.04, 0, 18, 24, h - 20, 5, 7, i)
            for j in range(3, 12):
                b.box(
                    0,
                    -side * 14.1,
                    j * h / 13,
                    w * 0.93,
                    0.21,
                    0.55 if j % 4 else 1.2,
                    (0x5B647C, 0xB7C6D4, 0x696775, 0xAE8D67)[(i + j) % 4],
                )
            b.box(1, -2, h, w * 0.72, 19, 4, 0x343348)
            b.box(1, -3, h + 4, 0.28, 0.28, 2.3, STEEL)
            b.box(1, -3, h + 6.3, 0.4, 0.4, 0.5, 0xFF5940)


def blossom(b, x, y, size=1, green=False):
    """Shallow overlapping irregular crowns, with warm points along the branches."""
    b.tube(x, y, 0.11, 0.19 * size, 2.8 * size, 0x3F3034, 0.11 * size)
    for i in range(7):
        a = i * TAU / 7
        u = math.cos(a) * size
        v = math.sin(a) * size
        level = 2.9 + 0.34 * (i % 4)
        b.line((x, y, 1.6 * size), (x + u * 1.55, y + v * 1.55, level * size), 0.13 * size, 0x685259)
        b.line(
            (x + u * 1.22, y + v * 1.22, (level - 0.32) * size),
            (x + u * 1.83, y + v * 1.83, (level + 0.5) * size),
            0.064 * size,
            0x43323A,
        )
        for j in range(3):
            r = size * (1.15 - j * 0.22)
            px = x + u * (0.7 + j * 0.65)
            py = y + v * (0.7 + j * 0.65)
            z = (level + 0.48 + 0.29 * ((i + j) % 3)) * size
            tint = (0x344D45, 0x637355, 0x264A4D) if green else (0xE995AC, 0xF4BAC9, 0xD590B4)
            outer = []
            inner = []
            for n in range(9):
                theta = n * TAU / 9 + j * 0.27
                radius = r * (0.82 + 0.21 * math.cos(3 * n + i + j))
                dx, dy = math.cos(theta) * radius, math.sin(theta) * radius
                lift = 0.215 * r * math.cos(5 * n + i + j)
                outer.append((px + dx, py + dy, z + lift))
                inner.append((px + 0.64 * dx, py + 0.59 * dy, z + 0.46 * r + lift))
            for n in range(9):
                shade = tint[(i + j + n) % 3]
                b.face([outer[n - 1], outer[n], inner[n], inner[n - 1]], shade)
                b.face([inner[n - 1], inner[n], (px, py, z + 0.78 * r)], tint[(i + j + n + 1) % 3])
                b.face([outer[n], outer[n - 1], (px, py, z - 0.56 * r)], shade)
                if not green and n % 2:
                    u0, v0, z0 = outer[n]
                    b.glow(u0 - 0.044, v0, z0, 0.063, 0.081, 0xFDD6DF)
            if not green:
                for m in range(3):
                    b.flat(
                        x + math.cos(i * j + 2 * m) * r * 2.5,
                        y + math.sin(i + 3 * j + m) * r * 2,
                        0.139,
                        0.063,
                        0.11,
                        0xFED4DB,
                        a,
                    )


def station(city):
    # A low colonnade, independent fare gates and kiosks, under the tall glass panels.
    b = city.at(141, 25)
    b.box(0, 10, -1, 22, 20, 22, 0x283743)
    b.panel((-11, -0.05), (11, -0.05), 0.1, 20, 0)
    b.front(-11.03, 10, 0.1, 20, 20, 0)
    b.box(0, -1.45, 4.5, 22, 3.22, 0.31, STEEL)
    b.box(0, -3.08, 4.8, 22, 0.14, 1.5, 0x10433C)
    b.box(0, -3.18, 6.3, 22, 0.095, 0.14, GREEN)
    for j in range(-10, 11, 2):
        b.box(j, -2.9, 0.1, 0.26, 0.24, 4.55, 0x8D998F)
        b.box(j, -2.98, 4.31, 1.33, 0.12, 0.23, PEARL)
        b.line((j, -3.04, 4.49), (j, -0.14, 6.7), 0.072, STEEL)
        b.box(j, -1.02, 0.12, 1.02, 1.54, 1.11, 0x343844)
        b.box(j, -1.02, 1.23, 1.12, 1.6, 0.12, GREEN)
    # A standing black-and-white wayfinding band close to the platform.
    b.box(-11.13, 3.2, 4.7, 0.24, 7.2, 1.62, 0x195D50)
    b.lettering(-11.29, 3.2, 5.03, "渋谷駅", 0.96, PEARL, 4.5)
    for j, c in enumerate((GREEN, CYAN, ROSE)):
        b.box(-11.11, 4.65 - 1.35 * j, 3.16, 0.31, 1.13, 1.14, c)
    b.box(-11.11, 3.22, 2.85, 0.36, 6, 0.24, GOLD)
    for i in range(2):
        x = -9 + i * 4.5
        b.box(x, -3.18, 5.08, 3.66, 0.1, 0.84, 0xF1D064)
        for j in range(5):
            b.box(x - 1.28 + j * 0.64, -3.27, 5.17, 0.48, 0.09, 0.58, 0x2C323D)
    # Preserve the portrait's own bronze base. The terrace, paving and seating are separate geometry.
    b = city.at(132, 13.4)
    for ring in range(5):
        radius = 1.36 + 0.31 * ring
        for j in range(28):
            a = j * TAU / 28
            b.flat(
                math.cos(a) * radius,
                math.sin(a) * radius,
                0.148,
                0.285,
                radius * 0.213,
                (0x9B9190, 0x78737B, 0xADA4A1)[(ring + j) % 3],
                a,
            )
    b.box(0, 0, 0.13, 2.48, 2.18, 0.23, 0x7E7780)
    b.box(0, 0, 0.36, 2.3, 2.06, 0.055, STEEL)
    for i in range(-3, 4):
        a = i * 0.34
        x, y = math.sin(a) * 3.6, math.cos(a) * 3.6
        b.box(x, y, 0.12, 1.2, 0.62, 0.39, INK, -a)
        b.box(x, y, 0.52, 1.21, 0.65, 0.105, 0x9B8D77, -a)
        b.box(x, y, 0.22, 0.63, 0.65, 0.072, PEARL, -a)
    for x, y in ((-4, 4.8), (2, 5.7), (6, 2.4)):
        blossom(b, x, y, 1.15 if x != 2 else 1.42)
    # A dense but stepped outline, with light confined to selected floors.
    for d, left, h, w in ((220, -45, 76, 31), (257, 26, 82, 28), (187, -73, 104, 36), (178, 58, 68, 29)):
        b = city.at(d, left)
        b.box(0, 0, -1, w, w * 0.86, h + 1, 0x1B283B)
        b.windows(-w / 2 - 0.04, 0, 2, w * 0.83, h - 3, 10, 22, d)
        b.box(0, 2, h, w * 0.68, w * 0.56, 3, 0x3E4158)
        b.box(0, 2, h + 3, 0.3, 0.3, 1.22, 0xFF535A)
        for j in range(5, 23):
            b.box(
                0,
                -math.copysign(w * 0.432, left),
                h * j / 24,
                w * 0.96,
                0.2,
                0.72 if j % 4 else 1.42,
                (0x87A4C1, 0xA2836A, 0x434A61)[j % 3],
            )
    # Hikarie: three offset volumes and a projecting golden theatre frame.
    b = city.at(196, 28)
    for i, (x, y, z, w, depth, h) in enumerate(
        ((0, 0, 0, 32, 25, 17), (2, 1, 17, 25, 22, 12), (6, 3, 29, 23, 17, 37))
    ):
        b.box(x, y, z, w, depth, h, 0x243144)
        f = x - w / 2 - 0.06
        b.windows(f, y, z, depth - 0.44, h - 0.45, 10, (5, 2, 12)[i], i, warm=i < 2)
        b.box(x, y, z + h - 0.35, w + 1, depth + 0.62, 0.48, IVORY)
        if i == 1:
            for side in (-1, 1):
                b.box(f, y + side * depth / 2, z, 0.61, 0.58, h, IVORY)
        for j in range(11):
            b.box(f - 0.05, y - depth / 2 + j * depth / 10, z, 0.17, 0.077, h, STEEL)
    # A glass pedestrian link, deliberately slimmer and brighter than the metal rail deck.
    b = city.at(184)
    b.box(0, 0, 7.4, 5, 35, 4.14, 0x405565)
    for z in (7.37, 8.39, 11.25):
        b.box(-2.52, 0, z, 0.23, 35, 0.16, IVORY)
    for j in range(-16, 17):
        b.box(-2.61, j, 7.5, 0.16, 0.084, 3.94, 0xB5C6C7)
        if j % 2 == 0:
            b.box(-2.55, j, 10.85, 0.13, 1.8, 0.15, PEARL)
            b.line((-2.54, j, 10.08), (-2.54, j + 1, 11.35), 0.062, STEEL)
        if j % 3:
            b.box(-2.61, j + 0.31, 7.66, 0.17, 0.36, 1.16, INK)
            b.box(-2.61, j + 0.31, 8.81, 0.18, 0.21, 0.24, INK)


def railway(city, d):
    b = city.at(d)
    b.box(0, 0, 7.12, 7.3, 116, 1.31, 0x45475B)
    b.face([(-3.65, -58, 7.12), (-3.65, 58, 7.12), (3.65, 58, 7.12), (3.65, -58, 7.12)], INK)
    for sign in (-1, 1):
        for y in (19, 35, 53):
            b.box(0, sign * y, -0.5, 3.1, 2.4, 7.95, 0x686878)
            b.box(0, sign * y, 6.45, 5.3, 4.21, 0.67, STEEL)
            for left in (-1, 1):
                b.line((-1.47, sign * y + left, 5.45), (-1.47, sign * y + left * 3.35, 7.06), 0.52, 0xA0A1AB)
            b.box(-1.56, sign * y, 1.1, 0.1, 2.48, 0.28, 0xF6D561)
        b.box(sign * 3.63, 0, 7.51, 0.24, 116, 1.1, 0xF1E8D9)
        b.box(sign * 3.72, 0, 7.45, 0.14, 116, 0.17, 0x5BA794)
        for j in range(4):
            b.box(sign * 3.764, 0, 7.8 + j * 0.22, 0.044, 116, 0.025, 0xBDAF9D)
        b.box(sign * 1.1, 0, 8.43, 0.14, 116, 0.14, 0xAAA6A2)
        # Upper conductors on open lattice gantries.
        b.line((sign * 0.42, -58, 12.68), (sign * 0.42, 58, 12.68), 0.052, 0x222735)
        for y in (-54, -33, -12, 9, 30, 51):
            x = sign * 2.67
            b.box(x, y, 8.4, 0.14, 0.15, 5.4, STEEL)
            b.line((x, y, 12.22), (0, y, 13.52), 0.078, STEEL)
            b.box(sign * 1.36, y, 13.52, 0.04 + 2.72, 0.15, 0.15, STEEL)
    for y in range(-56, 55, 4):
        b.box(-3.61, y, 7.04, 0.24, 0.16, 0.52, 0xAAA4A3)
        b.box(0, y, 6.89, 7.31, 0.13, 0.24, STEEL)
        b.line((-3.32, y, 7.04), (3.32, y + 4, 7.04), 0.085, 0x808592)
        b.box(-1.7, y, 6.81, 1.2, 0.36, 0.11, 0xFDF2BA)
    for y in (0, 15, -15):
        b.lettering(-3.809, y, 7.76, "渋 谷 駅", 0.724, 0x0E695A, 8.7)


def station_blocks(city):
    """Warm glass and a transit bay opposite the planted plaza."""
    for side in (-1, 1):
        for d in (95, 114, 213) if side > 0 else (93, 112, 133, 166, 189):
            b = city.at(d, side * (25 if d != 133 else 30))
            height = 17 + d % 17
            b.box(0, 0, -1, 18, 13, height + 1, 0x242941)
            b.panel((-9 * side, -6.6 * side), (9 * side, -6.6 * side), -0.24, 13, (d % 3) + 1)
            b.windows(-9.04, 0, 2, 12, height - 3, 5, 9, d)
            for level in range(14, height, 3):
                b.box(0, -6.54 * side, level, 16, 0.22, 1.4, (0xAE845F, 0x526984)[level % 2])
            if d % 2:
                b.box(-8.67, 0, height, 0.48, 12, 5, INK)
                b.front(-8.95, 0, height, 12, 5, 3, (0, 0.56, 0.83, 0.8))
            b.lamp(-4, -11 * side, 0.12, side)


def avenue_bus(city, d, left):
    """Parked Toei-style bus off the cycle line, facing the approach."""
    b = city.at(d, left)
    cream = 0xF6EAD5
    lime = 0x85D84C
    black = 0x182036
    b.box(0, 0, 0.42, 9.7, 2.46, 2.48, cream)
    b.box(0, 0, 1.36, 9.74, 2.5, 1.21, black)
    b.box(0, 0, 2.94, 6.52, 2.2, 0.31, 0xA8ACB4)
    b.box(0, 0, 2.85, 9.7, 2.48, 0.11, 0xFF9828)
    b.box(-4.89, 0, 0.58, 0.14, 2.42, 0.81, lime)
    b.box(-4.89, 0, 0.34, 0.17, 2.53, 0.21, INK)
    b.box(-4.9, 0, 2.58, 0.12, 2.22, 0.27, INK)
    b.glow(-5.03, 0.83, 2.61, 0.41, 0.19, 0xFFB44D)
    b.glow(-5.03, -0.11, 2.61, 1.26, 0.16, 0xADDFCC)
    b.box(-5, 0, 1.4, 0.08, 0.062, 1.14, 0xADB0AE)
    for side in (-1, 1):
        y = 1.27 * side
        b.glow(-5.08, side * 0.92, 0.77, 0.42, 0.21, PEARL)
        b.box(0, y, 2.43, 9.7, 0.088, 0.113, 0xF5E1A9)
        b.box(0, y + 0.06 * side, 1.02, 4.16, 0.048, 0.16, lime)
        b.line((-4.99, 0.72 * side, 1.41), (-4.99, 0.13 * side, 2.19), 0.038, 0x929EAF)
        b.line((-4.9, y, 2.48), (-5.03, y * 1.26, 2.61), 0.04, IVORY)
        b.box(-5.03, y * 1.26, 2.31, 0.12, 0.18, 0.32, STEEL)
        b.box(0, y, 0.46, 9.49, 0.08, 0.13, 0xF69321)
        b.box(-3.44, y, 1.02, 2.81, 0.08, 0.34, lime)
        b.box(3.6, y, 1.02, 2.42, 0.08, 0.34, lime)
        for x in (-3.1, 3.1):
            for size, c in ((0.54, INK), (0.34, 0xA3A7B6), (0.2, 0x2F3740), (0.107, PEARL)):
                off = y + side * (0.23 - size * 0.18)
                center = (x, off, 0.55)
                for j in range(12):
                    a = j * TAU / 12
                    t = (j - side) * TAU / 12
                    b.face(
                        [
                            center,
                            (x + size * math.cos(a), off, 0.55 + size * math.sin(a)),
                            (x + size * math.cos(t), off, 0.55 + size * math.sin(t)),
                        ],
                        c,
                    )
        for j in range(7):
            x = j * 1.32 - 4
            b.box(x, y, 1.43, 1.17, 0.028, 0.93, 0x536972 if j % 3 else 0x3A434A)
            b.box(x, y, 2.35, 1.13, 0.034, 0.052, 0xEAE8C4)
            if j % 3:
                b.box(x + 0.08, y + side * 0.017, 1.47, 0.41, 0.04, 0.46, INK)
                b.box(x + 0.09, y + side * 0.02, 1.93, 0.23, 0.04, 0.21, INK)
            if x < -0.9:
                b.box(x, y + side * 0.04, 1.09, 0.08, 0.065, 1.44, black)
    b.flat(0, 0, 0.025, 9.87, 2.63, 0x121728)


def signal(b, x, y, direction):
    """Bronze mast, street plate and hooded triple signal above the outer lane."""
    b.tube(x, y, 0.1, 0.13, 5.73, 0x574448, 0.086)
    b.line((x, y, 5.65), (x, y - 0.54 * direction, 6.19), 0.16, 0x574448)
    b.line((x, y - 0.54 * direction, 6.19), (x, y - 5.1 * direction, 6.19), 0.15, 0x574448)
    cx = y - 4.22 * direction
    b.box(x, cx, 5.39, 0.34, 2.15, 0.75, INK)
    for j, c in enumerate((0x20313D, 0x3F3842, 0x392937)):
        cy = cx + 0.68 * (j - 1)
        b.box(x - 0.25, cy, 5.51, 0.19, 0.52, 0.5, c)
        b.box(x - 0.35, cy, 6.02, 0.47, 0.67, 0.09, INK)
    b.box(x, y - 1.66 * direction, 5.78, 0.15, 2.69, 1, IVORY)
    b.lettering(x - 0.11, y - 1.66 * direction, 6, "渋谷駅", 0.57, 0x234E96, 2.18)
    b.box(x - 0.1, y - 1.66 * direction, 5.88, 0.018, 2.47, 0.044, 0x34539B)
    b.box(x - 0.1, y, 2.43, 0.51, 0.42, 0.84, INK)


def ramps(city):
    """Pair of covered stairs facing the open crossing."""
    for side in (-1, 1):
        b = city.at(745 + side * 24, -24)
        b.box(0, 0, 0.15, 4.15, 2.48, 1.09, 0x7D8490)
        for q in (-1, 1):
            for r in (-1, 1):
                b.box(q * 2, r * 1.17, 1.2, 0.14, 0.14, 1.64, STEEL)
            b.box(q * 2, 0, 2.1, 0.12, 2.36, 0.13, STEEL)
        b.box(0, 0, 2.81, 4.82, 2.87, 0.33, IVORY)
        b.box(-2.38, 0, 2.16, 0.16, 2.61, 0.62, 0x313647)
        b.box(-2.48, 0.73, 2.21, 0.07, 0.76, 0.54, 0xFFE064)
        b.box(-2.47, -0.49, 2.5, 0.09, 1.42, 0.12, IVORY)
        b.lamp(1, 2.67, 0.11, -1)
        blossom(b, 4, -0.71, 1.36, True)


def scramble(city):
    b = city.at(745)
    # Looking toward QFRONT: one broad diagonal, with a walk across each street.
    for angle, count, offset, width in (
        (0.78, 38, 0, 6.5),
        (0, 25, -15.1, 4.9),
        (0, 25, 15.1, 4.9),
        (math.pi / 2, 25, -15, 5.2),
        (math.pi / 2, 25, 15, 5.2),
    ):
        cs, sn = math.cos(angle), math.sin(angle)
        for i in range(count):
            a = (i - (count - 1) / 2) * 1.03
            b.flat(
                cs * a - sn * offset,
                sn * a + cs * offset,
                0.044,
                0.53,
                width,
                (0xF9F4ED, 0xDCE2EF, 0xF0EEF3, 0xE8E8F1)[i % 4],
                angle,
            )
    for side in (-1, 1):
        for q in (-1, 1):
            b.flat(23 * side, q * 9.2, 0.03, 6.9, 3.4, 0x954941)
            b.flat(19 * side, q * 9, 0.047, 0.48, 13.5, 0xF5EAE2)
            # Tactile paving branches out to two zebra mouths.
            b.flat(20 * side, q * 19.1, 0.16, 6.4, 0.42, 0xFFD852, 0.37 * q * side)
            b.flat(17.55 * side, q * 20.54, 0.16, 0.39, 4.36, 0xFFD852)
            for i in range(4):
                b.tube((17 + i) * side, 18.4 * q, 0.08, 0.1, 0.89, 0x454B5A)
                b.tube((17 + i) * side, 18.4 * q, 0.97, 0.1, 0.08, 0xFDE4AE)
    for side in (-1, 1):
        signal(b, 17.42, 18.06 * side, side)
        for sign in (-1, 1):
            # Side-street queues sit beyond the pedestrian path, backed by angled façades.
            b.flat(sign * 7.2, side * 29, 0.034, 0.11, 13.1, IVORY)
            b.flat(sign * 5, side * 22, 0.041, 9.33, 0.46, IVORY)
    avenue_bus(city, 720.5, -10.75)
    ramps(city)


def center_gate(b, x, y):
    """The white horns open around a suspended racing wheel at the shopping lane."""
    for sign in (-1, 1):
        edge = y + 5.2 * sign
        b.tube(x, edge, 0, 0.22, 5.39, 0x61666E)
        b.tube(x, edge, 2.2, 0.34, 1.36, 0x284A78)
        b.tube(x, edge, 2.2, 0.36, 0.17, CYAN)
        for j in range(3):
            b.tube(x, edge, 4.69 + j * 0.23, 0.48, 0.13, IVORY)
        for i in range(6):

            def horn(n, sign=sign, edge=edge):
                a = n * 0.22
                return x, edge - sign * 2.3 * (1 - math.cos(a)), 5.32 + 2.3 * math.sin(a)

            b.line(horn(i), horn(i + 1), 0.67, IVORY)
            if i % 2:
                _, u, z = horn(i)
                b.box(x - 0.38, u, z, 0.031, 0.26, 0.27, 0x394057)
                b.box(x, u - 0.29 * sign, z - 0.25, 0.33, 0.18, 0.16, PEARL)
        b.line(horn(6), (x, y + sign * 2.9, 5.72), 0.041, STEEL)
    b.box(x, y, 5.22, 0.48, 6.6, 1.03, 0x7C154B)
    b.lettering(x - 0.26, y, 5.48, "CENTER GAI", 0.57, PEARL, 5.8)
    b.box(x, y, 5.19, 0.56, 6.69, 0.086, ROSE)
    for i in range(16):

        def rim(j):
            a = j * TAU / 16
            return x, y + 1.15 * math.sin(a), 7.47 + 1.15 * math.cos(a)

        b.line(rim(i), rim(i + 1), 0.119, CYAN)
        if i % 2 == 0:
            b.line((x, y, 7.47), rim(i), 0.049, IVORY)


def qfront(city):
    """A scalloped café floor and two continuous screens behind a curved, braced curtain wall."""
    b = city.at(841, 19)
    b.box(5, 5, -1, 12, 17, 24.85, 0x1E2632)
    b.panel((2, -3.58), (12, -3.58), 0, 13, 0)
    b.panel((2, -3.57), (12, -3.57), 13, 24, 2)
    for i in range(9):
        b.box(2 + i * 1.22, -3.66, 0, 0.088, 0.14, 25.3, STEEL)
    b.box(7, -3.6, 7.32, 10.43, 0.27, 0.32, IVORY)
    b.box(7, -3.6, 24.74, 10.43, 0.27, 0.32, GOLD)

    # Outward normal faces down the approach and across the rider's left shoulder.
    def point(j, offset=0):
        a = 0.45 + (j / 18 - 0.5) * 0.71
        return 17 - (21 + offset) * math.cos(a), 7 - (21 + offset) * math.sin(a)

    for j in range(18):
        lo, hi = j / 18, (j + 1) / 18
        a, c = point(j), point(j + 1)
        b.panel(a, c, 0.06, 6.6, 0, (lo, 0.54, hi, 0.88))
        b.panel(a, c, 7.18, 14.22, crop=(lo, 0, hi, 1), mesh=city.screens)
        b.panel(a, c, 15.35, 20.63, 3, (lo * 0.82, 0.45, hi * 0.82, 0.831))
        for z in (3, 6.67, 14.27, 20.78):
            b.line((*point(j, 0.18), z), (*point(j + 1, 0.18), z), 0.24, 0x152332)
            b.line((*point(j, 0.3), z + 0.17), (*point(j + 1, 0.3), z + 0.17), 0.096, GOLD if z < 7 else CYAN)
        b.box(*point(j, 0.19), 0, 0.11, 0.12, 24.1, 0x6C7785)
        if j % 3 == 0:
            b.line((*point(j, 0.19), 0.11), (*point(j + 2, 0.19), 3.1), 0.212, IVORY)
        if j % 2:
            b.tube(*point(j, 0.2), 5.94, 0.077, 0.22, GOLD)
    b.box(-3.5, 4.67, 20.98, 2.51, 12.62, 3.11, 0x1D2333)
    b.lettering(-4.94, 4.67, 21.86, "QFRONT", 1.32, PEARL, 8.6)
    for i in range(19):
        b.box(-4.8, 10.86 - i * 0.68, 21.05, 0.067, 0.071, 2.96, STEEL)
    b.box(-3.6, 4.66, 24.07, 2.66, 12.83, 0.17, 0x869DAE)
    # A continuous return joins the curved frontage to its opaque flank.
    end = point(18)
    b.panel(end, (2, -3.63), 0, 20.83, 0)
    b.box(-1.82, 9.72, -0.42, 5.55, 7.5, 24.76, 0x252B38)
    b.box(-1.99, 9.58, 7.16, 5.6, 7.42, 0.2, 0x384B6B)
    # Narrow stepped return with an entrance at street level and continuous lit shelves.
    b.front(-4.73, 9.77, 0.11, 7.2, 6.48, 0, (0.07, 0.67, 0.55, 0.99))
    b.windows(-4.73, 9.77, 7.51, 7.13, 13.26, 5, 5, 2, warm=True)
    for j in range(6):
        b.box(-4.84, 9.77, 6.82 + j * 2.78, 0.23, 7.32, 0.23, 0x313D54)
        b.glow(-4.975, 9.77, 6.97 + j * 2.78, 7.1, 0.06, CYAN)
    for j in range(7):
        b.box(-4.88, 6.21 + 1.18 * j, 0.1, 0.15, 0.12, 20.8, STEEL)
    for i in range(6):
        x = -3.78 + i * 3.12
        b.box(x, 13.64, 0.16, 0.17, 0.16, 21.7, STEEL)
        b.panel((x + 3.06, 13.57), (x, 13.57), 0.16, 11.65, 3, (0.59, 0.1, 0.9, 0.81))
    # A second rank of low shops closes the pedestrian shopping lane.
    for x in (11, 24, 37):
        b.box(x, 26.67, -1, 11, 6, 15, 0x353E55)
        b.panel((x - 5.5, 23.64), (x + 5.5, 23.64), 0, 12, 3 if x == 24 else 2)
        b.box(x, 12.17, -1, 10, 4, 16, 0x253449)
        b.panel((x + 5, 14.21), (x - 5, 14.21), 0, 12, 1 if x == 24 else 0)
    b.box(39.6, 19, -1, 6, 13, 25, 0x253746)
    b.front(36.45, 19, 0, 12.94, 20, 1)
    b.box(-5.83, 18.67, 0.025, 13, 9.66, 0.061, 0x675961)
    center_gate(b, -4.52, 18.73)
    b.box(4.5, 31.3, -1, 19, 14, 27, 0x272D41)
    b.panel((-5, 24.21), (14, 24.21), 0.12, 19, 2)
    b.panel((-5, 24.21), (14, 24.21), 19, 25, 1, (0, 0.57, 0.87, 0.84))
    b.front(-5.08, 31.3, 0.1, 13.47, 23, 1)
    b.box(-5, 31.3, 24, 0.56, 13.7, 4.52, 0x2E3561)
    b.lettering(-5.38, 31.3, 25.4, "TOKYO", 1.48, PEARL, 9.7)
    b.lamp(-5.3, -5.32, 0.12, 1)


def street_corners(city):
    # Neon concentrates around the open junction. Let a few office floors stay dark.
    for d, left, span, h, tile in (
        (677, 24, 13, 23, 1),
        (693, 26, 17, 36, 3),
        (713, 30, 15, 26, 2),
        (686, -26, 18, 26, 3),
        (705, -31, 20, 36, 1),
        (720, -34, 15, 23, 0),
        (765, 32, 15, 27, 3),
        (771, -36, 18, 24, 1),
        (801, 29, 18, 35, 2),
        (804, -30, 19, 31, 0),
        (824, -28, 17, 31, 1),
        (846, -28, 15, 27, 3),
        (862, -25, 14, 36, 2),
        (866, 25, 15, 30, 1),
    ):
        b = city.at(d, left)
        side = 1 if left > 0 else -1
        b.box(0, 0, -1, 16, span, h + 1, 0x292C3C)
        b.front(-8.07, 0, 0.1, span, min(21, h - 4), tile)
        edge = side * (-span / 2 - 0.08)
        b.panel((-side * 8, edge), (side * 8, edge), 0.1, min(21, h - 4), (tile + 2) % 4)
        b.box(-7.97, 0, 3.61, 0.52, span + 0.42, 0.36, 0x654D4C)
        b.box(-8.26, 0, 3.54, 0.097, span + 0.51, 0.11, GOLD)
        b.box(-8.04, 0, h - 5, 0.63, span + 0.35, 5.48, 0x232239)
        if d in (765, 771, 846):
            hue = 0x3283B6 if d != 771 else 0x9F164D
            b.glow(-8.38, 0, h - 4.8, span, 5.16, hue)
            b.glow(-8.4, 0, h - 4.61, span - 0.47, 4.78, 0x171F3B)
            b.lettering(
                -8.46,
                0,
                h - 3.27,
                "渋谷" if d == 765 else "TOKYO" if d == 846 else "CROSSING",
                2.1,
                PEARL,
                span * 0.68 if d != 765 else 6.1,
            )
        elif tile in (1, 3) and d != 824:
            b.panel((-8.38, span * 0.5), (-8.38, -span * 0.5), h - 4.7, h + 0.25, mesh=city.screens)
        else:
            b.front(-8.41, 0, h - 4.81, span, 5, 1, (0, 0.56, 0.79, 0.84))
        for j in range(7):
            b.box(-8.47, (j - 3) * span / 7, h + 0.52, 0.34, 0.27, 0.25, PEARL)
        if h > 26:
            b.windows(-8.09, 0, 21, span, h - 26, 7, 2, d)
        if d in (765, 771, 804, 824, 846):
            # A deep corner light box and parallel glowing strips on the fascia.
            b.box(-8, edge, 3.4, 1.42, 1.47, 16, 0x382C3F)
            b.front(-8.75, edge, 3.71, 1.41, 15.25, 1, (0.01, 0.17, 0.19, 0.98))
            b.box(-8, edge, 19.34, 1.52, 1.56, 0.16, CYAN)
            if d in (765, 771):
                for i in range(4):
                    low = 5.1 + i * 3.68
                    b.box(-8.08, 0, low, 0.51, span - 2.3, 3.61, 0x2D3142)
                    b.windows(-8.39, 0, low + 0.12, span - 2.47, 2.58, 7, 1, i + 1, warm=i != 2)
                    b.glow(-8.48, 0, low + 2.81, span - 2.28, 0.12, (GOLD, CYAN, PEARL, ROSE)[i])
    for side in (-1, 1):
        b = city.at(745, side * 52)
        b.box(2, 0, -1, 32, 14, 28, 0x25324C)
        b.panel((-16 * side, -7.1 * side), (16 * side, -7.1 * side), 0, 19, 1 if side < 0 else 3)
        b.panel((-14 * side, -7.12 * side), (14 * side, -7.12 * side), 20, 26.67, mesh=city.screens)
        for z in (3.34, 19.44, 26.96):
            b.box(0, -7.2 * side, z, 32, 0.43, 0.25, PEARL)
    for d in (697, 712, 795, 812, 858):
        for side in (-1, 1):
            b = city.at(d, side * (22.5 if d == 712 else 14.8))
            if d != 812 or side != 1:
                b.lamp(0, 0, 0.14, side)
            if d in (697, 712, 795, 858) and (side < 0 or d != 795):
                blossom(b, 1.6, 1.14 * side, 1.22, True)


def scenery(k):
    city = City(k)
    side_blocks(city)
    station_blocks(city)
    station(city)
    railway(city, 155)
    railway(city, 782)
    street_corners(city)
    qfront(city)
    scramble(city)
    fork(city)
    tower(city)
    ascent(city)
    return {"efforts": 0}


def fork(city):
    """Bunkamura-dōri peels to the left. Keep the ascending race lane continuous."""
    b = city.at(1476)

    def street(u, v, up=0):
        return u, 5.42 + u * 0.666 + v, 0.168 + u * 0.016 + up

    def strip(u0, u1, v0, v1, tint, up=0):
        b.face([street(u, v, up) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], tint)

    strip(8.8, 101, -5.72, 5.72, 0x39384A)
    for side in [-1, 1]:
        strip(8.8, 101, side * 5.46, side * 5.46 + 0.14, IVORY, 0.025)
        for j in range(10, 89, 6):
            strip(j, j + 2.76, side * 2.76, side * 2.76 + 0.12, 0xB1B8C4, 0.022)
    strip(18, 100, -0.08, 0.08, 0xDD9045, 0.027)
    # Rake the zebra across the mouth of the fork, without marking the riding line.
    for j in range(11):
        v = -5.02 + j * 0.95
        strip(17, 21, v, v + 0.42, IVORY, 0.033)
    for j in range(22):
        y = -11.2 + j * 0.964
        b.face(
            [(x, y + v, 0.036 + 0.016 * x) for x, v in ((12, 0), (16.4, 0), (16.4, 0.49), (12, 0.49))], 0xE6EDF2
        )
    b.flat(8.1, 0, 0.171, 0.36, 22.6, IVORY)
    for j, (u, v, w, h, tile) in enumerate(
        (
            (6, 28, 14, 19, 0),
            (20, 38, 15, 27, 3),
            (34, 49, 15, 22, 1),
            (50, 59, 15, 33, 2),
            (68, 74, 19, 39, 3),
            (91, 65, 15, 28, 0),
        )
    ):
        b.box(u, v, -1, w, 13, h + 1, 0x2F354B)
        b.front(u - w / 2 - 0.07, v - 0.03, 0, 12.96, 18, tile)
        b.panel((u - w / 2, v - 6.58), (u + w / 2, v - 6.58), 0.15, 17.9, (tile + 1) % 4)
        b.box(u, v - 6.6, 3.42, w + 0.2, 0.82, 0.38, INK)
        b.box(u, v - 7.04, 3.53, w, 0.13, 0.14, GOLD)
        if h > 22:
            b.windows(u - w / 2 - 0.09, v, 18.52, 12.73, h - 19, 5, 4, j)
            b.front(u - w / 2 - 0.12, v - 5, 6.1, 2.26, h - 7, 1, (0.01, 0.22, 0.188, 0.98))
            for k in range(19, h - 1, 3):
                b.box(u, v - 6.61, k, w, 0.24, 1.04, 0x82A4CA if k % 2 else 0x35394A)
    for i, (d, y) in enumerate(((1442, 27), (1460, 23), (1550, 24), (1568, 26))):
        b = city.at(d, y)
        b.box(0, 0, -1, 18, 17, 31, 0x2E3142)
        b.front(-9.06, 0, 0, 17, 21, (i + 1) % 4)
        b.panel((-9, -8.6), (9, -8.6), 0, 21, (i + 2) % 4)
        b.windows(-9.08, 0, 21.44, 17, 8, 6, 3, i)
        b.box(0, -8.55, 23.43, 16, 0.31, 1.74, STEEL)
        b.lamp(-8.8, -10.05, 0.13, 1)
    b = city.at(1506)
    for side in (-1, 1):
        signal(b, 0, 16.53 * side, side)
        b.glow(-0.406, 12.31 * side + 0.68, 5.53, 0.44, 0.43, GREEN)
    for j in range(5):
        b.tube(3 + j * 1.2, 12.9, 0, 0.12, 1.1, INK)
        b.tube(3 + j * 1.2, 12.9, 1.1, 0.12, 0.11, GOLD)


def tower(city):
    """The bright ring sits high on a curved, gridded metal façade."""
    b = city.at(1525, 19.6)
    # A lower street wing carries the projecting stair landing into the drum.
    b.box(10.8, 2, -0.88, 13, 19, 23.1, 0xAAB0C2)
    b.panel((4.3, -7.54), (17.3, -7.54), 0.15, 13.74, 0)
    b.panel((4.3, -7.54), (17.3, -7.54), 14.1, 21.6, 3, (0.03, 0.22, 0.78, 0.65))
    b.front(4.19, 8.38, 0.55, 6.1, 19, 1, (0, 0, 0.33, 1))
    b.box(8.72, 3.36, 22.21, 11.81, 13.64, 2.63, 0x464C60)
    b.box(10.7, -7.46, 4.47, 13.66, 0.85, 0.41, INK)
    for x in range(5, 18, 2):
        b.box(x, -7.75, 0, 0.22, 0.28, 22.09, IVORY)
    # The podium and lower-level glazing are inset from the external skin.
    b.tube(0, 0, -0.61, 6.87, 5.56, INK, sides=36)
    b.tube(0, 0, 4.7, 7.42, 15.14, 0xCCD5DE, sides=48)
    b.tube(0, 0, 19.79, 7.5, 5.4, 0x929AAF, sides=48)
    b.tube(0, 0, 25.17, 7.62, 0.22, INK, sides=48)
    b.tube(0, 0, 25.4, 6.64, 0.44, 0x44495E, sides=32)

    def arc(angle, radius):
        return -math.cos(angle) * radius, -math.sin(angle) * radius

    for i in range(30):
        t = 0.405 + (i - 15) * 0.132
        a = arc(t, 6.96)
        c = arc(t + 0.132, 6.96)
        b.panel(a, c, 0.13, 4.38, 0, ((i % 12) / 12, 0.61, (i % 12 + 1) / 12, 0.86))
        b.box(*arc(t, 7.02), 0.11, 0.14, 0.12, 4.46, IVORY, t)
        b.box(*arc(t, 7.46), 4.83, 0.067, 0.049, 14.82, 0x555D6F, t)
        for z, shade in ((4.51, GOLD), (19.59, PEARL), (25.24, ROSE)):
            b.luminous(
                [(*arc(u, 7.65), h) for u, h in ((t, z), (t + 0.132, z), (t + 0.132, z + 0.125), (t, z + 0.125))],
                shade,
            )
        if i % 2:
            b.box(*arc(t, 7.14), 3.86, 0.19, 0.27, 0.39, GOLD, t)
    for j in range(15):
        b.tube(0, 0, 5.02 + j * 0.979, 7.465, 0.065, 0x636E80, sides=48)
    for i in range(16):
        lo, hi = i / 16, (i + 1) / 16
        x, y = arc(-0.626 + lo * 2.06, 7.58)
        u, v = arc(-0.626 + hi * 2.06, 7.58)
        b.panel((x, y), (u, v), 20, 25.14, crop=(0.04 + lo * 0.92, 0.185, 0.04 + hi * 0.92, 0.883), mesh=city.logo)
    # Narrow paired openings step up from the entrance.
    for i in range(5):
        z = 6.55 + i * 2.43
        for a in (0.31, 0.5):
            b.box(*arc(a, 7.49), z, 0.26, 1.12, 0.84, INK, a)
            b.box(*arc(a, 7.49), z - 0.105, 0.34, 1.18, 0.12, IVORY, a)
        b.box(*arc(0.405, 7.47), z + 0.84, 0.28, 0.71, 0.96, INK, 0.405)
    for i in range(12):
        x = -12.65 + i * 0.44
        b.box(x, 2.47, -0.35, 0.49, 3.07, 0.74 + i * 0.193, 0x9095A3)
        b.glow(x - 0.26, 2.47, 0.338 + i * 0.193, 3.06, 0.06, 0xFFCE92)
        if i % 3 == 0:
            for side in (-1, 1):
                b.box(x, 2.47 + 1.42 * side, 0.38 + i * 0.193, 0.093, 0.1, 0.97, IVORY)
    for side in (-1, 1):
        y = 2.47 + 1.42 * side
        b.line((-12.64, y, 1.34), (-7.23, y, 3.71), 0.116, IVORY)
    b.box(-7.04, 2.47, 2.34, 1.41, 3.28, 0.19, STEEL)
    b.box(-7.38, -1, 4.09, 1.66, 10.39, 0.42, INK)
    b.glow(-8.27, -1, 4.16, 10.39, 0.24, PEARL)
    b.box(-7.07, -2.38, 2.82, 1.23, 5.79, 1.31, 0x752047)
    b.lettering(-7.8, -2.38, 3.08, "SHIBUYA", 0.74, PEARL, 5.2)
    for j in range(5):
        b.box(-7.63, -4.99 + j * 1.3, 0.1, 0.13, 0.12, 2.77, STEEL)
    # Potted street trees mark the transition from the intersection to the shops.
    for x, y in ((-14.7, 0.9), (-5.05, -6.74), (5.4, 11)):
        b.box(x, y, -0.36, 2.08, 2, 0.73, 0x534656)
        blossom(b, x, y, 1.01, True)


def hyakkendana(b):
    """Double lintel and individual glass character boxes above the side lane."""
    red = 0xC72331
    blue = 0x112F64
    for side in (-1, 1):
        y = 5.98 * side
        b.tube(0, y, -0.28, 0.43, 8.2, red, sides=12)
        b.tube(0, y, -0.17, 0.54, 1.62, INK, sides=12)
        for z in (1.43, 1.86, 4.72, 5.03):
            b.tube(0, y, z, 0.455, 0.14, IVORY, sides=12)
        b.box(0, y, 7.63, 1, 1.23, 0.39, INK)
        b.glow(-0.44, y, 2.04, 0.155, 2.62, 0xEB3931)
        for j in range(4):
            b.box(1.22 + j * 0.94, y, 0.11, 0.14, 0.14, 0.93, STEEL)
        b.box(2.6, y, 0.96, 3.26, 0.14, 0.13, GOLD)
    for z in (5.27, 7.41):
        b.box(0, 0, z, 0.75, 14.53, 0.58, red)
        b.glow(-0.393, 0, z + 0.09, 14.49, 0.426, 0xE83231)
        b.box(0, 0, z + 0.57, 0.89, 14.67, 0.097, INK)
    b.box(0, 0, 5.91, 0.54, 11.97, 1.49, blue)
    b.box(0, 0, 8.015, 0.84, 14.56, 0.29, INK)
    b.lettering(-0.415, 0, 5.36, "HYAKKENDANA", 0.336, PEARL, 6.98)
    for i, ch in enumerate("道玄坂百軒店"):
        y = 4.8 - i * 1.92
        b.box(-0.34, y, 5.83, 0.22, 1.78, 1.65, IVORY)
        b.glow(-0.48, y, 5.94, 1.63, 1.44, blue)
        b.lettering(-0.53, y, 6.112, ch, 1.11, PEARL, 1.46)
        b.box(-0.37, y, 5.15, 0.21, 0.29, 0.127, PEARL)
        b.glow(-0.502, y, 5.15, 0.27, 0.112, 0xFFF2A8)
    # Open alley, railings and the narrower buildings visible through the portal.
    b.flat(7.55, 0, 0.181, 25, 10.92, 0x524358)
    for side in (-1, 1):
        b.flat(7.41, 5.11 * side, 0.191, 22, 0.14, IVORY)
        if side < 0:
            continue
        for i in range(3):
            x = 9 + i * 8.11
            b.box(x, side * 8.58, -0.32, 8.21, 5.46, 19 + i * 4, 0x26283F)
            b.panel((x - side * 4, side * 5.78), (x + side * 4, side * 5.78), 0.19, 13, (i + side) % 4)
            b.front(x - 4.3, side * 5.95, 2.08, 0.95, 8.24, 1, (0.02, 0.17, 0.16, 0.91))
    b.box(32, 0, -1, 12, 11, 24, 0x343344)
    b.front(25.97, 0, 0.16, 11, 16, 2)
    b.panel((26, -5.57), (38, -5.57), 0.12, 19, 3)
    b.windows(25.95, 0, 16.35, 10.9, 6.1, 4, 2, 4)


def izakaya(b, rack):
    """Lantern shelves, ribbed paper shades and a split hanging curtain."""
    timber = 0x623627
    b.box(4, 0, -0.44, 8, 7.34, 13, 0x54282D)
    b.box(0.36, 0, 0.1, 0.84, 7, 3.9, timber)
    for side in (-1, 1):
        b.panel((4 + 4 * side, 3.73 * side), (4 - 4 * side, 3.73 * side), 0.15, 12.4, 2 if rack else 0)
        b.box(4, 3.79 * side, 3.81, 8, 0.62, 0.31, INK)
        b.box(4, 4.1 * side, 3.93, 7.8, 0.075, 0.091, ROSE)
        for i in range(7):
            b.box(0.69 + i * 1.1, 3.8 * side, 0.13, 0.061, 0.11, 3.57, timber)
    b.box(0.03, 0, 3.78, 2.03, 7.82, 0.39, INK)
    b.glow(-1.03, 0, 3.87, 7.62, 0.076, GOLD)
    b.front(-0.04, 0, 4.26, 7.14, 7.92, 3 if rack else 2, (0.08, 0.33, 0.74, 0.98))
    for j in range(11):
        b.box(0.1, 3.49 - j * 0.7, 4.16, 0.46, 0.081, 8.44, 0x3D292F)
    b.box(0.14, 0, 12.22, 0.61, 7.67, 0.27, INK)
    b.glow(-0.194, 0, 12.24, 7.5, 0.18, 0xF7CC8B)
    for side in (-1, 1):
        b.box(-0.14, side * 3.52, 0, 0.37, 0.32, 3.88, 0x3B2529)
        b.box(-0.34, side * 3.53, 0, 0.47, 0.42, 0.34, 0x8C705C)
    if rack:
        for row in range(3):
            level = 0.43 + row * 1.04
            b.box(-0.41, 0, level - 0.13, 0.72, 6.8, 0.135, 0x62392B)
            for j in range(5):
                y = 2.64 - j * 1.32
                b.tube(-0.48, y, level, 0.21, 0.91, INK)
                for i in range(6):
                    r1 = 0.21 + 0.205 * math.sin(i * math.pi / 6)
                    r2 = 0.21 + 0.205 * math.sin((i + 1) * math.pi / 6)
                    tint = 0xFFCB88 if i % 2 else 0xFFE1A9
                    b.city.lights.tube(
                        b.at(-0.48, y, level + 0.088 + 0.12 * i), r1, r2, 0.119, rgb(tint), rgb(tint), 9
                    )
                b.box(-0.91, y, level + 0.23, 0.061, 0.14, 0.43, 0x623427)
    else:
        b.glow(-0.18, 0, 0.15, 6.5, 2.47, 0xFEAA5B)
        for i in range(15):
            b.box(-0.27, 3.24 - i * 0.46, 0.14, 0.12, 0.064, 2.58, timber)
        for j in range(7):
            y = 2.8 - j * 0.936
            b.box(-0.38, y, 1.78 + 0.063 * (j % 3), 0.055, 0.88, 1.02, 0x304968)
            b.lettering(-0.428, y, 2.08, "SHIBUYA"[j], 0.422, IVORY, 0.47)
        for i in (-1, 1):
            b.box(-1.07, 2.66 * i, 0.14, 0.75, 1.47, 0.37, 0x68402F)
            b.box(-1.07, 2.66 * i, 0.518, 0.84, 1.51, 0.066, GOLD)


def ascent(city):
    hyakkendana(city.at(2679, 20.06))
    izakaya(city.at(2665, 25.94), False)
    izakaya(city.at(2665, 33.54), True)
    izakaya(city.at(2690, 17.54), True)
    izakaya(city.at(2659, -17.7), True)
    for i, (d, y, w, tile) in enumerate(
        (
            (2625, 27, 19, 1),
            (2642, 27, 14, 3),
            (2655, 43.5, 14, 2),
            (2672, 45, 16, 1),
            (2689, 42, 17, 3),
            (2708, 29, 17, 2),
            (2725, 27, 16, 1),
        )
    ):
        b = city.at(d, y)
        h = 24 + i % 3 * 4
        b.box(0, 0, -1, w, 16, h + 1, 0x292B3C)
        b.panel((-w / 2, -8.06), (w / 2, -8.06), 0, 19, tile)
        b.front(-w / 2 - 0.06, 0, 0, 15.95, 19, (tile + 2) % 4)
        b.windows(-w / 2 - 0.12, 0, 19.13, 15.95, h - 19, 5, 3, i)
        b.box(-w * 0.4, -9.31, 4.15, 0.66, 2.8, 15, INK)
        b.front(-w * 0.4 - 0.35, -9.31, 4.28, 2.66, 14.77, 1, (0.007, 0.22, 0.19, 0.96))
        b.box(-w * 0.4, -9.31, 19.15, 0.73, 2.81, 0.34, CYAN)
        for level in range(21, h, 3):
            b.box(0, -8.21, level, w - 0.48, 0.41, 1.06, 0x627D9A)
    # Independent posts, small street trees lit from below and pairs of hanging banners.
    for side in (-1, 1):
        for d in (2610, 2634, 2652, 2676, 2708, 2726):
            if (side < 0 and d == 2652) or (side > 0 and d == 2676):
                continue
            b = city.at(d, 13.26 * side)
            b.lamp(0, 0, 0.16, side)
            b.box(0, 0.64 * side, 3.67, 0.09, 1.67, 0.084, INK)
            b.box(0, 0.79 * side, 1.98, 0.046, 0.89, 1.69, 0x225086)
            b.lettering(-0.046, 0.79 * side, 2.55, "渋", 0.55, PEARL, 0.71)
            if d in (2634, 2708) or (d == 2676 and side < 0):
                b.box(2.46, 1.29 * side, -0.1, 3.45, 1.34, 0.55, 0x4E3A3E)
                blossom(b, 2.46, 1.29 * side, 1.32, True)
                for j in range(10):
                    b.city.lights.tube(
                        b.at(2.46, 1.29 * side, 0.52 + j * 0.183),
                        0.25,
                        0.25,
                        0.041,
                        rgb(0xFFC97E),
                        rgb(0xF29C60),
                        7,
                    )


THEME = {
    "rain": 0.6,
    "wet": 0.93,
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 12,
    "land": {"mid": 0x333544},
    "sky": [0x373B63, 0x222E59, 0x172448, 0x0B152B, 0x091025],
    "haze": 0x343655,
    "light": [0xBCCAFF, 1.15],
    "fill": [0xE0E7FF, 0x997793],
    "sun_altitude": 0.32,
    "sun_azimuth": 0.8,
}
