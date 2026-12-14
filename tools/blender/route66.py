"""Arizona Route 66 from the Painted Desert and Holbrook to Sitgreaves Pass."""

import bisect
import math

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 900),
    (650, 904),
    (1160, 911),
    (1650, 906),
    (2250, 902),
    (2640, 910),
    (3100, 914),
    (3860, 907),
    (4570, 919),
    (5130, 924),
    (5800, 917),
    (6200, 927),
    (6600, 947),
    (7000, 966),
    (7260, 975),
    (7660, 992),
    (8000, 986),
)


def level(d):
    i = max(0, min(len(PROFILE) - 2, bisect.bisect_right(PROFILE, (d, math.inf)) - 1))
    (a, z), (b, w) = PROFILE[i : i + 2]
    return z + (w - z) * max(0, min(1, (d - a) / (b - a)))


def bearing(d):
    return 0.046 * math.sin(d / 420) * smooth(600, 1450, d) + smooth(5900, 6950, d) * (
        0.44 * math.sin(d / 210) + 0.19 * math.sin(d / 84)
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = bearing(d)
        z = level(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * (level(d + bc.STEP) - z) / bc.STEP,
            }
        )
        mid = bearing(d + bc.STEP / 2)
        x += bc.STEP * math.cos(mid)
        y += bc.STEP * math.sin(mid)
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    surf = bc.Builder("ArizonaHighway", "terrain")
    surf.colours = []
    surf.uvs = []
    paint = bc.Builder("HighwayStriping", "terrain")
    paint.colours = []
    for i in range(len(r.s) - 1):
        d = r.s[i]["d"]
        pts = [(j, v) for j, v in ((i, -4.33), (i + 1, -4.33), (i + 1, 4.33), (i, 4.33))]
        picture(surf, [r.at(j, v, 0.094) for j, v in pts], [(v / 5.2, r.s[j]["d"] / 5.2) for j, v in pts])
        for v, w, c in (
            (-3.86, 0.095, 0xD5CFC0),
            (3.86, 0.095, 0xD5CFC0),
            (-0.17, 0.115, 0xDBB456),
            (0.055, 0.115, 0xDCB255),
        ):
            if 7180 < d < 7410 or (d > 6000 and abs(v) > 1):
                continue
            if v > 0 and w > 0.1 and d < 5950 and int(d // 8) % 2:
                continue
            paint.quad(
                r.at(i, v, 0.107), r.at(i + 1, v, 0.107), r.at(i + 1, v + w, 0.107), r.at(i, v + w, 0.107)
            )
            paint.colours.extend([lin(c)] * 4)
    surf.build(col)
    paint.build(col)


def tile(mesh, pts, index, cols, rows):
    u = index % cols / cols
    v = 1 - (index // cols + 1) / rows
    picture(
        mesh,
        pts,
        (
            (u + 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 1 / rows - 0.002),
            (u + 0.002, v + 1 / rows - 0.002),
        ),
    )


def land(r, col, theme, bc):
    mesh = bc.Builder("PaintedDesert", "terrain")
    shoulders = bc.Builder("BlackMountains", "peaks")
    shoulders.colours = []
    mesh.colours = []

    # Far offsets follow the axis of the valley. Projecting them on the instantaneous
    # tangent would fold the mountains back over the road at the bends on the pass.
    def ground(d, v):
        a = abs(v)
        ripple = math.sin(d / 84 + v / 35) * 1.82 + math.cos(d / 230 - v / 44) * 2.6
        shoulder = smooth(12, 87, a)
        pass_wall = smooth(5830, 6590, d) * (1 - smooth(7540, 7890, d))
        slope = smooth(18, 213, a) * (56 + 22 * math.sin(d / 74 + v / 85) + 14 * math.cos(d / 37 - v / 55))
        return level(d) - 0.31 + shoulder * ripple + pass_wall * slope

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        return ground(p["d"], v)

    offsets = (
        -1850,
        -780,
        -490,
        -315,
        -226,
        -151,
        -92,
        -63,
        -45,
        -26,
        -14,
        -8,
        -4,
        0,
        4,
        8,
        14,
        26,
        45,
        63,
        92,
        151,
        226,
        315,
        490,
        780,
        1850,
    )
    last = None
    for i in range(0, len(r.s), 2):
        p = r.s[i]
        d = p["d"]
        row = []
        for v in offsets:
            x, y, _ = r.at(i, v)
            t = smooth(18, 110, abs(v))
            x += t * (p["x"] - x)
            y += t * (p["y"] + v - y)
            n = math.sin(d / 62 + v / 57) + math.cos(d / 29 - v / 23) * 0.63 + math.sin(d / 7 + v / 5) * 0.17
            tones = (0xC69369, 0xC9A474, 0xD4AF82) if d < 1610 else (0xB69262, 0xC19D69, 0xC6A47C)
            if d > 5400:
                tones = (0xA3836A, 0xB18A62, 0x9C775B)
            if d > 6010 and abs(v) > 28:
                tones = (0x79544B, 0x8A6657, 0x946F54)
            tone = 0xBF9C7B if abs(v) < 8 else tones[0 if n > 0.56 else 1 if n > -0.34 else 2]
            row.append(((x, y, ground(d, v)), lin(tone)))
        if last:
            for j in range(len(offsets) - 1):
                pts = (last[j], row[j], row[j + 1], last[j + 1])
                # At the pass, the rock walls and their feet need the same atmospheric
                # treatment. Otherwise the lower slopes turn white before the plugs.
                out = shoulders if d > 5750 and abs(offsets[j] + offsets[j + 1]) >= 39 else mesh
                out.quad(*[p for p, c in pts])
                out.colours.extend(c for p, c in pts)
        last = row
    shoulders.build(col)
    return mesh.build(col), height


def relief(k):
    """Overlapping Chinle beds give way to rounded hills, then the volcanic plugs of the pass."""
    ridge = Painted(k, "peaks")
    rng = k.rng

    def formation(d, v, width, depth, tall, profile, tones, spurs=17, lean=0):
        x, y, z = k.road.pos(d, v)
        rough = [rng.uniform(0.79, 1.13) for j in range(spurs)]
        crest = [rng.uniform(-0.06, 0.04) for j in range(spurs)]

        def ring(scale, rise):
            pts = []
            for j, radius in enumerate(rough):
                a = math.tau * j / spurs
                pts.append(
                    (
                        x + width * (radius * scale * math.cos(a) + lean * max(0, rise)),
                        y + depth * radius * scale * math.sin(a),
                        z + tall * (rise + crest[j] * max(0, rise) ** 3),
                    )
                )
            return pts

        prev = ring(1.11, -207 / tall)
        for (size, rise), tone in zip(profile, tones, strict=True):
            row = ring(size, rise)
            for j in range(spurs):
                shade = 0.66 + 0.29 * rough[j] + 0.16 * math.sin(j * 1.857)
                c = tuple(min(1, a * shade) for a in lin(tone)[:3]) + (1,)
                top = tuple(min(1, a * 1.17) for a in c[:3]) + (1,)
                ridge.face((prev[j - 1], prev[j], row[j], row[j - 1]), (c, c, top, top))
            prev = row
        ridge.face(prev, (lin(tones[-1]),) * spurs)

    # Close the gaps between the distant buttes with two ranges of weathered foothills.
    # The terrain tiles fade away sooner than the peaks on Low.
    for side in (-1, 1):
        last = None
        for d in range(-430, 8800, 49):
            x, y, z = k.road.pos(max(0, min(d, 8000)), 0)
            x += min(0, d) + max(0, d - 8000)
            phase = d / 161 + side * 2
            y += side * (660 + 36 * math.sin(phase))
            h = 78 + 39 * math.sin(phase) + 17 * math.sin(d / 54) + 7 * math.cos(d / 13)
            pts = [(x, y - side * 191, z - 147), (x, y - side * 85, z + 0.5 * h), (x, y, z + h)]
            if last:
                for i, (a, b) in enumerate(((0xA47A67, 0x96756A), (0x96756A, 0xAB8A84))):
                    ridge.face(
                        [last[i], pts[i], pts[i + 1], last[i + 1]][::side],
                        [lin(a), lin(a), lin(b), lin(b)][::side],
                    )
            last = pts
    x, y, z = k.road.pos(8000, 0)
    last = None
    for j in range(-18, 19):
        h = 130 + 31 * math.sin(j / 2) + 24 * math.cos(j * 1.8)
        edge = [(x + 312, y + j * 51, z - 253), (x + 419, y + j * 51, z + h)]
        if last:
            ridge.face(
                [last[0], last[1], edge[1], edge[0]],
                [lin(0x8A6050), lin(0x96685A), lin(0x986B61), lin(0x8A6050)],
            )
        last = edge

    cone = (
        (1, 0.04),
        (0.77, 0.21),
        (0.69, 0.28),
        (0.54, 0.44),
        (0.48, 0.53),
        (0.33, 0.72),
        (0.19, 0.9),
        (0.09, 0.982),
    )
    violet = (0x88505A, 0x765160, 0xD1A78F, 0x8E6F7D, 0xCBA99E, 0xB18487, 0xE1B58F, 0xC8A07A)
    ochre = (0x974936, 0xB26749, 0xDEB48C, 0x916A64, 0xCBA689, 0xCC5835, 0xEBAD7B, 0xF1C18E)
    # Keep the bands nearly level within each group of neighbouring hills.
    for side in (-1, 1):
        for d in range(120, 1330, 158):
            w = rng.uniform(73, 138)
            for j in range(2):
                formation(
                    d + j * 64,
                    side * rng.uniform(141, 235),
                    w,
                    w * 0.8,
                    w * rng.uniform(0.48, 0.68),
                    cone,
                    ochre if side < 0 or d < 240 else violet,
                    17,
                    0.14 * (-1) ** j,
                )
    ledges = ((1, 0.08), (0.64, 0.51), (0.55, 0.6), (0.51, 0.68), (0.48, 0.75), (0.45, 0.96), (0.43, 1))
    brown = (0x936144, 0xB47250, 0xC78862, 0x984C37, 0xCE7149, 0xB34F30, 0xDF8754)
    for side in (-1, 1):
        for d in range(480, 5750, 309):
            formation(
                d,
                side * rng.uniform(398, 700),
                rng.uniform(221, 438),
                211,
                rng.uniform(84, 173),
                ledges,
                brown if d < 2190 else (0x98654E, 0x90685B, 0xA87B6B, 0x89625F, 0xB3907F, 0x906B67, 0xA07867),
            )
    plug = ((1, 0.02), (0.61, 0.41), (0.43, 0.53), (0.31, 0.68), (0.27, 0.83), (0.19, 0.96), (0.08, 1))
    basalt = (0x866151, 0x885840, 0x996141, 0x78493B, 0x804234, 0x934834, 0xA45E3B)
    for d in range(4880, 8170, 242):
        for side in (-1, 1):
            formation(
                d,
                side * rng.uniform(382, 638),
                336,
                217,
                rng.uniform(145, 299),
                plug,
                basalt,
                15,
                rng.uniform(-0.21, 0.17),
            )
    for d, v, tall in (
        (5980, -246, 163),
        (6830, 198, 138),
        (8015, -184, 196),
        (8124, -175, 164),
        (8156, 170, 184),
        (7980, 250, 236),
    ):
        formation(d, v, 126, 84, tall, plug, basalt, 17, 0.12)
    formation(
        7475,
        235,
        115,
        93,
        199,
        plug,
        (0x936851, 0x9C6741, 0xAC7556, 0xB4774E, 0xD69861, 0xD79867, 0xF6BF77),
        17,
        0.24,
    )


class Plot:
    """A level frontage. Local x goes right as seen from the road, y goes into the lot."""

    def __init__(self, scene, d, v, up=0.05, yaw=None):
        self.s = scene
        self.art = scene.art
        self.origin, self.h = site(scene.k, d, v)
        self.distance = abs(v)
        self.grade = level(d + 0.5) - level(d - 0.5)
        self.z = up
        self.yaw = (0 if v > 0 else math.pi) if yaw is None else yaw
        self.c, self.sn = math.cos(self.yaw), math.sin(self.yaw)

    def at(self, x, y, z=0):
        return self.origin(self.c * x - self.sn * y, self.sn * x + self.c * y, z + self.z)

    def box(self, x, y, z, w, depth, height, c, a=0):
        self.art.box(self.at(x, y, z), (w, depth, height), self.h + self.yaw + a, lin(c))

    def post(self, x, y, z, r, height, c, top=None, n=8):
        tone = lin(c)
        self.art.tube(self.at(x, y, z), r, r if top is None else top, height, tone, tone, n, tone)

    def bar(self, a, b, w, c):
        beam(self.art, self.at(*a), self.at(*b), w, lin(c))

    def face(self, pts, c):
        self.art.face([self.at(*p) for p in pts], (lin(c),) * len(pts))

    def label(self, x, y, z, w, h, index, a=0, sheet=None):
        ca, sa = math.cos(a), math.sin(a)
        mesh, cols, rows = sheet or (self.s.signs[0], 4, 16)
        if sheet is None:
            index += 32
        tile(
            mesh,
            [
                self.at(x + t * ca, y + t * sa, z + up)
                for t, up in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))
            ],
            index,
            cols,
            rows,
        )

    def disk(self, x, y, z, r, c, n=14):
        self.face(
            [(x + r * math.cos(j * math.tau / n), y, z + r * math.sin(j * math.tau / n)) for j in range(n)], c
        )

    def apron(self, w, depth, c=0xC3AC90):
        # Keep the shop floor level. Fan the edges down to the shoulder,
        # allowing for the grade across a long forecourt.
        a = w / 2
        b = min(self.distance - 4.67, 4)
        bank = min(b * 0.56, 2.86) if b > 2 else 0
        self.box(0, (depth - bank) / 2, -2.7, w, depth + bank, 2.7, c)
        for sign in (-1, 1):
            u, v = sign * a, sign * (a + max(2.3, w * 0.059))
            z = -0.49 - self.z + min(0, self.grade * self.c * v)
            self.face([(u, -bank, 0), (v, -bank, z), (v, depth, -2.7), (u, depth, 0)][::sign], c)
            if b > 0:
                self.face([(v, -b, z), (v, -bank, z), (u, -bank, 0)][::sign], c)
        if b > 0:
            v = a + max(2.3, w * 0.059)
            z = -0.49 - self.z
            self.face(
                [
                    (-v, -b, z + min(0, -self.grade * self.c * v)),
                    (v, -b, z + min(0, self.grade * self.c * v)),
                    (a, -bank, 0),
                    (-a, -bank, 0),
                ],
                c,
            )

    def windows(self, x, y, z, w, h, cols=2, rows=2, trim=0xD9B884):
        self.box(x, y, z, w, 0.097, h, trim)
        self.box(x, y - 0.069, z + 0.1, w - 0.18, 0.06, h - 0.2, 0x244351)
        for j in range(1, cols):
            self.box(x - w / 2 + j * w / cols, y - 0.121, z + 0.09, 0.05, 0.05, h - 0.18, trim)
        for i in range(1, rows):
            self.box(x, y - 0.115, z + i * h / rows, w, 0.05, 0.045, trim)

    def tree(self, x, y, size):
        self.post(x, y, -0.56, 0.067 * size, size * 0.78, 0x64412E, 0.029 * size, 6)
        self.shade(x, y, size * 0.32, size * 0.21)
        leaves = (0xA59A3D, 0x8E8F2C, 0x878752, 0xABB451)
        for j in range(9):
            a = math.tau * j / 9
            reach = size * (0.181 + 0.076 * math.cos(2.18 * j))
            u, v = x + math.cos(a) * reach, y + math.sin(a) * reach
            h = size * (0.712 + 0.103 * math.sin(2.78 * j) + 0.037 * math.sin(x))
            radius = size * (0.171 + 0.045 * math.cos(1.6 * j))
            self.bar((x, y, size * 0.32), (u, v, h), size * 0.03, 0x6E5435)
            self.post(u, v, h - 0.162 * size, 0.091 * size, 0.162 * size, 0x75733A, radius, 6)
            self.post(u, v, h, radius, 0.18 * size, leaves[j % 4], 0.065 * size, 6)
        self.post(x, y, size * 0.716, 0.219 * size, size * 0.307, 0x8A9842, size * 0.075, 7)

    def shade(self, x, y, w, d):
        self.face(
            [(x + w * math.cos(t * math.pi / 8), y + d * math.sin(t * math.pi / 8), 0.016) for t in range(16)],
            0x866349,
        )

    def sedan(self, x, y, tint, kind="coupe", a=0):
        """Parked in local X with a four-door, pickup, wagon or open silhouette."""

        def turn(u, v):
            return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)

        def b(u, v, z, w, dep, h, c):
            self.box(*turn(u, v), z, w, dep, h, c, a)

        cream, trim = 0xF9EAD0, 0xB6C3C2
        b(0, 0, 0.013, 4.79, 1.86, 0.032, 0x70523C)
        b(0, 0, 0.33, 4.74, 1.76, 0.56, tint)
        b(-1.66, 0, 0.83, 1.36, 1.58, 0.14, tint)
        if kind != "open":
            wid = {"wagon": 3.2, "pickup": 1.48}.get(kind, 2.1)
            mx = wid / 2 - 0.95
            b(mx, 0, 0.89, wid, 1.59, 0.58, 0x36565C)
            b(mx, 0, 1.47, wid + 0.09, 1.68, 0.112, cream if kind != "pickup" else tint)
            for u in (-0.92, mx, mx + wid * 0.49):
                b(u, 0, 0.886, 0.079, 1.621, 0.582, trim)
        else:
            b(-0.78, 0, 0.86, 0.098, 1.62, 0.44, 0x49919E)
            b(0.36, 0, 0.85, 0.25, 1.42, 0.24, cream)
        for end in (-1, 1):
            b(end * 2.365, 0, 0.38, 0.154, 1.826, 0.17, trim)
            b(0, 0.891 * end, 0.742, 4.57, 0.036, 0.069, cream)
            b(1.64, 0.765 * end, 0.89, 1.38, 0.185, 0.19, tint)
            b(-2.378, 0.643 * end, 0.63, 0.085, 0.258, 0.229, cream)
            b(2.348, 0.749 * end, 0.723, 0.075, 0.207, 0.176, 0xB02119)
            for axle in (-1.49, 1.43):
                for v, r, c in ((0.91, 0.363, 0x282727), (0.93, 0.281, cream), (0.948, 0.17, 0x799498)):
                    pts = []
                    for i in range(12):
                        t = math.tau * i / 12
                        pts.append((*turn(axle + r * math.cos(t), v * end), 0.37 + r * math.sin(t)))
                    self.face(pts if end < 0 else pts[::-1], c)
        if kind == "pickup":
            b(1.5, 0, 0.87, 1.41, 1.3, 0.058, 0x5C412E)
            b(2.319, 0, 0.88, 0.075, 1.59, 0.187, tint)
        b(-2.4, 0, 0.535, 0.07, 0.952, 0.266, 0x363638)
        b(-2.45, 0, 0.654, 0.053, 0.934, 0.043, trim)


LOTS = (
    (94, 135),
    (222, 292),
    (1060, 1270),
    (1710, 1820),
    (2395, 2844),
    (3780, 3975),
    (4835, 5330),
    (5790, 5940),
    (7110, 7480),
)


class Roadside:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.shops = (pictured(k, "MotherRoadShops"), 2, 2)
        self.signs = (pictured(k, "HighwayShields"), 2, 8)
        self.plants = (pictured(k, "ArizonaScrub"), 3, 2)

    def vegetation(self):
        k = self.k
        rng = k.rng
        for d in range(-40, 8120, 3):
            for side in (-1, 1):
                v = side * (7.33 + 60 * rng.random() ** 1.65)
                if abs(v) < 53 and any(a < d < b for a, b in LOTS):
                    continue
                if side > 0 and 840 < d < 1460 and abs(v) > 47:
                    continue
                p = Plot(self, d, v, 0, 0)
                x, y, z = p.at(0, 0)
                base = k.height_at(x, y) - z
                idx = rng.choice((1, 1, 1, 0) if d < 2080 else (0, 1, 0, 1, 2) if d < 5540 else (0, 1, 2, 2))
                tall = rng.uniform(0.67, 1.64)
                if idx == 0 and 1950 < d < 4620:
                    tall *= 1.8
                w = tall * (1.64 if idx != 2 else 0.91)
                # Keep the half-texel border and bottom row of the pump atlas off the bushes.
                for a in (0.84, 2.32):
                    axis = (w * math.cos(a), w * math.sin(a))
                    vertices = [
                        p.at(t * axis[0], t * axis[1], base + up)
                        for t, up in ((-0.5, -0.09), (0.5, -0.09), (0.5, tall), (-0.5, tall))
                    ]
                    u = idx / 3
                    picture(
                        self.plants[0],
                        vertices,
                        ((u + 0.006, 0.574), (u + 0.326, 0.574), (u + 0.326, 0.994), (u + 0.006, 0.994)),
                    )
                if abs(v) < 14:
                    p.face(
                        [
                            (-0.41, -0.24, base + 0.025),
                            (0.48, -0.14, base + 0.025),
                            (0.59, 0.23, base + 0.025),
                            (-0.38, 0.19, base + 0.025),
                        ],
                        0x926F4E,
                    )
        # Fringe the shoulders in uneven colonies of saltbush and yucca.
        for d in range(-28, 8040, 7):
            if any(a < d < b for a, b in LOTS if a != 94):
                continue
            side = -1 if math.sin(277 * d) > 0 else 1
            size = 0.65 + 0.209 * math.cos(d * 119)
            p = Plot(self, d, side * (8.35 + 1.67 * math.sin(34 * d)), -0.31)
            # Split the contours of small clumps with intersecting leafy cutouts.
            index = 0 if d % 3 == 0 else 1
            for i in range(2):
                x, y = 1.22 * i, 0.43 * math.cos(21 * i)
                s = size * (1 + 0.19 * math.sin(i * 53 + d))
                p.label(x, y, -0.09, 1.76 * s, s, index, 0.67 * i + 0.92, self.plants)
                p.label(x, y, -0.09, 1.64 * s, s, index, -1.06 + 0.09 * i, self.plants)
            p.face(
                [(-0.52, -0.24, 0.03), (1.61, -0.41, 0.03), (1.92, 0.23, 0.03), (-0.72, 0.48, 0.03)], 0x916C50
            )
            if d % 3 == 0:
                for j in range(11):
                    t = j * 2.39996
                    r = 0.28 + 0.025 * j
                    z = 1.41 - 1.45 * r
                    ax, ay = 0.066 * math.cos(t), 0.066 * math.sin(t)
                    p.face(
                        [(-1 - ay, ax, 0), (-1 + ay, -ax, 0), (-1 + r * math.cos(t), r * math.sin(t), z)],
                        0x697B45 if j % 2 else 0x8E9D61,
                    )
        for d in range(-45, 8106, 2):
            side = rng.choice((-1, 1))
            v = side * rng.uniform(4.7, 17)
            if any(a < d < b for a, b in LOTS):
                continue
            x, y, _ = k.road.pos(d, v)
            z = k.height_at(x, y)
            r = rng.uniform(0.056, 0.27)
            shade = lin(rng.choice((0x986349, 0xA87558, 0xD6AC75, 0x976C4C)))
            self.art.face(
                (
                    (x - r, y - r * 0.52, z + 0.024),
                    (x + r * 0.61, y - r, z + 0.026),
                    (x + r, y + r * 0.71, z + 0.025),
                    (x - r * 0.65, y + r, z + 0.026),
                ),
                (shade,) * 4,
            )
            if r > 0.233 and abs(v) > 5.6:
                self.art.tube((x, y, z - 0.086), r, r * 0.53, r * 0.79, shade, lin(0xBC906B), 5, shade)
        # Broken rock faces leave the outside of each bend open to the valley.
        for d in range(6100, 7710, 9):
            if 7070 < d < 7510:
                continue
            side = 1 if math.cos(d / 62) > 0 else -1
            p = Plot(self, d, side * rng.uniform(18, 22), -0.7)
            scale = rng.uniform(3, 6)
            for j in range(3):
                c = rng.choice((0x7E4E3F, 0x945C47, 0x774739, 0x926047))
                p.post(0, j * 5, -2, scale, rng.uniform(3, 7) + j * 4, c, scale * 0.65, 6)

    def highway(self):
        k = self.k
        wood = 0x775135
        previous = None
        for d in range(-36, 8080, 49):
            town = any(a < d < b for a, b in LOTS)
            if (town and d > 140) or 5940 < d < 7520:
                previous = None
                continue
            p = Plot(self, d, 10.8, -0.37, 0)
            p.post(0, 0, 0, 0.14, 8.02, wood, 0.091, 6)
            p.box(0, 0, 7.49, 0.147, 3.02, 0.168, wood)
            for a in [-1, 1]:
                p.bar((0, 0, 6.82), (0, a * 0.98, 7.5), 0.084, wood)
            anchors = [p.at(0, i, 7.77) for i in (-1.26, 0, 1.26)]
            if previous and d > 600:
                for a, b in zip(previous, anchors, strict=True):
                    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 - 0.88)
                    beam(self.art, a, mid, 0.028, lin(0x4A4746))
                    beam(self.art, mid, b, 0.028, lin(0x4A4746))
            previous = anchors
        for d in range(-31, 8050, 14):
            if any(a - 14 < d < b for a, b in LOTS) or d > 5910:
                continue
            p = Plot(self, d, -10.1, -0.37, 0)
            p.box(0, 0, 0, 0.14, 0.149, 1.53, wood)
            for h in (0.49, 1.15):
                beam(self.art, p.at(0, 0, h), k.road.pos(d + 14, -10.1, h - 0.37), 0.03, lin(0x806C55))
        for d in (84.25, 558, 1520, 2850, 3974, 5040, 5870, 6745, 7687):
            # The stencil follows the bend and the road grade, on the right of the centre line.
            corners = ((0, 0.08), (0, -3.88), (6.65, -3.88), (6.65, 0.08))
            tile(self.signs[0], [k.road.pos(d + u, v, 0.141) for u, v in corners], 0, 2, 8)
        for d in (91, 1087, 2581, 3872, 5098, 5741, 7045, 7790):
            p = Plot(self, d, -5.87, -0.396, -math.pi / 2)
            p.box(0, 0, 0, 0.106, 0.12, 2.85, 0x8C8781)
            p.label(0, -0.081, 1.34, 1.79, 1.79, 1, sheet=self.signs)
        for j in range(5):
            p = Plot(self, 2430 + 30.48 * j, -6.66, -0.42, -math.pi / 2)
            for x in (-0.866, 0.866):
                p.box(x, 0, 0, 0.093, 0.134, 1.77, 0x90664C)
            p.label(0, -0.091, 0.94, 2.37, 1.043, 3 + j, sheet=self.signs)
        # The body on display has no wheels or glass. Face the radiator towards the approach.
        p = Plot(self, 253, -10.4, -0.263, 0.343)
        p.apron(8, 5)
        rust = 0x743822
        p.box(0, 1.91, 0.18, 3.97, 1.42, 0.62, rust)
        p.box(-1.35, 1.91, 0.68, 1.46, 1.201, 0.54, 0x673322)
        for u in (-0.62, 0.39, 1.73):
            for y in (1.26, 2.56):
                p.box(u, y, 0.77, 0.096, 0.117, 1.11, rust)
        p.box(0.584, 1.91, 1.777, 2.7, 1.49, 0.123, 0x572D20)
        p.box(-2.087, 1.91, 0.289, 0.092, 1.02, 0.832, 0x322425)
        p.box(-2.15, 1.91, 0.218, 0.09, 2.05, 0.106, 0xBDA381)
        for x in (-1.39, 1.45):
            for side in (1, -1):
                y = 1.91 + 0.846 * side
                p.box(x, y, 0.013, 0.32, 0.34, 0.33, 0x71624F)
                for j in range(9):
                    a = j * math.pi / 8
                    p.box(x + 0.518 * math.cos(a), y, 0.28 + 0.56 * math.sin(a), 0.21, 0.42, 0.133, 0x783E2C)

    def holbrook(self):
        # Level grade through the yard, high enough to carry the end units above the prairie.
        p = Plot(self, 1160, 69, 0)
        p.box(0, 0, -7, 509, 6.8, 7.083, 0x776453)
        for i in range(-242, 248, 2):
            p.box(i, 0, 0.079, 0.243, 3.31, 0.086, 0x4A3E33)
        for y in (-0.718, 0.718):
            p.box(0, y, 0.137, 507, 0.095, 0.109, 0x534A48)
        p = Plot(self, 1161, 6, 0.213)
        p.apron(118, 55)
        for x in (-43, 43):
            p.box(x, 26, 0.005, 1.14, 39, 0.054, 0xE1D7BF)
        p.box(0, 37.4, 0.009, 81, 1.16, 0.051, 0xDFCFAD)
        red, white = 0xC02927, 0xFFF8ED
        # Seven cabins on the far edge, four returning on either side of the forecourt.
        cells = [(16 * j, 46, 0) for j in range(-3, 4)]
        cells.extend((side * 50, 6 + 10 * j, -side * math.pi / 2) for side in (-1, 1) for j in range(4))
        for i, (x, y, a) in enumerate(cells):
            p.shade(x, y, 3.87, 3.48)
            p.post(x, y, 0.01, 3.2, 7.87, white, 0.219, 16)
            p.post(x, y, 7.87, 0.219, 0.516, red, 0.056, 16)
            for j in range(4):
                t = j * math.pi / 2
                p.bar(
                    (x - 0.151 * math.cos(t), y - 0.151 * math.sin(t), 7.81),
                    (x + 0.485 * math.cos(t), y + 0.485 * math.sin(t), 8.97),
                    0.068,
                    0xE1BD7F,
                )

            def edge(j, h, cx=x, cy=y):
                t = j * math.pi / 8
                r = 3.235 - h * 0.379
                return cx + r * math.cos(t), cy + r * math.sin(t), h

            for j in range(16):
                h = 3.49 + (j % 2) * 0.354
                z = 3.844 - (j % 2) * 0.354
                p.face([edge(j, h), edge(j + 1, z), edge(j + 1, z + 0.102), edge(j, h + 0.102)], red)
            # Tilted flap and two diamond windows set against the taper.
            c, s = math.cos(a), math.sin(a)
            p.box(x + 2.87 * s, y - 2.87 * c, 0, 1.432, 0.966, 2.12, white, a)
            p.box(x + 3.364 * s, y - 3.364 * c, 0, 1.071, 0.048, 1.951, 0x6E4433, a)
            for side in (-1, 1):

                def diamond(r, cx=x, cy=y, sign=side, c=c, s=s):
                    return [
                        (
                            cx + sign * c * (3.277 - 0.379 * z) + s * u,
                            cy + sign * s * (3.277 - 0.379 * z) - c * u,
                            z,
                        )
                        for u, z in ((-r, 1.55), (0, 1.55 - r), (r, 1.55), (0, 1.55 + r))
                    ]

                pts = diamond(0.581)
                p.face(pts if side < 0 else pts[::-1], red)
                pane = [(u + 0.066 * c * side, v + 0.066 * s * side, z) for u, v, z in diamond(0.424)]
                p.face(pane if side < 0 else pane[::-1], 0x264555)
            if i < 6:
                p.post(x + 8, y - 2, 0.014, 1.62, 4.58, 0x374929, 0.243, 9)
            if i % 2 == 0:
                p.sedan(
                    x + 6.46 * s,
                    y - 6.46 * c,
                    (0x3AB1B1, 0xE6C189, 0x7D3430, 0x5B7D87)[i // 2 % 4],
                    "wagon" if i % 4 else "coupe",
                    a + 0.25,
                )
        # A freestanding sign projects above the court entrance.
        for x in (0.6, 6.6):
            p.post(x, 3.12, 0, 0.102, 5.09, red)
        p.box(3.6, 3.12, 2.874, 6.42, 0.16, 2.45, red)
        p.label(3.6, 2.991, 2.93, 6.27, 2.33, 0)
        p.box(3.6, 3.12, 1.92, 3.67, 0.15, 0.924, 0x393531)
        p.label(3.6, 3.003, 1.99, 3.57, 0.792, 1)
        # Front office with a shaded motor court, red fascia and perpendicular neon.
        p = Plot(self, 1134, 6, 0.213 + level(1161) - level(1134))
        p.box(0, 12, 0.01, 16, 8, 4.37, white)
        for x in (-8.07, 8.07):
            p.box(x, 12, 0.49, 0.184, 5.7, 2.8, red)
            p.box(x * 1.014, 12, 0.61, 0.073, 5.51, 2.54, 0x35585E)
            for y in (10.62, 12, 13.38):
                p.box(x * 1.021, y, 0.61, 0.06, 0.074, 2.54, white)
        p.art.roof(p.at(0, 12, 4.38), 16, 8, 2.19, p.h, lin(0x954739))
        p.box(0, 7.79, 3.91, 16.52, 0.56, 0.37, red)
        for x in (-5.26, 0, 5.26):
            p.windows(x, 7.91, 0.61, 4.42, 2.58, 3, 2, red)
        for x in (-7, 7):
            p.post(x, 1.051, 0, 0.16, 3.66, white)
        p.box(0, 4.45, 3.48, 15, 7.79, 0.345, white)
        p.box(0, 0.51, 3.58, 15.35, 0.29, 0.17, red)
        p.label(0, 0.84, 3.93, 14.87, 2.45, 0)
        p.label(-5.7, 0.421, 2.54, 2.68, 1.11, 1)
        p.sedan(-2.3, 4.17, 0x438782, "wagon")
        p.sedan(10.4, 3.39, 0x739FBA, "pickup", 0.68)
        p.sedan(-14.1, 3.66, 0xCA3A31, "pickup", -0.41)

    def meteor_city(self):
        p = Plot(self, 1776, 18, -0.14)
        p.apron(47, 37)
        for i in range(8):
            a = math.pi * i / 16
            b = a + math.pi / 16
            p.post(
                0,
                13,
                10 * math.sin(a),
                10 * math.cos(a),
                10 * (math.sin(b) - math.sin(a)),
                0xE5BA97,
                10 * math.cos(b),
                24,
            )
        for j in range(24):
            a = math.tau * j / 24
            for i in range(6):
                b, c = math.pi * i / 16, math.pi * (i + 1) / 16
                r = 10.046
                p.bar(
                    (r * math.cos(b) * math.cos(a), 13 + r * math.cos(b) * math.sin(a), r * math.sin(b)),
                    (r * math.cos(c) * math.cos(a), 13 + r * math.cos(c) * math.sin(a), r * math.sin(c)),
                    0.064,
                    0xF9DCA5,
                )
        for i in range(-4, 5):
            a = math.pi * i / 18
            p.box(0, 13 + 9.66 * math.sin(a), 9.66 * math.cos(a), 0.51, 1.93, 1.42, 0xF3BE24)
        for x in (-2.62, 2.62):
            p.post(x, 0.72, 0.013, 0.154, 3.11, 0x725037)
        p.box(0, 2.39, 3.13, 6.08, 4.41, 0.259, 0x805239)
        p.box(0, 3.067, 0.07, 1.74, 0.48, 2.47, 0x4B3B34)
        p.box(11, 5.306, 0, 9, 0.38, 3.25, 0xD9B78B)
        p.label(11, 5.074, 0.45, 8.31, 2.44, 2)
        p.sedan(-9.87, 3.54, 0xCD7557, "wagon", -0.18)
        p.sedan(14.21, 1.604, 0x759CA4, "pickup", 0.236)

    def picnic(self, p, x, y, tint=0x886347):
        p.box(x, y, 0.74, 2.06, 0.82, 0.108, tint)
        for side in (-1, 1):
            p.box(x, y + 0.772 * side, 0.42, 2.09, 0.39, 0.121, tint)
            for u in (x - 0.693, x + 0.693):
                p.bar((u, y + 0.786 * side, 0.024), (u, y - 0.115 * side, 0.765), 0.107, tint)

    def frontage(self, d, side, w, h, color, trim, label, style=0):
        """Project a porch out over the plank walk. Each building has an independent roofline."""
        p = Plot(self, d, side * 8.7, 0.102)
        p.apron(w + 0.18, 14, 0x95775A)
        p.box(0, 7, 0, w, 8.78, h, color)
        p.box(0, 2.55, h - 0.12, w + 0.13, 0.29, 0.24, trim)
        p.box(0, 6.5, h - 0.38, w + 0.19, 8.45, 0.15, 0x847263)
        if style == 1:
            p.art.roof(p.at(0, 7, h), 8.6, w, 2.38, p.h + p.yaw + math.pi / 2, lin(trim))
        elif style == 2:
            p.box(0, 2.68, h - 0.14, w * 0.63, 0.45, 1.16, color)
            p.box(0, 2.68, h + 0.86, w * 0.68, 0.58, 0.21, trim)
        for i in range(21):
            p.box(w * (i / 20 - 0.5), 2.571, 0, 0.046, 0.092, h - 0.08, trim)
        for sidewall in (-1, 1):
            x = w * 0.504 * sidewall
            p.box(x, 6.95, 0.11, 0.123, 8.7, 0.198, trim)
            p.box(x, 6.95, h - 0.444, 0.141, 9.11, 0.186, trim)
            for y in (4.48, 7.8):
                p.box(x, y, 1.06, 0.17, 1.74, 1.83, trim)
                p.box(x + sidewall * 0.081, y, 1.17, 0.16, 1.54, 1.61, 0x344049)
                p.box(x + sidewall * 0.163, y, 1.91, 0.116, 1.54, 0.111, trim)
                p.box(x + sidewall * 0.167, y, 1.17, 0.133, 0.068, 1.61, trim)
        for x in (-w * 0.286, w * 0.286):
            p.windows(x, 2.48, 0.512, w * 0.326, 1.873, 3, 2, trim)
        p.box(0, 2.441, 0.02, 1.41, 0.16, 2.432, trim)
        p.box(0, 2.315, 0.06, 1.195, 0.144, 2.24, 0x3C3026)
        p.box(0, 2.226, 1.021, 1.03, 0.06, 1.089, 0x4E6568)
        p.box(0, 1.34, 2.66, w + 0.35, 3.068, 0.184, trim)
        for j in range(5):
            x = (j - 2) * w * 0.241
            p.box(x, 0.19, 0, 0.142, 0.162, 2.745, 0x6A4030)
            p.bar((x, 0.213, 2.05), (x, 1.083, 2.691), 0.082, trim)
            if abs(j) == 2:
                p.box(0.374 * w * j / 2, 0.205, 0.785, w * 0.238, 0.133, 0.119, trim)
        for y in (0.113, 0.415, 0.715, 1.015, 1.315, 1.615, 1.915, 2.215, 2.515):
            p.box(0, y, 0.007, w, 0.277, 0.109, 0xB59167)
        if label is not None:
            p.label(0, 2.397, 3.114, w * 0.816, h - 3.412, label)
        return p

    def seligman(self):
        p = Plot(self, 2584, 8.6, -0.31)
        for x in (-2, 2):
            p.post(x * math.cos(0.98), -x * math.sin(0.98), 0, 0.164, 3.72, 0x825034)
        p.label(0, 0, 1.282, 5.84, 2.28, 10, -0.98)
        p = Plot(self, 2654, 8, 0.14)
        p.apron(30, 18)
        p.box(0, 7.81, 0, 14.26, 8.671, 4.23, 0xF8DEC2)
        p.box(-7.18, 7.78, 0.031, 0.142, 8.71, 0.57, 0xBC321D)
        for y in (5, 7.2, 9.4):
            p.box(-7.17, y, 1.02, 0.22, 1.49, 1.68, 0xDC5521)
            p.box(-7.295, y, 1.11, 0.055, 1.34, 1.51, 0x21434A)
            p.box(-7.338, y, 1.16, 0.037, 0.069, 1.45, 0xFBEED7)
        p.box(-7.65, 7.48, 2.806, 1.28, 7.61, 0.113, 0xDC5521)
        p.sedan(-10.48, 6.07, 0x56BDAB, "open", 0.98)
        p.box(0, 2.77, 2.76, 16.76, 2.65, 0.22, 0xDC5521)
        p.box(0, 1.407, 2.668, 16.91, 0.154, 0.27, 0xF38832)
        p.box(0, 3.599, 3.91, 11.29, 0.251, 1.65, 0xF3EBD7)
        p.label(0, 3.427, 4.02, 10.65, 1.43, 3)
        p.label(0, 1.35, 2.868, 15.09, 1.05, 4)
        for x in (-5.63, 5.63):
            p.post(x, 3.378, 4.21, 0.106, 1.416, 0xF3AE2C, 0.5, 10)
            for j in range(4):
                p.post(x, 3.354, 5.568 + 0.236 * j, 0.559 - j * 0.106, 0.264, 0x9C3429, 0.446 - j * 0.106)
            p.box(x, 3.21, 0.058, 1.45, 0.636, 2.473, 0xE9AE24)
            p.box(x, 2.84, 0.858, 1.19, 0.143, 1.435, 0x333C42)
        p.windows(0, 3.377, 0.69, 8.76, 1.821, 6, 1, 0x8D412E)
        for j in range(25):
            x = -7.87 + j * 0.655
            p.face(
                [(x, 1.31, 2.713), (x + 0.257, 1.304, 2.202), (x + 0.515, 1.31, 2.713)],
                (0xE4491D, 0x29A48C, 0xFFC524, 0x354F92)[j % 4],
            )
        p.post(-11.09, 0.427, 0, 0.1, 6.77, 0xBD2920)
        p.disk(-11.09, 0.197, 6.55, 1.099, 0xAC2B23)
        p.disk(-11.09, 0.155, 6.55, 0.974, 0xFDF1D5)
        p.label(-11.09, 0.11, 5.88, 1.67, 1.4, 0, sheet=self.signs)
        p.label(-11.09, 0.18, 4.08, 5.262, 1.24, 4, -1.1)
        p.sedan(10.42, 3.41, 0xFFCC31, "pickup", 0.69)
        self.picnic(p, -2, 0.129, 0xC43825)
        self.picnic(p, 2.2, 0.137, 0xC43825)
        p = self.frontage(2679, 1, 14, 5.35, 0xE5C483, 0x25568B, 6)
        p.sedan(-2, -1.5, 0xE4A752, "pickup")
        p = self.frontage(2695, 1, 13, 5.26, 0xE8DDD1, 0x345C8B, 5, 1)
        p.label(-5.4, 0.25, 2.992, 3.001, 1.927, 5, -1.3)
        for j in range(14):
            p.post(-4.36, 0.07, 0.93 + j * 0.116, 0.154, 0.12, (0xBF292B, 0xFFF3CA, 0x334879, 0xFFF3CA)[j % 4])
        p.post(-4.36, 0.07, 2.502, 0.191, 0.181, 0xFFEDC4)
        for i, (d, w, h, c, t, index) in enumerate(
            (
                (2710, 15, 5.6, 0x439D9F, 0xD8BE82, 28),
                (2728, 17, 5.14, 0x93281E, 0xD4A037, 7),
                (2744, 13, 4.62, 0x358168, 0xEDD487, 28),
                (2767, 19, 5.26, 0xE9E2CD, 0x8E4126, 11),
                (2787, 17, 6.62, 0x438797, 0xF6D9A4, 27),
            )
        ):
            p = self.frontage(d, 1, w, h, c, t, index, i % 3)
            if i == 1:
                p.sedan(2, -1.751, 0xAC331B, "open")
                for x in (-5, 4.34):
                    self.picnic(p, x, 1.44)
            if i == 3:
                p.disk(-8, 1, 4.46, 1.367, 0xC76A2B)
                p.disk(-8, 0.96, 4.46, 1.182, 0x733F26)
                for j in range(10):
                    a = j * math.tau / 10
                    p.bar(
                        (-8, 0.864, 4.46),
                        (-8 + 1.281 * math.cos(a), 0.864, 4.46 + 1.281 * math.sin(a)),
                        0.075,
                        0xE9BD64,
                    )
        # Across Chino Street: the courts are deliberately lower and set further back.
        for d, color in ((2641, 0x23A488), (2714, 0xB2462E)):
            p = Plot(self, d, -6.25, 0.016)
            p.apron(68, 33, 0xAB9375)
            p.box(0, 22, 0.014, 60, 8, 3.31, 0xEADAB3)
            p.art.roof(p.at(0, 22, 3.324), 60, 8, 1.84, p.h, lin(0x74888C))
            for x in range(-27, 28, 6):
                p.box(x - 1.92, 17.943, 0, 1.106, 0.162, 2.42, color)
                p.windows(x + 0.769, 17.91, 0.73, 2.69, 1.55, 2, 1, color)
                p.box(x - 2.878, 15.6, 0.013, 0.136, 0.139, 2.92, color)
            p.box(0, 16.46, 2.842, 60, 3.56, 0.198, color)
            p.tree(-23, 6, 6.44)
            p.sedan(-14, 9, 0xCE8542, "wagon", 0.79)
            p.sedan(16, 9, 0x78B6B8, "coupe", -0.45)
            p.post(9.86, 1.52, 0, 0.234, 5.41, color)
            p.label(10.45, 1.07, 3.31, 4.07, 3.91, 8 if d == 2641 else 28, 1.05)
            p.label(10.45, 1.07, 2.17, 3.54, 1.003, 9, 1.05)

    def pump(self, p, x, y, index=4):
        # Metal casing, porcelain globe and hose surround the original dial art.
        p.box(x, y, 0.037, 0.764, 0.543, 1.857, 0xA22D24 if index == 4 else 0x438E85)
        p.box(x, y, 0.057, 0.893, 0.73, 0.157, 0x453F3B)
        p.label(x, y - 0.309, 0.049, 1.52, 2.527, index, sheet=self.plants)
        for j in range(9):
            a = j * math.pi / 9
            b = a + math.pi / 9
            p.bar(
                (x + 0.561 + 0.182 * math.cos(a), y, 1.558 - 1.142 * math.sin(a)),
                (x + 0.561 + 0.182 * math.cos(b), y, 1.558 - 1.142 * math.sin(b)),
                0.052,
                0x2C2523,
            )

    def hackberry(self):
        p = Plot(self, 3879, -5.67, 0.052)
        p.apron(77, 29, 0xC3A377)
        p.box(0, 14, 0, 24, 8, 4.60, 0x945B42)
        p.label(0, 9.934, 0.012, 23.948, 4.51, 1, sheet=self.shops)
        for x in (-12.07, 12.07):
            for i in range(32):
                p.box(x, 10.134 + i * 0.253, 0, 0.098, 0.098, 4.6, (0x89604D, 0xBA8E70, 0x825542)[i % 3])
            p.label(x * 1.014, 14, 1.25, 6.52, 2.737, 15, -math.pi / 2 if x < 0 else math.pi / 2)
        for j in range(72):
            p.box(
                -11.943 + j * 0.337,
                9.88,
                3.63,
                0.202,
                0.128,
                0.991,
                (0x925E4A, 0xCEAF8D, 0x956B56, 0xA5826E)[j % 4],
            )
        for i in (-1, 1):
            p.box(i * 6, 7.4, 3.28, 12.45, 5.73, 0.237, 0x776757)
            p.box(i * 6, 4.51, 3.245, 12.54, 0.137, 0.246, 0x8F8271)
        for x in (-11.6, -4.41, 5.406, 11.578):
            p.post(x, 4.74, 0, 0.097, 3.414, 0x916649)
            p.label(x, 4.63, 1.76, 0.644, 0.66, 1, sheet=self.signs)
        p.label(-1.841, 4.39, 3.477, 6.71, 2.528, 12)
        p.box(-3, 9, 0.031, 2.61, 1.295, 1.36, 0xEBE7D1)
        p.label(-3, 8.29, 0.33, 2.08, 0.872, 13)
        p.box(8.47, 1.642, 0.012, 7.91, 1.71, 0.16, 0x978E79)
        for x, y, j in ((-10.26, 4, 4), (-6.41, 4, 5), (7.172, 1.63, 4), (10.07, 1.63, 4)):
            self.pump(p, x, y, j)
        p.tree(6.1, 5.59, 8.06)
        p.tree(-15, 6.752, 7.83)
        p.tree(16.3, 7.818, 7.434)
        self.picnic(p, 8.57, 4.367)
        p.sedan(-1.038, 5.254, 0xE12E22, "open", -0.09)
        p.sedan(16.93, 4.92, 0x598F96, "pickup", -0.273)
        p.sedan(-18.49, 8.917, 0x915348, "wagon", 0.443)
        p.sedan(-21.196, 5.24, 0xA1825B, "pickup", 0.18)
        for x in (4.6, 12.116):
            p.post(x, 1.33, 0, 0.074, 1.926, 0x6F4533)
            p.disk(x, 1.215, 1.866, 0.78, 0x9B2E27)
            p.disk(x, 1.187, 1.866, 0.671, 0xE9DEC3)
            p.label(x, 1.145, 1.416, 0.901, 0.898, 14)
        # The original sign silhouette, mounted on the canopy rather than a floating plane.
        horse = [
            (-1.48, 0.08),
            (-1.04, 0.47),
            (-0.38, 0.51),
            (-0.89, 1.32),
            (-0.23, 1.13),
            (0.61, 0.54),
            (0.84, 0.88),
            (1.20, 1.05),
            (1.15, 0.82),
            (1.46, 0.65),
            (1.34, 0.46),
            (0.99, 0.50),
            (0.83, 0.11),
            (1.29, -0.27),
            (1.07, -0.43),
            (0.46, -0.13),
            (0.11, 0.04),
            (-0.32, -0.03),
            (-0.98, -0.58),
            (-1.27, -0.51),
            (-0.72, 0.05),
            (-1.09, -0.05),
        ]
        pts = [(-8 - u * 1.384, 4.43, 4.391 + z * 1.47) for u, z in horse]
        p.face(pts, 0xE52D24)
        p.face(pts[::-1], 0xE52D24)
        p.box(-8, 4.529, 3.44, 0.129, 0.167, 1.055, 0x505355)

    def kingman(self):
        white = 0xFCE9D2
        pink = 0xE32668
        teal = 0x23B8B3
        steel = 0xB4C2BD
        # The masonry and full-depth gallery announce downtown before the drive-in.
        p = self.frontage(5056, -1, 25, 9.82, 0xA68363, 0xDBBA8E, None)
        for j in range(7):
            x = (j - 3) * 3.52
            p.windows(x, 2.42, 3.71, 1.439, 1.993)
            p.windows(x, 2.42, 6.99, 1.44, 1.93)
            p.box(x, 0.16, 2.84, 0.24, 0.26, 3.217, white)
        p.box(0, 1.34, 5.97, 25.402, 3.06, 0.27, 0x754538)
        p.box(0, 0.168, 3.77, 24.8, 0.148, 0.132, white)
        for i in range(36):
            p.box(i * 0.674 - 11.823, 0.161, 2.84, 0.064, 0.069, 0.93, white)
        p.label(9.56, -0.018, 4.58, 4.17, 4.243, 31, 1.2)
        # Diner. Open the front so the counter and booths have parallax through the glazing.
        p = Plot(self, 5148, -6.717, 0.071)
        p.apron(46, 25, 0xC2ABAB)
        p.box(0, 16.822, 0.031, 23, 0.523, 4.33, teal)
        p.box(0, 11.771, 0.015, 23, 10.188, 0.858, teal)
        for x in (-11.43, 11.43):
            p.box(x, 11.795, 0, 0.297, 10.25, 4.63, teal)
            p.label(
                x * 1.018, 11.784, 0.686, 9.96, 3.147, 0, -math.pi / 2 if x < 0 else math.pi / 2, self.shops
            )
        p.box(0, 11.808, 4.144, 23.94, 11.127, 0.38, teal)
        p.box(0, 11.814, 4.51, 24.262, 11.449, 0.241, pink)
        p.box(0, 10.281, 3.639, 23.027, 7.47, 0.506, teal)
        for j in range(12):
            x = -11.05 + 2.013 * j
            p.box(x, 6.85, 0.73, 0.187, 0.325, 3.321, pink)
            p.box(x, 6.648, 0.93, 0.071, 0.122, 2.83, 0xFBA2AB)
        for z, c in ((0.216, steel), (0.758, steel), (0.872, pink), (3.685, pink), (4.502, white)):
            p.box(0, 6.532, z, 23.048, 0.151, 0.103, c)
        p.box(0, 3.732, 3.793, 24.62, 6.55, 0.268, pink)
        p.box(0, 3.718, 3.89, 24.693, 6.682, 0.073, 0xFFBBCF)
        for x in (-11.731, 0, 11.731):
            p.post(x, 1.164, 0, 0.095, 3.86, 0x303034)
        p.box(-3.55, 10.015, 0.85, 13.923, 0.946, 1.03, 0xD9D4B8)
        p.box(-3.55, 10.015, 1.873, 14.292, 1.25, 0.126, steel)
        p.label(-4.01, 16.496, 1.923, 9.816, 1.779, 0, sheet=self.shops)
        for i in range(8):
            x = -9.38 + 1.53 * i
            p.post(x, 8.799, 0.859, 0.074, 0.619, steel)
            p.post(x, 8.799, 1.477, 0.341, 0.132, steel)
            p.post(x, 8.799, 1.61, 0.325, 0.086, 0x37A0A8)
            p.post(x + 0.202, 9.84, 2, 0.06, 0.32, 0xCD3821)
        for i in range(3):
            p.box(4.16 + 3.089 * i, 8.672, 0.884, 0.457, 3.089, 1.04, 0xB92737)
            p.box(5.64 + 3.089 * i, 8.672, 1.613, 1.418, 2.571, 0.106, white)
        for i in range(4):
            self.picnic(p, -8.861 + 4.542 * i, 3.206, pink if i % 2 == 0 else teal)
        p.sedan(-3.96, -0.651, 0x3284BE, "pickup", 0.069)
        p.sedan(15.603, 7.96, 0xCC3725, "open", 0.82)
        p.tree(-17.88, 11.914, 5.24)
        for x in (-1, 1):
            p.post(x * 2.992, 1.538, 4, 0.12, 3.776, 0x343237)
        # Layered jukebox surround and roof blade face the road and the approaching rider.
        for j, c in enumerate((0x22445A, teal, 0xF4B341, pink)):
            p.disk(0, 1.581 - j * 0.054, 6.07, 3.656 - j * 0.304, c, 26)
        p.label(0, 1.27, 4.931, 5.45, 2.853, 16)
        p.label(0, 1.173, 4.145, 7.92, 1.227, 29)
        p.label(11.32, 1.199, 3.824, 4.648, 2.046, 17, 1.334)
        p.box(11.32, 1.214, 3.68, 0.104, 0.172, 2.062, steel)
        self.park()
        self.powerhouse()

    def park(self):
        """Santa Fe 3759, with the locomotive facing west at the end of the lawn."""
        p = Plot(self, 5232, -7.8, 0.104)
        p.apron(87, 32, 0x7B943B)
        black = 0x262427
        trim = 0xDAD9CC
        for x in (-31, 2, 29):
            p.tree(x, 21, 9.5)
        for j in range(56):
            p.box(-28 + j, 7, 0.012, 0.229, 3.41, 0.166, 0x72513D)
        for y in (6.26, 7.74):
            p.box(0, y, 0.143, 56, 0.113, 0.176, 0x574C43)
        # Boiler axis follows the track. Build a closed cylinder and nose.
        for j in range(18):
            a = j * math.pi / 9
            b = (j + 1) * math.pi / 9
            ya = 7 + 1.28 * math.cos(a)
            yb = 7 + 1.28 * math.cos(b)
            za = 3.384 + 1.28 * math.sin(a)
            zb = 3.384 + 1.28 * math.sin(b)
            p.face([(-23, ya, za), (-23, yb, zb), (-7.386, yb, zb), (-7.386, ya, za)], 0x343239)
            p.face([(-23, 7, 3.384), (-23, yb, zb), (-23, ya, za)], black)
        p.box(-13.835, 7, 1.08, 20.71, 3.348, 1.171, black)
        p.box(-5.76, 7, 2.019, 4.701, 3.36, 2.79, black)
        p.windows(-5.707, 5.263, 3.175, 2.248, 1.23, 2, 1, 0x584E47)
        p.box(-5.89, 7, 4.81, 5.264, 3.721, 0.164, black)
        p.post(-21.036, 7, 4.35, 0.312, 0.795, 0x502F26, 0.546, 12)
        for x in (-16, -12, -9):
            p.post(x, 7, 4.36, 0.542, 0.568, black, 0.46)
        p.box(3.8, 7, 1.197, 13.43, 3.23, 3.44, black)
        p.label(3.82, 5.331, 1.83, 8.242, 2.52, 18)
        for x in (-22.55, -21.22, -8.36, -7.18, -1.964, -0.666, 7.331, 8.624, 16, 18.2, 22.1, 24.3):
            p.disk(x, 5.331, 0.812, 0.526, black)
        for x in (-18.611, -16.425, -14.239, -12.053):
            p.disk(x, 5.22, 1.331, 1.017, 0x191C20, 20)
            for j in range(6):
                a = j * math.pi / 6
                p.bar(
                    (x + 0.868 * math.cos(a), 5.16, 1.331 + 0.868 * math.sin(a)),
                    (x - 0.868 * math.cos(a), 5.16, 1.331 - 0.868 * math.sin(a)),
                    0.072,
                    0x4B4542,
                )
            p.disk(x, 5.092, 1.341, 0.229, trim)
        p.box(-15.37, 5.06, 1.074, 7.413, 0.179, 0.152, trim)
        p.bar((-20.91, 5.041, 1.741), (-16.414, 5.041, 1.117), 0.183, trim)
        p.box(20, 7, 1.174, 10.024, 3.173, 3.007, 0xA8342C)
        p.box(20, 7, 4.19, 10.437, 3.442, 0.176, 0x7E2B25)
        p.box(20, 7, 4.278, 2.704, 3.214, 1.134, 0x9E2D22)
        for x in (17.295, 20, 22.705):
            p.windows(x, 5.357, 2.384, 1.276, 1.179, 2, 1, 0xBC6B40)
        p.post(0, 1.711, 0, 0.094, 3.744, 0x67442E)
        for m in (-1, 1):
            p.bar((-1.296, 1.56, 3.436 + m * 0.732), (1.296, 1.56, 3.436 - m * 0.732), 0.266, 0xF5F1DF)

    def powerhouse(self):
        p = Plot(self, 5202, 7.7, 0.22)
        p.apron(87, 39, 0xC2A280)
        p.box(0, 21, 0, 44, 24, 10.307, 0xD6B68D)
        p.art.roof(p.at(0, 21, 10.307), 44, 24, 3.79, p.h, lin(0xBABEC1))
        p.box(0, 21, 13.544, 44.47, 1.293, 1.72, 0x777C7B)
        p.box(0, 21, 15.26, 44.76, 2.502, 0.206, 0xC9C9C6)
        for j in range(-4, 5):
            x = j * 4.76
            teal = 0x33736B
            if j:
                low = 0.084 if abs(j) == 4 else 1.633
                p.windows(x, 8.874, low, 2.641, 8.67 - low, 3, 6, teal)
                p.disk(x, 8.844, 7.743, 1.307, teal)
                p.disk(x, 8.694, 7.743, 1.179, 0x31505A)
                for s in (-1, 1):
                    p.box(x + 0.428 * s, 8.644, 6.821, 0.073, 0.106, 2.073, teal)
            else:
                p.windows(x, 8.783, 0, 4.319, 8.268, 4, 6, teal)
                p.label(0, 8.626, 5.825, 5.039, 2.173, 19)
            p.box(x + 2.37, 8.891, 0.05, 0.316, 0.731, 10.254, 0xB89873)
        p.tree(-17, 3.578, 4.259)
        p.tree(12, 4.233, 4.528)
        p.sedan(-8.46, 3.82, 0xB03729, "coupe", 0.817)

    def cool_springs(self):
        p = Plot(self, 5879, -7.16, 0.151)
        p.apron(49, 22, 0xCFB79B)
        p.box(0, 12, 0, 18, 8.5, 4.21, 0x8E6953)
        p.box(0, 5.797, 3.294, 7.39, 6.137, 1.02, 0x86634D)
        p.box(0, 7.62, 0, 2.26, 0.53, 2.729, 0x2D2E2D)
        for x in (-5.658, 5.658):
            p.windows(x, 7.59, 1.021, 4.571, 1.595, 3, 2, 0x74503A)
        stones = (0xAE8868, 0x7C5142, 0x927059, 0x6F5246, 0xC4A58B, 0x604239)
        for col in range(2):
            for x in (-3.35, 3.35):
                p.box(x, 2.927 + col * 3.841, 0, 0.674, 0.709, 3.364, 0x694837)
                for j in range(9):
                    p.post(x, 2.924 + col * 3.841, 0.385 * j, 0.492, 0.386, self.k.rng.choice(stones), 0.451, 7)
        for j in range(3):
            for i in range(13):
                p.box((i - 6) * 0.554, 2.779, 3.342 + j * 0.319, 0.537, 0.317, 0.308, self.k.rng.choice(stones))
        for j in range(15):
            x = -3.024 + j * 0.432
            z = 2.738 + 0.625 * math.sqrt(max(0, 1 - (x / 3.135) ** 2))
            p.box(x, 2.915, z, 0.45, 0.508, 3.416 - z, self.k.rng.choice(stones))
        for x in (-1.172, 1.172):
            p.post(x, 2.96, 4.204, 0.08, 0.681, 0x694634)
        p.label(0, 2.739, 4.534, 5.446, 2.362, 21)
        for x in (-1.872, 0, 1.872):
            self.pump(p, x, 3.344, 5 if x == 0 else 4)
        self.picnic(p, 6.863, 4.17)
        p.sedan(-10.372, 4.473, 0x993928, "pickup", 0.679)
        p.label(6.386, 7.429, 2.825, 3.726, 1.155, 14)

    def hotel(self):
        p = Plot(self, 7278, 8.9, 0.025)
        p.apron(14.6, 24, 0xC59D79)
        adobe = 0xEBCE92
        wood = 0x6B3728
        p.box(0, 11.678, -0.128, 14.296, 17.29, 7.904, adobe)
        p.box(0, 1.485, 3.818, 14.296, 3.14, 3.962, adobe)
        p.art.roof(p.at(0, 10.006, 7.78), 14.3, 20.1, 1.216, p.h, lin(0x8C8781))
        p.box(0, 1.858, -0.562, 14.4, 3.831, 0.609, 0xC8B19D)
        for i in range(5):
            x = (i - 2) * 3.371
            p.box(x, 0.306, 0.007, 0.801, 0.827, 2.545, adobe)
            p.box(x, 0.306, 0.035, 0.966, 1.105, 0.834, 0x9D4932)
        # Four clear arches with recessed doors, shaded reveals and wider terracotta feet.
        for i in range(4):
            x = (i - 1.5) * 3.371
            p.windows(x, -0.173, 4.996, 1.314, 2.188, 1, 2, wood)
            p.windows(x, 2.864, 0.628, 1.716, 2.413, 2, 2, wood)
            p.box(x, 2.821, 0.065, 2.23, 0.432, 0.198, 0x735748)
            for j in range(14):
                a = j * math.pi / 14
                b = a + math.pi / 14
                u = x + 1.327 * math.cos(a)
                v = x + 1.327 * math.cos(b)
                ya = 2.416 + 1.258 * math.sin(a)
                yb = 2.416 + 1.258 * math.sin(b)
                p.face([(v, -0.102, yb), (u, -0.102, ya), (u, -0.102, 3.848), (v, -0.102, 3.848)], adobe)
                p.face([(u, -0.102, ya), (v, -0.102, yb), (v, 0.741, yb), (u, 0.741, ya)], 0x98684B)
            for side in (-1, 1):
                p.box(x + side * 1.493, 0.316, 2.169, 0.481, 0.798, 1.669, adobe)
        p.bar((0, 0.146, 5.347), (0, -3.854, 5.347), 0.108, 0x39292D)
        p.bar((0, -0.054, 6.157), (0, -2.086, 5.345), 0.064, 0x39292D)
        for y in (-0.796, -3.48):
            p.box(0, y, 4.93, 0.093, 0.092, 0.486, 0x312733)
        p.label(0, -2.194, 2.144, 3.482, 2.889, 22, -math.pi / 2)
        p.face([(0, -0.465, 2.165), (0, -2.175, 1.721), (0, -3.9, 2.165)], 0xDEAD6F)
        for x in (-4.956, -1.683, 4.916):
            p.post(x, 0.974, 0.042, 0.039, 2.048, wood)
            p.post(x, 0.974, 2.073, 1.054, 0.54, 0x245449, 0.064, 10)

    def oatman(self):
        p = Plot(self, 7122, -8.13, -0.326)
        for x in (-1.9, 1.9):
            p.post(x * math.cos(1.088), x * math.sin(1.088), 0, 0.114, 3.102, 0x745239)
        p.label(0, -0.176, 0.996, 5.087, 1.982, 25, 1.088)
        self.hotel()
        shops = (
            (7208, 1, 15, 4.76, 0xA36940, 0xD4B372, 28, 2),
            (7223, 1, 13, 5.74, 0x60452D, 0xBD9D74, 27, 0),
            (7240, 1, 17, 4.89, 0x875446, 0xD8AD7A, 26, 0),
            (7259, 1, 18, 4.99, 0x993922, 0xAD8657, 15, 0),
            (7296, 1, 17, 5.273, 0x96785E, 0xC8AA87, 28, 2),
            (7312, 1, 12, 6.05, 0x7B4731, 0xD79868, 24, 0),
            (7331, 1, 22, 5.31, 0xB09A75, 0x774A33, 27, 1),
            (7354, 1, 18, 4.922, 0x694330, 0xB99B7E, 26, 0),
            (7374, 1, 17, 5.13, 0x7C6345, 0xC78659, 23, 2),
            (7221, -1, 20, 4.83, 0x8D5736, 0x432A1E, 26, 2),
            (7244, -1, 17, 5.761, 0x725345, 0xDBBF94, 28, 0),
            (7261, -1, 14, 5.202, 0x643827, 0xF1D2A1, 24, 1),
            (7279, -1, 19, 5.938, 0xA5512F, 0x5B3724, 23, 0),
            (7296, -1, 12, 5.351, 0x735A43, 0xAB8761, 26, 2),
            (7310, -1, 14, 4.754, 0xB49B77, 0x805136, 28, 0),
            (7327, -1, 18, 6.011, 0x694935, 0x98C2CA, 24, 1),
            (7350, -1, 19, 5.426, 0x884F35, 0xA88B69, 23, 0),
            (7371, -1, 15, 5.339, 0xB79462, 0x663C26, 27, 2),
            (7393, -1, 21, 5.117, 0x4E392C, 0xB39B70, 28, 0),
        )
        for i, spec in enumerate(shops):
            p = self.frontage(*spec)
            if i % 3 == 0:
                p.post(3.221, 0.907, 0.14, 0.388, 1.054, 0x7A462B, 0.324, 10)
                p.post(3.221, 0.907, 0.968, 0.375, 0.098, 0x533A32)
                self.picnic(p, -3.787, 1.316)
            if i % 4 == 0:
                p.sedan(-0.283, -1.898, (0xB1B8BB if i % 8 == 0 else 0x5A879B), "pickup", 0.039)
            if i % 2:
                a = -0.992 * spec[1]
                p.label(-spec[1] * spec[2] * 0.373, -0.226, 2.228, 2.009, 1.241, spec[6], a)
        # A shaded rail for the souvenir shirts adjoins the hotel.
        p = Plot(self, 7265, 9.995, 0.19)
        for x in (-1.74, 1.74):
            p.post(x, 0, 0, 0.044, 1.86, 0x895F3E)
        p.box(0, 0, 1.785, 3.55, 0.082, 0.089, 0x583D33)
        for i in range(6):
            x = -1.34 + i * 0.536
            color = (0xDC421F, 0xFFE7BB, 0x237473)[i % 3]
            p.box(x, 0, 1.02, 0.386, 0.074, 0.731, color)
            p.box(x, 0, 1.445, 0.534, 0.087, 0.256, color)
        for side in (-1, 1):
            prev = None
            for d in range(7196, 7424, 38):
                if side == 1 and 7255 <= d < 7290:
                    continue
                p = Plot(self, d, side * 8.393, -0.312)
                p.post(0, 0, 0, 0.138, 8.168, 0x584236, 0.09, 7)
                end = p.at(0, 0, 7.849)
                if prev:
                    mid = tuple((a + b) * 0.5 for a, b in zip(prev, end, strict=True))
                    mid = (*mid[:2], mid[2] - 0.831)
                    for a, b in ((prev, mid), (mid, end)):
                        beam(self.art, a, b, 0.029, lin(0x4A3937))
                prev = end


def scenery(k):
    relief(k)
    az = Roadside(k)
    az.vegetation()
    az.highway()
    az.holbrook()
    az.meteor_city()
    az.seligman()
    az.hackberry()
    az.kingman()
    az.cool_springs()
    az.oatman()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.3,
    "land": {"mid": 0xBE805F},
    "sky": [0xF3C891, 0xCED9D8, 0x9DC8DE, 0x73ABCB, 0x417DB1],
    "light": [0xFFE1AC, 1.65],
    "haze": 0xA38672,
    "fill": [0xDADDD2, 0xB49177],
    "sun_altitude": 0.31,
    "sun_azimuth": -0.86,
    "sun_radius": 125,
}
