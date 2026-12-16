"""Cactus Forest Drive, a closed sunrise ride through the Sonoran bajada."""

import bisect
import math
from itertools import pairwise

from iten_landmarks import picture, pictured
from saguaro_plants import forest
from saguaro_sites import stops
from worldkit import Painted, lin, smooth

LAP = 10747.916666666666
PROFILE = (
    (0, 902),
    (520, 913),
    (1210, 934),
    (1650, 919),
    (2010, 925),
    (2300, 903),
    (2680, 890),
    (2940, 909),
    (3330, 929),
    (3650, 917),
    (4050, 945),
    (4510, 932),
    (4810, 951),
    (5250, 929),
    (5740, 948),
    (6200, 924),
    (6730, 936),
    (7000, 925),
    (7320, 917),
    (7900, 927),
    (8450, 946),
    (8910, 931),
    (9320, 950),
    (9740, 936),
    (10200, 913),
) + ((LAP, 902),)
STREETS = (
    (0, 0),
    (215, 3),
    (460, -22),
    (700, 35),
    (878, -3),
    (1050, 77),
    (1320, 106),
    (1510, 45),
    (1730, 97),
    (1810, 260),
    (2000, 390),
    (2070, 610),
    (2000, 815),
    (2080, 1010),
    (1910, 1230),
    (1700, 1290),
    (1470, 1420),
    (1270, 1360),
    (1070, 1510),
    (820, 1510),
    (570, 1380),
    (340, 1390),
    (100, 1230),
    (-180, 1180),
    (-295, 1000),
    (-510, 870),
    (-570, 660),
    (-465, 440),
    (-505, 230),
    (-365, 125),
    (-180, 80),
)


def spline(i, t):
    a, b, c, d = [STREETS[(i + j) % len(STREETS)] for j in (-1, 0, 1, 2)]
    return tuple(
        0.5
        * (
            2 * b[n]
            + (-a[n] + c[n]) * t
            + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t
            + (-a[n] + 3 * b[n] - 3 * c[n] + d[n]) * t**3
        )
        for n in (0, 1)
    )


RAW = [spline(i, j / 40) for i in range(len(STREETS)) for j in range(40)] + [STREETS[0]]
CHAIN = [0.0]
for a, b in pairwise(RAW):
    CHAIN.append(CHAIN[-1] + math.dist(a, b))
SCALE = LAP / CHAIN[-1]


def height(d):
    d %= LAP
    for (a, z), (b, y) in pairwise(PROFILE):
        if d <= b:
            return z + (y - z) * smooth(a, b, d)


def centre(d):
    s = (d % LAP) / SCALE
    i = min(len(RAW) - 2, bisect.bisect_right(CHAIN, s) - 1)
    a, b = RAW[i : i + 2]
    f = (s - CHAIN[i]) / (CHAIN[i + 1] - CHAIN[i])
    return tuple((a[n] + (b[n] - a[n]) * f) * SCALE for n in (0, 1))


def heading(d):
    a, b = centre(d - 0.5), centre(d + 0.5)
    return math.atan2(b[1] - a[1], b[0] - a[0])


def pos(d, v=0, up=0):
    x, y = centre(d)
    h = heading(d)
    return x - v * math.sin(h), y + v * math.cos(h), height(d) + up


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, z = pos(d)
        h = heading(d)
        diff = heading(d + 0.5) - heading(d - 0.5)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": math.atan2(math.sin(diff), math.cos(diff)),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
    return (
        rows,
        stages,
        length,
        sum((s["to"] - s["from"]) * s["level"] for s in stages) / length,
        0.04,
    )


def width(d):
    return 2.72 + 0.10 * math.sin(d / 53) + 0.028 * math.sin(d * 1.36)


def road(r, st, length, col, bc):
    lane = bc.Builder("ForestDrivePavement", "terrain")
    lane.colours = []
    lane.uvs = []
    for d in range(0, int(LAP), 3):
        e = min(LAP, d + 3)
        edges = [(t, side * width(t)) for t, side in ((d, -1), (e, -1), (e, 1), (d, 1))]
        picture(
            lane,
            [pos(t, v, 0.10) for t, v in edges],
            [(v / 4, t / 4) for t, v in edges],
        )
    lane.build(col)


def land(r, col, theme, bc):
    sand = bc.Builder("SonoranBajada", "terrain")
    sand.colours = []
    sand.uvs = []

    def ground(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        s = r.s[i]
        # A nearest sample alone leaves four-metre steps under the plants.
        forward = (x - s["x"]) * math.cos(s["h"]) + (y - s["y"]) * math.sin(s["h"])
        d = (s["d"] + forward) % LAP
        z = height(d) + 0.012
        relief = (
            math.sin(x / 143 - y / 102) * 9
            + math.cos(y / 86 + x / 194) * 6
            + math.sin(y / 20 + x / 33) * 2.2
        )
        wash = math.exp(-(((d - 2692) / 14) ** 2)) * (1 - smooth(50, 120, dist))
        z += (914 - z) * smooth(36, 114, dist)
        return z + smooth(12, 90, dist) * relief - 2.25 * wash

    def patch(corners, drop, base=None):
        sand.quad(*[(x, y, ground(x, y) - drop) for x, y in corners])
        for x, y in corners:
            sand.uvs.append((x / 4.7, y / 4.7))
            n = (
                math.sin(x / 44 + y / 53)
                + math.cos(x / 27 - y / 34)
                + 0.38 * math.sin(y / 7 - x / 6)
            )
            sand.colours.append(
                lin(
                    base
                    or (0xD0854D if n > 0.5 else 0xC59659 if n < -0.4 else 0xA4683E)
                )
            )

    xs = [s["x"] for s in r.s]
    ys = [s["y"] for s in r.s]
    ox, oy = int(min(xs)) - 300, int(min(ys)) - 300
    for x in range(ox, int(max(xs)) + 320, 28):
        for y in range(oy, int(max(ys)) + 320, 28):
            patch(
                [(x + u, y + v) for u, v in ((0, 0), (28, 0), (28, 28), (0, 28))], 1.65
            )
    for d in range(0, int(LAP), 4):
        e = min(LAP, d + 4)
        for a, b in ((-28, -11), (-11, -3.5), (-3.5, 3.5), (3.5, 11), (11, 28)):
            light = (
                0xEDC18B
                if 2664 < d < 2720
                else 0xCE9464
                if abs(a) == 3.5 and b == 3.5
                else None
            )
            patch(
                [pos(t, v)[:2] for t, v in ((d, a), (e, a), (e, b), (d, b))], 0, light
            )
    sand.build(col)

    def planted(x, y):
        _, _, distance = r.tree.find((x, y, 0))
        if distance < 25:
            return ground(x, y)
        # Root the outer belt in the sampled valley floor instead of its theoretical height.
        x0 = x - (x - ox) % 28
        y0 = y - (y - oy) % 28
        f = (x - x0) / 28
        g = (y - y0) / 28
        low = (1 - f) * ground(x0, y0) + f * ground(x0 + 28, y0)
        high = (1 - f) * ground(x0, y0 + 28) + f * ground(x0 + 28, y0 + 28)
        return (1 - g) * low + g * high - 1.65

    return None, planted


def mountains(k):
    mesh = pictured(k, "RinconMountains")
    xs = [s["x"] for s in k.s]
    ys = [s["y"] for s in k.s]
    cx = (min(xs) + max(xs)) / 2
    cy = (min(ys) + max(ys)) / 2
    # Distant Mica shoulder and isolated Rincon summit above a ragged foothill line.
    for layer, colours in enumerate(
        (
            (0xCE9474, 0xA87568, 0x925356, 0x514466),
            (0xBC8C80, 0x915F6A, 0x695678, 0x434E77),
            (0xC89E90, 0x9D7881, 0x7A7A9A, 0x576295),
        )
    ):
        previous = None
        for i in range(385):
            a = math.tau * i / 384
            p = a + 0.69 * layer
            peak = (
                173
                + 132 * layer
                + 116 * math.cos(2 * p - 0.5) ** 2
                + 30 * math.sin(p * 14)
                + 24 * math.sin(35 * p)
                + 16 * math.sin(69 * p)
                + 12 * math.cos(128 * p)
            )
            peak += (85 + 42 * layer) * max(0, math.cos(5 * p)) ** 7
            ridge = []
            for j, h in enumerate((-0.82, 0.23, 0.61, 1)):
                distance = (
                    2650
                    + 1020 * layer
                    + j * 226
                    + 105 * math.sin(5 * p)
                    + math.cos(p * 17 + j * 0.7) * 82
                    + math.cos(56 * p) * 21
                )
                ridge.append(
                    (
                        cx + distance * math.cos(a),
                        cy + distance * math.sin(a),
                        853 + h * peak,
                    )
                )
            if previous:
                for j in range(3):
                    sun = 0.5 + 0.5 * math.sin(
                        p * 29 + j * 0.5 + 0.65 * math.sin(p * 63)
                    )

                    def shade(t, colours=colours, sun=sun):
                        base = lin(colours[t])
                        return tuple(
                            v * w
                            for v, w in zip(
                                base[:3],
                                (
                                    0.73 + 0.76 * sun,
                                    0.72 + 0.48 * sun,
                                    0.86 + 0.23 * sun,
                                ),
                            )
                        ) + (1,)

                    picture(
                        mesh,
                        (previous[j], ridge[j], ridge[j + 1], previous[j + 1]),
                        ((0, 0),) * 4,
                    )
                    mesh.colours[-4:] = [shade(j)] * 2 + [shade(j + 1)] * 2
            previous = ridge


def scenery(k):
    mountains(k)
    art = Painted(k)
    forest(k, art)
    stops(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 2.72,
    "chunks": {"Land": 1},
    "land": {"mid": 0xAD754E},
    "sky": [0xFFBD65, 0xFC8C62, 0xD4798D, 0x748EC9, 0x23569D],
    "light": [0xFFDB9F, 2.1],
    "haze": 0xE99E7B,
    "fill": [0xFDDFED, 0xCAA66B],
    "sun_altitude": 0.12,
    "sun_azimuth": -0.56,
    "sun_radius": 130,
}
