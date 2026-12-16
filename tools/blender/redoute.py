"""The Amblève valley road and the painted Côte de La Redoute above Remouchamps."""

import bisect
import math

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 132),
    (820, 137),
    (1700, 130),
    (3290, 150),
    (4430, 139),
    (5430, 147),
    (6610, 135),
    (8120, 154),
    (9640, 142),
    (11180, 147),
    (11640, 154),
    (12000, 163),
    (12250, 184),
    (12570, 222),
    (12900, 265),
    (13180, 294),
    (13390, 310),
    (13700, 326),
    (14300, 318),
    (15000, 324),
    (15560, 331),
    (16000, 327),
)


def elevation(d):
    i = max(0, min(len(PROFILE) - 2, bisect.bisect_right(PROFILE, (d, math.inf)) - 1))
    (a, z), (b, w) = PROFILE[i : i + 2]
    return z + (w - z) * max(0, min(1, (d - a) / (b - a)))


def heading(d):
    straight = smooth(11950, 12300, d) * (1 - smooth(13000, 13390, d))
    return (1 - straight) * (0.27 * math.sin(d / 340) + 0.24 * math.sin(d / 850) + 0.12 * math.sin(d / 123))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        z = elevation(d)
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (elevation(d + bc.STEP) - z) / bc.STEP,
            }
        )
        mid = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(mid)
        y += bc.STEP * math.sin(mid)
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def shoulder(d):
    return 3.63 - 0.74 * smooth(11200, 11800, d)


def road(r, st, length, col, bc):
    asphalt = bc.Builder("ArdennesAsphalt", "terrain")
    asphalt.uvs = []
    asphalt.colours = []
    for i in range(len(r.s) - 1):
        points = []
        tex = []
        for j, s in ((i, -1), (i + 1, -1), (i + 1, 1), (i, 1)):
            d = r.s[j]["d"]
            points.append(r.at(j, s * shoulder(d), 0.08))
            tex.append((s * 0.43, d / 13))
        picture(asphalt, points, tex)
    asphalt.build(col)


def channel(d):
    return -399 - 48 * math.sin(d / 189) - 15 * math.cos(d / 69)


def ground(d, v):
    z = elevation(d)
    a = abs(v)
    far = math.sin(d / 290 + v / 104) * 17 + math.cos(d / 510 - v / 201) * 12
    hills = smooth(48, 330, a) * (45 + far) + smooth(380, 780, a) * (48 + far)
    bench = smooth(8, 170, a) * (3 + math.sin(d / 132) * 3)
    level = z - 0.245 + bench + hills
    if v > 0:
        return level
    # A level bench behind the shoulder holds the pasture and the summit turnout.
    # Start the gorge beyond the fence instead of cutting away its foot.
    valley = math.exp(-(((v + 260) / 136) ** 2))
    level -= valley * smooth(36, 225, a) * (z - 118 + 41)
    floor = 123 + 4 * math.sin(d / 260) + 1.8 * math.sin(d / 84)
    slope = 1 - math.exp(-max(0, a - 8.54) / 142)
    outer = smooth(462, 735, a) * (139 + 37 * math.sin(d / 340) + 19 * math.cos(d / 116))
    shaped = z - 0.245 - (z - floor) * slope + outer
    # A wooded spur above the water breaks the view down the hillside.
    shaped += smooth(26, 114, a) * (1 - smooth(164, 311, a)) * (93 + 21 * math.sin(d / 67) + 9 * math.sin(d / 28))
    shaped += (120 - shaped) * (1 - smooth(22, 66, abs(channel(d) - v)))
    return level + (shaped - level) * smooth(14600, 15100, d)


def land(r, col, theme, bc):
    strip = bc.Builder("AmbleveSlopes", "terrain")
    strip.colours = []

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return ground(p["d"], v)

    offsets = (5, 8, 8.54, 27, 55, 90, 143, 192, 236, 291, 334, 368, 411, 457, 540, 820, 1200)
    last = None
    # Continue the opposing bank beyond the 200 m runout so its end never shows at the crest.
    end = 3 * ((len(r.s) - 1) // 3)
    for sample in range(0, end + 64, 3):
        i = min(sample, end)
        extra = max(0, sample - end) * 16
        d = r.s[i]["d"] + extra
        line = []
        for side in (-1, 1):
            bank = []
            for a in offsets if side < 0 else offsets[:8] + offsets[12:]:
                v = a * side
                light = math.sin(d / 98 + v / 74) + math.sin(v / 45 - d / 245)
                tone = 0x87AB58 if light > 0.4 else 0x78A157 if light > -0.5 else 0x649347
                if a > 330:
                    tone = 0x587A67 if light > 0 else 0x537553
                if 5400 < d < 5540 and -90 < v < -16:
                    tone = 0xCFB764
                if a == 5:
                    tone = 0x878469 if d < 430 else 0x7F974F
                x, y, _ = r.at(i, v)
                if extra:
                    x += extra * math.cos(r.s[i]["h"])
                    y += extra * math.sin(r.s[i]["h"])
                bank.append(((x, y, ground(d, v)), lin(tone)))
            line.extend(reversed(bank) if side < 0 else bank)
        if last:
            for j in range(len(line) - 1):
                vertices = (last[j], line[j], line[j + 1], last[j + 1])
                strip.quad(*[p for p, c in vertices])
                strip.colours.extend(c for p, c in vertices)
        last = line
    # Follow the same four-metre samples as the asphalt up the changes of gradient.
    # The pale gutters turn down into the grass and become pavements in town.
    for i in range(len(r.s) - 1):
        for side in (-1, 1):
            town = r.s[i]["d"] < 431
            for w0, w1, z0, z1, tone in (
                (0, 0.26, 0.08, 0.115, 0xC0BEB1),
                (0.26, 1.48, 0.115, 0.1 if town else -0.285, 0xA8A49C if town else 0x918D67),
            ):
                edge = [
                    r.at(j, side * (shoulder(r.s[j]["d"]) + w), z)
                    for j, w, z in ((i, w0, z0), (i + 1, w0, z0), (i + 1, w1, z1), (i, w1, z1))
                ]
                strip.quad(*(edge if side > 0 else edge[::-1]))
                strip.colours.extend([lin(tone)] * 4)
    return strip.build(col), height


def tile(mesh, points, index, cols, rows):
    u = index % cols / cols
    v = 1 - (index // cols + 1) / rows
    picture(
        mesh,
        points,
        (
            (u + 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 1 / rows - 0.002),
            (u + 0.002, v + 1 / rows - 0.002),
        ),
    )


def facade(mesh, at, v, w, h, index, cols=2, rows=2):
    tile(mesh, [at(x, v, z) for x, z in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))], index, cols, rows)


# Shared local coordinates. U follows the lane, V points left and W points up.
STONE = 0xB5AC98
SLATE = 0x455566
MILK = 0xF3EADB
INK = 0x29363B
GLASS = 0x385664
RED = 0xC94A36
IRON = 0x8D9C9B
GOLD = 0xFFCA2F


class Lot:
    """A rigid roadside object and its local frame in metres."""

    def __init__(self, k, art, d, v=0):
        self.at, self.h = site(k, d, v)
        self.art = art

    def block(self, tint, u, v, z, w, b, h):
        self.art.box(self.at(u, v, z), (w, b, h), self.h, lin(tint))

    def face(self, tint, *points):
        vertices = tuple(self.at(*p) for p in points)
        self.art.face(vertices, (lin(tint),) * len(vertices))

    def bar(self, tint, start, end, wide):
        beam(self.art, self.at(*start), self.at(*end), wide, lin(tint))

    def spoke(self, tint, u, v, z, r, thick=0, sides=16, front=False):
        """Wheel or dial. Leave the centre open when a rim width is given."""

        def pos(i, radius):
            a = i * math.tau / sides
            x = math.cos(a) * radius
            y = math.sin(a) * radius
            return (u, v - x, z + y) if front else (u - x, v, z + y)

        if thick:
            for i in range(sides):
                self.face(tint, pos(i, r), pos(i + 1, r), pos(i + 1, r - thick), pos(i, r - thick))
        else:
            self.face(tint, *(pos(i, r) for i in range(sides)))

    def bike(self, u, v, z, tint):
        for s in (-1, 1):
            x = u + s * 0.531
            self.spoke(0x1B2226, x, v, z + 0.356, 0.355, 0.043)
            self.spoke(IRON, x, v, z + 0.356, 0.31, 0.013)
            for i in range(4):
                a = i * math.pi / 4
                dx = 0.31 * math.cos(a)
                dy = 0.31 * math.sin(a)
                self.bar(IRON, (x - dx, v, z + 0.356 - dy), (x + dx, v, z + 0.356 + dy), 0.008)
        a, b, c, d, e = [
            (u + x, v + 0.03, z + y)
            for x, y in ((-0.53, 0.35), (-0.282, 0.812), (0.173, 0.775), (0.53, 0.35), (0.05, 0.298))
        ]
        for x, y in ((a, b), (b, c), (c, d), (d, e), (e, b), (e, c)):
            self.bar(tint, x, y, 0.046)
        self.bar(INK, c, (u + 0.21, v + 0.03, z + 0.99), 0.036)
        self.block(INK, u + 0.229, v + 0.03, z + 0.983, 0.23, 0.12, 0.037)
        self.bar(INK, b, (u - 0.49, v + 0.03, z + 0.876), 0.051)
        self.block(INK, u - 0.49, v + 0.03, z + 0.865, 0.07, 0.34, 0.06)
        self.spoke(INK, u + 0.05, v + 0.077, z + 0.298, 0.082, 0.017, 10)


def remouchamps(k, art, walls, signs):
    # Leave views through to the clock tower, cycling museum and railway.
    for side in (-1, 1):
        for d in range(-24, 428, 15):
            if 66 <= d <= 136 or 240 <= d <= 277:
                continue
            w = k.rng.uniform(9, 13)
            z = k.rng.uniform(4.6, 6.8)
            f = Lot(k, art, d, side * k.rng.uniform(9, 11.2))
            f.block(k.rng.choice((STONE, 0xC49377, MILK)), 0, 0, -0.5, w, 7, z + 0.5)
            facade(walls, f.at, -side * 3.52, w, z, 2)
            for y in (-1.45, 1.45):
                f.block(0xDFD4BB, -w / 2, y, 1.47, 0.095, 1.39, 1.98)
                f.block(GLASS, -w / 2 - 0.061, y, 1.62, 0.042, 1.06, 1.68)
            f.art.roof(
                f.at(0, 0, z),
                w + 0.15,
                7.25,
                k.rng.uniform(2.7, 4),
                f.h,
                lin(k.rng.choice((SLATE, 0x8B5645, 0x4A5259))),
            )
            f.block(0x80645C, w * 0.31, 0, z + 1.99, 0.67, 0.7, 2.23)
    for d, v, w, z, facade_colour in (
        (71, -10, 10, 5.32, MILK),
        (88, -10, 12, 6.13, 0xAF5A41),
        (104, -12, 14, 5.54, STONE),
        (124, -9.7, 11, 6.23, 0xDAB380),
        (76, 10.43, 11, 5.48, STONE),
    ):
        side = 1 if v > 0 else -1
        f = Lot(k, art, d, v)
        ivory = 0xFAE8C9
        f.block(facade_colour, 0, 0, -0.45, w, 7, z + 0.45)
        f.block(0x81786D, 0, 0, -0.18, w + 0.12, 7.16, 0.69)
        f.block(ivory, 0, 0, 2.99, w + 0.13, 7.18, 0.153)
        f.block(0x434D50, 0, 0, z - 0.21, w + 0.57, 7.46, 0.24)
        f.art.roof(f.at(0, 0, z), w, 7, 2.65, f.h, lin(SLATE))
        f.block(0xB67D58, 2.69, 0, z + 1.41, 0.74, 0.83, 2.08)
        f.block(SLATE, 2.69, 0, z + 3.43, 0.94, 1.03, 0.21)
        for x in (-0.376 * w, -0.193 * w, 0, 0.193 * w, 0.376 * w):
            for up in (0.85, 3.47):
                if x == 0 and up < 1:
                    continue
                f.block(ivory, x, -side * 3.55, up, 1.39, 0.16, 1.94)
                f.block(GLASS, x, -side * 3.65, up + 0.15, 1.09, 0.063, 1.63)
                f.block(MILK, x, -side * 3.697, up + 0.11, 0.055, 0.06, 1.74)
                f.block(MILK, x, -side * 3.698, up + 1.19, 1.16, 0.06, 0.06)
                f.block(0xCAC3AF, x, -side * 3.648, up - 0.054, 1.63, 0.42, 0.121)
                if up < 1:
                    f.block(0x5D7638, x, -side * 3.8, up + 0.08, 1.39, 0.287, 0.173)
                    for offset in (-0.43, 0, 0.44):
                        f.block(
                            k.rng.choice((0xFF6242, 0xFFDF68, 0xDC477D)),
                            x + offset,
                            -side * 3.8,
                            up + 0.22,
                            0.33,
                            0.3,
                            0.164,
                        )
        f.block(ivory, 0, -side * 3.57, 0.08, 1.68, 0.32, 2.76)
        f.block(0x276960, 0, -side * 3.76, 0.16, 1.39, 0.12, 2.53)
        for du in (-0.28, 0.28):
            f.block(GLASS, du, -side * 3.85, 1.32, 0.51, 0.06, 1.16)
        f.block(STONE, 0, -side * 3.95, 0.071, 1.95, 0.85, 0.114)
        if d == 88:
            # Clipped front gable, paired pale corner quoins and iron-glass canopy.
            f.face(0xBD6043, (-3.22, 3.55, z), (3.22, 3.55, z), (1.86, 3.55, z + 2.52), (-1.86, 3.55, z + 2.52))
            for s in (-1, 1):
                f.bar(MILK, (s * 3.26, 3.66, z), (s * 1.86, 3.66, z + 2.54), 0.17)
                f.block(ivory, s * 5.88, 3.55, 0.46, 0.27, 0.28, 5.46)
                f.block(MILK, s * 0.78, 3.59, z + 0.19, 0.93, 0.18, 1.58)
                f.block(INK, s * 0.78, 3.73, z + 0.28, 0.702, 0.13, 1.31)
            f.block(SLATE, 0, 3.62, z + 2.47, 4.11, 0.56, 0.21)
            for s in (-1, 1):
                f.face(0x9F513B, (s * 3.21, 3.54, z), (s * 1.86, 3.54, z + 2.55), (s * 1.86, 0, z + 2.55))
                f.bar(SLATE, (s * 1.86, 3.54, z + 2.55), (s * 1.86, 0, z + 2.55), 0.19)
            f.block(0x577670, 0, 4.37, 2.66, 8.51, 1.65, 0.08)
            for x in (-4.2, -2.1, 0, 2.1, 4.2):
                f.bar(INK, (x, 3.62, 2.71), (x, 5.22, 2.71), 0.094)
                if abs(x) > 3:
                    f.bar(INK, (x, 3.6, 1.86), (x, 5.11, 2.66), 0.065)
                    f.block(INK, x, 5.17, -0.19, 0.096, 0.11, 2.89)
            f.block(0x183D47, 0, 5.19, 2.31, 8.48, 0.143, 0.385)
            f.block(GOLD, 0, 5.21, 2.34, 8.46, 0.162, 0.094)
            f.block(INK, -5.53, 4.54, 3.95, 0.08, 2.24, 0.11)
            f.block(0xF18D23, -5.53, 4.8, 2.93, 0.16, 1.45, 1.04)
            for y in (4.49, 5.09):
                f.spoke(INK, -5.627, y, 3.37, 0.223, 0.045, front=True)
                f.bar(INK, (-5.65, y, 3.37), (-5.65, 4.86, 3.7), 0.038)
            f.bar(INK, (-5.65, 4.49, 3.37), (-5.65, 5.09, 3.37), 0.034)
    # The square west tower with paired louvres and a dark clock ring.
    f = Lot(k, art, 120, 12)
    f.block(0xAF7862, 3.7, 0, -0.49, 21.74, 10.22, 7.92)
    f.art.roof(f.at(3.7, 0, 7.43), 21.92, 10.42, 4.23, f.h, lin(0x42505A))
    for j in range(6):
        x = -4.52 + j * 3.34
        f.block(STONE, x, -5.15, 1.58, 1.69, 0.17, 3.99)
        for rad, y, c in ((0.845, -5.17, STONE), (0.682, -5.24, GLASS)):
            f.spoke(c, x, y, 5.57, rad)
        f.block(GLASS, x, -5.26, 1.71, 1.364, 0.071, 3.87)
        f.block(MILK, x, -5.33, 1.74, 0.076, 0.091, 4.49)
        f.block(STONE, x + 1.69, -5.24, -0.55, 0.51, 0.56, 6.89)
    f.block(0xC1B49D, -7.4, 0, -0.43, 6.6, 6.6, 16.3)
    for z in (0.59, 7.61, 11.56, 15.69):
        f.block(0xDED6C4, -7.4, 0, z, 6.97, 6.97, 0.29)
    for y in (-3.08, 3.08):
        f.block(0xE1D6BB, -10.64, y, -0.11, 0.43, 0.5, 15.92)
    for y in (-1.31, 1.31):
        f.block(INK, -10.76, y, 12.33, 0.14, 1.46, 2.69)
        for i in range(6):
            f.block(0x676E69, -10.87, y, 12.51 + i * 0.41, 0.18, 1.47, 0.13)
    f.block(0xA69778, -10.71, 0, 0.046, 0.72, 3.47, 4.76)
    f.block(0x453C31, -11.11, 0, 0.11, 0.13, 2.67, 4.19)
    for x, c, r in ((-10.8, INK, 1.58), (-10.87, MILK, 1.39)):
        f.spoke(c, x, 0, 9.66, r, front=True)
    for i in range(12):
        a = i * math.pi / 6
        f.bar(
            INK,
            (-10.9, 1.09 * math.sin(a), 9.66 + 1.09 * math.cos(a)),
            (-10.9, 1.31 * math.sin(a), 9.66 + 1.31 * math.cos(a)),
            0.089,
        )
    for tip in ((-10.94, 0.79, 10.14), (-10.94, -0.51, 10.68)):
        f.bar(INK, (-10.94, 0, 9.66), tip, 0.126)
    corners = [(-11.2, -3.8, 15.96), (-3.6, -3.8, 15.96), (-3.6, 3.8, 15.96), (-11.2, 3.8, 15.96)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        f.face(SLATE, a, b, (-7.4, 0, 21.37))
    f.block(SLATE, -7.4, 0, 15.88, 7.2, 7.2, 0.22)
    f.block(INK, -7.4, 0, 21.25, 0.127, 0.127, 1.74)
    f.block(INK, -7.4, 0, 22.4, 0.127, 1.14, 0.12)
    for v in (-0.99, 0.99):
        f.block(0x735F4F, -17, v - 6.81, -0.4, 0.132, 0.13, 2.92)
    tile(
        signs,
        [f.at(-17.11, v - 6.81, z) for v, z in ((1.4, 0.84), (-1.4, 0.84), (-1.4, 2.46), (1.4, 2.46))],
        3,
        2,
        2,
    )


def railway(k, art):
    # Line 42. Build a complete drum around each opening, including the underside.
    f = Lot(k, art, 259)
    for i in range(-5, 5):
        y = i * 12 + 6
        f.block(0x907E66, 0, y, -2.5, 4.47, 2, 13.24)
        f.block(0x665F55, 0, y, -1.87, 4.95, 2.39, 3.26)
        f.block(0xD1C9AE, 0, y, 4.35, 4.87, 2.23, 0.45)
    for i in range(-4, 5):
        y = i * 12
        for j in range(15):
            a = j * math.pi / 15
            b = (j + 1) * math.pi / 15
            for side in (-1, 1):
                x = 2.21 * side
                corners = (
                    (x, y + 5 * math.cos(a), 4.8 + 5 * math.sin(a)),
                    (x, y + 5 * math.cos(b), 4.8 + 5 * math.sin(b)),
                    (x, y + 5 * math.cos(b), 10.78),
                    (x, y + 5 * math.cos(a), 10.78),
                )
                f.face(0xA49479, *corners[::-side])
                ring = [
                    (x + 0.055 * side, y + r * math.cos(t), 4.8 + r * math.sin(t))
                    for t, r in ((a, 5), (b, 5), (b, 5.48), (a, 5.48))
                ]
                f.face(0xDED1B7 if j % 3 else 0xBCA782, *ring[::-side])
            f.face(
                0x665D51,
                *[
                    (x, y + 5 * math.cos(t), 4.8 + 5 * math.sin(t))
                    for x, t in ((-2.24, a), (2.24, a), (2.24, b), (-2.24, b))
                ],
            )
    f.block(STONE, 0, 0, 10.7, 4.91, 109, 0.76)
    for s in (-1, 1):
        f.block(SLATE, s * 0.78, 0, 11.45, 0.12, 110, 0.22)
        f.block(0x5C625E, s * 2.37, 0, 11.49, 0.08, 109, 0.28)
        f.block(0x455352, s * 2.37, 0, 12.34, 0.08, 109, 0.088)
        for v in range(-54, 55, 3):
            f.block(0x676958, s * 2.37, v, 11.42, 0.08, 0.107, 1)
    for v in range(-54, 55, 18):
        f.block(0x444947, 2.09, v, 11.39, 0.14, 0.23, 7.18)
        f.block(0x575C55, 0.64, v, 17.57, 3.14, 0.12, 0.11)
        f.bar(0x393E3B, (2.09, v, 18.52), (-0.91, v, 17.56), 0.054)
        if v < 54:
            for a, b, c, d in ((0, 18.38, 9, 17.77), (9, 17.77, 18, 18.38)):
                f.bar(INK, (0.2, v + a, b), (0.2, v + c, d), 0.05)
        f.block(INK, 0.15, v, 17.36, 0.065, 0.058, 0.2)
    f.block(0x434945, 0, 0, 17.34, 0.05, 108, 0.05)


def motorway(k, art):
    # The E25 has one wide slab above a pair of dark green longitudinal girders.
    f = Lot(k, art, 13413)
    steel = 0x136954
    edge = 0x269073
    for v in (-60, -22, 22, 60):
        f.block(0xAAA99E, 0, v, -14, 3.87, 3.83, 25)
        f.block(0x818A83, 0, v, -1.7, 4.53, 4.52, 2.55)
        f.block(0xACAEA6, 0, v, 10.86, 9.73, 5.2, 0.88)
        f.face(0x72766D, *[(u, v + y, 10.86) for u, y in ((-4.86, -2.6), (-4.86, 2.6), (4.86, 2.6), (4.86, -2.6))])
        for s in (-1, 1):
            f.block(0x7E8984, 1.86 * s, v, -0.87, 0.24, 4, 11.79)
            f.bar(0xA0A799, (1.45 * s, v, 9.3), (4.06 * s, v, 11.23), 0.87)
            f.block(INK, s * 3.26, v, 11.69, 1.08, 1.85, 0.34)
    f.block(0xAAA798, 0, 0, 14.12, 12.2, 152, 0.52)
    f.face(0x797F79, (-6.1, 76, 14.12), (6.1, 76, 14.12), (6.1, -76, 14.12), (-6.1, -76, 14.12))
    for s in (-1, 1):
        f.block(steel, 3.32 * s, 0, 12.03, 0.256, 152, 2.11)
        f.bar(edge, (3.32 * s, -76, 12.07), (3.32 * s, 76, 12.07), 0.348)
        f.block(IRON, 6 * s, 0, 14.61, 0.17, 152, 0.42)
        for z in (15.12, 15.46):
            f.block(0x616B68, 6 * s, 0, z, 0.08, 151, 0.085)
        for v in range(-75, 76, 3):
            f.block(0x717672, 6 * s, v, 14.91, 0.096, 0.11, 0.58)
    for v in range(-75, 76, 5):
        f.bar(edge, (-5.91, v, 13.91), (5.91, v, 13.91), 0.32)
        for s in (-1, 1):
            f.bar(edge, (3.37 * s, v, 12.23), (5.8 * s, v, 14.02), 0.244)
            f.block(edge, 3.51 * s, v, 12.02, 0.21, 0.21, 2.08)
            if v < 75:
                f.bar(steel, (3.17 * s, v, 12.27), (-3.17 * s, v + 5, 12.27), 0.21)
    for v in range(-61, 64, 31):
        f.block(0x6C736F, 0, v, 14.66, 0.125, 0.15, 7.42)
        for s in (-1, 1):
            f.bar(0x6C736F, (0, v, 21.76), (2.58 * s, v, 22.75), 0.127)
            f.block(0x5B6668, s * 2.86, v, 22.67, 0.91, 0.41, 0.25)
            f.block(0xF9E2AF, s * 2.86, v, 22.6, 0.74, 0.38, 0.08)


def pasture(k, art, forest):
    # The slats turn with the lane. The nearer steel gate is set into one span of wire.
    for start, end in ((430, 11200), (14500, 16000)):
        for d in range(start, end, 7):
            for side in (-1, 1):
                if side < 0 and (15554 <= d <= 15572 or d == 5435):
                    continue
                f = Lot(k, art, d, side * 5.3)
                f.block(0x796647, 0, 0, -0.4, 0.114, 0.131, 1.49)
                for z in (0.38, 0.81):
                    a, b = f.at(0, 0, z), k.road.pos(d + (5 if side < 0 and d == 5428 else 7), side * 5.3, z)
                    art.face((a, b, (*b[:2], b[2] + 0.027), (*a[:2], a[2] + 0.027)), (lin(0x868676),) * 4)
    f = Lot(k, art, 5437.5, -5.3)
    for x in (-4.48, 0, 4.48):
        f.block(IRON, x, 0, -0.34, 0.126, 0.126, 1.49)
    for z in (0.056, 0.295, 0.536, 0.787):
        f.block(0xC8CCBD, 0, 0, z, 9, 0.057, 0.057)
    for s in (-1, 1):
        f.bar(IRON, (0, 0, 0.79), (4.42 * s, 0, 0.07), 0.066)
        f.block(0xFFAE22, 4.39 * s, 0.078, 0.74, 0.102, 0.049, 0.175)
    # Bale wrap, with a pale seam and an exposed cut end on the nearest bale.
    for j, (d, v) in enumerate(
        (
            (5441, -16),
            (5455, -10),
            (5460, -25),
            (5472, -12),
            (5476, -13),
            (5482, -10),
            (5487, -23),
            (5501, -9),
            (5424, -9),
            (5383, -13),
        )
    ):
        f = Lot(k, art, d, v)
        for i in range(14):
            a, b = i * math.pi / 7, (i + 1) * math.pi / 7
            f.face(
                0x354441 if i % 5 else 0x53605A,
                *[
                    (0.89 * math.cos(t), y, 0.645 + 0.89 * math.sin(t))
                    for y, t in ((-0.68, a), (0.68, a), (0.68, b), (-0.68, b))
                ],
            )
        f.spoke(0xDCB55C if j == 1 else 0x2E3838, 0, 0.68, 0.645, 0.89)
        f.spoke(0x4E5552, 0, 0.689, 0.645, 0.732, 0.017)
        f.spoke(0x273337, 0, -0.68, 0.645, 0.89)
    # A lime tractor, with red hubs and a large, low-slung round baler behind.
    f = Lot(k, art, 5448, -12.7)
    lime = 0xB7D62A
    for x, r, t in ((-1.84, 0.67, 0.896), (1.05, 0.958, 1.067), (4.43, 0.691, 1.27)):
        z = r - 0.218
        for side in (-1, 1):
            y = t * side
            for i in range(16):
                a, b = i * math.pi / 8, (i + 1) * math.pi / 8
                f.face(
                    0x283336 if i % 2 else 0x3B4241,
                    *[
                        (x + r * math.cos(th), y + u, z + r * math.sin(th))
                        for th, u in ((a, -0.255), (a, 0.255), (b, 0.255), (b, -0.255))
                    ],
                )
            f.spoke(0x24282A, x, y + 0.255, z, r)
            f.spoke(RED, x, y + 0.281, z, r * 0.624)
            f.spoke(0xF76834, x, y + 0.297, z, r * 0.326)
            f.spoke(0x24282A, x, y - 0.255, z, r)
    f.block(INK, -0.48, 0, 0.237, 4.28, 1.51, 0.56)
    f.block(lime, -1.56, 0, 0.765, 2.26, 1.63, 1.044)
    f.block(0xFFFAE5, -1.49, 0, 1.49, 2.35, 1.69, 0.12)
    f.block(INK, -2.74, 0, 0.798, 0.143, 1.58, 0.78)
    f.block(INK, 0.51, 0, 1.21, 2.02, 1.87, 1.78)
    f.block(0x6197AC, 0.48, 0, 1.748, 1.946, 1.945, 1.14)
    f.block(MILK, 0.52, 0, 2.94, 2.36, 2.14, 0.213)
    for x in (-0.43, 0.585, 1.42):
        f.block(INK, x, 0, 1.675, 0.087, 2, 1.34)
    for y in (-1, 1):
        f.block(MILK, -2.82, 0.596 * y, 1.32, 0.096, 0.33, 0.19)
        f.block(lime, 0.91, y * 1.11, 1.72, 1.99, 0.57, 0.12)
        f.block(0xFF8800, 1.32, y * 0.877, 3.15, 0.169, 0.169, 0.177)
        f.block(INK, -0.63, 1.07 * y, 2.28, 0.235, 0.151, 0.34)
    f.block(INK, -0.68, 0.713, 1.81, 0.186, 0.168, 1.43)
    f.block(0x942512, 2.49, 0, 0.52, 2.88, 0.37, 0.23)
    f.block(0x635D4E, 4.31, 0, 0.64, 2.76, 2.37, 1.92)
    f.block(lime, 4.55, 0, 1.13, 2.46, 2.46, 1.49)
    f.block(MILK, 4.34, 0, 2.54, 2.19, 2.43, 0.36)
    f.block(RED, 3.29, 0, 1.63, 0.164, 2.47, 0.19)
    for d, v, w, h in ((5481, -22, 22, 5.1), (5502, -36, 18, 6.3), (5489, -43, 25, 5.1)):
        f = Lot(k, art, d, v)
        f.block(0xC9B389, 0, 0, -1.4, w, 9, h + 1.4)
        f.art.roof(f.at(0, 0, h), w, 9.9, 3.82, f.h, lin(SLATE))
        for i in range(12):
            f.block(0xA0372F if i % 2 else 0xBC4F3C, -w / 2 - 0.065, (i - 5.5) * 0.45, -0.24, 0.17, 0.434, 4.2)
        for s in (-1, 1):
            f.bar(0x773C31, (-w / 2 - 0.232, 0, 0.026), (-w / 2 - 0.232, s * 2.61, 3.877), 0.18)
        for offset in (-0.369, -0.127, 0.127, 0.369):
            f.block(MILK, w * offset, 4.5, 1.33, 2.14, 0.19, 2.36)
            f.block(INK, w * offset, 4.643, 1.45, 1.938, 0.143, 2.125)
    for d, v in ((5388, -12), (5407, -14), (5422, -13), (5448, -18), (5469, -8), (5496, -13), (5510, -12)):
        x, y, _ = k.road.pos(d, v)
        z = k.height_at(x, y)
        tile(
            forest,
            [(x + u, y - u * 0.48, z + w) for u, w in ((-1.7, 0), (1.7, 0), (1.7, 2.37), (-1.7, 2.37))],
            3,
            3,
            2,
        )


def valley(k, art, forest):
    for d in range(429, 16066, 12):
        for side in (-1, 1):
            if side < 0 and (5200 < d < 5510 or d > 15000):
                continue
            v = side * k.rng.uniform(15 if d > 13000 else 18, 44)
            if 13342 < d < 13443:
                if d < 13417:
                    continue
                v = side * k.rng.uniform(29, 53)
            x, y, _ = k.road.pos(d, v)
            z = k.height_at(x, y) - 0.34
            index = k.rng.choice((0, 0, 1, 2, 4))
            tall = k.rng.uniform(3, 5) if index == 2 else k.rng.uniform(7, 17)
            width = tall * (0.51 if index == 1 else 0.89)
            for a in (heading(d) + 0.5, heading(d) + 2.05):
                dx, dy = width * math.cos(a) / 2, width * math.sin(a) / 2
                tile(
                    forest,
                    [
                        (x - dx, y - dy, z),
                        (x + dx, y + dy, z),
                        (x + dx, y + dy, z + tall),
                        (x - dx, y - dy, z + tall),
                    ],
                    index,
                    3,
                    2,
                )
    # Hedgerows, orchards and outlying farm buildings break up the valley approach.
    for d in range(480, 11160, 165):
        side = k.rng.choice((-1, 1))
        if 5290 < d < 5550:
            side = 1
        for i in range(13):
            t = d + i * 3
            f = Lot(k, art, t, side * 7)
            facade(forest, lambda u, v, w, f=f: f.at(u, v, w - 0.77), 0, 5.55, 2.06 + i % 3 * 0.19, 2, 3, 2)
        if d % 3 == 0 and k.rng.random() < 0.61:
            f = Lot(k, art, d + 56, side * 20)
            f.block(k.rng.choice((STONE, 0xCDBA90, 0xE8D6AD)), 0, 0, -0.45, 16, 10, 5.86)
            f.art.roof(f.at(0, 0, 5.4), 16.55, 10.48, 4.31, f.h, lin(SLATE))
            f.block(0x8A4237, -8.036, 0, -0.42, 0.175, 4.44, 4.82)
            for x in (-5, 0, 5):
                f.block(0x533E35, x, -side * 5.04, 0.7, 2.44, 0.143, 3.5)
    # Angled crossing panels hide the ends of the railway and the traffic lanes.
    for d, offset, length, tall in ((259, 42, 47, 20), (13413, 61, 41, 25)):
        for side in (-1, 1):
            for i in range(0, length, 5):
                f = Lot(k, art, d - 7 - k.rng.uniform(0, 4), side * (offset + i))
                w = k.rng.uniform(5, 10)
                tile(
                    forest,
                    [f.at(x * 0.67, x, y) for x, y in ((-w, -2), (w, -2), (w, tall), (-w, tall))],
                    k.rng.choice((0, 1, 4)),
                    3,
                    2,
                )
    # Trace the river through a patchwork of small clearings and village roofs.
    for d in range(14700, 16185, 8):
        wet = []
        for t, v in ((d, -27), (d + 8, -27), (d + 8, 27), (d, 27)):
            x, y, _ = k.road.pos(t, channel(t) + v)
            wet.append((x, y, 129 + 1.1 * math.sin(t / 320)))
        art.face(wet, (lin(0x578894), lin(0x5894A3), lin(0x8CA7AC), lin(0x7899A4)))
        for v in (-14, -86, -118, -141, -161, -208, -288, -456, -515):
            if abs(v - channel(d)) < 41 or (v == -14 and 15528 < d < 15617):
                continue
            t = d + k.rng.uniform(-4, 4)
            offset = v + k.rng.uniform(-3, 3)
            x, y, _ = k.road.pos(t, offset)
            z = ground(t, offset) - 3
            h = k.rng.uniform(7, 16)
            w = h * k.rng.uniform(0.68, 1.07)
            tree = k.rng.choice((0, 1, 4))
            for angle in (heading(t) + 0.44, heading(t) + 2.01):
                dx = 0.5 * w * math.cos(angle)
                dy = 0.5 * w * math.sin(angle)
                tile(
                    forest,
                    [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)],
                    tree,
                    3,
                    2,
                )
    for d in range(15100, 16052, 17):
        v = channel(d) + k.rng.uniform(61, 112)
        x, y, _ = k.road.pos(d, v)
        z = ground(d, v)
        art.box((x, y, z - 2.4), (11, 7, 8.22), 0.23, lin(0xE8D3B4))
        art.roof((x, y, z + 5.82), 11.79, 7.5, 3.94, 0.23, lin(k.rng.choice((0x8D493E, 0x486268, 0x95755F))))


def camper(k, art, walls, d, v, hero):
    f = Lot(k, art, d, v)
    side = 1 if v > 0 else -1
    # The camper's near end faces the rider. Keep the bunk above the cab.
    f.block(0xE8E5D6, 0.77, 0, 0.12, 5.89, 2.53, 2.62)
    facade(walls, lambda x, y, z: f.at(x + 0.77, y, z + 0.14), -side * 1.277, 5.87, 2.6, k.rng.randrange(2))
    f.block(0xB3B4AD, 0.62, 0, 0.028, 6.31, 2.56, 0.22)
    f.block(0xDDDACE, -2.86, 0, 0.11, 1.81, 2.26, 1.03)
    f.block(0x383F42, -3.81, 0, 0.27, 0.16, 1.34, 0.344)
    f.block(0x4B5152, -3.81, 0, 0.125, 0.205, 2.27, 0.19)
    f.block(0xF6F4EE, -2.95, 0, 2.066, 1.83, 2.49, 0.65)
    f.face(0x315467, (-3.62, 1.057, 1.14), (-3.62, -1.057, 1.14), (-3.07, -1.057, 2.066), (-3.07, 1.057, 2.066))
    for s in (-1, 1):
        y = 1.06 * s
        f.face(GLASS, (-3.62, y, 1.14), (-2.09, y, 1.14), (-2.09, y, 2.08), (-3.07, y, 2.08))
        f.bar(0xE7E5D9, (-3.63, y, 1.114), (-3.06, y, 2.092), 0.105)
        f.block(0xFBF4C2, -3.79, 0.876 * s, 0.561, 0.14, 0.417, 0.24)
        f.block(0x282F31, -3.18, 1.342 * s, 1.37, 0.17, 0.165, 0.34)
    for x in (-2.74, 2.06):
        f.spoke(0x22272A, x, -1.31 * side, 0.176, 0.422, 0, 12)
        f.spoke(0xC4C2B8, x, -1.327 * side, 0.178, 0.232, 0, 9)
    f.block(0xB2B8B3, 1.51, 0, 2.75, 1.33, 1.21, 0.17)
    if not hero:
        return
    f.block(0xD1D7D3, -3.88, 0, 2.16, 0.124, 2.36, 0.51)
    f.block(GLASS, -3.959, 0, 2.28, 0.053, 1.121, 0.27)
    for s in (-1, 1):
        f.block(0x646966, -3.179, s * 1.166, 1.48, 0.064, 0.36, 0.064)
        f.bar(0x162325, (-3.639, 0, 1.21), (-3.481, 0.69 * s, 1.398), 0.034)
        f.block(0xD8AD28, -3.874, s * 0.98, 0.57, 0.044, 0.107, 0.18)
    for x in (-1.42, -0.92):
        f.block(0x626969, x, -1.421 * side, 0.21, 0.052, 0.062, 2.64)
    for i in range(8):
        f.block(IRON, -1.17, -1.427 * side, 0.43 + 0.316 * i, 0.56, 0.057, 0.055)
    # Dish, ladder, awning and stakes. This is a van from the roadside, not a flat elevation.
    f.block(IRON, -1.32, 0.23, 2.76, 0.08, 0.115, 0.76)
    f.spoke(MILK, -1.32, 0.17, 3.407, 0.49, front=True)
    f.bar(0x767D7E, (-1.34, 0.02, 2.991), (-1.84, 0.09, 3.55), 0.066)
    f.block(0x4F5A5C, -1.8, 0.09, 3.48, 0.176, 0.127, 0.09)
    for x in (-0.43, 3.42):
        f.block(IRON, x, -side * 3.23, -0.4, 0.051, 0.051, 2.69)
        f.bar(IRON, (x, -side * 1.28, 2.62), (x, -side * 3.23, 2.29), 0.075)
    for i in range(8):
        x = -0.49 + i * 0.504
        c = MILK if i % 2 else 0x417295
        f.face(
            c,
            (x, -side * 1.27, 2.655),
            (x + 0.504, -side * 1.27, 2.655),
            (x + 0.504, -side * 3.25, 2.31),
            (x, -side * 3.25, 2.31),
        )
        f.block(c, x + 0.252, -side * 3.26, 2.12, 0.505, 0.078, 0.193)
    f.block(INK, 0.986, -side * 1.59, 0.77, 2.33, 0.47, 0.092)
    f.bike(1.115, -side * 1.71, 0.853, RED)
    for x in (2.24, 3.17):
        y = -side * 2.41
        for u in (x - 0.28, x + 0.28):
            f.bar(IRON, (u, y - 0.27, -0.294), (u, y + 0.27, 0.324), 0.035)
            f.bar(IRON, (u, y + 0.27, -0.294), (u, y - 0.27, 0.324), 0.035)
        f.block(0x2770A4, x, y, 0.305, 0.59, 0.562, 0.064)
        f.block(0x407DA3, x, y + side * 0.28, 0.348, 0.59, 0.093, 0.437)


def frites(k, art, signs, d):
    f = Lot(k, art, d, -7.36)
    f.block(0xD68F23, 0, 0, -0.48, 5.83, 3.54, 3.41)
    for i in range(14):
        f.block(GOLD, -2.928, -1.62 + 0.25 * i, -0.24, 0.061, 0.237, 3.34)
    f.block(0x295773, 0, 0, 2.69, 6.31, 4.39, 0.44)
    f.block(MILK, 0, 0, 3.14, 6.4, 4.45, 0.108)
    f.block(INK, 0.07, 1.8, 0.92, 4.76, 0.155, 1.66)
    f.block(MILK, 0, 1.96, 0.823, 5, 0.53, 0.091)
    for i in range(6):
        f.block((RED, MILK, GOLD)[i % 3], 0.197 * i, 2.092, 0.925, 0.122, 0.115, 0.275)
    tile(
        signs, [f.at(-3.011, v, z) for v, z in ((1.47, 0.94), (-1.47, 0.94), (-1.47, 2.52), (1.47, 2.52))], 2, 2, 2
    )
    # A red paper cornet and individual angled fries above the roof line.
    f.art.tube(f.at(-1.49, 0.46, 3.241), 0.136, 0.698, 1.05, lin(0x9A1E19), lin(0xEF3C2A))
    for i in range(9):
        x = (i % 3 - 1) * 0.382
        y = 0.321 * (i // 3 - 1)
        f.bar(
            0xFFBD16 if i % 3 else 0xFFDF56,
            (-1.49 + x, 0.46 + y, 4.16),
            (-1.49 + 1.68 * x, 0.46 + y * 1.71, 5.19 - 0.214 * (i % 2)),
            0.226,
        )


def pennant(k, art, d, v, walloon=False):
    f = Lot(k, art, d, v)
    f.block(0x777977, 0, 0, -0.844, 0.069, 0.072, 4.97)
    side = 1 if v > 0 else -1

    # Turned out over the crowd. All vertical bands follow the same curved hem.
    def p(t, z):
        return (0.31 * math.sin(t * 4), -side * t * 1.88, 2.873 + 0.18 * math.sin(t * 5) + z)

    for i in range(9):
        a, b = i / 9, (i + 1) / 9
        f.face(GOLD if walloon else (0x151E22, GOLD, 0xDF2D24)[i // 3], p(a, 0), p(a, 1.206), p(b, 1.206), p(b, 0))
    if walloon:
        # Small red rooster silhouette on the yellow fields.
        outline = [
            (0.31, 0.49),
            (0.24, 0.9),
            (0.39, 0.73),
            (0.42, 0.61),
            (0.586, 0.625),
            (0.596, 0.94),
            (0.683, 1.057),
            (0.71, 0.89),
            (0.78, 0.83),
            (0.716, 0.74),
            (0.651, 0.74),
            (0.66, 0.522),
            (0.59, 0.38),
            (0.64, 0.112),
            (0.532, 0.3),
            (0.427, 0.186),
            (0.473, 0.379),
        ]
        for a, b in zip(outline, outline[1:] + outline[:1]):
            tri = []
            for t, z in (a, b, (0.525, 0.54)):
                x, y, w = p(t, z)
                tri.append((x - 0.069, y, w))
            f.face(0xC62322, *tri)


def camps(k, art, walls, signs):
    occupied = (11641, 11651, 11668, 11686, 12420, 12584, 12608)
    for near, v in ((11651, 7.21), (11668, -7.57), (11686, 7.68), (12584, 7.5), (12608, -7.29)):
        camper(k, art, walls, near, v, True)
    for d in range(11478, 13046, 26):
        if min(abs(d - n) for n in occupied) < 15:
            continue
        for side in (-1, 1):
            if k.rng.random() > 0.23:
                camper(k, art, walls, d, side * k.rng.uniform(7.15, 9.56), False)
    for d in (11654, 12420):
        frites(k, art, signs, d)
    for j, d in enumerate(range(11519, 13020, 23)):
        if abs(d - 12582) > 19:
            pennant(k, art, d, 5.48 if j % 2 else -5.5, j % 3 == 0)
    for d, v in ((11648, 5.83), (11657, -5.87), (12589, -5.87)):
        pennant(k, art, d, v)
    for d, v in ((11649, 6.25), (11652, -5.68), (12583, -5.94)):
        f = Lot(k, art, d, v)
        for i in range(20):
            u = i * 0.553

            def line(t):
                return (t, 0, 3.72 - 0.94 * math.sin(0.284 * t))

            f.face(
                (0x151820, GOLD, RED)[i % 3],
                line(u),
                line(u + 0.543),
                (u + 0.258, 0.065, line(u + 0.258)[2] - 0.403),
            )
        for u in (0, 11):
            f.block(IRON, u, 0, -1, 0.066, 0.066, 4.79)


def barriers(k, art, start, end, mesh):
    # Slim galvanized tubes in profile. Faces drape over the changing grade.
    width = 2.4
    for i in range(math.ceil((end - start) / width)):
        d = start + width * i
        for side in (-1, 1):

            def panel(tint, x0, z0, x1, z1, dx, dz, v=3.46, d=d, side=side):
                pts = [
                    k.road.pos(d + x, side * v, z)
                    for x, z in ((x0, z0), (x1, z1), (x1 + dx, z1 + dz), (x0 + dx, z0 + dz))
                ]
                if side * ((x1 - x0) * dz - (z1 - z0) * dx) < 0:
                    pts.reverse()
                art.face(pts, (lin(tint),) * 4)

            f = Lot(k, art, d, side * 3.46)
            f.block(0x839795, 0, 0, -0.29, 0.062, 0.083, 1.32)
            f.block(0x2474A2, 0, 0, 0.78, 0.127, 0.118, 0.264)
            f.block(0x406775, 0, 0, -0.084, 0.13, 0.656, 0.08)
            if mesh:
                for j in range(6):
                    panel(0xFF6A22, 0, 0.094 + j * 0.148, width, 0.094 + j * 0.148, 0, 0.063)
                for j in range(10):
                    panel(0xDD5019, j * 0.24, 0, j * 0.24, 0.903, 0.054, 0)
            else:
                for z in (0.097, 0.917):
                    panel(0xBAD0CF, 0, z, width, z, 0, 0.048)
                for j in range(1, 10):
                    panel(0x9CABAB, j * 0.24, 0.112, j * 0.24, 0.92, 0.031, 0)
                if i % 7 in (3, 4):
                    panel(0x2679AB, 0, 0.21, width, 0.21, 0, 0.723, 3.418)
                    panel(0xFFDD6E, 0, 0.787, width, 0.787, 0, 0.094, 3.39)
                    for j in (0, 1, 2):
                        panel(MILK, 0.729 + j * 0.354, 0.323, 0.483 + j * 0.354, 0.655, 0.185, 0, 3.39)


def supporters(k, art, folk, signs, paint):
    for start, end, mesh in (
        (11577, 11698, False),
        (12010, 12083, True),
        (12368, 12458, True),
        (12522, 12641, False),
        (12641, 12720, True),
        (12906, 12970, False),
    ):
        barriers(k, art, start, end, mesh)
    for d in range(11510, 13100):
        for side in (-1, 1):
            packed = abs(d - 12576) < 95 or abs(d - 11649) < 29
            if not packed and k.rng.random() < 0.31:
                continue
            if side < 0 and (abs(d - 11649) < 2 or abs(d - 12581) < 2):
                continue
            for row in range(2 if packed else 1):
                if row and k.rng.random() < 0.52:
                    continue
                at, _ = site(
                    k, d + k.rng.uniform(-0.12, 0.13), side * (4 + 0.81 * row + k.rng.uniform(-0.11, 0.29))
                )
                turn = -side * k.rng.uniform(0.67, 1.27)

                def fan(u, v, z, at=at, turn=turn):
                    return at(u * math.cos(turn), u * math.sin(turn), z - 0.17)

                facade(folk, fan, 0, 1.65, k.rng.uniform(1.84, 2.21), k.rng.randrange(8), 4, 2)
    f = Lot(k, art, 12599, -5.56)
    f.block(INK, 0, 0, -0.53, 0.137, 0.146, 3.42)
    tile(
        signs,
        [f.at(-0.094, v, z) for v, z in ((1.095, 1.89), (-1.095, 1.89), (-1.095, 3.21), (1.095, 3.21))],
        1,
        2,
        2,
    )
    # Crop close to the white stencil. Repeat it in quick, slightly uneven rows.
    for j, d in enumerate(range(12010, 13150, 12)):
        if 12489 < d < 12676:
            continue
        tile(
            paint,
            [k.road.pos(d + u, v, 0.118) for u, v in ((0, 2.5), (0, -2.5), (6.28, -2.5), (6.28, 2.5))],
            j % 8,
            2,
            4,
        )
    for i, d in enumerate(range(12496, 12675, 3)):
        if 12585 <= d <= 12591:
            continue
        v = k.rng.uniform(1.61, 2.19)
        shift = k.rng.uniform(-0.27, 0.27)
        points = [k.road.pos(d + u, y + shift, 0.126) for u, y in ((0, v), (0.17, -v), (2.36, -v), (2.27, v))]
        picture(paint, points, ((0.114, 0.817), (0.38, 0.817), (0.38, 0.936), (0.114, 0.936)))
    for j, c in enumerate((0x282A27, 0xF0C456, 0xCE4339)):
        pts = [
            k.road.pos(12586 + u, v + 1.6 * j, 0.129)
            for u, v in ((0, -2.4), (2.41, -2.4), (2.41, -0.8), (0, -0.8))
        ]
        art.face(pts, (lin(c),) * 4)


def horizon(k):
    """The last bend exposes the far bank beyond the end of the sampled road."""
    ridge = Painted(k, "peaks")
    at, _ = site(k, 15560)
    for band, (radius, base, top) in enumerate(((1140, 0xA8BFAE, 0xAFC5BF), (1710, 0xCBDFD8, 0xD9E5DF))):
        last = None
        for i in range(221):
            angle = -2.53 + i * 0.0138
            u, v = radius * math.cos(angle), radius * math.sin(angle)
            high = (
                32
                + band * 95
                + 28 * math.sin(6 * angle + band * 2)
                + 11 * math.sin(16 * angle)
                + 2 * math.sin(91 * angle)
            )
            pair = (at(u, v, -290), at(u, v, high))
            if last:
                ridge.face((pair[0], last[0], last[1], pair[1]), (lin(base), lin(base), lin(top), lin(top)))
            last = pair


def churchyard(k, art, forest):
    # Low garden wall and hedges between the pavement and nave.
    for d in (86, 99, 127):
        f = Lot(k, art, d, 5.647)
        f.block(0xB1A794, 0, 0, -0.43, 8, 0.32, 1.04)
        f.block(0xD3C8B1, 0, 0, 0.61, 8.3, 0.49, 0.11)
        for s in (-1, 1):
            f.block(0x8F8B7F, s * 4, 0, -0.34, 0.56, 0.56, 1.24)
            f.block(MILK, s * 4, 0, 0.9, 0.635, 0.635, 0.14)
        for x in range(-3, 4, 2):
            facade(forest, lambda u, v, z, f=f, x=x: f.at(x + u, 0.58, z - 0.67), 0, 3.6, 1.99, 2, 3, 2)
    for d in (90, 98, 103, 111, 130):
        for v in (26, 33, 47):
            f = Lot(k, art, d, v)
            w = 6 + d % 4
            h = 9 + (v * d) % 9
            tile(
                forest, [f.at(x * 0.83, x, y) for x, y in ((-w, -1), (w, -1), (w, h), (-w, h))], (d + v) % 2, 3, 2
            )


def crest(k, art, signs):
    # Break in the hedge. The stone's broken left edge flanks two bolted plaques.
    f = Lot(k, art, 15567, -6.18)
    f.block(0x958373, 0, 0.685, -0.51, 8.8, 5.08, 0.411)
    f.block(0xB0AC91, 0, 0.69, -0.148, 8.64, 5.21, 0.183)
    f.block(0x807F76, 0, 0, 0.023, 3.76, 1.49, 0.176)
    ridge = [
        (-1.41, 0.171),
        (-1.453, 1.33),
        (-1.213, 1.614),
        (-1.046, 2.237),
        (-0.573, 2.147),
        (-0.27, 2.38),
        (0.35, 2.433),
        (0.79, 2.241),
        (1.31, 2.027),
        (1.16, 1.673),
        (1.416, 1.391),
        (1.53, 0.181),
    ]
    for v in (-0.51, 0.51):
        f.face(0x92928B, *[(u, v, z) for u, z in (ridge if v > 0 else reversed(ridge))])
    for i, ((x, z), (u, w)) in enumerate(zip(ridge, ridge[1:] + ridge[:1])):
        f.face(0xADAAA2 if i % 2 else 0x87867D, (x, -0.51, z), (u, -0.51, w), (u, 0.51, w), (x, 0.51, z))
    for z, w, h in ((1.081, 2.09, 0.918), (0.461, 1.69, 0.47)):
        f.block(0x292E30, 0, 0.575, z, w, 0.097, h)
        for x in (-w * 0.454, w * 0.454):
            for t in (0.087, h - 0.087):
                f.spoke(0xE6C48F, x, 0.665, z + t, 0.041, 0, 8)
    tile(
        signs,
        [f.at(u, 0.654, z) for u, z in ((0.908, 1.128), (-0.908, 1.128), (-0.908, 1.947), (0.908, 1.947))],
        0,
        2,
        2,
    )
    # The centenary date is in cream on black enamel below the wider nameplate.
    digits = {
        "1": ("010", "110", "010", "010", "111"),
        "8": ("111", "101", "111", "101", "111"),
        "9": ("111", "101", "111", "001", "111"),
        "2": ("111", "001", "111", "100", "111"),
        "-": ("000", "000", "111", "000", "000"),
    }
    for j, digit in enumerate("1892-1992"):
        for i, row in enumerate(digits[digit]):
            for col, bit in enumerate(row):
                if bit == "1":
                    x = 0.637 - 0.144 * j - 0.036 * col
                    z = 0.773 - 0.052 * i
                    f.face(
                        MILK,
                        (x, 0.659, z),
                        (x - 0.037, 0.659, z),
                        (x - 0.037, 0.659, z + 0.053),
                        (x, 0.659, z + 0.053),
                    )
    f.bike(-1.69, 0.85, 0.053, 0xDB4026)
    f.block(0x6B5D45, -2.02, 0.711, -0.031, 0.121, 0.122, 1.18)
    for d in (15547, 15578):
        f = Lot(k, art, d, -5.75)
        f.block(0x685E4C, 0, 0, -0.45, 0.179, 0.19, 1.52)
        f.block(MILK, 0, 0, 0.633, 0.191, 0.202, 0.24)
        f.block(RED, -0.103, 0, 0.667, 0.021, 0.151, 0.133)


def scenery(k):
    art = Painted(k)
    walls = pictured(k, "WalloonFrontages")
    folk = pictured(k, "LiegeCrowd")
    forest = pictured(k, "ArdennesFoliage")
    paint = pictured(k, "FanLettering")
    signs = pictured(k, "RedouteBoards")
    remouchamps(k, art, walls, signs)
    churchyard(k, art, forest)
    railway(k, art)
    pasture(k, art, forest)
    valley(k, art, forest)
    camps(k, art, walls, signs)
    supporters(k, art, folk, signs, paint)
    motorway(k, art)
    crest(k, art, signs)
    horizon(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x72915B},
    "road_half_width": 3.6,
    "sky": [0xDAD4C4, 0xD3D8D6, 0xBFCDD3, 0xA1BBC9, 0x80A5BF],
    "haze": 0xBCC4C1,
    "light": [0xFFF0D8, 1.48],
    "fill": [0xE3EBF1, 0xABB49A],
    "sun_radius": 1.0,
    "sun_altitude": 0.61,
    "sun_azimuth": -0.72,
}
