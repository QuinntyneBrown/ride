"""Worthy Farm's festival trackway, measured in metres along a closed centreline."""

import itertools
import math
from bisect import bisect_right

from glastonbury_camp import campsite
from glastonbury_stages import stages
from worldkit import Painted, lin

LENGTH = 10515
PROFILE = (
    (0, 58),
    (700, 64),
    (1570, 88),
    (2500, 66),
    (3450, 60),
    (4630, 80),
    (5620, 65),
    (6890, 72),
    (7830, 99),
    (8750, 76),
    (9610, 68),
    (10515, 58),
)


def curve(t):
    return (
        math.cos(t) + 0.17 * math.sin(3 * t) + 0.072 * math.sin(6 * t),
        0.75 * math.sin(t) + 0.15 * math.cos(2 * t) + 0.055 * math.sin(5 * t),
    )


path = [curve(i * math.tau / 8192) for i in range(8193)]
chain = [0.0]
for a, b in itertools.pairwise(path):
    chain.append(chain[-1] + math.dist(a, b))
scale = LENGTH / chain[-1]


def position(d):
    s = d % LENGTH / scale
    i = min(len(path) - 2, bisect_right(chain, s) - 1)
    f = (s - chain[i]) / (chain[i + 1] - chain[i])
    a, b = path[i : i + 2]
    return (
        scale * (a[0] + f * (b[0] - a[0])),
        scale * (a[1] + f * (b[1] - a[1])),
        math.atan2(b[1] - a[1], b[0] - a[0]),
    )


def elevation(d):
    d %= LENGTH
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    samples = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, h = position(d)
        turn = position(d + 3)[2] - position(d - 3)[2]
        samples.append(
            {
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": h,
                "k": math.atan2(math.sin(turn), math.cos(turn)) / 6,
                "d": d,
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    return samples, stages, LENGTH, sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH, 0


def land(road, col, theme, bc):
    def height(x, y):
        _, i, gap = road.tree.find((x, y, 0))
        s = road.s[i]
        grade = min(1, max(0, (gap - 12) / 36))
        return s["z"] - 0.19 + grade * (gap * 0.078 + 1.4 * math.sin(x * 0.024 + y * 0.018))

    # Follow the verge closely and broaden the spacing towards the distant fields.
    mesh = bc.Builder("Somerset pasture", "terrain")
    mesh.colours = []
    mesh.uvs = []
    offsets = (-420, -270, -150, -85, -45, -24, -12, -7, -4, 0, 4, 7, 12, 24, 45, 85, 150, 270, 420)

    def row(d):
        x, y, h = position(d)
        return [
            (x - math.sin(h) * v, y + math.cos(h) * v, height(x - math.sin(h) * v, y + math.cos(h) * v))
            for v in offsets
        ]

    prev = row(0)
    for d in range(10, LENGTH + 10, 10):
        nxt = row(min(d, LENGTH))
        for j, v in enumerate(offsets[:-1]):
            # The inside of the tight bend doubles back under the outer pasture.
            # Keep the dense local verge there and discard the folded outer quads.
            if min(abs(v), abs(offsets[j + 1])) >= 85 and any(
                road.tree.find((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0))[2] < 55
                for a, b in ((prev[j], prev[j + 1]), (nxt[j], nxt[j + 1]))
                for t in (0, 0.25, 0.5, 0.75, 1)
            ):
                continue
            mesh.quad(prev[j], nxt[j], nxt[j + 1], prev[j + 1])
            e = min(d, LENGTH)
            u = offsets[j + 1]
            mesh.uvs.extend(((v, d - 10), (v, e), (u, e), (u, d - 10)))
            noise = math.sin(d * 0.031 + v) + 0.55 * math.sin(d * 0.091 - v * 0.43)
            colour = (
                (0xA6945B if abs(v) < 14 else 0x8CA350)
                if noise > 0
                else (0x82764C if abs(v) < 14 else 0x72974C)
            )
            mesh.colours.extend([lin(colour)] * 4)
        prev = nxt
    return mesh.build(col), height


def road_surface(road, st, length, col, bc):
    panels = bc.Builder("Laid trackway panels", "terrain")
    panels.colours = []
    shoulder = bc.Builder("Churned wheel ruts", "terrain")
    shoulder.colours = []
    panels.uvs = []
    shoulder.uvs = []

    def pt(d, l, z):
        x, y, h = position(d)
        return x - math.sin(h) * l, y + math.cos(h) * l, elevation(d) + z

    def strip(batch, d, end, a, b, z, tone):
        batch.quad(pt(d, a, z), pt(end, a, z), pt(end, b, z), pt(d, b, z))
        batch.colours.extend([lin(tone)] * 4)
        # An integral number of repeats over the loop, even where the
        # lead-in, start and run-out all share the same world position.
        repeat = 1.55 / 1.5 if batch is panels else 2.4 / 2.5
        batch.uvs.extend(((a, d * repeat), (a, end * repeat), (b, end * repeat), (b, d * repeat)))

    for i in range(math.ceil(length / 3)):
        d = i * 3
        end = min(d + 3, length)
        for side in (-1, 1):
            strip(
                shoulder,
                d,
                end,
                *sorted(
                    (
                        side * 3.8,
                        side * (7.38 if 1566 <= d <= 1596 and side > 0 else 6.45 + 0.28 * math.sin(i * 0.27)),
                    )
                ),
                0.004,
                0x66513C,
            )
            strip(shoulder, d, end, *sorted((side * 4.45, side * 4.72)), 0.012, 0x4D4036)
            if i % 21 < 7:
                strip(
                    shoulder, d, end, *sorted((side * 5.02, side * (5.6 + 0.12 * math.sin(i)))), 0.027, 0xA2A399
                )
        # Three parallel removable plates. The dark bedding remains visible at each joint.
        strip(panels, d, end, -3.87, 3.87, 0.025, 0x494840)
        for j in range(3):
            lo = -3.83 + j * 2.56
            hi = lo + 2.51
            tone = (0x93968C, 0xA1A397, 0x8D928A, 0xA8A99C, 0x969A90)[(i * 3 + j * 7) % 5]
            strip(panels, d + 0.035, end - 0.035, lo, hi, 0.049, tone)
            for side in (-1, 1):
                u = lo + 0.11 if side < 0 else hi - 0.19
                strip(panels, d + 0.17, d + 0.28, u, u + 0.08, 0.055, 0x474A46)
            # Cast pressed reinforcement beads at the front of selected plates.
            if i % 7 == 0 or any(abs(d - key) < 62 for key in (80, 1570, 3450, 5620, 7830, 10380)):
                strip(panels, d + 0.085, d + 0.103, lo + 0.08, hi - 0.08, 0.057, 0xC5C6AD)
                strip(panels, d + 0.104, d + 0.143, lo + 0.08, hi - 0.08, 0.053, 0x75705F)
    panels.build(col)
    shoulder.build(col)


class Festival:
    """Use a lane-relative frame so the lamp animation can share a stage origin."""

    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.light = Painted(k, "glint")
        self.rng = k.rng
        self.prints = Painted(k, "paint")
        self.prints.b.name = "FestivalPrint"
        self.prints.b.uvs = []

    def graphic(self, pts, region):
        self.prints.face(pts, (lin(0xFFFFFF),) * 4)
        left, top, right, bottom = region
        self.prints.b.uvs.extend([(left, bottom), (right, bottom), (right, top), (left, top)])

    def local(self, d, off):
        x, y, h = position(d)
        x -= off * math.sin(h)
        y += off * math.cos(h)
        return x, y, self.k.height_at(x, y), h

    def frame(self, d, off, angle=0, deck=None):
        x, y, z, h = self.local(d, off)
        h += angle
        if deck is not None:
            z = elevation(d) + deck

        def point(u, v, w):
            return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), z + w

        return point, h

    def rig(self, d, off, angle, deck=0):
        return self.frame(d, off, angle, deck)

    def bar(self, a, b, width, tone, model=None):
        model = model or self.art
        # Square-section steel member, including the diagonal web of each truss.
        dx, dy, dz = (b[i] - a[i] for i in range(3))
        n = math.sqrt(dx * dx + dy * dy + dz * dz)
        if n < 0.001:
            return
        t = (dx / n, dy / n, dz / n)
        r = math.hypot(t[0], t[1])
        u = (-t[1] / r, t[0] / r, 0) if r > 0.001 else (1, 0, 0)
        v = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0])

        def ring(p):
            return [
                tuple(p[i] + width * (a * u[i] + b * v[i]) / 2 for i in range(3))
                for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))
            ]

        ends = list(map(ring, (a, b)))
        for j in range(4):
            m = (j + 1) % 4
            model.face((ends[0][j], ends[0][m], ends[1][m], ends[1][j]), (tone,) * 4)


def audience(field):
    rng = field.rng
    art = field.art
    # Plant the crowd behind the fence in lines broadening across the fields.
    cloth = list(map(lin, (0xAE2561, 0xFAC356, 0x228483, 0x5574BC, 0x98B757, 0x4C436D, 0xE95936, 0xFAE7C2)))
    boots, cap = lin(0x293038), lin(0x472B28)
    skin = list(map(lin, (0xAF8066, 0xD5AA86, 0x946A50, 0xEFCCA4)))
    for station, side in ((214, -1), (3532, -1), (3578, 1), (5741, -1), (7936, 1)):
        for row in range(13):
            for col in range(16):
                if rng.random() < 0.23:
                    continue
                d = station - 19 - 2.5 * row + rng.uniform(-0.74, 0.74)
                if side == 1 and d < 3553 or station == 7936 and col < 4:
                    continue
                if station == 5741 and row < 3:
                    continue
                off = side * (9 + 1.83 * col + rng.uniform(-0.54, 0.54))
                x, y, z, _h = field.local(d, off)
                z -= 0.1
                a = rng.uniform(0.83, 1.17)
                top = rng.choice(cloth)
                for step in (-1, 1):
                    art.tube(
                        (x + 0.084 * step, y + 0.07 * step, z - 0.12), 0.08, 0.11, 0.95 * a, boots, boots, 4
                    )
                art.tube((x, y, z + 0.71 * a), 0.24, 0.27, 0.73 * a, top, top, 5, top)
                face = rng.choice(skin)
                art.tube((x, y, z + 1.39 * a), 0.147, 0.16, 0.29 * a, face, face, 6, cap)
                hat = top if rng.random() < 0.3 else cap
                art.tube((x, y, z + 1.6 * a), 0.18, 0.13, 0.14 * a, hat, hat, 6, hat)
                if rng.random() < 0.24:
                    field.bar((x, y, z + 1.26 * a), (x + 0.1, y + 0.41, z + 1.9 * a), 0.115, top)
                    art.tube((x + 0.1, y + 0.41, z + 1.9 * a), 0.074, 0.07, 0.16, face, face, 5, face)


def scenery(k):
    field = Festival(k)
    art, rng, bar, frame, local = field.art, field.rng, field.bar, field.frame, field.local
    steel, dark = lin(0x677573), lin(0x303B3D)
    stages(field)
    campsite(field, LENGTH)
    audience(field)
    # Hedgerows divide the campsites. The fixed Tor closes the long view behind them.
    for d in range(0, LENGTH, 17):
        for side in (-1, 1):
            if (d // 180) % 5 == 0:
                continue
            x, y, z, h = local(d, side * (70 + 9 * math.sin(d / 80)))
            art.tube((x, y, z - 0.28), 4.1, 3.2, 2.5, lin(0x546348), lin(0x6F8151), 8)
            if (d // 17) % 8 == 0:
                k.broadleaf(x, y, z, rng.uniform(0.78, 1.15))
    pt, h = frame(1875, 104)
    art.tube(pt(0, 0, -9), 101, 98, 9, lin(0x556332), lin(0x697C42), 36)
    for i in range(8):
        r = 9.4 + 88.6 * (1 - i / 8) ** 1.39
        art.tube(
            pt(0, 0, i * 5.2), r, 9.4 + 88.6 * (1 - (i + 1) / 8) ** 1.39, 5.2, lin(0x71834D), lin(0x87965A), 36
        )
    art.tube(pt(0, 0, 41.6), 9.4, 6, 0.37, lin(0x71834D), lin(0x87965A), 36, lin(0x87965A))
    art.box(pt(0, 0, 41), (6.5, 5.4, 13), h, lin(0x928878))
    for x in (-3, 3):
        for y in (-2.5, 2.5):
            art.box(pt(x, y, 41), (0.9, 0.9, 15), h, lin(0xA19783))
    for side in (-1, 1):
        for y in (-1.4, 1.4):
            art.box(pt(3.23 * side, y, 48.6), (0.14, 1.26, 3.82), h, dark)
        art.box(pt(3.24 * side, 0, 41.62), (0.19, 2.93, 5.05), h, dark)
    # Patchwork pastures extend beyond the campsite. Taller ridges carry clumps of trees.
    for d in range(0, LENGTH, 78):
        for side in (-1, 1):
            x, y, z, h = local(d, side * (220 + 45 * math.sin(d / 260)))
            if k.road.tree.find((x, y, 0))[2] < 92:
                continue
            height = 12 + 7 * math.sin(d / 180) + 5 * math.cos(d / 81)
            art.tube((x, y, z - 7), 78, 40, height, lin(0x727D54), lin(0x889461), 11)
            art.tube((x, y, z - 7 + height), 40, 3, 5, lin(0x889461), lin(0x889461), 11)
            if d % 3 == 0:
                k.broadleaf(x, y, z - 3 + height, 0.86)
    bulbs = Painted(k, "neon-amber")
    bulbs.b.name = "FestivalBulbs"
    for d in (
        list(range(0, 81, 17))
        + list(range(242, 291, 17))
        + list(range(3240, 3450, 17))
        + list(range(3540, 3610, 17))
        + list(range(10160, 10380, 17))
        + list(range(10440, 10510, 17))
    ):
        a, h = frame(d, -6.8)
        b, _ = frame(d, 6.8)
        for end in (a, b):
            bar(end(0, 0, 0), end(0, 0, 6.4), 0.16, steel)
        start = a(0, 0, 6.3)
        end = b(0, 0, 6.3)
        prev = start
        for j in range(1, 17):
            f = j / 16
            cord = tuple(
                start[i] * (1 - f) + end[i] * f - (0.95 * math.sin(math.pi * f) if i == 2 else 0)
                for i in range(3)
            )
            bar(prev, cord, 0.055, dark)
            prev = cord
            if j < 16:
                x, y, z = cord
                bulbs.tube((x, y, z - 0.24), 0.092, 0.13, 0.21, lin(0xFFF4AE), lin(0xFFFFCD), 7)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road_surface,
    "land": {"mid": 0x80905A},
    "terrain": {"sea": False},
    "wet": 0.46,
    "sky": [0xFF9541, 0xDC588F, 0x7C4DA6, 0x493886, 0x1C2561],
    "haze": 0xF1A06C,
    "light": [0xFFD794, 2.42],
    "fill": [0xFFECE8, 0xA17186],
    "sun_altitude": 0.31,
    "sun_azimuth": 2.45,
    "palette": {"asphalt": 0x8C928B, "paint": 0xE4DEBB},
}
