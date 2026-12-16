"""White gravel sectors, the Crete Senesi and Siena’s two separate towers."""

import math
import random
from itertools import pairwise

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = [
    [0, 164],
    [400.0, 155.2776],
    [800.0, 156.1552],
    [1225.0, 170.6876],
    [1450.0, 183.7812],
    [1700.0, 200.3297],
    [2500.0, 182.8848],
    [2925.0, 197.4173],
    [3325.0, 188.6948],
    [3750.0, 203.2273],
    [4150.0, 194.5048],
    [4575.0, 209.0373],
    [4975.0, 200.3148],
    [5400.0, 214.8473],
    [5800.0, 206.1248],
    [6225.0, 220.6573],
    [6625.0, 211.9348],
    [7050.0, 226.4673],
    [8250.0, 200.3],
]


def heading(d):
    # Turn out of Via Rinaldini and follow the face of the Palazzo Pubblico.
    approach = 0.47 * math.sin(d / 420) + 0.29 * math.sin(d / 161) + 0.13 * math.cos(d / 72)
    city = 0.27 - 0.34 * smooth(8052, 8148, d)
    return approach + (city - approach) * smooth(7860, 8010, d)


def height(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return PROFILE[-1][1]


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
                "z": height(d),
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
        x += bc.STEP * math.cos(heading(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(heading(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def edge(d):
    return 2.72 + 0.19 * math.sin(d / 27) + 0.48 * smooth(7140, 7350, d)


def road(r, st, length, col, bc):
    gravel = bc.Builder("WhiteGravel", "terrain")
    stone = bc.Builder("CampoBrick", "terrain")
    for m in (gravel, stone):
        m.colours, m.uvs = [], []
    for i, p in enumerate(r.s[:-1]):
        d, end = p["d"], r.s[i + 1]["d"]
        w, w1 = edge(d), edge(end)
        m = gravel if d < 7352 else stone
        picture(
            m,
            (r.at(i, -w, 0.042), r.at(i + 1, -w1, 0.042), r.at(i + 1, w1, 0.042), r.at(i, w, 0.042)),
            ((0, d / 6.2), (0, end / 6.2), (1, end / 6.2), (1, d / 6.2)),
        )
    # On the Campo the race runs on the grey perimeter, alongside the brick fan.
    for i, p in enumerate(r.s[:-1]):
        d, end = p["d"], r.s[i + 1]["d"]
        if d < 7352:
            continue
        for side in (-1, 1):
            w = 11 + smooth(8000, 8124, d) * 112
            w1 = 11 + smooth(8000, 8124, end) * 112
            picture(
                stone,
                (
                    r.at(i, side * edge(d), 0.042),
                    r.at(i + 1, side * edge(end), 0.042),
                    r.at(i + 1, side * w1, 0.013),
                    r.at(i, side * w, 0.013),
                ),
                ((0, 0), (0, 1), (1, 1), (1, 0)),
            )

    def pt(t, radius):
        return r.pos(8246 + 68 * math.cos(t) * radius, -5.91 - 62 * math.sin(t) * radius, 0.094)

    for i in range(72):
        a, b = i * math.pi / 72, (i + 1) * math.pi / 72
        picture(stone, (pt(a, 0.013), pt(a, 1), pt(b, 1), pt(b, 0.013)), ((2, 0), (3, 0), (3, 1), (2, 1)))
    gravel.build(col)
    stone.build(col)


def bank(d, v):
    """Height above the class profile. Level shoulders carry the race furniture."""
    a = abs(v)
    slope = smooth(4, 32, a)
    valley = smooth(21, 205, a)
    relief = 3.7 * math.sin(v / 24 + d / 92) + 2.4 * math.cos(v / 39 - d / 43)
    far = 31 * math.sin(v / 84 + d / 238) + 18 * math.cos(v / 155 - d / 181)
    base = slope * relief + valley * far
    # The farm sits above the drive. Don't bury the steps behind a second rise.
    if v > 0:
        yard = smooth(1450, 1530, d) * (1 - smooth(1640, 1690, d)) * (1 - smooth(44, 82, v))
        base += (4.3 * smooth(4, 36, v) - base) * yard
    if v < 0:
        base += smooth(2900, 3070, d) * (1 - smooth(3330, 3510, d)) * slope * 5
    return -0.055 + (base + 0.24 * smooth(2.9, 4.5, a) * math.sin(d / 13)) * (1 - smooth(7060, 7310, d))


def land(r, col, theme, bc):
    m = bc.Builder("SenesiFields", "terrain")
    m.colours, m.uvs = [], []
    vs = [3.1, 4.5, 8, 15, 24, 36, 51, 77, 110, 154, 215, 310, 460, 795]
    offsets = [-a for a in reversed(vs)] + [0] + vs
    last = None
    for i in range(0, len(r.s), 2):
        d = r.s[i]["d"]
        row = [(*r.at(i, v)[:2], height(d) + bank(d, v)) for v in offsets]
        if last:
            # Store road-relative coordinates so the shoulders and tree shade
            # continue around bends in the field shader.
            prev = r.s[i - 2]["d"]
            for j, (a, b, c, e) in enumerate(zip(last, last[1:], row[1:], row)):
                u, v = offsets[j : j + 2]
                picture(
                    m,
                    (a, e, c, b),
                    [(u / 128, prev / 128), (u / 128, d / 128), (v / 128, d / 128), (v / 128, prev / 128)],
                )
        last = row
    return m.build(col), lambda x, y: height(r.s[r.tree.find((x, y, 0))[1]]["d"]) - 0.055


# Dimensions are in metres. Local x follows the road, y points to the rider's left.
charcoal, iron, silver, bone, white, tile, ochre, sienna, russet, shutter, bark, slate = map(
    lin,
    (
        0x211E20,
        0x38393F,
        0x9CA5A8,
        0xDDCBAC,
        0xFAF1DE,
        0xAD5031,
        0xD49B61,
        0xBF7353,
        0x80362C,
        0x163F35,
        0x584037,
        0x656770,
    ),
)


def panel(mesh, corners, i, rows=1):
    # Four across, row zero at the top. Border keeps adjacent cells out of the mip.
    u = i % 4 * 0.25
    v = 1 - (1 + i // 4) / rows
    picture(
        mesh,
        corners,
        [(u + a, v + b / rows) for a, b in ((0.002, 0.018), (0.248, 0.018), (0.248, 0.982), (0.002, 0.982))],
    )


def solid(art, points, paint):
    art.face(points, [paint] * len(points))


def opening(art, at, x, y, z, width, rise, colour, point=0):
    """A rounded or pointed arch, cut from the wall by a dark reveal."""

    def curve(t):
        return at(x + math.cos(t) * width / 2, y, z + rise * math.sin(t) * (1 - point * abs(math.cos(t))))

    for i in range(8):
        solid(art, [at(x, y, z), curve(i * math.pi / 8), curve((i + 1) * math.pi / 8)], colour)


def planted(k, mesh, d, v, h):
    # Intersecting cards preserve the narrow silhouette along and across a bend.
    j = int(d * 1.7 + v) % 4
    at, _ = site(k, d, v)
    base = bank(d, v) - 0.78
    for phi in (1.21, 2.78):
        dx, dy = h * 0.133 * math.cos(phi), h * 0.133 * math.sin(phi)
        panel(
            mesh,
            [at(x, y, base + z) for x, y, z in ((-dx, -dy, 0), (dx, dy, 0), (dx, dy, h), (-dx, -dy, h))],
            j,
        )


def orchard(art, p, r):
    x, y, z = p
    art.tube((x, y, z - 0.82), 0.17, 0.10, 2.72, bark, bark, 6)
    for j in range(3):
        u = x + math.cos(2.1 * j + r) * 0.9
        v = y + math.sin(2.1 * j + r) * 0.9
        beam(art, (x, y, z + 1.1), (u, v, z + 2.05), 0.14, bark)
        art.tube((u, v, z + 1.52), 0.18, 1.08, 0.64, lin(0x243C32), lin(0x516B47), 7)
        art.tube((u, v, z + 2.16), 1.08, 0.48, 0.79, lin(0x536939), lin(0x919960), 7, cap=lin(0x869263))
        for m in range(3):
            angle = 2.4 * j + m * 1.8 + r
            tx, ty = u + 0.86 * math.cos(angle), v + 0.86 * math.sin(angle)
            tz = z + 1.65 + 0.43 * math.sin(angle * 4)
            art.tube((tx, ty, tz), 0.28, 0.75, 0.71, lin(0x394B39), lin(0x647547), 6)
            art.tube((tx, ty, tz + 0.71), 0.75, 0.28, 0.59, lin(0x647547), lin(0x899253), 6, cap=lin(0x788E5E))


def podere(k, art, trees, fronts, d, v, main=False):
    loc, h = site(k, d, v)

    def at(x, y, z):
        return loc(x, y, z + bank(d, v))

    def box(x, y, z, w, t, b, c):
        art.box(at(x, y, z), (w, t, b), h, c)

    box(0, 0, -3, 15, 8, 10.5, ochre)
    for side in (-1, 1):
        panel(fronts, [at(x, side * 4.03, z) for x, z in ((-7.5, 0), (7.5, 0), (7.5, 7.5), (-7.5, 7.5))], 0)
        for y in (-2.4, 0, 2.4):
            box(7.54 * side, y, 4.2, 0.12, 1.1, 1.8, charcoal)
            box(7.62 * side, y, 4.09, 0.25, 1.32, 0.12, bone)
            box(7.54 * side, y, 0.51, 0.12, 0.73, 0.98, bark)
            for s in (-1, 1):
                box(7.63 * side, y + s * 0.81, 4.2, 0.14, 0.51, 1.83, shutter)
    for s in (-1, 1):
        for v0 in (-3.82, 3.82):
            for n in range(13):
                box(s * 7.47, v0, n * 0.548, 0.36, 0.52, 0.43, bone)
    box(0, 0, 7.3, 15.7, 8.5, 0.26, russet)
    art.roof(at(0, 0, 7.55), 15.6, 8.6, 1.93, h, tile)
    box(9.7, 0, -3, 5.1, 6.6, 7.7, sienna)
    art.roof(at(9.7, 0, 4.7), 5.2, 6.6, 1.27, h, tile)
    box(9.7, -3.33, 0, 3, 0.12, 2.45, charcoal)
    opening(art, at, 9.7, -3.42, 2.43, 3, 1.28, charcoal)
    # Brick dovecote, pierced on all four sides.
    box(3, 0, 8, 4.8, 4.8, 4.42, sienna)
    for s in (-1, 1):
        for m in (-1.05, 0, 1.05):
            box(3 + m, s * 2.42, 10.1, 0.56, 0.09, 1.44, charcoal)
            box(3 + 2.42 * s, m, 10.1, 0.09, 0.56, 1.44, charcoal)
        t = s
        solid(art, [at(3 + s * 2.82, -2.82, 12.4), at(3 + s * 2.82, 2.82, 12.4), at(3, 0, 14.1)], tile)
        solid(art, [at(0.18, t * 2.82, 12.4), at(5.82, t * 2.82, 12.4), at(3, 0, 14.1)], russet)
    box(3, 0, 12.15, 5.65, 5.65, 0.3, tile)
    for n in range(5):
        planted(k, trees, d + 11 + n * 4, v - 4, 11 + (n % 3) * 1.3)
    if main:
        for j in range(16):
            box(-5 + j * 0.33, -5, -1, 0.34, 1.72, 1.2 + j * 0.22, bone)
        beam(art, at(-5.1, -5.8, 0.91), at(0.22, -5.8, 4.5), 0.21, russet)
        box(1.3, -5, -0.8, 2.5, 1.83, 4.32, sienna)
        box(1.3, -4.17, 3.5, 1.65, 0.22, 2.12, bark)
        for m in (-1, 1):
            box(1.3 + m, -5.77, 3.5, 0.29, 0.29, 2.8, bone)
        art.roof(at(1.3, -5, 6.28), 2.5, 2.1, 0.6, h, tile)
        art.tube(at(-6, -7, -1), 1.15, 1.15, 2, sienna, sienna, 12, cap=charcoal)
        art.tube(at(-6, -7, 1), 1.26, 1.26, 0.2, bone, bone, 12, cap=bone)
        for j in range(11):
            x0, x1 = j * math.pi / 11, (j + 1) * math.pi / 11
            beam(art, *(at(-6 + math.cos(t), -7, 1.2 + math.sin(t)) for t in (x0, x1)), 0.055, iron)


def avenue(k, art, trees):
    for d in range(1332, 1712, 8):
        for s in (-1, 1):
            if s == 1 and 1540 <= d <= 1612:
                continue
            planted(k, trees, d, s * (4.91 + 0.34 * math.cos(d)), 11 + 1.84 * math.sin(d / 3.2))
    # Curving white drive and two iron gates under stone finials.
    prev = None
    for n in range(29):
        v = 2.32 + n
        d = 1558 + 0.44 * n + 2.46 * math.sin(n / 4)
        pair = [k.road.pos(d + 2 * s, v, bank(d + 2 * s, v) + 0.14) for s in (-1, 1)]
        if prev:
            solid(art, prev + pair[::-1], bone)
        prev = pair
        if n % 4 == 0 and n > 4 and n < 29:
            for side in (-1, 1):
                planted(k, trees, d + 3.12 * side, v, 9 + 0.3 * (n % 5))
    at, h = site(k, 1561, 5.4)
    for s in (-1, 1):
        c = at(2.46 * s, 0, -0.36)
        art.box(c, (0.68, 0.68, 3.61), h, ochre)
        art.box(at(2.46 * s, 0, 3.21), (0.92, 0.92, 0.19), h, bone)
        art.tube(at(2.46 * s, 0, 3.4), 0.41, 0.07, 0.47, bone, white, 4, cap=white)
        for t in (0, 0.76, 1.63):
            beam(art, at(2.25 * s, 0, 0.31 + t), at(1.33 * s, 1.89, 0.18 + t), 0.081, iron)
        for i in range(12):
            f = i / 12
            art.box(
                at(s * (2.25 - 0.92 * f), 1.89 * f, 0.11), (0.06, 0.06, 2 + 0.22 * math.cos(f * 6)), h, iron
            )


def clay(k, art, trees):
    # Calanchi are cut into the bank in long flutes. Grass catches on their rims.
    for start, s in ((2810, 1), (3086, -1), (3460, 1)):
        last = None
        for n in range(136):
            d = start + n
            rise = (12 + 2 * math.cos(n / 8) + 1.05 * math.cos(n / 3)) * math.sin(n * math.pi / 135) ** 0.58
            groove = math.cos(n * 0.83) + 0.41 * math.sin(n / 2.2)
            row = []
            for a, t in ((11, -0.11), (16, 0.21), (19, 0.51), (22, 0.94), (26, 1), (38, 0.76), (57, -0.25)):
                v = s * (a + 1.72 * groove * max(0, t))
                row.append(k.road.pos(d, v, bank(d, v) + rise * t))
            if last:
                for i, (a, b, c, e) in enumerate(zip(last, last[1:], row[1:], row)):
                    rock = (0xAE9980, 0xEBDBB6, 0xD8C4A2, 0xBAAB91)[int((groove + 2) * 2.4) % 4]
                    tint = rock if i in (1, 2) or (i == 0 and groove > 0.1) else 0x727B43
                    solid(art, (a, e, c, b) if s > 0 else (a, b, c, e), lin(tint))
            last = row
            if n % 11 == 2 or n % 17 == 7:
                v = s * (9.4 + 1.9 * math.cos(d * 0.2))
                orchard(art, k.road.pos(d, v, bank(d, v) - 0.49), d)
            if n % 9 == 1:
                # Small clumps on the eroded crest break the hard skyline.
                x, y, z = row[4]
                art.tube(
                    (x, y, z - 1.35),
                    1.41,
                    0.53,
                    2.2 + 0.72 * groove,
                    shutter,
                    lin(0x5A7131),
                    7,
                    cap=lin(0x6B8137),
                )
    for n in range(22):
        d = 3122 + n * 4
        v = 10 + 3 * math.cos(d / 22)
        if n in (3, 4, 12, 17):
            planted(k, trees, d, v, 10 + n % 3)
        elif n % 3 == 0:
            orchard(art, k.road.pos(d, v, bank(d, v) - 0.43), d)


def on_the_ridge(k, art):
    for start, count, side in ((245, 10, -1), (1980, 9, 1), (4290, 19, -1), (5830, 10, 1)):
        last = None
        for i in range(count):
            d, v = start + 37 * i, 5.2 * side
            at, h = site(k, d, v)
            art.tube(at(0, 0, -1), 0.154, 0.091, 8, bark, bark, 7, cap=iron)
            art.box(at(0, 0, 6.55), (0.12, 1.43, 0.13), h, iron)
            for y in (-0.62, 0.62):
                art.tube(at(0, y, 6.68), 0.075, 0.075, 0.22, slate, bone, 6, cap=bone)
                if last:
                    prev = last(0, y, 6.88)
                    end = at(0, y, 6.88)
                    for j in range(1, 7):
                        t = j / 6
                        b = tuple((1 - t) * x + t * z for x, z in zip(last(0, y, 6.88), end))
                        p = (*b[:2], b[2] - 3.8 * t * (1 - t))
                        beam(art, prev, p, 0.036, iron)
                        prev = p
            last = at
    # Suspend a full span from the matching cross-arms instead of ending
    # the wires above the fields. Each arm is tied to both lattice chords.
    wires = {}
    for d, v in ((4350, 61), (4640, 15), (4870, -50), (5105, -77)):
        base, h = site(k, d, v)

        surface = bank(d, v)

        def at(x, y, z, base=base, terrain=surface):
            return base(x, y, z + terrain)

        def rib(x, y, i):
            w = 2.88 - 0.156 * i
            return at(x * w, y * w, i * 2.3 - 0.5)

        for j in range(15):
            for s in (-1, 1):
                for t in (-1, 1):
                    a = rib(s, t, j)
                    for x, y, w in ((s, t, 0.155), (-s, t, 0.077), (s, -t, 0.077)):
                        beam(art, a, rib(x, y, j + 1), w, iron)
                    beam(art, a, rib(-s, t, j), 0.07, iron)
        for i, s in ((10, -1), (12, 1), (14, -1)):
            for q in (-1, 1):
                end = at(0, s * 4, 2.3 * i)
                beam(art, rib(q, s, i), end, 0.13, iron)
                beam(art, rib(q, s, i + 1), end, 0.1, iron)
            art.tube(at(0, s * 4, 2.3 * i - 1.85), 0.13, 0.14, 1.88, slate, silver, 8)
            end = at(0, s * 4, 2.3 * i - 1.85)
            start = wires.get(i)
            if start:
                prev = start
                for n in range(1, 15):
                    t = n / 14
                    x, y, z = ((1 - t) * a + t * b for a, b in zip(start, end))
                    p = (x, y, z - 18 * t * (1 - t))
                    beam(art, prev, p, 0.064, iron)
                    prev = p
            wires[i] = end

    for start, end, side in (
        (-40, 270, 1),
        (950, 1170, -1),
        (2010, 2470, -1),
        (2896, 3210, 1),
        (3790, 4040, -1),
        (4264, 4810, 1),
        (5490, 5760, -1),
        (5874, 6110, 1),
    ):
        prev = None
        for d in range(start, end, 4):
            v = side * (4.46 + 0.35 * math.cos(d / 19))
            base = bank(d, v)
            post = k.road.pos(d, v, base - 0.34)
            top = k.road.pos(d, v + 0.12 * math.sin(d), base + 1.23 + 0.16 * math.cos(d))
            beam(art, post, top, 0.115, bark)
            if prev:
                for up in (0.21, 0.71):
                    beam(art, (*prev[:2], prev[2] - up), (*top[:2], top[2] - up), 0.038, iron)
            prev = top

    # Short bridges and guardrails at the low points. White and black bends
    # give the rider a cue even when the field edge hides the road ahead.
    for start, end in ((351, 429), (2455, 2531), (3279, 3364), (4928, 5008), (5782, 5836)):
        for s in (-1, 1):
            for d in range(start, end, 4):
                at, h = site(k, d, s * 3.24)
                art.box(at(0, 0, -0.36), (0.123, 0.17, 1.21), h, silver)
                for y, z, w, c in ((0, 0.58, 0.17, slate), (-0.05 * s, 0.72, 0.12, silver)):
                    a = k.road.pos(d, s * 3.24 + y, z)
                    b = k.road.pos(d + 4, s * 3.24 + y, z)
                    beam(art, a, b, w, c)
                if (d - start) % 12 == 0:
                    art.box(at(-0.09, 0, 0.84), (0.105, 0.21, 0.14), h, white if s > 0 else lin(0xE43A21))
        sign = -1 if heading(end + 24) > heading(end) else 1
        for j in range(3):
            at, h = site(k, end + 7 * j, 4 * sign)
            art.box(at(0, 0, -0.36), (0.09, 0.1, 2.22), h, silver)
            art.box(at(0, 0, 0.92), (0.14, 1.09, 0.97), h, charcoal)
            for z in (1, -1):
                beam(art, at(-0.1, sign * 0.24, 1.405 + 0.37 * z), at(-0.1, -sign * 0.23, 1.405), 0.188, white)
    for d in range(56, 7020, 47):
        if 1260 < d < 1770 or 6220 < d < 6540:
            continue
        for s in (-1, 1):
            at, h = site(k, d, s * (edge(d) + 0.71))
            art.box(at(0, 0, -0.44), (0.12, 0.17, 1.28), h, white)
            art.box(at(0, 0, 0.84), (0.12, 0.17, 0.24), h, iron)
            art.box(at(-0.064, 0, 0.89), (0.023, 0.128, 0.112), h, white if s > 0 else lin(0xDC2C0C))


def fabric(at, signs, x, y, z, width, high, tile):
    panel(
        signs,
        [
            at(x, y + u, z + t)
            for u, t in ((width / 2, 0), (-width / 2, 0), (-width / 2, high), (width / 2, high))
        ],
        tile,
        4,
    )


def milestone(k, art, signs, d, tile):
    at, h = site(k, d, -3.57)
    art.box(at(0, 0, -0.34), (0.89, 1, 0.41), h, bone)
    art.box(at(0, 0, 0.06), (0.41, 0.66, 1.02), h, white)
    art.box(at(0, 0, 0.63), (0.43, 0.83, 0.33), h, white)
    art.roof(at(0, 0, 1.08), 0.02, 0.02, 0.16, h, white)
    fabric(at, signs, -0.225, 0, 0.13, 0.72, 0.96, tile)


def racing(k, art, signs, fans):
    # The moving cloth is attached at 3.06 m. Lane signs are reversed in Three.
    for j, d in enumerate((6385, 6400, 6424, 8216, 8232, 8246)):
        v = 3.82 if j % 2 else -3.83
        art.tube(k.road.pos(d, v, -0.25), 0.052, 0.04, 3.72, iron, silver, 8, cap=bone)
    for d, i in ((138, 0), (6393, 1)):
        at, h = site(k, d)
        for s in (-1, 1):
            art.box(at(0, 4 * s, -0.54), (0.21, 0.25, 3.45), h, iron)
            art.box(at(0, 4 * s, 1.1), (0.19, 2.19, 1.62), h, iron)
            fabric(at, signs, -0.121, 4 * s, 1.11, 2.2, 1.62, i)
        milestone(k, art, signs, d - 10 if i else d - 13, 8 + i)
    for d, i in (
        (791, 12),
        (2246, 12),
        (4065, 12),
        (6178, 13),
        (6734, 13),
        (7250, 14),
        (7750, 2),
        (8150, 7),
        (8200, 11),
    ):
        at, h = site(k, d, -3.56)
        art.tube(at(0, 0, -0.4), 0.066, 0.06, 3.37, iron, silver, 7)
        fabric(at, signs, -0.085, 0, 2.45, 1.63, 0.89, i)
    for d in (6402, 8250):
        at, h = site(k, d)
        for s in (-1, 1):
            y = 3.98 * s
            for x in (-0.48, 0.48):
                art.box(at(x, y, -0.51), (0.18, 0.89, 5.6), h, iron)
                for j in range(6):
                    beam(art, at(x, y - 0.41, j * 0.79), at(x, y + 0.41, (j + 1) * 0.79), 0.082, silver)
            art.box(at(0, y, 0), (0.92, 0.85, 4.68), h, russet)
            fabric(at, signs, -0.61, y, 0.06, 0.92, 4.49, 10)
        art.box(at(0, 0, 4.52), (1.25, 9.01, 1.42), h, iron)
        fabric(at, signs, -0.646, 0, 4.54, 8.96, 1.36, 3 if d == 8250 else 6)
        for j in range(-4, 5):
            art.box(at(0.12, j, 5.96), (0.39, 0.54, 0.15), h, iron)
            art.box(at(-0.1, j, 6), (0.1, 0.38, 0.1), h, white)
        if d == 8250:
            art.box(at(0, 0, 0.047), (0.19, 6.52, 0.011), h, white)

    for d in (6380, 6390, 6418, 6430, 8210, 8220, 8232, 8262):
        # A second rank seen over the wall rather than a ribbon of cut-outs.
        for s in (-1, 1):
            at, h = site(k, d, s * 5.76)
            z = 1.17 if s > 0 and d < 6500 else -0.15
            picture(
                fans,
                [at(x, 0, z + y) for x, y in ((-3.63, 0), (3.63, 0), (3.63, 2.21), (-3.63, 2.21))],
                ((1, 0), (0, 0), (0, 1), (1, 1)),
            )
    for start, end in ((6288, 6488), (7390, 7485), (7615, 7831), (7996, 8316)):
        for s in (-1, 1):
            v = 3.31 * s
            for j, d in enumerate(range(start, end, 4)):
                at, h = site(k, d)
                a, b = k.road.pos(d, v, 0.18), k.road.pos(d + 4, v, 0.18)
                c, e = (*b[:2], b[2] + 0.91), (*a[:2], a[2] + 0.91)
                panel(signs, [a, b, c, e] if s > 0 else [b, a, e, c], 4 + j % 2, 4)
                beam(art, c, e, 0.065, silver)
                art.box(at(0, v, -0.28), (0.085, 0.08, 1.41), h, silver)
                art.box(at(0, v, 0.047), (0.21, 0.58, 0.071), h, slate)
            for j, d in enumerate(range(start + 2, end, 6)):
                at, h = site(k, d, s * (4.3 + 0.12 * math.cos(j)))
                z = 1.28 if s == 1 and 6350 < d < 6452 else 0
                if z:
                    art.box(at(0, 0.55, -0.58), (6.12, 2.18, 1.72), h, lin(0x948578))
                    art.box(at(0, 0.55, 1.1), (6.12, 2.35, 0.19), h, bone)
                # A break for the arch supports and for the camera platform.
                if abs(d - 6402) < 4 or abs(d - 8250) < 4:
                    continue
                u = (0, 1) if j % 2 else (1, 0)
                ht = 1.89 + 0.08 * math.sin(j)

                def fan(x, y, at=at, s=s, z=z, d=d):
                    return at(x, -s * 0.11 * x, z + y + height(d + x) - height(d))

                picture(
                    fans,
                    [fan(x, y) for x, y in ((-3.3, -0.19), (3.3, -0.19), (3.3, ht), (-3.3, ht))],
                    ((u[0], 0), (u[1], 0), (u[1], 1), (u[0], 1)),
                )
    for d, v in ((6378, 8.43), (6386, 8.43), (6418, 8.43), (8238, -10), (8247, -10), (8256, -10)):
        at, h = site(k, d, v)
        for s in (-1, 1):
            x, y = 3.28 * s, 2.39 * s
            for t in (-1, 1):
                art.box(at(x, y * t, -0.68), (0.12, 0.12, 4.05), h, silver)
            solid(art, [at(x, y, 3.25), at(-x, y, 3.25), at(0, 0, 5.12)], white)
            solid(art, [at(x, y, 3.25), at(x, -y, 3.25), at(0, 0, 5.12)], bone)
        art.box(at(0, 0, 2.99), (6.78, 5, 0.32), h, russet)


def inner_gate(k, art):
    at, h = site(k, 7352)
    for s in (-1, 1):
        for m in range(7):
            y = s * (19 + m * 10)
            art.box(at(0, y, -3), (3, 10.3, 12.16), h, sienna)
            art.box(at(0, y, 8.84), (3.55, 10.2, 0.56), h, ochre)
            art.box(at(-1.72, y, -0.67), (0.92, 1.43, 9.71), h, russet)
            for j in range(-3, 4):
                art.box(at(0, y + j * 1.43, 9.32), (2.42, 0.76, 0.86), h, sienna)
        for k0 in range(6):
            art.box(at(-3.07, s * 12.4, 2 + k0 * 2.65), (0.21, 4.7, 0.25), h, ochre)
        art.box(at(0, s * 8.31, -1), (4, 9.6, 16), h, sienna)
        art.box(at(0, s * 8.31, -1), (4.38, 9.6, 3.75), h, lin(0x997C66))
        art.box(at(0, s * 12.4, -2), (6, 4.7, 21), h, russet)
        for z in (4, 9, 14):
            art.box(at(-3.04, s * 12.4, z), (0.1, 0.42, 1.59), h, charcoal)
    # The shallow passage sits inside a much taller semicircular blind arch.
    for m, base, rise, r, x in ((0, 4, 1.85, 3.53, -2.01), (1, 8.81, 3.61, 3.53, -2.26)):
        for j in range(20):

            def arc(a, delta, x=x, r=r, base=base, rise=rise):
                t = math.pi * a / 20
                return at(x, (r + delta) * math.cos(t), base + (rise + delta) * math.sin(t))

            a, b = arc(j, 0), arc(j + 1, 0)
            solid(art, [a, b, arc(j + 1, 0.42), arc(j, 0.42)], bone if j % 2 else ochre)
            if m == 0:

                def corner(i, x, r=r, base=base, rise=rise):
                    t = math.pi * i / 20
                    return at(x, r * math.cos(t), base + rise * math.sin(t))

                for side in (-2, 2):
                    aa, bb = corner(j, side), corner(j + 1, side)
                    pts = [aa, bb, (*bb[:2], height(7352) + 6), (*aa[:2], height(7352) + 6)]
                    solid(art, pts, russet)
                    solid(art, pts[::-1], russet)
                solid(art, [corner(j, 2), corner(j + 1, 2), corner(j + 1, -2), corner(j, -2)], iron)
            if m == 1:
                solid(art, [at(x, 0, base), a, b], russet)
    art.box(at(0, 0, 6), (4, 7.31, 9), h, sienna)
    art.box(at(-2.16, 0, 5.89), (0.25, 7, 2.93), h, russet)
    art.box(at(-2.34, 0, 7.91), (0.22, 1.7, 2.2), h, bone)
    art.box(at(-2.48, 0, 7.91), (0.12, 1.43, 1.03), h, iron)
    for j in range(-8, 9):
        art.box(at(0, j * 1.41, 14.95), (4, 0.74, 1), h, sienna)
    art.box(at(0, 0, 14.52), (4.74, 25, 0.46), h, bone)


def strada(k, art, fronts):
    # Narrow shop fronts stop at the mouth of the square. Upper floors
    # alternate between photographed stone and shuttered brick or stucco.
    for j, d in enumerate(range(7372, 8041, 14)):
        for side in (-1, 1):
            idx = j + side
            v = (6.04 + (0.18 * idx % 1) + smooth(7990, 8040, d) * 3.6) * side
            at, h = site(k, d, v)

            def box(x, y, z, w, t, r, c, at=at, side=side, h=h):
                art.box(at(x, y * side, z), (w, t, r), h, c)

            floors = 3 + idx % 3
            top = 4 + 3.31 * floors
            paint = (ochre, sienna, bone, lin(0xDB9266), lin(0xBB7959))[idx % 5]
            box(0, 4, -2, 14.32, 8, top + 2, paint)
            box(0, 3.95, top - 0.31, 14.46, 8.66, 0.32, russet)
            art.roof(at(0, side * 4, top), 14.4, 8, 1.9, h, tile)
            if idx % 3 == 0:
                panel(
                    fronts,
                    [
                        at(x, -0.084 * side, z)
                        for x, z in ((-7.11, -0.57), (7.11, -0.57), (7.11, top), (-7.11, top))
                    ],
                    2 + (j % 2),
                )
            else:
                for col in range(-2, 3):
                    x = 2.77 * col
                    box(x, -0.03, -0.56, 1.77, 0.15, 3.03, bark)
                    opening(art, at, x, -0.13 * side, 2.46, 1.77, 0.89, charcoal)
                    for f in range(floors):
                        z = 4.49 + f * 3.31
                        box(x, -0.05, z, 1.11, 0.13, 1.95, charcoal)
                        box(x, -0.16, z - 0.11, 1.38, 0.32, 0.11, bone)
                        for a in (-1, 1):
                            box(x + a * 0.86, -0.136, z, 0.54, 0.14, 1.96, shutter if idx % 4 else bark)
                    if (idx + col) % 5 == 1:
                        box(x, -0.49, 4.23, 2.3, 0.97, 0.14, bone)
                        box(x, -0.91, 5.1, 2.33, 0.085, 0.079, iron)
                        for n in range(-5, 6):
                            box(x + n * 0.219, -0.91, 4.37, 0.05, 0.066, 0.74, iron)
                box(0, -0.055, 3.8, 14.26, 0.28, 0.22, bone)
            if idx % 3 == 1:
                solid(
                    art,
                    [
                        at(x, -side * y, z)
                        for x, y, z in ((-4, 0, 3.92), (4, 0, 3.92), (4, 1.38, 3.15), (-4, 1.38, 3.15))
                    ],
                    russet,
                )
                box(0, -1.38, 2.86, 8, 0.08, 0.33, russet)
            # A tapered lantern projects from a triangular iron bracket.
            box(-4, -0.7, 5.86, 0.095, 1.51, 0.09, iron)
            beam(art, at(-4, 0, 5.12), at(-4, -1.22 * side, 5.86), 0.073, iron)
            p = at(-4, -1.42 * side, 5.9)
            art.tube(p, 0.23, 0.39, 0.68, bone, white, 4, cap=bone)
            art.tube(at(-4, -1.42 * side, 6.58), 0.47, 0.078, 0.21, iron, iron, 4, cap=iron)
            for i in range(4):
                c, s = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2)
                beam(
                    art,
                    at(-4 + 0.23 * c, -1.42 * side + 0.23 * s, 5.9),
                    at(-4 + 0.39 * c, -1.42 * side + 0.39 * s, 6.58),
                    0.046,
                    iron,
                )


def loggia(art, at, h):
    # The chapel is open in both directions. Keep the white ribs distinct.
    for s in (-1, 1):
        for t in (-1, 1):
            for z, r, ht in ((-0.89, 1.9, 2.2), (1.31, 1.44, 4.98), (6.2, 1.75, 0.48), (6.65, 2.04, 0.39)):
                art.box(at(3.5 * s, 3.5 * t, z), (r, r, ht), h, white)
        for j in range(16):

            def arc(j, r, y):
                a = j * math.pi / 16
                return (r * math.cos(a), y, 7 + r * math.sin(a))

            for turn in (False, True):

                def path(i, r, v, s=s, turn=turn):
                    x, y, z = arc(i, r, s * v)
                    return at(y, x, z) if turn else at(x, y, z)

                a, b = path(j, 2.74, 4.32), path(j + 1, 2.74, 4.32)
                c, e = path(j, 3.46, 4.32), path(j + 1, 3.46, 4.32)
                solid(art, [a, b, e, c], white)
                solid(art, [a, b, path(j + 1, 2.74, 2.66), path(j, 2.74, 2.66)], bone)
                solid(art, [c, e, (*e[:2], at(0, 0, 10.5)[2]), (*c[:2], at(0, 0, 10.5)[2])], bone)
    for z, r, ht, c in ((10.35, 8.87, 0.36, white), (10.7, 8.43, 0.62, bone), (11.32, 9.15, 0.36, white)):
        art.box(at(0, 0, z), (r, r, ht), h, c)
    art.roof(at(0, 0, 11.66), 8.3, 8.3, 1.5, h, slate)


def clock(art, at, x, y, z, r, face):
    def dial(t, scale, depth):
        return at(x + math.sin(t) * r * scale, y - depth, z + math.cos(t) * r * scale)

    for j in range(32):
        t, u = j * math.pi / 16, (j + 1) * math.pi / 16
        solid(art, [dial(t, 0, 0), dial(t, 1, 0), dial(u, 1, 0)], face)
        solid(art, [dial(t, 1, 0), dial(u, 1, 0), dial(u, 1.13, 0), dial(t, 1.13, 0)], bone)
    for j in range(12):
        t = j * math.pi / 6
        beam(art, dial(t, 0.78, 0.06), dial(t, 0.96, 0.06), 0.115, iron)
    for t, s in ((1.22, 0.8), (-0.79, 0.52)):
        beam(art, dial(0, 0, 0.15), dial(t, s, 0.15), 0.17, charcoal)


def palazzo(k, art):
    at, h = site(k, 8248, 14.5)

    def box(x, y, z, w, t, b, c):
        art.box(at(x, y, z), (w, t, b), h, c)

    for x0, n, y, floors in ((-20.7, 3, 1.1, 2), (0, 4, 0, 3), (20.7, 3, 1.1, 2)):
        w, top = n * 5.92, 10 + 7 * floors
        box(x0, y + 8, -3, w, 16, 11.42, bone)
        box(x0, y + 8, 8.42, w, 16, top - 8.42, sienna)
        for z in (8.3, 15.4, top - 1.03, top):
            box(x0, y - 0.16, z, w, 0.53, 0.31, white if z < 16 else ochre)
        for j in range(n):
            x = x0 + (j - (n - 1) / 2) * 5.92
            box(x, y - 0.1, -0.8, 3.92, 0.21, 5.25, bark)
            opening(art, at, x, y - 0.23, 4.44, 3.92, 2.88, charcoal, 0.31)
            for q in range(floors):
                z = 9.23 + q * 7
                opening(art, at, x, y - 0.11, z + 2.61, 4.59, 2.96, bone, 0.28)
                for m in (-1, 0, 1):
                    u = x + m * 1.28
                    box(u, y - 0.2, z, 1.03, 0.22, 2.7, charcoal)
                    opening(art, at, u, y - 0.33, z + 2.68, 1.04, 0.82, charcoal, 0.16)
                    box(u + 0.64, y - 0.32, z, 0.19, 0.21, 2.75, white)
                solid(
                    art,
                    [
                        at(x - 0.49, y - 0.3, z + 4.56),
                        at(x + 0.49, y - 0.3, z + 4.56),
                        at(x, y - 0.3, z + 3.82),
                    ],
                    iron,
                )
        for j in range(n * 3):
            x = x0 - w / 2 + (j + 0.5) * w / (n * 3)
            box(x, y + 0.17, top, 0.98, 0.86, 1.27, sienna)
            box(x, y - 0.34, top - 1.82, 0.34, 0.58, 0.94, ochre)
    # The gilded sun on the central block sits above the trifore.
    for j in range(24):
        t = j * math.pi / 12
        beam(
            art,
            at(0, -0.66, 28.92),
            at(1.36 * math.sin(t), -0.66, 28.92 + 1.36 * math.cos(t)),
            0.19,
            lin(0xF3B63E),
        )
    x, y = -24, 2.98
    box(x, y, -2.25, 7.47, 7.47, 74.25, sienna)
    for z in range(31, 68, 8):
        box(x, y - 3.76, z, 0.51, 0.16, 1.76, iron)
        box(x - 3.76, y, z, 0.16, 0.53, 1.77, iron)
    clock(art, at, x, -0.86, 19.6, 2.13, white)
    # The flank greets the rider first, before the clock is visible.
    for i in range(5):
        xx = -29.64
        u = 4.1 + i * 3.15
        box(xx, u, 0, 0.25, 2.11, 5.91, bark)
        for j in (9.25, 16.23):
            box(xx, u, j, 0.28, 1.9, 3.61, charcoal)
            box(xx - 0.04, u, j - 0.21, 0.41, 2.32, 0.23, bone)
            box(xx - 0.16, u, j, 0.19, 0.19, 3.66, bone)
    for z in (8.3, 15.4, 22.97):
        box(-29.7, 9, z, 0.47, 15.87, 0.33, bone)
    for z in range(26, 66, 5):
        for edge in (-1, 1):
            box(x + 3.63 * edge, y - 3.76, z, 0.2, 0.11, 0.36, bone)
            box(x - 3.76, y + 3.59 * edge, z, 0.11, 0.23, 0.36, bone)
    for z, r, ht, col in (
        (69.8, 8.41, 1.28, ochre),
        (71, 9.26, 0.5, bone),
        (71.46, 10.8, 2.68, white),
        (74.14, 11.23, 0.71, bone),
        (74.82, 9.75, 0.56, white),
        (81.83, 8.66, 0.93, white),
    ):
        box(x, y, z, r, r, ht, col)
    for s in (-1, 1):
        for j in range(-3, 4):
            box(x + j * 1.42, y + 4.72 * s, 70.15, 0.71, 1.16, 2.36, bone)
            box(x + 4.72 * s, y + j * 1.42, 70.15, 1.16, 0.71, 2.36, bone)
            box(x + j * 1.42, y + 4.74 * s, 74.9, 0.78, 0.77, 1.32, white)
            box(x + 4.74 * s, y + j * 1.42, 74.9, 0.77, 0.78, 1.32, white)
        for t in (-1, 1):
            box(x + s * 2.8, y + t * 2.8, 75, 1.33, 1.33, 7.52, white)
            beam(art, at(x + s * 2.8, y + t * 2.8, 82.6), at(x, y, 88.12), 0.23, iron)
    art.tube(at(x, y, 76.57), 1.77, 0.97, 3.51, iron, bark, 12, cap=iron)
    art.tube(at(x, y, 82.67), 1.59, 0.81, 3.09, iron, bark, 10, cap=iron)
    art.tube(at(x, y, 87.65), 0.21, 0.17, 3.81, iron, iron, 8, cap=iron)
    loggia(art, lambda a, b, z: at(x + a, -5.25 + b, z), h)


def duomo(k, art):
    at, h = site(k, 8312, -65)

    def box(x, y, z, w, t, b, c):
        art.box(at(x, y, z), (w, t, b), h, c)

    box(0, 0, -4, 26, 63, 33, bone)
    for i in range(13):
        box(0, 0, 10 + i * 1.42, 26.2, 63.2, 0.28, slate)
    art.roof(at(0, 0, 29), 63, 26, 4, h + math.pi / 2, slate)
    x, y = -10, 15
    box(x, y, 7, 9, 9, 59, white)
    for i in range(26):
        box(x, y, 16 + i * 1.92, 9.14, 9.14, 0.72, iron)
    for i in range(1, 7):
        z = 18 + i * 7
        box(x, y, z - 0.3, 9.6, 9.6, 0.37, white)
        for j in range(i):
            a = (j - (i - 1) * 0.5) * 6.8 / i
            width = min(1.17, 5.44 / i)
            for s in (-1, 1):
                box(x + s * 4.61, y + a, z + 0.42, 0.24, width, 4.68, charcoal)
                box(x + a, y + s * 4.61, z + 0.42, width, 0.24, 4.68, charcoal)
                box(x + a, y + s * 4.75, z + 5.07, width * 0.66, 0.21, 0.33, charcoal)
                box(x + s * 4.75, y + a, z + 5.07, 0.21, width * 0.66, 0.33, charcoal)
    box(x, y, 65.85, 9.77, 9.77, 0.71, bone)
    art.tube(at(x, y, 66.48), 4.95, 0.12, 11, slate, bone, 8, cap=iron)
    for s in (-1, 1):
        for t in (-1, 1):
            art.tube(at(x + s * 4, y + t * 4, 66.5), 0.97, 0.09, 6.5, iron, white, 8, cap=bone)
    art.tube(at(0, -6, 29), 10.5, 10.5, 8, white, bone, 24, cap=white)
    for i in range(30):
        a = i * math.tau / 30
        art.tube(at(10.5 * math.cos(a), -6 + 10.5 * math.sin(a), 32), 0.57, 0.49, 4, iron, slate, 6)
    for j in range(8):
        r0, r1 = [11 * math.cos(t * math.pi / 17) for t in (j, j + 1)]
        base, top = [37 + 10 * math.sin(t * math.pi / 17) for t in (j, j + 1)]
        art.tube(at(0, -6, base), r0, r1, top - base, lin(0x728097), lin(0xA9B3BC), 32)
        for a in range(12):
            c, s = math.cos(a * math.pi / 6), math.sin(a * math.pi / 6)
            beam(art, at(c * r0, -6 + s * r0, base), at(c * r1, -6 + s * r1, top), 0.16, white)
    art.tube(at(0, -6, 46.87), 2.5, 2.31, 4.3, bone, white, 10, cap=bone)
    art.tube(at(0, -6, 51.17), 2.91, 0.34, 2.86, slate, bone, 10, cap=ochre)
    art.tube(at(0, -6, 54), 0.29, 0.11, 2, ochre, ochre, 7)
    # The open, unfinished nave to the left of the campanile.
    for s in (-1, 1):
        box(-16, 33 + s * 5, 1, 5, 6, 40, sienna)
    for z in (26, 39.8):
        box(-16, 33, z, 5, 6, 1.25, bone)


def campo(k, art, fronts):
    for j in range(10):
        t = j * math.pi / 9
        end = k.road.pos(8246 + 68 * math.cos(t), -5.91 - 62 * math.sin(t), 0.125)
        beam(art, k.road.pos(8246, -5.91, 0.125), end, 0.51, bone)
    for n in range(43):
        t, u = n * math.pi / 43, (n + 1) * math.pi / 43

        def rim(a):
            return k.road.pos(8246 + 68 * math.cos(a), -5.91 - 62 * math.sin(a), 0.13)

        beam(art, rim(t), rim(u), 0.46, bone)
        art.tube(rim(t), 0.22, 0.17, 0.89, bone, white, 8, cap=bone)
    # Curved ring of five-storey fronts, arcades and sun blinds.
    for j in range(15):
        t = (j + 0.5) * math.pi / 18
        at, h = site(k, 8246 + 85 * math.cos(t), -8 - 80 * math.sin(t))
        cs, sn = math.sin(t), math.cos(t)

        def block(x, y, z, at=at, cs=cs, sn=sn):
            return at(x * cs - y * sn, x * sn + y * cs, z)

        rot = h + math.pi / 2 - t
        top = 16 + (3 * j % 8)
        art.box(at(0, 0, -3), (16.8, 14, top + 3), rot, (sienna, bone, ochre)[j % 3])
        art.roof(at(0, 0, top), 17, 14, 2.1, rot, tile)
        panel(fronts, [block(x, 7.15, z) for x, z in ((-8, -0.5), (8, -0.5), (8, top), (-8, top))], 1 + j % 3)
        for s in (-1, 1):
            panel(
                fronts,
                [block(s * 8.52, y, z) for y, z in ((-7, -0.5), (7, -0.5), (7, top), (-7, top))],
                1 + j % 3,
            )
        if j % 4:
            solid(
                art,
                [block(x, y, z) for x, y, z in ((-6, 7.2, 4), (6, 7.2, 4), (6, 9.4, 3.13), (-6, 9.4, 3.13))],
                russet,
            )
            art.box(block(0, 9.4, 2.85), (12, 0.1, 0.32), rot, russet)
    # Fonte Gaia with relief screen, side wings and still green water.
    at, h = site(k, 8243, -65.7)
    art.box(at(0, 0, 0), (15, 5, 0.62), h, white)
    art.box(at(0, 0, 0.62), (14.5, 4.5, 0.09), h, lin(0x609995))
    art.box(at(0, -2, 0), (15, 0.56, 3.28), h, bone)
    for j in range(-5, 6):
        art.box(at(1.39 * j, -1.67, 0.76), (0.31, 0.62, 2.84), h, white)
    for s in (-1, 1):
        art.box(at(7.3 * s, 0, 0.59), (0.54, 4.95, 1.57), h, white)


def grasses(k, art):
    """Irregular tufts and flowering brassicas between cut fields and pale aggregate."""
    rng = random.Random(7091)
    greens = [lin(x) for x in (0x94954C, 0xA5A75C, 0x5A6C27, 0xB09F4E)]
    for start, end in (
        (0, 242),
        (733, 838),
        (1301, 1861),
        (2680, 3376),
        (3900, 4075),
        (4392, 4815),
        (5310, 5560),
        (6036, 6290),
        (6490, 6800),
        (7080, 7314),
    ):
        for i in range((end - start) * 2):
            d = rng.uniform(start, end)
            side = rng.choice((-1, 1))
            v = (edge(d) + rng.uniform(0.81, 2.55)) * side
            if 1552 < d < 1568 and v > 0:
                continue
            x, y, z = k.road.pos(d, v, bank(d, v) - 0.073)
            ht = rng.uniform(0.24, 0.61)
            tint = rng.choice(greens)
            for j in range(6):
                a = rng.uniform(0, math.tau)
                c, s = math.cos(a), math.sin(a)
                w = rng.uniform(0.032, 0.119)
                r = rng.uniform(0.02, 0.26)
                u, b = x + r * c, y + r * s
                p = [
                    (u - w * s, b + w * c, z),
                    (u + w * s, b - w * c, z),
                    (u + 0.19 * c, b + 0.19 * s, z + ht * rng.uniform(0.71, 1.31)),
                ]
                art.face(p, (shutter, shutter, tint))
                if j == 0 and i % 11 == 1:
                    u, b, z0 = p[-1]
                    art.tube(
                        (u, b, z0 - 0.025), 0.019, 0.051, 0.064, ochre, lin(0xFFE069), 5, cap=lin(0xEFCA31)
                    )


def scenery(k):
    art = Painted(k)
    sky, signs, fans, trees, fronts = [
        pictured(k, name)
        for name in ("CreteRidge", "SectorBoards", "SectorTifosi", "ValCypresses", "SienaFronts")
    ]
    grasses(k, art)
    avenue(k, art, trees)
    clay(k, art, trees)
    on_the_ridge(k, art)
    for d, v in (
        (221, -23),
        (775, 38),
        (1573, 35),
        (1946, -28),
        (2764, 32),
        (3242, 61),
        (3973, -47),
        (4735, -26),
        (5625, 41),
        (6443, 34),
        (7028, -29),
    ):
        podere(k, art, trees, fronts, d, v, d == 1577)
        for j in range(10):
            a, b = d - 13 - j % 5 * 5, v + (j // 5) * 4
            orchard(art, k.road.pos(a, b, bank(a, b) - 0.62), j)
    for j, d in enumerate((430, 815, 1086, 2086, 2595, 3802, 4532, 4970, 5512, 5824, 6670, 6855, 7180)):
        v = (-1 if j % 2 else 1) * (32 + j % 4 * 5)
        for i in range(5):
            planted(k, trees, d + i * 5, v + math.sin(i + j) * 6, 8 + 0.72 * i)
    for start, count, step, s in (
        (68, 8, 10, -1),
        (123, 5, 6, 1),
        (389, 9, 7, 1),
        (850, 7, 11, -1),
        (1858, 7, 9, 1),
        (2738, 7, 8, -1),
        (4030, 14, 8, 1),
        (4688, 9, 8, -1),
        (5310, 14, 9, -1),
        (5662, 11, 7, 1),
        (6152, 10, 7, -1),
        (6383, 18, 7, -1),
        (6610, 10, 10, 1),
        (7150, 19, 8, 1),
    ):
        for n in range(count):
            planted(
                k, trees, start + step * n, s * (7.7 + 0.75 * math.cos(n)), 10.8 + 1.97 * math.sin(n * 3.75)
            )
    racing(k, art, signs, fans)
    inner_gate(k, art)
    strada(k, art, fronts)
    palazzo(k, art)
    duomo(k, art)
    campo(k, art, fronts)
    # Close the vista behind the Torre on the approach and after the line.
    for d in range(8053, 8361, 16):
        for s in (-1, 1):
            if (s == 1 and 8200 < d < 8290) or (s == -1 and 8055 < d < 8330):
                continue
            v = s * (13 + 12 * smooth(8040, 8140, d))
            at, h = site(k, d, v)
            ht = 13 + (d % 7)
            art.box(at(0, 0, -1), (16.7, 10, ht + 1), h, sienna)
            art.roof(at(0, 0, ht), 17, 10, 1.8, h, tile)
            panel(fronts, [at(-8.41, y, z) for y, z in ((-5, -1), (5, -1), (5, ht), (-5, ht))], 1 + d % 3)
            panel(
                fronts,
                [at(x, -5.07 * s, z) for x, z in ((-8.31, -0.42), (8.31, -0.42), (8.31, ht), (-8.31, ht))],
                1 + d % 3,
            )
    for n in range(6):
        at, h = site(k, 8378, -37.5 + n * 15)
        top = 15 + n * 2 % 7
        art.box(at(0, 0, -2), (18, 15, top + 2), h, ochre)
        art.roof(at(0, 0, top), 18, 15, 2, h, tile)
        panel(fronts, [at(-9.1, y, z) for y, z in ((-7.5, -1), (7.5, -1), (7.5, top), (-7.5, top))], 1 + n % 3)
    for j in range(9):
        at, h = site(k, 8118 + 16 * j, -85 + 4 * math.cos(j))
        top = 15 + j % 6
        art.box(at(0, 0, -2), (16.6, 14, top + 2), h, sienna)
        art.roof(at(0, 0, top), 16.6, 14, 1.92, h, tile)
        panel(fronts, [at(x, 7.1, z) for x, z in ((-8, -1), (8, -1), (8, top), (-8, top))], 1 + j % 3)
        panel(fronts, [at(-8.39, y, z) for y, z in ((-7, -1), (7, -1), (7, top), (-7, top))], 2 + j % 2)

    for j in range(64):
        a = math.tau * j / 64
        b = math.tau * (j + 1) / 64
        u = j % 16 / 16
        v = u + 1 / 16
        if j // 16 % 2:
            u, v = 1 - u, 1 - v

        def rim(t, z):
            return 3990 + 7100 * math.cos(t), 6850 * math.sin(t), z

        for bottom, top, v0, v1 in ((-1680, 2540, 0, 1), (2540, 19500, 1, 1)):
            picture(
                sky,
                (rim(a, bottom), rim(b, bottom), rim(b, top), rim(a, top)),
                ((u, v0), (v, v0), (v, v1), (u, v1)),
            )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 3.15,
    "terrain": {"sea": False},
    "land": {"mid": 0x9B9C6B},
    "sky": [0xDED3B9, 0xCFD1BE, 0xA8C2CB, 0x8FB5C8, 0x7AA5C0],
    "haze": 0xC6CDD0,
    "light": [0xFFE4B3, 1.48],
    "fill": [0xD1D9D7, 0xA49365],
    "sun_altitude": 0.38,
    "sun_azimuth": -0.93,
}
