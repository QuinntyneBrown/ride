"""Higashiyama, the Lake Biwa canal and the cherry trees of Tetsugaku-no-michi."""

import bisect
import math
import sys
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, pictured
from mathutils import Vector
from worldkit import Painted, lin, smooth


def heading(d):
    return (
        0.17 * math.sin(d / 305)
        + 0.10 * math.cos(d / 119)
        + 0.16 * (smooth(3000, 3200, d) - smooth(3500, 3660, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 73
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (stage["level"] - mean) * 0.0019 if 0 <= d < length else 0
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": heading(d),
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": grade * 100,
            }
        )
        z += grade * bc.STEP
        x += math.cos(heading(d + bc.STEP / 2)) * bc.STEP
        y += math.sin(heading(d + bc.STEP / 2)) * bc.STEP
    return rows, stages, length, mean, 0.19


def surface(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    path = bc.Builder("KyotoGravel", "terrain")
    path.colours = []
    curbs = bc.Builder("CanalCoping", "terrain")
    curbs.colours = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]

        def panel(a, b, z, colour, mesh=curbs, i=i):
            mesh.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, b, z), r.at(i, b, z))
            mesh.colours.extend([lin(colour)] * 4)

        # A clear riding line between two long strips of former tram paving.
        panel(-0.391, 0.391, 0, 0xCBBA9E, path)
        for side in (-1, 1):
            tone = (i + (1 if side > 0 else 0)) % 4
            panel(side * 0.391, side * 1.094, 0, (0xC9BEAD, 0xD7CDBF, 0xD1C2AD, 0xC5BFB5)[tone])
            panel(side * 1.094, side * 1.56, 0, 0xCDBDA5, path)
            panel(side * 1.56, side * 1.82, 0.016, 0xA79C8D)
            for a, b, h in ((0.391, 1.094, 0.008), (1.56, 1.82, 0.024)):
                curbs.quad(
                    r.pos(d, a * side, h),
                    r.pos(d + 0.028, a * side, h),
                    r.pos(d + 0.028, b * side, h),
                    r.pos(d, b * side, h),
                )
                curbs.colours.extend([lin(0x867C6F)] * 4)
        panel(1.82, 2.319, 0.004, 0xC3B291, path)
        panel(2.319, 2.68, 0.018, 0x968F80)
        panel(7.53, 7.93, 0.014, 0xB5AA94)
        panel(-1.82, -3.07, 0.006, 0xCBBB9C, path)
        if 7456 <= d < 7488:
            panel(-3.07, -10.94, -0.013, 0x978371, path)
        # The broad court extends from the path to the foot of the Sanmon.
        if 76 <= d < 120:
            for off in (3.07, 5.07, 7.07, 9.07, 11.07, 13.07, 15.07, 17.07, 19.07, 21.07):
                panel(-off, -off - 2, 0.004, 0xC5B298 if off < 7 else 0xABA397)
                curbs.quad(
                    r.pos(d, -off, 0.014),
                    r.pos(d + 0.029, -off, 0.014),
                    r.pos(d + 0.029, -off - 2, 0.014),
                    r.pos(d, -off - 2, 0.014),
                )
                curbs.colours.extend([lin(0x908778)] * 4)
    path.build(col)
    curbs.build(col)


def terrain(r, col, theme, bc):
    land = bc.Builder("KyotoGardens", "terrain")
    land.colours = []
    centres = [s["x"] for s in r.s]

    def height(p, off):
        if 2.55 <= off <= 7.73:
            return p["z"] - 2.39
        hills = smooth(42, 460, abs(off)) * (
            16 + 14 * math.sin(p["d"] / 286 + off / 155) + 8 * math.cos(off / 91)
        )
        if off < -70:
            hills += smooth(70, 690, -off) * (130 + 54 * math.cos(p["d"] / 455) + 33 * math.cos(p["d"] / 38))
        return p["z"] - 0.055 + hills

    def height_at(x, y):
        i = min(len(centres) - 1, bisect.bisect_left(centres, x))
        for _ in range(2):
            p = r.s[i]
            along = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
            i = r.index(p["d"] + along)
        p = r.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return height(p, off)

    last = None
    for i in range(0, len(r.s), 2):
        p = r.s[i]
        row = []
        for off in (
            -1000,
            -650,
            -380,
            -190,
            -82,
            -40,
            -22,
            -4.08,
            -3,
            -1,
            1,
            2.45,
            2.6,
            3.2,
            7.1,
            7.72,
            7.8,
            8.2,
            11,
            18,
            35,
            89,
            210,
            500,
        ):
            x, y, _ = r.at(i, off)
            shade = math.sin(p["d"] / 119 + off * 0.083)
            c = 0x38634A if shade > 0.3 else 0x688649 if shade > -0.24 else 0x38514B
            if abs(off) < 2.5:
                c = 0xA6A184
            row.append(((x, y, height(p, off)), lin(c)))
        if last:
            for panel, (a, b, c, e) in enumerate(zip(last, last[1:], row[1:], row)):
                if 10040 < p["d"] <= 10072 and panel == 6:
                    continue
                land.quad(a[0], e[0], c[0], b[0])
                land.colours.extend((a[1], e[1], c[1], b[1]))
        last = row
    return land.build(col), height_at


def canal(k):
    walls = pictured(k, "KyotoCanal")
    water = pictured(k, "KyotoWater")
    for i, p in enumerate(k.road.s[:-1]):

        def at(end, off, z, i=i):
            return k.road.at(i + end, off, z)

        for upper, lower in ((2.54, 3.08), (7.75, 7.15)):
            picture(
                walls,
                (at(0, lower, -2.35), at(1, lower, -2.35), at(1, upper, 0.01), at(0, upper, 0.01)),
                ((0, 0), (1, 0), (1, 1), (0, 1)),
            )
        picture(
            water,
            (at(0, 3, -1.43), at(1, 3, -1.43), at(1, 7.3, -1.43), at(0, 7.3, -1.43)),
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )


def stone_crossing(k, art):
    """An open balustrade, two abutments and a thin curved soffit."""
    d = 3285.53
    yaw = heading(d)
    p = frame(k, d, 0, yaw)

    def stone(s, v, z, w, b, h, c):
        art.box(p(s, v, z), (w, b, h), yaw, lin(c))

    granite = 0xA39E96
    edge = 0xC1BAB1
    shadow = 0x5D5952
    for side in (-1, 1):
        along = 1.34 * side
        bank = 5.15 + 2.46 * side
        stone(0, bank, -1.8, 3.49, 0.561, 1.88, 0x6D705F)
        stone(0, bank, -0.61, 3.64, 0.753, 0.441, 0x838172)
        for v in (2.69, 7.61):
            stone(along, v, 0.074, 0.582, 0.589, 1.18, granite)
            stone(along, v, 0.063, 0.671, 0.679, 0.263, 0x827C70)
            stone(along, v, 1.184, 0.659, 0.65, 0.122, 0x86837E)
            stone(along, v, 1.306, 0.769, 0.751, 0.103, edge)
            stone(along + 0.294 * side, v, 0.479, 0.036, 0.28, 0.592, 0x3B4642)
            for j in range(4):
                stone(along + 0.317 * side, v, 0.578 + 0.119 * j, 0.014, 0.128, 0.027, 0xC9AA62)
        for v in (3.44, 4.01, 4.58, 5.15, 5.72, 6.29, 6.86):
            stone(along, v, 0.341, 0.192, 0.181, 0.636, granite)
        stone(along, 5.15, 0.162, 0.298, 4.574, 0.231, 0x918B81)
        stone(along, 5.15, 0.956, 0.355, 4.514, 0.165, granite)
        stone(along, 5.15, 1.121, 0.374, 4.52, 0.042, edge)
        for j in range(-5, 5):
            y = j * 0.47 + 5.15

            def sag(v):
                return -0.211 - 0.272 * ((v - 5.15) / 2.4) ** 2

            x = side * 1.618
            art.face(
                (p(x, y, sag(y)), p(x, y + 0.47, sag(y + 0.47)), p(x, y + 0.47, 0.113), p(x, y, 0.113)),
                (lin(shadow), lin(shadow), lin(edge), lin(edge)),
            )
            beam(art, p(x, y, sag(y)), p(x, y + 0.47, sag(y + 0.47)), 0.097, 0.083, lin(0xB3AA96))
    stone(0, 5.15, -0.217, 3.19, 5.788, 0.304, shadow)
    for j in range(9):
        stone(0, 2.68 + 0.6175 * j, 0.075, 3.25, 0.604, 0.072, 0xB5AB97 if j % 2 else 0xC1B9AD)
    for j in range(5):
        stone(0, 8.322 + 0.991 * j, -0.151, 3.26, 0.973, 0.247, 0xBAB19F)
    # The front of a narrow townhouse sits in the opening beyond the bridge.
    yaw2 = yaw - 0.052
    f = frame(k, d + 1.2, 14.88, yaw2)
    art.box(f(0, 0, -0.177), (9.29, 5.1, 5.61), yaw2, lin(0xB39471))
    art.roof(f(0, 0, 5.426), 9.87, 5.72, 1.536, yaw2, lin(0x414852))
    art.box(f(0, -2.577, 0.08), (8.8, 0.272, 2.57), yaw2, lin(0x44372E))
    art.box(f(0, -2.933, 2.638), (9.84, 1.28, 0.19), yaw2, lin(0x4A4843))
    for j in range(-14, 15):
        x = j * 0.306
        art.box(f(x, -2.777, 0.04), (0.082, 0.102, 2.62), yaw2, lin(0x95643F))
    for j in range(-4, 5):
        x = j * 0.96
        art.box(f(x, -2.584, 3.186), (0.756, 0.092, 1.493), yaw2, lin(0x32353A))
        for s in (-1, 1):
            art.box(f(x + s * 0.161, -2.662, 3.187), (0.052, 0.048, 1.501), yaw2, lin(0xB28355))
    for j in (-1, 0, 1):
        art.box(f(j * 0.561, -2.899, 1.657), (0.548, 0.044, 0.725), yaw2, lin(0x872D32))


def crossings(k, art):
    stone_crossing(k, art)
    for at in (3280, 5420):
        for j in range(-3, 10):
            d = at + j * 5.191
            foliage(
                art, k.road.pos(d, -10, 1.45), (4.81, 3.6, k.rng.uniform(2.81, 4.131)), 0x315646, 0x89AD54, j
            )
        for j in range(9):
            d = at - 22 + 9 * j
            for m, off in enumerate((8.63, -5.74)):
                if off > 0 and ((at == 3280 and 3280 < d < 3292) or 5447 < d < 5458):
                    continue
                if off < 0 and 5415 < d < 5428:
                    continue
                flowering_tree(k, art, d - 2 * m, off, k.rng.uniform(0.94, 1.171), j + 3 * m, j == 7)
        for j in range(-21, 68):
            d = at + j
            for off in (8.576, -3.87):
                if off > 0 and (3283 < d < 3289 or 5449 < d < 5455):
                    continue
                if off < 0 and 5420 < d < 5427:
                    continue
                h = k.rng.uniform(0.568, 0.989)
                foliage(art, k.road.pos(d, off, 0.066), (1.15, 0.771, h), 0x34573D, 0x9EBA48, j)
        for j in range(-2, 8):
            d = at + j * 8
            if 3278 < d < 3296:
                continue
            h = k.rng.uniform(1.61, 3.26)
            foliage(art, k.road.pos(d, 14.616, 0.466), (6.23, 4.779, h), 0x225B46, 0x89B457, j)
    for i in range(1141):
        d = 3284 - 5.6 * k.rng.random() ** 2
        lane = k.rng.uniform(3.59, 6.937)
        if 4.186 < lane < 5.38 and i % 4:
            continue
        x, y, z = k.road.pos(d, lane, -1.411 + 0.015 * k.rng.random())
        r = k.rng.uniform(0.051, 0.113)
        art.face(
            ((x - r, y, z), (x, y - r * 0.56, z), (x + r, y, z), (x, y + r * 0.484, z)),
            (lin(k.rng.choice((0xE393AC, 0xFFC7DB, 0xFAD6CE, 0xFFEADD))),) * 4,
        )


def bridge(k, art, d):
    yaw = heading(d)
    stone = lin(0x9A9D95)
    for side in (-1, 1):
        for off in (2.65, 4.5, 6.3, 7.66):
            x, y, z = k.road.pos(d + side * 1.24, off)
            art.box((x, y, z + 0.11), (0.27, 0.30, 1.0), yaw, stone)
        a = k.road.pos(d + side * 1.24, 2.49, 0.99)
        b = k.road.pos(d + side * 1.24, 7.9, 0.99)
        beam(art, a, b, 0.23, 0.20, lin(0xA7AAA0))
        a = k.road.pos(d + side * 1.24, 2.49, 0.56)
        b = k.road.pos(d + side * 1.24, 7.9, 0.56)
        beam(art, a, b, 0.13, 0.14, lin(0x90968C))
    for off in (2.77, 7.63):
        x, y, z = k.road.pos(d, off)
        art.box((x, y, z - 1.56), (2.90, 0.52, 1.58), yaw, lin(0x737A71))
    art.box(k.road.pos(d, 5.15, -0.17), (2.8, 6.19, 0.34), yaw, stone)


def frame(k, d, off, yaw):
    x, y, z = k.road.pos(d, off)
    cs, sn = math.cos(yaw), math.sin(yaw)

    def point(u, v, h):
        return (x + u * cs - v * sn, y + u * sn + v * cs, z + h)

    return point


def tiles(art, p, span, depth, eaves, rise, colour, pyramid=False):
    """Nested rectangular tile courses. The ridge ends well inside the swept hips."""
    timber = lin(0x674736)
    lip = lin(0x8A9092)
    tile = lin(colour)
    shadow = lin(0x2C2629)
    ridge = 0.12 if pyramid else span - 0.72 * depth

    def corner(u, v, t):
        return p(
            u * (ridge + t * (span - ridge)),
            v * t * depth,
            eaves + rise * (1 - t) ** 1.71 + 0.148 * depth * (abs(u) * abs(v)) ** 4 * t * t,
        )

    for side in (-1, 1):
        for end in (False, True):
            divisions = 8 if end else 24

            def top(a, t, side=side, end=end):
                return corner(side, a, t) if end else corner(a, side, t)

            for j in range(divisions):
                a, b = j * 2 / divisions - 1, (j + 1) * 2 / divisions - 1
                for t0, t1 in ((0, 0.28), (0.28, 0.58), (0.58, 0.84), (0.84, 1)):
                    pts = (top(a, t0), top(b, t0), top(b, t1), top(a, t1))
                    if end and not t0:
                        pts = pts[1:]
                    art.face(pts, (tile,) * len(pts))
                a0, b0 = top(a, 1), top(b, 1)
                beam(art, a0, b0, 0.105, 0.157, lip)
                beam(art, (*a0[:2], a0[2] - 0.155), (*b0[:2], b0[2] - 0.155), 0.142, 0.176, timber)
                beam(art, (*a0[:2], a0[2] - 0.232), (*b0[:2], b0[2] - 0.232), 0.164, 0.067, shadow)
                # Exposed rafter tails and alternating ribs on the last courses.
                u = (a + b) * 0.5
                c, d = top(u, 0.66), top(u, 1)
                beam(art, (*c[:2], c[2] - 0.39), (*d[:2], d[2] - 0.289), 0.094, 0.12, timber)
                beam(art, top(u, 0.84), top(u, 1), 0.056, 0.045, lip)
        for flip in (-1, 1):
            for j in range(6):
                beam(art, corner(side, flip, j / 6), corner(side, flip, (j + 1) / 6), 0.19, 0.218, lip)
        x = side * ridge
        beam(
            art,
            p(0.89 * x, 0, eaves + rise + 0.1),
            p(x + 0.18 * side, 0, eaves + rise + 0.38),
            0.34,
            0.28,
            tile,
        )
    beam(art, p(-ridge, 0, eaves + rise + 0.09), p(ridge, 0, eaves + rise + 0.09), 0.37, 0.32, tile)


def lantern(art, p):
    """Stone toro with a pierced light chamber under a broad cap."""
    for z, r0, r1, h, c in (
        (-0.14, 0.64, 0.64, 0.33, 0x878678),
        (0.19, 0.6, 0.45, 0.18, 0xB8B5A2),
        (0.37, 0.47, 0.35, 0.16, 0xA9AA96),
        (0.53, 0.218, 0.177, 1.31, 0xA8A598),
        (1.84, 0.224, 0.59, 0.248, 0x8C8980),
        (2.088, 0.56, 0.56, 0.118, 0xBDB8A3),
        (2.206, 0.268, 0.26, 0.52, 0xFFE5AB),
        (2.726, 0.46, 0.78, 0.14, 0x736F64),
        (2.866, 0.78, 0.24, 0.32, 0xA5A599),
        (3.186, 0.26, 0.139, 0.109, 0x71726B),
        (3.295, 0.183, 0.213, 0.128, 0x898B80),
        (3.423, 0.21, 0.013, 0.24, 0xACAC97),
    ):
        art.tube(p(0, 0, z), r0, r1, h, lin(c), lin(c), 8, lin(c))
    for j in range(6):
        a = math.pi * j / 3
        art.tube(
            p(0.35 * math.cos(a), 0.35 * math.sin(a), 2.2), 0.086, 0.075, 0.54, lin(0x635D52), lin(0x777367), 6
        )


def sanmon(k, art):
    """Five bays, three passages, outer stairs and a railed upper storey."""
    d = 102
    yaw = heading(d) + 0.975
    p = frame(k, d, -17.5, yaw)

    def box(x, y, z, w, b, h, c):
        art.box(p(x, y, z), (w, b, h), yaw, lin(c))

    posts = (-8.2, -5.2, -1.86, 1.86, 5.2, 8.2)
    wood = 0x784730
    beam_wood = 0x986345
    shadow = 0x392B2B
    granite = 0xACA99E
    box(0, 0, -0.23, 20.5, 9, 1.0, 0x80796D)
    box(0, 0, 0.77, 20.64, 9.1, 0.13, granite)
    for j in range(5):
        edge = 6.57 - j * 0.42
        box(0, edge - 0.21, -0.15, 10.8, 0.445, 0.31 + j * 0.16, 0xB7B3A6)
        box(0, edge - 0.21, 0.15 + j * 0.16, 10.95, 0.465, 0.037, 0xDCD4C2)
    for side in (-1, 1):
        box(side * 5.64, 5.47, 0.036, 0.39, 2.13, 0.865, 0x8D887C)
        box(side * 6.7, 0, 0.9, 2.97, 4.9, 4.11, 0x66503D)
        box(side * 10.06, -0.21, 0.06, 3.75, 5.9, 4.68, 0x755039)
        box(side * 10.06, 2.76, 0.06, 3.81, 0.084, 1.28, 0x8B8374)
        for j in range(14):
            box(side * (8.44 + 0.244 * j), 2.785, 1.38, 0.061, 0.098, 3.34, 0xA5754F)
        box(side * 10.06, 2.85, 2.89, 3.82, 0.16, 0.14, 0x43312A)
        art.roof(p(side * 10.2, 0, 4.68), 4.31, 6.6, 1.18, yaw, lin(0x585760))
    for x in (-6.7, 6.7):
        box(x, 2.49, 1.05, 2.43, 0.066, 3.2, 0x402825)
        for n in range(-5, 6):
            box(x + 0.207 * n, 2.56, 1.05, 0.142, 0.106, 3.184, 0x875336)
        for z in (1.121, 2.012, 3.981):
            box(x, 2.66, z, 2.47, 0.127, 0.135, 0x4D3530)
    for i, x in enumerate(posts):
        for y in (-2.73, 2.73):
            art.tube(p(x, y, 0.9), 0.614, 0.58, 0.43, lin(0x948B7C), lin(0xC0B7A7), 12, lin(granite))
            art.tube(p(x, y, 1.33), 0.46, 0.42, 4.14, lin(0x5B3728), lin(wood), 12, lin(shadow))
            box(x, y, 1.35, 0.925, 0.945, 0.16, 0x52453E)
            for j in range(3):
                box(
                    x,
                    y,
                    5.03 + j * 0.229,
                    1.02 + j * 0.30,
                    1.13 + j * 0.497,
                    0.203,
                    beam_wood if j % 2 == 0 else wood,
                )
            if i in (0, 5):
                continue
            box(x, y, 4.42, 1.31, 1.04, 0.148, beam_wood)
    for side in (-1, 1):
        for h, w, b in ((4.6, 0.32, 0.43), (5.25, 0.36, 0.79), (5.66, 0.18, 0.66)):
            box(0, side * 2.73, h, 17.6, b, w, wood)
        box(0, side * 3.64, 5.63, 18.4, 0.51, 0.37, beam_wood)
    # Dark underside visible from the three open passages.
    box(0, 0, 5.92, 18.9, 7.89, 0.26, shadow)
    for i in range(-14, 15):
        box(i * 0.62, 0, 5.78, 0.19, 7.9, 0.14, wood)
    tiles(art, p, 9.98, 4.5, 6.42, 1.47, 0x444851)
    box(0, 0, 7.44, 15.65, 6.31, 0.29, wood)
    box(0, 0, 7.73, 13.87, 4.3, 2.31, 0x674832)
    for sign in (-1, 1):
        for j in range(-3, 4):
            x = j * 1.921
            box(x, sign * 2.19, 7.87, 1.46, 0.07, 1.89, 0x312B29)
            for s in (-1, 1):
                box(x + 0.86 * s, sign * 2.266, 7.78, 0.148, 0.18, 2.29, 0x9A6B4B)
            for a in range(-3, 4):
                box(x + a * 0.178, sign * 2.27, 7.92, 0.038, 0.043, 1.78, 0x846044)
        for z in (7.81, 8.21, 8.65):
            box(0, sign * 3, z, 15.96, 0.132, 0.119, 0xA26C47)
            box(sign * 7.72, 0, z, 0.12, 6.1, 0.122, 0x805336)
        for j in range(-10, 11):
            box(j * 0.763, sign * 3, 7.74, 0.11, 0.134, 1.073, wood)
        box(0, sign * 2.47, 9.87, 15.69, 0.39, 0.37, beam_wood)
    tiles(art, p, 8.791, 3.98, 10.362, 2.337, 0x505866)
    # The low return walls turn outwards into the temple precinct.
    for side in (-1, 1):
        edge = p(side * 11.66, 0.51, -0.28)
        angle = heading(d) + (-0.114 if side > 0 else 0.09)
        cs, sn = math.cos(angle), math.sin(angle)

        def wall(u, h, edge=edge, cs=cs, sn=sn, side=side):
            return edge[0] + u * cs * side, edge[1] + u * sn * side, edge[2] + h

        art.box(wall(14, 0), (28, 0.7, 2.315), angle, lin(0xE2D4BB))
        art.box(wall(14, 0), (28, 0.816, 0.671), angle, lin(0x7E796E))
        art.roof(wall(14, 2.315), 27.72, 0.53, 0.414, angle, lin(0x56565B))
        for j in range(8):
            art.box(wall(j * 4, 0), (0.205, 0.86, 2.316), angle, lin(0x7D5637))
    for off in (7.16, 9.22, 11.28):
        for j in range(5):
            d0 = 81 + 0.58 * j
            foliage(
                art, k.road.pos(d0, -off, 0.053), (0.72, 1.26, 0.48 + 0.148 * j), 0x365548, 0x9CAD42, off * j
            )
    for j in range(23):
        d0 = 110 + 0.609 * j
        h = k.rng.uniform(0.62, 1.42)
        foliage(art, k.road.pos(d0, -4.8, 0.07), (1.09, 1.01, h), 0x384D37, 0x839C47, d0)
    lantern(art, frame(k, 92.63, -16.8, heading(92.63)))


def foliage(art, centre, radii, shade, sun, phase=0):
    """Rounded clipped planted mounds have a shoulder, not a single apex."""
    x, y, z = centre
    a, b, h = radii

    def ring(j, rise, radius):
        t = math.tau * j / 7 + phase * 0.5 + 0.066 * rise
        reach = radius * (0.91 + 0.123 * math.sin(5 * t + phase))
        return (
            x + a * reach * math.cos(t),
            y + b * reach * math.sin(t),
            z + h * (rise + 0.059 * math.cos(4 * t)),
        )

    low, high = lin(shade), lin(sun)
    mid = tuple((s + t) * 0.5 for s, t in zip(low, high))
    for j in range(7):
        end = (j + 1) % 7
        left, right = ring(j, 0.217, 1), ring(end, 0.217, 1)
        u, v = ring(j, 0.802, 0.64), ring(end, 0.802, 0.64)
        art.face((left, right, v, u), (low, low, mid, mid))
        art.face((u, v, (x - 0.09 * a, y + 0.075 * b, z + h)), (mid, mid, high))
        art.face((right, left, (x + 0.07 * a, y, z - 0.57 * h)), (low, low, low))


def limb(art, start, end, radius, taper, colour, sides=6):
    """Let the branch cylinders overlap at each crook. Narrow toward each tip."""
    a, b = Vector(start), Vector(end)
    direction = (b - a).normalized()
    u = direction.orthogonal().normalized()
    v = direction.cross(u)
    root = a - direction * min(radius * 0.6, 0.17)
    tip = b + direction * min(taper * 0.64, 0.094)

    def axis(index):
        angle = math.tau * index / sides
        return u * math.cos(angle) + v * math.sin(angle)

    for j in range(sides):
        first, last = axis(j), axis((j + 1) % sides)
        art.face(
            (root + first * radius, root + last * radius, tip + last * taper, tip + first * taper),
            (colour,) * 4,
        )
        art.face((tip, tip + first * taper, tip + last * taper), (colour,) * 3)


def truss(blooms, centre, size, angle):
    """Fan several sprays out from each twig, at different heights and angles."""
    x, y, z = centre
    for j in range(3):
        phi = angle + math.pi * j / 3
        cs, sn = math.cos(phi), math.sin(phi)
        a = size * (1.06 - 0.17 * j)
        b = size * (0.77 - 0.013 * j)
        h = z + (j - 1) * size * 0.235
        skew = b * (0.45 + 0.14 * j)
        picture(
            blooms,
            (
                (x - a * cs - skew * sn, y - a * sn + skew * cs, h - b),
                (x + a * cs - skew * sn, y + a * sn + skew * cs, h - b),
                (x + a * cs + skew * sn, y + a * sn - skew * cs, h + b),
                (x - a * cs + skew * sn, y - a * sn - skew * cs, h + b),
            ),
            ((0.501, 1), (0.999, 1), (0.999, 0), (0.501, 0)),
        )


def flowering_tree(k, art, d, off, scale, seed, evergreen=False):
    """Old trees fork over the walking edge. Keep low limbs beyond the rider."""
    rng = k.rng
    yaw = heading(d)
    point = frame(k, d, off, yaw)
    side = 1 if off < 0 else -1

    def place(u, v, h):
        return point(scale * u, side * scale * v, scale * h)

    mid = lin(0x73564B)
    base = lin(0x553D37)
    lean = math.sin(seed * 2.22) * 0.39
    locus = place(lean, 0.14, 1.54)
    limb(art, place(0, 0, -0.28), locus, 0.331 * scale, 0.211 * scale, base, 8)
    for j in range(4):
        t = math.tau * j / 4 + seed
        limb(art, place(0.88 * math.cos(t), 0.69 * math.sin(t), -0.142), place(0, 0, 0.35), 0.084, 0.15, mid, 4)
    for j in range(5):
        t = math.tau * j / 5 + seed
        x, y = math.cos(t), math.sin(t)
        midx = lean + 1.29 * x
        midy = 0.22 + 1.24 * y
        h = 3.19 + 0.35 * j
        crooked = place(lean + 0.72 * x, 0.16 + 0.42 * y, 2.5 + 0.152 * j)
        joint = place(midx, midy, h)
        limb(art, locus, crooked, 0.16, 0.122, base)
        limb(art, crooked, joint, 0.121, 0.099, base)
        for delta in (-0.48, 0.41):
            u, v = math.cos(t + delta), math.sin(t + delta)
            tipx, tipy = midx + 1.874 * u, midy + 1.881 * v
            tip = h + rng.uniform(0.52, 1.34)
            branch = place(tipx, tipy, tip)
            limb(art, joint, branch, 0.091, 0.054, mid, 5)
            for q in range(3):
                px = tipx + (q - 1) * 0.996
                py = tipy + (q - 1) * 0.82 * v
                pz = tip + rng.uniform(0.49, 1.229) - abs(q - 1) * 0.331
                size = rng.uniform(1.27, 1.72) * scale
                if not evergreen and off < 0 and py * scale + size * 1.23 > abs(off) - 3:
                    pz = max(pz, (4.32 + size * 1.02) / scale)
                centre = place(px, py, pz)
                limb(art, branch, centre, 0.043, 0.022, mid, 4)
                if evergreen:
                    colours = (0x23524A, 0x73A467) if j % 2 else (0x3C5E38, 0x9FBB60)
                    foliage(art, centre, (size * 0.89, 0.94 * size, 0.37 * size), *colours, j + q)
                else:
                    truss(k.B["KyotoSakura"], centre, size, t + q)


def gardens(k, art):
    """Open local views below a second row of taller, more distant trees."""
    for start, end in ((56, 140), (1516, 1584)):
        for d in range(start, end, 4):
            for off in (22, -38) if start == 56 else (21, -17):
                z = k.rng.uniform(1.1, 2.6)
                for h in (0, 1):
                    foliage(
                        art,
                        k.road.pos(d, off + h * 2, h * 1.49 + 0.54),
                        (4.9, 3.6, z + 1.1 * h),
                        0x204B39,
                        0x78AF50,
                        d + off,
                    )
        for d in range(start, end, 7):
            off = 12.1
            p = k.road.pos(d, off)
            yaw = heading(d)
            half = 3.522
            art.box((*p[:2], p[2] - 0.17), (7.1, 0.46, 1.927), yaw, lin(0xD2BFA1))
            art.box((*p[:2], p[2] - 0.22), (7.05, 0.631, 0.834), yaw, lin(0x837E74))
            art.roof((*p[:2], p[2] + 1.757), 6.55, 0.53, 0.349, yaw, lin(0x424F56))
            art.box(k.road.pos(d - half, off - 0.17, -0.13), (0.18, 0.32, 1.96), yaw, lin(0x654238))
    for d in range(84, 137, 6):
        foliage(art, k.road.pos(d, -36, 0.66), (5.18, 4.9, 4.62), 0x234438, 0x8EB448, d)
    # A smaller tile-roofed building forms the middle distance through the portals.
    p = frame(k, 124, -33, heading(124) + 0.919)
    yaw = heading(124) + 0.919
    art.box(p(0, 0, -0.26), (18.6, 7.2, 4.75), yaw, lin(0xF3E5CE))
    art.roof(p(0, 0, 4.48), 19, 8.51, 2.441, yaw, lin(0x52606A))
    art.box(p(0, 3.79, 0.129), (18.6, 0.61, 0.676), yaw, lin(0x9E907E))
    for j in range(-5, 6):
        art.box(p(j * 1.78, 3.65, 0.2), (0.161, 0.36, 4.36), yaw, lin(0x704B36))
        art.box(p(j * 1.78, 3.74, 1.12), (1.24, 0.13, 2.89), yaw, lin(0x433A39))
        for i in range(-3, 4):
            art.box(p(j * 1.78 + 0.151 * i, 3.84, 1.12), (0.067, 0.037, 2.89), yaw, lin(0x907258))
    for off in (15.6, 16.4):
        for d in range(1516, 1583, 9):
            h = k.rng.uniform(4.5, 7.8)
            foliage(art, k.road.pos(d, off, 1.44), (5, 4.6, h), 0x26503E, 0x8AAB50, d)


def avenue(k, art):
    """Continue the same blossom sprays at lower cost between the principal scenes."""
    for j in range(232):
        d = 45 * j + 13 + 7 * math.sin(j * 2.9)
        if any(abs(d - station) < 71 for station in (80, 1540, 3280, 5420, 7460, 10040)):
            continue
        left = j % 3 == 0
        p = frame(k, d, 8.68 if left else -3.948, heading(d))
        lean = math.sin(j * 4.71) * 0.32
        trunk = p(lean, 0, 1.74)
        bark = lin(0x583D36)
        limb(art, p(0, 0, -0.19), trunk, 0.24, 0.16, bark, 4)
        for sign in (-1, 1):
            end = p(1.31 * sign, -0.914 if left else 0.914, 5.46 + 0.26 * math.sin(j * sign))
            limb(art, trunk, end, 0.151, 0.033, bark, 4)
            truss(k.B["KyotoSakura"], end, 2.16, j * sign)
        truss(k.B["KyotoSakura"], p(lean, 0, 6.10), 2.381, j * 0.56)


def banks(k, art):
    """Carry the wall and bedding through the spaces between the six viewpoints."""
    # A little taller than the towpath. The lower coping catches a warm line of light.
    for d in range(-56, 10440, 16):
        if 9980 < d < 10140 or 47 < d < 134 or 7414 < d < 7500:
            continue
        yaw = heading(d)
        if d % 128 < 84 or 3230 < d < 3344:
            art.box(k.road.pos(d, -4.83, -0.21), (16.2, 0.5, 1.99), yaw, lin(0xD9CBB5))
            art.box(k.road.pos(d, -4.84, -0.16), (16.23, 0.57, 0.64), yaw, lin(0x807D6E))
            art.box(k.road.pos(d, -4.83, 1.74), (16.147, 0.98, 0.166), yaw, lin(0x363539))
            art.roof(k.road.pos(d, -4.83, 1.89), 15.45, 0.4, 0.367, yaw, lin(0x47545B))
            for dx in (-7, 0, 7):
                art.box(k.road.pos(d + dx, -4.6, -0.161), (0.187, 0.26, 1.95), yaw, lin(0x754C36))
        if d % 48 != 24 and not (50 < d < 143 or 1500 < d < 1588 or 3245 < d < 3344 or 5389 < d < 5477):
            art.box(k.road.pos(d, 8.65, -0.13), (15.938, 0.88, 0.941), yaw, lin(0x537347))
    for n, (d, off, scale) in enumerate(
        (
            (74, 9, 1.14),
            (88, 9.05, 1.08),
            (97, 9.15, 1.27),
            (113, 10, 1.45),
            (74, -4.47, 1.06),
            (113, -5.52, 1.52),
            (124, -7, 1.38),
            (144, -6.3, 1.14),
            (1527, -6.18, 1.09),
            (1539, -6.05, 1.04),
            (1552, -6.01, 1.07),
            (1567, -5.96, 1.29),
            (1528, 8.55, 1.17),
            (1539, 8.75, 0.954),
            (1549, 8.52, 1),
            (1558, 8.63, 1.18),
            (1572, 8.63, 1.05),
            (92, -28, 1.94),
            (103, -32, 2.48),
            (114, -29, 2.04),
            (122, -23, 2.65),
            (1541, 16.63, 1.37),
            (1557, 17.66, 1.86),
            (1544, -12.31, 1.68),
        )
    ):
        flowering_tree(k, art, d, off, scale, n, n >= 17 or n in (3, 7))
    for start, end in ((70, 128), (1518, 1588)):
        for d in range(start, end):
            for off in (8.46, -3.652):
                if off < 0 and 80 <= d <= 111:
                    continue
                h = k.rng.uniform(0.596, 1.036)
                foliage(art, k.road.pos(d, off, 0.035), (1.071, 0.686, h), 0x234438, 0x91AD58, h)
    for d in range(1531, 1563):
        offset = k.rng.choice((3.34, 6.96))
        for _ in range(37):
            row = d + k.rng.uniform(-0.5, 0.48)
            x, y, z = k.road.pos(
                row, offset + k.rng.uniform(-0.256, 0.31), -1.406 + k.rng.uniform(0.007, 0.014)
            )
            radius = k.rng.uniform(0.022, 0.089)
            pts = [(x - radius, y, z), (x, y - radius * 0.81, z), (x + radius, y, z), (x, y + radius, z)]
            art.face(pts, (lin(k.rng.choice((0xF9C6CB, 0xFFEAE1, 0xF6C9DA))),) * 4)


def machiya(k, art):
    """Tea shop. The raised porch puts the whole display outside the riding lane."""
    d = 7471
    yaw = heading(d) + 0.634
    p = frame(k, d, -7.05, yaw)

    def box(u, v, z, w, b, h, c):
        art.box(p(u, v, z), (w, b, h), yaw, lin(c))

    timber = 0x895534
    dark = 0x493734
    panel = 0xFFD998
    vermilion = 0xC33625
    # Deep shop opening with warm light in the latticework behind it.
    box(0, 0, -0.21, 8.96, 5.13, 0.426, 0x857E6F)
    box(0, 0.14, 0.216, 8.87, 5.022, 0.166, timber)
    box(0, -1.46, 0.315, 8.75, 1.933, 5.58, 0x795338)
    box(0, 0.0, 2.816, 8.82, 4.07, 3.056, 0xE6D5B9)
    box(0, 1.76, 2.611, 8.78, 2.386, 0.196, dark)
    box(0, 2.144, 2.496, 4.183, 0.124, 0.125, 0xB98F61)
    box(0, -0.412, 0.465, 8.43, 0.079, 2.24, panel)
    for i in range(-16, 17):
        box(i * 0.256, -0.354, 0.391, 0.031, 0.06, 2.17, 0x875734)
    for z in (0.933, 1.485, 1.936, 2.302):
        box(0, -0.32, z, 8.173, 0.065, 0.053, 0x754735)
    for u in (-4.27, -1.93, 1.93, 4.27):
        box(u, 1.964, 0.32, 0.193, 0.268, 5.62, dark)
        box(u, 1.885, 2.37, 0.317, 1.02, 0.183, timber)
    for sign in (-1, 1):
        box(4.31 * sign, 0.493, 0.38, 0.138, 3.075, 2.165, 0x724936)
        box(3.12 * sign, 1.986, 0.439, 2.162, 0.109, 2.082, 0xD3A16B)
        for j in range(12):
            box(sign * (2.1 + j * 0.187), 2.097, 0.443, 0.106, 0.138, 2.123, timber)
        for z in (0.495, 1.205, 2.385):
            box(sign * 3.076, 2.181, z, 2.164, 0.079, 0.072, 0x553629)
    # A small window high on each return wall overlooks the side garden.
    for sign in (-1, 1):
        for z0 in (0.403, 2.43, 3.162, 5.527):
            box(sign * 4.452, -0.178, z0, 0.159, 4.538, 0.174, dark)
        for j in (-1, 0, 1):
            box(sign * 4.458, j * 1.951 - 0.112, 0.346, 0.186, 0.165, 5.702, timber)
        box(sign * 4.498, -0.164, 3.733, 0.098, 2.912, 1.42, 0x493D39)
        for i in range(-6, 7):
            box(sign * 4.577, i * 0.224 - 0.164, 3.729, 0.082, 0.071, 1.452, timber)
    # High shutters above the projecting eave.
    for i in range(-3, 4):
        u = i * 1.095
        box(u, 2.081, 3.744, 0.942, 0.072, 1.68, 0x3E3837)
        for j in range(-2, 3):
            box(u + 0.175 * j, 2.159, 3.75, 0.064, 0.089, 1.69, 0xB57545)
    for z in (3.545, 4.995, 5.414, 5.752):
        box(0, 2.125, z, 8.81, 0.254, 0.128, 0x684334)
    for i in range(-17, 18):
        x = i * 0.251
        beam(art, p(x, 1.738, 3.021), p(x, 3.134, 2.729), 0.103, 0.127, lin(timber))
    c = lin(0x465057)
    art.face(
        (p(-4.51, 1.929, 3.38), p(4.51, 1.929, 3.38), p(4.51, 3.187, 2.852), p(-4.51, 3.187, 2.852)), (c,) * 4
    )
    box(0, 3.136, 2.756, 9.074, 0.15, 0.15, 0x66645E)
    art.roof(p(0, 0.031, 5.878), 9.24, 5.039, 1.74, yaw, lin(0x434654))
    box(0, 2.78, 5.811, 9.657, 0.322, 0.218, 0x4E3832)
    # Glowing ribbed lanterns along the street front. The centre remains open.
    for j, u in enumerate((-3.82, -3.213, -2.61, -2.012, 2.012, 2.61, 3.213, 3.82)):
        shade = 0xFF6840 if j % 2 else 0xFFE2A7
        for z, base, top, h, tone in (
            (1.852, 0.124, 0.124, 0.061, dark),
            (1.913, 0.128, 0.231, 0.125, shade),
            (2.038, 0.231, 0.23, 0.352, shade),
            (2.39, 0.23, 0.124, 0.121, shade),
            (2.511, 0.121, 0.121, 0.08, dark),
            (2.591, 0.014, 0.014, 0.199, dark),
        ):
            art.tube(p(u, 2.681, z), base, top, h, lin(tone), lin(tone), 12, lin(tone))
        for z in (2.056, 2.155, 2.24, 2.365):
            art.tube(p(u, 2.681, z), 0.235, 0.236, 0.015, lin(0xA64126), lin(0xCD6132), 12)
    # Sale trays and matcha bowls on the counter under the noren.
    box(0, 2.261, 0.283, 3.44, 0.834, 0.622, 0x98572E)
    box(0, 2.306, 0.893, 3.635, 0.986, 0.091, 0xD99D63)
    for i in range(-10, 11):
        box(i * 0.158, 2.69, 0.366, 0.072, 0.042, 0.448, timber)
    for i in range(-2, 3):
        u = i * 0.68
        box(u, 2.416, 0.992, 0.591, 0.568, 0.031, dark)
        box(u, 2.424, 1.027, 0.546, 0.532, 0.013, 0xF8DBB3)
        for v in (2.301, 2.547):
            if i % 2 == 0:
                for sign in (-1, 1):
                    x = u + sign * 0.133
                    a, b, c = (
                        p(x - 0.11, v + 0.095, 1.044),
                        p(x + 0.11, v + 0.095, 1.044),
                        p(x, v - 0.091, 1.045),
                    )
                    ridge = p(x, v + 0.031, 1.15)
                    sweet = lin((0xF59F9E, 0x96B44C, 0xF5C670)[int((i + 2) / 2)])
                    for t in ((a, b, ridge), (b, c, ridge), (c, a, ridge)):
                        art.face(t, (sweet,) * 3)
            else:
                art.tube(p(u, v, 1.031), 0.077, 0.119, 0.118, lin(dark), lin(0x8D644C), 12, lin(0x7A9835))
    # Red bench and two split bamboo frames beyond the shop.
    for d in (7478, 7483):
        angle = heading(d)
        art.box(k.road.pos(d, -3.736, 0.392), (3.72, 0.796, 0.128), angle, lin(vermilion))
        for end in (-1, 1):
            art.box(k.road.pos(d + end * 1.46, -3.736, -0.14), (0.128, 0.698, 0.536), angle, lin(timber))
        for j in range(24):
            art.tube(
                k.road.pos(d - 2.3 + j * 0.202, -4.737, -0.19),
                0.087,
                0.078,
                2.26,
                lin(0x927446),
                lin(0xB49569),
                6,
            )
        for z in (0.89, 1.82):
            art.box(k.road.pos(d, -4.66, z), (4.981, 0.11, 0.073), angle, lin(dark))

    # The edge of the shop garden follows the street to the next bridge.
    for i in range(15):
        d = 7443 + i * 4.58
        foliage(
            art, k.road.pos(d, -15.05, 0.689), (5.4, 3.8, 4.387 + math.cos(d * 0.182)), 0x304832, 0x77A258, i
        )
        foliage(
            art,
            k.road.pos(d, 14.665, 0.784),
            (5.2, 4.32, 2.864 + math.sin(d * 0.244)),
            0x284534,
            0x8EAC57,
            i + 1,
        )
    for i in range(13):
        d = 7455 + 0.812 * i
        foliage(
            art,
            k.road.pos(d, -8.736, 0.217),
            (1.376, 1.476, 1.31 + 0.581 * math.sin(0.4 * i)),
            0x23413A,
            0x6C9D4E,
            i,
        )
    # A staggered strip of approach paving and a pair of terracotta pots.
    for j in range(8):
        v = 3.07 + 0.52 * j
        for i in range(-6, 7):
            u = (i + 0.43 * (j % 2)) * 0.69
            if 7.05 - math.cos(0.634) * v - math.sin(0.634) * u > 2.95:
                box(u, v, -0.192, 0.671, 0.501, 0.212, (0x9A8876, 0xA59789, 0xBAB39F)[(7 + i + j) % 3])
    for u, v in ((-3.97, 3.218), (0.77, 3.274), (-2.96, 3.663)):
        art.tube(p(u, v, 0), 0.226, 0.314, 0.403, lin(0x703932), lin(0xBC6747), 10, lin(0x4C3C35))
        art.tube(p(u, v, 0.354), 0.345, 0.345, 0.049, lin(0x663129), lin(0xCE7642), 10)
        foliage(art, p(u, v, 0.537), (0.466, 0.385, 0.419), 0x144631, 0x88A755, u)
        for j in range(28):
            a = j * 2.4
            radius = 0.431 * math.sqrt(1 - (j / 29) ** 2)
            centre = p(u + radius * math.cos(a), v + radius * 0.89 * math.sin(a), 0.56 + 0.416 * j / 29)
            foliage(art, centre, (0.064, 0.057, 0.066), 0xAC324E, 0xFF7791, j)

    # One rough-cut stone post aligned with the inscription in KyotoHanami.
    def marker(z, w, h, col):
        art.box(k.road.pos(7462.175, -2.705, z), (0.318, w, h), heading(7462), lin(col))

    marker(-0.12, 0.613, 0.268, 0x787873)
    marker(0.148, 0.514, 1.39, 0x97968A)
    marker(1.538, 0.468, 0.048, 0x949487)
    for n, d in enumerate(range(7444, 7512, 9)):
        if d != 7498:
            flowering_tree(k, art, d, 8.64, 0.979, n)
        if d < 7456 or d > 7486:
            flowering_tree(k, art, d, -5.45, 1.06, n + 1)
    for d in range(7442, 7516):
        if abs(d - 7500) > 2:
            foliage(art, k.road.pos(d, 8.731, 0.029), (0.892, 0.657, 0.898), 0x235039, 0x7F9C49, d)
        if d < 7459 or d > 7488:
            foliage(art, k.road.pos(d, -3.782, 0.022), (0.98, 0.661, 0.819), 0x254938, 0x93B448, d)


def pond(k, art):
    """Flat pool set below a sloping towpath. Land meets the four stone lips exactly."""
    water = k.B["KyotoWater"]
    z = k.road.pos(10056, 0, -0.427)[2]

    def at(d, off):
        return (*k.road.pos(d, -off)[:2], z)

    # The inward faces beneath the surface enclose the mirrored architecture.
    def bed(d, off):
        return (*at(d, off)[:2], z - 14)

    def wall(a, b):
        rim = tuple(at(*q) for q in (a, b))
        floor = tuple(bed(*q) for q in (b, a))
        art.face(rim + floor, (lin(0x193737),) * 2 + (lin(0x457370),) * 2)
        lip = tuple(k.road.pos(d, -o, -0.054) for d, o in (a, b))
        art.face(lip + tuple(reversed(rim)), (lin(0x595843),) * 4)

    for d in range(10040, 10072, 4):
        picture(
            water, (at(d, 4.08), at(d + 4, 4.08), at(d + 4, 22), at(d, 22)), ((0, 0), (1, 0), (1, 1), (0, 1))
        )
        water.colours[-4:] = [(0.386, 0.657, 0.714, 1)] * 4
        art.face((bed(d, 4.08), bed(d, 22), bed(d + 4, 22), bed(d + 4, 4.08)), (lin(0x1B4348),) * 4)
        wall((d, 22), (d + 4, 22))
        wall((d + 4, 4.08), (d, 4.08))
    wall((10040, 4.08), (10040, 22))
    wall((10072, 22), (10072, 4.08))
    for i in range(31):
        for off in (4.237, 21.814):
            d = 10040.61 + i
            h = k.rng.uniform(0.58, 0.95)
            foliage(art, at(d, off), (0.86, 0.917, h), 0x393934, 0x8E8D67, d)
            if i % 4 == 0:
                foliage(art, k.road.pos(d, -off + 0.475, 0.168), (1.239, 1.04, 0.751), 0x3B6937, 0x97AC50, i)
    for j in range(17):
        for d in (10040.3, 10071.81):
            foliage(
                art, at(d, 4.81 + j), (0.953, 1.07, 0.852 + 0.13 * math.sin(j * 1.7)), 0x484332, 0x83A04D, j
            )
    # The heron stands on a level, slightly recessed rock ledge.
    pos = k.road.pos(10046.61, -6.6, 0.361)
    art.tube(
        (*pos[:2], z - 0.11), 0.788, 0.37, pos[2] - z + 0.11, lin(0x414842), lin(0x6A7269), 7, lin(0x899082)
    )
    for i, (d, off, h) in enumerate(
        (
            (10045.83, 6.3, 0.41),
            (10047.06, 7.02, 0.54),
            (10054, 15.81, 0.53),
            (10058.3, 9, 0.71),
            (10057.25, 9.76, 0.45),
            (10059.32, 9.79, 0.34),
            (10052.52, 15.64, 0.41),
        )
    ):
        foliage(art, at(d, off), (0.801, 0.646, h), 0x404039, 0x8E876F, i)
    # Fine bars of reflected light, placed parallel to the nearest shore.
    for i in range(160):
        d = k.rng.uniform(10041, 10070)
        off = k.rng.uniform(4.8, 20.8)
        a, b, c = at(d, off)
        w = k.rng.uniform(0.074, 0.487)
        line = (
            (a, b, c + 0.019),
            (a + w, b + w * 0.882, c + 0.019),
            (a + w, b + w * 0.882 + 0.016, c + 0.019),
            (a, b + 0.017, c + 0.019),
        )
        art.face(line, (lin(0xB8CCBF),) * 4)
    return z


def pavilion(k, art):
    """Silver Pavilion and its inverted silhouette in a shallow, broken reflection."""
    water = pond(k, art)
    yaw = heading(10064) + 0.742
    p = frame(k, 10064, -17, yaw)
    b = art.b
    start = len(b.faces)
    timber = 0x764831
    dark = 0x443131
    bronze = 0x57755D

    def box(u, v, z, w, d, h, c):
        art.box(p(u, v, z), (w, d, h), yaw, lin(c))

    box(0, 0, -1, 8.844, 6.756, 1.418, 0x6C6257)
    box(0, 0, 0.418, 9.342, 7.065, 0.284, timber)
    box(0, 0, 0.702, 8.2, 6.034, 4.032, 0x553932)
    for i in range(-2, 3):
        u = i * 1.56
        box(u, 3.082, 1.105, 1.459, 0.136, 2.943, 0xE6C287 if i % 2 else 0x2D2430)
        for j in range(-3, 4):
            box(u + j * 0.192, 3.177, 1.101, 0.045, 0.079, 2.931, timber)
    for z in (0.754, 0.944, 1.907, 3.792, 4.065, 4.42):
        box(0, 3.16, z, 8.193, 0.173, 0.129, dark)
    for side in (-1, 1):
        for u in (0.789, 2.304, 3.959):
            box(side * u, 3.175, 0.654, 0.171, 0.25, 4.085, timber)
        for j in range(-1, 2):
            box(4.17 * side, 1.86 * j, 1.11, 0.155, 1.638, 2.89, 0xDDC6A3)
        for j in range(-11, 12):
            box(4.27 * side, 0.241 * j, 1.071, 0.133, 0.047, 2.989, timber)
    box(0, 0, 4.558, 9.603, 7.39, 0.289, dark)
    tiles(art, p, 5.533, 4.27, 5.12, 1.51, 0x504843)
    box(0, 0, 5.87, 6.55, 5.932, 3.341, 0xFFF1D3)
    for sign in (-1, 1):
        for z, h in ((5.814, 0.391), (6.586, 0.161), (8.63, 0.164), (8.955, 0.213)):
            box(0, 3.01 * sign, z, 6.934, 0.168, h, dark)
            box(3.322 * sign, 0, z, 0.162, 6.131, h, timber)
        for x in (0.977, 3.211):
            box(x * sign, 3.079, 5.882, 0.134, 0.197, 3.224, timber)
        for j in (-1, 0, 1):
            box(3.332 * sign, j * 1.904, 6.662, 0.128, 1.231, 1.624, dark)
    for u in (-2.008, 0, 2.008):
        # The head of each opening flares out from a cusp at centre.
        edge = (
            (-0.72, 6.724),
            (-0.68, 7.885),
            (-0.586, 8.134),
            (-0.252, 8.211),
            (0, 8.413),
            (0.252, 8.211),
            (0.586, 8.134),
            (0.68, 7.885),
            (0.72, 6.724),
        )
        for (x, h), (x2, h2) in pairwise(edge):
            a, d = p(u + x, 3.027, h), p(u + x2, 3.027, h2)
            art.face((a, d, p(u, 3.027, 7.097)), (lin(0x292129),) * 3)
            limb(art, a, d, 0.043, 0.049, lin(timber))
        art.face(
            (p(u + 0.72, 3.027, 6.724), p(u - 0.72, 3.027, 6.724), p(u, 3.027, 7.097)), (lin(0x292129),) * 3
        )
        for j in range(-2, 3):
            box(u + j * 0.205, 3.092, 6.683, 0.051, 0.083, 1.495, timber)
    box(0, 0, 9.055, 7.362, 6.816, 0.182, dark)
    tiles(art, p, 4.381, 4.091, 9.43, 2.689, 0x594D42, pyramid=True)
    # Bronze phoenix, cast wings fanning up and a long trailing tail.
    art.tube(p(0, 0, 12.062), 0.358, 0.162, 0.368, lin(dark), lin(bronze), 8)
    limb(art, p(0.27, 0, 12.321), p(-0.223, 0, 12.736), 0.178, 0.125, lin(bronze))
    limb(art, p(-0.223, 0, 12.736), p(-0.259, 0, 13.062), 0.083, 0.125, lin(bronze))
    limb(art, p(-0.259, 0, 13.062), p(-0.588, 0.013, 13.02), 0.126, 0.009, lin(bronze))
    for s in (-1, 1):
        for i in range(5):
            limb(
                art,
                p(0, 0, 12.55),
                p(0.59 - i * 0.248, 0.942 * s, 13.232 - i * 0.058),
                0.151,
                0.016,
                lin(bronze),
            )
        limb(art, p(0.17, 0, 12.449), p(1.178, 0.191 * s, 12.214), 0.125, 0.049, lin(bronze))
    for face in b.faces[start:]:
        points = []
        tones = []
        for index in reversed(face):
            x, y, z = b.verts[index]
            r, g, blue, _ = b.colours[index]
            points.append((x + 0.048 * math.sin(19 * z), y, water - 0.795 * (z - water)))
            tones.append((r * 0.618, g * 0.724, blue * 0.783, 1))
        art.face(points, tones)
    for i in range(25):
        d = 10045 + i * 0.413
        art.box(
            k.road.pos(d, -26.788, -0.17),
            (0.408, 8.603, 0.374),
            heading(d),
            lin(0xE1D8BC if i % 2 else 0xBDB694),
        )
    art.tube(
        k.road.pos(10051, -25.12, 0.19), 2.45, 1.128, 1.91, lin(0xBBAE9A), lin(0xF9EDD8), 32, lin(0xFFF2D4)
    )
    for i, d in enumerate(range(10026, 10118, 8)):
        flowering_tree(k, art, d, 9.126, 1.098, i)
        if d < 10030 or d > 10074:
            flowering_tree(k, art, d, -8.1, 1.078, i + 12, evergreen=True)
        flowering_tree(k, art, d, -30.87, 1.21, i + 14, evergreen=True)
    # Hide the streets behind the garden. Layers of trimmed evergreens
    # and a low perimeter break up the bright line against the hills.
    for i in range(19):
        d = 10028 + i * 4.04
        wave = math.cos(d * 0.569)
        foliage(
            art, k.road.pos(d, -40.27 + wave, 0.93), (5.93, 4.861, 4.05 + 1.41 * wave), 0x1C4541, 0x79A849, i
        )
        foliage(art, k.road.pos(d, 15.8 + wave, 0.6), (4.794, 4.815, 3.64 - wave), 0x19392A, 0x99B958, i + 2)
    for d in range(10076, 10106, 6):
        x, y, z = k.road.pos(d, -12)
        art.box((x, y, z - 0.147), (6.133, 0.345, 1.854), heading(d), lin(0xD6C9AE))
        art.roof((x, y, z + 1.655), 5.626, 0.637, 0.347, heading(d), lin(0x4C4747))
    for d in range(10020, 10111):
        if abs(d - 10082) > 2:
            foliage(
                art,
                k.road.pos(d, 8.532, 0.153),
                (0.929, 0.792, 0.766 + 0.211 * math.cos(d)),
                0x25553A,
                0x879C45,
                d + 0.2,
            )
        if d < 10040 or 10072 < d < 10083:
            foliage(
                art,
                k.road.pos(d, -4.03, 0.078),
                (0.984, 0.895, 0.818 + 0.272 * math.cos(0.6 * d)),
                0x38513B,
                0x8BAA4C,
                d,
            )
    lantern(art, frame(k, 10073.19, -8.684, heading(10073)))
    # Rice-paper white stones stand out in the near foreground on the moss.
    for j in range(16):
        d = 10041 + j * 1.966
        foliage(art, k.road.pos(d, -3.423, -0.053), (0.481, 0.27, 0.167), 0x736D68, 0xAB9E84, j)
    for i in range(63):
        d = 10039 + math.sin(i * 2.4) * 1.68
        off = 4.89 + 0.253 * i
        foliage(
            art,
            k.road.pos(d, -off, 0.07),
            (1.066, 0.884, 0.839 + 0.386 * math.cos(i * 1.03)),
            0x28442D,
            0x839844,
            i,
        )


def scenery(k):
    art = Painted(k)
    canal(k)
    cherries = pictured(k, "KyotoSakura")
    sanmon(k, art)
    gardens(k, art)
    banks(k, art)
    avenue(k, art)
    crossings(k, art)
    shops = pictured(k, "KyotoShops")
    for d in range(-50, 10500, 10):
        for side in (0, 1):
            if 64 < d < 165 and side == 0 or 10030 < d < 10112 and side == 0:
                continue
            off = k.rng.uniform(-14.4, -11.55) if not side else k.rng.uniform(14.6, 18.9)
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y) - 0.17
            h = k.rng.uniform(7.5, 11.15)
            half = h * k.rng.uniform(0.638, 0.721)
            variant = k.rng.randrange(4)
            u = variant % 2 * 0.5
            v = variant // 2 * 0.5
            angle = heading(d) + k.rng.uniform(-0.66, 0.66)
            dx, dy = half * math.sin(angle), half * math.cos(angle)
            picture(
                cherries,
                ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)),
                ((u * 0.5, v), (u * 0.5 + 0.249, v), (u * 0.5 + 0.249, v + 0.5), (u * 0.5, v + 0.5)),
            )
    for d in (162, 587, 1400, 2345, 3850, 4680, 5452, 6390, 7500, 8230, 9200, 10082):
        bridge(k, art, d)
    for i, d in enumerate(range(135, 10440, 56)):
        if 7418 < d < 7503 or 9850 < d < 10180 or 1510 < d < 1574 or 3267 < d < 3311:
            continue
        off = k.rng.choice((11.8, -7.6)) if not 7310 < d < 7700 else (-6.6 if i % 2 else 11.8)
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y)
        yaw = heading(d)
        w = k.rng.uniform(6.7, 9.1)
        depth = 4.4
        h = k.rng.uniform(3.35, 4.6)
        art.box((x, y, z - 0.22), (w, depth, h + 0.22), yaw, lin(0x806854))
        art.roof((x, y, z + h), w + 0.5, depth + 0.8, 1.8, yaw, lin(0x62696A))
        for edge in (-1, 1):
            cx, cy = x + edge * w * 0.5 * math.cos(yaw), y + edge * w * 0.5 * math.sin(yaw)
            art.box((cx, cy, z - 0.092), (0.23, depth + 0.162, 0.68), yaw, lin(0x93897D))
            art.box((cx, cy, z + h - 0.22), (0.22, depth + 0.14, 0.24), yaw, lin(0x513D36))
        side = 1 if off > 0 else -1
        fx = x + side * math.sin(yaw) * 2.23
        fy = y - side * math.cos(yaw) * 2.23
        dx, dy = w * 0.5 * math.cos(yaw), w * 0.5 * math.sin(yaw)
        u = i % 2 * 0.5
        v = i // 2 % 2 * 0.5
        picture(
            shops,
            (
                (fx - dx, fy - dy, z - 0.12),
                (fx + dx, fy + dy, z - 0.12),
                (fx + dx, fy + dy, z + h),
                (fx - dx, fy - dy, z + h),
            ),
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )
    machiya(k, art)
    pavilion(k, art)
    ridge = pictured(k, "Higashiyama")
    for start in range(-900, 11700, 1800):
        a = k.road.pos(max(0, min(10400, start)), -620)
        b = k.road.pos(max(0, min(10400, start + 1800)), -620)
        if start < 0:
            a = (a[0] + start, a[1], a[2])
        if start + 1800 > 10400:
            b = (b[0] + start + 1800 - 10400, b[1], b[2])
        picture(
            ridge,
            ((a[0], a[1], 24), (b[0], b[1], 24), (b[0], b[1], 432), (a[0], a[1], 432)),
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": terrain,
    "terrain": {"sea": False},
    "land": {"mid": 0x6D865A},
    "road_half_width": 1.55,
    "sky": [0xFFEACB, 0xF9EEE8, 0xB9DFEE, 0x8BCEE8, 0x6498C1],
    "haze": 0xE3E7DF,
    "light": [0xFFEFCF, 1.82],
    "fill": [0xE4F5FF, 0xC3AF93],
    "sun_altitude": 0.53,
    "sun_azimuth": -0.75,
    "sun_radius": 57,
}
