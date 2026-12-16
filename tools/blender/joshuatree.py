"""Park Boulevard on the tilted Mojave plain below the Little San Bernardino Mountains."""

import math
from itertools import pairwise

from joshuatree_camp import campground
from joshuatree_plants import plants
from worldkit import Painted, lin, smooth


def heading(d):
    return (
        0.32 * math.sin(d / 1400) + 0.24 * math.sin(d / 287) + 0.14 * math.cos(d / 163)
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    slopes = []
    z = 1216
    for s in stages:
        g = (s["level"] - mean) * 0.006
        slopes.append((s["from"], s["to"], z, g))
        z += g * (s["to"] - s["from"])
    x = y = 0
    points = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, h, g = next((p for p in slopes if d < p[1]), slopes[-1])
        points.append(
            {
                "x": x,
                "y": y,
                "z": h + (min(b, max(a, d)) - a) * g,
                "h": heading(d),
                "k": heading(d + 0.5) - heading(d - 0.5),
                "d": d,
                "g": g * 100,
            }
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
    return points, stages, length, mean, 0.6


def relief(d, left):
    # Close the gap below the gravel. Climbing aprons are nearly level with the pavement.
    span = abs(left)
    sand = -0.055 + 0.026 * math.sin(0.36 * d + left) * smooth(5, 12, span)
    if left < 0:
        wash = smooth(5, 9, span) * (1 - smooth(14, 24, span))
        sand -= 0.64 * wash * (1 - smooth(3, 10, abs(d - 17652)))
    desert = 3.7 * math.sin(d / 61 + left / 16) + 1.8 * math.cos(d / 19 - left / 10)
    desert += 10 * math.sin(d / 138 + left / 78) + 3 * math.cos(d / 37 - left / 44)
    return sand + smooth(13, 128, span) * desert


def land(road, col, theme, bc):
    def height(x, y):
        _, i, _ = road.tree.find((x, y, 0))
        p = road.s[i]
        a, b = x - p["x"], y - p["y"]
        c, s = math.cos(p["h"]), math.sin(p["h"])
        u, left = a * c + b * s, b * c - a * s
        return p["z"] + u * p["g"] / 100 + relief(p["d"] + u, left)

    b = bc.Builder("MojaveSand", "terrain")
    b.colours = []
    prev = None
    offsets = (3.8, 6, 9, 14, 21, 32, 51, 87, 150, 240, 395, 610, 1000, 1600)
    sides = tuple(-s for s in reversed(offsets)) + offsets
    for i in range(len(road.s)):
        d = road.s[i]["d"]
        # Use the road samples in the foreground so neither shoulder lifts at a grade change.
        if (
            i % 3
            and i != len(road.s) - 1
            and not (
                any(abs(d - m) < 65 for m in (105, 4272, 9818, 12396, 17652, 22334))
                or road.s[max(0, i - 3)]["g"]
                != road.s[min(i + 3, len(road.s) - 1)]["g"]
            )
        ):
            continue
        row = []
        for off in sides:
            x, y, z = road.at(i, off, relief(d, off))
            grain = math.cos(d / 3 + off * 1.8) + 0.65 * math.sin(d / 52 - off * 0.3)
            patch = (
                0.28 * math.sin(d / 21 + off * 0.22)
                + 0.5 * math.cos(d / 80 - off * 0.13)
                + 0.24 * grain
            )
            c = lin(
                0xDDB683 if patch > 0.38 else 0x785351 if patch < -0.56 else 0xB48869
            )
            if abs(off) > 90:
                c = lin(0x936668 if patch < 0 else 0xC99A7A)
            # Occlusion where the sand meets the big walls. The sun grazes the tilted
            # slabs behind the camper and leaves alternating ribbons of amber and shade.
            if 5 < abs(off) < 72:
                for m, bank, reach, width in (
                    (4271, 15, 16, 8),
                    (9815, 15, 13, 9),
                    (12395, 15, 14, 9),
                    (12399, -24, 38, 19),
                    (4263, -31, 18, 13),
                ):
                    dist = ((d - m) / reach) ** 2 + ((off - bank) / width) ** 2
                    if dist < 1.7:
                        c = shade(c, 0.21 + 0.79 * smooth(0, 1.7, dist))
            row.append(((x, y, z), c))
        if prev:
            for j, (a, h, c, e) in enumerate(zip(prev, prev[1:], row[1:], row)):
                # A long sand quad across the lane can overtake the final grade break.
                # End each side under its own gravel shoulder.
                if j == len(offsets) - 1:
                    continue
                b.quad(a[0], e[0], c[0], h[0])
                b.colours.extend((a[1], e[1], c[1], h[1]))
        prev = row
    return b.build(col), height


def pavement(road, st, length, col, bc):
    b = bc.Builder("Road", "terrain")
    b.colours = []
    bands = (
        (-4.74, -3.6, 0xBE926A),
        (-3.6, -3.47, 0xF1DCC1),
        (-3.47, -0.17, 0x545362),
        (-0.17, -0.06, 0xFFCF46),
        (-0.06, 0.06, 0x524E53),
        (0.06, 0.17, 0xFFCF46),
        (0.17, 3.47, 0x545362),
        (3.47, 3.6, 0xF1DCC1),
        (3.6, 4.74, 0xBE926A),
    )
    for i in range(len(road.s) - 1):
        for l, r, c in bands:

            def edge(index, lane):
                if abs(lane) < 4:
                    return road.at(index, lane)
                width = lane + 0.15 * math.sin(index * 0.71 + lane)
                return road.at(index, width, -0.082)

            b.quad(edge(i, l), edge(i + 1, l), edge(i + 1, r), edge(i, r))
            b.colours.extend([lin(c)] * 4)
    b.build(col)


def shade(value, amount):
    return tuple(min(1, channel * amount) for channel in value[:3]) + (1,)


def join(stone, prev, line):
    for a, b, c, e in zip(prev, prev[1:], line[1:], line):
        # The GLB assembler skips quads with two coincident corners. Fan a triangle
        # into each pole so the closing ring survives vertex welding.
        if math.dist(a[0], b[0]) < 0.0001:
            face = (a, c, e)
        elif math.dist(c[0], e[0]) < 0.0001:
            face = (a, b, c)
        else:
            face = (a, b, c, e)
        stone.face([p for p, _ in face], [tint for _, tint in face])


def block(stone, base, size, seed, roll=0, detail=10):
    """Monzogranite blocks split along inclined joints. Exfoliated corners round faster."""
    x, y, z = base
    width, depth, tall = size
    yaw = 0.22 * math.sin(seed)
    s, c = math.sin(yaw), math.cos(yaw)

    def rounded(v):
        return math.copysign(abs(v) ** (0.54 + 0.12 * math.sin(seed)), v)

    prev = None
    faces = detail // 2 + 1
    sunny = lin(0xFFD09B if seed % 2 < 1 else 0xF9C48B)
    shadow = lin(0x926260)
    for i in range(faces + 1):
        lat = (i / faces - 0.5) * math.pi
        line = []
        for j in range(detail + 1):
            a = j / detail * math.tau
            # Follow one family of joints across the crown. Blacken the toe below the rounded lip.
            u = rounded(math.cos(lat) * math.cos(a))
            v = rounded(math.cos(lat) * math.sin(a))
            h = rounded(math.sin(lat))
            bulge = (
                1
                + 0.085 * math.sin(seed + 3 * a + 2 * lat)
                + 0.048 * math.cos(5 * a - 4 * lat + seed)
            )
            xx = width * (u * bulge + 0.11 * h * math.sin(seed * 3))
            yy = depth * (v * bulge + 0.08 * h * math.cos(seed * 3))
            xx, yy = c * xx - s * yy, s * xx + c * yy
            zz = tall * (1 + h + 0.045 * math.sin(seed + u * 3 - v * 2)) + roll * (
                xx + 0.42 * yy
            )
            light = (0.62 * math.cos(a + yaw) - 0.72 * math.sin(a + yaw)) * math.cos(
                lat
            ) + 0.57 * h
            sun = smooth(-0.04, 0.34, light)
            tone = (
                0.29
                + 0.73 * smooth(-0.91, 0.47, h)
                + 0.13 * math.sin(21 * v + seed + 5 * h)
            )
            tone *= 1 - 0.64 * math.exp(-(((u + 0.24 * h - 0.35) / 0.083) ** 2))
            tone *= 1 - 0.52 * math.exp(-(((h + 0.17 * v + 0.42) / 0.09) ** 2))
            rgb = tuple(
                (sh + (hi - sh) * sun) * tone for sh, hi in zip(shadow[:3], sunny[:3])
            ) + (1,)
            line.append(((x + xx, y + yy, z + zz), rgb))
        if prev:
            join(stone, prev, line)
        prev = line


def skull(k, stone):
    """Sample the weathered face in metres from the bridge so the hollows stay distinct at a distance."""
    origin = k.road.pos(9818, 12.3)
    a = heading(9818) + math.pi / 8
    c, s = math.cos(a), math.sin(a)

    def point(x, depth, height):
        return (
            origin[0] + s * x + c * depth,
            origin[1] - c * x + s * depth,
            origin[2] + height,
        )

    pale = lin(0xFFCA8B)
    granite = lin(0xB77861)
    prev = None
    for i in range(69):
        v = i / 34 - 1
        # Slightly leaning wedge with a rounded brow and a broad low cheek.
        z = 5.15 + 6.16 * v
        width = 5.13 * max(0, 1 - abs(v) ** 2.35) ** 0.41 * (1 - 0.15 * v)
        row = []
        for j in range(89):
            u = j / 44 - 1
            x = width * u * (1 + 0.033 * math.cos(2.2 * z + u)) + v * 0.62
            y = (
                z
                - 0.53 * u * (1 - v * v)
                + 0.12 * math.sin(x * 1.5 + z) * u * (1 - v * v)
            )
            hull = (max(0, 1 - u * u) * max(0, 1 - v * v)) ** 0.38

            def pocket(cx, cy, rx, ry, x=x, y=y):
                q = ((x - cx) / rx) ** 2 + ((y - cy + 0.21 * (x - cx)) / ry) ** 2
                return math.exp(-1.1 * q * q)

            sockets = pocket(-1.7, 5.95, 1.22, 1.04) + pocket(1.65, 5.15, 1.44, 0.98)
            nose = pocket(0.25, 3.45, 0.59, 0.83)
            hollow = 2.48 * sockets + 1.73 * nose
            nose_tip = pocket(0, 5, 0.65, 1.14)
            lip = pocket(-2.1, 7.19, 2, 0.30) + pocket(2.1, 6.38, 1.83, 0.31)
            depth = hull * (
                -4.22
                - 0.36 * math.sin(x * 0.96 + v * 3)
                - 0.51 * nose_tip
                - 0.24 * lip
                + hollow
            )
            depth += hull * 0.18 * math.sin(x * 1.9 + z * 1.7)
            rind = smooth(-0.2, 0.62, u + v * 0.65 + 0.14 * math.sin(z + x))
            skin = tuple(g + (p - g) * rind for g, p in zip(granite[:3], pale[:3])) + (
                1,
            )
            tone = (0.54 + 0.47 * smooth(-0.85, 0.32, v) + 0.12 * lip) * (
                1 - (0.91 + 0.07 * math.sin(3 * y + x)) * smooth(0.27, 2.16, hollow)
            )
            tone *= (
                1
                + 0.21 * math.cos(3.3 * y + x) * smooth(0.1, 0.9, hollow)
                + 0.12 * math.sin(0.8 * y + 1.6 * x)
            )
            # Exfoliation seam above the right eye and runoff below each socket.
            seam = x + 0.24 * y - 4.74 + 0.068 * math.cos(4.7 * y)
            tone *= 1 - 0.63 * math.exp(-((seam / 0.085) ** 2))
            for track, top in ((-1.53, 5.24), (1.75, 4.59), (0.227, 3.01)):
                delta = x - track + 0.17 * math.sin(y * 1.57 + track)
                runnel = math.exp(-((delta / 0.27) ** 2)) * (
                    1 - smooth(0, 0.16, y - top)
                )
                depth += 0.14 * hull * runnel
                tone *= 1 - 0.35 * runnel
            row.append((point(x, depth, y), shade(skin, tone)))
        if prev:
            join(stone, prev, row)
            # A solid back slopes down into the boulders on the trail side.
            for end in (0, -1):
                stone.face(
                    [prev[end][0], row[end][0], point(0, 4.2, 4.9)], [lin(0xB48569)] * 3
                )
        prev = row
    # Continue the crown into a curved rear shoulder, behind the deepest socket.
    block(stone, point(0, 1.78, -1.35), (3.24, 3.16, 6.02), 1.29, 0.07, 22)
    for along, left, lift, rx, ry, height, tilt in (
        (-4, 15, -0.93, 3.4, 3.8, 1.56, 0.22),
        (1, 9.6, -1, 3.9, 2.25, 1.44, 0.09),
        (4.5, 14, -1, 3.5, 3.8, 2.35, 0.21),
        (8, 20, -1, 5.4, 5.8, 3.58, 0.31),
        (-4, 22, -1, 4.6, 5.15, 3.54, 0.31),
        (0, 32, -1, 5.5, 7.1, 4.7, 0.15),
        (13, 29, -1, 8.3, 5.1, 6.7, 0.25),
        (18, 35, 6, 5.2, 5.3, 3.23, 0.22),
    ):
        block(
            stone,
            k.road.pos(9818 + along, left, lift),
            (rx, ry, height),
            left + rx,
            tilt,
            16,
        )


def wall(k, stone, d):
    """The front is the climbers' local XY plane. Return both ends to a continuous rear face."""
    x, y, z = k.road.pos(d, 10.64)
    c, s = math.cos(heading(d)), math.sin(heading(d))

    def p(u, v, h):
        return x + u * c - v * s, y + u * s + v * c, z + h

    previous = None
    for i in range(24):
        h = -1 + i * 0.42
        taper = smooth(5, 9, h)
        lo = -7.3 + 0.2 * math.sin(h * 0.9) + 2.8 * taper
        hi = 7.38 + 0.26 * math.cos(h * 0.85) - 3 * taper
        joint = 0.14 * h + 0.23 * math.sin(1.2 * h)
        row = []
        # Deepest crevice and the small granite flake to the left take the rope.
        for u, back, tint in (
            (lo, 2.56, 0x885E58),
            (lo + 0.68, 0.91, 0xAB7764),
            (-3.65 + 0.19 * h, 0.23, 0xDA9868),
            (-2.82 + 0.22 * h, 0.7, 0x946454),
            (-2.68 + 0.22 * h, 0.21, 0xEFAD77),
            (joint - 0.22, 0.27, 0xE2A578),
            (joint - 0.058, 0.24, 0xFFCB8F),
            (joint, 0.48, 0x522F2C),
            (joint + 0.09, 0.29, 0x61423F),
            (joint + 0.31, 0.23, 0xE7A473),
            (3.7 - 0.16 * h, 0.52, 0xFFCF91),
            (hi - 0.85, 1.15, 0xCB875F),
            (hi, 2.45, 0xEDB16D),
            (hi - 0.5, 6.31, 0xA17867),
            (hi - 1.5, 8.4, 0xAB7860),
            (lo + 1.68, 8.26, 0xA97359),
            (lo - 0.07, 6, 0x825954),
        ):
            # Pull the far corners back towards the summit and break up the slab's edge.
            v = back + 0.075 * math.sin(3 * h + u) + 1.05 * taper * taper
            crown = h - 0.042 * u * u * taper + 0.085 * math.sin(u * 0.77 + h)
            tone = (0.48 + 0.53 * smooth(-0.28, 3.44, h)) * (
                0.85 + 0.13 * math.cos(2 * h + u) + 0.053 * math.sin(h * 4.9 - u * 0.84)
            )
            # Cross-joints break up the face of the slab on either side of the crack.
            split = math.exp(
                -(((h + 0.28 * u + 0.059 * math.sin(u * 2.4) - 4.22) / 0.127) ** 2)
            )
            exposure = smooth(0.8, 2.6, abs(u)) * split
            row.append(
                (
                    p(u, v + exposure * 0.093, crown),
                    shade(lin(tint), tone * (1 - 0.62 * exposure)),
                )
            )
        row.append(row[0])
        if previous:
            join(stone, previous, row)
        previous = row
    for a, b in pairwise(previous):
        stone.face([a[0], b[0], p(0.74, 3.91, 9.17)], [a[1], b[1], lin(0xFFCE97)])
    for j in range(7):
        h = 2.35 + j * 0.39
        u = 0.46 + (0.38 if j % 2 else -0.37)
        block(stone, p(u, 0.23, h), (0.19, 0.13, 0.071), j, 0.12, 8)
    for u, v, rx, ry, rz in (
        (-7.6, 6.2, 4, 3.8, 2.85),
        (6.5, 8.3, 4.9, 3.5, 4),
        (-5, 11, 5, 5.6, 5.26),
        (-0.8, 13.3, 7, 4.8, 4.4),
        (8.2, 3.8, 1.6, 2.3, 2.26),
        (-8, 2, 2.32, 2.3, 1.52),
    ):
        block(stone, p(u, v, -0.9), (rx, ry, rz), u + 0.07 * d, 0.13, 14)


def formations(k, stone):
    wall(k, stone, 4272)
    wall(k, stone, 12396)
    skull(k, stone)
    # Three high lobes of Intersection Rock and spalling slabs at its base.
    for d, left, bottom, w, deep, h, tilt in (
        (4262, 37, -3, 9, 11, 11, 0.22),
        (4273, 42, -3, 10, 13, 15, 0.12),
        (4282, 35, -3, 9.4, 11, 17, -0.14),
        (4293, 38, -2, 8.9, 13, 14, -0.18),
        (4296, 32, 13, 7.6, 8, 4.4, -0.24),
        (4308, 41, -2, 11, 11, 8, -0.23),
        (4286, 23, -2, 7, 4, 8, 0.27),
        (4293, 27, -2, 4, 5, 6, 0.38),
        (4268, 27, -2, 5, 5, 6, 0.14),
        (4257, 20, -2, 5, 6, 4, 0.22),
    ):
        block(stone, k.road.pos(d, left, bottom), (w, deep, h), left + d, tilt, 22)
    # Broken talus lapping against the base of the walls. Keep the approach and
    # the belayer's landing clear. A few low rocks mark the entrance turnout.
    for m, bank in ((105, -13), (4262, 11), (9811, 13), (12386, 12), (12414, -21)):
        for j in range(24):
            d = m - 4.8 + 4.4 * math.sin(j * 1.631)
            left = bank + 2.41 * math.cos(j * 3.27)
            x, y, _ = k.road.pos(d, left)
            radius = 0.71 + 0.57 * math.cos(j * 1.617)
            block(
                stone,
                (x, y, k.height_at(x, y) - radius * 0.23),
                (radius, radius * 0.74, radius * 0.36),
                d * 2.43,
                0.22 * math.sin(j),
            )
    # Stacked and tilted plates, aligned along common diagonal joints above the tent pads.
    for d, off in (
        (12378, -34),
        (12399, -32),
        (12407, -24),
        (12420, -27),
        (12440, -32),
        (12413, 29),
    ):
        for j in range(4):
            x, y, z = k.road.pos(d + j * 1.29, off + j * 0.52)
            block(
                stone,
                (x, y, z - 2 + j * 3.65),
                (10 - j * 0.92, 6.63 - j * 0.55, 2.52),
                d + j,
                0.32,
                16,
            )


def scenery(k):
    art = Painted(k)
    k.B["MojaveGranite"] = type(k.B["terrain"])("MojaveGranite", "terrain")
    stone = Painted(k, "MojaveGranite")
    rng = k.rng
    formations(k, stone)
    # Low washes open up below the Wonderland. Keep isolated outcrops between the boulder fields.
    for d0 in (
        165,
        660,
        1485,
        2267,
        2900,
        3570,
        4230,
        4480,
        5161,
        5936,
        7110,
        8000,
        8980,
        9792,
        10030,
        10853,
        11550,
        12380,
        12650,
        13760,
        14620,
        15150,
        16200,
        19010,
        21100,
    ):
        for j in range(18):
            d = d0 + rng.uniform(-97, 114)
            side = rng.choice((-1, 1))
            near = d < 15800 and abs(d - 17652) > 140
            off = side * rng.uniform(22 if near else 125, 111 if near else 235)
            if (side > 0 and any(abs(d - m) < 48 for m in (4272, 9818))) or abs(
                d - 12396
            ) < 65:
                continue
            if abs(d - 105) < 37 and side < 0:
                continue
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y)
            scale = rng.uniform(2, 8.4) if near else rng.uniform(5, 14)
            tilt = rng.uniform(-0.26, 0.3)
            block(stone, (x, y, z - 2), (scale * 1.3, scale, scale * 0.91), d, tilt)
            if j % 3 == 0:
                block(
                    stone,
                    (x, y + 0.23 * scale, z + scale * 1.25 - 2),
                    (scale, scale * 0.78, scale * 0.55),
                    d + 1,
                    tilt,
                )
    campground(k, art)
    plants(k, stone)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": pavement,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0xC9AC88},
    "road_half_width": 3.6,
    "chunks": {"Land": 1},
    "sky": [0xFFCE87, 0xFFA96A, 0xD78085, 0x827CB2, 0x414A86],
    "haze": 0xC98D83,
    "light": [0xFFDAA2, 2.78],
    "fill": [0xE6D6E8, 0xD6A478],
    "sun_altitude": 0.16,
    "sun_azimuth": -0.85,
}
