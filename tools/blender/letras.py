"""Ruta 50, from the coffee slopes and painted towns into the frailejón páramo."""

import math
import sys

from iten_landmarks import picture, pictured
from letras_highlands import coffee, forest, palms, paramo
from letras_landmarks import summit, towns
from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        1.23 * math.sin(d / 792) + 0.61 * math.sin(d / 352) + 0.22 * math.sin(d / 167)
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    rows = []
    x = y = z = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = bc.STEP * i - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (
            max(-0.013, 0.052 + (s["level"] - mean) * 0.007) if 0 <= d < length else 0
        )
        h = bearing(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": grade * 100,
            }
        )
        z += bc.STEP * grade
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    for p in rows:
        p["z"] += 3679 - z
    return rows, stages, length, mean, 0.7


def road(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    deck = bc.Builder("Ruta50", "terrain")
    marks = bc.Builder("RoadPaint", "paint")
    deck.colours = []
    marks.colours = []

    def strip(mesh, i, left, right, z, c):
        mesh.quad(
            r.at(i, left, z),
            r.at(i + 1, left, z),
            r.at(i + 1, right, z),
            r.at(i, right, z),
        )
        base = lin(c)
        # Broken shade under the canopy. Use shared edge colours at each
        # section so the leaf shadows follow the grade without an overlay.
        for j, v in ((i, left), (i + 1, left), (i + 1, right), (i, right)):
            d = r.s[j]["d"]
            tree = 0.32 + 0.68 * smooth(7220, 12100, d) * (1 - smooth(17460, 18300, d))
            light = 1 - tree * (
                0.195
                + 0.18 * math.sin(0.48 * d + 0.66 * v)
                + 0.095 * math.cos(1.28 * d - 0.28 * v)
            )
            mesh.colours.append(tuple(a * light for a in base[:3]) + (1,))

    for i, p in enumerate(r.s[:-1]):
        strip(deck, i, -4.1, 4.1, 0, 0x535861 if p["d"] < 12200 else 0x454E54)
        for side in (-1, 1):
            x = side * 0.14
            strip(marks, i, x - 0.055, x + 0.055, 0.012, 0xF3B438)
            x = side * 3.77
            strip(marks, i, x - 0.06, x + 0.06, 0.012, 0xF6F2DD)
            # A lap of patched asphalt at the edge, then the gravel margin.
            x = side * 3.96
            strip(deck, i, x - 0.13, x + 0.13, 0.004, 0x434543)
            x = side * 4.35
            strip(
                deck,
                i,
                x - 0.25,
                x + 0.25,
                -0.022,
                0x826F57 if p["d"] < 13000 else 0x757670,
            )
        if i % 4 == 0:
            x = 0
            marks.quad(
                r.at(i, x - 0.048, 0.022),
                r.pos(p["d"] + 0.15, x - 0.048, 0.022),
                r.pos(p["d"] + 0.15, x + 0.048, 0.022),
                r.at(i, x + 0.048, 0.022),
            )
            marks.colours.extend([lin(0xFFF1A9)] * 4)
    deck.build(col)
    marks.build(col)


def terrace(d):
    # Level forecourts let the two towns and the drying sheds meet the road.
    return max(
        1 - smooth(111, 141, abs(d - 3661)),
        1 - smooth(115, 142, abs(d - 11880)),
        1 - smooth(53, 82, abs(d - 94)),
        1 - smooth(37, 61, abs(d - 21514)),
    )


def relief(d, off):
    span = max(0, abs(off) - 5.1)
    shoulder = 1 - terrace(d) * (1 - smooth(26, 63, span))
    if off > 0:
        # The valley falls away to the left, then rises to a second folded ridge.
        drop = (0.44 + 0.15 * math.sin(d / 370) + 0.04 * math.cos(d / 82)) * span
        opposite = (0.39 + 0.12 * math.cos(d / 129)) * span + 4 * math.sin(d / 79)
        ground = -drop + smooth(37, 124, span) * opposite
        # The far slope rises back above eye level: expose the two distant bends.
        for ridge in (7690, 14570):
            ground += (
                (1 - smooth(98, 148, abs(d - ridge - 67))) * smooth(30, 151, span) * 35
            )
    else:
        ground = span * (0.47 + 0.17 * math.sin(d / 335)) + smooth(8, 105, span) * (
            10 * math.sin(d / 140 + off / 52)
        )
        ground += (
            smooth(13300, 14270, d)
            * (1 - smooth(17440, 18000, d))
            * smooth(1, 15, span)
            * 8
        )
    # The exposed road cut under the summit is rounded, with smaller gullies
    # on the sheltered face. Leave an uninterrupted shoulder by the rider.
    ripple = smooth(6, 58, span) * (
        6.2 * math.sin(d / 46 + off / 18)
        + 8.35 * math.cos(d / 85 + off / 29)
        + 1.85 * math.cos(d / 9 + off / 6)
    )
    return -0.12 + shoulder * (ground * (1 - 0.51 * smooth(17450, 21200, d)) + ripple)


def land(r, col, theme, bc):
    b = bc.Builder("AndesBank", "terrain")
    b.colours = []
    prev = None
    for i in range(0, len(r.s), 2):
        p = r.s[i]
        d = p["d"]
        cold = smooth(17300, 20900, d)
        row = []
        for j, off in enumerate(
            (
                -185,
                -122,
                -70,
                -40,
                -21,
                -14,
                -9,
                -6,
                -4.6,
                -3.8,
                3.8,
                4.6,
                6,
                9,
                15,
                22,
                41,
                65,
                96,
                124,
                146,
                168,
                190,
            )
        ):
            x, y, _ = r.at(i, off)
            z = p["z"] + relief(d, off)
            warm = lin((0x427536, 0x508037, 0x80A444, 0x618334)[j % 4])
            cool = lin((0x796339, 0xA3904C, 0x718335, 0x764A29)[j % 4])
            shade = (
                0.91 + 0.21 * math.cos(d / 14 + 0.6 * j) + 0.17 * math.cos(d / 45 + j)
            )
            if 12000 < d < 17800:
                shade *= 0.66
            if (d < 118 or d > 17392) and abs(off) > 5:
                shade *= 0.86 + 0.14 * math.cos(off / 7 + d * 0.2)
            if terrace(d) > 0.8 and 6 < abs(off) < 18:
                shade *= 0.81
            if abs(off) < 5:
                shade *= 0.62
            color = tuple(
                (a + (c - a) * cold) * shade for a, c in zip(warm[:3], cool[:3])
            ) + (1,)
            row.append(((x, y, z), color))
        for end, index in ((0, 0), (len(row) + 1, -1)):
            (x, y, z), color = row[index]
            row.insert(
                end, ((x, y, z - 1900), tuple(v * 0.61 for v in color[:3]) + (1,))
            )
        if prev:
            for a, c, e, f in zip(prev, prev[1:], row[1:], row):
                b.quad(a[0], f[0], e[0], c[0])
                b.colours.extend((a[1], f[1], e[1], c[1]))
        prev = row
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        along = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return p["z"] + along * p["g"] / 100 + relief(p["d"] + along, off)

    return None, sample


def verge(k, art):
    # Galvanised rail follows the road on drop-offs with unguarded outlooks.
    metal = lin(0xB5B9B0)
    dark = lin(0x626A6C)
    for start in range(196, 22150, 224):
        last = None
        for d in range(start, start + 89, 8):
            if terrace(d) > 0.16 or abs(d - 7709) < 52:
                last = None
                continue
            h = bearing(d)
            art.box(k.road.pos(d, 4.74, -0.26), (0.12, 0.1, 0.96), h, dark)
            section = [
                k.road.pos(d, off, z)
                for off, z in ((4.71, 0.45), (4.65, 0.56), (4.71, 0.68), (4.82, 0.68))
            ]
            if last:
                for i in range(3):
                    c = metal if i != 1 else dark
                    art.face(
                        (last[i], section[i], section[i + 1], last[i + 1]), (c,) * 4
                    )
            last = section
    for d in range(102, 22150, 64):
        if terrace(d) > 0.15 or abs(d - 16940) < 63:
            continue
        h = bearing(d)
        art.box(k.road.pos(d, -4.94, -0.34), (0.14, 0.14, 1.21), h, lin(0xF1ECDC))
        art.box(k.road.pos(d, -4.94, 0.64), (0.146, 0.146, 0.15), h, lin(0x303D40))
        art.box(
            k.road.pos(d - 0.08, -4.94, 0.666), (0.018, 0.088, 0.07), h, lin(0xFFE374)
        )


def switchbacks(k, art):
    # A minor road seen across the valley, built on the same sampled ground.
    for d in (1360, 5210, 7690, 8940, 12610, 14570, 16920, 18940):
        previous = None
        for i in range(137):
            phase = i * math.pi / 44
            u = d + 86 + 74 * math.sin(phase)
            offset = 63 + i * 0.67
            du = 74 * math.pi / 44 * math.cos(phase)
            length = math.hypot(0.67, du)
            edge = []
            cx, cy, _ = k.road.pos(u, offset)
            road_z = k.height_at(cx, cy) + 0.64
            for width in (-3.52, -3.14, -2.73, 2.73, 3.14, 3.52):
                x, y, _ = k.road.pos(
                    u + width * 0.67 / length, offset - width * du / length
                )
                edge.append((x, y, road_z - (5.9 if abs(width) > 3.45 else 0)))
            if previous:
                for j in range(5):
                    tint = lin((0x8F896D, 0xDEC8A3, 0x6E787D, 0xD2C09C, 0x8F896D)[j])
                    art.face(
                        (edge[j], previous[j], previous[j + 1], edge[j + 1]),
                        (tint,) * 4,
                    )
            previous = edge


def scenery(k):
    art = Painted(k)
    towns(k, art)
    summit(k, art)
    verge(k, art)
    switchbacks(k, art)
    plants = pictured(k, "LetrasFlora")
    trees = pictured(k, "CloudForest")
    sky = pictured(k, "Cordillera")

    for j in range(36):

        def at(n, h):
            th = math.tau * n / 36
            return (5800 + 13700 * math.cos(th), 13800 * math.sin(th), -520 + h)

        u = j % 9 / 9
        v = (j % 9 + 1) / 9
        if (j // 9) % 2:
            u, v = 1 - u, 1 - v
        picture(
            sky,
            (at(j, 0), at(j + 1, 0), at(j + 1, 6350), at(j, 6350)),
            ((u, 0), (v, 0), (v, 1), (u, 1)),
        )
    # A wide, low folded valley fills the distance beneath the three skyline sectors.
    foothills = Painted(k, "peaks")
    for ix in range(-8, 25):
        for iy in range(-12, 13):

            def fold(dx, dy, ix=ix, iy=iy):
                x = (ix + dx) * 880
                y = (iy + dy) * 850
                z = (
                    1370
                    + 135 * math.cos(x / 861 + y / 603)
                    + 86 * math.sin(y / 491)
                    + 112 * math.cos(x / 1081 - y / 560)
                )
                return (x, y, z)

            c = lin((0x688367, 0x65836C, 0x718B72)[(ix + 2 * iy) % 3])
            foothills.face((fold(0, 0), fold(1, 0), fold(1, 1), fold(0, 1)), (c,) * 4)

    def plant(d, off, height, aspect, kind):
        # Keep the whole leaf card outside the paved shoulder, including on bends.
        off = math.copysign(max(abs(off), 4.9 + height * aspect / 2), off)
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y) - min(height * 0.063, 0.61)
        yaw = bearing(d) + k.rng.uniform(-0.53, 0.53)
        half = height * aspect * 0.5
        dx = math.sin(yaw) * half
        dy = math.cos(yaw) * half
        u = (kind % 2) * 0.5 + 0.003
        v = 0.503 if kind < 2 else 0.003
        top = v + (0.494 if kind < 4 else 0.994)
        target = plants if kind < 4 else trees
        picture(
            target,
            (
                (x - dx, y - dy, z),
                (x + dx, y + dy, z),
                (x + dx, y + dy, z + height),
                (x - dx, y - dy, z + height),
            ),
            ((u, v), (u + 0.494, v), (u + 0.494, top), (u, top)),
        )

    coffee(k, art, plant)
    palms(k, art, plant)
    forest(k, art, plant)
    # Shade trees and coffee hedges frame the square. Keep the spires open.
    for d in (3620, 11840):
        for j in range(-7, 14):
            plant(d + j * 9, -46 - (j % 4) * 3, 12 + 6 * math.sin(j / 3), 1.21, 4)
            plant(d + j * 9, 36 + 2 * (j % 4), 12 + 4.8 * math.sin(1.73 * j), 1.17, 4)
        for a, b, c in (
            (6, 21, 8.9),
            (12, 24, 9.6),
            (23, 22, 8.4),
            (28, -25, 10.5),
            (6, -22, 7.8),
            (17, -28, 14.4),
        ):
            plant(d + a, b, c, 1.07, 4)
    for d in range(13, 7900, 22):
        for j in range(3):
            plant(
                d + j * 7,
                -42 - 8 * j - 9 * math.sin(d / 37),
                11.9 + 5.4 * math.sin(j + d),
                1.27,
                4,
            )
            if abs(d - 3660) > 120 and abs(d - 7700) > 90:
                plant(d + j * 3, 30 + 5 * j, 8 + 3 * math.sin(j + d), 1.2, 1)
    for d in range(17820, 22250, 5):
        for j in range(3):
            plant(
                d + j,
                -17 - 11 * j - 5 * math.sin(d),
                1.93 + 0.98 * math.sin(d * 4.1 + j),
                1.13,
                3,
            )
    paramo(k, art, plant)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": road,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x748553},
    "road_half_width": 4.1,
    "sky": [0xDBE3D1, 0xBBD9DE, 0x92C5DE, 0x70A8D3, 0x5588BD],
    "haze": 0xC5D3C1,
    "light": [0xFFF0CB, 1.68],
    "fill": [0xC1D9E4, 0xA89975],
    "sun_radius": 16,
    "sun_altitude": 0.80,
    "sun_azimuth": 0.76,
}
