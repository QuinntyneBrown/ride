"""Two measured laps through Québec's lower and upper town and its ramparts."""

import bisect
import math
from itertools import pairwise

import quebec_streets as town
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

LAP = 6612.5
PROFILE = (
    (0, 15),
    (370, 17),
    (1080, 22),
    (1720, 20),
    (2050, 27),
    (2260, 46),
    (2540, 73),
    (2730, 85),
    (3390, 92),
    (3970, 88),
    (4630, 84),
    (5160, 82),
    (5557.5, 70),
    (5950, 46),
    (6320, 23),
    (6612.5, 15),
)
STREETS = (
    (-250, -180),
    (-560, -180),
    (-610, -90),
    (-290, -80),
    (-225, -44),
    (-370, 30),
    (-520, 80),
    (-568, 180),
    (-340, 230),
    (-160, 158),
    (-45, 90),
    (55, 124),
    (140, 260),
    (300, 290),
    (440, 200),
    (590, 135),
    (615, 55),
    (460, 22),
    (370, 80),
    (255, 75),
    (230, -4),
    (390, -70),
    (640, -105),
    (650, -195),
    (300, -202),
    (200, -140),
    (40, -110),
    (-128, -125),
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
    s = ((d + 535) % LAP) / SCALE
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


def road(r, st, length, col, bc):
    stone = bc.Builder("QuebecSetts", "terrain")
    stone.colours = []
    stone.uvs = []
    curb = bc.Builder("RueSidewalk", "terrain")
    curb.colours = []
    for i in range(math.ceil(LAP / 3)):
        d = i * 3
        e = min(LAP, d + 3)
        narrow = 1 - 0.22 * smooth(800, 960, d) * (1 - smooth(1300, 1530, d))
        for a, b, z, c in ((-5.25, 5.25, 0.10, 0x9C9991), (-3.8, 3.8, 0.14, 0xB9B3A8)):
            pts = ((d, a * narrow), (e, a * narrow), (e, b * narrow), (d, b * narrow))
            layer = stone if b < 4 else curb
            layer.quad(*[pos(t, v, z) for t, v in pts])
            layer.colours.extend([lin(c)] * 4)
            if layer is stone:
                layer.uvs.extend((v / 2.7, t / 2.7) for t, v in pts)
    stone.build(col)
    curb.build(col)


def shore(y):
    return 989 + 30 * math.sin(y / 174)


def land(r, col, theme, bc):
    floor = bc.Builder("CitadelEarth", "terrain")
    floor.colours = []
    water = bc.Builder("SaintLawrence", "terrain")
    water.colours = []
    water.uvs = []

    def ground(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        d = r.s[i]["d"]
        z = height(d) - 0.28 - 3.4 * smooth(0, 23, dist)
        ledge = shore(y) - x
        z += (4 - z) * (1 - smooth(0, 42, ledge))
        return z

    for x in range(-1150, 1100, 16):
        for y in range(-630, 680, 16):
            pts = [(x + a, y + b) for a, b in ((0, 0), (16, 0), (16, 16), (0, 16))]
            floor.quad(*[(u, v, ground(u, v) - 1.4) for u, v in pts])
            for u, v in pts:
                n = int(4 * math.sin(u / 29 + v / 37))
                floor.colours.append(lin(0x87834E + n * 0x010101))
    for i in range(math.ceil(LAP / 4)):
        d = i * 4
        e = min(LAP, d + 4)
        for a, b in ((-18, -6), (-6, 6), (6, 18)):
            pts = []
            for t, v in ((d, a), (e, a), (e, b), (d, b)):
                x, y, z = pos(t, v)
                pts.append((x, y, z - 0.13 if abs(v) < 7 else ground(x, y) - 1.35))
            floor.quad(*pts)
            floor.colours.extend([lin(0xA09784)] * 4)
    for y in range(-3300, 3300, 40):
        p = (
            (shore(y) - 4, y, 5),
            (2200, y, 5),
            (2200, y + 40, 5),
            (shore(y + 40) - 4, y + 40, 5),
        )
        water.quad(*p)
        water.colours.extend(map(lin, (0x385D76, 0xC78E89, 0xC78E89, 0x385D76)))
        water.uvs.extend(((0, 0), (1, 0), (1, 1), (0, 1)))
        floor.quad(
            (2130, y, 1),
            (2610, y, 28 + 13 * math.sin(y / 189)),
            (2610, y + 40, 28 + 13 * math.sin((y + 40) / 189)),
            (2130, y + 40, 1),
        )
        floor.colours.extend([lin(0x859781)] * 4)
    floor.build(col)
    water.build(col)
    return None, ground


def scenery(k):
    from bondi import beam

    # Use the unlit vertex-colour group for glowing panes and the distant shore.
    shore_mesh = pictured(k, "LevisShore")
    light = Painted(k, "LevisShore")
    art = Painted(k)
    facades = pictured(k, "QuebecHouses")
    maples = pictured(k, "QuebecMaples")
    masonry = pictured(k, "RampartStone")
    roofing = pictured(k, "ChateauCopper")
    deck = pictured(k, "DufferinPlanks")
    hotel = pictured(k, "FrontenacElevation")
    square = pictured(k, "RoyalePaving")
    stone, green, iron, white, wood, brick, bronze = [
        lin(c)
        for c in (0x9C978C, 0x477365, 0x34494A, 0xDFDCC8, 0xA2805A, 0x9B6853, 0x566559)
    ]

    def site_at(d, v):
        at, h = site(k, d, v)
        x, y, z = at(0, 0)
        return at, h, k.height_at(x, y) - z

    def panel(at, mesh, x, y, z, w, h, angle, id, cols, rows):
        dx = math.cos(angle) * w / 2
        dy = math.sin(angle) * w / 2
        u = id % cols / cols
        v = 1 - (1 + id // cols) / rows
        picture(
            mesh,
            (
                at(x - dx, y - dy, z),
                at(x + dx, y + dy, z),
                at(x + dx, y + dy, z + h),
                at(x - dx, y - dy, z + h),
            ),
            (
                (u + 0.001, v + 0.001),
                (u + 1 / cols - 0.001, v + 0.001),
                (u + 1 / cols - 0.001, v + 1 / rows - 0.001),
                (u + 0.001, v + 1 / rows - 0.001),
            ),
        )

    def surface(mesh, pts, width, high):
        picture(mesh, pts, ((0, 0), (width, 0), (width, high), (0, high)))

    def building(d, v, w, b, t, id):
        at, h, z = site_at(d, v)
        z = -0.13 if abs(v) < 36 else z - 0.25
        art.box(at(0, 0, z - 5), (w, b, t + 5), h, stone)
        for side in (-1, 1):
            panel(at, facades, 0, side * (b / 2 + 0.03), z, w, t, 0, id, 2, 2)
            panel(at, facades, side * (w / 2 + 0.03), 0, z, b, t, math.pi / 2, id, 2, 2)
            if side * v < 0 and (
                d <= 205
                or 965 < d < 1190
                or 2150 < d < 2400
                or 3420 < d < 3540
                or 5581 < d < 5700
            ):
                town.warm_windows(at, h, art, light, side, z, w, b, t, id, d)
        roof = lin((0x46546C, 0x9D4035, 0x3F6867)[id])
        art.roof(at(0, 0, z + t), w + 0.53, b + 0.5, b * 0.43, h, roof)
        for xx in (-w * 0.28, w * 0.24):
            for side in (-1, 1):
                art.box(
                    at(xx, side * b * 0.32, z + t + 0.58), (1.17, 1.34, 1.62), h, white
                )
                art.box(
                    at(xx, side * (b * 0.32 + 0.69), z + t + 0.83),
                    (0.71, 0.08, 0.99),
                    h,
                    iron,
                )
                art.roof(
                    at(xx, side * b * 0.32, z + t + 2.16), 1.5, 1.60, 0.67, h, roof
                )
        art.box(at(w * 0.29, 0, z + t + b * 0.38), (0.74, 0.78, 2.05), h, brick)

    def tree(d, v, id, high):
        at, _, z = site_at(d, v)
        for a in (0.43, 2.00):
            panel(
                at,
                maples,
                0,
                0,
                z,
                high * (0.74 if id == 3 else 0.96),
                high,
                a,
                id,
                3,
                2,
            )

    for d in range(12, 6500, 52):
        for side in (-1, 1):
            if 4410 < d < 4890 and pos(d, side * 12)[0] > pos(d)[0]:
                continue
            if 1970 < d < 2540 or 59 < d < 167 or 1060 < d < 1165:
                continue
            if 3260 < d < 3470 or 5480 < d < 5640:
                continue
            tree(d, side * (13 + d % 14), d % 3, 8 + d % 5)
    for lo, hi in (
        (-42, 245),
        (820, 1300),
        (1750, 2020),
        (2640, 2890),
        (3910, 4160),
        (5880, 6140),
    ):
        for d in range(lo, hi, 14):
            for side in (-1, 1):
                if (
                    (lo < 0 and side < 0)
                    or (1060 < d < 1150 and side > 0)
                    or (d % 6 == 0 and side > 0)
                ):
                    continue
                building(
                    d % LAP,
                    side * (17.6 if 41 < d < 108 else 9.7 + d % 5),
                    10.2 + d % 4,
                    6.6 + d % 3,
                    7.3 + d % 3,
                    d % 3,
                )
    # Leave an opening in the merchant row for the church and its forecourt.
    for d in (66, 79, 92, 104, 149, 162, 175, 188):
        building(d, -27.6, 12.31, 7.6, 8.5 + (d % 3), d % 3)
    for d in range(39, 192, 3):
        surface(
            square,
            (
                pos(d, -5.22, 0.121),
                pos(d + 3, -5.22, 0.121),
                pos(d + 3, -39, 0.121),
                pos(d, -39, 0.121),
            ),
            1,
            11.26,
        )
    for d in range(39, 123, 3):
        surface(
            square,
            (
                pos(d, 5.20, 0.121),
                pos(d + 3, 5.20, 0.121),
                pos(d + 3, 19, 0.121),
                pos(d, 19, 0.121),
            ),
            1,
            4.6,
        )
    town.church(k, art, light, masonry)
    for d, v in (
        (71, -6.86),
        (83, -7.91),
        (94, -7.73),
        (110, -8.76),
        (114, -9.22),
        (148, -9.56),
    ):
        town.harvest(art, town.Front(k, d, v, math.pi / 2), 0, 0, 0)
    for d in (86, 107, 134):
        town.lamp(art, light, town.Front(k, d, -10.9), 0, 0)
    for d, v in ((77, 10.9), (88, 10.46), (97, -20), (133, -10.94)):
        town.cafe(art, town.Front(k, d, v), 0, 0, 0)
    for d, v in ((63, -17), (68, 10), (91, 10.83), (153, -13), (121, 15)):
        tree(d, v, 1 if d % 2 == 0 else 0, 11)
    town.shops(k, art, light)
    town.station(k, art, light, masonry, maples)
    for d in range(1062, 1152, 3):
        surface(
            square,
            (
                pos(d, 4.06, 0.124),
                pos(d + 3, 4.06, 0.124),
                pos(d + 3, 29, 0.124),
                pos(d, 29, 0.124),
            ),
            1,
            8.3,
        )
    # Keep the viewing corridor to the cars clear between the merchant houses.
    for d, v in (
        (1069, 10.23),
        (1080, 12.8),
        (1091, 16.82),
        (1099, 25.01),
        (1137, 11.28),
    ):
        building(d, v, 10.53, 7.76, 9.45 + d % 3, d % 3)
    for d, v in ((1086, 26), (1094, 21), (1124, 17), (1134, 14), (1151, 9)):
        tree(d, v, d % 3, 15 + d % 5)
    for d in (1067, 1076, 1085, 1094, 1103, 1126, 1137):
        town.festoon(k, art, light, d)
    for d in (
        28,
        171,
        813,
        1041,
        1169,
        1945,
        2570,
        3110,
        3590,
        4064,
        4955,
        5286,
        5799,
        6033,
        6410,
    ):
        town.lamp(art, light, town.Front(k, d, -5.66), 0, 0)
    town.mountain(k, art, light, masonry, tree, building)
    # Château Frontenac stands once on its own cliff through both circuits.
    site_chateau, h, z = site_at(2450, 57)
    turn = -1.06

    def at(u, v, w=0):
        return site_chateau(
            u * math.cos(turn) - v * math.sin(turn),
            u * math.sin(turn) + v * math.cos(turn),
            w,
        )

    h += turn
    baseline = max(80 - height(2450), z)

    def chateau_block(x, y, w, b, t):
        floor = baseline
        art.box(at(x, y, floor - 4), (w, b, t + 4), h, brick)
        for side in (-1, 1):
            for j in range(max(1, round(w / 9))):
                n = max(1, round(w / 9))
                ww = w / n
                xx = x - w / 2 + (j + 0.5) * ww
                for krow in range(max(1, round(t / 9))):
                    m = max(1, round(t / 9))
                    hh = t / m
                    panel(
                        at,
                        facades,
                        xx,
                        y + side * (b / 2 + 0.09),
                        floor + krow * hh,
                        ww,
                        hh,
                        0,
                        3,
                        2,
                        2,
                    )
            for j in range(max(1, round(b / 10))):
                n = max(1, round(b / 10))
                bb = b / n
                for krow in range(max(1, round(t / 9))):
                    m = max(1, round(t / 9))
                    hh = t / m
                    panel(
                        at,
                        facades,
                        x + side * (w / 2 + 0.09),
                        y - b / 2 + (j + 0.5) * bb,
                        floor + krow * hh,
                        bb,
                        hh,
                        math.pi / 2,
                        3,
                        2,
                        2,
                    )
        for side in (-1, 1):
            surface(
                roofing,
                (
                    at(x - w / 2 - 1, y + side * (b / 2 + 1), floor + t),
                    at(x + w / 2 + 1, y + side * (b / 2 + 1), floor + t),
                    at(x + w / 2 - 2.2, y, floor + t + b * 0.67),
                    at(x - w / 2 + 2.2, y, floor + t + b * 0.67),
                ),
                w / 6,
                b / 8,
            )
        art.box(at(x, y, floor + t - 0.75), (w + 0.9, b + 0.9, 0.83), h, stone)

    chateau_block(0, 0, 31, 27, 64)
    chateau_block(-35, 1, 46, 21, 29)
    chateau_block(35, 1, 46, 21, 33)
    chateau_block(32, 23, 25, 26, 26)
    chateau_block(-39, 19, 28, 23, 24)
    for x, y, high in (
        (-57, -9, 31),
        (57, -8, 34),
        (-14, -12, 48),
        (14, -12, 49),
        (-52, 28, 26),
        (46, 32, 31),
    ):
        art.tube(at(x, y, baseline), 4.7, 4.7, high, brick, brick, 14, stone)
        art.tube(at(x, y, baseline + high), 5.5, 0.14, 14, green, green, 14, green)
    town.frontenac(art, light, at, h, baseline)
    for side in (-1, 1):
        panel(at, hotel, 0, side * 20, baseline, 159, 75, 0, 0, 1, 1)
    # A terraced masonry foundation ties the château to the rising street.
    for j in range(5):
        zz = baseline - j * 7 - 4
        art.box(at(0, 2, zz), (118 + j * 2.5, 67 + j * 2.5, 7.3), h, stone)
        for side in (-1, 1):
            surface(
                masonry,
                (
                    at(side * (59.2 + j * 1.25), -32 - j * 1.25, zz),
                    at(side * (59.2 + j * 1.25), 35 + j * 1.25, zz),
                    at(side * (59.2 + j * 1.25), 35 + j * 1.25, zz + 7.3),
                    at(side * (59.2 + j * 1.25), -32 - j * 1.25, zz + 7.3),
                ),
                14,
                2,
            )
        surface(
            masonry,
            (
                at(-59 - j * 1.25, -32 - j * 1.25, zz),
                at(59 + j * 1.25, -32 - j * 1.25, zz),
                at(59 + j * 1.25, -32 - j * 1.25, zz + 7.3),
                at(-59 - j * 1.25, -32 - j * 1.25, zz + 7.3),
            ),
            25,
            2,
        )
    for d, v in ((2342, 24), (2396, 14), (2444, 28), (2470, 18)):
        tree(d, v, 0 if d % 2 else 1, 13.2 + d % 4)
    for station in (3420, 5580):
        town.rampart(k, art, light, masonry, station)
        for side in (-1, 1):
            for j in range(8):
                tree(
                    station - 17 - j * 6,
                    side * (18 + j % 4 * 4),
                    (j + int(side > 0)) % 3,
                    16 + j % 3 * 2,
                )
                tree(station + 16 + j * 8, side * (17 + j % 3 * 4), j % 3, 14 + j % 5)
            for j in range(6):
                building(
                    station + 43 + j * 13, side * 19, 12.7, 8.9, 8.6 + j % 4, j % 3
                )
    town.promenade(k, art, light, 1 if pos(4630, 9)[0] > pos(4630)[0] else -1, deck)
    for d in range(4470, 4890, 12):
        tree(d, -15 - d % 17, (d // 12) % 3, 17 + d % 7)
    town.levis(light)
    # Exporter keeps a UV stream with named surfaces, even for painted ones.
    shore_mesh.uvs = [(0, 0)] * len(shore_mesh.verts)
    # Historic cannon silhouettes on the grassy wall walk.
    for d in range(5450, 5580, 21):
        at, h, z = site_at(d, 8)
        art.box(at(0, 0, z), (2.05, 1.45, 0.60), h, wood)
        beam(art, at(0, -0.75, z + 0.75), at(0, 1.92, z + 1.30), 0.39, 0.39, bronze)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.8,
    "chunks": {"Land": 1, "Ground": 1},
    "land": {"mid": 0x8D966F},
    "sky": [0xF6B083, 0xF3BCAC, 0xB792A6, 0x6A749D, 0x3A4568],
    "haze": 0xD2A493,
    "light": [0xFFE6C0, 2.66],
    "fill": [0xC6D6F2, 0xB97342],
    "sun_radius": 7,
    "sun_altitude": 0.24,
    "sun_azimuth": -0.92,
}
