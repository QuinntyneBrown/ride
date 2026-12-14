"""Berlin Tempelhofer Feld, its runways and ring road."""

from functools import lru_cache
import math
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin

PROFILE = [
    [0, 48],
    [900.0, 47.5917],
    [1175.0, 47.8849],
    [1400.0, 47.7401],
    [1900.0, 47.8933],
    [2350.0, 47.6036],
    [2527.5, 47.6917],
    [2752.5, 47.5469],
    [2930.0, 47.635],
    [3155.0, 47.4901],
    [3421.25, 47.6223],
    [3871.25, 47.3326],
    [4127.916666666667, 47.5576],
    [4352.916666666667, 47.4127],
    [4829.583333333334, 47.8305],
    [5279.583333333334, 47.5408],
    [5429.583333333334, 47.7007],
    [5654.583333333334, 47.5559],
    [5804.583333333334, 47.7159],
    [6029.583333333334, 47.571],
    [6179.583333333334, 47.731],
    [6404.583333333334, 47.5862],
    [6554.583333333334, 47.7461],
    [6779.583333333334, 47.6013],
    [7060.833333333334, 47.8477],
    [7398.333333333334, 47.6305],
    [7679.583333333334, 47.877],
    [8017.083333333334, 47.6597],
    [8298.333333333334, 47.9062],
    [8635.833333333334, 47.689],
    [8917.083333333334, 47.9354],
    [9254.583333333334, 47.7182],
    [9535.833333333334, 47.9646],
    [9873.333333333334, 47.7474],
    [10148.333333333334, 48.0406],
    [10373.333333333334, 47.8958],
    [10648.333333333334, 48.1891],
    [10873.333333333334, 48.0442],
    [11148.333333333334, 48.3375],
    [11373.333333333334, 48.1926],
    [11648.333333333334, 48.4859],
    [11873.333333333334, 48.3411],
    [12148.333333333334, 48.6343],
    [12909.166666666668, 48.0],
]


def elevation(d):
    for (a, z), (b, y) in zip(PROFILE, PROFILE[1:]):
        if d <= b:
            return z + (y - z) * max(0, (d - a) / (b - a))
    return PROFILE[-1][1]


def heading(d):
    # Straights are linked by the former taxiway turns and park perimeter.
    angle = 0
    for a, b, turn in (
        (1810, 2180, math.pi),
        (4000, 4490, -math.pi),
        (6220, 6550, math.pi),
        (8090, 8500, -math.pi),
        (10460, 10870, math.pi),
    ):
        f = min(1, max(0, (d - a) / (b - a)))
        angle += turn * f
    return angle + 0.025 * math.sin(d / 120) * max(0, min(1, (d - 6550) / 90, (10040 - d) / 90))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        rows.append(
            dict(
                d=d,
                x=x,
                y=y,
                z=elevation(d),
                h=h,
                k=heading(d + 0.5) - heading(d - 0.5),
                g=100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            )
        )
        x += bc.STEP * math.cos(heading(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(heading(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def width(d):
    # The main concrete strip opens out of the much narrower bituminous taxiways.
    runway = max(max(0, min(1, (d - a) / 80, (b - d) / 80)) for a, b in ((-300, 1880), (4440, 6280), (10800, 12300)))
    return 4.6 + 19.3 * runway


def road(r, st, length, col, bc):
    m = bc.Builder("RunwaySlabs", "terrain")
    m.colours = []
    m.uvs = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        e = r.s[i + 1]["d"]
        a = width(d)
        b = width(e)
        picture(
            m,
            [r.at(j, v, 0.042) for j, v in ((i, -a), (i + 1, -b), (i + 1, b), (i, a))],
            ((-a, d), (-b, e), (b, e), (a, d)),
        )
    m.build(col)


def land(r, col, theme, bc):
    m = bc.Builder("TempelGrass", "terrain")
    m.colours = []
    m.uvs = []
    # Use the field in plan. Intersecting strips would cover a runway on the return leg.
    xs = [p["x"] for p in r.s]
    ys = [p["y"] for p in r.s]
    for x in range(int(min(xs)) - 600, int(max(xs)) + 621, 24):
        for y in range(int(min(ys)) - 460, int(max(ys)) + 465, 24):
            pts = []
            for u, v in ((0, 0), (24, 0), (24, 24), (0, 24)):
                xp = x + u
                yp = y + v
                idx = r.tree.find((xp, yp, 0))[1]
                pts.append((xp, yp, r.s[idx]["z"] - 0.44))
            picture(m, pts, [(a / 14, b / 14) for a, b, c in pts])
    return m.build(col), lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.42


# The course unfolds the park into six parallel legs. All near-field placement
# is in road metres (positive left) so the same composition survives re-bakes.


WHITE = 0xFFF9E6
STEEL = 0x859196
INK = 0x21313B
RED = 0xDA3945
PINK = 0xFF4B91
GOLD = 0xFFDA26
OCHRE = 0xE4BD56
CREAM = 0xE3CE9F
SAGE = 0xA8C8BA
WOOD = 0xBE864C
GLASS = 0x365662


@lru_cache(maxsize=512)
def color(c):
    return lin(c)


def face(art, points, c):
    art.face(points, [color(c)] * len(points))


def box(art, p, size, h, c):
    art.box(p, size, h, color(c))


def pole(art, p, r, t, h, c, n=8):
    art.tube(p, r, t, h, color(c), color(c), n, cap=color(c))


def stroke(art, p, q, w, c):
    beam(art, p, q, w, color(c))


def oval(art, at, u, v, z, a, b, c, n=12):
    face(art, [at(u + a * math.cos(t * math.tau / n), v + b * math.sin(t * math.tau / n), z) for t in range(n)], c)


def crown(art, p, r, ht, c, sides=8):
    x, y, z = p
    rings = ((0, 0.4, 0.36), (0.37, 1, 0.73), (0.73, 0.85, 1), (0.99, 0.19, 1.13))
    for (z0, r0, f0), (z1, r1, f1) in zip(rings, rings[1:]):

        def shade(f):
            return tuple(a * f for a in color(c)[:3]) + (1,)

        art.tube(
            (x, y, z + z0 * ht),
            r * r0,
            r * r1,
            (z1 - z0) * ht,
            shade(f0),
            shade(f1),
            sides,
            cap=shade(f1) if z1 == 0.99 else None,
        )


# Straight strokes keep repeated lettering small in the compressed mesh.
GLYPHS = {
    "0": "00 04 24 20 00",
    "1": "03 14 10",
    "2": "03 04 24 23 00 20",
    "3": "04 24 20 00/02 22",
    "4": "04 02 22/24 20",
    "5": "24 04 02 22 20 00",
    "6": "24 04 00 20 22 02",
    "7": "04 24 00",
    "8": "00 04 24 20 00/02 22",
    "9": "00 20 24 04 02 22",
    "A": "00 14 20/01 21",
    "B": "00 04 24 22 02/02 22 20 00",
    "E": "24 04 00 20/02 22",
    "F": "00 04 24/02 22",
    "H": "00 04/02 22/24 20",
    "I": "14 10",
    "L": "04 00 20",
    "M": "00 04 12 24 20",
    "N": "00 04 20 24",
    "O": "00 04 24 20 00",
    "P": "00 04 24 22 02",
    "R": "00 04 24 22 02/12 20",
    "T": "04 24/14 10",
    "-": "02 22",
    "<": "23 02 21/02 22",
}


def marking(art, p, q, width, c):
    # All white pictograms and road numbers must lie flush with the pavement.
    x, y, z = p
    u, v, w = q
    m = width / (2 * math.hypot(u - x, v - y))
    dx, dy = (y - v) * m, (u - x) * m
    face(art, [(x - dx, y - dy, z), (u - dx, v - dy, w), (u + dx, v + dy, w), (x + dx, y + dy, z)], c)


def letters(art, point, word, scale, c, flat=False):
    for i, ch in enumerate(word):
        for part in GLYPHS[ch].split("/"):

            def corner(p):
                return point((3.65 * (i - (len(word) - 1) / 2) + int(p[0]) - 1) * scale, (int(p[1]) - 2) * scale)

            coords = part.split()
            for a, b in zip(coords, coords[1:]):
                draw = marking if flat else stroke
                draw(art, corner(a), corner(b), 0.52 * scale, c)


def path(art, k, points, c, z=0.086):
    face(art, [k.road.pos(d, v, z) for d, v in points], c)


def stripe(art, k, a, b, v, w, c, z=0.086):
    # Follow the crown and bends rather than spanning a chord above the road.
    steps = math.ceil((b - a) / 6)
    for j in range(steps):
        s = a + (b - a) * j / steps
        t = a + (b - a) * (j + 1) / steps
        path(art, k, [(s, v - w / 2), (t, v - w / 2), (t, v + w / 2), (s, v + w / 2)], c, z)


def keys(art, k, d):
    stripe(art, k, d - 1.4, d, 0, 40, WHITE)
    for side in (-1, 1):
        for i in range(5):
            v = side * (2.6 + 3.97 * i)
            stripe(art, k, d + 1.2, d + 26, v, 2.32, WHITE if i % 3 else 0xF9F4DC)
            for j in range(3):
                start = d + 1.3 + k.rng.uniform(0, 7)
                stripe(
                    art,
                    k,
                    start,
                    start + k.rng.uniform(7, 17),
                    v - 0.87 + j * 0.71,
                    0.043 + 0.042 * j,
                    0xC3BFB5,
                    0.098,
                )
        for m in [d - 11, d - 45, d - 79]:
            path(art, k, [(m - 5, side * 2.65), (m + 5, 0), (m + 5, side * 0.87), (m - 5, side * 3.52)], OCHRE)
            if side == 1:
                stripe(art, k, m - 19, m - 5, 0, 0.67, WHITE)
        for i in range(3):
            stripe(art, k, d + 137, d + 156, side * (8 + i * 2.5), 1.6, 0xECE6CE)
    # A faded closure X below the original runway number.
    letters(art, lambda u, z: k.road.pos(d + 43 + z, -u, 0.11), "27", 1.67, 0xE8E1C7, flat=True)
    for s in (-1, 1):
        path(art, k, [(d + 51, -3 * s), (d + 52, -3 * s), (d + 61, 3 * s), (d + 60, 3 * s)], WHITE)


def circuit(art, k, d, v):
    at, h = site(k, d, v)
    for idx in range(3):
        x = 2.22 * (1 - idx)
        oval(art, at, 0, x, 0.099, 1.1, 0.95, PINK, 24)

        def symbol(u, v):
            return at(u * 1.14, x - v, 0.119)

        def dash(a, b, r=0.096):
            marking(art, symbol(*a), symbol(*b), r, WHITE)

        if idx == 0:
            for z in (-0.43, 0.43):
                ring = [
                    (-0.29 + 0.26 * math.sin(t * math.tau / 12), z + 0.26 * math.cos(t * math.tau / 12))
                    for t in range(13)
                ]
                for a, b in zip(ring, ring[1:]):
                    dash(a, b, 0.053)
            for a, b in [
                ((-0.29, -0.43), (0.05, -0.29)),
                ((0.05, -0.29), (-0.3, 0.06)),
                ((0.05, -0.29), (0.1, 0.32)),
                ((0.1, 0.32), (-0.29, 0.43)),
            ]:
                dash(a, b, 0.057)
        hip = (0.08, -0.22) if idx != 2 else (-0.05, -0.06)
        shoulder = (0.36, 0.04) if idx != 2 else (0.37, 0.06)
        dash(hip, shoulder, 0.21)
        dash(shoulder, (0.15, 0.44))
        dash(shoulder, (0.25, -0.38))
        oval(art, at, 0.63, x - 0.17, 0.13, 0.14, 0.14, WHITE)
        feet = (
            [((-0.05, 0.09), (-0.38, 0.06)), ((-0.23, -0.27), (-0.07, -0.48))]
            if not idx
            else [((-0.18, 0.19), (-0.53, 0.35)), ((-0.45, -0.21), (-0.36, -0.6))]
        )
        for knee, foot in feet:
            dash(hip, knee, 0.15)
            dash(knee, foot, 0.13)
            if idx == 1:
                for i in range(4):
                    oval(
                        art,
                        at,
                        foot[0] * 1.14 - 0.097,
                        x - foot[1] - 0.084 * i + 0.104,
                        0.116,
                        0.037,
                        0.037,
                        WHITE,
                        6,
                    )


def seats(art, at, h, u, v):
    for shift in (0, 3.56):
        for j in range(9):
            box(art, at(u + shift + j * 0.354, v, -0.12), (0.356, 0.48, 0.62), h, RED if j % 2 == 0 else WHITE)


def board(art, at, h, word):
    span = len(word) * 0.57 + 0.26
    box(art, at(0, 0, 0.2), (0.19, span, 0.93), h, 0xFFDA1F)
    for v in [-span * 0.38, 0, span * 0.38]:
        pole(art, at(0, v, -0.24), 0.068, 0.052, 0.47, STEEL)
        pole(art, at(0, v, -0.12), 0.21, 0.13, 0.16, OCHRE)
    letters(art, lambda x, y: at(-0.127, -x, 0.67 + y), word, 0.153, INK)


def runway(k, art):
    for d in (119, 4596, 10943):
        keys(art, k, d)
    for a, b in ((-50, 1800), (4530, 6200), (10895, 12200)):
        for side in (-1, 1):
            stripe(art, k, a, b, side * 22.9, 0.39, 0xF7EECB)
        for d in range(a + 266, b - 12, 39):
            stripe(art, k, d, d + 13, 0, 0.79, 0xEAE3D5)
        for j, d in enumerate(range(a + 218, b - 12, 300)):
            at, h = site(k, d, 25.7)
            box(art, at(0, 0, -0.19), (0.9, 0.9, 1.6), h, INK)
            letters(art, lambda x, y: at(-0.481, -x, 0.68 + y), str(5 - j % 5), 0.245, WHITE)
        for d in range(a, b - 3, 3):
            if not any(abs(d - x) < 3 for x in [119, 4596, 10943, 4882, 4915, 5073]):
                stripe(art, k, d, d + 1.85, -6.64, 0.49, PINK, 0.104)
        for d in range(a + 214, b - 1, 44):
            for v in [0, 22, -22]:
                pole(art, k.road.pos(d, v, 0.068), 0.147, 0.126, 0.037, STEEL)
                pole(art, k.road.pos(d, v, 0.105), 0.08, 0.064, 0.02, 0xFFDA77)
    for d in (150, 475, 765, 1400, 4882, 4915, 5073, 5773, 11390, 11725):
        circuit(art, k, d, -6.64)
    for a, b in [(1800, 4530), (6200, 10895), (12200, 12976)]:
        stripe(art, k, a, b, 0, 0.19, OCHRE)
        for d in range(a + 48, b - 35, 291):
            at, h = site(k, d, -width(d) - 0.83)
            seats(art, at, h, 0, 0)
    for d, v, word in [
        (164, 25, "<16A-20A"),
        (2504, -6.8, "<1A-5A"),
        (3123, -6.5, "<6-10"),
        (4370, 6.3, "27R"),
        (6570, -6.3, "09L"),
        (7782, 6, "<26"),
        (9170, 6.1, "27R"),
        (10527, 6, "09L"),
        (12483, -6.9, "27L"),
        (12649, -7.33, "<16A-20A"),
        (12669, 6.4, "<26"),
        (12738, 6.4, "27R"),
    ]:
        board(art, *site(k, d, v), word)
    for d in range(12248, 12890, 24):
        for side in (-1, 1):
            v = width(d) + 0.45
            pole(art, k.road.pos(d, v * side, -0.25), 0.14, 0.087, 0.56, STEEL)
            pole(art, k.road.pos(d, v * side, 0.31), 0.12, 0.08, 0.17, 0x48A3C4)
    for d in (4924, 12659):
        at, h = site(k, d, -width(d) - 2.4)
        for j in range(5):
            pole(art, at(0, 0, -0.35 + 1.6 * j), 0.106, 0.106, 1.6, RED if j % 2 == 0 else WHITE)
        pole(art, at(0, 0, 7.65), 0.039, 0.039, 0.92, STEEL)


def shell(art, at, u, v, z, r, ht, paint, segments=18):
    # Make separate latitude strips for the globe, glazing and steel skirts.
    for j, c in enumerate(paint):
        a = math.pi * (j / len(paint) - 0.5)
        b = math.pi * ((j + 1) / len(paint) - 0.5)
        art.tube(
            at(u, v, z + ht * math.sin(a)),
            r * max(0.002, math.cos(a)),
            r * max(0.002, math.cos(b)),
            ht * (math.sin(b) - math.sin(a)),
            color(c),
            color(c),
            segments,
        )


def radar(art, at):
    for u in [-3.35, 3.35]:
        for v in [-3.35, 3.35]:
            pole(art, at(u, v, -0.7), 1.15, 0.97, 36, 0xFFFBEF, 12)
    for z, r, h, c in [(20, 4.4, 0.76, STEEL), (35.2, 6, 5.3, WHITE), (40.4, 6.8, 0.66, INK)]:
        pole(art, at(0, 0, z), r, r, h, c, 20)
    for j in range(24):
        a = j * math.tau / 24
        pole(art, at(6.5 * math.cos(a), 6.5 * math.sin(a), 41), 0.066, 0.06, 1.08, STEEL, 4)
        if j % 8 < 4:
            box(art, at(6 * math.cos(a), 6 * math.sin(a), 37.4), (0.37, 0.55, 0.94), a, GLASS)
    shell(art, at, 0, 0, 44.6, 5.6, 5.6, [STEEL, 0xB6C9D4, 0xDDE7EA, WHITE, 0xFFFEFA, WHITE, WHITE, WHITE], 24)


def terminal(k, art):
    # The apron is tangent to the lane. Roof sections follow the longer arc
    # behind it, with a continuous beam joining the ends of the trusses.
    base, h = site(k, 2539, -65)

    def apron(x, v, z):
        return base(x, v + 0.000335 * x * x, z)

    edge = site(k, 2539)[0]
    for j in range(-35, 75):
        for i in range(7):
            u = 7 * j
            v = -4.55 - 8 * i
            face(
                art,
                [edge(u + a, v + b, 0.029) for a, b in [(0.04, 0), (6.96, 0), (6.96, -7.95), (0.04, -7.95)]],
                k.rng.choice([0xA8A69C, 0xA09D94, 0xA8A8A3]),
            )
        if j % 5 == 0:
            stroke(art, edge(u, -6, 0.04), edge(u, -36, 0.058), 0.17, OCHRE)
    for i in range(-14, 22):
        u = 15 * i
        gate = -6 <= i < 7
        reach = 31 if gate else 1.4
        mid = u + 7.5
        rot = h + math.atan(0.00067 * mid)

        def band(v, z0, z1, c, a=u, b=u + 15):
            face(art, [apron(x, v, z) for x, z in [(a, z0), (b, z0), (b, z1), (a, z1)]], c)

        def lid(w, d, z, c):
            face(art, [apron(x, v, z) for x, v in [(u, w), (u + 15, w), (u + 15, d), (u, d)]], c)

        # Narrow shadow courses and tall sliding doors below the clerestory.
        band(0, -1, 19, GLASS if gate else SAGE)
        band(0.03, 13, 16.7, 0x324956)
        band(0.11, 16.8, 19, 0xA5ABA1)
        band(0.14, 12.4, 13.1, 0xDCE2D8)
        for j in range(6):
            x = u + j * 2.5
            band(0.09, 0.75 if gate else 3.4, 11.65, 0x243A43 if gate else 0x3D616D, x + 0.19, x + 2.25)
            if gate:
                band(0.16, 0.9, 5.8, 0x496979, x + 0.26, x + 2.07)
                band(0.22, 6.3, 10.22, 0x537D85, x + 0.21, x + 2.14)
                band(0.28, -0.2, 12.9, 0x1D3036, x, x + 0.24)
            else:
                band(0.17, 0.04, 3.02, 0x547372, x + 0.34, x + 2.17)
            band(0.14, 13.1, 16.7, STEEL, x, x + 0.12)
        for z in [6.7, 9.1, 11.2]:
            band(0.34, z, z + 0.152, INK if gate else SAGE)
        lid(0, reach, 16.85, 0x405358)
        band(reach, 16.7, 18.4, 0x223F41)
        band(reach + 0.03, 18.4, 18.74, 0xD4D6C9)
        if gate:
            lid(0, reach, 16.24, 0x39494A)
            lid(0, reach, 0.048, 0x6A706F)
            for x in [u, u + 7.5]:
                stroke(art, apron(x, 0, 14), apron(x, 31, 16.4), 0.44, INK)
                stroke(art, apron(x, 0, 16.45), apron(x, 31, 16.75), 0.36, INK)
                for n in range(9):
                    v = n * 3.22
                    stroke(art, apron(x, v, 14 + 0.08 * v), apron(x, v + 2.55, 16.55), 0.2, 0x788885)
                stroke(art, apron(x, 4, 0), apron(x, 4, 12), 0.82, 0x2B5050)
                for r in [-2, 6.7]:
                    stroke(art, apron(x, 4, 8), apron(x, 4 + r, 15.2), 0.58, 0x497D75)
            # The repeated stairs have an actual landing and sheltered entries.
            if i % 2 == 0:
                for t in range(14):
                    box(art, apron(u + 3 + t * 0.54, 8, t * 0.29), (0.62, 4, 0.3), rot, 0xBCC3BA)
                for v in (6, 10):
                    stroke(art, apron(u + 3, v, 1.3), apron(u + 10.2, v, 5.28), 0.1, WHITE)
        if i % 5 == 0:
            box(art, apron(u, -5, -0.65), (9, 11, 22), rot, CREAM)
            for z in (4, 8, 12, 16, 19):
                for x in (-2.6, 0, 2.6):
                    box(art, apron(u + x, 0.83, z), (1.37, 0.4, 1.94), rot, GLASS)
    at, h = site(k, 2539, -33)
    # Light letters against a green mounting rail, with dark blue returns.
    for offset, z, c in [(0.35, 20.36, GLASS), (0.57, 20.44, WHITE)]:
        letters(art, lambda u, v: at(-u, offset, z + v), "BERLIN-TEMPELHOF", 0.825, c)
    box(art, at(0, 0.12, 18.59), (49.4, 0.54, 0.44), h, 0x264B47)
    box(art, at(0, -33, 18), (49, 14, 10.1), h, 0xD1BC97)
    backdrop = pictured(k, "TerminalBays")
    picture(
        backdrop,
        [at(x, -25.8, z) for x, z in ((-24, 18.2), (24, 18.2), (24, 27.8), (-24, 27.8))],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for u in (-81, 77, 185):
        for a in (-1.18, 1.18):
            stroke(art, at(u + a, -20, 17), at(u + a, -20, 32), 0.24, STEEL)
        for j in range(5):
            for side in [-1, 1]:
                stroke(art, at(u + side * 1.18, -20, 17 + j * 3), at(u - side * 1.18, -20, 20 + j * 3), 0.15, GLASS)
        box(art, at(u, -20, 32), (5.3, 2.8, 0.42), h, INK)
        for j in range(5):
            box(art, at(u - 2 + j, -19.7, 32.4), (0.84, 0.26, 1.31), h, WHITE)
    box(art, at(318, 0, -1), (22, 27, 25), h, CREAM)
    for z in range(2, 22, 4):
        for j in range(6):
            box(art, at(310 + j * 3, 13.6, z), (1.6, 0.37, 2.2), h, GLASS)
    radar(art, site(k, 2895, -29)[0])


def skyline(k, art):
    # Broken, low outer horizon all around the field. A dark, irregular
    # treeline lets only the stepped eaves and upper windows show through.
    for d, offset, angle, count in [
        (20, -176, 0, 67),
        (10877, -230, math.pi, 67),
        (8460, -301, math.pi / 2, 45),
        (1907, 263, math.pi / 2, 45),
    ]:
        if angle in (0, math.pi):
            at, h = site(k, d, offset)
        else:
            # Place the end streets outside the outermost hairpins.
            x = -329 if d == 8460 else 2538

            def at(u, v, z):
                return (x - v, u - 258, 48 + z)

            h = angle
        for j in range(count):
            u = j * 37 - 280 if angle in (0, math.pi) else j * 37
            width = k.rng.uniform(27, 38)
            height = k.rng.uniform(13, 24)
            box(art, at(u, 0, -1), (width, 23, height), h, k.rng.choice((0xCABBB0, 0xF1DBB3, 0xCCC9BE, 0xDAD1BE)))
            art.roof(at(u, 0, height - 1), width, 23, 4, h, color(k.rng.choice((0x884D42, 0xA46350, 0x56636D))))
            for z in (height - 4, height - 8):
                for a in range(-13, 14, 4):
                    # Show only the inward face of distant windows.
                    side = -11.62 if d == 8460 else 11.62
                    face(
                        art,
                        [
                            at(u + a + x, side, z + y)
                            for x, y in [(-0.87, 0), (0.87, 0), (0.87, 1.87), (-0.87, 1.87)]
                        ],
                        0x526169,
                    )
            box(art, at(u - 5, 0, height + 1), (1.4, 1.65, 4), h, 0x896053)
            for _ in range(3):
                p = at(u + k.rng.uniform(-16, 16), k.rng.choice((22, 38, 55)) * (-1 if d == 8460 else 1), -1)
                crown(
                    art,
                    p,
                    k.rng.uniform(5, 14),
                    k.rng.uniform(9, 19),
                    k.rng.choice((0x52644A, 0x354F48, 0x71814D)),
                    6,
                )
    # The silver TV sphere occupies a different silhouette from the airport globe.
    at, h = site(k, 9718, 124)
    pole(art, at(0, 0, -1), 1.44, 0.8, 41, 0xE4E2D5, 14)
    shell(
        art, at, 0, 0, 41, 3.8, 3.8, [0x8197A7, 0x78919D, 0x314555, 0xA4B4BA, 0xF1F4F4, WHITE, 0xAFB8BD, WHITE], 20
    )
    for j in range(6):
        pole(art, at(0, 0, 44 + j * 0.67), 1.3, 1.3, 0.65, STEEL if j % 2 else INK, 12)
    for j in range(13):
        pole(art, at(0, 0, 48 + j * 1.7), 0.37 - j * 0.014, 0.35 - j * 0.014, 1.7, RED if j % 2 == 0 else WHITE)
    for u, v, f in [(118, 114, 1), (203, 75, 0.72), (310, 109, 0.87)]:
        at, h = site(k, 9520 + u, v)
        box(art, at(0, 0, -0.7), (7, 8, 21), h, 0x905744)
        pole(art, at(0, 0, 20), 5.3, 0.27, 19 * f, 0x294052 if f == 1 else 0x5A9388, 8)
        for x in (-1.5, 1.5):
            box(art, at(-3.48, x, 14), (0.35, 1.55, 4), h, INK)
    for n in range(22):
        hgt = k.rng.uniform(13, 23)
        at, h = site(k, 9410 + 22 * n, 154)
        box(art, at(0, 0, -0.85), (21, 16, hgt), h, k.rng.choice((CREAM, 0xF1DFCB, 0xD7D1CD)))
        art.roof(at(0, 0, hgt - 0.85), 21, 16, 3, h, color(k.rng.choice((0x995044, 0xB57151, 0x75473D))))
        for x in range(-9, 10, 3):
            for z in range(4, 13, 4):
                face(
                    art,
                    [
                        at(x + u, -8.1, hgt + 1 - z + v)
                        for u, v in [(-0.73, 0), (0.73, 0), (0.73, 2.27), (-0.73, 2.27)]
                    ],
                    GLASS,
                )
        for x in [-7, 0, 9]:
            crown(
                art,
                at(x, -16 + k.rng.uniform(-5, 4), -0.94),
                k.rng.uniform(4.6, 8.2),
                k.rng.uniform(7, 13),
                k.rng.choice([0x425640, 0x6A7848, 0x4E6D4F]),
                6,
            )


def tent(k, art, d, v, r, striped):
    at, h = site(k, d, v)
    oval(art, at, 0, 0, -0.15, r + 1, r + 2, 0x776A45, 24)
    for j in range(32):
        a = j * math.tau / 32
        b = (j + 1) * math.tau / 32

        def corner(t, w, z):
            return at(r * w * math.cos(t), r * w * math.sin(t), z)

        c = GOLD if j % 2 else 0xCA273D
        if j in (20, 21, 22):
            wall = 0x442438
        else:
            wall = c
        face(
            art, [corner(a, 0.98, -0.47), corner(b, 0.98, -0.47), corner(b, 0.98, 2.75), corner(a, 0.98, 2.75)], wall
        )
        for w0, w1, z0, z1, paint in [
            (1, 1, 2.6, 2.95, RED),
            (1, 0.55, 2.95, 5.22, c),
            (0.55, 0.28, 5.22, 7.45, c),
            (0.28, 0.28, 7.45, 8, RED),
            (0.28, 0.004, 8, 10.4, c),
        ]:
            shade = paint if striped or w0 == w1 else GOLD
            face(art, [corner(a, w0, z0), corner(b, w0, z0), corner(b, w1, z1), corner(a, w1, z1)], shade)
        if not striped:
            face(art, [corner(a, 0.29, 7.42), corner(b, 0.29, 7.42), corner((a + b) / 2, 0.388, 6.67)], RED)
        if j % 8 == 0:
            pole(art, corner(a, 0.42, 0), 0.14, 0.14, 9.45, GLASS)
            stroke(art, corner(a, 0.42, 9.4), corner(a, 1.24, 0.12), 0.045, GLASS)
        if j % 2 == 0:
            stroke(art, corner(a, 1, 2.71), corner(a, 1.16, -0.22), 0.026, RED)
    for j in range(12):
        x = -6 + j
        t = x / 6
        face(
            art,
            [
                at(x, -r - 0.61, 2.35 + t * t * 0.65),
                at(x + 0.9, -r - 0.61, 2.35 + t * t * 0.65),
                at(x + 0.45, -r - 0.61, 1.72 + t * t * 0.65),
            ],
            (GOLD, RED, 0x4CBCA9, WHITE)[j % 4],
        )


def sheep(art, at, u, v, s):
    oval(art, at, u, v, -0.14, s, 0.46 * s, 0x8C8656)
    crown(art, at(u, v, 0.22 * s), 0.42 * s, 0.66 * s, 0xF3DDB5, 7)
    crown(art, at(u + 0.21 * s, v, 0.25 * s), 0.31 * s, 0.61 * s, 0xF2E2C0, 6)
    crown(art, at(u + 0.53 * s, v, 0.4 * s), 0.17 * s, 0.34 * s, 0xC5AE8A, 6)
    for n in (-1, 1):
        for l in (-1, 1):
            pole(art, at(u + n * 0.29 * s, v + l * 0.15 * s, -0.28), 0.05 * s, 0.07 * s, 0.69 * s, 0x635348, 5)


def fence(art, at, h, length, height, meadow=False):
    for i in range(length + 1):
        pole(art, at(i * 4, 0, -0.52), 0.057, 0.05, height + 0.53, STEEL, 6)
        if i % 6 == 0 and i > 0:
            stroke(art, at(i * 4, 0, height), at(i * 4 - 3, 0, -0.19), 0.078, STEEL)
        if i == length:
            break
        if meadow and i % 6 == 2:
            # A warm bird silhouette against the park's raspberry panel.
            centre = i * 4
            box(art, at(centre, -0.07, 0.35), (1.52, 0.1, 0.81), h, 0xBB2346)
            face(
                art,
                [
                    at(centre + x, -0.14, z)
                    for x, z in (
                        (-0.11, 0.49),
                        (0.17, 0.95),
                        (0.44, 1.03),
                        (0.62, 0.95),
                        (0.52, 0.9),
                        (0.49, 0.67),
                        (0.3, 0.57),
                        (0.05, 0.59),
                    )
                ],
                0xFF9B49,
            )
            for j in range(3):
                box(art, at(centre - 0.42, -0.14, 0.84 - j * 0.097), (0.43, 0.033, 0.028), h, WHITE)
        for z in (0.17, 0.61, height - 0.05):
            stroke(art, at(i * 4, 0, z), at(i * 4 + 4, 0, z), 0.024, STEEL)
        if height > 1.6:
            for v in range(1, 6):
                pole(art, at(i * 4 + v * 4 / 6, 0, -0.2), 0.01, 0.01, height + 0.2, STEEL, 4)


def habitat(k, art):
    for d, n in [(8710, 102), (9360, 119), (9940, 98)]:

        def at(u, v, z):
            return k.road.pos(d + u, 6.37 + v, z)

        h = heading(d)
        fence(art, at, h, n, 1.29, True)
    tent(k, art, 9568, 33, 12.2, True)
    tent(k, art, 9598, 38, 11.4, False)
    at, h = site(k, 9548, 12)
    for j in range(17):
        sheep(art, at, k.rng.uniform(-19, 14), k.rng.uniform(-1.7, 8.8), k.rng.uniform(0.78, 1.24))


def aircraft(k, art):
    # Viewed from just ahead of the port bow. A series of transverse rings
    # gives the fuselage both a low slung nose and a taper rising to the tail.
    site_at, h = site(k, 12670, 19.9)
    sn, cs = math.sin(0.36), math.cos(0.36)

    def at(u, v, z=0):
        return site_at(cs * u - sn * v, sn * u + cs * v, z)

    for u, v, yaw, length in [
        (-14, -14, 0, 7),
        (-14, 14, 0, 7),
        (-14, -14, math.pi / 2, 7),
        (14, -14, math.pi / 2, 7),
    ]:

        def line(a, b, z):
            return site_at(u + math.cos(yaw) * a - math.sin(yaw) * b, v + math.sin(yaw) * a + math.cos(yaw) * b, z)

        fence(art, line, h + yaw, length, 1.66)
    oval(art, at, 1, 0, -0.15, 10, 1.9, 0x6F713F)
    oval(art, at, -1, 0, -0.14, 1.8, 10.4, 0x6F713F)
    rings = [
        (-10.8, 0.18, 1.55),
        (-10.51, 0.58, 1.68),
        (-9.04, 1.09, 1.91),
        (-8.18, 1.34, 2.1),
        (-6.58, 1.45, 2.17),
        (-1.5, 1.45, 2.17),
        (3.3, 1.43, 2.18),
        (7.9, 0.74, 2.87),
        (10.7, 0.29, 3.1),
    ]
    for idx, (left, right) in enumerate(zip(rings, rings[1:])):

        def point(row, j):
            x, r, z = row
            return at(x, r * math.sin(j * math.pi / 8), z - r * math.cos(j * math.pi / 8))

        for j in range(16):
            c = 0x2984D7 if j < 4 or j >= 12 else (0xD7D8BC if j in [4, 11] else 0xF6F4E6)
            if idx == 0:
                c = STEEL
            if idx == 2 and j in [5, 6, 9, 10]:
                c = GLASS
            face(art, [point(left, j), point(right, j), point(right, j + 1), point(left, j + 1)], c)
    # The original no longer has propellers. Keep the dark strips on the
    # high wings and the bright round caps on the two empty nacelles.
    heading = h + 0.36
    box(art, at(-0.5, 0, 3.31), (2.56, 21.8, 0.32), heading, 0xE1E0CF)
    box(art, at(-1.87, 0, 3.32), (0.21, 21.87, 0.3), heading, INK)
    box(art, at(8.77, 0, 3), (2.21, 8.44, 0.28), heading, WHITE)
    for v in (-0.18, 0.18):
        face(art, [at(x, v, z) for x, z in [(6.5, 3), (8.22, 7.65), (10.31, 7.65), (10.59, 3)]], WHITE)
        face(art, [at(8.22, v, 7.65), at(10.31, v, 7.65), at(10.25, v, 6.74)], 0x2C69A3)
    box(art, at(10.28, 0, 3), (0.27, 0.36, 4.65), heading, 0x92A3A9)
    for side in (-1, 1):
        for x in (-5.51, -4.36, -2.98, -1.64, -0.4, 1.1, 2.46):
            face(
                art,
                [
                    at(x + 0.259 * math.cos(t * math.pi / 5), 1.46 * side, 2.4 + 0.32 * math.sin(t * math.pi / 5))
                    for t in range(10)
                ],
                0x45626C,
            )
        stroke(art, at(1.24, 1.18 * side, 1.61), at(0.69, 1.57 * side, 0.06), 0.128, STEEL)
        box(art, at(0.69, 1.57 * side, -0.34), (0.69, 0.32, 0.73), heading, INK)
        box(art, at(-3, 3.79 * side, 2.87), (2.7, 1.01, 1.04), heading, 0xEEE9D8)
        for r, c, x in [(0.54, INK, -4.37), (0.33, GOLD, -4.415)]:
            face(
                art,
                [
                    at(x, side * 3.79 + r * math.cos(t * math.pi / 8), 3.38 + r * math.sin(t * math.pi / 8))
                    for t in range(16)
                ],
                c,
            )
    stroke(art, at(-8.2, 0, 0.1), at(-8.2, 0, 1.38), 0.128, STEEL)
    box(art, at(-8.2, 0, -0.32), (0.49, 0.31, 0.49), heading, INK)
    for x in (-8.16, -7.31):
        for s in (-1, 1):
            v0 = (x + 8.16) * 0.65 + 0.062
            v1 = v0 + 0.47
            face(
                art,
                [at(-9.94 + v * 0.67, s * v, 2.36) for v in (v0, v1)]
                + [at(-8.75 + v * 0.33, s * v, 3.24) for v in (v1, v0)],
                0x263E55,
            )


def window(art, at, h, x, y, z, width, height):
    box(art, at(x, y, z), (width, 0.12, height), h, INK)
    for s in [-1, 1]:
        box(art, at(x + s * width * 0.24, y + 0.07, z + 0.09), (width * 0.43, 0.04, height - 0.21), h, 0x649098)
        box(
            art,
            at(x + s * width * 0.24, y + 0.105, z + height * 0.6),
            (width * 0.43, 0.04, height * 0.27),
            h,
            0x99B9BC,
        )


def bicycle(art, at, h, u, c):
    # Side-on town bikes at the information container's steel hoops.
    def p(y, z):
        return at(u, y + 1.26, z - 0.24)

    for side in [-0.54, 0.54]:
        for i in range(16):

            def rim(j):
                return p(side + 0.357 * math.cos(j * math.pi / 8), 0.358 + 0.357 * math.sin(j * math.pi / 8))

            stroke(art, rim(i), rim(i + 1), 0.047, INK)
            if i % 2 == 0:
                stroke(art, p(side, 0.358), rim(i), 0.012, STEEL)
    for a, b in [
        ((-0.54, 0.36), (-0.17, 0.85)),
        ((-0.54, 0.36), (-0.04, 0.32)),
        ((-0.04, 0.32), (-0.21, 1)),
        ((-0.04, 0.32), (0.33, 0.66)),
        ((0.54, 0.36), (0.25, 1)),
        ((-0.19, 0.86), (0.29, 0.84)),
    ]:
        stroke(art, p(*a), p(*b), 0.048, c)
    box(art, p(-0.22, 0.97), (0.146, 0.28, 0.085), h, INK)
    box(art, p(0.25, 0.98), (0.51, 0.046, 0.046), h, INK)


def picnic(art, at, h, u):
    # Two seated figures share the red and white taxiway seats.
    seats(art, at, h, u, 0)
    for i, shirt in enumerate((0x3993A5, 0xF9C23B)):
        x = u + 0.51 + i * 1.11
        skin = 0xB28468 if i else 0x885641
        crown(art, at(x, 0, 0.46), 0.29, 0.74, shirt)
        crown(art, at(x, 0.03, 1.17), 0.155, 0.33, skin)
        crown(art, at(x, 0.02, 1.39), 0.17, 0.174, 0x4C372F)
        for side in [-1, 1]:
            stroke(art, at(x + 0.11 * side, 0.04, 0.51), at(x + 0.13 * side, 0.44, 0.48), 0.14, 0x2D4656)
            stroke(art, at(x + 0.13 * side, 0.44, 0.48), at(x + 0.14 * side, 0.45, -0.09), 0.1, skin)
            box(art, at(x + 0.14 * side, 0.53, -0.17), (0.14, 0.24, 0.13), h, INK)
            stroke(art, at(x + 0.231 * side, 0.02, 1), at(x + 0.25 * side, 0.29, 0.57), 0.092, skin)


def pavilion(k, art):
    at, h = site(k, 7179, -11)
    oval(art, at, 0, 0, -0.214, 10.8, 6.44, 0x887F6D)
    box(art, at(0, 0, -0.17), (12, 5.3, 3.88), h, 0xDE283A)
    box(art, at(0, 0, 3.61), (12.15, 5.49, 0.16), h, 0xA5283A)
    for j in range(30):
        box(art, at(-6.04, 0.17 * j - 2.46, -0.12), (0.06, 0.07, 3.7), h, 0xB9273D)
    for v in [-1.27, 1.27]:
        for x, y, w, t, c in [
            (-6.085, 0.1, 1.91, 2.87, INK),
            (-6.113, 0.18, 1.71, 2.63, 0x57818C),
            (-6.172, 1.79, 1.71, 0.98, 0x93B7BA),
            (-6.203, 0.18, 0.088, 2.66, INK),
        ]:
            box(art, at(x, v, y), (0.055, w, t), h, c)
    for j in range(4):
        x = -4.76 + 2.09 * j
        window(art, at, h, x, 2.7, 0.12, 1.88, 2.86)
        stroke(art, at(x - 0.98, 2.78, 0), at(x - 0.98, 4.22, 3.23), 0.064, STEEL)
        stroke(art, at(x - 0.98, 2.78, 3.42), at(x - 0.98, 4.22, 3.23), 0.05, STEEL)
    box(art, at(4.3, 2.71, 0.72), (2.18, 0.15, 1.95), h, WHITE)
    for j in range(10):
        box(art, at(4.3, 2.82, 0.97 + j * 0.14), (1.73 - j * 0.065, 0.053, 0.075), h, GLASS if j % 4 else 0x87B679)
    stroke(art, at(-6, 4.21, 3.23), at(2.89, 4.21, 3.23), 0.086, STEEL)
    for i in range(14):
        box(art, at(6.2 + i * 0.29, 1, 3.64 - i * 0.262), (0.31, 1.28, 0.16), h, 0xBCBEAF)
        stroke(
            art, at(6.2 + i * 0.29, 1.54, 3.68 - i * 0.262), at(6.2 + i * 0.29, 1.54, 4.76 - i * 0.262), 0.063, INK
        )
    stroke(art, at(6.2, 1.54, 4.76), at(10.12, 1.54, 1.31), 0.081, INK)
    for a, b in [((0.2, 2.48), (6, 2.48)), ((0.2, -2.48), (6, -2.48)), ((0.2, -2.48), (0.2, 2.48))]:
        stroke(art, at(*a, 4.83), at(*b, 4.83), 0.076, INK)
        for i in range(14):
            x = a[0] + (b[0] - a[0]) * i / 13
            y = a[1] + (b[1] - a[1]) * i / 13
            stroke(art, at(x, y, 3.74), at(x, y, 4.86), 0.047, INK)
    picnic(art, lambda u, v, z: at(u, v + 4, z), h, 11)
    for x, c in [(-7.5, 0xC9343E), (-9.03, 0x2A7D95), (-9.75, GOLD), (-10.46, CREAM)]:
        bicycle(art, at, h, x, c)
    for i in range(6):
        for y in [0.21, 1.23]:
            pole(art, at(-7.3 - i * 0.74, y, -0.31), 0.032, 0.032, 1.22, STEEL)
        stroke(art, at(-7.3 - i * 0.74, 0.21, 0.92), at(-7.3 - i * 0.74, 1.23, 0.92), 0.06, STEEL)
    pole(art, at(5.78, 2.47, 3.73), 0.052, 0.05, 3.3, STEEL)
    box(art, at(5.8, 2.1, 4.74), (0.07, 0.68, 2.15), h, RED)


def plots(k, art, garden):
    # Raised beds crop up in close groups. A few taller stems amongst
    # low foliage preserve the view into the shed and canopy behind them.
    for j, d in enumerate(range(7056, 7362, 6)):
        at, h = site(k, d, 7 + k.rng.random() * 0.73)
        oval(art, at, 0, 0.2, -0.21, 3.14, 1.63, 0x655F3D)
        box(art, at(0, 0, -0.41), (4.39, 1.75, 0.75), h, 0x684B31)
        for i in range(4):
            box(
                art,
                at(0, 0, -0.19 + i * 0.18),
                (4.48, 1.84, 0.166),
                h,
                (0xCCA365, 0x956848, 0xC79764, 0x71A190)[(j + i) % 4],
            )
        for u in (-2.14, 0, 2.14):
            box(art, at(u, -0.91, -0.28), (0.18, 0.12, 0.84), h, WOOD)
        for n in range(7):
            u = k.rng.uniform(-1.95, 1.95)
            v = k.rng.uniform(-0.5, 0.51)
            crown(
                art,
                at(u, v, 0.38),
                k.rng.uniform(0.34, 0.61),
                k.rng.uniform(0.57, 1.03),
                k.rng.choice((0x3D7539, 0x6C9940, 0x385C38, 0x7EB352)),
                5,
            )
            z = k.rng.uniform(1.19, 2.4 if n % 3 == 0 else 1.48)
            stroke(art, at(u, v, 0.59), at(u + 0.11, v, z), 0.043, 0x457338)
            c, r = (0xFFC62F, 0.22) if n % 3 == 0 else ((0xFD4E99, 0xE96737, WHITE)[n % 3], 0.114)
            crown(art, at(u + 0.11, v, z - r), r, r * 2, c, 7)
            if n % 3 == 0:
                crown(art, at(u, v - 0.11, z - 0.12), 0.115, 0.23, 0x6F4323, 6)
        if j % 3 == 0:
            # Use the original garden atlas only on the rear row.
            a = (j // 3) % 3
            picture(
                garden,
                [at(-6, 8, -0.47), at(6, 8, -0.47), at(6, 8, 4.74), at(-6, 8, 4.74)],
                ((a / 3 + 0.005, 0), ((a + 1) / 3 - 0.005, 0), ((a + 1) / 3 - 0.005, 1), (a / 3 + 0.005, 1)),
            )
    for j, d in enumerate((7077, 7112, 7146, 7189, 7219, 7255, 7287, 7317, 7352)):
        at, h = site(k, d, 12)
        c = (0x63867B, 0xBB8751, 0xB24B4B)[j % 3]
        box(art, at(0, 0, -0.38), (4.25, 3.8, 3.4), h, c)
        art.roof(at(0, 0, 3.01), 4.37, 4.08, 1.25, h, color(0x5E5543))
        for v in range(12):
            box(art, at(-2.16, -1.71 + v * 0.31, -0.28), (0.052, 0.15, 3.26), h, 0xDCB784)
        for x in (-1.2, 1.2):
            box(art, at(x, -1.96, 0.82), (1.37, 0.14, 1.45), h, WHITE)
            box(art, at(x, -2.02, 0.9), (1.16, 0.15, 1.28), h, GLASS)
        box(art, at(-2.21, 0, -0.2), (0.13, 1.28, 2.48), h, 0x4D503E)
        table = site(k, d + 5, 11.17)[0]
        for v in (-0.87, 0, 0.87):
            z = 0.48 if v else 0.92
            box(art, table(0, v, z), (3.2, 0.48 if v else 0.93, 0.13), h, WOOD)
            for x in (-1, 1):
                box(art, table(x, v, -0.38), (0.18, 0.2, z + 0.4), h, 0x73503B)
    for d in (7127, 7175, 7235, 7310):
        at, h = site(k, d, 12.3)
        for a in [-1, 1]:
            for b in [-1, 1]:
                pole(art, at(a * 4, b * 3, -0.37), 0.093, 0.075, 5 + a * b * 0.4, WOOD)
        for (u, v), (x, y) in zip([(-4, -3), (-4, 3), (4, 3), (4, -3)], [(-4, 3), (4, 3), (4, -3), (-4, -3)]):
            face(
                art,
                [at(u, v, 4.6 + u * v / 30), at(x, y, 4.6 + x * y / 30), at(0, 0, 3.86)],
                0xFDF1D3 if u == x else WHITE,
            )
        for i in range(14):
            x = -4 + i * 0.56
            z = 3.8 - 0.67 * math.sin(math.pi * i / 13)
            face(
                art,
                [at(x, -3, z), at(x + 0.54, -3, z), at(x + 0.3, -3, z - 0.42)],
                (RED, GOLD, 0x48ADA7, 0xF8B1CE)[i % 4],
            )


def borders(k, art, grass, visitors, sign):
    for d in range(-35, 12942, 7):
        for side in (-1, 1):
            w = width(d)
            if 2280 < d < 2868 and side < 0:
                continue
            if 7030 < d < 7375:
                continue
            for j in range(3):
                v = side * (w + k.rng.uniform(0.35, 4) + j * j * k.rng.uniform(1, 6))
                at, h = site(k, d + k.rng.uniform(0, 6), v)
                height = k.rng.uniform(0.68, 1.6)
                if 8600 < d < 10360:
                    height *= 1.51
                span = height * k.rng.uniform(1.36, 2.07)
                a = k.rng.uniform(0.05, math.pi)
                x = span * math.cos(a)
                y = span * math.sin(a)
                start = k.rng.choice((0.001, 0.501))
                picture(
                    grass,
                    [at(-x, -y, -0.43), at(x, y, -0.43), at(x, y, height - 0.43), at(-x, -y, height - 0.43)],
                    ((start, 0), (start + 0.498, 0), (start + 0.498, 1), (start, 1)),
                )
    for d in range(44, 12925, 49):
        # Small staggered copses leave the centre of the runways open.
        if 2150 < d < 2920 or 9300 < d < 9850:
            continue
        side = k.rng.choice((-1, 1))
        w = width(d) + k.rng.uniform(29, 59)
        at, h = site(k, d, w * side)
        for j in range(k.rng.randint(2, 4)):
            x = k.rng.uniform(-12, 11)
            y = k.rng.uniform(-4, 4)
            ht = k.rng.uniform(5.3, 12)
            if j == 0 and d % 3 == 0:
                ht = 15.4
            r = ht * k.rng.uniform(0.29, 0.47)
            pole(art, at(x, y, -0.61), 0.29, 0.21, ht * 0.59, 0x63583E, 6)
            crown(art, at(x, y, ht * 0.23), r, ht * 0.84, k.rng.choice([0x446843, 0x6B8147, 0x819B58, 0x39604F]), 7)
            oval(art, at, x - 1, y + 1, -0.17, r * 1.25, r * 0.94, 0x677241, 9)
            if not j:
                crown(art, at(x - 0.61 * r, y + 0.36 * r, ht * 0.22), r * 0.69, ht * 0.57, 0x647C49, 6)
    # Keep the existing visitor cut-outs at a natural distance and out of
    # the fenced habitat, apron, garden paths and aircraft enclosure.
    for d in (
        82,
        176,
        295,
        551,
        877,
        1432,
        3721,
        4220,
        4751,
        4889,
        4940,
        4959,
        5180,
        5970,
        6830,
        7552,
        7901,
        8400,
        10489,
        11889,
        12297,
        12810,
    ):
        for i in range(4):
            v = (width(d) + k.rng.uniform(19, 36)) * (-1 if i % 3 else 1)
            at, _ = site(k, d + k.rng.uniform(1, 31), v)
            w = (1.95, 0.74, 2.35, 1.18)[i]
            height = (1.93, 1.89, 1.55, 1.89)[i]
            picture(
                visitors,
                [at(0, w, -0.19), at(0, -w, -0.19), at(0, -w, height), at(0, w, height)],
                ((i / 4 + 0.001, 0), ((i + 1) / 4 - 0.001, 0), ((i + 1) / 4 - 0.001, 1), (i / 4 + 0.001, 1)),
            )
    for d in [145, 485, 4952, 5039, 9104, 9514, 9564, 10119, 12652]:
        for side in [-1, 1]:
            # Short, scattered flowers along the grass fringe. Leave the
            # long views over the meadow and towards the terminal open.
            for n in range(19):
                s = d + k.rng.uniform(-16, 37)
                at, _ = site(k, s, side * (width(s) + k.rng.uniform(0.77, 4.2)))
                c = k.rng.choice((WHITE, 0xA36CC8, 0xD9514C, 0xF8C451))
                for _ in range(5):
                    x = k.rng.uniform(-0.48, 0.48)
                    z = k.rng.uniform(0.29, 0.74)
                    face(art, [at(x - 0.024, 0, -0.44), at(x + 0.028, 0, -0.44), at(x + 0.19, 0, z)], 0x638039)
                    face(art, [at(x + 0.19, v, z + a) for v, a in ((0, -0.063), (-0.092, 0.06), (0.092, 0.08))], c)
    for d in range(575, 12611, 557):
        if 2200 < d < 2900:
            continue
        at, h = site(k, d, width(d) + 2.41)
        box(art, at(0, 0, -0.38), (0.14, 1.68, 1.18), h, INK)
        picture(
            sign,
            [at(-0.094, v, z) for v, z in ((0.8, 0.03), (-0.8, 0.03), (-0.8, 0.78), (0.8, 0.78))],
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )


def scenery(k):
    visitors = pictured(k, "FieldVisitors")
    grass = pictured(k, "SkylarkGrass")
    garden = pictured(k, "AllmendeBeds")
    rim = pictured(k, "BerlinHorizon")
    sign = pictured(k, "AirfieldSigns")
    art = Painted(k)
    runway(k, art)
    terminal(k, art)
    skyline(k, Painted(k, "peaks"))
    habitat(k, art)
    pavilion(k, art)
    plots(k, art, garden)
    aircraft(k, art)
    borders(k, art, grass, visitors, sign)
    # Extend the existing horizon strip above the maximum upward pitch,
    # repeating only the last row of blue rather than stretching the clouds.
    for j in range(64):
        a = j * math.tau / 64
        b = (j + 1) * math.tau / 64
        u = j % 16 / 16
        v = u + 1 / 16
        if j // 16 % 2:
            u, v = 1 - u, 1 - v

        def point(t, z):
            return 1300 + 6200 * math.cos(t), 800 + 6100 * math.sin(t), z

        for bottom, top, lo, hi in [(-580, 4000, 0, 1), (4000, 8900, 1, 1)]:
            picture(
                rim,
                (point(a, bottom), point(b, bottom), point(b, top), point(a, top)),
                ((u, lo), (v, lo), (v, hi), (u, hi)),
            )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 4.6,
    "terrain": {"sea": False},
    "land": {"mid": 0x898966},
    "sky": [0xBED3DF, 0xA6C8E1, 0x8AB4D7, 0x619BCC, 0x4F83B6],
    "haze": 0xB9C9D2,
    "light": [0xFFF1D4, 1.40],
    "fill": [0xC9DDE6, 0x958E7F],
    "sun_altitude": 0.65,
    "sun_azimuth": -0.81,
}
