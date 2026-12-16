"""Highway 82 climbs the west approach to the 12,095 ft Continental Divide."""

import math
from itertools import pairwise

from worldkit import Painted, lin, smooth

LENGTH = 15200
HAIRPINS = ((7860, 44), (8820, -45), (10390, 43), (12090, -44), (13910, 52), (14560, -47))


def bearing(d):
    heading = 0.20 + 0.15 * math.sin(d / 302) + 0.085 * math.sin(d / 96)
    for centre, radius in HAIRPINS:
        arc = 2.67 * abs(radius)
        t = max(0, min(1, (d - centre) / arc + 0.5))
        heading += math.copysign(2.67, radius) * t
    return heading


def lay(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in st) / length
    base = (3687 - 2790) / length
    grade_per_level = 0.49
    stages = []
    z = 2790
    for s in st:
        g = base + (s["level"] - mean) * grade_per_level / 100
        stages.append((s["from"], s["to"], z, g))
        z += (s["to"] - s["from"]) * g
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        heading = bearing(d)
        if i:
            mid = bearing(d - bc.STEP * 0.5)
            x += bc.STEP * math.cos(mid)
            y += bc.STEP * math.sin(mid)
        a, b, z, g = next((r for r in stages if d < r[1]), stages[-1])
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z + (min(b, max(a, d)) - a) * g,
                "h": heading,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * g,
            }
        )
    return rows, st, length, mean, grade_per_level


def road(r, st, length, col, theme):
    import sys

    bc = sys.modules[type(r).__module__]
    asphalt = bc.Builder("Road", "asphalt")
    paint = bc.Builder("HighwayPaint", "paint")
    yellow = bc.Builder("CentreLine", "yellow")
    for i in range(len(r.s) - 1):

        def band(batch, a, b, z, i=i):
            batch.quad(r.at(i, a, z), r.at(i, b, z), r.at(i + 1, b, z), r.at(i + 1, a, z))

        band(asphalt, 3.63, -3.63, 0.012)
        for side in (-1, 1):
            band(yellow, side * 0.133 + 0.052, side * 0.133 - 0.052, 0.029)
            band(paint, side * 3.36 + 0.055, side * 3.36 - 0.055, 0.029)
    for batch in (asphalt, paint, yellow):
        batch.build(col)


def land(r, col, theme, bc):
    batch = bc.Builder("SawatchGround", "terrain")
    batch.colours = []
    rows = r.s
    lookout = r.pos(12080)
    direction = rows[r.index(12080)]["h"]
    east = (math.cos(direction), math.sin(direction))
    north = (-east[1], east[0])

    def altitude(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        p = rows[i]
        side = (x - p["x"]) * -math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        # Rise consistently to the north, including on the return traverses.
        north_offset = y - p["y"]
        slope = 0.22 * north_offset if p["d"] > 6900 else 0.12 * north_offset
        undulation = (
            math.sin(x / 115 + y / 172) * 11
            + math.sin(y / 52 - x / 116) * 4.6
            + math.sin(x / 24 + y / 32) * 1.8
        )
        z = p["z"] - 1.2 + smooth(5, 44, dist) * (slope + undulation)
        if p["d"] < 5680 and side < 0:
            bed = (
                -10 - 2 * math.sin(p["d"] / 55) if 1940 < p["d"] < 2560 else -(16 + 8 * math.sin(p["d"] / 130))
            )
            channel = 1 - smooth(3, 12, abs(side - bed))
            z -= channel * 4.8 * smooth(5, 11, dist)
        if 8560 < p["d"] < 9050 and side < 0:
            # The right-hand cut lies inside the bend. Keep the uphill return visible over it.
            turn = smooth(8560, 8700, p["d"]) * (1 - smooth(8900, 9050, p["d"]))
            z -= turn * smooth(4.73, 24, dist) * (min(30, 5 + dist * 0.34))
        if p["d"] > 15020 and side < -5:
            z -= smooth(5, 9, dist) * smooth(15020, 15068, p["d"]) * max(0, z - 3682)
        # The headwall below the eastern overlook opens to both lakes. Keep the other traverses on their beds.
        dx, dy = x - lookout[0], y - lookout[1]
        along = dx * east[0] + dy * east[1]
        across = dx * north[0] + dy * north[1]
        if -120 < along < 2400:
            # A broad glacial bowl joins the shoulders gradually, including the outside of the bend.
            width = 260 + max(0, along) * 1.07
            basin = 1 - smooth(width * 0.60, width * 1.45, abs(across - along * 0.21))
            taper = smooth(-120, 50, along) * (1 - smooth(1900, 2400, along))
            level = lookout[2] - 8.5 - min(94, max(0, along) * 0.61)
            z += basin * taper * smooth(5, 44, dist) * (min(z, level) - z)
        return z

    def face(points, tone):
        batch.quad(*points)
        batch.colours.extend([lin(tone)] * 4)

    # The entire hillside shares one terrain surface, including under both arms of each hairpin.
    cell = 36
    xs = range(math.floor(min(p["x"] for p in rows)) - 260, math.ceil(max(p["x"] for p in rows)) + 290, cell)
    ys = range(math.floor(min(p["y"] for p in rows)) - 300, math.ceil(max(p["y"] for p in rows)) + 260, cell)
    ground = [[altitude(x, y) for x in xs] for y in ys]
    # On the tight bends the two arms share a hillside but sit at very different heights.
    # Cut the coarse ground below the pavement on both possible exported diagonals.
    for d in range(-60, LENGTH + 160):
        for offset in (-4.8, -2.4, 0, 2.4, 4.8):
            x, y, z = r.pos(d, offset)
            i, j = math.floor((x - xs[0]) / cell), math.floor((y - ys[0]) / cell)
            u, v = (x - xs[i]) / cell, (y - ys[j]) / cell
            low, high = ground[j], ground[j + 1]
            a, b, c, e = low[i], low[i + 1], high[i + 1], high[i]
            peak = max(
                a + u * (b - a) + v * (e - a) + w * (a + c - b - e) for w in (min(u, v), max(0, u + v - 1))
            )
            if peak > z - 1.24:
                cut = peak - z + 1.24
                low[i] -= cut
                low[i + 1] -= cut
                high[i] -= cut
                high[i + 1] -= cut
    last = None
    for y, heights in zip(ys, ground, strict=True):
        row = [(x, y, z) for x, z in zip(xs, heights, strict=True)]
        if last:
            for j, (p, q) in enumerate(pairwise(row)):
                x, _, z = p
                coarse = math.sin(x / 59 + y / 54) + math.cos(y / 37 - x / 83)
                if z < 3260:
                    color = 0x62642D if coarse > 0 else 0x454F36
                elif z < 3450:
                    color = 0x826238 if coarse > 0.2 else 0x5A593C
                else:
                    color = 0x9D836B if coarse > 0.65 else 0x83836E if coarse > -0.5 else 0x8D7864
                face((last[j], last[j + 1], q, p), color)
        last = row
    for sign in (-1, 1):
        last = None
        for i in range(0, len(rows), 2):
            row = []
            for off in (3.56, 5, 9, 16, 28):
                x, y, z = r.at(i, sign * off)
                row.append((x, y, z - 0.12 if off < 6 else altitude(x, y) + (0.35 if off < 20 else -0.5)))
            if last:
                for j, c in enumerate((0x796853, 0x796041, 0x696339, 0x656139)):
                    face((last[j], row[j], row[j + 1], last[j + 1]), c)
            last = row
    batch.build(col)
    return None, altitude


def scenery(k):
    art = Painted(k)
    from independence_landmarks import landmarks

    landmarks(k, art)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "surface_builder": road,
    "land_builder": land,
    "land": {"mid": 0x796744},
    "terrain": {"sea": False},
    "sky": [0xCAEAFA, 0x83BAE1, 0x4887C9, 0x2E6BBB, 0x1C559D],
    "haze": 0xCCD1CD,
    "light": [0xFFF3DC, 2.03],
    "fill": [0xC5D7E6, 0x8B806C],
    "sun_altitude": 0.50,
    "sun_azimuth": -0.85,
    "palette": {"asphalt": 0x44464A, "yellow": 0xFFBF11, "paint": 0xFAFAEF},
}
