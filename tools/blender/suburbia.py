"""Maple Avenue at daybreak, ending in a broad cul-de-sac."""

import itertools
import math
import random

from arenberg import beam
from iten_landmarks import picture, pictured, site
from mathutils import Vector
from worldkit import Painted, lin

PROFILE = [
    [0, 85],
    [800.0, 81.9913],
    [1250.0, 81.7165],
    [1700.0, 82.3866],
    [2150.0, 83.5292],
    [2600.0, 85.6168],
    [2850.0, 87.5641],
    [3250.0, 84.7998],
    [3700.0, 84.5249],
    [4150.0, 85.195],
    [4600.0, 86.3377],
    [4850.0, 88.2849],
    [5250.0, 85.5206],
    [5700.0, 85.2457],
    [5925.0, 85.817],
    [6175.0, 87.7643],
    [6575.0, 85.0],
]


def elevation(d):
    for (a, z), (b, y) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (y - z) * max(0, (d - a) / (b - a))
    return PROFILE[-1][1]


def heading(d):
    if d < 6270:
        return 0.26 * math.sin(d / 328) + 0.16 * math.sin(d / 182) + 0.07 * math.cos(d / 80)
    initial = 0.26 * math.sin(6270 / 328) + 0.16 * math.sin(6270 / 182) + 0.07 * math.cos(6270 / 80)
    return initial + min(1, (d - 6270) / 116) * math.pi * 1.70


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
        x += bc.STEP * math.cos(heading(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(heading(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


# Blender measures positive offsets to the left. Keep the grade under the
# sidewalks and under the actor positions (which use right-positive lanes).
def width(d):
    return 4.25 + 1.68 * max(0, 1 - abs(d - 6330) / 93)


def quad(mesh, pts, u=0, v=0, right=1, top=1):
    picture(mesh, pts, ((u, v), (right, v), (right, top), (u, top)))


def road(r, st, length, col, bc):
    asphalt = bc.Builder("MapleRoad", "terrain")
    asphalt.colours, asphalt.uvs = [], []
    for i, p in enumerate(r.s[:-1]):
        w = width(p["d"])
        w1 = width(r.s[i + 1]["d"])
        quad(asphalt, [r.at(j, v, 0.035) for j, v in ((i, -w), (i + 1, -w1), (i + 1, w1), (i, w))])
    asphalt.build(col)


def land(r, col, theme, bc):
    lawn = bc.Builder("MapleLawns", "terrain")
    lawn.colours = []
    lawn.uvs = []

    # A single ground elevation at each world coordinate keeps the returning road above its lawn.
    # Sample the closest centreline and project along the local tangent to interpolate its grade.
    def ground(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        dx = x - p["x"]
        dy = y - p["y"]
        h = p["h"]
        v = -dx * math.sin(h) + dy * math.cos(h)
        along = p["d"] + max(-5, min(5, dx * math.cos(h) + dy * math.sin(h)))
        return elevation(along) - 0.26 + min(1, abs(v) / 85) * 0.52 * math.sin(x / 162 + y / 63)

    xmin = min(p["x"] for p in r.s) - 400
    xmax = max(p["x"] for p in r.s) + 400
    ymin = min(p["y"] for p in r.s) - 360
    ymax = max(p["y"] for p in r.s) + 360
    prev = None
    for x in range(math.floor(xmin), math.ceil(xmax) + 16, 16):
        row = [(x, y, ground(x, y)) for y in range(math.floor(ymin), math.ceil(ymax) + 16, 16)]
        if prev:
            for a, b, c, e in zip(prev, prev[1:], row[1:], row):
                picture(lawn, (a, e, c, b), [(xx / 9, yy / 9) for xx, yy, z in (a, e, c, b)])
        prev = row
    for i, p in enumerate(r.s[:-1]):
        if 6220 < p["d"] < 6430:
            continue
        for side in (-1, 1):
            for a, b, lo, hi in ((4.27, 20, 0.10, 0.10), (20, 28, 0.10, -0.38)):
                pts = [
                    r.at(j, side * v, z) for j, v, z in ((i, a, lo), (i + 1, a, lo), (i + 1, b, hi), (i, b, hi))
                ]
                quad(lawn, pts)
    return lawn.build(col), lambda x, y: ground(x, y) + 0.14


CREAM, TEAL, BRASS, STONE, INK, TILE, GLOW = map(
    lin, (0xF5E7CF, 0x147674, 0xCB9851, 0x9B8B83, 0x273039, 0x8E4034, 0xFFBE5F)
)
ASPHALT, WALK, KERB, TRIM, METAL, WOOD = map(lin, (0x56525A, 0xBCAEA5, 0x898389, 0xEEE2CE, 0x687277, 0x835C40))


def tint(colour, scale):
    return tuple(c * scale for c in colour[:3]) + (1,)


def plate(art, pts, col):
    art.face(pts, (col,) * len(pts))


def crown(art, at, x, y, z, radius, height, col, n=7):
    # Irregular jointed facets, brightest around the upper south-facing edge.
    low, wide = [], []
    for i in range(n):
        a = math.tau * i / n
        dx, dy = radius * math.cos(a), radius * math.sin(a)
        low.append(at(x + 0.73 * dx, y + 0.73 * dy, z))
        wide.append(at(x + dx, y + dy, z + height * (0.47 + 0.07 * (i % 2))))
    cap = at(x + 0.08 * radius, y, z + height)
    for i in range(n):
        art.face((low[i - 1], low[i], wide[i], wide[i - 1]), (tint(col, 0.28), tint(col, 0.28), col, col))
        art.face((wide[i - 1], wide[i], cap), (col, col, tint(col, 1.4)))


def branch(art, a, b, radius, end, sides):
    # Trunks stay round even when seen along the axis of an upper leaf card.
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    u = axis.cross(Vector((1, 0, 0))).normalized()
    v = axis.cross(u)
    bark = lin(0x55413A)
    points = []
    for i in range(sides + 1):
        t = math.tau * i / sides
        n = u * math.cos(t) + v * math.sin(t)
        points.append((a + n * radius, b + n * end, tint(bark, 0.65 - 0.43 * n.y)))
    for (p, q, c), (r, s, d) in itertools.pairwise(points):
        art.face((p, r, s, q), (c, d, d, c))


class Avenue:
    def __init__(self, k):
        self.k = k
        self.rng = random.Random(2222)
        self.art = Painted(k)
        self.leaves = pictured(k, "MapleCanopy")
        self.facades = pictured(k, "MapleClapboard")
        self.signs = pictured(k, "AvenueSigns")
        self.shade = pictured(k, "MapleShade")
        self.cars = pictured(k, "AvenueCars")

    def maple(self, at, x, y, height, tile, near=False):
        art, rng = self.art, self.rng
        w = height * rng.uniform(1.14, 1.34)
        # Upper foliage only. Keep the sunlit leaves and fade out the atlas
        # trunk in the material. Place each fork inside one leaf cluster.
        lean = rng.uniform(-0.7, 0.7)
        if near:
            foot = at(x, y, -0.13)
            knee = at(x + 0.05, y, 0.6)
            fork = at(x + 0.4 * lean, y, height * 0.242)
            branch(art, foot, knee, height * 0.041, height * 0.023, 7)
            branch(art, knee, fork, height * 0.026, height * 0.021, 7)
            for i in range(4):
                angle = i * math.pi / 2 + 0.26 + 0.37 * rng.random()
                dx, dy = math.cos(angle) * w, math.sin(angle) * w
                joint = at(x + 0.11 * dx + lean, y + 0.11 * dy, height * (0.295 + 0.046 * (i % 3)))
                branch(art, fork, joint, height * 0.014, height * 0.009, 5)
                twig = at(x + 0.213 * dx, y + 0.207 * dy, height * 0.498)
                branch(art, joint, twig, height * 0.011, 0.048, 5)
                branch(
                    art,
                    twig,
                    at(x + 0.217 * dx - 0.067 * dy, y + 0.212 * dy + 0.073 * dx, height * 0.623),
                    0.052,
                    0.019,
                    4,
                )
                branch(
                    art,
                    twig,
                    at(x + 0.255 * dx + 0.061 * dy, y + 0.253 * dy - 0.064 * dx, height * 0.581),
                    0.048,
                    0.014,
                    4,
                )
            # A translucent print of the tree falls across the pavement.
            # The second silhouette breaks up the edge with a different crown.
            for j in range(2 if y < 0 else 1):
                k = 0.34 * w
                dy = height * (0.91 + 0.21 * j)
                dx = -height * (0.35 + 0.19 * j)
                corners = ((-k, 0), (k, 0), (k + dx, dy), (dx - k, dy))
                pts = [at(x + a, y + b, 0.169) for a, b in corners]
                base = ((tile + j) % 4) / 4
                quad(self.shade, pts, base, 0.02, base + 0.249, 0.99)
        else:
            # Distant silhouettes sit behind the upper-storey roofline.
            branch(art, at(x, y, -0.53), at(x + lean, y, height * 0.58), 0.33, 0.12, 4)
        for i in range(3 if near else 2):
            angle = 0.22 + (i * math.pi / (3 if near else 2)) + rng.random() * 0.34
            dx, dy = math.cos(angle) * w * 0.5, math.sin(angle) * w * 0.5
            base = ((tile + i) % 4) / 4
            bottom = max(4.06, height * (0.20 + 0.022 * i))
            quad(
                self.leaves,
                [
                    at(x + a + lean, y + b, z)
                    for a, b, z in (
                        (-dx, -dy, bottom),
                        (dx, dy, bottom),
                        (0.97 * dx, 0.97 * dy, height),
                        (-0.97 * dx, -0.97 * dy, height),
                    )
                ],
                base + 0.001,
                0.16,
                base + 0.249,
                0.995,
            )

        # Inclined layers reach out over the road instead of meeting
        # at one vertical axis. Trunk and limbs remain solid beneath.
        if near:
            inward = -1 if y > 0 else 1
            for i in range(3):
                a = -0.55 + i * 1.13 + rng.uniform(-0.27, 0.27)
                long = rng.uniform(3.3, 4.35)
                cx, cy = x + 2.9 * math.sin(a), y + inward * (3.7 if i < 2 else -0.69)
                dx, dy = long * math.cos(a), long * math.sin(a)
                base = ((tile + i + 1) % 4) / 4
                z = 3.98 + rng.random() * 0.855
                top = z + 5.73 + rng.uniform(-0.47, 0.81)
                pts = (
                    (cx - dx, cy - dy, z + 0.46),
                    (cx + dx, cy + dy, z),
                    (cx + dx + 0.53, cy + dy - inward * 2.81, top),
                    (cx - dx + 0.53, cy - dy - inward * 2.81, top + 0.46),
                )
                quad(self.leaves, [at(*pt) for pt in pts], base + 0.002, 0.206, base + 0.248, 0.99)

    def grove(self, at, x, y, span):
        # Plant behind the houses to close the gaps between roofs.
        rng = self.rng
        for i in range(4):
            centre = x + (i - 1.5) * span * 0.25
            a, b, _ = at(centre, y, 0)
            if self.k.road.tree.find((a, b, 0))[2] < 17:
                continue
            radius = rng.uniform(6.9, 10.74)
            top = rng.uniform(8.82, 15.68)
            base = rng.randrange(4) / 4
            left, right = centre - radius, centre + radius
            quad(
                self.leaves,
                [
                    at(u, y + v, z)
                    for u, v, z in (
                        (left, -2.12, -3.4),
                        (right, 2.12, -3.4),
                        (right, 2.12, top),
                        (left, -2.12, top),
                    )
                ],
                base + 0.001,
                0.265,
                base + 0.249,
                0.994,
            )

    def globe(self, at, x, y):
        # Dickson Hill's low opal globes sit on green flared columns.
        art = self.art
        green = lin(0x244B4A)
        for r, top, z, h in (
            (0.24, 0.19, 0.07, 0.22),
            (0.17, 0.081, 0.29, 0.25),
            (0.093, 0.058, 0.54, 2.12),
            (0.075, 0.16, 2.66, 0.133),
        ):
            art.tube(at(x, y, z), r, top, h, green, green, 7)
        lit = lin(0xFFF5BF)
        art.tube(at(x, y, 2.75), 0.125, 0.226, 0.158, GLOW, lit, 8)
        art.tube(at(x, y, 2.908), 0.226, 0.206, 0.14, lit, lit, 8)
        art.tube(at(x, y, 3.048), 0.206, 0.093, 0.124, lit, lit, 8, cap=lit)

    def sign(self, at, x, y, which):
        self.art.tube(at(x, y, 0.08), 0.048, 0.048, 2.92, METAL, METAL, 6)
        # With the post on the far corner, the blade reads from the approaching lane.
        for tile, low, high, wide, offset in ((0, 1.65, 2.53, 0.44, -0.067), (1, 2.59, 3.15, 0.84, -0.073)):
            quad(
                self.signs,
                [at(x + offset, y + v, z) for v, z in ((wide, low), (-wide, low), (-wide, high), (wide, high))],
                tile / 4,
                0,
                (tile + 1) / 4,
                1,
            )
        quad(
            self.signs,
            [at(x + u, y + 0.068, z) for u, z in ((-0.73, 2.39), (0.73, 2.39), (0.73, 2.95), (-0.73, 2.95))],
            which / 4,
            0,
            (which + 1) / 4,
            1,
        )

    def hydrant(self, at, h, x, y):
        art = self.art
        yellow, blue = lin(0xF4AA18), lin(0x276392)
        for r, top, z, length, c in (
            (0.19, 0.19, 0.07, 0.11, yellow),
            (0.138, 0.132, 0.18, 0.5, yellow),
            (0.178, 0.168, 0.68, 0.075, yellow),
            (0.156, 0.064, 0.755, 0.134, blue),
        ):
            art.tube(at(x, y, z), r, top, length, c, c, 8, cap=c)
        art.box(at(x, y, 0.413), (0.432, 0.148, 0.142), h, blue)
        art.box(at(x, y, 0.46), (0.177, 0.41, 0.167), h, blue)

    def mailbox(self, at, h, x, y, side, colour):
        art = self.art
        art.box(at(x, y, 0.04), (0.111, 0.111, 1.045), h, WOOD)
        art.box(at(x, y - side * 0.053, 1.036), (0.134, 0.454, 0.093), h, WOOD)
        art.box(at(x, y - side * 0.09, 1.11), (0.28, 0.524, 0.216), h, colour)
        self.gable(at, x, y - side * 0.09, 1.326, 0.145, 0.27, 0.07, colour)
        red = lin(0xE03020)
        art.box(at(x - 0.15, y - side * 0.282, 1.237), (0.025, 0.037, 0.239), h, red)
        art.box(at(x - 0.15, y - side * 0.238, 1.413), (0.03, 0.135, 0.08), h, red)

    def bookcase(self, at, h, x, y):
        art = self.art
        art.box(at(x, y, 0.07), (0.12, 0.12, 0.95), h, WOOD)
        art.box(at(x, y, 1), (0.84, 0.43, 0.669), h, TEAL)
        self.gable(at, x, y, 1.65, 0.47, 0.27, 0.198, TILE)
        for level in (1.03, 1.33):
            art.box(at(x, y - 0.2, level), (0.83, 0.09, 0.04), h, CREAM)
            for i, c in enumerate((TILE, GLOW, CREAM, INK, BRASS, TEAL, TILE, CREAM, BRASS)):
                art.box(
                    at(x - 0.32 + i * 0.08, y - 0.221, level + 0.04), (0.063, 0.026, 0.24 - 0.04 * (i % 3)), h, c
                )
        for offset in (-0.38, 0, 0.38):
            art.box(at(x + offset, y - 0.223, 1.0), (0.035, 0.043, 0.65), h, CREAM)

    def hoop(self, at, h, x, y, side):
        art = self.art
        art.box(at(x, y, 0.1), (0.102, 0.104, 3.45), h, INK)
        art.box(at(x, y - side * 0.224, 3.02), (0.113, 0.483, 0.13), h, INK)
        for offset, w, b, z, col in (
            (0, 1.35, 0.84, 2.92, CREAM),
            (0.043, 0.685, 0.49, 2.99, TILE),
            (0.074, 0.58, 0.4, 3.033, CREAM),
        ):
            art.box(at(x, y - side * (0.456 + offset), z), (w, 0.063, b), h, col)

        def net(i, scale, z):
            a = math.tau * i / 12
            return at(x + 0.236 * scale * math.cos(a), y - side * 0.81 + 0.236 * scale * math.sin(a), z)

        for i in range(12):
            beam(art, net(i, 1, 3.05), net(i + 1, 1, 3.05), 0.039, lin(0xDE3C18))
            for step in (2, -2):
                beam(art, net(i, 1, 3.05), net(i + step, 0.62, 2.69), 0.012, CREAM)

    def path(self, d, side, length, street):
        # Use the same control points as the tarmac at the curb. A wide
        # opening at the end of a block connects to a shaded side street.
        art, r = self.art, self.k.road

        def pave(a, b, near, far, z, colour):
            corners = [(a, near), (b, near), (b, far), (a, far)]
            plate(art, [r.pos(t, side * v, z) for t, v in corners[::side]], colour)

        start, end = d - length / 2, d + length / 2
        if street:
            pave(start + 6.4, end - 6.4, 4.11, 65, 0.112, ASPHALT)
            for edge in (start + 6.4, end - 6.4):
                pave(edge - 0.16, edge + 0.16, 4.46, 21, 0.132, STONE)
            return
        # A dark narrow gutter, upright kerb face, planting strip, segmented concrete.
        for i in range(4):
            a = start + length * i / 4
            b = a + length / 4
            pave(a, b, 4.03, 4.26, 0.047, KERB)
            pave(a, b, 4.24, 4.48, 0.146, WALK)
            plate(
                art, [r.pos(t, side * 4.24, z) for t, z in ((a, 0.011), (b, 0.011), (b, 0.146), (a, 0.146))], KERB
            )
        for i in range(12):
            a, b = start + length * i / 12, start + length * (i + 1) / 12
            pave(a, b - 0.026, 6.08, 7.78, 0.135, tint(WALK, 0.93 + 0.035 * (i % 3)))
        rng = self.rng
        for _ in range(2):
            centre = rng.uniform(start + 1, end - 1)
            for j in range(8):
                m = centre + rng.uniform(-1, 1)
                lane = side * (4.18 - rng.random() ** 3 * 0.66)
                radius = 0.064 + rng.random() * 0.105
                col = rng.choice((TILE, BRASS, lin(0xBC6025), lin(0xE99A25)))
                pts = [
                    r.pos(m + math.cos(a) * radius, lane + math.sin(a) * radius * 0.55, 0.05 + 0.037 * (i % 2))
                    for i, a in enumerate((0, 1.15, 2.52, 4.7))
                ]
                plate(art, pts, col)

    def gable(self, at, x, y, z, w, d, rise, col):
        art = self.art
        for side in (-1, 1):
            a, b = at(x + side * w, y - d, z), at(x + side * w, y + d, z)
            c, e = at(x, y + d, z + rise), at(x, y - d, z + rise)
            plate(art, (a, b, c, e)[::side], col)
            plate(
                art,
                (at(x - w, y + side * d, z), at(x + w, y + side * d, z), at(x, y + side * d, z + rise))[::-side],
                tint(col, 0.72),
            )

    def window(self, at, h, x, y, z, wide, tall, lit=True):
        art = self.art

        def panel(dx, depth, dz, w, t, colour):
            art.box(at(x + dx, y - depth, z + dz), (w, 0.052, t), h, colour)

        panel(0, 0.035, -0.098, wide + 0.185, tall + 0.2, CREAM)
        panel(0, 0.081, 0, wide, tall, GLOW if lit else lin(0x617384))
        panel(0, 0.116, tall * 0.6, wide + 0.022, 0.046, TRIM)
        panel(0, 0.118, 0, 0.052, tall, TRIM)
        panel(0, 0.103, -0.105, wide + 0.235, 0.085, TRIM)

    def flowers(self, at, x, y, z, colour):
        art = self.art
        art.tube(at(x, y, z), 0.15, 0.232, 0.34, TILE, lin(0xC9684D), 7)
        crown(art, at, x, y, z + 0.32, 0.345, 0.34, lin(0x517035))
        for i in range(6):
            a = math.tau * i / 6
            crown(
                art,
                at,
                x + 0.194 * math.cos(a),
                y + 0.195 * math.sin(a),
                z + 0.438 + 0.057 * (i % 2),
                0.134,
                0.173,
                colour,
                5,
            )

    def house(self, origin, h, side, x, front, tile, tall, detailed=False):
        art = self.art

        def at(u, v, z):
            return origin(x + u, side * (front + v), z)

        def box(u, v, z, w, d, b, c):
            art.box(at(u, v, z), (w, d, b), h, c)

        wall = lin((0x738A94, 0x97A085, 0xDCC8A2, 0x9C4C42)[tile])
        slate = lin((0x4B4B50, 0x544443, 0x444B54, 0x544843)[tile])
        upper = 5.97 if tall else 3.57
        # The panels have a door on the front only. Reuse one column of
        # windows on the sides, leaving the narrow corner boards visible.
        box(0, 3.35, -0.36, 9.5, 6.7, upper + 0.34, wall)
        quad(
            self.facades,
            [
                at(u, -0.029, z)
                for u, z in ((-4.7 * side, 0.41), (4.7 * side, 0.41), (4.7 * side, upper), (-4.7 * side, upper))
            ],
            tile / 4 + 0.001,
            0,
            (tile + 1) / 4 - 0.001,
            1 if tall else 0.51,
        )
        for sign in (-1, 1):
            for v in (1.45, 4.72):
                quad(
                    self.facades,
                    [
                        at(sign * 4.775, v + dy, z)
                        for dy, z in ((-1.45, 0.4), (1.45, 0.4), (1.45, upper), (-1.45, upper))
                    ],
                    tile / 4 + 0.006,
                    0,
                    tile / 4 + 0.082,
                    1 if tall else 0.51,
                )
            box(sign * 4.76, 0.019, 0.1, 0.133, 0.145, upper - 0.09, CREAM)
        box(0, 3.35, upper, 10.29, 7.39, 0.163, TRIM)
        art.roof(at(0, 3.35, upper + 0.16), 9.74, 6.81, 2.09 if tall else 1.47, h, slate)
        if tile % 2 or detailed:
            box(3.17, 4.4, upper + 0.52, 0.71, 0.86, 1.94, TILE)
            box(3.17, 4.4, upper + 2.46, 0.87, 1.02, 0.16, STONE)
        if detailed or tile == 1:
            # Dormer, divided panes and projecting eaves above the stoop.
            box(0, 1.22, upper + 0.16, 3.16, 2.44, 1.23, wall)
            self.gable(at, 0, 1.24, upper + 1.34, 1.85, 1.58, 0.78, slate)
            for sign in (-1, 1):
                beam(art, at(sign * 1.86, -0.36, upper + 1.34), at(0, -0.36, upper + 2.13), 0.138, CREAM)
            self.window(at, h, 0, 0, upper + 0.409, 2.06, 0.776, detailed)
        if detailed:
            for u in (-3.08, 0, 3.08):
                self.window(at, h, u, -0.029, 4, 1.527, 1.43, u != 0 or tile == 3)
                for sign in (-1, 1):
                    box(u + 0.96 * sign, -0.104, 3.89, 0.276, 0.126, 1.637, INK)
            for u in (-3.08, 3.08):
                self.window(at, h, u, -0.038, 1.18, 1.48, 1.49)
        elif tall and tile in (2, 3):
            self.window(at, h, -3.11, -0.031, 4, 1.566, 1.419)
        # Wrap the porch floor and rail around the corner. Keep the central
        # opening clear for the resident and a direct path to the steps.
        box(0, -1.022, -0.112, 8.77, 2.09, 0.691, WOOD)
        box(0, -1.044, 0.576, 8.94, 2.158, 0.078, CREAM)
        box(0, -1.132, 3.145, 9.45, 2.54, 0.178, CREAM)
        art.roof(at(0, -1.068, 3.315), 8.84, 1.98, 0.406, h, slate)
        for u in (-4.18, -1.31, 1.31, 4.18):
            box(u, -1.92, 0.652, 0.237, 0.236, 2.526, CREAM)
            box(u, -1.92, 0.65, 0.421, 0.411, 0.719, STONE)
            if detailed:
                box(u, -1.92, 1.365, 0.5, 0.494, 0.086, CREAM)
                box(u, -1.92, 2.933, 0.454, 0.461, 0.16, CREAM)
                for step in (-0.28, 0.28):
                    box(u + step, -2.253, 3.058, 0.139, 0.419, 0.125, TRIM)
        for sign in (-1, 1):
            for z in (0.762, 1.453):
                box(2.72 * sign, -1.95, z, 2.821, 0.129, 0.086, CREAM)
            for i in range(1, 11 if detailed else 7):
                u = (1.38 + (2.68 * i) / (11 if detailed else 7)) * sign
                # Two-sided flat rail spindles use only two triangles each.
                plate(
                    art,
                    [
                        at(u + du, -1.953, z)
                        for du, z in ((-0.037, 0.81), (0.037, 0.81), (0.037, 1.48), (-0.037, 1.48))
                    ][::side],
                    CREAM,
                )
            if detailed:
                self.flowers(at, sign * 1.55, -2.625, 0.139, lin(0xFFB420 if sign > 0 else 0xD7435F))
                self.flowers(at, sign * 1.94, -1.857, 1.954, lin(0xE8658E))
                for v in (-0.179, 0.179):
                    beam(art, at(sign * 1.94 + v, -1.857, 2.214), at(sign * 1.94, -1.857, 3.17), 0.017, INK)
                # Paired amber carriage lanterns.
                box(sign * 1.12, -0.26, 1.987, 0.19, 0.205, 0.459, INK)
                box(sign * 1.12, -0.28, 2.042, 0.225, 0.235, 0.326, GLOW)
                crown(art, at, sign * 1.133, -2.897, 0.13, 0.204, 0.312, lin(0xD9601C))
                box(sign * 1.133, -2.897, 0.414, 0.044, 0.047, 0.078, WOOD)
                for n in range(6):
                    crown(
                        art,
                        at,
                        sign * (2.21 + n * 0.523),
                        -2.46,
                        0.06,
                        0.538,
                        0.944,
                        lin((0x3B603F, 0x609144, 0x897C26)[n % 3]),
                    )
                    for j in range(3):
                        crown(
                            art,
                            at,
                            sign * (2.1 + n * 0.523 + 0.16 * j),
                            -2.48 + 0.14 * (j % 2),
                            0.707,
                            0.198,
                            0.283,
                            lin(0xFCE2BD),
                            5,
                        )
                box(sign * 1.165, -2.883, 0.131, 0.134, 0.13, 0.858, TRIM)
                beam(art, at(sign * 1.165, -2.883, 0.972), at(sign * 1.165, -1.917, 1.472), 0.101, TRIM)
        for i in range(3):
            box(0, -2.241 - i * 0.305, 0.095, 2.341, 0.328, 0.438 - 0.135 * i, WALK)
        box(0, -(front - 7.75 + 3.04) / 2, 0.118, 1.735, front - 7.75 - 3.04, 0.047, WALK)

    def wagon(self, origin, yaw, tile):
        art = self.art
        cs, sn = math.cos(yaw), math.sin(yaw)

        def at(x, y, z):
            return (origin[0] + x * cs - y * sn, origin[1] + x * sn + y * cs, origin[2] + z)

        def box(x, y, z, w, d, height, c):
            art.box(at(x, y, z), (w, d, height), yaw, c)

        paint = lin((0x577E95, 0xA6382C, 0xB5ADA3, 0x335D50)[tile])
        glass = lin(0x435261)
        # Low rocker, roof rack, sloped rear glass and separate boot.
        box(0, 0, 0.25, 4.349, 1.76, 0.65, paint)
        box(0, 0, 0.17, 3.893, 1.683, 0.153, INK)
        box(0, 0, 1.475, 2.183, 1.438, 0.092, paint)
        for e in (-1, 1):
            index = (tile // 2 * 2 + int(e < 0)) * 0.25
            quad(
                self.cars,
                [
                    at(e * x, y, z)
                    for x, y, z in (
                        (2.19, -0.882, 0.225),
                        (2.19, 0.882, 0.225),
                        (2.19, 0.882, 0.918),
                        (2.19, -0.882, 0.918),
                    )
                ],
                index,
                0,
                index + 0.249,
                0.54,
            )
            quad(
                self.cars,
                [
                    at(e * x, y, z)
                    for x, y, z in (
                        (1.692, -0.878, 0.912),
                        (1.692, 0.878, 0.912),
                        (1.081, 0.709, 1.484),
                        (1.081, -0.709, 1.484),
                    )
                ],
                index,
                0.542,
                index + 0.249,
                1,
            )
            box(e * 1.929, 0, 0.898, 0.524, 1.752, 0.056, paint)
            box(e * 2.09, 0, 0.214, 0.267, 1.764, 0.115, METAL)
            side = [
                at(x, e * y, z)
                for x, y, z in (
                    (-1.699, 0.88, 0.905),
                    (1.699, 0.88, 0.905),
                    (1.09, 0.711, 1.494),
                    (-1.09, 0.711, 1.494),
                )
            ]
            art.face(side, (glass, glass, lin(0x94A5AD), lin(0x94A5AD)))
            for x in (-1.687, 0, 1.687):
                beam(art, at(x, e * 0.886, 0.881), at(x * 0.638, e * 0.714, 1.495), 0.072, paint)
            box(0, e * 0.623, 1.563, 1.96, 0.049, 0.048, METAL)
            box(1.262, e * 0.923, 0.989, 0.164, 0.232, 0.121, paint)
            for x in (-1.37, 1.37):
                for r, y, c, n in ((0.332, 0.911, INK, 12), (0.183, 0.924, METAL, 9), (0.069, 0.936, INK, 7)):
                    plate(
                        art,
                        [
                            at(x + r * math.cos(a * math.tau / n), e * y, 0.333 + r * math.sin(a * math.tau / n))
                            for a in range(n)
                        ][::-e],
                        c,
                    )
        plate(
            art,
            [at(x, y, 0.018) for x, y in ((-2.23, -0.922), (2.23, -0.922), (2.23, 0.922), (-2.23, 0.922))],
            lin(0x302B30),
        )

    def street(self):
        side_roads = {178, 530, 904, 1750, 2202, 2752, 3236, 4116, 4622, 5282, 5810}
        art, k = self.art, self.k
        next_pole = None
        for j, d in enumerate(range(-64, 6774, 22)):
            # Leave both approaches of the returning bend open. The straight
            # runs through the return, so no trees, kerbs or furniture here.
            if 6210 <= d <= 6440:
                next_pole = None
                continue
            local, h = site(k, d)

            def ground(a, v, z, local=local, d=d):
                x, y, _ = local(a, v)
                return x, y, elevation(d + a) + z

            street = any(abs(d - a) < 10 for a in side_roads)
            if street:
                self.sign(ground, 5.04, -5.31, 2 + j % 2)
                for side in (-1, 1):
                    self.path(d, side, 22, True)
                    self.globe(ground, 5.24, side * 8.4)
                    self.globe(ground, -5.24, side * 8.4)
                    for step in (-1, 1):
                        self.maple(ground, step * 8, side * 21, 14, j % 4)
                        self.maple(ground, step * 7.7, side * 5.31, 14, j % 4, True)
                    self.maple(ground, 0, side * 54, 18, (j + 1) % 4)
                    self.grove(ground, 0, side * 51, 43)
                continue
            if j % 3 == 1:
                # Connect actual poles on the curve. Each wire sags towards
                # its midpoint and stops at the last pole before the green.
                pole_x = 9.72 if d == 1212 else -8.933
                pole = ground(pole_x, 8.4, 0.054)
                art.tube(pole, 0.144, 0.087, 8.57, WOOD, WOOD, 7)
                art.box(ground(pole_x, 8.4, 8.19), (0.186, 2.235, 0.178), h, WOOD)
                contacts = []
                for lateral in (7.48, 9.32):
                    art.tube(ground(pole_x, lateral, 8.36), 0.068, 0.068, 0.17, INK, INK, 5)
                    contacts.append(Vector(ground(pole_x, lateral, 8.51)))
                if next_pole:
                    for a, b in zip(next_pole, contacts):
                        previous = a
                        for t in (0.25, 0.5, 0.75, 1):
                            q = a.lerp(b, t) - Vector((0, 0, 2.52 * t * (1 - t)))
                            beam(art, previous, q, 0.031, INK)
                            previous = q
                next_pole = contacts
            for side in (-1, 1):
                self.path(d, side, 22, False)
                n = j + int(side > 0) * 7
                tile = (n + j // 3) % 4
                feature = (side == 1 and d in (1190, 1212, 4930)) or (side == -1 and d in (2488, 3742))
                # Align stoops with the newspaper toss and waving resident.
                centre = (-4.1 if d == 4930 and side > 0 else -1.6) if feature else -1.65
                if d == 1212 and side == 1:
                    centre = -4.53
                front = 13.26 if feature else 13.32 + (n % 4) * 0.767
                self.house(local, h, side, centre, front, tile, feature or n % 5 != 0, feature)
                drive = 6.93
                if side < 0 and d == 2466:
                    drive = -8.53
                if side < 0 and d == 2488:
                    drive = 7.46
                # Narrow curb flare, concrete crossing and asphalt to the garage.
                for low, high, r0, r1, c in (
                    (4.14, 4.83, 2.34, 1.836, WALK),
                    (4.83, 7.78, 1.836, 1.82, STONE),
                    (7.78, 18.46, 1.82, 1.865, ASPHALT),
                ):
                    pts = [
                        ground(drive + du, side * v, 0.155 if v != 4.14 else 0.053)
                        for du, v in ((-r0, low), (r0, low), (r1, high), (-r1, high))
                    ]
                    plate(art, pts[::side], c)
                if (n % 3 == 0 or feature) and d != 156:
                    art.box(local(drive, side * 21.42, -0.37), (4.73, 6.44, 3.34), h, STONE)
                    self.gable(local, drive, side * 21.42, 2.96, 2.64, 3.53, 1.155, INK)
                    for z in range(5):
                        art.box(local(drive, side * 18.145, 0.13 + z * 0.484), (3.64, 0.111, 0.465), h, CREAM)
                    self.wagon(ground(drive, side * 12.48, 0.155), h - side * 1.571, (n + 2) % 4)
                elif (n % 7 == 0 or (side < 0 and d == 156)) and not 3560 < d < 3900:
                    # Recess a parallel parking bay into the verge.
                    plate(
                        art,
                        [
                            ground(u, side * v, 0.151)
                            for u, v in ((-9.65, 4.156), (-3.24, 4.156), (-3.24, 6), (-9.65, 6))
                        ][::side],
                        ASPHALT,
                    )
                    self.wagon(ground(-6.45, side * 4.989, 0.15), h, tile)
                if feature or n % 12 == 0:
                    self.hoop(local, h, drive + 2.03, side * 10.664, side)
                if n % 8 == 0 or (side < 0 and d == 4930):
                    self.hydrant(ground, h, -3.17, side * 5.29)
                if n % 2 == 0 or feature:
                    self.mailbox(ground, h, 3.91, side * 5.191, side, TEAL if n % 4 else CREAM)
                if side > 0 and d in (1212, 3742, 4930, 5918):
                    self.bookcase(ground, h, 2.199, 8.473)
                if n % 3 == 0 or feature:
                    self.globe(ground, 3.08, side * 8.042)
                exclude = (
                    (side > 0 and 1190 <= d <= 1212)
                    or (side < 0 and 2466 <= d <= 2488)
                    or (side > 0 and 4908 <= d <= 4930)
                    or (side < 0 and d == 3742)
                )
                x = 2.942 if n % 7 == 0 or d == 156 else -7.376
                if not exclude:
                    self.maple(ground, x, side * 5.257, self.rng.uniform(12, 16.7), n % 4, True)
                if (n % 3 == 1 or d in (112, 134, 156)) and not (feature or exclude):
                    self.maple(ground, 1.743, side * 9.251, 10.94, n % 4, True)
                # A thick tree line closes the gaps between distant houses.
                if not 6155 < d < 6475:
                    self.maple(ground, 4.26, side * (26 + 2 * (n % 4)), self.rng.uniform(15, 21), tile)
                    self.maple(ground, -9, side * 23.3, self.rng.uniform(10, 14), (tile + 2) % 4)
                    self.grove(ground, 0, side * 29.1, 22)
                    art.box(local(1.16, side * 24.02, -0.64), (22.67, 0.157, 2.469), h, lin(0x906A54))
                if not feature and n % 2:
                    art.box(local(-3.64, side * 9.56, 0.01), (4.275, 0.852, 0.745), h, lin(0x496442))
                    for i in range(5):
                        crown(art, local, -5.23 + i * 0.781, side * 9.56, 0.45, 0.563, 0.697, lin(0x61763E), 5)

    def bandstand(self, at, yaw):
        # Gore Park proportions. Six small crosses in the frieze per bay,
        # four in the rail, and one unobstructed bay at the steps.
        art = self.art
        sector = math.pi / 4
        roof = lin(0x924035)
        centre = at(0, 0, 5.991)
        for i in range(8):
            a = i * sector
            cs, sn = math.cos(a), math.sin(a)

            def bay(u, v, z, cs=cs, sn=sn):
                return at(u * cs - v * sn, u * sn + v * cs, z)

            def board(x, y, z, w, d, b, c, bay=bay, a=a):
                art.box(bay(x, y, z), (w, d, b), yaw + a, c)

            def span(radius):
                return math.tan(sector / 2) * radius

            dx = span(4.26)
            board(0, 4.26, -0.369, 2 * dx, 0.129, 1.487, TEAL)
            for j in range(-10, 11):
                board(j * dx / 10.5, 4.324, 0.12, 0.022, 0.039, 0.962, lin(0x1E474C))
            board(0, 4.26, 1.09, 2 * dx + 0.08, 0.235, 0.149, TEAL)
            board(-dx, 4.26, 1.21, 0.153, 0.152, 3.331, TEAL)
            board(-dx, 4.26, 1.206, 0.237, 0.237, 0.233, CREAM)
            board(-dx, 4.26, 4.286, 0.25, 0.247, 0.26, TEAL)
            board(0, 4.258, 4.491, dx * 2, 0.188, 0.107, TEAL)
            board(0, 4.132, 3.691, 0.066, 0.069, 0.325, BRASS)
            crown(art, bay, 0, 4.132, 3.364, 0.2, 0.362, GLOW)
            for z, height, count in ((1.319, 0.825, 4), (3.966, 0.538, 6)):
                if i == 0 and count == 4:
                    continue
                for j in (z, z + height):
                    board(0, 4.26, j, 2 * dx, 0.121, 0.083, TEAL)
                for m in range(count):
                    u0, u1 = dx * (2 * m / count - 1), dx * (2 * (m + 1) / count - 1)
                    beam(art, bay(u0, 4.26, z), bay(u1, 4.26, z + height), 0.085, CREAM)
                    beam(art, bay(u1, 4.26, z), bay(u0, 4.26, z + height), 0.085, CREAM)
            edge = span(4.957)
            board(0, 4.957, 4.511, edge * 2, 0.129, 0.208, TEAL)
            board(0, 4.975, 4.477, edge * 2, 0.155, 0.066, CREAM)
            left, right = bay(-edge, 4.957, 4.714), bay(edge, 4.957, 4.714)
            plate(art, (right, left, centre), tint(roof, 0.84 + 0.093 * (i % 4)))
            beam(art, left, centre, 0.107, lin(0xCA6942))
            plate(art, (bay(dx, 4.26, 1.228), bay(-dx, 4.26, 1.228), at(0, 0, 1.228)), WOOD)
            plate(art, (bay(-edge, 4.957, 4.51), bay(edge, 4.957, 4.51), at(0, 0, 4.51)), WOOD)
        for i in range(6):
            art.box(at(0, 4.536 + i * 0.319, 0.053), (3.44, 0.345, 1.145 - 0.179 * i), yaw, STONE)
            art.box(at(0, 4.55 + i * 0.319, 1.182 - 0.179 * i), (3.46, 0.377, 0.051), yaw, CREAM)
        for side in (-1, 1):
            art.box(at(side * 1.648, 6.141, 0.148), (0.12, 0.12, 0.986), yaw, TEAL)
            beam(art, at(side * 1.648, 6.141, 1.142), at(side * 1.648, 4.254, 2.155), 0.105, CREAM)
        art.tube(at(0, 0, 5.97), 0.132, 0.017, 0.756, BRASS, BRASS, 8)

    def green(self):
        art, k = self.art, self.k
        origin, h = site(k, 6268)

        def at(u, v, z):
            return origin(-3.4 + u, 20.3 + v, z - 0.546)

        self.bandstand(at, h)
        # Access path and bench pads finish inside the bend.
        art.box(at(0, 8.783, -0.69), (3.591, 5.319, 0.835), h, WALK)
        for i in range(24):
            a, b = math.tau * i / 24, math.tau * (i + 1) / 24
            pts = [
                at(r * math.cos(t), r * math.sin(t), 0.139)
                for r, t in ((5.456, a), (7.2, a), (7.2, b), (5.456, b))
            ]
            plate(art, pts, WALK)
        for side in (-1, 1):
            x = 4.825 * side
            art.box(at(x, 5.374, -0.62), (2.368, 1.179, 0.787), h, WALK)
            for sign in (-1, 1):
                for y in (5.24, 5.694):
                    art.box(at(x + 0.788 * sign, y, 0.151), (0.086, 0.083, 0.469), h, INK)
                art.box(at(x + 0.788 * sign, 5.677, 0.624), (0.09, 0.08, 0.523), h, INK)
            for n in range(5):
                art.box(at(x, 5.234 + 0.109 * n, 0.616), (1.864, 0.09, 0.057), h, WOOD)
                art.box(at(x, 5.666, 0.698 + 0.109 * n), (1.864, 0.064, 0.091), h, WOOD)
            self.globe(at, side * 2.8, 8.12)
            for j in range(8):
                crown(
                    art, at, side * (2.54 + 0.617 * j), 7.567 - 0.098 * j * j, -0.27, 0.674, 1.013, lin(0x466A35)
                )
                crown(
                    art,
                    at,
                    side * (2.54 + 0.617 * j),
                    7.59 - 0.098 * j * j,
                    0.462,
                    0.296,
                    0.334,
                    lin(0xF4BE36 if j % 2 else 0xB53240),
                )
        self.maple(at, 7.5, -6.92, 15.242, 1, True)
        self.maple(at, -6.61, -5.972, 11.77, 3, True)
        # The outer edge follows the cambered road. The two entry aprons
        # remain open where the route passes through itself.
        for d in range(6280, 6376, 4):
            for side in (-1, 1):
                pts = [
                    k.road.pos(m, side * (width(m) + v), z)
                    for m, v, z in ((d, 0.01, 0.096), (d + 4, 0.01, 0.096), (d + 4, 2.1, 0.115), (d, 2.1, 0.115))
                ]
                plate(art, pts[::side], WALK)
        for i, d in enumerate((6289, 6304, 6319, 6334, 6349, 6364)):
            pos, angle = site(k, d)
            self.house(pos, angle, -1, 0, 15.62, i % 4, i % 3 != 0)
            self.maple(pos, -5.384, -10.05, 15 + (i % 3), i % 4, True)
            self.maple(pos, 9.462, -24, 21, 2)
            if i % 2:
                self.globe(pos, 4.3, -8.632)
        for i in range(12):
            a = i * math.tau / 12

            def row(u, v, z, a=a):
                return at(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), z)

            self.grove(row, 0, 51.3, 29.57)
        for x in range(-46, 55, 18):
            self.grove(origin, x, -48 if x < -19 else -79, 28)
        a, _ = site(k, 6291)
        self.sign(a, 0, -7.39, 3)


def scenery(k):
    avenue = Avenue(k)
    avenue.street()
    avenue.green()
    dawn = pictured(k, "MapleDawn")
    for j in range(64):
        a = math.tau * j / 64
        b = math.tau * (j + 1) / 64
        u = j % 16 / 16
        v = u + 1 / 16
        if j // 16 % 2:
            u, v = 1 - u, 1 - v

        def rim(t, z):
            return 3120 + 5900 * math.cos(t), 6100 * math.sin(t), z

        for base, top, t0, t1 in ((-930, 2150, 0, 1), (2150, 13500, 0.999, 1)):
            picture(
                dawn, (rim(a, base), rim(b, base), rim(b, top), rim(a, top)), ((u, t0), (v, t0), (v, t1), (u, t1))
            )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 4.3,
    "terrain": {"sea": False},
    "land": {"mid": 0x7A8852},
    "sky": [0xEFC6AE, 0xEBBCA9, 0xD6BEC3, 0xC0C6D4, 0xA8BDCE],
    "haze": 0xD8C0AE,
    "light": [0xFFD2A1, 1.46],
    "fill": [0xD0D7DF, 0xA39975],
    "sun_altitude": 0.26,
    "sun_azimuth": -1.28,
}
