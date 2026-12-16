"""Two 4.225 km circuits between Sea Point's Atlantic promenade and the inland return."""

import itertools
import math

from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin, smooth

LAP = 4225.0
RADIUS = 56.0
STRAIGHT = (LAP - 2 * math.pi * RADIUS) / 2
PROFILE = ((0, 5), (680, 4.2), (1130, 4.8), (1940, 5.2), (2250, 7.5), (3020, 9.2), (3645, 7.4), (LAP, 5))


def elevation(d):
    q = d % LAP
    for (a, z), (b, w) in itertools.pairwise(PROFILE):
        if q <= b:
            return z + (w - z) * smooth(a, b, q)


def centre(d):
    q = d % LAP
    if q < STRAIGHT:
        return q, 0, 0
    q -= STRAIGHT
    if q < math.pi * RADIUS:
        a = q / RADIUS
        return STRAIGHT + RADIUS * math.sin(a), RADIUS * (math.cos(a) - 1), -a
    q -= math.pi * RADIUS
    if q < STRAIGHT:
        return STRAIGHT - q, -2 * RADIUS, -math.pi
    a = math.pi + (q - STRAIGHT) / RADIUS
    return RADIUS * math.sin(a), RADIUS * (math.cos(a) - 1), -a


def pos(d, side=0, up=0):
    x, y, h = centre(d)
    return x - side * math.sin(h), y + side * math.cos(h), elevation(d) + up


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, h = centre(d)
        dh = centre(d + 0.5)[2] - centre(d - 0.5)[2]
        rows.append(
            {
                "x": x,
                "y": y,
                "h": h,
                "d": d,
                "z": elevation(d),
                "k": math.atan2(math.sin(dh), math.cos(dh)),
                "g": 100 * (elevation(d + 1) - elevation(d)),
            }
        )
    return rows, st, length, sum((s["to"] - s["from"]) * s["level"] for s in st) / length, 1


def road(r, st, length, col, bc):
    path = bc.Builder("BeachRoad", "terrain")
    path.colours = []
    path.uvs = []
    stripes = bc.Builder("BeachRoadPaint", "terrain")
    stripes.colours = []
    for i in range(math.ceil(LAP / 2)):
        a = i * 2
        b = min(LAP, a + 2)
        p = [(d, v) for d, v in ((a, -4.7), (b, -4.7), (b, 4.7), (a, 4.7))]
        picture(path, [pos(d, v, 0.12) for d, v in p], [(d / 5, v / 5) for d, v in p])
        for v in (-4.2, 0, 4.2):
            if v == 0 and i % 5 > 1:
                continue
            pts = [pos(d, u, 0.15) for d, u in ((a, v - 0.06), (b, v - 0.06), (b, v + 0.06), (a, v + 0.06))]
            stripes.quad(*pts)
            stripes.colours.extend([lin(0xEDE9D7 if v == 0 else 0xDCB556)] * 4)
    path.build(col)
    stripes.build(col)


def inset(x):
    # The public path skirts both baths. Three Anchor Bay cuts back into the lawn.
    return (
        8 * smooth(617, 673, x) * (1 - smooth(748, 818, x))
        + 8 * smooth(995, 1070, x) * (1 - smooth(1181, 1250, x))
        + 6 * math.exp(-(((x - 1575) / 56) ** 2))
    )


def edge(x):
    return 23.5 - inset(x)


def shore(x):
    return (
        edge(x)
        + 11
        + 3 * math.sin(x / 53)
        + 1.5 * math.sin(x / 13)
        + 17 * smooth(1530, 1570, x) * (1 - smooth(1590, 1622, x))
    )


def road_height(x):
    return elevation(max(0, min(STRAIGHT, x)))


def land(r, col, theme, bc):
    ground = bc.Builder("AtlanticSeaboard", "terrain")
    ground.colours = []

    def level(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        base = r.s[i]["z"] - 0.15
        uphill = smooth(130, 475, -y)
        if y > edge(x):
            # A narrow strand below a near-vertical promenade retaining wall.
            low = 0.98 if 1530 < x < 1620 else 1.8
            return (
                base
                + (low - base) * smooth(edge(x), edge(x) + 1.25, y)
                - (low + 1.3) * smooth(edge(x) + 1.25, shore(x) + 4, y)
            )
        return base + (34 + 5 * math.sin(0.022 * x) + 4 * math.sin(0.09 * x)) * uphill

    last = None
    for x in range(-164, 2181, 4):
        e = edge(x)
        w = shore(x)
        row = []
        sand = 1529 < x < 1622
        for y, c in (
            (-475, 0x607D52),
            (-364, 0x708C54),
            (-295, 0x769251),
            (-210, 0x6A8957),
            (-160, 0x89A25A),
            (-130, 0xA3AE6A),
            (-118, 0xAEC16E),
            (-116, 0x8B8D71),
            (-107, 0x898A74),
            (-102, 0x91A75F),
            (-83, 0x73935D),
            (-44, 0x889960),
            (-12, 0x798B55),
            (-6, 0x9FA765),
            (-4, 0x737261),
            (4, 0x807A65),
            (5, 0x9BA364),
            (7, 0x8CAD46),
            (e - 5.7, 0xB1CD69),
            (e, 0x889849),
            (e + 1.25, 0xFCDEAC if sand else 0x605A4B),
            (w, 0xDBB98C if sand else 0x79766D),
            (w + 6, 0x478E8E),
        ):
            row.append(((x, y, level(x, y)), lin(c)))
        if last:
            for j in range(len(row) - 1):
                corners = (last[j], row[j], row[j + 1], last[j + 1])
                ground.quad(*(p for p, c in corners))
                ground.colours.extend(c for p, c in corners)
        last = row
    return ground.build(col), level


# All seaside heights here are measured from Atlantic mean water, not the changing road.
chalk, ivory, rail, gunmetal, glass, ink, timber, brick, red, green, blue, gold = map(
    lin,
    (
        0xFCF7E6,
        0xE8D7B6,
        0x9EB2B8,
        0x465460,
        0x406278,
        0x202F35,
        0x975836,
        0xC98462,
        0xDB3628,
        0x438B48,
        0x0082B4,
        0xFFB318,
    ),
)


def terrace(art, x0, x1, y0, y1, z, depth, tint):
    art.box(((x0 + x1) / 2, (y0 + y1) / 2, z - depth), (x1 - x0, y1 - y0, depth), 0, tint)


def railings(art, a, b, n, base=0, height=1.02):
    for i in range(n + 1):
        p = tuple(s + (t - s) * i / n for s, t in zip(a, b, strict=True))
        art.box(p, (0.085, 0.085, height), 0, gunmetal)
    for h in (base + height * 0.52, height):
        beam(art, (*a[:2], a[2] + h), (*b[:2], b[2] + h), 0.065, rail)


def coast(k, art):
    rng = k.rng
    rock = pictured(k, "TidalRock")
    ocean = pictured(k, "CapeAtlantic")
    # A fixed offshore UV scale keeps breaking water flowing along the ledges.
    for x, y in (
        (92, 297),
        (194, 234),
        (642, 148),
        (847, 204),
        (1094, 186),
        (1301, 147),
        (1424, 356),
        (1548, 178),
        (1630, 233),
        (1905, 165),
    ):
        art.box((x, y, -0.35), (11, 3, 1.49), 0.26, ivory)
        art.box((x + 1, y, 1.12), (4, 2, 0.85), 0.26, glass)
        beam(art, (x, y, 1), (x, y, 15), 0.126, rail)
        art.face(((x + 0.13, y, 2), (x + 5, y + 1.62, 2.4), (x + 0.13, y, 14)), (chalk,) * 3)
        art.face(((x - 0.13, y, 2.4), (x - 4, y - 1, 2), (x - 0.13, y, 10)), (ivory,) * 3)
    for i in range(-144, 2176, 8):
        strip = [(i, 0), (i + 8, 0), (i + 8, 2400), (i, 2400)]
        picture(ocean, [(x, edge(x) + 4 + dy, -0.15) for x, dy in strip], [(x, dy) for x, dy in strip])

    def slab(x, y, a, b, z):
        top = []
        foot = []
        tilt = rng.uniform(-0.42, 0.28)
        for n in range(6):
            angle = (n + rng.uniform(-0.18, 0.18)) * math.pi / 3
            u = a * math.cos(angle)
            v = b * math.sin(angle) + 0.24 * u
            foot.append((x + u, y + v, -1.1))
            top.append((x + u * 0.79, y + 0.74 * v, z + tilt * u / a + rng.uniform(-0.15, 0.15)))
        for n in range(6):
            p = n - 1
            picture(rock, (foot[p], foot[n], top[n], top[p]), ((0, 0), (1, 0), (1, 1), (0, 1)))
        for n in (1, 3):
            picture(rock, (top[0], top[n], top[n + 1], top[n + 2]), ((0, 0), (1, 0), (1, 1), (0, 1)))
        if 648 < x < 775:
            # Pale seams crossing fractured shelves and rafts of stranded kelp.
            beam(art, top[0], top[3], 0.075, ivory)
            for j in range(3):
                art.box(
                    (x + rng.uniform(-3, 3), y + 3 + j * 0.29, -0.19),
                    (1.9, 0.35, 0.17),
                    rng.uniform(-0.6, 0.6),
                    lin(0x5B571E),
                )

    for x in range(-76, 2050, 4):
        if 1072 <= x <= 1182 or 1537 < x < 1614:
            continue
        for j in range(2):
            y = shore(x) + j * 5
            if 675 < x < 751:
                y = 41 + j * 4
            slab(x + rng.uniform(-2, 2), y, rng.uniform(2.8, 5.3), rng.uniform(2.1, 4), rng.uniform(0.44, 2.28))
    # Saunders' angular tidal pool. Two walls meet at the point, open to a narrow channel.
    ring = [(690, 19), (716, 18), (727, 23), (732, 32), (716, 38), (698, 36), (685, 28)]
    for i, (x, y) in enumerate(ring):
        u, v = ring[i - 1]
        art.face(((706, 27, 1.98), (u, v, 1.98), (x, y, 1.98)), (lin(0x3AD4BB), lin(0x0B807D), lin(0x119CA0)))
        beam(art, (u, v, 1.55), (x, y, 1.55), 1.38, lin(0xB5A381))
        beam(art, (u, v, 2.24), (x, y, 2.24), 0.46, ivory)
    for x in (680, 736):
        for j in range(8):
            slab(x + rng.uniform(-4, 4), 18 + j * 2.9, 6, 3.6, rng.uniform(2.3, 4.7))
    for j in range(8):
        terrace(art, 697, 701, 16 + j * 0.42, 16.42 + j * 0.42, 4 - j * 0.26, 2.7, ivory)
    for x in (697, 701):
        railings(art, (x, 16, 4), (x, 19.36, 1.92), 3)
    for i in range(35):
        art.box(
            (rng.uniform(695, 720), rng.uniform(21, 33), 1.99),
            (rng.uniform(0.3, 3), 0.054, 0.015),
            0.08,
            lin(0x9DE9C9),
        )


def promenade(k, art):
    people = pictured(k, "SeaPointFamilies")
    palms = pictured(k, "CapePalms")
    # Two lines of palm trunks bracket the mountain views and lighthouse reserve.
    for i, y, up in (
        (353, -130, 7),
        (405, -131, 11),
        (938, -132, 8),
        (990, -139, 6),
        (1045, -127, 10),
        (1636, -121, 9),
        (1766, -132, 8),
        (1971, 15, 10),
        (1999, -4, 9),
        (2007, 10, 7),
        (2008, -17, 12),
        (2019, -10, 8),
    ):
        z = k.height_at(i, y)
        picture(
            palms,
            [
                (i + 0.62 * a, y + a, z - 0.14 + b)
                for a, b in ((-up * 0.34, 0), (up * 0.34, 0), (up * 0.34, up), (-up * 0.34, up))
            ],
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )
    for i in range(-40, 2024, 4):
        v = edge(i)
        z = road_height(i)
        u = edge(i + 4)
        h = road_height(i + 4)

        # Distinct cycle edge, brick band, concrete flags with expansion joints and parapet.
        def paving(lo, hi, up, tint, x=i, z0=z, y0=v, y1=u, end=i + 4, z1=h):
            art.face(
                (
                    (x, y0 + lo, z0 + up),
                    (end, y1 + lo, z1 + up),
                    (end, y1 + hi, z1 + up),
                    (x, y0 + hi, z0 + up),
                ),
                (tint,) * 4,
            )

        for a, b, c in (
            (-6.5, -5.9, brick),
            (-5.9, -5.8, chalk),
            (-5.8, -3.9, lin(0xCEBA99)),
            (-3.9, -3.84, chalk),
            (-3.84, 0, ivory),
        ):
            paving(a, b, -0.014, c)
        paving(-5.8, 0, 0.002, rail, end=i + 0.046, y1=v, z1=z)
        art.face(
            ((i + 4, u, -0.7), (i, v, -0.7), (i, v, z), (i + 4, u, h)), (gunmetal, gunmetal, timber, timber)
        )
        for y, w, c in ((4.94, 0.38, chalk), (-5.04, 0.62, rail), (-7, 3.3, brick)):
            art.box((i + 2, y, z - 0.22), (4, w, 0.28), 0, c)
        if not (692 <= i <= 700 or 1072 <= i < 1176 or 1600 <= i < 1612):
            beam(art, (i, v, z - 0.14), (i + 4, u, h - 0.14), 0.5, ivory)
            art.tube((i, v, z), 0.14, 0.118, 1.05, ivory, chalk, 6)
            art.tube((i, v, z + 1.05), 0.12, 0.018, 0.12, chalk, chalk, 6)
            for t in (0.53, 0.96):
                beam(art, (i, v, z + t), (i + 4, u, h + t), 0.064, gunmetal)
        if 1040 < i < 1200 or 651 < i < 760 or i > 1920:
            continue
        if i % 44 == 8:
            # A five-slat seat with heavy concrete end supports facing the water.
            for t in range(5):
                art.box(
                    (i, v - 6.96 - min(t, 2) * 0.18, z + 0.46 + max(t - 2, 0) * 0.18),
                    (2.34, 0.16, 0.129),
                    0,
                    timber,
                )
            for dx in (-0.91, 0.91):
                art.box((i + dx, v - 7.18, z - 0.17), (0.22, 0.52, 0.65), 0, ivory)
        if i % 32 == 4 and not 60 < i < 110 and not (1325 < i < 1820):
            up = k.rng.uniform(6, 12)
            y = k.rng.uniform(8.5, 12)
            picture(
                palms,
                [
                    (i + 0.54 * a, y + a, z - 0.22 + b)
                    for a, b in ((-up * 0.31, 0), (up * 0.31, 0), (up * 0.31, up), (-up * 0.31, up))
                ],
                ((0, 0), (1, 0), (1, 1), (0, 1)),
            )
        if i % 52 == 20 and not 1490 < i < 1630:
            a = (i // 52 % 3) / 3
            picture(
                people,
                [
                    (i + 0.38 * dx, v - 1.82 + dx, z + dz)
                    for dx, dz in ((-1.18, 0), (1.18, 0), (1.18, 1.93), (-1.18, 1.93))
                ],
                ((a + 0.002, 0), (a + 0.331, 0), (a + 0.331, 1), (a + 0.002, 1)),
            )
        if i % 64 == 16:
            y = -5.68
            art.tube((i, y, z), 0.107, 0.069, 6.1, gunmetal, rail, 6)
            beam(art, (i, y, z + 6.07), (i, y + 1.35, z + 6.7), 0.12, rail)
            art.box((i, y + 1.46, z + 6.61), (0.28, 1.11, 0.19), 0, gunmetal)
            art.box((i, y + 1.53, z + 6.56), (0.24, 0.9, 0.079), 0, chalk)
        if i % 228 == 0:
            art.tube((i, 6.55, z - 0.24), 0.077, 0.062, 3.13, ink, gunmetal, 6)
            for j in range(3):
                sign = z + 2.09 + j * 0.27
                art.box((i, 6.55, sign), (1.45, 0.13, 0.23), 0, gunmetal)
                art.box((i + 0.17 * (-1) ** j, 6.47, sign + 0.097), (0.69, 0.027, 0.054), 0, chalk)


def pavilion(k, art):
    water = pictured(k, "PavilionWater")
    deck = 2.96
    terrace(art, 1074, 1178, 15.52, 69, deck, 4, brick)
    for j in range(7):
        terrace(
            art,
            1139,
            1175,
            15.46 + j * 0.75,
            16.21 + j * 0.75,
            4.75 - 0.258 * j,
            2.08,
            ivory if j % 2 else chalk,
        )
    for x in (1139, 1154, 1175):
        railings(art, (x, 15.5, 4.78), (x, 21, deck), 5)
    railings(art, (1075, 68, deck), (1177, 68, deck), 30)
    for x in (1075, 1177):
        railings(art, (x, 16, deck), (x, 68, deck), 17)
    for x, y, w, d in ((1115, 37, 50, 28), (1093, 37, 20, 28), (1079, 37, 11.5, 28), (1117, 18, 20, 15.5)):
        # The eight blue lines sit immediately above the water texture, with T-shaped ends.
        terrace(art, x - 0.53, x + w + 0.53, y - 0.53, y + d + 0.53, 3.025, 0.08, chalk)
        picture(
            water,
            [(x + u, y + v, 3.045) for u, v in ((0, 0), (w, 0), (w, d), (0, d))],
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )
        if w == 50:
            for j in range(8):
                v = y + 1.75 + 3.5 * j
                terrace(art, x + 1.75, x + w - 1.75, v - 0.18, v + 0.18, 3.115, 0.095, lin(0x0C5474))
                for u in (x + 1.75, x + w - 1.75):
                    terrace(art, u - 0.14, u + 0.14, v - 0.69, v + 0.69, 3.122, 0.095, lin(0x0C5474))
                art.box((x + w + 0.61, v, deck), (0.5, 0.51, 0.53), 0, chalk)
                art.box((x + w + 0.61, v, deck + 0.53), (0.7, 0.64, 0.12), 0, blue)
        for u in (x + 0.62, x + w - 0.62):
            for t in (-0.31, 0.31):
                beam(art, (u + t, y - 0.62, deck), (u + t, y - 0.4, 3.81), 0.064, rail)
                beam(art, (u + t, y - 0.4, 3.81), (u + t, y + 0.25, 3.53), 0.064, rail)
    # The platform spans the pool's short edge. Paired staircases climb up its back.
    for side in (-1, 1):
        for j in range(15):
            y = 25.75 + side * (7.9 - j * 0.48)
            art.box((1114, y, deck + 0.32 * j), (1.37, 0.49, 0.33), 0, ivory)
            if j == 0:
                art.box((1115.5, y, deck), (1.4, 1.24, 0.52), 0, chalk)
            for x in (1114.9, 1116.15):

                def arc(j, s=side, x=x):
                    t = j / 15
                    return (x, 25.75 + s * (7.9 - 7.9 * t), deck + 4.66 * math.sqrt(1 - (1 - t) ** 2))

                beam(art, arc(j), arc(j + 1), 0.68, chalk)
        for x in (1113.4, 1114.53):
            railings(art, (x, 25.75 + side * 7.92, 3.19), (x, 25.75 + side * 0.84, 7.95), 7)
        y = 25.75 + side * 4.65
        for x in (1117, 1117.95):
            art.box((x, y, deck), (0.36, 0.72, 1.97), 0, chalk)
        for dy in (-0.64, 0.64):
            railings(art, (1116.5, y + dy, 5), (1118.84, y + dy, 5), 3)
        art.box((1118.84, y, 4.95), (5.03, 0.88, 0.19), 0, lin(0x85D4BF))
    terrace(art, 1113, 1120, 24.63, 26.87, 8.01, 0.48, chalk)
    for y in (24.66, 26.84):
        railings(art, (1113, y, 8), (1118.6, y, 8), 6)
    railings(art, (1113, 24.66, 8), (1113, 26.84, 8), 3)
    # An ocean liner balcony wraps the glazed drum. Portholes punctuate the spandrel.
    for z, h, r, c in (
        (2.9, 2, 8.3, ivory),
        (4.9, 2.4, 8, glass),
        (7.3, 1.32, 9.5, chalk),
        (8.62, 2.63, 7.6, glass),
        (11.25, 0.63, 8.5, chalk),
    ):
        art.tube((1093, 24, z), r, r, h, c, c, 36, c)
    for i in range(40):
        a = i * math.tau / 40

        def pt(r, z, a=a):
            return (1093 + r * math.cos(a), 24 + r * math.sin(a), z)

        for z, r in ((4.9, 8.01), (8.62, 7.58)):
            art.box(pt(r, z), (0.23, 0.23, 2.59), a, chalk)
        if not i % 2:
            beam(art, pt(9.3, 7.97), pt(9.54, 7.97), 0.702, ink)
    for i in range(12):
        for j in range(4):
            terrace(
                art,
                1084 + 1.5 * i,
                1085.5 + 1.5 * i,
                9 + j * 1.5,
                10.5 + j * 1.5,
                4.84,
                0.36,
                rail if (i + j) % 2 == 0 else chalk,
            )
    for i, c in enumerate((0xEB731D, 0x7156A2, 0xEE77A7, 0xEC3423)):
        x = 1185 + i * 6
        y = edge(x) + 2.42
        z = road_height(x)
        terrace(art, x - 3, x + 3, y - 3, y + 4, z, 5, ivory)
        art.box((x, y, z - 0.19), (5, 3.5, 3), 0, lin(c))
        art.box((x, y, z + 2.81), (5.12, 3.62, 0.16), 0, chalk)
        art.box((x, y - 1.77, z + 0.97), (3.8, 0.13, 1.49), 0, ink)
        for j in range(9):
            art.box((x - 2 + j * 0.5, y - 2.27, z + 2.53), (0.5, 1.21, 0.19), 0, chalk if j % 2 else lin(c))
        art.box((x, y - 1.92, z + 0.86), (4, 0.57, 0.14), 0, ivory)
    # Red and white canvas parasols on the terrace.
    for x in range(1141, 1176, 6):
        art.tube((x, 24, deck), 0.055, 0.055, 2.62, rail, rail, 5)
        for i in range(12):
            pts = [
                (x + 1.88 * math.cos(j * math.pi / 6), 24 + 1.88 * math.sin(j * math.pi / 6), 5.04)
                for j in (i, i + 1)
            ]
            art.face((*pts, (x, 24, 5.67)), (red if i % 2 else chalk,) * 3)


def lighthouse(art):
    # Green Point's square tower has diagonal stripes wrapped across each face.
    x = 1988
    y = 14
    base = road_height(x)
    art.box((x, y, base), (6.4, 6.4, 13.5), 0, chalk)
    for side in range(4):
        a = side * math.pi / 2
        nx = math.cos(a)
        ny = math.sin(a)
        tx = -ny
        ty = nx

        def wall(u, h, nx=nx, ny=ny, tx=tx, ty=ty):
            return (x + 3.22 * nx + u * tx, y + 3.22 * ny + u * ty, base + h)

        for n in range(-2, 5):
            lo = n * 5.5 - 1.6
            poly = [(-3.2, lo), (3.2, lo + 5.5), (3.2, lo + 8.1), (-3.2, lo + 2.6)]
            for edge, sign in ((0, 1), (13.5, -1)):
                old = poly
                poly = []
                for j, b in enumerate(old):
                    aa = old[j - 1]
                    inside = (b[1] - edge) * sign >= 0
                    prev = (aa[1] - edge) * sign >= 0
                    if inside != prev:
                        poly.append((aa[0] + (b[0] - aa[0]) * (edge - aa[1]) / (b[1] - aa[1]), edge))
                    if inside:
                        poly.append(b)
            if len(poly) > 2:
                art.face([wall(u, h) for u, h in poly], (red,) * len(poly))
        for h in (4.25, 7.47, 10.74):
            for u in (-1.27, 1.27):
                for t, s, c in ((0.09, 0.56, chalk), (0.16, 0.38, glass)):
                    art.box(
                        tuple(v + w * t for v, w in zip(wall(u, h), (nx, ny, 0), strict=True)),
                        (0.09, s * 2, s * 2.47),
                        a,
                        c,
                    )
                beam(
                    art,
                    wall(u, h + 0.55),
                    (x + 3.48 * nx + u * tx, y + 3.48 * ny + u * ty, base + h + 0.55),
                    0.092,
                    ivory,
                )
        railings(art, wall(-3.19, 14), wall(3.19, 14), 6, height=1.18)
    for w, z, c in ((6.67, 12.68, chalk), (7.18, 13.12, red), (7.52, 13.5, red)):
        art.box((x, y, base + z), (w, w, 0.48), 0, c)
    for h, r, s, dh, c in (
        (14, 2.53, 2.53, 1.31, red),
        (15.31, 2.32, 2.32, 2.34, glass),
        (17.65, 2.74, 2.71, 0.24, chalk),
        (17.89, 2.55, 2.19, 0.78, chalk),
        (18.67, 2.19, 1.42, 0.65, chalk),
        (19.32, 1.42, 0.3, 0.34, chalk),
        (19.66, 0.29, 0.11, 1.16, gunmetal),
        (20.82, 0.3, 0.04, 0.41, gold),
    ):
        art.tube((x, y, base + h), r, s, dh, c, c, 16, c)
    for j in range(16):
        a = j * math.tau / 16
        art.tube(
            (x + 2.31 * math.cos(a), y + 2.31 * math.sin(a), base + 15.23), 0.078, 0.078, 2.49, chalk, chalk, 5
        )
    for dy in (-8, 8):
        v = y + dy
        art.box((x, v, base - 1), (9.4, 9.7, 4.61), 0, chalk)
        art.roof((x, v, base + 3.61), 9.4, 9.7, 1.88, 0, gunmetal)
        for s in (-3, 0, 3):
            art.box((x - 4.73, v + s, base + 0.74), (0.13, 1.4, 1.97), 0, glass)
            art.box((x - 4.84, v + s, base + 0.64), (0.32, 1.66, 0.17), 0, rail)
            art.box((x - 4.83, v + s, base + 0.74), (0.07, 0.098, 1.96), 0, ivory)
    art.box((x - 3, y, base - 0.36), (5.4, 6.87, 4.37), 0, ivory)
    art.box((x - 3, y, base + 4), (5.9, 7.55, 0.35), 0, chalk)
    for dy in (-1.84, 0, 1.84):
        art.box((x - 5.74, y + dy, base), (0.19, 1.22, 2.74), 0, timber)
    for j in range(5):
        terrace(art, x - 8 + 0.45 * j, x - 5.7, y - 3.3, y + 3.3, base - 0.32 + 0.15 * j, 0.44, ivory)
    terrace(art, x - 9, x + 6, y - 12.94, y + 13.38, base - 0.21, 6, ivory)


def mouille(k, art):
    # Steel frames on the grass before the kayak launch.
    for x in (1488, 1492):
        prev = None
        for i in range(25):
            a = i * math.tau / 24
            p = (x + 1.85 * math.cos(a), 11, 6.96 + 1.36 * math.sin(a))
            if prev:
                beam(art, prev, p, 0.21, gunmetal)
            prev = p
        u = x + (-1.7 if x < 1490 else 1.7)
        beam(art, (u, 11, 7.45), (u, 14.7, 5.05), 0.19, rail)
    beam(art, (1489.6, 11, 7.6), (1490.4, 11, 7.6), 0.25, gunmetal)
    # Slipway with a tilted fan of kayaks against the sand. Hulls narrow to points.
    for i, c in enumerate((red, gold, green, chalk, blue, red, ivory, green, gold)):
        x = 1562 + i * 2.05

        def hull(t, w, z, x=x):
            return (x + w + 0.25 * t, 24 + t, 1.13 - 0.041 * t + z)

        for side in (-1, 1):
            for a, b in ((-3, 0), (0, 3)):
                art.face(
                    (
                        hull(a, 0, 0.1),
                        hull(a, side * (0.48 - abs(a) * 0.152), 0.3),
                        hull(b, side * (0.48 - abs(b) * 0.152), 0.3),
                        hull(b, 0, 0.1),
                    ),
                    (c,) * 4,
                )
                beam(
                    art,
                    hull(a, side * (0.48 - abs(a) * 0.152), 0.26),
                    hull(b, side * (0.48 - abs(b) * 0.152), 0.26),
                    0.22,
                    c,
                )
        art.box(hull(0, 0, 0.18), (0.49, 1.17, 0.13), -0.24, ink)
    for i in range(9):
        x = 1547 + i * 3.16
        y = edge(x) + 0.62
        art.box((x, y, 0.4), (3.21, 1.12, 4.47), 0, lin(0xE5BF70))
        art.box((x, y + 0.65, 1.15), (2.92, 0.33, 3.09), 0, lin(0x813A2A))
    for j in range(12):
        terrace(art, 1600, 1612, edge(1606) + j * 1.6, edge(1606) + j * 1.6 + 1.61, 5.13 - j * 0.48, 1.71, rail)
    # Putt-putt runs beside the miniature railway.
    for i in range(6):
        x = 1641 + i * 8
        z = road_height(x)
        art.box((x, 11, z - 0.22), (2.72, 8.4, 0.35), 0, lin(0x22744B))
        for u in (-1.38, 1.38):
            art.box((x + u, 11, z + 0.11), (0.24, 8.72, 0.23), 0, red if i % 2 else blue)
        art.tube((x, 13.7, z + 0.13), 0.26, 0.26, 0.022, ink, ink, 8, ink)
        art.tube((x, 13.7, z + 0.13), 0.032, 0.032, 1.61, chalk, chalk, 4)
        art.face(((x, 13.7, z + 1.13), (x, 13.7, z + 1.78), (x + 0.72, 13.7, z + 1.5)), (red,) * 3)
    # Straight platform track and broad sweep back round the park.
    for y in (9.5, 14):
        for x in range(1700, 1820):
            z = road_height(x)
            art.box((x, y, z - 0.22), (1, 1.25, 0.21), 0, gunmetal)
            art.box((x, y, z - 0.018), (0.22, 1.12, 0.078), 0, timber)
            for v in (-0.29, 0.29):
                art.box((x, y + v, z + 0.04), (1.01, 0.085, 0.097), 0, rail)
    for x, direction in ((1700, -1), (1820, 1)):
        for r in (1.96, 2.54):
            prev = None
            for j in range(25):
                a = math.pi * j / 24
                p = (x + direction * r * math.sin(a), 11.75 + r * math.cos(a), road_height(x) + 0.1)
                if prev:
                    beam(art, prev, p, 0.083, rail)
                prev = p
    terrace(art, 1730, 1760, 11, 12.86, 5.24, 0.43, gold)
    for x in (1830, 1852, 1886):
        z = road_height(x)
        art.tube((x, 11, z - 0.24), 5.21, 5.21, 0.2, gunmetal, gunmetal, 16, gunmetal)
        for i, c in enumerate((blue, red, gold, green)):
            for j in range(10):

                def bow(j, i=i, x=x, z=z):
                    return (
                        x + 3 * math.cos(j * math.pi / 10),
                        9.8 + i * 0.64,
                        z + 2.8 * math.sin(j * math.pi / 10),
                    )

                beam(art, bow(j), bow(j + 1), 0.16, c)


def garden(k, art, x, y, h, pine=False):
    z = k.height_at(x, y) - 0.67
    art.tube((x, y, z), 0.36, 0.16, h * 0.71, timber, gunmetal, 5)
    if pine:
        for j in range(5):
            bottom = h * (0.24 + j * 0.143)
            r = h * (0.198 - j * 0.024)
            art.tube((x, y, z + bottom), r, 0.11, 0.213 * h, lin(0x255341), lin(0x668544), 7)
    else:
        for dx in (-0.22, 0.14):
            r = h * (0.328 + dx * 0.31)
            art.tube((x + h * dx, y, z + 0.46 * h), 0.32 * r, r, h * 0.25, lin(0x26482B), lin(0x567A37), 6)
            art.tube((x + h * dx, y, z + 0.71 * h), r, 0.1, h * 0.16, lin(0x567A37), lin(0xA5B748), 6)


def park(k, art):
    # Raised membrane of the stadium. The wave in the eaves grows towards the roof.
    for j in range(72):

        def pt(i, level, j=j, offset=0):
            a = (i + j) * math.tau / 72
            t = level / 11
            r = 1 - 0.14 * (1 - t) ** 1.7 + offset
            return (
                1570 + 149 * math.cos(a) * r,
                -326 + 122 * math.sin(a) * r,
                16 + (62 + 9 * math.cos(2 * a)) * t,
            )

        for i in range(11):
            grey = lin(0x84969F) if i < 4 else lin(0xBAC8CD)
            art.face((pt(0, i), pt(1, i), pt(1, i + 0.93), pt(0, i + 0.93)), (grey, grey, chalk, chalk))
            art.face((pt(0, i + 0.93), pt(1, i + 0.93), pt(1, i + 1), pt(0, i + 1)), (rail,) * 4)
        art.face(
            (pt(0, 11), pt(1, 11), pt(1, 11, offset=-0.33), pt(0, 11, offset=-0.33)), (chalk, chalk, rail, rail)
        )
    # Reed banks and a timber walk over a linked pair of park ponds.
    for x, y, radius in ((1713, -150, 25), (1673, -154, 31)):
        art.tube((x, y, 7), radius, radius, 2.01, green, green, 32, lin(0x398F91))
        for i in range(24):
            a = math.tau * i / 24
            u = x + radius * math.cos(a)
            v = y + radius * math.sin(a)
            art.tube((u, v, 8.5), 1.04, 0.16, k.rng.uniform(1.5, 3.18), green, lin(0xD7CE5E), 6)
    for j in range(29):
        x = 1639 + j * 4
        y = -149 + 9 * math.sin(j * 0.27)
        slope = 0.54 * math.cos(j * 0.27)
        art.box((x, y, 9.21), (4.58, 3, 0.68), slope, timber)
        for u in (-1.56, 1.56):
            art.box((x, y + u, 8.1), (0.24, 0.29, 2.61), 0, timber)
            beam(art, (x, y + u, 10.81), (x + 4, -149 + u + 9 * math.sin((j + 1) * 0.27), 10.81), 0.137, chalk)
    for j in range(9):
        x = 1497 + 3.5 * j
        for y in (-149, -156):
            art.box((x, y, 8.83), (0.29, 0.29, 4.21), 0, timber)
        art.box((x, -152.5, 12.99), (0.28, 9.44, 0.35), 0, timber)
        if j % 2:
            garden(k, art, x, -156, 6)
    for y in (-149, -156):
        art.box((1511, y, 12.66), (31, 0.4, 0.37), 0, timber)


def apartments(k, art):
    rng = k.rng
    fronts = pictured(k, "SeaPointFlats")

    def front(x, y, z, w, h, index):
        u = (index % 2) * 0.5
        picture(
            fronts,
            [(x + t, y, z + v) for t, v in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))],
            ((u + 0.002, 0.002), (u + 0.498, 0.002), (u + 0.498, 0.998), (u + 0.002, 0.998)),
        )

    # Curved ribbon ends, deep balconies and shopfronts facing the coast.
    for i, x in enumerate(range(-15, 1943, 31)):
        if 1367 < x < 1467:
            continue
        y = -rng.uniform(20, 30)
        z = road_height(x) - 0.43
        n = rng.randint(4, 9)
        h = n * 3.11
        w = rng.uniform(17.5, 24)
        tint = rng.choice((ivory, chalk, chalk, lin(0xD4CFB9)))
        art.box((x, y, z), (w, 12, h), 0, tint)
        front(x, y + 6.03, z, w, h, i)
        art.box((x, y, z + h), (w + 0.8, 12.75, 0.38), 0, chalk)
        art.box((x + 1, y, z + h + 0.38), (w * 0.6, 8, 2.1), 0, ivory)
        art.box(
            (x - w * 0.33, y + 6.53, z), (2.1, 1.67, h + 0.45), 0, rng.choice((brick, glass, gunmetal, chalk))
        )
        art.box((x, y + 6.3, z + 0.27), (w * 0.94, 0.83, 2.6), 0, glass)
        if i % 2:
            art.box((x, y + 7.35, z + 2.57), (w - 0.67, 2.83, 0.35), 0, rng.choice((green, ivory, brick)))
        for j in range(1, n):
            floor = z + j * 3.11
            art.box((x, y + 6.66, floor), (w + 0.18, 1.59, 0.29), 0, chalk)
            if i % 3 == 1:
                u = x - w / 2
                art.tube((u, y + 2, floor), 4.6, 4.6, 3.1, glass, rail, 12)
                art.tube((u, y + 2, floor), 5.52, 5.52, 0.46, ivory, chalk, 12, chalk)
                art.tube((u, y + 2, floor + 1), 5.5, 5.5, 0.17, chalk, chalk, 12)
            else:
                art.box((x - w / 2 - 0.04, y, floor + 0.64), (0.22, 8.9, 1.98), 0, glass)
                art.box((x - w / 2 - 0.07, y, floor), (0.96, 12.5, 0.41), 0, ivory)
        if i % 3:
            garden(k, art, x + 11, -11.5, rng.uniform(6, 14), not i % 2)
    # Cape Revival hotel. Twin stepped gables with curved shoulders, loggias and shutters.
    x = 1420
    y = -22
    z = road_height(x) - 0.4
    art.box((x, y, z), (71, 15, 11.9), 0, chalk)
    art.roof((x, y, z + 11.9), 69, 14, 3.43, 0, gunmetal)
    for i in range(-11, 12):
        for j in range(3):
            art.box((x + i * 3, y + 7.54, z + 1.26 + j * 3.75), (1.54, 0.14, 2.14), 0, glass)
        art.box((x + i * 3, y + 9, z), (0.33, 0.29, 4), 0, ivory)
    terrace(art, 1385, 1455, -15, -12, 9.02, 0.43, chalk)
    for dx in (-22, 22):
        u = x + dx
        for side in (-1, 1):
            heights = (17.2, 17, 16.3, 14.65, 14.37, 13.52, 12.25, 12.25)
            for j in range(7):
                a = u + side * j
                b = a + side
                art.face(
                    ((a, -13, 11.24), (b, -13, 11.24), (b, -13, heights[j + 1] + z), (a, -13, heights[j] + z)),
                    (chalk,) * 4,
                )
                beam(art, (a, -13, z + heights[j]), (b, -13, z + heights[j + 1]), 0.34, ivory)
        art.box((u, -12.93, z + 12.47), (2, 0.19, 2.96), 0, glass)


def foothills(k, art):
    rng = k.rng
    # Low stone retaining walls, lamp posts, flowering aloes and ochre paths.
    for i in range(0, 1932, 6):
        z = elevation(STRAIGHT * 2 + math.pi * RADIUS - i)
        for y, w, c in ((-116.95, 0.44, chalk), (-118.7, 3.12, lin(0xC09376)), (-120.32, 0.21, ivory)):
            art.box((i, y, z - 0.25), (6, w, 0.269), 0, c)
        if i % 36:
            art.box((i, -128, z - 0.26), (6, 0.74, 1.04), 0, lin(0xA18E6C))
            art.box((i, -128, z + 0.77), (6, 0.91, 0.19), 0, ivory)
        else:
            art.box((i, -148, z - 0.23), (3.9, 55, 0.32), 0, lin(0xB19772))
        if i % 48 == 18 and not 974 < i < 1035 and not 333 < i < 415:
            art.tube((i, -121.5, z - 0.15), 0.12, 0.09, 5.36, gunmetal, rail, 6)
            art.box((i, -121.5, z + 5.21), (0.48, 0.48, 0.79), 0, chalk)
            art.tube((i, -121.5, z + 6), 0.57, 0.08, 0.38, gunmetal, gunmetal, 6)
        if i % 18 == 6:
            for j in range(6):
                x = i + j * 0.74
                y = -126.3 + 0.36 * math.sin(j)
                art.tube((x, y, z - 0.25), 0.67, 0.24, 1.06, lin(0x267251), lin(0x9AB74A), 5)
                if i % 12 == 6:
                    art.tube((x, y, z + 0.81), 0.096, 0.051, 0.46, red, gold, 5)
    for x in (297, 318, 355, 393, 420, 950, 980, 1021, 1046, 1610, 1654, 1793, 1812):
        garden(k, art, x, -155, rng.uniform(5, 9))
    # A staggered neighbourhood of garden walls, low villas, raised verandas and chimneys.
    for i, x in enumerate(range(-29, 1985, 23)):
        if 1450 < x < 1900 or 335 < x < 412 or 970 < x < 1039:
            continue
        z = k.height_at(x, -141) - 0.43
        h = rng.choice((4.1, 6.7, 7.7, 9.4))
        w = rng.uniform(11, 18)
        art.box((x, -143, z), (w, 11, h), 0, rng.choice((chalk, ivory, lin(0xD29B72))))
        art.roof((x, -143, z + h), w, 11, 2.35, 0, rng.choice((brick, lin(0xAD5432), gunmetal, rail)))
        art.box((x + 3, -143, z + h), (1.31, 1.37, 3.25), 0, chalk)
        for j in (-2, -1, 0, 1, 2):
            u = x + j * 2.21
            art.box((u, -137.42, z + h - 2.93), (1.15, 0.24, 2.03), 0, glass)
            art.box((u, -135.43, z), (0.23, 0.21, 3.29), 0, chalk)
        art.box((x, -136.64, z + 3.2), (w + 0.37, 3.31, 0.35), 0, gunmetal)
        art.box((x, -131, z), (w + 1.8, 0.44, 1.23), 0, ivory)
        if i % 3:
            garden(k, art, x + 8, -132, rng.uniform(6, 11), i % 4 == 0)
    for i in range(0, 1910, 41):
        if 230 < i < 510 or 900 < i < 1095 or 1450 < i < 1850:
            continue
        garden(k, art, i, -122, rng.uniform(6, 13), i % 3 == 0)
    # Climb the slope in small blocks. Paint the upper belt into the distant group,
    # so the skyline still has a foundation beyond the road's draw distance.
    far = Painted(k, "peaks")
    for j in range(8):
        layer = far if j >= 3 else art
        for i in range(-230, 2040, 29):
            x = i + rng.uniform(-6, 6)
            y = -184 - j * 32 + rng.uniform(-7, 7)
            if j <= 1 and (300 < x < 382 or 950 < x < 1000):
                continue
            if 1390 < x < 1840 or rng.random() < 0.16:
                continue
            z = k.height_at(x, y) - 6.84
            h = rng.uniform(10.8, 19.1)
            w = rng.uniform(12, 24)
            layer.box((x, y, z), (w, 16, h), 0, rng.choice((ivory, chalk, rail, lin(0xD5AF8C))))
            if rng.random() < 0.69:
                layer.roof((x, y, z + h), w, 16, 2.43, 0, rng.choice((gunmetal, brick, lin(0xAE6649))))
            else:
                layer.box((x, y, z + h), (w + 1, 17, 0.95), 0, chalk)
            layer.box((x, y + 8.16, z + h - 3.48), (0.79 * w, 0.31, 1.68), 0, glass)
            if j < 4:
                for dx in (-0.23, 0, 0.23):
                    art.box((x + dx * w, y + 8.44, z + h - 3.89), (0.3, 0.3, 2.69), 0, ivory)
            if i % 3 == 0:
                garden(k, layer, x - 8, y + 8, rng.uniform(8, 17))
    for x in range(-132, 1338, 11):
        garden(k, far, x, -435 + rng.uniform(-27, 20), rng.uniform(9, 19), x % 5 == 0)


def scenery(k):
    art = Painted(k)

    # A flat sandstone summit seen beyond the lower, rounded rump and pointed granite core.
    def mountain(mesh, cx, cy, width, depth, peak, profile):
        # Project the original relief portrait onto the foothills, upper cliff and ridge.
        previous = None
        for i, crest in enumerate(profile):
            t = i / (len(profile) - 1)
            x = cx + (t - 0.5) * width
            row = []
            for j, (reach, rise) in enumerate(
                ((1.0, 0.0), (0.69, 0.19), (0.46, 0.39), (0.28, 0.57), (0.17, 0.72), (0.10, 0.91), (0.0, 1.0))
            ):
                gully = (13 * math.sin(i * 0.65 + j * 0.47) + 7 * math.sin(i * 0.26)) * math.sin(math.pi * rise)
                row.append(((x, cy + depth * reach + gully, -4 + peak * crest * rise), (1 - t, crest * rise)))
            if previous:
                for j in range(len(row) - 1):
                    pts = (previous[j], previous[j + 1], row[j + 1], row[j])
                    picture(mesh, [p for p, uv in pts], [uv for p, uv in pts])
            previous = row

    mountain(
        pictured(k, "LionsHead"),
        480,
        -1070,
        1400,
        390,
        555,
        (
            0.0114,
            0.0492,
            0.0833,
            0.1098,
            0.1136,
            0.1061,
            0.1136,
            0.1364,
            0.1515,
            0.1742,
            0.197,
            0.2083,
            0.2235,
            0.2386,
            0.25,
            0.2689,
            0.2841,
            0.3144,
            0.3295,
            0.3826,
            0.4242,
            0.4621,
            0.4886,
            0.5,
            0.5152,
            0.5379,
            0.5644,
            0.6061,
            0.6742,
            0.7614,
            0.875,
            0.9432,
            0.9886,
            0.9811,
            0.9508,
            0.9167,
            0.8902,
            0.8182,
            0.7386,
            0.7235,
            0.6818,
            0.6212,
            0.5985,
            0.5795,
            0.553,
            0.5114,
            0.4811,
            0.4583,
            0.4394,
            0.4242,
            0.4053,
            0.3864,
            0.3712,
            0.3636,
            0.3561,
            0.3182,
            0.2992,
            0.2803,
            0.2614,
            0.2348,
            0.2121,
            0.197,
            0.1818,
            0.178,
            0.1742,
            0.178,
            0.178,
            0.1705,
            0.1667,
            0.1477,
            0.1326,
            0.1174,
            0.1098,
            0.0985,
            0.0833,
            0.0644,
            0.053,
            0.0417,
            0.0227,
            0.0114,
            0.0038,
        ),
    )
    mountain(
        pictured(k, "TableMountain"),
        -950,
        -1800,
        2495,
        490,
        704,
        (
            0.2909,
            0.3045,
            0.3636,
            0.4227,
            0.4409,
            0.4864,
            0.5182,
            0.75,
            0.7818,
            0.8091,
            0.8545,
            0.8727,
            0.9,
            0.8864,
            0.9182,
            0.9545,
            0.9636,
            0.9591,
            0.9682,
            0.9636,
            0.95,
            0.9455,
            0.9455,
            0.9409,
            0.9409,
            0.9409,
            0.9364,
            0.9364,
            0.9364,
            0.9364,
            0.9273,
            0.9273,
            0.9318,
            0.9273,
            0.9227,
            0.9227,
            0.9227,
            0.9227,
            0.9182,
            0.9182,
            0.9182,
            0.9136,
            0.9227,
            0.9318,
            0.9273,
            0.9227,
            0.9182,
            0.9136,
            0.8955,
            0.85,
            0.8227,
            0.8182,
            0.8136,
            0.8182,
            0.8182,
            0.8227,
            0.8045,
            0.7955,
            0.8318,
            0.8818,
            0.8955,
            0.9182,
            0.9318,
            0.9273,
            0.8909,
            0.7909,
            0.7591,
            0.7545,
            0.7318,
            0.6864,
            0.6455,
            0.6318,
            0.5955,
            0.5091,
            0.5045,
            0.4909,
            0.4818,
            0.4591,
            0.3909,
            0.3182,
            0.2727,
        ),
    )
    mountain(
        pictured(k, "SignalHill"),
        1540,
        -930,
        1480,
        335,
        255,
        (
            0.0728,
            0.106,
            0.1391,
            0.1722,
            0.2053,
            0.245,
            0.2781,
            0.3444,
            0.3907,
            0.4371,
            0.4834,
            0.5298,
            0.5695,
            0.6159,
            0.6424,
            0.6689,
            0.6887,
            0.7086,
            0.7285,
            0.7417,
            0.7483,
            0.7616,
            0.7748,
            0.8013,
            0.8146,
            0.8278,
            0.8477,
            0.8609,
            0.894,
            0.9205,
            0.9139,
            0.9272,
            0.947,
            0.9603,
            0.9735,
            0.9603,
            0.9536,
            0.9536,
            0.9272,
            0.9205,
            0.9139,
            0.9205,
            0.9073,
            0.894,
            0.8808,
            0.8609,
            0.8411,
            0.8344,
            0.8079,
            0.7881,
            0.7815,
            0.7815,
            0.7682,
            0.755,
            0.7351,
            0.7483,
            0.755,
            0.7616,
            0.755,
            0.7417,
            0.7285,
            0.7086,
            0.6755,
            0.6556,
            0.6358,
            0.6093,
            0.5828,
            0.5497,
            0.5298,
            0.5033,
            0.4702,
            0.4371,
            0.4106,
            0.3709,
            0.3311,
            0.3046,
            0.2715,
            0.2318,
            0.1722,
            0.1126,
            0.0596,
        ),
    )
    coast(k, art)
    promenade(k, art)
    pavilion(k, art)
    mouille(k, art)
    lighthouse(art)
    apartments(k, art)
    park(k, art)
    foothills(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": True},
    "road_half_width": 4.7,
    "land": {"mid": 0x99A68A},
    "haze": 0xB9CBD0,
    "sky": [0xD0DDD7, 0xA9CCDA, 0x88BBD0, 0x61A1C1, 0x4585AB],
    "light": [0xFFE5B8, 1.58],
    "fill": [0xC6DADE, 0xB4A58A],
    "sun_altitude": 0.43,
    "sun_azimuth": 0.8,
}
