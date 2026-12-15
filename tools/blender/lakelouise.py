"""Lake Louise, from the Château terrace and canoe dock to the mountain roads."""

import math
import sys
from itertools import pairwise

from iten_landmarks import picture, pictured
from lakelouise_shore import (
    boathouse,
    chateau,
    fairview,
    flats,
    forest,
    shore,
    verge,
    wayfinding,
)
from worldkit import Painted, lin, smooth


def bearing(d):
    return 0.29 * math.sin(d / 468) - 0.16 * math.cos(d / 216) + 0.28 * math.sin(d / 1190)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 1738
    rows = []
    for i in range(math.ceil((bc.LEAD_IN + length + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        g = (stage["level"] - mean) * 0.0025 if 0 <= d < length else 0
        h = bearing(d)
        rows.append(
            {"d": d, "x": x, "y": y, "z": z, "h": h, "k": bearing(d + 0.5) - bearing(d - 0.5), "g": g * 100}
        )
        z += g * bc.STEP
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.25


def road(r, st, length, col, theme):
    """Loose gravel by the lake. The two mountain roads have different centrelines."""
    bc = sys.modules[type(r).__module__]
    b = bc.Builder("LouiseGravel", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        parkway = 3380 <= d < 5252
        paved = parkway or d >= 6740
        surface = 0x5D6268 if paved else 0xB3AB98
        wheel = 0x666A6C if paved else 0xA19887
        edge = 0x888578 if paved else 0x978E77
        if paved:
            # Build the paint into the running surface. An elevated decal
            # intersects the pavement in the camera's distant depth range.
            half = [0.06, 0.2, 1.3, 2.7, 2.89, 2.99, 3.03, 3.5] if parkway else [0.08, 1.3, 2.7, 3.03, 3.5]
            widths = [-v for v in reversed(half)] + half
            for a, c in pairwise(widths):
                offset = abs((a + c) / 2)
                if (parkway and 0.06 < offset < 0.2) or (not parkway and offset < 0.08):
                    shade = 0xFFC329
                elif parkway and 2.89 < offset < 2.99:
                    shade = 0xEDE8D7
                elif offset > 3.03:
                    shade = edge
                else:
                    shade = wheel if 1.3 < offset < 2.7 else surface
                b.quad(r.at(i, a), r.at(i + 1, a), r.at(i + 1, c), r.at(i, c))
                b.colours.extend([lin(shade)] * 4)
        else:
            widths = [-3.5, -3.03, -2.7, -2, -1.33, -0.84, 0, 0.84, 1.33, 2, 2.7, 3.03, 3.5]
            shades = [
                edge,
                edge,
                surface,
                surface,
                wheel,
                surface,
                surface,
                surface,
                wheel,
                surface,
                surface,
                edge,
                edge,
            ]
            for a, c, lo, hi in zip(widths, widths[1:], shades, shades[1:]):
                b.quad(r.at(i, a), r.at(i + 1, a), r.at(i + 1, c), r.at(i, c))
                b.colours.extend((lin(lo), lin(lo), lin(hi), lin(hi)))
    b.build(col)


def edge(d):
    # Open a seam at the dock and a broad forest floor beside the creek.
    woods = smooth(3310, 3630, d) - smooth(4910, 5320, d) + smooth(6580, 6910, d)
    return 14 + 2.65 * math.sin(d / 98) + 24 * woods - 5.2 * math.exp(-(((d - 1233) / 83) ** 2))


def land(r, col, theme, bc):
    b = bc.Builder("LouiseBank", "terrain")
    b.colours = []
    level = min(a["z"] for a in r.s) - 1.15

    def height(d, off, z):
        if off > 3:
            apron = smooth(3380, 3680, d) - smooth(4940, 5210, d) + smooth(6695, 7040, d)
            drop = smooth(4.58 + 15.5 * apron, edge(d) + 1.5, off)
            verge = z - 0.129 - 0.047 * smooth(4, 5, off)
            ledge = (1 - smooth(2.15, 3.65, abs(d - 4153))) * smooth(3.64, 4.68, off)
            return verge + (level - 0.59 - verge) * drop - ledge * 1.265 * (1 - drop)
        lobby = smooth(47, 75, d) * (1 - smooth(210, 240, d))
        return z - 0.137 + smooth(7 + 45 * lobby, 164, -off) * (41 + 26 * math.sin(d / 247))

    last = None
    distances = sorted(set([q["d"] for q in r.s] + [4153 + v for v in (-3.6, -2.1, 0, 2.1, 3.6)]))
    for d in distances:
        row = []
        bank = edge(d)
        for off, shade in (
            (-275, 0x2A493D),
            (-144, 0x355648),
            (-64, 0x3A5D4B),
            (-29, 0x47694B),
            (-17, 0x4C724D),
            (-9, 0x617B4E),
            (-6.48, 0x657C42),
            (-5, 0x748A52),
            (-3, 0x8F8368),
            (3.2, 0x988469),
            (4.7, 0xA29578),
            (4.7 + (bank - 4.7) * 0.166, 0x878963),
            (4.7 + (bank - 4.7) * 0.326, 0x768656),
            (4.7 + (bank - 4.7) * 0.481, 0x667851),
            (4.7 + (bank - 4.7) * 0.648, 0x6B8456),
            (4.7 + (bank - 4.7) * 0.811, 0x798565),
            (bank, 0x7E807C),
            (bank + 2, 0x6B9088),
        ):
            x, y, z = r.pos(d, off)
            # Broken shade from the forest edge. Keep the sunlit gravel
            # continuous across the seam and avoid colour bands on the banks.
            patch = math.sin(0.691 * d + 1.29 * off) * math.cos(0.131 * d + 0.334 * off)
            light = 1 - smooth(3, 9.1, abs(off)) * (0.235 + 0.319 * patch)
            red, green, blue, _ = lin(shade)
            row.append(((x, y, height(d, off, z)), (light * red, light * green, light * blue, 1.0)))
        if last:
            for a, c, e, f in zip(last, last[1:], row[1:], row):
                b.quad(a[0], f[0], e[0], c[0])
                b.colours.extend((a[1], f[1], e[1], c[1]))
        last = row
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return height(p["d"], off, p["z"])

    return None, sample


def lake(k, level):
    water = Painted(k, "sea")
    last = None
    # The far rows run parallel to the valley, even where the road turns.
    # Extruding them along the bend normals would fold the lake into itself.
    for d in range(-80, 8185, 8):
        shore = edge(d)
        row = []
        for off, col in (
            (shore - 2, 0x92C8AD),
            (shore + 5, 0x5FD3C6),
            (shore + 24, 0x3FC8CD),
            (shore + 71, 0x25B0BC),
        ):
            x, y, _ = k.road.pos(d, off)
            row.append(((x, y, level), lin(col)))
        for bank, tint in ((1010, 0x2BA5AD), (1220, 0x329393), (1860, 0x467875)):
            row.append(((x, bank, level), lin(tint)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                water.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        last = row
    return water


def skyline(k, level):
    peaks = pictured(k, "VictoriaGlacier")
    # Wrap the source image around the head of the lake. A narrower arc leaves
    # room for the dark foreground spurs and distant, snow-striped side walls.
    # The photograph has a coarse cut-out around its peaks. Follow the actual
    # skyline with a strip just inside that alpha edge, tracing left to right.
    silhouette = (
        (0, 63),
        (39, 38),
        (70, 26),
        (88, 32),
        (128, 46),
        (177, 31),
        (198, 38),
        (243, 65),
        (262, 73),
        (317, 89),
        (345, 110),
        (395, 125),
        (418, 145),
        (451, 162),
        (478, 211),
        (505, 276),
        (562, 249),
        (611, 225),
        (639, 220),
        (685, 192),
        (747, 217),
        (783, 218),
        (811, 201),
        (883, 208),
        (917, 194),
        (960, 160),
        (1014, 149),
        (1053, 146),
        (1093, 129),
        (1128, 143),
        (1161, 157),
        (1237, 184),
        (1264, 224),
        (1306, 234),
        (1372, 219),
        (1402, 237),
        (1453, 241),
        (1491, 274),
        (1524, 263),
        (1557, 237),
        (1579, 248),
        (1611, 266),
        (1639, 254),
        (1708, 214),
        (1732, 230),
        (1756, 254),
        (1808, 268),
        (1855, 239),
        (1887, 263),
        (1920, 276),
    )

    def ridge(pixel, top):
        angle = 0.994 - pixel / 1920 * 1.569
        return (
            2450 + 8800 * math.cos(angle),
            523 + 8800 * math.sin(angle),
            level - 32 + 3140 * top * smooth(-980, 48, pixel),
        )

    # Ease the high cut edge back into the spurs. A vertical photo edge
    # shows through a saddle when the camera turns to the floating dock.
    silhouette = tuple((-a, b) for a, b in reversed(silhouette[1:27])) + silhouette
    for (a, b), (c, d) in pairwise(silhouette):
        s = 1 - b / 615
        t = 1 - d / 615
        left = abs(a) / 1920
        right = abs(c) / 1920
        picture(
            peaks,
            (ridge(a, 0), ridge(c, 0), ridge(c, t), ridge(a, s)),
            ((left, 0), (right, 0), (right, t), (left, s)),
        )

    slopes = type(k.B["terrain"])("FairviewRock", "terrain")
    slopes.colours = []
    k.B["FairviewRock"] = slopes
    previous = None
    for d in range(-1250, 10000, 25):
        rows = []
        bank = 1470 + 103 * math.sin(d / 621) + 91 * math.sin(d / 328)
        height = (
            145
            + 584 * math.exp(-(((d - 5530) / 1247) ** 2))
            + 735 * math.exp(-(((d - 7589) / 1128) ** 2))
            + 449 * math.exp(-(((d - 261) / 859) ** 2))
        )
        height *= 1 + 0.049 * math.sin(d / 148) + 0.021 * math.sin(d / 31) + 0.037 * math.sin(d / 68)
        for j, (distance, rise) in enumerate(
            (
                (0, 0),
                (93, 0.058),
                (188, 0.139),
                (269, 0.26),
                (315, 0.296),
                (335, 0.411),
                (417, 0.43),
                (462, 0.58),
                (546, 0.64),
                (616, 0.71),
                (683, 0.86),
                (743, 1),
                (988, 0.71),
            )
        ):
            x = d + 28 * math.sin(d / 76 + j * 0.267) + 8 * math.sin(d / 34 + j * 0.591)
            y = bank + distance + rise * (23 * math.sin(d / 18) + 19 * math.sin(d / 52))
            noise = 18 * math.sin(d / 52 + j * 0.43) + 21 * math.sin(d / 81 + j * 0.71)
            z = level + rise * height + (noise * rise if j else -2)
            snow = level + 478 + 43 * math.sin(d / 27) + 58 * math.sin(d / 67)

            if j < 4:
                tint = (0x0F2B2C, 0x1E3A33, 0x244A38, 0x375445)[j]
            elif z > snow and j in (6, 8, 10, 11, 12):
                tint = 0xEBF3F8
            else:
                tint = (0x394557, 0x616D80, 0x2D3A48, 0x546570)[j % 4]
            rows.append(((x, y, z), lin(tint)))
        if previous:
            for a, b, c, e in zip(previous, previous[1:], rows[1:], rows):
                slopes.quad(a[0], e[0], c[0], b[0])
                slopes.colours.extend((a[1], e[1], c[1], b[1]))
        previous = rows
        # A staggered treeline follows the water, rising part way up each
        # buttress. Share the rock batch to keep the distant shore in view.
        for i in range(5):
            a = d + i * 5
            b = 1470 + 103 * math.sin(a / 621) + 91 * math.sin(a / 328)
            tip = level + 15 + 11 * math.sin(a / 29) ** 2 + 7 * math.cos(a / 1.97)
            slopes.faces.append(
                tuple(
                    slopes.v(p)
                    for p in (
                        (a - 7.897, b - 32, level - 0.54),
                        (a + 7.056, b - 32, level - 0.54),
                        (a + 0.263, b - 29, tip),
                    )
                )
            )
            slopes.colours.extend((lin(0x112F34), lin(0x213F37), lin(0x355738)))


# Place foreground trees and lupins only beyond the space reserved for the
# Château, dock stair, silt flats, creek bridge, lookout and bicycle signs.
def reserved(d, off):
    return (
        off < 0
        and (20 < d < 228 and off > -72 or 4150 < d < 4178 and off > -16 or 7511 < d < 7584 and off > -17)
        or off > 0
        and (1184 < d < 1301 or 2610 < d < 2900 or 4131 < d < 4182 or 5813 < d < 5903 or 7498 < d < 7561)
    )


def conifers(k):
    trees = pictured(k, "LouiseSpruce")
    for d in range(-61, 8193, 5):
        for j in range(4):
            station = d + k.rng.uniform(-4, 4)
            if 3331 < station < 5127 and j < 2 or 6872 < station and j == 0:
                off = k.rng.uniform(8, edge(station) - 4)
            else:
                off = -k.rng.uniform(8, 99)
            if reserved(station, off):
                continue
            size = k.rng.uniform(9, 26)
            x, y, _ = k.road.pos(station, off)
            z = k.height_at(x, y) - 1.19
            yaw = bearing(station) + k.rng.uniform(-0.479, 0.479)
            # A near conifer must never reach the lane, even along the inside of a bend.
            half = min((abs(off) - 4.592) * 0.93, size * 0.247)
            dx = half * math.sin(yaw)
            dy = half * math.cos(yaw)
            u = 0.25 * k.rng.randrange(2)
            picture(
                trees,
                ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + size), (x - dx, y - dy, z + size)),
                ((u, 0), (u + 0.25, 0), (u + 0.25, 1), (u, 1)),
            )


def scenery(k):
    art = Painted(k)
    level = min(a["z"] for a in k.road.s) - 1.15
    walls = pictured(k, "ChateauWalls")
    skyline(k, level)
    water = lake(k, level)
    conifers(k)
    chateau(k, art, walls)
    boathouse(k, art, walls, level)
    flats(k, art, water, level)
    forest(k, art, water)
    fairview(k, art)
    wayfinding(k, art)
    shore(k, art, reserved)
    verge(k, art, reserved)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": road,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x76835E},
    "road_half_width": 3.5,
    "sky": [0xBEE0E6, 0x95CBF0, 0x74AAE3, 0x347DBE, 0x154C85],
    "haze": 0xBCDCE4,
    "light": [0xFFF7E1, 1.78],
    "fill": [0xC8DEE9, 0xA49A80],
    "sun_altitude": 0.70,
    "sun_azimuth": 0.83,
}
