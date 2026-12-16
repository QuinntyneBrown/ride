"""Russian Hill blocks, Powell–Hyde rails and eight Lombard switchbacks."""

import itertools
import math

from iten_landmarks import picture
from sfhills_bay import city_coordinates, waterfront
from sfhills_blocks import (
    IRON,
    ROAD,
    SHADOW,
    STONE,
    Blocks,
    lombard,
    parked_car,
    power_line,
    street_lamp,
    tree,
)
from worldkit import lin, smooth

PROFILE = (
    (0, 28),
    (180, 32),
    (260, 32),
    (400, 42),
    (500, 42),
    (795, 57),
    (867, 57),
    (1210, 69),
    (1260, 69),
    (1460, 57),
    (1550, 57),
    (1830, 42),
    (1995, 42),
    (2240, 54),
    (2300, 54),
    (2630, 65),
    (2740, 65),
    (2860, 102.8),
    (2930, 102.8),
    (3290, 79),
    (3380, 79),
    (3830, 53),
    (3910, 53),
    (4190, 85),
    (4250, 85),
    (4610, 54),
    (4690, 54),
    (5150, 71),
    (5220, 71),
    (5560, 51),
    (5680, 51),
    (6090, 70),
    (6140, 70),
    (6490, 88),
    (6540, 88),
    (6960, 65),
    (7080, 65),
    (7480, 53),
    (7580, 53),
    (7925, 62),
    (8010, 62),
    (8350, 75),
    (8400, 75),
    (8780, 45),
    (8900, 44),
)
FLATS = (
    218,
    457,
    831,
    1233,
    1574,
    1935,
    2272,
    2690,
    2900,
    3340,
    3870,
    4212,
    4650,
    5180,
    5623,
    6120,
    6510,
    7020,
    7530,
    7962,
    8375,
)
TURNS = (
    (457, 1),
    (1233, -1),
    (1935, -1),
    (2690, 1),
    (3340, 1),
    (4212, -1),
    (5180, -1),
    (6120, 1),
    (7530, 1),
    (8375, -1),
)
CROOKED_START = 6536.0
CROOKED_END = 6970.0


def elevation(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, h), (b, v) in itertools.pairwise(PROFILE):
        if d <= b:
            return h + (v - h) * (d - a) / (b - a)
    return PROFILE[-1][1]


def direction(d):
    angle = 0.14
    for station, sense in TURNS:
        angle += sense * math.pi / 2 * smooth(station - 16, station + 16, d)
    if CROOKED_START < d < CROOKED_END:
        f = (d - CROOKED_START) / (CROOKED_END - CROOKED_START)
        angle += (
            math.radians(67)
            * math.tanh(1.95 * math.sin(f * 8 * math.pi))
            * min(1, f * 28, (1 - f) * 28)
        )
    return angle


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = -bc.LEAD_IN * math.cos(0.14)
    y = -bc.LEAD_IN * math.sin(0.14)
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        if i:
            h = direction(d - bc.STEP / 2)
            x += bc.STEP * math.cos(h)
            y += bc.STEP * math.sin(h)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": direction(d),
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
                "k": direction(d + 0.5) - direction(d - 0.5),
            }
        )
    return (
        rows,
        stages,
        length,
        sum((s["to"] - s["from"]) * s["level"] for s in stages) / length,
        1,
    )


def road(r, st, length, col, bc):
    def surface(name):
        m = bc.Builder(name, "terrain")
        m.colours = []
        m.uvs = []
        return m

    street, concrete, brick = (
        surface("HillAsphalt"),
        surface("FilbertConcrete"),
        surface("LombardBrick"),
    )
    paint = bc.Builder("CityStreetPaint", "terrain")
    paint.colours = []
    lin(0x484849)
    grey = lin(0xA3A095)
    white = lin(0xDFE0D4)
    yellow = lin(0xCCAF54)

    def strip(m, i, lo, hi, z):
        pts = [r.at(j, v, z) for j, v in ((i, lo), (i + 1, lo), (i + 1, hi), (i, hi))]
        picture(
            m,
            pts,
            [
                (r.s[j]["d"] / 3, v / 3)
                for j, v in ((i, lo), (i + 1, lo), (i + 1, hi), (i, hi))
            ],
        )

    def band(i, lo, hi, z, c):
        pts = [r.at(j, v, z) for j, v in ((i, lo), (i + 1, lo), (i + 1, hi), (i, hi))]
        paint.quad(*pts)
        paint.colours.extend([c] * 4)

    for i in range(len(r.s) - 1):
        d = r.s[i]["d"]
        crooked = CROOKED_START <= d <= CROOKED_END
        half = 3.55 if crooked else 6.15
        m = brick if crooked else concrete if 2740 <= d <= 2860 else street
        strip(m, i, -half, half, 0.1)
        nearest = min(abs(d - x) for x in FLATS)
        filbert = 2740 <= d <= 2860
        for side in (-1, 1):
            curb = side * half
            shoulder = curb + side * (0.48 if crooked else 2.39)
            if nearest > 6 or crooked:
                shade = grey if i % 5 else lin(0xB0AC9D)
                band(i, *sorted((curb, shoulder)), 0.22, shade)
                band(
                    i,
                    *sorted((curb, curb + side * 0.2)),
                    0.236,
                    lin(0xB84C46) if nearest < 17 else white,
                )
                for edge in (curb, shoulder):
                    a, b = (i, i + 1) if (side < 0) == (edge == curb) else (i + 1, i)
                    foot = 0.087 if edge == curb else -3.8
                    paint.quad(
                        r.at(a, edge, foot),
                        r.at(b, edge, foot),
                        r.at(b, edge, 0.224),
                        r.at(a, edge, 0.224),
                    )
                    paint.colours.extend([grey] * 4)
        if not crooked and not filbert and nearest > 11 and not 1040 < d < 1610:
            band(i, -0.14, -0.045, 0.126, yellow)
            band(i, 0.045, 0.14, 0.126, yellow)
        if not crooked and 8 < nearest <= 12:
            for j in range(-5, 6):
                band(i, j - 0.24, j + 0.24, 0.129, white)
        if 1040 < d < 1610:
            for lane in (-2.8, 2.8):
                band(i, lane - 1.06, lane + 1.06, 0.116, lin(0x8E8984))
                for e in (-0.535, 0.535):
                    band(i, lane + e - 0.096, lane + e + 0.096, 0.122, SHADOW)
                    band(i, lane + e - 0.046, lane + e + 0.046, 0.129, lin(0xD6D5CF))
                band(i, lane - 0.17, lane + 0.17, 0.121, lin(0xA9A39C))
                band(i, lane - 0.055, lane + 0.055, 0.134, lin(0x222428))
    for m in (street, concrete, brick, paint):
        m.build(col)


def land(r, col, theme, bc):
    m = bc.Builder("CityFoundations", "terrain")
    m.colours = []

    def height(x, y):
        _, j, dist = r.tree.find((x, y, 0))
        return r.s[j]["z"] - 0.25 - 1.6 * smooth(7, 35, dist)

    # One continuous ground surface, including between adjacent arms of the crooked street.
    # A ribbon per road arm can throw a strip of uphill ground across the downhill lane.
    samples = r.s
    points = {}
    for p in samples[::4]:
        ix, iy = math.floor(p["x"] / 8), math.floor(p["y"] / 8)
        for xx in range(ix - 8, ix + 9):
            for yy in range(iy - 8, iy + 9):
                points[(xx, yy)] = None
    vertices = {}
    for xx, yy in points:
        x, y = xx * 8, yy * 8
        near = r.tree.find_n((x, y, 0), 9)
        z = min(samples[i]["z"] for _, i, _ in near) - 2.85
        u, v = city_coordinates(x, y)
        if 3920 < u < 4170 and v > 810:
            z = min(z, 71 - (v - 810) * 0.27)
        if 1690 < u < 1960 and v > 910:
            z = min(z, 81 - (v - 910) * 0.24)
        vertices[(xx, yy)] = m.v((x, y, z))
    for xx, yy in points:
        cell = ((xx, yy), (xx + 1, yy), (xx + 1, yy + 1), (xx, yy + 1))
        if all(c in vertices for c in cell):
            m.faces.append(tuple(vertices[c] for c in cell))
            m.colours.extend([lin(0x888D78)] * 4)
    return m.build(col), height


def scenery(k):
    b = Blocks(k)
    art = b.art
    for i, d in enumerate(range(-32, 8960, 11)):
        near = min(abs(d - f) for f in FLATS)
        if (
            near < 17
            or 4180 < d < 4270
            or 8313 < d < 8434
            or 6520 < d < 6990
            or 2735 < d < 2869
        ):
            continue
        for sign in (-1, 1):
            if (
                (sign == -1 and 36 < d < 207)
                or (sign == 1 and 71 < d < 178)
                or (1373 < d < 1417)
            ):
                continue
            f = b.site(d, sign * 10.1).shift(0, 0, 0, 0 if sign == 1 else math.pi)
            if k.road.tree.find((*f(0, 4)[:2], 0))[2] < 12.1:
                continue
            b.lot(
                f,
                k.rng.uniform(10.38, 10.84),
                k.rng.uniform(8.1, 13.6),
                (i + sign) % 4,
                near < 29,
            )
        if 1260 < d < 1490:
            continue
        if i % 4 == 0 and not 68 < d < 174:
            street_lamp(art, b.site(d, 6.76))
        if i % 4 == 1 and not 39 < d < 205:
            tree(art, b.site(d, -7.43), 1.23, False)
        if i % 3 == 1:
            sign = 1 if i % 2 else -1
            if d < 190 and sign > 0:
                continue
            f = b.site(d, sign * 4.82).shift(0, 0, 0, math.pi if sign > 0 else 0)
            parked_car(
                art, f, i, False, -sign * 0.25 * (elevation(d + 2) - elevation(d - 2))
            )
    for start, stop in (
        (29, 212),
        (258, 439),
        (841, 1218),
        (1574, 1910),
        (1955, 2240),
        (3400, 3820),
        (5300, 5560),
        (6230, 6455),
        (7150, 7460),
        (7680, 7920),
        (8470, 8900),
    ):
        power_line(art, [b.site(d, -6.58) for d in range(start, stop, 37)])
    for n, d in enumerate(FLATS):
        f = b.site(d)
        if d not in (4212, 8375):
            for side in (-1, 1):
                art.box(f(0, side * 30, -3.5), (12, 48, 3.57), f.yaw, ROAD)
            p = f.shift(-6.82, -6.57, 0, -math.pi / 2)
            b.street_name(
                p, 0 if abs(d - 2820) < 160 else 1 if abs(d - 6700) < 380 else 4 + n % 2
            )
            for off, r, c in ((0.077, 0.46, STONE), (0.088, 0.416, lin(0xB83432))):
                art.face(
                    [
                        p(
                            r * math.cos(0.3927 + j * math.pi / 4),
                            -off,
                            2.27 + r * math.sin(0.3927 + j * math.pi / 4),
                        )
                        for j in range(8)
                    ],
                    (c,) * 8,
                )
            b.label(p.shift(0, -0.092, 2.15), 7, 0.65, 0.24)
        disc = f(1.6, 1.35, 0.137)
        art.tube(disc, 0.39, 0.39, 0.011, IRON, IRON, 18, IRON)
    # Close side streets behind the park and tower with a second row of roofs.
    for d, start, stop in (
        (98, 28, 173),
        (1392, 1355, 1430),
        (4188, 4146, 4220),
        (8350, 8297, 8372),
    ):
        for sign in (-1, 1):
            if sign < 0 and d == 98:
                continue
            for j, a in enumerate(range(start, stop, 12)):
                if a > stop - 16 and d > 4100:
                    continue
                p = b.site(a, 25 * sign).shift(0, 0, -0.3, (0 if sign > 0 else math.pi))
                b.lot(p, 11.94, 8 + (j * 5) % 8, j % 4, True)
    for d in (1382, 1393, 1404):
        b.lot(b.site(d, 12.51), 10.36, 10.88 + d % 4, d % 4, True)
    for d in (83, 95, 107):
        b.lot(
            b.site(d, 11.7 if d != 107 else 14.7),
            11.67,
            8.7 if d == 107 else 10.54,
            d % 3,
            True,
        )
    b.painted_row()
    b.powell()
    b.filbert()
    lombard(b)
    waterfront(b)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": True},
    "road_half_width": 6.15,
    "land": {"mid": 0x9D9E89},
    "haze": 0xE1D5C6,
    "sky": [0xF9DABC, 0xD8DEDE, 0x8ABCCE, 0x5F96B9, 0x4478A3],
    "light": [0xFFE0B8, 1.81],
    "fill": [0xCBDBE7, 0xB2AFA3],
    "sun_altitude": 0.51,
    "sun_azimuth": -2.05,
}
