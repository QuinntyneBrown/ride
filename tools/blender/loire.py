"""The Loire à Vélo, vineyard lanes and the Cher gallery."""

import math
import sys

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from loire_chateaux import (
    CHALK,
    IRON,
    SHADE,
    SLATE,
    STONE,
    TURF,
    Mason,
    canopy,
    chambord,
    chenonceau,
    clifftop,
    elevation,
    location,
)
from worldkit import Painted, lin, smooth


def heading(d):
    return 0.31 * math.sin(d / 345) + 0.17 * math.cos(d / 184) + 0.21 * math.sin(d / 882)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 69
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = bc.STEP * i - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        g = (s["level"] - mean) * 0.0012 if 0 <= d < length else 0
        h = heading(d)
        rows.append(
            {"d": d, "x": x, "y": y, "z": z, "h": h, "k": heading(d + 0.5) - heading(d - 0.5), "g": 100 * g}
        )
        z += bc.STEP * g
        x += bc.STEP * math.cos(heading(d + bc.STEP / 2))
        y += bc.STEP * math.sin(heading(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.12


def lane(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    b = bc.Builder("LoireLane", "terrain")
    b.colours = []
    strips = [
        (-2.59, -2.25, 0xCCB690),
        (-2.25, -1.74, 0x877F73),
        (-1.74, 1.74, 0x78746D),
        (1.74, 2.25, 0x8A8274),
        (2.25, 2.59, 0xC9B28D),
    ]
    for i in range(len(r.s) - 1):
        for a, c, t in strips:
            b.quad(r.at(i, a), r.at(i + 1, a), r.at(i + 1, c), r.at(i, c))
            for idx, side in ((i, a), (i + 1, a), (i + 1, c), (i, c)):
                d = r.s[idx]["d"]
                under = all(abs(d - x) > 120 for x in (2191, 4340, 6639, 9003, 11682))
                shade = abs(math.sin(d * 0.156 + side * 0.23 + 1.32 * math.sin(d / 56)))
                factor = 1 - 0.62 * (1 - smooth(0.12, 0.69, shade)) if under else 1
                b.colours.append((*[v * factor for v in lin(t)[:3]], 1))
    b.build(col)


def shore(d):
    return 11 + 4 * math.cos(d / 440) + 6 * (smooth(2900, 3310, d) - smooth(4700, 5100, d))


def land(r, col, theme, bc):
    field = bc.Builder("LoireBanks", "terrain")
    field.colours = []
    level = min(p["z"] for p in r.s) - 1.42
    court = r.pos(2191)[2]

    def height(p, o):
        d = p["d"]
        if o > 2.5:
            return p["z"] - 0.09 + (level - 0.46 - p["z"] + 0.09) * smooth(3.26, shore(d) + 0.45, o)
        land = (
            p["z"]
            - 0.11
            + smooth(6, 102, -o) * (4.35 + 3 * math.cos(d / 706)) * (0.81 + 0.23 * math.sin(o / 43))
        )
        # Lower the floodplain under the garden and excavate the moat.
        strength = (1 - smooth(63, 83, abs(d - 2191))) * smooth(4.7, 9.8, -o) * (1 - smooth(68, 93, -o))
        return land * (1 - strength) + (court - 1.08) * strength

    prev = None
    for i in range(len(r.s)):
        p = r.s[i]
        edge = shore(p["d"])
        row = []
        for o, t in (
            (-430, 0x6F8954),
            (-106, 0x86A659),
            (-63, 0xB1B161),
            (-37, 0x98AA59),
            (-11, 0x93AA5C),
            (-5, 0xA1AB60),
            (-2.52, 0xC8AA73),
            (2.52, 0xC6AD7A),
            (4.5, 0x7E9A53),
            (edge - 0.5, 0x93A26B),
            (edge + 0.5, 0xDCCA96),
            (edge + 3, 0x9B917B),
        ):
            x, y, _ = r.at(i, o)
            shade = (
                0.64 + 0.36 * smooth(0.18, 0.75, abs(math.sin(p["d"] * 0.14 + o * 0.08))) if -40 < o < -4 else 1
            )
            row.append(((x, y, height(p, o)), (*[v * shade for v in lin(t)[:3]], 1)))
        if prev:
            for a, b, c, e in zip(prev, prev[1:], row[1:], row):
                field.quad(a[0], e[0], c[0], b[0])
                field.colours.extend((a[1], e[1], c[1], b[1]))
        prev = row
    field.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return height(p, off)

    return None, sample


def direction(k, art, d, name, lane=-3.96):
    at, h = site(k, d, lane)
    green = lin(0x14603D)
    art.box(at(0, 0, -0.37), (0.103, 0.103, 2.83), h, lin(0x737F72))
    art.box(at(0, 0, 1.58), (0.12, 1.96, 0.59), h, green)
    art.box(at(-0.07, 0, 1.622), (0.04, 1.87, 0.51), h, CHALK)
    right = (math.sin(h), -math.cos(h), 0)
    up = (0, 0, 1)
    words(art, name, at(-0.102, -0.2, 1.816), right, up, 0.182, 1.3, 0x154827)
    art.box(at(0, 0, 2.24), (0.14, 0.39, 0.39), h, lin(0x28568C))
    words(art, "6", at(-0.093, 0, 2.331), right, up, 0.29, 0.29, 0xFFDA5C)

    # Green pictogram on white. A diamond frame, saddle, fork and wheels.
    def p(x, y):
        return at(-0.117, 0.61 - x, 1.829 + y)

    for x in (-0.157, 0.157):
        ring = [
            p(x + 0.108 * math.sin(a * math.tau / 12), 0.108 * math.cos(a * math.tau / 12)) for a in range(12)
        ]
        for j in range(12):
            beam(art, ring[j - 1], ring[j], 0.027, 0.026, green)
    for a, b in (
        ((-0.157, 0), (-0.09, 0.135)),
        ((-0.09, 0.135), (0.102, 0.147)),
        ((0.102, 0.147), (-0.015, 0)),
        ((-0.157, 0), (-0.015, 0)),
        ((-0.015, 0), (-0.107, 0.181)),
        ((0.157, 0), (0.084, 0.197)),
        ((0.07, 0.196), (0.136, 0.196)),
        ((-0.15, 0.18), (-0.049, 0.18)),
    ):
        beam(art, p(*a), p(*b), 0.029, 0.029, green)


def riverbanks(k, river, art, tree, level):
    previous = None
    farland = Painted(k, "peaks")
    for d in range(-80, 12461, 12):
        width = 218 + 54 * math.cos(d / 686) + 9 * math.sin(d / 63)
        edge = shore(d)
        row = []
        for off, z, t in (
            (edge - 2, level, 0x7FA292),
            (edge + 7, level, 0x6C9786),
            (width * 0.41, level, 0x538C93),
            (width - 8, level, 0x5B8682),
            (width, level, 0x8CA388),
            (width + 5, level + 0.43, 0xDEC891),
            (width + 23, level + 1.3, 0x7F9C5D),
            (width + 54, level + 6, 0x477557),
            (width + 190, level + 13 + 9 * math.cos(d / 256), 0x7D9F7D),
            (width + 290, level + 19 + 9 * math.sin(d / 371), 0x6D8D74),
        ):
            x, y, _ = k.road.pos(d, off)
            row.append(((x, y, z), lin(t)))
        if previous:
            for j, (a, b, c, e) in enumerate(zip(previous, previous[1:], row[1:], row)):
                (river if j < 4 else farland).face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        previous = row
        # Overlapping bankside coppices rather than a bare ribbon on the horizon.
        x, y, _ = k.road.pos(d, width + 26)
        canopy(farland, (x, y, level - 0.12), k.rng.uniform(13, 21), k.rng.uniform(6, 16), d, 0x719555, 6)
        plant(k, tree, d, width + 8, k.rng.uniform(10.66, 22), 1.63, 0, level - 0.12)
        if (d // 12) % 3 == 1:
            plant(k, tree, d + 6, width + 3, k.rng.uniform(8, 14), 1.03, 2, level - 0.62)

    for d in [135, 249, 402, *range(680, 12250, 251)]:
        if min(abs(d - x) for x in (6639, 9003, 11682)) < 202:
            continue
        off = 64 if d == 135 else k.rng.uniform(63, 119)
        at, _h = site(k, d, off)
        long = k.rng.uniform(27, 52)
        short = k.rng.uniform(6, 15)
        base = level - at(0, 0)[2]
        rings = []
        for ratio, z in ((1, 0), (0.89, 0.26), (0.69, 0.49), (0.57, 0.65)):
            ring = []
            for i in range(24):
                a = i * math.tau / 24
                u = long * math.cos(a)
                v = short * math.sin(a) * (1 + 0.18 * math.sin(3 * a))
                ring.append(at(ratio * u, ratio * v + u * 0.08 + z * 3, base + z))
            rings.append(ring)
        for j, colour in enumerate([0xBBAF83, 0xEBD49E, 0xD7BA80]):
            for n in range(24):
                art.face(
                    [rings[j][n - 1], rings[j][n], rings[j + 1][n], rings[j + 1][n - 1]], (lin(colour),) * 4
                )
        art.face(rings[-1], (TURF,) * 24)
        for j in range(-3, 4):
            w = 2.23 + abs(math.cos(j)) * 3.46
            x, y, z = at(j * long * 0.126, 2, base + 0.61)
            canopy(art, (x, y, z - 0.4), w * 0.78, 1.18 + 0.2 * w, d + j)
            if j % 2 == 0:
                plant(
                    k,
                    tree,
                    d,
                    off,
                    k.rng.uniform(7, 13),
                    k.rng.uniform(1, 1.52),
                    2 if j == 0 else int(d % 3 == 1),
                    level + 0.43,
                    (x, y),
                )
            else:
                canopy(art, (x, y + 1.2, z + 0.26), w * 0.68, w * 0.82, d)


def plant(k, tree, d, off, size, aspect, tile, z=None, point=None):
    x, y = point or k.road.pos(d, off)[:2]
    if z is None:
        z = k.height_at(x, y) - 0.13
    a = heading(d) + k.rng.uniform(-0.32, 0.32)
    half = min(size * aspect * 0.5, abs(off) - 3.19)
    u = (tile % 2) * 0.5
    v = (1 - tile // 2) * 0.5
    # Billboard axes cross so the crown keeps depth through each camera turn.
    for angle in (a, a + math.pi * 0.5):
        dx = half * math.cos(angle)
        dy = half * math.sin(angle)
        picture(
            tree,
            ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + size), (x - dx, y - dy, z + size)),
            ((u + 0.005, v + 0.005), (u + 0.495, v + 0.005), (u + 0.495, v + 0.495), (u + 0.005, v + 0.495)),
        )


def vineyards(k, art, vines):
    # Trellised rows run along the contour, with a clearing around the loge.
    for start, end in ((3110, 4351), (4490, 4720), (9700, 10440)):
        for i, d in enumerate(range(start, end, 4)):
            for j in range(12):
                s = d + 0.48 * (j % 4)
                off = -5.86 - 1.58 * j
                if 4328 < s < 4346 and 1 < j < 9:
                    continue
                x, y, _ = k.road.pos(s, off)
                z = k.height_at(x, y)
                h = heading(s)
                size = 1.59 + 0.08 * ((i + j) % 3)
                # Angle pairs of cut-outs to keep the distant rows legible head-on.
                for face in (-1, 1) if j < 4 else (1,):

                    def trellis(a, b, face=face, h=h, x=x, y=y, z=z, size=size):
                        return (
                            x + 2.28 * a * math.cos(h) - face * (0.146 + 0.21 * b) * math.sin(h),
                            y + 2.28 * a * math.sin(h) + face * (0.146 + 0.21 * b) * math.cos(h),
                            z - 0.07 + size * b,
                        )

                    picture(
                        vines,
                        (trellis(-1, 0), trellis(1, 0), trellis(1, 1), trellis(-1, 1)),
                        ((0.034, 0.008), (0.966, 0.008), (0.966, 0.993), (0.034, 0.993)),
                    )
                if j < 3:
                    art.box((x, y, z - 0.26), (0.088, 0.082, 1.91), h, lin(0x73563A))
                    art.box((x, y, z + 0.72), (4.05, 0.029, 0.029), h, IRON)
                    art.box((x, y, z + 1.23), (4.05, 0.025, 0.025), h, SHADE)
                    if not i % 3:
                        for distance in (s - 1.3, s + 0.28, s + 1.18):
                            a, b, _ = k.road.pos(distance, off + 0.31)
                            art.tube((a, b, z + 0.68), 0.042, 0.092, 0.19, lin(0xA68747), lin(0xD5C974), 6)
                if j < 5:
                    p, q = k.road.pos(s - 2.01, off), k.road.pos(s + 2.01, off)
                    shadow = lin(0x627540)
                    art.face(
                        [
                            (t[0], t[1] + dy, t[2] + z - k.road.pos(s)[2] + 0.034)
                            for t, dy in ((p, -0.45), (q, -0.45), (q, 0.45), (p, 0.45))
                        ],
                        (shadow,) * 4,
                    )
    x, y, _ = k.road.pos(4337, -13)
    m = Mason(k, art, None, 4337, -13, k.height_at(x, y), 0.38)
    m.block(0, 0, -0.53, 5.9, 4.35, 4.5, lin(0xF4DEB9))
    m.roof(0, 0, 3.9, 5.86, 4.5, 2.39)
    m.block(-2.01, 0, 4.1, 0.69, 0.63, 3.25, lin(0x964E32))
    m.block(-2.01, 0, 7.13, 0.83, 0.78, 0.32, CHALK)
    for j in (-2.81, 2.81, -0.9, 0.9):
        for i in range(12):
            m.block(j, 2.21, i * 0.32, 0.36 + 0.18 * (i % 2), 0.16, 0.29, lin(0xA45736))
    m.block(0, 2.17, 0, 1.49, 0.21, 2.62, lin(0x385453))
    for j in range(-3, 4):
        m.block(j * 0.19, 2.29, 0, 0.032, 0.041, 2.56, lin(0x557167))
    m.block(0, 2.24, 2.63, 2.01, 0.26, 0.22, CHALK)
    m.block(0, 2.37, -0.058, 2.16, 0.52, 0.26, SHADE)
    for j in (-1, 1):
        m.block(-2.96, j * 1.22, 1.29, 0.095, 1.18, 1.36, SLATE)
        m.block(-2.97, j * 1.22, 1.84, 0.13, 1.2, 0.096, CHALK)
        m.block(-2.97, j * 1.22, 1.28, 0.13, 0.09, 1.42, CHALK)


def caves(k, art, village, tree):
    for j in range(10):
        d = 4361 + j * 12
        at, h = site(k, d, -16)
        high = 9.2 + math.sin(j * 4.3) * 1.24
        art.box(at(0, 0, -0.75), (12.35, 9, high), h, lin(0xD4BFA2))
        for i in range(4):
            depth = k.rng.uniform(4.55, 5.42)
            art.box(
                at(0, depth * 0.5, i * high * 0.24 - 0.44),
                (12.59, depth, 0.25 * high),
                h,
                lin((0xC6B291, 0xCCB898, 0xD6C5A6, 0xE0CBAD)[i]),
            )
        art.box(at(0, 2.2, high - 0.74), (12.47, 7.23, 1.15), h, TURF)
        # The first vineyard-facing outcrop is cut into shelves, with a watchtower on the ridge.
        if j == 0:
            for step in range(6):
                at_x = -6.8 + step * 0.33
                height = high * 0.161
                art.box(
                    at(at_x, 0, step * height - 0.69),
                    (4.9, 10.64 - 0.39 * step, height + 0.12),
                    h,
                    lin((0xBCAB90, 0xEAD8B5, 0xDDC8A7)[step % 3]),
                )
                for i in range(3):
                    canopy(
                        art,
                        at(at_x - 2.51, 4.09 - i * 1.92, step * height - 0.93),
                        1.24,
                        2.37,
                        step + i,
                        0x6F8549,
                    )
        if j == 3:
            art.box(at(0, 0, high - 0.6), (4.8, 4.8, 7.16), h, STONE)
            for z in (0, 3.45, 6.54):
                art.box(at(0, 0, high + z), (5.23, 5.23, 0.34), h, CHALK)
            for n in range(4):
                for side in (-1, 1):
                    u = -2.1 + n * 1.39
                    art.box(at(u, side * 2.28, high + 6.87), (0.88, 0.5, 0.96), h, STONE)
                    art.box(at(side * 2.28, u, high + 6.87), (0.5, 0.88, 0.96), h, STONE)
            for side in (-1, 1):
                art.box(at(side * 1.28, 2.43, high + 4.19), (0.56, 0.12, 1.69), h, IRON)
                art.box(at(-2.43, side * 1.28, high + 4.19), (0.12, 0.56, 1.69), h, IRON)
        for q in (-4, 0, 4):
            for b in range(4):
                drop = k.rng.uniform(0.9, 3.3)
                canopy(art, at(q + 0.67 * b, 5.64, high - drop), 0.79, drop + 0.61, j + b, 0x608043, 5)
            if not (j == 3 and q == 0):
                plant(k, tree, d + q, -16, k.rng.uniform(7, 14), 0.61, j % 2, at(0, 0, high - 0.3)[2])
        if j % 3 == 1:
            art.box(at(0, 6, -0.63), (8.55, 5, 5.46), h, STONE)
            elevation(village, at, -4.17, 4.17, 8.57, -0.12, 4.98, (0, 0))
            art.roof(at(0, 6, 4.8), 8.7, 5, 2.46, h, SLATE)
            art.box(at(2.8, 6, 6.12), (0.63, 0.62, 2.17), h, SHADE)
        else:
            for u in (-2.9, 2.9):
                art.box(at(u, 5.58, -0.46), (3.64, 0.29, 2.56), h, IRON)
                for s in (-1, 1):
                    art.box(at(u + 1.97 * s, 5.59, -0.4), (0.46, 0.54, 2.54), h, CHALK)
                for b in range(12):

                    def arch(i, r, v, at=at, u=u):
                        a = math.pi * i / 12
                        return at(u + r * math.cos(a), v, 2.08 + r * math.sin(a))

                    art.face(
                        [
                            arch(b, 1.8, 5.86),
                            arch(b + 1, 1.8, 5.86),
                            arch(b + 1, 2.25, 5.86),
                            arch(b, 2.25, 5.86),
                        ],
                        (CHALK if b % 2 else STONE,) * 4,
                    )
                    art.face([at(u, 5.72, 2.04), arch(b, 1.81, 5.72), arch(b + 1, 1.81, 5.72)], (IRON,) * 3)
                for p in range(-5, 6):
                    art.box(
                        at(u + p * 0.294, 5.78, -0.19),
                        (0.221, 0.1, 2.42 + math.sqrt(3.05 - (p * 0.294) ** 2)),
                        h,
                        lin(0x5F5343),
                    )
                for b in (0.38, 1.82):
                    art.box(at(u, 5.85, b), (3.39, 0.16, 0.107), h, IRON)


def riverside(k, art, trees, level):
    # The Cher ends of the gallery meet a fringe of willows and a projecting sandbank.
    at, _ = location(k, 6639, 63, level, -0.73)
    for j in range(5):
        for i in range(6):
            u = 40.7 + i * 2.6 + 0.62 * j
            v = -2.4 + 3.83 * j + k.rng.uniform(-1, 1)
            x, y, z = at(u, v, 3.7)
            plant(k, trees, 6639, 31, k.rng.uniform(6, 12), 1.21, 2 if i % 3 else 0, z, (x, y))
    previous = None
    for radius, z, tint in (
        (1, -0.6, 0x61694B),
        (0.94, 0.44, 0xD0BC87),
        (0.69, 2.16, 0x688150),
        (0.51, 5.21, 0x4D6337),
    ):
        ring = []
        for j in range(25):
            a = j * math.tau / 25
            ring.append(
                at(49 + radius * (16.4 + 1.1 * math.sin(3 * a)) * math.sin(a), 6 + radius * 18 * math.cos(a), z)
            )
        if previous:
            for j in range(25):
                art.face([ring[j - 1], ring[j], previous[j], previous[j - 1]], (lin(tint),) * 4)
        previous = ring
    art.face(ring[::-1], (TURF,) * len(ring))
    # A different silhouette for the two wooded bluffs. Bend willow tips below the parapet.
    for d, off, rise, turn in ((9003, 67, 17.45, -0.58), (11682, 62, 20, -0.45)):
        at, _ = location(k, d, off, level + rise, turn)
        for side in (-1, 1):
            for i in range(21):
                u = side * (23.4 + i * 1.31)
                y = -4 + 6.31 * math.sin(i * 2.91)
                x, y, z = at(u, y, min(0, 2.2 - 0.76 * i) - 0.3)
                plant(k, trees, d, 22, k.rng.uniform(6.1, 14.61), 1.19, i % 2, z, (x, y))
            for i in range(13):
                u = side * (25 + i * 2.3)
                x, y, z = at(u, 6.5, min(0, 3.1 - 0.76 * i) - 2.3)
                plant(k, trees, d, 22, k.rng.uniform(9, 18.64), 1.04, 0, z, (x, y))
    # Amboise's lamp arms and two short sections of iron railing open onto the river view.
    metal = lin(0x273A37)
    for d in (8840, 8851, 8862, 8873, 9038, 9050, 9062):
        at, h = site(k, d, -4.92)
        art.box(at(0, 0, -0.38), (0.22, 0.22, 0.87), h, metal)
        art.box(at(0, 0, 0.38), (0.09, 0.09, 3.88), h, metal)
        for i in range(8):

            def crook(q, at=at):
                a = q * math.pi / 8
                return at(0, 0.41 - 0.41 * math.cos(a), 4.24 + 0.45 * math.sin(a))

            beam(art, crook(i), crook(i + 1), 0.073, 0.073, metal)
        art.tube(at(0, 0.82, 4.09), 0.36, 0.076, 0.19, metal, metal, 10)
        art.tube(at(0, 0.82, 3.83), 0.14, 0.26, 0.26, lin(0xFFDB91), CHALK, 10)
    for d0 in (8869, 9019):
        for i in range(18):
            at, h = site(k, d0 + 2 * i, 3.14)
            art.box(at(0, 0, -0.31), (0.07, 0.07, 1.32), h, metal)
            for z in (0.29, 0.96):
                art.box(at(1, 0, z), (2.07, 0.051, 0.053), h, metal)


def grasses(k, art):
    # Pale grasses, loosened gravel and small patches of poppies along the edge of the levee.
    for d in range(0, 12248, 3):
        if not any(abs(d - s) < 146 for s in (87, 2191, 4341, 6639, 9003, 11682)):
            continue
        for side in (-1, 1):
            off = side * k.rng.uniform(2.79, 3.06)
            at, h = site(k, d, off)
            for j in range(12):
                u = k.rng.uniform(-1.31, 1.31)
                v = k.rng.uniform(-0.19, 0.19)
                height = k.rng.uniform(0.06, 0.41)
                low, mid, high = (lin(0x63692B), lin(0x8E9C3D), lin(0xDBBA56))
                art.face(
                    [at(u, v, -0.49), at(u + 0.12, v + 0.076, -0.49), at(u - 0.09, v + 0.03, height)],
                    (low, mid, high),
                )
                if j % 3 == 0 and d % 4 == 0:
                    art.tube(
                        at(u - 0.09, v + 0.03, height - 0.013),
                        0.021,
                        0.056,
                        0.06,
                        lin(0x9F4635),
                        lin(0xFF6941),
                        5,
                        lin(0xDC4D30),
                    )
            if d % 4 == 1:
                art.box(at(0, -side * (abs(off) - 2.77), -0.19), (0.21, 0.12, 0.116), h, lin(0xB09B77))


def scenery(k):
    art = Painted(k)
    river = Painted(k, "sea")
    level = min(p["z"] for p in k.s) - 1.42

    def section(name):
        part = Painted(k)
        part.b = type(k.B["terrain"])(name, "terrain")
        part.b.colours = []
        k.B[name] = part.b
        return part

    castle = section("LoireMasonry")
    reflection = section("LoireReflection")
    facades = pictured(k, "LoireGallery")
    village = pictured(k, "CaveHouses")
    tree = pictured(k, "LoireTrees")
    chambord(k, castle, facades, river, reflection)
    chenonceau(k, castle, facades, reflection, level)
    clifftop(k, castle, facades, 9003, 67, False, level)
    clifftop(k, castle, facades, 11682, 62, True, level)
    riverbanks(k, river, art, tree, level)
    vineyards(k, art, pictured(k, "TrellisedVines"))
    caves(k, castle, village, tree)
    riverside(k, castle, tree, level)
    grasses(k, castle)
    for i, d in enumerate(range(-70, 12368, 17)):
        if abs(d - 2191) > 103 and not (3050 < d < 4730 or 9680 < d < 10495):
            wide = any(abs(d - x) < 125 for x in (6639, 9003, 11682))
            plant(
                k,
                tree,
                d,
                k.rng.uniform(-21, -16) if wide else k.rng.uniform(-11, -8.5),
                k.rng.uniform(10.3, 15.7),
                0.82,
                i % 2,
            )
            if i % 3:
                plant(k, tree, d + 5, -k.rng.uniform(27, 36), k.rng.uniform(13.6, 18.3), 0.89, 1)
        if i % 3 == 1 and all(abs(d - x) > 138 for x in (90, 2191, 6639, 9003, 11682)):
            plant(k, tree, d, max(8.87, shore(d) - 1.51), k.rng.uniform(9, 12), 0.92, 2, level - 0.49)
    # The grass path is kept in view between stands of pollarded willows.
    for d in (-33, 37, 147, 210, 294, 6493, 6790, 8817, 9097, 11525, 11809):
        plant(k, tree, d, max(9.55, shore(d) - 2.23), 13.36, 1.09, 2, level - 0.53)
    # Second and third rows across the fields break the horizon behind the château.
    for d in range(-50, 12301, 8):
        offset = -75 - math.sin(d / 113) * 18 - k.rng.uniform(4, 27)
        plant(k, tree, d, offset, k.rng.uniform(11.9, 23.2), k.rng.uniform(0.76, 1.34), 0 if d % 3 else 1)
        if d % 3:
            plant(k, tree, d + 5, offset - 9, k.rng.uniform(11, 25), 1.12, 0)
        if 2098 < d < 2287:
            plant(k, tree, d, -72, 16.71, 1.52, 0)
    for d in range(2098, 2287, 7):
        plant(k, tree, d, -77, 12.38 + (d % 5), 0.81, 1)
    # The middle floodplain is crossed by hedges and isolated oaks.
    for d in range(8, 12194, 41):
        if abs(d - 2191) > 102:
            for s in (0, 5, 11):
                plant(k, tree, d + s, -40 - 9 * math.sin(d * 0.101) - s / 2, k.rng.uniform(9.7, 16), 1.41, 0)
    for d in range(-6, 12300, 13):
        # Rushes rooted at the foot of the flood bank.
        x, y, _ = k.road.pos(d, shore(d) + 0.28)
        for j in range(7):
            u = x + 0.28 * j
            v = y - 0.13 * j
            art.face(
                (
                    (u - 0.13, v, level - 0.32),
                    (u + 0.14, v + 0.21, level - 0.32),
                    (u + 0.22, v + 0.27, level + 0.55 + k.rng.random() * 0.46),
                ),
                (lin(0x48573C), lin(0x607135), lin(0xB6AB65)),
            )
        if d % 5 == 0:
            plant(k, tree, d, shore(d) + 1.3, 2.31, 1.83, 2, level - 0.81)
    for d in (89, 1933, 4204, 6533, 8790, 11530):
        direction(k, art, d, "Loire à Vélo")
    for d, name in (
        (2143, "Chambord"),
        (4345, "Vouvray"),
        (6470, "Chenonceau"),
        (8909, "Amboise"),
        (11587, "Chaumont"),
    ):
        direction(k, art, d, name)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": lane,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x85976E},
    "road_half_width": 2.55,
    "sky": [0xFFEAB1, 0xE0F3F1, 0x8FCADD, 0x589DC6, 0x2F7EB1],
    "haze": 0xC5DADD,
    "light": [0xFFF0CF, 1.74],
    "fill": [0xD4E6F5, 0xA59D87],
    "sun_radius": 16,
    "sun_altitude": 0.78,
    "sun_azimuth": 0.56,
}
