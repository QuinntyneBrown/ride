"""Hiram Bingham road from the Urubamba to the citadel saddle."""

import math
from itertools import pairwise

from iten_landmarks import picture, pictured
from machupicchu_pass import ascent, crossing, understory
from machupicchu_saddle import overlooks
from worldkit import Painted, lin, smooth


def heading(distance):
    # scene-bend.ts counts clockwise, while Blender counts anticlockwise from +X.
    return -math.radians(60) * math.sin(distance / 48) * math.cos(distance / (2.7 * 48) + 1)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 2040
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = 0.033 + (s["level"] - mean) * 0.007 if 0 <= d < length else 0
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": heading(d),
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * grade,
            }
        )
        turn = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(turn)
        y += bc.STEP * math.sin(turn)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.7


def surface(road, st, length, col, bc):
    b = bc.Builder("HiramRoad", "terrain")
    b.colours = []
    for i, p in enumerate(road.s[:-1]):
        d = p["d"]
        t = 0x948475 if math.sin(d / 83) + math.sin(d / 41) > 0.73 else 0xBB956F
        if 40 <= d < 128:
            t = 0x545658
        if 3856 <= d < 3952:
            t = 0xEFDFB4
        # The slope at the centre line is the same for dirt, cobbles and deck.
        for a, c, tint in ((-3.45, -3.02, 0xAA9B86), (-3.02, 3.02, t), (3.02, 3.45, 0xAA9B86)):
            b.quad(road.at(i, a), road.at(i + 1, a), road.at(i + 1, c), road.at(i, c))
            b.colours.extend([lin(tint)] * 4)
    b.build(col)


def water_level(d):
    # The Urubamba falls away from the road as the road climbs.
    return 2028 - 0.0028 * min(max(0, d), 2870)


def bank(p, v):
    d = p["d"]
    span = smooth(27, 54, d) * (1 - smooth(114, 145, d))
    across = v + (38.5 * span)
    bed = water_level(d) - 2.3
    shoulder = p["z"] - 0.076
    if v < 0:
        # A shelf cut into the uphill bank carries the trail steps.
        steps = smooth(3871, 3884, d) * (1 - smooth(3908, 3927, d))
        shops = 1 - smooth(464, 505, d)
        setback = 5.3 + 8.4 * steps + 11 * shops
        opening = max(smooth(8110, 8270, d) * (1 - smooth(8570, 8760, d)), smooth(10145, 10269, d))
        height = 0.789 + 0.273 * math.cos(d / 20) + 0.158 * math.sin(d / 6)
        # The cut opens onto grass banks at the summit. Drop away behind
        # the crest rather than stretching a solid wall above the treeline.
        hill = max(0, -v - setback)
        earth = shoulder + min(hill, 52) * height * (1 - 0.967 * opening) - max(0, hill - 59) * 0.336
        return earth + (bed - earth) * smooth(3, 19, across)
    # Scour the channel near the foot of the climb. Higher up open up
    # the canyon, then lower the far ridge to reveal Huayna Picchu.
    near = 14 + 2 * math.cos(d / 89)
    deep = bed + (p["z"] - bed - 101) * smooth(2300, 3200, d)
    drop = deep + (shoulder - deep) * (1 - smooth(5.8, near + 24 * smooth(2300, 3200, d), across))
    opening = smooth(7800, 8150, d)
    wall = max(0, v - 83 + 11 * math.cos(d / 74)) * (0.89 + 0.18 * math.sin(d / 52) + 0.12 * math.cos(d / 19))
    ridge = 68 + 14 * math.cos(d / 39) + 6 * math.cos(d / 11) + 2.8 * math.sin(d / 7)
    return drop + min(ridge, wall) * (1 - 0.91 * opening) - max(0, v - 150) * 0.241


# For the first six metres the profile is perpendicular to the road. Keep
# the rest parallel to the gorge. Long radial profiles would cross in bends.
def ground(p, v):
    reach = max(-6, min(6, v))
    return p["x"] - reach * math.sin(p["h"]), p["y"] + v + reach * (math.cos(p["h"]) - 1), bank(p, v)


def land(r, col, theme, bc):
    b = bc.Builder("VilcanotaForest", "terrain")
    b.colours = []

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        across = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return bank(p, across)

    previous = None
    for p in r.s:
        row = []
        for v, c in (
            (-595, 0x35574D),
            (-144, 0x2A543A),
            (-50, 0x315E3A),
            (-24, 0x3C6043),
            (-12, 0x526844),
            (-6, 0x80863D),
            (-3.38, 0xA5835C),
            (3.38, 0x927456),
            (6, 0x6E7D43),
            (12, 0x456738),
            (22, 0x335537),
            (45, 0x396544),
            (73, 0x545542),
            (93, 0x476449),
            (145, 0x2E573F),
            (380, 0x31604D),
            (700, 0x3C6750),
        ):
            row.append((ground(p, v), lin(c)))
        if previous:
            for a, c, e, f in zip(previous, previous[1:], row[1:], row):
                b.quad(a[0], f[0], e[0], c[0])
                b.colours.extend((a[1], f[1], e[1], c[1]))
        previous = row
    b.build(col)
    return None, height


def river(k, water):
    previous = None
    for d in range(-76, 2880, 4):
        x, y, _ = k.road.pos(d)
        overpass = 47 * smooth(20, 45, d) * (1 - smooth(120, 144, d))
        left = 7 + 2 * math.cos(d / 89) - overpass
        row = []
        for v, t in ((left, 0x855B36), (left + 11, 0x956544), (34, 0x785139), (62, 0x916348), (102, 0x815838)):
            row.append(((x, y + v, water_level(d)), lin(t)))
        if previous:
            for a, b, c, e in zip(previous, previous[1:], row[1:], row):
                water.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        previous = row


def peak(art, x, y, z, width, depth, rise, seed):
    rings = []
    for j, (fraction, radius) in enumerate(
        ((0, 1), (0.26, 0.83), (0.50, 0.55), (0.69, 0.42), (0.85, 0.25), (0.97, 0.10), (1, 0.018))
    ):
        ring = []
        for n in range(21):
            a = n * math.tau / 21
            ripple = (
                1
                + 0.18 * math.cos(3 * a + seed)
                + 0.11 * math.sin(7 * a + seed)
                + 0.065 * math.cos(11 * a + 0.46 * j)
            )
            ring.append(
                (
                    x + width * (math.cos(a) * radius * ripple + (0.17 + 0.27 * math.sin(seed)) * fraction),
                    y + depth * math.sin(a) * radius * ripple,
                    z + rise * (fraction + 0.142 * radius * math.sin(5 * a + seed + j * 0.3)),
                )
            )
        rings.append(ring)
    for j, (bottom, top) in enumerate(pairwise(rings)):
        for n in range(21):
            m = (n + 1) % 21
            palette = (0x315D4A, 0x1A4A3A, 0x335C4C, 0x193F39, 0x295749)
            base = lin(palette[(n // 3 + j // 3 + seed) % 5])
            upper = lin(palette[(n // 3 + seed + 1) % 5])
            art.face((bottom[n], bottom[m], top[m], top[n]), (base, base, upper, upper))


def summit(k):
    # Follow the final curve as a short arc. The ends of the transparent
    # silhouette meet the folded valley slopes below the sightline.
    x, y, z = k.road.pos(10370)
    tx, ty, _ = k.road.pos(10414, 25)
    azimuth = math.atan2(ty - y, tx - x)
    image = pictured(k, "HuaynaPicchu")

    def column(index):
        u = index / 28
        angle = azimuth + (0.54 - u) * 1.183
        span = 534 + 55 * abs(0.5 - u)
        edge = 1 - smooth(0, 0.157, min(u, 1 - u))
        xx = x + span * math.cos(angle)
        yy = y + span * math.sin(angle)
        return ((xx, yy, z - 164 - 118 * edge), (xx, yy, z + 211 - 119 * edge), u)

    a, b, u = column(0)
    for n in range(1, 29):
        c, d, v = column(n)
        picture(image, (a, c, d, b), ((u, 0), (v, 0), (v, 1), (u, 1)))
        a, b, u = c, d, v


def forest(k, plants):
    rng = k.rng

    def plant(p, side, variety, high):
        x, y, z = ground(p, side)
        width = high * (0.86 if variety < 2 else 1.14)
        # Protect the riding corridor even at the ends of the crossed leaves.
        if k.road.tree.find((x, y, 0))[2] < 4.28 + 0.5 * width:
            return
        z -= max(0.23, high * 0.11)
        u = (variety % 2) * 0.5
        v = (1 - variety // 2) * 0.5
        yaw = rng.random() * math.pi
        for turn in (yaw, yaw + math.pi / 2):
            dx = width * 0.5 * math.cos(turn)
            dy = width * 0.5 * math.sin(turn)
            picture(
                plants,
                ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + high), (x - dx, y - dy, z + high)),
                ((u + 0.004, v + 0.004), (u + 0.496, v + 0.004), (u + 0.496, v + 0.496), (u + 0.004, v + 0.496)),
            )

    for p in k.s:
        d = p["d"]
        if 8220 < d < 8580 or d > 10160:
            plant(p, -rng.uniform(5.5, 8), 3 if d % 12 else 2, rng.uniform(0.84, 1.59))
            if d % 8 == 0:
                plant(p, -rng.uniform(11, 16), 1, rng.uniform(2.33, 4.6))
                plant(p, -rng.uniform(22, 44), 0, rng.uniform(5.6, 9.88))
            if d % 16 == 0 and (d < 10330 or d > 10480):
                plant(p, 6.714, 3, 1.64)
            continue
        if 25 < d < 150:
            if d % 8 == 0:
                plant(p, -rng.uniform(8.25, 15.91), 0, rng.uniform(22, 27))
            plant(p, -rng.uniform(39, 49), 0, rng.uniform(15, 24))
            plant(p, rng.uniform(84, 106), 0, rng.uniform(16, 23))
            continue
        for sign in (-1, 1):
            if sign == 1 and (1630 < d < 1860 or 3838 < d < 3975):
                if 3875 < d < 3940 and d % 8 == 0:
                    plant(p, sign * 9.58, 0, rng.uniform(7.43, 10.4))
                continue
            if sign < 0 and d < 462:
                continue
            if not (3850 < d < 3937 or 6170 < d < 6258):
                plant(p, sign * rng.uniform(5.45, 6.5), rng.choice((2, 3, 3)), rng.uniform(0.92, 2.24))
            if 3880 < d < 3915 and sign < 0:
                continue
            if d % 16 != 0:
                plant(p, sign * rng.uniform(6, 11.5), rng.choice((1, 1, 3, 2)), rng.uniform(2.42, 5.41))
            if d < 2750 and sign == 1:
                continue
            plant(p, sign * rng.uniform(10, 29), rng.choice((0, 0, 0, 1)), rng.uniform(8, 19))
            if 5830 < d < 6550 or d % 8 == 0:
                plant(p, sign * rng.uniform(23, 39), 0, rng.uniform(13, 26))
                plant(p, sign * rng.uniform(37, 54), 0, rng.uniform(17, 31))
            if 6030 < d < 6400:
                plant(p, sign * rng.uniform(8.6, 13.84), 0, rng.uniform(7, 14))
                plant(p, sign * rng.uniform(7.41, 9.14), 1, rng.uniform(3.4, 6.6))
        if d < 2970:
            plant(p, rng.uniform(89, 112), 0, rng.uniform(12, 20))


def scenery(k):
    art = Painted(k)
    far = Painted(k, "peaks")
    stone = Painted(k)
    stone.b = type(k.B["terrain"])("IncaAshlar", "terrain")
    stone.b.colours = []
    k.B["IncaAshlar"] = stone.b
    for d in range(-70, 10890, 610):
        x, y, z = k.road.pos(d)
        for side in (-1, 1):
            peak(
                far,
                x,
                y + side * (1220 + 95 * math.cos(d / 287)),
                z - 380,
                790,
                490,
                636 + 156 * math.cos(d / 514 + side),
                d % 17,
            )
    # Forested granite shoulders on alternate spurs recede into low clouds.
    for d in range(-84, 11500, 264):
        x, y, z = k.road.pos(d)
        for s in (-1, 1):
            rise = 331 + 62 * math.cos(d / 108 + s) + 39 * math.sin(d / 49)
            if d > 7800:
                rise *= 0.739
            if d > 10100 and s == 1:
                continue
            peak(
                far,
                x,
                y + s * (426 + 56 * math.sin(d / 189)),
                z - 185,
                159 + 38 * math.cos(d / 96),
                151,
                rise,
                d % 13,
            )
    for i in range(-3, 4):
        # A lower spur on the approach side closes the mountain's western slope.
        x, y, z = k.road.pos(10370)
        peak(
            far,
            x + 65 + 74 * i,
            y + 390 + 12 * math.sin(i * 2),
            z - 182,
            217,
            124,
            289 + 32 * math.sin(i * 1.78),
            46 + i,
        )
    river(k, Painted(k, "sea"))
    summit(k)
    plants = pictured(k, "YungasPlants")
    crossing(k, art, stone, water_level, plants, far)
    ascent(k, art, stone)
    overlooks(k, art, stone)
    forest(k, plants)
    understory(k, art, plants)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": surface,
    "terrain": {"sea": False},
    "land": {"mid": 0x416041},
    "road_half_width": 3.15,
    "sky": [0xF9F1D4, 0xB5DAD8, 0x87C3CF, 0x478FBC, 0x186795],
    "haze": 0xADCFCF,
    "light": [0xFFF1CA, 2.06],
    "fill": [0xCFEEFF, 0x9DB76E],
    "sun_radius": 17,
    "sun_altitude": 0.89,
    "sun_azimuth": 0.47,
}
