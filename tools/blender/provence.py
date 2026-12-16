"""The D8 across the Valensole plateau, with lavender ridges, hives and hilltop villages."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 558),
    (1100, 566),
    (2310, 560),
    (3310, 578),
    (4850, 589),
    (6440, 576),
    (7970, 570),
    (9630, 581),
    (11100, 559),
    (12300, 551),
    (13720, 585),
    (15110, 593),
    (16300, 583),
    (17960, 611),
    (18545, 607),
)


def height(d):
    for (a, z), (b, y) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (y - z) * smooth(a, b, d)
    return PROFILE[-1][1]


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]

    def angle(d):
        return 0.14 * math.sin(d / 510) + 0.075 * math.sin(d / 213) + 0.095 * math.sin(d / 1490)

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = angle(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": angle(d + 0.5) - angle(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(angle(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(angle(d + bc.STEP * 0.5))
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    return rows, stages, length, mean, 0.04


def lateral(d, v):
    hills = 12 * math.sin(d / 227 + v / 121) + 5 * math.sin(d / 96 - v / 77)
    climb = 0
    if v > 0:
        for centre, rise, span in ((13766, 9, 148), (18012, 17, 231)):
            climb += rise * (1 - smooth(72, span, abs(d - centre))) * smooth(16, 66, v)
    return hills * smooth(32, 169, abs(v)) + climb


def road(r, st, length, col, bc):
    b = bc.Builder("PlateauRoad", "terrain")
    b.colours = []
    for i in range(len(r.s) - 1):
        strips = [(-4.54, 4.54, 0.035, 0xD8B989), (-3.46, 3.46, 0.056, 0x918170), (-3.39, 3.39, 0.07, 0x57555A)]
        if i % 4 == 0:
            strips.append((-0.064, 0.064, 0.083, 0xF7EDD5))
        for u, v, z, c in strips:
            b.quad(r.at(i, u, z), r.at(i + 1, u, z), r.at(i + 1, v, z), r.at(i, v, z))
            b.colours.extend([lin(c)] * 4)
    b.build(col)


# Row n is centred at 8.2 + 1.8 n. Each image covers four rows.
# At harvest, valensole-harvest.ts cuts the last stretch of the three centre rows.
MARGINS = (0, 4.51, 7.3, 10.9, 16.3, 21.7, 30.7, 50, 89, 174, 323, 675, 1350)
GRASS = 4
GRAVEL = 5


def parcel(d, v):
    a = abs(v)
    if 13660 < d < 13859 and a < 15:
        return GRAVEL
    if a < 7.3:
        return GRASS
    if a < 51:
        if 100 < d < 144 and v > 16 and v < 31:
            return GRASS
        if 3300 < d < 3408:
            if 3326 < d < 3364 and 0 < v < 31:
                return GRAVEL
            if d < 3322:
                return 1
            return GRASS
        if 6442 < d < 6489:
            if v < 0:
                return 3
            if v < 20:
                return GRASS
        if 9430 < d < 9800 and v > 0:
            if 16.3 < v < 21.7 or (d > 9628 and 10.9 < v < 16.3):
                return GRAVEL
            return 1 if v < 31 else 2
        if 13660 < d < 13859:
            return GRAVEL
        if 17960 < d < 18099 and v > 16:
            return GRASS
        if 10967 < d < 11120 and v < 0:
            return GRAVEL
    if a < 89:
        if d < 330:
            return 2 if v < 0 else 1
        if 6280 < d < 6710:
            return 0 if v > 0 else 3
        if 17810 < d < 18100:
            return 3 if v < 0 else 0
    if a >= 323:
        return GRASS
    section = int((d + 80 + (v > 0) * 96 + min(5, int(a / 78)) * 134) // 193)
    return (0, 1, 0, 2, 1, 0, 3, 2, 0, 1, GRASS)[(section + 3 * (v > 0)) % 11]


def land(r, col, theme, bc):
    fields = []
    for name in ("Lavandin", "DeepLavender", "GoldWheat", "Sunflowers", "Garrigue", "Marl"):
        b = bc.Builder(name, "terrain")
        b.colours = []
        b.uvs = []
        fields.append(b)

    def strip(i, j, u, v, idx, low=0, high=0):
        b = fields[idx]
        pts = []
        for n, w, rise in ((i, u, low), (j, u, low), (j, v, high), (i, v, high)):
            x, y, z = r.at(n, w)
            p = r.s[n]
            station = p["d"]
            f = smooth(48, 191, abs(w))
            pts.append((x + (p["x"] - x) * f, y + (p["y"] + w - y) * f, z + lateral(station, w) - 0.068 + rise))
            b.uvs.append(((abs(w) - 7.3) / 7.2, station / 7.2))
            tint = 0xFFFFFF
            if idx == GRASS:
                tint = 0xB6A862 if abs(w) < 9 else 0x959753
            elif idx == GRAVEL:
                tint = 0xD4B081
            elif idx < 2 and abs(w) > 51:
                tint = 0xE4CDFF
            b.colours.append(lin(tint))
        b.quad(*pts)

    # Break at the same stations along every border so the furrows have no cracks.
    for i in range(0, len(r.s) - 1, 3):
        j = min(i + 3, len(r.s) - 1)
        d = 0.5 * (r.s[i]["d"] + r.s[j]["d"])
        raised = any(
            abs(d - centre) < span
            for centre, span in ((111, 202), (3310, 176), (6460, 152), (9630, 214), (17999, 192))
        )
        for side in (-1, 1):
            for a, b in itertools.pairwise(MARGINS):
                u, v = (a, b) if side == 1 else (-b, -a)
                idx = parcel(d, (u + v) / 2)
                if idx == GRAVEL and 9430 < d < 9800 and u > 0:
                    # Short green crowns are left behind. The standing spikes over
                    # the last 24 m of the middle three rows travel with the reel.
                    for row in range(3):
                        centre = u + 0.9 + row * 1.8
                        for t, w, z1, z2, material in (
                            (-0.9, -0.59, 0, 0, GRAVEL),
                            (-0.59, -0.28, 0, 0.19, GRASS),
                            (-0.28, 0.28, 0.19, 0.19, GRASS),
                            (0.28, 0.59, 0.19, 0, GRASS),
                            (0.59, 0.9, 0, 0, GRAVEL),
                        ):
                            strip(i, j, centre + t, centre + w, material, z1, z2)
                elif raised and idx < 2 and b < 31:
                    for row in range(round((b - a) / 1.8)):
                        centre = u + 0.9 + row * 1.8
                        top = 0.67 + 0.07 * math.sin(centre * 4)
                        for t, w, z1, z2 in (
                            (-0.9, -0.67, 0, 0.13),
                            (-0.67, -0.31, 0.13, 0.48),
                            (-0.31, 0.05, 0.48, top),
                            (0.05, 0.44, top, 0.47),
                            (0.44, 0.72, 0.47, 0.1),
                            (0.72, 0.9, 0.1, 0),
                        ):
                            strip(i, j, centre + t, centre + w, idx, z1, z2)
                else:
                    strip(i, j, u, v, idx)
    for b in fields:
        b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return p["z"] + lateral(p["d"], v) - 0.068

    return None, sample


CREAM = 0xF6DEA9
STONE = 0xD4B583
IRON = 0x343234
TIMBER = 0x785137
TILE = 0xC05D3C
BLUE = 0x46829C


def tile(mesh, vertices, index, cols, rows):
    u = index % cols / cols
    v = 1 - (1 + index // cols) / rows
    picture(
        mesh,
        vertices,
        (
            (u + 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 1 / rows - 0.003),
            (u + 0.003, v + 1 / rows - 0.003),
        ),
    )


class Plot:
    """A level frontage. Local x goes right as seen from the road, y goes into the lot."""

    def __init__(self, scene, d, v, up=0, yaw=None):
        self.s = scene
        self.art = scene.art
        self.origin, self.h = site(scene.k, d, v)
        self.z = up + lateral(d, v) - 0.063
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
        beam(self.art, self.at(*a), self.at(*b), w, w, lin(c))

    def face(self, pts, c):
        self.art.face([self.at(*p) for p in pts], (lin(c),) * len(pts))

    def label(self, x, y, z, w, h, index, a=0, sheet=None):
        ca, sa = math.cos(a), math.sin(a)
        mesh, cols, rows = sheet or (self.s.words, 4, 4)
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

    def shade(self, x, y, w, depth, z=0.02):
        # Conform a soft contact patch to the near verge, even on a slope.
        pts = []
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b, _ = self.at(x + u * w, y + v * depth)
            pts.append((a, b, self.s.k.height_at(a, b) + z + 0.061))
        picture(self.s.shade, pts, ((0, 0), (1, 0), (1, 1), (0, 1)))

    def canopy(self, x, y, z, width, high, c):
        # Irregular crowns with sunlit upper leaves.
        ring = []
        for j in range(7):
            a = j * math.tau / 7
            radius = width * (1 + 0.123 * math.cos(17 * a + x + z))
            ring.append(
                self.at(
                    x + radius * math.cos(a), y + radius * math.sin(a), z + high * 0.17 * math.sin(a * 3 + y)
                )
            )
        dark = lin(0x34402B)
        light = lin(c)
        shade = tuple(t * 0.54 for t in light[:3]) + (1,)
        top = self.at(x + 0.12 * width, y, z + high * 0.57)
        bottom = self.at(x, y, z - high * 0.51)
        for j, b in enumerate(ring):
            a = ring[j - 1]
            self.art.face((a, b, top), (shade, light, light))
            self.art.face((b, a, bottom), (light, shade, dark))

    def tree(self, x, y, size, olive=False):
        wood = 0x72523F if olive else 0x8C7457
        self.post(x, y, -0.38, size * 0.039, size * 0.86, wood, size * 0.032, 7)
        colours = (0x849772, 0xBDC8A3, 0xA9BD87) if olive else (0x5D7B37, 0x789639, 0xB2B44C)
        for j in range(7):
            a = j * math.tau / 7
            u = x + math.cos(a) * size * 0.317
            v = y + math.sin(a) * size * 0.277
            high = size * (0.675 + 0.094 * math.sin(j * 9.4 + x))
            self.bar((x, y, size * 0.27), (u, v, high), size * 0.033, wood)
            self.canopy(u, v, high, size * 0.257, size * 0.38, colours[j % 3])
        self.canopy(x, y, size * 0.84, size * 0.357, size * 0.41, colours[1])
        for j in range(11):
            a = j * math.tau / 11
            u = x + math.cos(a) * size * 0.419
            v = y + math.sin(a) * size * 0.374
            self.canopy(
                u,
                v,
                size * (0.682 + 0.121 * math.sin(2.64 * j)),
                size * 0.162,
                size * 0.22,
                colours[(j + 1) % 3],
            )
        self.shade(x - 0.06 * size, y - 0.084 * size, 0.64 * size, 0.416 * size)

    def cypress(self, x, y, size):
        self.post(x, y, -0.45, 0.156, size * 0.39, TIMBER)
        for i in range(3):
            self.post(
                x,
                y,
                size * (0.12 + 0.196 * i),
                size * (0.085 - 0.009 * i),
                size * (0.377 + 0.051 * i),
                (0x254928, 0x355426, 0x48622C)[i],
                size * (0.047 - 0.021 * i),
                9,
            )
        self.shade(x, y - 0.39, 1, 1.9)

    def home(self, w, b, high, index, detail=False):
        col = (0xDEB77B, 0xF7CD90, 0xEFAD70, 0xE3BC8D)[index]
        self.box(0, 0, -2.9, w, b, high + 2.9, col)
        for side in (-1, 1):
            if side > 0 or not detail:
                self.label(0, side * (b / 2 + 0.031), 0, w, high, index, 0, self.s.walls)
            self.label(side * (w / 2 + 0.031), 0, 0, b, high, index, math.pi / 2, self.s.walls)
        roof = (TILE, 0xD3774D, 0xAB5033, 0xD28E5A)[index]
        rise = b * 0.235
        self.art.roof(self.at(0, 0, high), w + 0.23, b + 0.26, rise, self.h + self.yaw, lin(roof))
        self.box(0, 0, high + rise - 0.03, w + 0.93, 0.29, 0.155, 0xE99359)
        self.box(w * 0.29, 0.4, high + rise - 0.66, 0.72, 0.73, 2.13, col)
        self.box(w * 0.29, 0.4, high + rise + 1.47, 0.93, 0.89, 0.17, roof)
        if not detail:
            return
        for j in range(int(high / 0.342)):
            for i in range(int(w / 0.741)):
                t = self.s.k.rng
                x = -w / 2 + 0.39 + i * 0.741 + 0.263 * (j % 2)
                tone = (
                    t.choice((0xDBAD7E, 0xCA9865, 0xDFB184, 0xEAC793))
                    if index != 1
                    else t.choice((STONE, 0xECCA89, 0xE2B17B))
                )
                self.face(
                    (
                        (x - 0.342, -b / 2 - 0.024, j * 0.342),
                        (x + 0.34, -b / 2 - 0.024, j * 0.342),
                        (x + 0.335, -b / 2 - 0.024, j * 0.342 + 0.317),
                        (x - 0.319, -b / 2 - 0.024, j * 0.342 + 0.327),
                    ),
                    tone,
                )
        # Glazed leaves, pale lintels and pairs of open shutters in front of the render.
        for j in range(3):
            self.box(
                0,
                -b / 2 - 0.07 * j,
                high - 0.56 + 0.17 * j,
                w + 0.18 * j,
                0.24 + j * 0.07,
                0.16,
                CREAM if j % 2 == 0 else STONE,
            )
        for i in range(math.ceil(w / 0.41)):
            x = -w / 2 + i * 0.41
            self.bar((x, -b / 2 - 0.427, high + 0.061), (x, 0, high + rise + 0.03), 0.092, 0xEA8956)
        for edge in (-1, 1):
            for i in range(int(high / 0.47)):
                self.box(
                    edge * (w / 2 - 0.19), -b / 2 - 0.026, i * 0.47, 0.42 + 0.18 * (i % 2), 0.19, 0.435, CREAM
                )
        for row in range(round(high / 3.43)):
            count = max(2, round(w / 3.2))
            for j in range(count):
                x = w * ((j + 0.5) / count - 0.5)
                door = row == 0 and j == count // 2
                h = 2.63 if door else 1.61
                z = 3.15 * row + (0 if door else 0.94)
                y = -b / 2 - 0.097
                self.box(x, y, z - 0.12, 1.37, 0.236, h + 0.32, CREAM)
                self.box(x, y - 0.137, z, 1.04, 0.1, h, TIMBER if door else 0x294353)
                if door:
                    self.box(x, y - 0.244, z + 0.27, 0.78, 0.072, 2.15, 0x4C6E6C)
                    continue
                self.box(x, y - 0.206, z + 0.83, 1.1, 0.057, 0.059, CREAM)
                self.box(x, y - 0.201, z, 0.066, 0.068, h, CREAM)
                for s in (-0.85, 0.85):
                    self.box(x + s, y - 0.12, z, 0.542, 0.133, h, BLUE if index % 2 == 0 else 0x699488)
                    for dz in (0.29, 1.29):
                        self.box(x + s, y - 0.21, z + dz, 0.517, 0.071, 0.076, 0x285773)
        self.shade(0, -b / 2, w * 0.55, 1.12)


class Plateau:
    def __init__(self, k):
        self.k = k
        self.art = Painted(k)
        self.shade = pictured(k, "PlateauShade")
        self.words = pictured(k, "PlateauSigns")
        self.walls = (pictured(k, "MasFacades"), 2, 2)
        self.plants = (pictured(k, "ValensolePlants"), 3, 2)

    def countryside(self):
        rng = self.k.rng
        # Distant tree lines, then short breaks in the hedges at field gates.
        for d in range(-43, 18685, 113):
            side = rng.choice((-1, 1))
            v = side * rng.uniform(55, 147)
            for j in range(rng.randint(3, 8)):
                p = Plot(self, d + j * 8, v + rng.uniform(-4, 4))
                tall = rng.uniform(6.3, 12.3)
                idx = rng.choice((0, 0, 1, 2, 5))
                for angle in (0.77, 2.25):
                    p.label(0, 0, -1.6, tall * (0.7 if idx == 2 else 1.23), tall, idx, angle, self.plants)
        for i, d in enumerate(range(370, 18400, 277)):
            if any(abs(d - c) < 144 for c in (3310, 6440, 9630, 11000, 13740, 17970)):
                continue
            sign = 1 if i % 3 == 0 or i % 7 == 2 else -1
            v = rng.uniform(18, 34)
            p = Plot(self, d, sign * v)
            if i % 4 == 0:
                self.cabanon(p, i % 3 == 0)
                p.cypress(6, 3, 11.6)
                p.cypress(8.6, 4, 9.8)
            elif i % 4 == 1:
                p.home(13.3, 7.2, 6.49, i % 3)
                p.tree(9, -1, 8.3)
            elif i % 4 == 2:
                for j in range(7):
                    p.cypress(j * 5, 0, rng.uniform(8.8, 13))
            else:
                for j in range(5):
                    p.tree(j * 6, 0, 4.45, True)
            p.box(-3, -4, -0.92, 16, 0.71, 1.85, STONE)
            p.box(-3, -4, 0.935, 16.33, 0.86, 0.14, CREAM)
        # Reflector posts on the unpaved margin, offset from the line of travel.
        for d in range(254, 18540, 127):
            if 13615 < d < 13860:
                continue
            side = 1 if d % 2 else -1
            p = Plot(self, d, 5.38 * side)
            p.post(0, 0, -0.12, 0.118, 1.09, 0xEEE3CB)
            p.post(0, 0, 0.97, 0.126, 0.226, 0xBE3929, 0.102)
        for d, v, idx in (
            (109, -5.97, 0),
            (3326, 6.5, 1),
            (6441, 6.22, 2),
            (13674, -6, 3),
            (17995, -6, 4),
            (1809, -6, 5),
        ):
            p = Plot(self, d, v, 0, -1.57)
            p.box(0, 0, 0, 0.13, 0.124, 2.52, IRON)
            p.label(0, -0.112, 1.35, 2.4, 1.045, idx)
            if idx in (0, 3, 4):
                p.label(0, -0.128, 2.39, 1.09, 0.45, 6)
            if idx == 3:
                p.label(0, -0.132, 0.54, 2.14, 0.78, 7)

    def cabanon(self, p, dovecote=False):
        h = 6.24 if dovecote else 3.7
        p.box(0, 0, -0.68, 5.3, 4.6, h + 0.68, STONE)
        p.art.roof(p.at(0, 0, h), 5.5, 4.87, 1.33, p.h + p.yaw, lin(TILE))
        p.box(0.4, -2.33, 0, 1.4, 0.12, 2.5, 0x664534)
        p.box(0.4, -2.39, 2.5, 1.94, 0.32, 0.29, TIMBER)
        for j in range(6):
            p.box(-0.2 + 0.23 * j, -2.415, 0.11, 0.027, 0.024, 2.23, 0x3C2A2A)
        for s in (-1, 1):
            for i in range(int(h / 0.52)):
                p.box(s * 2.47, -2.22, i * 0.52, 0.45 + 0.22 * (i % 2), 0.41, 0.5, CREAM)
        p.box(-2.68, 0, 1.39, 0.11, 1.26, 1.32, IRON)
        p.box(-2.73, 1, 1.39, 0.12, 0.61, 1.32, BLUE)
        if dovecote:
            p.box(0, 0, h - 0.95, 5.48, 4.72, 0.23, CREAM)
            for j in range(9):
                p.disk((j % 3 - 1) * 0.55, -2.39, 4.12 + j // 3 * 0.39, 0.158, IRON)
        p.shade(-0.69, -1.33, 3.96, 2.91)

    def mas(self):
        self.cabanon(Plot(self, 126, 21, 0.12, -0.7))
        Plot(self, 110, 24, 0.02).tree(0, 0, 9.78)
        Plot(self, 3348, 20, 0.12, -0.22).home(20.3, 8.41, 6.85, 0, True)
        Plot(self, 3359, 14, 0.1, 1.32).home(12.32, 7.08, 5.76, 1, True)
        p = Plot(self, 3344, 10)
        p.cypress(-9, 1, 10.62)
        p.cypress(-11.8, 1.96, 12.2)
        for x, w in ((-17, 10), (3, 14)):
            p.box(x, 0, -0.54, w, 0.51, 1.6, STONE)
            p.box(x, 0, 1.061, w + 0.32, 0.65, 0.14, CREAM)
            for edge in (-1, 1):
                p.box(x + edge * w / 2, 0, -0.43, 0.75, 0.74, 2.26, STONE)
                p.box(x + edge * w / 2, 0, 1.83, 0.94, 0.94, 0.22, CREAM)
        # A field gate comes off the D8 between the low walls.
        p.box(-7, -2.33, -0.28, 6.06, 5.3, 0.416, 0xCBA778)
        for j in range(3):
            Plot(self, 3331 + j * 7.3, 31.5).tree(0, 0, 4.72, True)
        for side in (-1, 1):
            for j in range(15):
                d = 3372 + j % 5 * 8.2
                Plot(self, d, side * (11.2 + j // 5 * 6.3)).tree(0, 0, 4.1 + 0.41 * math.sin(j), True)
        p = Plot(self, 3340, -13, 0.02, -2.21)
        for j in range(18):
            radius = 3.37 * (1 - (j / 18.3) ** 2.1)
            p.post(0, 0, j * 0.288, radius, 0.295, 0xAA9876 if j % 2 else STONE, radius - 0.1, 18)
        p.box(0, -3.37, 0, 1.37, 0.18, 2.06, IRON)
        p.box(0, -3.38, 2.05, 1.96, 0.38, 0.38, CREAM)
        for s in (-0.81, 0.81):
            p.box(s, -3.37, 0, 0.29, 0.26, 2.07, CREAM)
        # A second farm with a distiller's yard, away from the olive grove.
        p = Plot(self, 4934, -18, 0.18)
        p.home(17, 8, 6.9, 2, True)
        p.label(0, -4.45, 2.87, 7.1, 1.18, 5)
        for j in range(3):
            x = 12 + j * 4.7
            p.post(x, 0, 0, 2.1, 4.6, 0xC5C3AD, 2.1, 14)
            p.post(x, 0, 4.6, 2.15, 0.77, 0x857B6D, 0.31, 14)
            p.bar((x, 0, 5.36), (x, -3, 5.34), 0.37, 0xA96335)
            p.post(x, -3, 0.07, 0.18, 5.38, 0xAC5F31)

    def visitors(self):
        # A small camper pulled off beyond the hives. A visitor photographs
        # the lavender from the headland without walking through the crop.
        p = Plot(self, 6478, 10, 0.068, -0.14)
        enamel = 0xF3E5BF
        glass = 0x31495B
        paint = 0x418386
        p.shade(0, 0, 3.27, 1.81)
        p.box(0, 0, 0.34, 4.55, 1.86, 0.79, paint)
        p.box(0.24, 0, 1.12, 4.06, 1.81, 0.82, enamel)
        p.box(0.23, 0, 1.94, 4.16, 1.89, 0.104, enamel)
        p.box(0.11, 0, 2.04, 3.63, 1.65, 0.114, 0xD2C8B1)
        p.box(-1.81, 0, 1.24, 0.037, 1.68, 0.56, glass)
        p.box(-2.3, 0, 0.65, 0.052, 0.92, 0.28, IRON)
        p.box(-2.31, 0, 0.37, 0.14, 1.94, 0.155, 0xA2A096)
        p.box(-2.39, 0, 0.44, 0.013, 0.45, 0.137, 0xE5E8DE)
        for sign in (-1, 1):
            p.box(-2.29, sign * 0.692, 0.696, 0.058, 0.31, 0.224, 0xFFEDB6)
            p.box(2.29, sign * 0.77, 0.63, 0.038, 0.18, 0.32, 0xB5382A)
            for x, w in ((-1.21, 0.95), (0.015, 1.19), (1.37, 1.18)):
                p.box(x, sign * 0.913, 1.25, w, 0.033, 0.56, glass)
                p.box(x, sign * 0.937, 1.73, w, 0.023, 0.05, 0x739598)
            p.box(-1.61, sign * 1.047, 1.23, 0.18, 0.249, 0.21, IRON)
            for x in (-1.54, 1.53):
                p.disk(x, sign * 0.964, 0.381, 0.395, IRON)
                p.disk(x, sign * 0.979, 0.381, 0.223, enamel)
                p.disk(x, sign * 0.99, 0.381, 0.108, 0x798379)
        p = Plot(self, 6474, 8.74, 0.064, -0.69)
        p.shade(0, 0, 0.56, 0.413)
        skin = 0xCF895F
        for sign in (-1, 1):
            x = sign * 0.203
            p.box(x, -0.059, 0, 0.145, 0.29, 0.088, CREAM)
            p.bar((x, 0, 0.076), (x * 0.49, 0, 0.86), 0.139, 0x345169)
            p.bar((x, 0, 1.27), (x * 1.45, -0.21, 1.084), 0.122, 0xC74D30)
            p.bar((x * 1.45, -0.21, 1.084), (x * 0.59, -0.29, 1.51), 0.086, skin)
        p.post(0, 0, 0.768, 0.252, 0.62, 0xE16437, 0.205)
        p.post(0, 0, 1.35, 0.089, 0.136, skin)
        p.post(0, -0.048, 1.431, 0.134, 0.235, skin)
        p.post(0, -0.036, 1.664, 0.26, 0.032, CREAM)
        p.post(0, -0.036, 1.69, 0.155, 0.118, 0xDEB36E, 0.132)
        p.box(0, -0.245, 1.494, 0.243, 0.127, 0.153, IRON)
        p.box(0, -0.351, 1.511, 0.109, 0.12, 0.116, glass)
        p.disk(0, -0.415, 1.57, 0.053, 0x15253F)

    def cooperative(self):
        # Five silos on one side of the grain shed, two banks of five on the other.
        p = Plot(self, 11041, -32)
        p.box(0, 0, -1.5, 19, 24, 10.7, 0xDBB782)
        p.art.roof(p.at(0, 0, 9.2), 19.5, 24.3, 3.7, p.h + p.yaw, lin(0x716C63))
        for i in range(3):
            p.box((i - 1) * 6, -12.13, 0, 4.5, 0.24, 5.67, 0x4E7062)
        p.label(0, -12.37, 6.67, 16, 2.51, 8)
        for x in (-17, 17, 25):
            for i in range(5):
                y = -15 + 7.57 * i
                p.post(x, y, -2, 3.68, 17.2, 0xA3A9A0, 3.68, 18)
                for j in range(4):
                    p.post(x, y, 4.8 + j * 3.35, 3.75, 0.14, 0x6E7475, 3.75, 18)
                p.post(x, y, 15.2, 3.78, 2.34, 0xD5D8CB, 0.49, 18)
            p.box(x, 0, 17.56, 0.99, 34, 0.46, IRON)
        p.box(0, 0, -1.16, 5, 6, 24, 0x959A95)
        p.box(4, 0, 17.98, 44, 1.23, 0.66, IRON)
        for i in range(9):
            d = 9690 + i * 8.91
            p = Plot(self, d, 24 + (i % 3) * 4.3, 0.007, -0.67)
            # Rolled bales rest on the curved side.
            for j in range(16):

                def point(n, y):
                    angle = n * math.tau / 16
                    return (1.2 * math.cos(angle), y, 1.21 + 1.2 * math.sin(angle))

                p.face(
                    (point(j, -0.91), point(j + 1, -0.91), point(j + 1, 0.91), point(j, 0.91)),
                    0xCF953F if j % 2 else 0xD9A351,
                )
            for y in (-0.913, 0.913):
                p.disk(0, y, 1.21, 1.195, 0xEDC371, 16)
            for j in range(1, 4):
                p.disk(0, -0.915 - j * 0.014, 1.21, 1.22 - j * 0.29, 0xD5A14D if j % 2 else 0xE7B357, 16)
            p.shade(0, 0, 1.46, 1.25)

    def apiary(self):
        from themes import CROWD

        for j in range(18):
            d = 6451 + j % 6 * 3.03 + 1.47 * (j // 6 % 2)
            p = Plot(self, d, 8.31 + j // 6 * 3.1, 0.04, -0.71 + 0.19 * math.sin(j))
            p.shade(0, -0.28, 0.87, 0.77)
            for s in (-0.31, 0.31):
                p.box(s, 0, -0.12, 0.25, 0.79, 0.36, 0x9B9180)
            p.box(0, 0, 0.24, 1, 0.94, 0.08, TIMBER)
            p.box(0, -0.482, 0.297, 0.87, 0.29, 0.057, CREAM)
            p.box(0, -0.409, 0.336, 0.65, 0.084, 0.073, IRON)
            n = 2 if j == 0 else 2 + (j * 7 % 3)
            for i in range(n):
                c = (0x79A8B9, 0xF7CD71, 0xA99778, 0xDDE0D2, 0xB1CFA7, 0xD6875B)[(j + i * 2) % 6]
                p.box(0, 0, 0.35 + i * 0.268, 0.91, 0.762, 0.257, c)
                p.box(0, -0.396, 0.49 + i * 0.268, 0.39, 0.044, 0.061, 0x68513E)
                p.box(0, -0.42, 0.55 + i * 0.268, 0.44, 0.046, 0.028, CREAM)
            if j == 0:
                for i in range(9):
                    p.box(i * 0.093 - 0.38, 0, 0.887, 0.067, 0.75, 0.036, TIMBER)
                p.box(-1.27, 0, 0.03, 1.04, 0.9, 0.106, 0xA9B3BC)
            else:
                p.box(0, 0, 0.35 + n * 0.268, 1.02, 0.91, 0.12, 0x859598)
                p.box(0, 0, 0.47 + n * 0.268, 1.054, 0.94, 0.055, 0xCDD5D5)
        p = Plot(self, 6461, 16.7, 0.011, -0.25)
        # The open counter and jars are visible through gaps between the hives.
        for x in (-4.16, -1.9, 1.9, 4.16):
            for y in (-1.7, 1.7):
                p.box(x, y, -0.16, 0.178, 0.19, 3.35, TIMBER)
        p.box(0, 1.68, 0, 8.45, 0.34, 2.84, 0xB88757)
        for j in range(26):
            p.box(-4.15 + j * 0.33, 1.48, 0.16, 0.06, 0.091, 2.62, TIMBER)
        for i in range(44):
            x = i * 0.21 - 4.57
            for sign in (-1, 1):
                p.bar((x, 0, 4.2), (x, sign * 2.25, 3.1), 0.224, 0xA46843 if i % 2 else 0xE59A58)
        p.label(0, -2.29, 2.74, 5.19, 1.39, 9)
        p.shade(0, -0.4, 6.41, 3.59)
        for y in (-1.23, 1.14):
            p.box(0, y, 0, 7.96, 0.85, 1.07, 0x986338)
            p.box(0, y, 1.067, 8.24, 0.99, 0.106, 0xD3A268)
            for i in range(15):
                x = i * 0.485 - 3.54
                tall = 0.28 if i % 4 else 0.47
                p.post(x, y, 1.18, 0.14, tall, 0xDC801E if i % 4 else 0x543051, 0.13)
                p.post(x, y, 1.24, 0.146, 0.139, 0xFFF6CE)
                p.post(x, y, 1.18 + tall, 0.16, 0.054, 0xDEA54B)
        for j in range(6):
            x = j * 1.56 - 3.89
            p.post(x, -2.16, 2.46, 0.015, 0.66, IRON)
            p.post(x, -2.16, 2, 0.17, 0.28, 0xEC7561, 0.304, 12)
            p.post(x, -2.16, 2.28, 0.304, 0.29, 0xFFA994, 0.17, 12)
        for x in (-2.22, 1.2, 2.11):
            self.k.person(p.at(x, -2.5), p.h + 0.74, CROWD)
        p.cypress(6, 2, 11)
        p.cypress(8, 3, 9.7)
        self.sunflowers(6424, 64)
        self.sunflowers(17933, 64)

    def sunflowers(self, start, n):
        # Mature heads face together. Vary stem height and bend, keeping the disks
        # and petals on one plane and the opposite leaves on individual stems.
        for i in range(n):
            for j in range(2):
                p = Plot(self, start + i * 0.91 + j * 0.44, -7.16 - j * 1.19, 0, -1.98 + 0.127 * math.sin(i))
                z = 1.46 + 0.31 * math.sin(i * 5 + j) + 0.11 * math.cos(i * 4.78)
                p.bar((0, 0.15, 0), (0, 0, z), 0.054, 0x5A742D)
                for a in (-1, 1):
                    h = z * 0.55 + a * 0.19
                    p.face(
                        (
                            (0, 0.05, h),
                            (a * 0.26, -0.14, h + 0.14),
                            (a * 0.46, 0.03, h + 0.12),
                            (a * 0.25, 0.17, h + 0.2),
                        ),
                        0x567624,
                    )
                p.disk(0, -0.032, z, 0.224, 0xFFB516, 14)
                for k in range(12):
                    angle = math.tau * k / 12
                    p.face(
                        tuple(
                            (math.cos(angle + da) * r, y, z + math.sin(angle + da) * r)
                            for r, y, da in (
                                (0.12, -0.054, -0.34),
                                (0.284, -0.018, -0.13),
                                (0.312, 0.011, 0),
                                (0.288, -0.024, 0.25),
                            )
                        ),
                        0xFFCE1F if k % 2 else 0xFFE04A,
                    )
                p.disk(0, -0.064, z, 0.124, 0x562F19, 14)
                p.disk(0, -0.081, z, 0.083, 0x7E421A, 12)

    def cage(self, p, x, y, h):
        # Open iron ribs around the bell and a marker at the top of each hour.
        for i in range(8):
            a = i * math.pi / 4
            u = math.cos(a)
            v = math.sin(a)
            for z, r, b, t in ((0, 1.7, 2.6, 1.62), (2.6, 1.62, 3.6, 1.29), (3.6, 1.29, 4.47, 0.23)):
                p.bar((x + u * r, y + v * r, h + z), (x + u * t, y + v * t, h + b), 0.099, IRON)
        for z, r in ((0.3, 1.76), (2.63, 1.79), (3.61, 1.38)):
            p.post(x, y, h + z, r, 0.117, IRON, r, 8)
        self.bell(p, x, y, h + 0.72, 0.833)
        p.post(x, y, h + 4.47, 0.085, 1.98, IRON)
        p.box(x, y, h + 5.76, 1.19, 0.11, 0.107, IRON)
        p.face(
            (
                (x, y, h + 5.58),
                (x + 1.42, y, h + 5.12),
                (x + 0.93, y, h + 4.93),
                (x + 1.51, y, h + 4.55),
                (x, y, h + 4.76),
            ),
            0xD58127,
        )

    def bell(self, p, x, y, z, r):
        p.post(x, y, z - 0.38 * r, 0.21 * r, 0.64 * r, IRON)
        for radius, top, offset, height in (
            (1, 0.72, 0, 0.39),
            (0.72, 0.51, 0.39, 1.12),
            (0.51, 0.16, 1.51, 0.21),
        ):
            p.post(x, y, z + r * offset, r * radius, height * r, 0x926034, r * top, 12)
        p.post(x, y, z + 1.72 * r, r * 0.14, 0.57 * r, TIMBER)

    def clock(self, p, x, y, z, r):
        p.disk(x, y, z, 1.1 * r, IRON, 28)
        p.disk(x, y - 0.054, z, r, 0xFFE8BD, 28)
        for i in range(12):
            t = math.tau * i / 12
            p.bar(
                (x + 0.74 * r * math.cos(t), y - 0.091, z + 0.74 * r * math.sin(t)),
                (x + 0.91 * r * math.cos(t), y - 0.091, z + 0.91 * r * math.sin(t)),
                0.085 * r,
                IRON,
            )
        for a in (0.65, 2.53):
            p.bar(
                (x, y - 0.143, z),
                (x + 0.68 * r * math.cos(a), y - 0.143, z + 0.68 * r * math.sin(a)),
                0.105 * r,
                IRON,
            )

    def gate(self, p):
        for s in (-1, 1):
            p.box(s * 3.22, 0, -1, 2.51, 3.4, 8.6, STONE)
            p.box(s * 2.12, -1.74, -0.7, 0.42, 0.21, 4.17, CREAM)
            p.box(s * 2.12, -1.87, 3.47, 0.63, 0.33, 0.28, CREAM)
            # Build the soffit, spandrel and individual stones over a clear opening.
            for j in range(6):

                def edge(n, y, side=s):
                    u = n / 6
                    return (side * 1.98 * (1 - u**1.63), y, 3.72 + u * 2.68)

                for y in (-1.69, 1.69):
                    a = edge(j, y)
                    b = edge(j + 1, y)
                    p.face((a, b, (b[0], y, 7.6), (a[0], y, 7.6)), STONE)
                p.face((edge(j, -1.69), edge(j, 1.69), edge(j + 1, 1.69), edge(j + 1, -1.69)), 0x95704E)
                p.bar(edge(j, -1.81), edge(j + 1, -1.81), 0.39, CREAM if j % 2 else 0xECC78E)
        p.box(0, 0, 7.61, 9.13, 3.55, 0.24, CREAM)
        p.art.roof(p.at(0, 0, 7.85), 9.1, 3.7, 0.89, p.h + p.yaw, lin(TILE))

    def puimoisson(self):
        p = Plot(self, 18028, 58, 0.08, -0.72)
        p.box(0, 0, -8, 7.72, 7.72, 24.8, STONE)
        for h in (7.87, 12.41, 16.8):
            p.box(0, 0, h, 8.24, 8.24, 0.42, CREAM)
        for side in (-1, 1):
            for j in range(20):
                p.box(3.58 * side, -3.82, 1.6 + j * 0.71, 0.51 + 0.18 * (j % 2), 0.23, 0.665, CREAM)
        p.box(0, -3.89, 13.74, 0.58, 0.22, 1.95, IRON)
        p.box(0, 0, 17.22, 8.02, 8.02, 0.21, STONE)
        for u in (-1, 1):
            for v in (-1, 1):
                p.box(2.76 * u, 2.76 * v, 17.4, 2.18, 2.18, 5.37, STONE)
            for i in range(10):

                def arch(j):
                    a = j * math.pi / 10
                    return 1.72 * math.cos(a), 20.98 + 1.72 * math.sin(a)

                x, z = arch(i)
                a, h = arch(i + 1)
                p.face(((x, u * 3.85, z), (a, u * 3.85, h), (a, u * 3.85, 22.84), (x, u * 3.85, 22.84)), STONE)
                p.face(((u * 3.85, x, z), (u * 3.85, a, h), (u * 3.85, a, 22.84), (u * 3.85, x, 22.84)), STONE)
                p.bar((x, u * 3.91, z), (a, u * 3.91, h), 0.27, CREAM)
                p.bar((u * 3.91, x, z), (u * 3.91, a, h), 0.27, CREAM)
        self.bell(p, 0, 0, 18.63, 1.62)
        p.box(0, 0, 22.77, 8.24, 8.24, 0.43, CREAM)
        p.box(0, 0, 23.19, 7.78, 7.78, 0.91, STONE)
        for s in (-1, 1):
            for j in range(-3, 4, 2):
                p.box(j * 1.15, s * 3.48, 24.09, 0.81, 0.82, 0.72, CREAM)
                if abs(j) == 1:
                    p.box(s * 3.48, j * 1.15, 24.09, 0.81, 0.82, 0.72, CREAM)
        self.clock(p, 0, -4, 24.21, 1.91)
        self.cage(p, 0, 0, 24.13)
        gate = Plot(self, 17991, 19, 0.07, -0.56)
        self.gate(gate)
        for s in (-1, 1):
            gate.box(7.39 * s, 0, -2, 5.92, 0.77, 4.3, STONE)
            gate.box(7.39 * s, 0, 2.3, 5.96, 0.85, 0.186, CREAM)
            gate.cypress(s * 6.09, 1.67, 7.93)
        gate.shade(0, 0, 6.8, 2.87)
        self.cabanon(Plot(self, 17980, 32, 0.13, -0.58), True)

    def blaise(self):
        p = Plot(self, 13759, 32, 0.07, -0.68)
        p.box(0, 6, -3, 15, 18, 15.63, STONE)
        p.art.roof(p.at(0, 6, 12.63), 18, 15, 6.4, p.h + p.yaw + math.pi / 2, lin(TILE))
        p.box(0, -3.13, -1, 15.1, 0.55, 13.9, 0xE4BE87)
        p.face(((-7.55, -3.43, 12.89), (7.55, -3.43, 12.89), (0, -3.43, 19.04)), STONE)
        for s in (-1, 1):
            p.bar((0, -3.51, 19.16), (s * 7.75, -3.51, 12.84), 0.49, CREAM)
            p.box(6.9 * s, -3.57, -1, 1.23, 0.84, 14.94, CREAM)
        p.post(0, -3.45, 19.13, 0.135, 2.44, IRON)
        p.box(0, -3.46, 20.62, 1.45, 0.18, 0.144, IRON)
        p.disk(0, -3.56, 12.67, 2.67, CREAM, 24)
        p.disk(0, -3.64, 12.67, 2.21, 0x2E5062, 24)
        for j in range(12):
            angle = j * math.pi / 6
            p.bar(
                (0, -3.75, 12.67), (2.18 * math.cos(angle), -3.75, 12.67 + 2.18 * math.sin(angle)), 0.167, CREAM
            )
        p.disk(0, -3.83, 12.67, 0.61, CREAM)
        for j in (-1, 0, 1):
            x = 3.31 * j
            p.box(x, -3.54, 1, 2.09, 0.18, 6.21, IRON)
            p.face(((x - 1.04, -3.64, 7.21), (x + 1.04, -3.64, 7.21), (x, -3.64, 9.19)), IRON)
            for side in (-1, 1):
                p.bar((x + side * 1.07, -3.73, 7.21), (x, -3.73, 9.2), 0.26, CREAM)
        p.box(9, 3, -4, 6.8, 6.8, 27.46, STONE)
        for h in (15.07, 18.06, 23.16):
            p.box(9, 3, h, 7.19, 7.19, 0.51, CREAM)
        for i in (-1, 1):
            x = 9 + i * 1.48
            p.box(x, -0.51, 18.72, 1.33, 0.26, 3.21, IRON)
            p.disk(x, -0.65, 21.93, 0.68, IRON)
            p.box(12.49, 3 + i * 1.48, 18.72, 0.26, 1.37, 3.81, IRON)
        crown = [(9 + x, 3 + y, 23.67) for x, y in ((-3.67, -3.67), (3.67, -3.67), (3.67, 3.67), (-3.67, 3.67))]
        for j, b in enumerate(crown):
            p.face((crown[j - 1], b, (9, 3, 30.41)), TILE if j % 2 else 0xB97449)
        p.box(-8, 0, -3, 5.3, 5.46, 23, STONE)
        p.box(-8, 0, 19.93, 5.81, 5.91, 0.46, CREAM)
        self.clock(p, -8, -2.91, 17, 1.9)
        self.cage(p, -8, 0, 20.42)

    def fountain(self):
        # Four brass downpipes line up with the free-falling jets in ValensoleFields.
        p = Plot(self, 13734, 9.34, 0.08)
        p.post(0, 0, -0.25, 2.97, 0.44, STONE, 2.88, 20)
        p.post(0, 0, 0.19, 2.69, 0.49, 0x74BDAC, 2.69, 20)
        for i in range(20):
            angle = i * math.pi / 10
            x = 2.59 * math.cos(angle)
            y = 2.59 * math.sin(angle)
            p.box(x, y, 0.19, 0.34, 0.809, 0.54, STONE if i % 2 else 0xCFAD83, angle)
            p.box(x, y, 0.73, 0.46, 0.813, 0.14, CREAM, angle)
        for z, r, h, t in (
            (0.55, 1.11, 0.44, 0.83),
            (0.99, 0.84, 0.15, 0.95),
            (1.14, 0.96, 0.29, 0.68),
            (1.43, 0.66, 1.61, 0.61),
            (3.04, 0.64, 0.29, 0.97),
            (3.33, 1.04, 0.23, 1.04),
            (3.56, 0.77, 0.37, 0.51),
            (3.93, 0.48, 0.73, 0.89),
            (4.66, 0.94, 0.19, 0.85),
            (4.85, 0.85, 0.43, 0.26),
            (5.28, 0.32, 0.67, 0.046),
        ):
            p.post(0, 0, z, r, h, CREAM if h < 0.3 else STONE, t, 14)
        p.shade(0, 0, 3.89, 3.93)
        for j in range(4):
            x = math.cos(j * math.pi / 2)
            y = math.sin(j * math.pi / 2)
            p.bar((x * 0.47, y * 0.47, 2.59), (x * 1.37, y * 1.37, 2.59), 0.108, 0x926037)
            p.post(1.37 * x, 1.37 * y, 2.41, 0.096, 0.26, 0x8D6247)
            p.post(1.37 * x, 1.37 * y, 2.41, 0.124, 0.069, 0xD69845)

    def square(self):
        from themes import CROWD

        self.fountain()
        for i, d in enumerate((13702, 13714, 13726, 13738, 13750, 13762, 13774, 13786)):
            p = Plot(self, d, -17.4, 0.16)
            p.home(11.91, 7.31, 8.89 + i % 3 * 0.57, (i + 1) % 4, i in (2, 3, 4))
            colour = (0xBA4732, 0x28695E, 0x456F97)[i % 3]
            for j in range(15):
                x = -4.8 + j * 0.64
                c = colour if j % 2 else 0xFFEFD1
                p.face(((x, -4, 3.8), (x + 0.64, -4, 3.8), (x + 0.64, -7.15, 2.72), (x, -7.15, 2.72)), c)
                p.box(x + 0.32, -7.16, 2.47, 0.64, 0.047, 0.25, c)
            p.label(0, -4.17, 3.93, 6.37, 1.19, 10 + i % 3)
            for x in (-2.43, 2.37):
                p.post(x, -7.83, 0, 0.079, 2.72, TIMBER)
                p.post(x, -7.83, 2.18, 1.61, 0.69, 0xFFF2CC, 0.14, 10)
                p.post(x, -7.83, 0.76, 0.64, 0.082, CREAM)
                for sign in (-1, 1):
                    p.box(x + 0.94 * sign, -7.83, 0.03, 0.57, 0.51, 0.48, colour)
                    p.box(x + 1.19 * sign, -7.83, 0.5, 0.07, 0.53, 0.51, colour)
            self.k.person(p.at(1.29, -8.51), p.h + 0.95, CROWD)
        for j, d in enumerate((13697, 13706, 13746, 13753, 13761, 13769, 13778)):
            p = Plot(self, d, 9.4, 0.06, -0.12)
            ink = (0xF5C870, 0xA98CC3, 0xC4603F, 0x648576)[j % 4]
            for x in (-2.57, 2.57):
                for y in (-1.36, 1.36):
                    p.box(x, y, -0.23, 0.109, 0.122, 2.92, TIMBER)
                p.post(x, -1.87, -0.08, 0.284, 0.77, TILE, 0.433)
                for a in range(4):
                    p.canopy(
                        x + 0.23 * math.cos(a * 1.56),
                        -1.87 + 0.21 * math.sin(a * 1.56),
                        0.873,
                        0.235,
                        0.41,
                        0xDA4D5F,
                    )
            p.art.roof(p.at(0, 0, 2.63), 5.36, 3.14, 1.48, p.h + p.yaw, lin(ink))
            p.box(0, -0.91, 0, 4.83, 1.21, 0.93, TIMBER)
            p.label(0, -1.61, 0.08, 3.12, 0.82, 13 + j % 3)
            p.shade(0, -1, 3.81, 2.73)
            for i in range(12):
                x = -2.13 + i * 0.39
                p.post(x, -1, 0.93, 0.16, 0.403, 0xD1812E if j % 2 else 0x76468B)
                p.post(x, -1, 1.32, 0.12, 0.089, CREAM)
            for x in (-1.8, 0.69):
                self.k.person(p.at(x, -2.44), p.h + x, CROWD)
        for d, v, h in (
            (13718, 12, 10.6),
            (13725, 19.8, 9.41),
            (13783, 11, 13.2),
            (13797, -9, 12),
            (13767, -7, 9.7),
            (18021, 11, 9.7),
            (18057, 12, 11.43),
            (18049, -11, 8.16),
        ):
            Plot(self, d, v).tree(0, 0, h)
        # Retaining wall and paved fan of steps up to the church.
        p = Plot(self, 13759, 32, 0.07, -0.68)
        for i in range(12):
            p.box(0, -3.64 - 0.67 * i, -2.9, 8.46 + 0.21 * i, 0.71, 3.01 - 0.168 * i, 0xE9C58E)
        for side in (-1, 1):
            p.box(side * 9.64, -7, -2.99, 8.26, 0.83, 3.46, STONE)
            p.box(side * 9.64, -7, 0.47, 8.33, 1.09, 0.19, CREAM)
        for j in range(3):
            Plot(self, 13713 + j * 9.51, 29, 0.16).home(9.34, 6.91, 7.84 + j * 0.68, j, False)
        p = Plot(self, 13727, 12.21)
        # Slatted bench near the plane trees.
        for z, y in ((0.54, -0.36), (0.54, -0.15), (0.54, 0.06), (0.76, 0.16), (0.99, 0.18)):
            p.box(0, y, z, 3.26, 0.172, 0.13, TIMBER)
        for x in (-1.26, 1.26):
            p.box(x, -0.14, 0, 0.17, 0.51, 0.54, IRON)
            p.box(x, 0.21, 0, 0.11, 0.115, 1.21, IRON)
        p.shade(0, 0, 2.21, 0.67)
        self.blaise()
        self.puimoisson()
        for centre in (13759, 18023):
            for row in range(5):
                for i in range(-7, 8):
                    x = 12 * i + row % 2 * 5.81
                    if centre == 13759 and -53 < x < 40 and row < 3:
                        continue
                    if centre == 13759 and row == 0 and x < 36:
                        continue
                    if centre == 18023 and ((row < 2 and -54 < x < -20) or (row == 3 and abs(x) < 14)):
                        continue
                    d = centre + x
                    v = 21.43 + row * 12.6 + 2.41 * math.sin(i * 4.7)
                    p = Plot(self, d, v, 0.06, -0.151 * math.sin(i * 7 + row))
                    # Leave the shopfront labelled Valensole in its own village.
                    facade = (i + row) % (4 if centre == 13759 else 3)
                    p.home(10.3 + i % 2, 7.14 + row % 2, 5.13 + (i + row * 2) % 5, facade)
                    if (i + row) % 5 == 0:
                        p.cypress(-5.14, -4, 9.47)

    def ranges(self):
        # A closed ring in each layer keeps the ridges continuous around the bends.
        ridge = Painted(self.k, "peaks")
        rng = self.k.rng
        for layer, (width, base, rise, low, high, lit) in enumerate(
            (
                (665, 626, 42, 0x8D9A70, 0x657C58, 0xA8AB78),
                (1210, 696, 142, 0x708C88, 0x567679, 0x899783),
                (2340, 839, 279, 0x839BAB, 0x6B84A6, 0xBDBAA6),
            )
        ):
            side = [(d, -width) for d in range(-width, 18701 + width, 74)]
            ring = (
                side
                + [(18700 + width, y) for y in range(-width, width + 481, 61)]
                + [(d, 480 + width) for d, v in reversed(side)]
                + [(-width, y) for y in range(width + 480, -width, -61)]
            )
            last = None
            first = None
            for i, (x, y) in enumerate(ring):
                run = i * 70
                wave = (
                    0.87
                    + 0.42 * math.cos(run / 421 + layer)
                    + 0.18 * math.sin(run / 111)
                    + rng.uniform(-0.1, 0.12)
                )
                if x >= 18700 + width:
                    wave += 0.86 * math.exp(-(((y - 340) / 1260) ** 2))
                z = base + wave * rise
                points = ((x, y, 460), (x + 22, y + 15, z - 0.51 * rise), (x, y, z))
                if not first:
                    first = points
                if last:
                    colour = lin(lit if points[2][2] - last[2][2] > rise * 0.065 else high)
                    ridge.face(
                        (points[0], last[0], last[1], points[1]), (lin(low), lin(low), lin(high), lin(high))
                    )
                    ridge.face((points[1], last[1], last[2], points[2]), (lin(high), lin(high), colour, colour))
                last = points
            ridge.face((first[0], last[0], last[2], first[2]), (lin(low), lin(low), lin(high), lin(high)))


def scenery(k):
    scene = Plateau(k)
    scene.countryside()
    scene.mas()
    scene.visitors()
    scene.apiary()
    scene.cooperative()
    scene.square()
    scene.ranges()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.39,
    "land": {"mid": 0xBCAA7C},
    "sky": [0xFFDCAA, 0xB5DDFF, 0x64B6F2, 0x277CDB, 0x04529F],
    "haze": 0xAAC3DD,
    "light": [0xFFE2AE, 2.75],
    "fill": [0xDAE6FE, 0xE8BD87],
    "sun_radius": 4,
    "sun_altitude": 0.79,
    "sun_azimuth": -0.94,
}
