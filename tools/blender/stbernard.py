"""The Great Saint Bernard road from the avalanche galleries to the hospice and col."""

import itertools
import math
from random import Random

from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = [
    [0, 1600],
    [2226.6666666666665, 1687.1993],
    [2451.6666666666665, 1700.7356],
    [2851.6666666666665, 1715.2002],
    [3076.6666666666665, 1728.7365],
    [3476.6666666666665, 1743.2011],
    [3726.6666666666665, 1758.9914],
    [4860.0, 1810.1743],
    [5993.333333333333, 1868.1572],
    [7193.333333333333, 1933.1508],
    [7593.333333333333, 1945.2154],
    [8585.0, 1995.9504],
    [9635.0, 2052.8199],
    [10685.0, 2115.9893],
    [11218.333333333334, 2132.0754],
    [12118.333333333334, 2180.8206],
    [13018.333333333334, 2234.9659],
    [14018.333333333334, 2298.1273],
    [14591.666666666668, 2315.4198],
    [15229.166666666668, 2353.7727],
    [15937.500000000002, 2398.512],
    [16645.833333333336, 2447.5013],
    [17412.500000000004, 2470.625],
]


def height(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return PROFILE[-1][1]


def heading(d):
    bearing = 0.21 + 0.16 * math.sin(d / 381) + 0.08 * math.sin(d / 137)
    for centre, radius in (
        (1850, 48),
        (3810, -42),
        (4153, 38),
        (5670, -41),
        (7330, 43),
        (9100, -53),
        (10960, 45),
        (12200, -48),
        (14100, 52),
        (14840, -47),
    ):
        turn = 2.64
        t = max(0, min(1, (d - centre) / (abs(radius) * turn) + 0.5))
        bearing += math.copysign(turn * t, radius)
    return bearing


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": height(d),
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
        x += bc.STEP * math.cos(heading(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(heading(d + 0.5 * bc.STEP))
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


# Gallery stations share their seven-metre column pitch with the strip of light on the pavement.
SHEDS = ((64, 253), (904, 1072), (5848, 5960))
# Centre, half-length, maximum span, side, still water elevation.
TOULES = (207, 182, 146, -1, 1598.6)
LAKE = (12778, 107, 116, -1, height(12720) - 1.35)
FRONTIER = (17056, 85, 93, 1, height(17002) - 2.7)
WATER = (TOULES, LAKE, FRONTIER)
CUTS = ((7260, 8690, 1), (8080, 8330, -1), (10970, 11510, 1), (14020, 14580, -1))
INK, SLATE, GRANITE, CREAM, CHALK, RED, IRON, BRONZE = map(
    lin, (0x202834, 0x475260, 0x898981, 0xECE0C6, 0xF3F5F0, 0xB33226, 0x748390, 0x383C38)
)


def shade(c, f):
    return tuple(min(1, channel * f) for channel in c[:3]) + (1.0,)


def road(r, st, length, col, bc):
    path = bc.Builder("HospiceRoad", "terrain")
    path.colours = []
    path.uvs = []
    stripes = bc.Builder("PassMarkings", "terrain")
    stripes.colours = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        start = next((a for a, b in SHEDS if a <= d + 2 < b), None)
        uv0, uv1 = (0.0, 0.0) if start is None else (1 + (d - start) / 7, 1 + (d + 4 - start) / 7)
        picture(
            path,
            [r.at(i, -3.45), r.at(i + 1, -3.45), r.at(i + 1, 3.45), r.at(i, 3.45)],
            ((0, uv0), (0, uv1), (1, uv1), (1, uv0)),
        )
        paint = lin(0x989FA1 if start is not None else 0xE1E2D8)
        for a, b in ((-3.22, -3.10), (3.10, 3.22), (-0.057, 0.057)):
            if abs(a) < 1 and i % 4 != 0:
                continue
            stripes.quad(r.at(i, a, 0.029), r.at(i + 1, a, 0.029), r.at(i + 1, b, 0.029), r.at(i, b, 0.029))
            stripes.colours.extend((paint,) * 4)
    path.build(col)
    stripes.build(col)


def shore(basin, d):
    mid, extent, span, _, _ = basin
    t = (d - mid) / extent
    width = span * max(0.0, 1 - t * t) ** 0.53
    return width * (0.975 + 0.04 * math.cos(t * 8) + 0.025 * math.sin(t * 15))


def land(r, col, theme, bc):
    rock = bc.Builder("PassScree", "terrain")
    rock.colours = []
    rock.uvs = []
    verge = bc.Builder("AlpineVerges", "terrain")
    verge.colours = []

    def level(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        p = r.s[i]
        sn, cs = math.sin(p["h"]), math.cos(p["h"])
        dx, dy = x - p["x"], y - p["y"]
        side = cs * dy - sn * dx
        d = p["d"] + cs * dx + sn * dy
        fold = math.sin(x / 63 + y / 87) * 7.5 + math.cos(y / 38 - x / 98) * 6.7 + math.sin(x / 21) * 1.6
        # Even a diagonal of the 21 m ground grid must stay below the
        # pavement. The finer graded shoulders cover this buried strip.
        z = p["z"] - 2.95
        if dist > 31:
            # Blend both traces across a valley rather than following a sharp
            # change in the nearest hairpin at the watershed.
            gradient = 0.2 * dy
            total = 1.0
            for _, j, delta in r.tree.find_range((x, y, 0), dist + 83):
                if j % 6:
                    continue
                q = r.s[j]
                weight = (1 - (delta - dist) / 83) ** 2
                gradient += weight * (q["z"] - p["z"] + 0.2 * (y - q["y"]))
                total += weight
            z += smooth(31, 92, dist) * (gradient / total + fold)
        for basin in WATER:
            mid, extent, _span, direction, bed = basin
            if abs(d - mid) > extent + 46 or direction * side < -29:
                continue
            delta = max(abs(d - mid) - extent, direction * side - shore(basin, d) - 5)
            z += (min(z, bed - 4) - z) * (1 - smooth(15, 46, delta))
        return z

    rows = r.s
    last = None
    cell = 21
    xs = range(int(min(p["x"] for p in rows)) - 350, int(max(p["x"] for p in rows)) + 351, cell)
    for y in range(int(min(p["y"] for p in rows)) - 395, int(max(p["y"] for p in rows)) + 420, cell):
        row = [(x, y, level(x, y)) for x in xs]
        if last:
            for j in range(len(row) - 1):
                pts = (last[j], last[j + 1], row[j + 1], row[j])
                picture(rock, pts, [(x / 19, y / 19) for x, y, z in pts])
        last = row
    for sign in (-1, 1):
        last = None
        for i, p in enumerate(rows):
            line = []
            d = p["d"]
            basin = next((b for b in WATER if b[3] == sign and abs(d - b[0]) < b[1] + 9), None)
            wall = sign == 1 and any(a < d < b for a, b in SHEDS)
            for n, v in enumerate((3.437, 3.78, 4.53, 8.65, 16.7, 29.8)):
                x, y, z = r.at(i, sign * v)
                if n == 0:
                    z -= 0.009
                elif n < 3:
                    z -= 0.045
                elif basin:
                    z = min(z - 0.35, basin[4] - 1.35)
                else:
                    ledge = (0.31 if wall else 0.12 * sign * math.cos(p["h"])) * (v - 4.5)
                    rise = (math.sin(d / 48) + math.sin(d / 19) * 0.35) * v * 0.093 + ledge
                    z = level(x, y) if n == 5 else z + rise - 0.4 * (n - 2)
                line.append((x, y, z))
            if last:
                # A narrow drainage strip gives way to broken turf along the outside.
                g = 0.86 + 0.11 * math.sin(d / 7) + 0.08 * math.cos(d / 19)
                for j, c in enumerate((0x5E6363, 0xB1AA93, 0x918D68, 0x80884D, 0x697645)):
                    if d > 7450 and j >= 2:
                        c = (0x878371, 0x989378, 0x778057)[j - 2]
                    if basin and j >= 2:
                        c = 0x514F4C
                    points = (last[j], line[j], line[j + 1], last[j + 1])
                    if sign < 0:
                        points = points[::-1]
                    verge.quad(*points)
                    tint = shade(lin(c), g)
                    verge.colours.extend((tint, tint, shade(tint, 0.81), shade(tint, 0.83)))
            last = line
    rock.build(col)
    verge.build(col)
    return None, level


class AlpineArt(Painted):
    """Use the second UV tile of the stone material for exposed rock strata."""

    def __init__(self, k):
        super().__init__(k)
        self.masonry = pictured(k, "HospiceStone")

    def rock(self, points, coords):
        mesh = self.masonry
        mesh.faces.append(tuple(mesh.v(p) for p in points))
        mesh.colours.extend((CHALK,) * 3)
        a, b, c = points
        ux, uy, uz = (p - q for p, q in zip(b, a))
        vx, vy, vz = (p - q for p, q in zip(c, a))
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        facing = (0.45 * nx - 0.52 * ny + 0.73 * nz) / max(1e-7, math.hypot(nx, ny, nz))
        mesh.uvs.extend((1.52 + 0.32 * facing + 0.08 * u, v) for u, v in coords)


def crag(art, at, x, y, z, w, depth, rise, seed, snow=False):
    # Vary each ridge's tilt and encode a little warm light on the crest.
    rng = Random(seed)
    pitch = rng.uniform(-0.39, 0.45)
    centre = rng.uniform(0.12, 0.67)
    if rise > 8 and w > 8:
        rise *= rng.uniform(0.6, 0.93)
    steps = 9 if w >= 3 else 5
    rings = []
    angles = [math.tau * (j + rng.uniform(-0.27, 0.27)) / steps for j in range(steps)]
    spine = [rng.uniform(0.58, 1.12) for _ in range(steps)]
    for h, radius in ((-0.39, 1), (0.29, 0.77), (0.83, 0.49)):
        points = []
        for j, a in enumerate(angles):
            r = radius * rng.uniform(0.66, 1.19)
            points.append(
                at(
                    x + w * (math.cos(a) * r + pitch * h),
                    y + depth * math.sin(a) * r,
                    z + rise * (h * spine[j] + rng.uniform(-0.19, 0.13)),
                )
            )
        rings.append(points)

    def uv(j, i):
        # Coordinate along the strata and elevation from the foot.
        return (
            1 + centre + 0.117 * math.cos(angles[j]) + 0.01 * math.sin(j),
            (0.015, 0.18, 0.363)[i] * spine[j],
        )

    for j in range(steps):
        n = (j + 1) % steps
        for i in range(2):
            a, b = rings[i], rings[i + 1]
            art.rock((a[j], a[n], b[n]), (uv(j, i), uv(n, i), uv(n, i + 1)))
            art.rock((a[j], b[n], b[j]), (uv(j, i), uv(n, i + 1), uv(j, i + 1)))
        tip = at(x + pitch * w, y, z + rise * 0.93)
        if snow and spine[j] > 0.8:
            art.face((rings[-1][j], rings[-1][n], tip), (lin(0x97ACC3), lin(0xD5E3EF), CHALK))
        else:
            art.rock((rings[-1][j], rings[-1][n], tip), (uv(j, 2), uv(n, 2), (1 + centre, 0.39)))


def ridges(k, art):
    # Turn the mountain photograph around the pass without reversing the
    # image at each join. The bottom sinks below the valley at each end.
    peaks = pictured(k, "PassPeaks")
    cx = sum(p["x"] for p in k.s) / len(k.s)
    cy = sum(p["y"] for p in k.s) / len(k.s)

    def point(angle, z):
        return cx + 6800 * math.cos(angle), cy + 6800 * math.sin(angle), z

    arcs = (-0.77, 1.44, 3.61, math.tau - 0.77)
    for start, end in itertools.pairwise(arcs):
        last = None
        for j in range(35):
            t = j / 34
            angle = start + (end - start) * t
            # Match two low saddles at the join and vary the snow line.
            u = 0.184 + 0.59 * t
            top = 4380 + 420 * math.sin(angle * 5 + 1.17) + 265 * math.sin(angle * 3)
            z = top + (top - 1170) * 0.32 * t**5
            a, b = point(angle, 800), point(angle, z)
            if last:
                p, q, v = last
                picture(peaks, (p, a, b, q), ((v, 0), (u, 0), (u, 1), (v, 1)))
            last = a, b, u
    for j, d in enumerate(range(135, 17400, 74)):
        # Layers at different depths cross the distant image as the road turns.
        sign = 1 if math.cos(heading(d)) > 0 else -1
        offset = sign * (85 + 42 * math.sin(d / 240))
        at, _h = site(k, d, offset)
        x, y, z = at(0, 0)
        _, _, dist = k.road.tree.find((x, y, 0))
        if dist < 44:
            continue
        if any(abs(d - mid) < extent + 65 and sign == side for mid, extent, _, side, _ in WATER):
            continue
        base = min(-1, k.height_at(x, y) - z)
        for n in range(3):
            u, v = at(27 * (n - 1), sign * n * 6)[:2]
            if k.road.tree.find((u, v, 0))[2] < 43:
                continue
            height = (26 + 12 * math.sin(d / 160) + n * 9) * (1 if d > 1250 else 0.65)
            crag(
                art,
                at,
                27 * (n - 1),
                sign * n * 6,
                base - 6,
                24,
                21,
                height,
                j * 3 + n,
                d > 7500 and n > 0 and j % 3 != 0,
            )


def railing(k, art, start, end, s, stone=False):
    # The uprights are plumb, the rails follow the tangent and the grade.
    for d in range(start, end, 4):
        at, h = site(k, d, 4.0 * s)
        if stone:
            art.box(at(0, 0, -0.45), (0.79, 0.48, 1.18), h, lin(0xA8A698))
            art.box(at(0, 0, 0.72), (0.82, 0.51, 0.09), h, lin(0xCEC8B4))
            continue
        art.box(at(0, 0, -0.52), (0.095, 0.12, 1.33), h, SLATE)
        for z, w, c in ((0.41, 0.087, SLATE), (0.74, 0.143, lin(0x939A97))):
            beam(art, k.road.pos(d, s * 3.91, z), k.road.pos(d + 4, s * 3.91, z), w, c)
        if d % 12 < 4:
            art.box(at(0, -s * 0.143, 0.68), (0.096, 0.098, 0.15), h, RED)


def traverses(k, art):
    rng = Random(2216)
    for d in range(23, 17413, 31):
        if any(a - 5 < d < b + 5 for a, b in SHEDS) or 15473 < d < 15630 or 17062 < d < 17180:
            continue
        for s in (-1, 1):
            if any(a < d < b and s == side for a, b, side in CUTS):
                continue
            at, h = site(k, d, s * 4.28)
            art.box(at(0, 0, -0.22), (0.12, 0.135, 1.19), h, CHALK)
            art.box(at(0, 0, 0.62), (0.134, 0.148, 0.278), h, INK)
            art.box(at(-0.072, 0, 0.684), (0.021, 0.056, 0.16), h, RED if s < 0 else CHALK)
            if any(abs(d - mid) < extent + 30 and side == s for mid, extent, _, side, _ in WATER):
                continue
            count = 3 if (d // 31 + s) % 4 == 1 else 1
            for j in range(count):
                # A few clusters on crumbling shoulders, no even line of stones.
                width = rng.uniform(0.32, 2.06)
                crag(
                    art,
                    at,
                    rng.uniform(-11, 11),
                    s * (width + 1.2 + j * 1.6),
                    -0.51,
                    width,
                    width * 0.84,
                    width * rng.uniform(0.57, 1.38),
                    d + j,
                )
    for turn, s in (
        (1850, 1),
        (3810, -1),
        (4153, 1),
        (5670, -1),
        (7330, 1),
        (9100, -1),
        (10960, 1),
        (12200, -1),
        (14100, 1),
        (14840, -1),
    ):
        railing(k, art, turn - 136, turn + 112, -s, turn in (3810, 10960, 14840))
        if turn in (7330, 10960, 14100):
            continue
        # Dressed coping, an irregular apron of masonry and a steep inner bank.
        for d in range(turn - 90, turn + 83, 3):
            at, h = site(k, d, s * 4.99)
            elev = 1.78 + 0.39 * math.sin(d / 21)
            art.box(at(0, 0, -0.9), (3.14, 1.12, elev + 0.9), h, SLATE)
            art.box(at(0, 0, elev), (3.14, 1.34, 0.17), h, lin(0xB9B5A4))
            for j in range(5):
                w = 1.46 + (0.4 if j % 2 else -0.4)
                for x, w0 in ((-1.5 + w / 2, w), (w / 2, 3 - w)):
                    art.box(
                        at(x, -s * 0.591, j * elev / 5),
                        (w0 - 0.04, 0.17, elev / 5 - 0.027),
                        h,
                        lin(rng.choice((0x989183, 0x818077, 0xADA99A, 0x767471, 0x999489))),
                    )
            if d % 9 < 3:
                crag(art, at, 0, s * 6.6, -1, 7.3, 4.92, 4.85 + 2.35 * math.cos(d / 18), d)
    for d in (344, 1112, 2470, 6560, 9900, 12450, 13720, 15120, 16800):
        railing(k, art, d, d + 168, -1 if math.cos(heading(d)) > 0 else 1, d in (2470, 12450, 15120))


def galleries(k, art):
    concrete = lin(0xB6B8B4)
    face = lin(0x777B7C)
    for start, end in SHEDS:
        for n, d in enumerate(range(start, end, 7)):
            at, h = site(k, d, 0)

            # Build between road samples so there are no slivers of sky on the grade.
            def segment(v, y, d=d):
                return k.road.pos(d + 7, v, y)

            def ends(v, y, d=d):
                return k.road.pos(d, v, y)

            def strip(a, b, c, e, tint):
                art.face((ends(a, b), segment(a, b), segment(c, e), ends(c, e)), (tint,) * 4)

            strip(-4.97, 5.58, 5.84, 5.58, lin(0x444A51))
            strip(-4.97, 6.3, 6.78, 6.3, face)
            strip(-4.97, 5.58, -4.97, 6.3, concrete)
            strip(5.84, 5.58, 6.78, 6.3, SLATE)
            if not n or d + 7 >= end:
                tip = ends if not n else segment
                art.face((tip(-4.97, 5.58), tip(5.84, 5.58), tip(6.78, 6.3), tip(-4.97, 6.3)), (concrete,) * 4)
            for s in (-1, 1):
                art.box(at(0, s * 4.42, -0.8), (0.79, 0.88, 6.46), h, concrete if s < 0 else face)
                art.box(at(0, s * 4.42, 4.89), (1.04, 0.99, 0.7), h, face)
                strip(s * 3.46, 0.17, s * 4.85, 0.17, concrete)
                strip(s * 3.46, -0.26, s * 3.46, 0.17, face)
                strip(s * 4.85, -1, s * 4.85, 0.17, SLATE)
                strip(s * 4.04, 5.1, s * 4.04, 5.57, face)
                strip(s * 4.04, 5.1, s * 4.9, 5.1, SLATE)
            for i in range(4):
                u = i * 1.75
                # Closed underside, lighter web and conduit along the uphill edge.
                beam(art, k.road.pos(d + u, -4.84, 5.39), k.road.pos(d + u, 4.74, 5.39), 0.4, lin(0x878C8D))
            for y in (0.52, 0.978):
                beam(art, ends(-3.84, y), segment(-3.84, y), 0.146, IRON)
            beam(art, ends(3.72, 4.92), segment(3.72, 4.92), 0.089, INK)
            strip(4.13, 0.17, 4.13, 1.08, face)
            strip(4.13, 1.08, 5.52, 1.08, concrete)
            strip(4.13, 4.38, 4.13, 5.23, SLATE)
            if n % 5 == 3:
                strip(4.13, 1.08, 4.13, 4.38, face)
            else:
                crag(art, at, 3.4, 8.87, -1, 5.9, 4.04, 8.01, d)
                crag(art, at, 4, 7, 0, 4.17, 2.93, 4.36, d * 3)
            if n % 4 == 0:
                art.box(at(-0.51, 3.82, 0.52), (0.24, 0.31, 1.01), h, RED)
                art.box(at(-0.52, 3.64, 1.18), (0.24, 0.03, 0.17), h, CHALK)
            if n % 3 == 1:
                art.box(at(0, -2.3, 5.12), (1.3, 0.34, 0.11), h, lin(0xFAEACC))
                art.face(
                    [
                        at(x, y, 5.115)
                        for x, y in ((-0.64, -2.45), (0.64, -2.45), (0.64, -2.16), (-0.64, -2.16))
                    ],
                    (CHALK,) * 4,
                )
        for d in range(start - 3, end + 9, 16):
            at, h = site(k, d, 19)
            crag(art, at, 0, 0, -1, 11, 10.1, 18.2 + 5 * math.sin(d / 42), d)
    at, h = site(k, 155.04, 4.14)
    art.box(at(0, 0, 2.11), (0.095, 2.52, 2.64), h + 0.18, SLATE)
    art.box(at(0, 0, 4.7), (0.14, 0.15, 0.6), h, IRON)
    at, h = site(k, 133.38, 3.74)
    art.box(at(0, 0, 0.07), (0.068, 0.12, 1.94), h, SLATE)


def snow_cuttings(k, art):
    snow = pictured(k, "SnowCut")
    for start, end, sign in CUTS:
        last = None
        for d in range(start, end + 1, 3):
            t = smooth(0, 29, min(d - start, end - d))
            v = sign * (4.17 + 0.23 * math.sin(d / 29) + 0.11 * math.cos(d / 3.7))
            at, _ = site(k, d, v)
            high = sign > 0
            relief = math.sin(d / 49) * 0.78 + math.sin(d / 11) * 0.39 + math.cos(d / 3.89) * 0.22
            height = max(0.31, (4.62 if high else 1.86) + relief) * t + 0.07
            line = [
                at(0, sign * x, height * y - 0.1)
                for x, y in (
                    (0, 0),
                    (0.06, 0.48),
                    (0.21, 0.54),
                    (0.25, 0.82),
                    (0.48, 1),
                    (2.26, 1.04),
                    (6.72, 0.83),
                    (10.23, -0.43),
                )
            ]
            line.extend([k.road.pos(d, sign * r, 0.002) for r in (3.31 + 0.06 * math.sin(d / 7), 3.56)])
            if last:
                u = ((d - start - 3) % 18) / 18
                for j, ys in enumerate(((0.001, 0.463), (0.463, 0.507), (0.507, 0.829), (0.829, 0.998))):
                    picture(
                        snow,
                        (last[j], line[j], line[j + 1], last[j + 1]),
                        ((u, ys[0]), (u + 1 / 6, ys[0]), (u + 1 / 6, ys[1]), (u, ys[1])),
                    )
                for j, c in enumerate((0xF8FCFE, 0xE7F0FA, 0xC8D7E1), 4):
                    tint = lin(c)
                    art.face(
                        (last[j], line[j], line[j + 1], last[j + 1]),
                        (tint, tint, shade(tint, 0.86), shade(tint, 0.87)),
                    )
                # Each strip spans the shoulder, never the middle of the lane.
                art.face(
                    (last[8], line[8], line[9], last[9]),
                    (lin(0x41556A), lin(0x405065), lin(0x7190A7), lin(0x586E84)),
                )
            last = line
        for d in range(start + 7, end, 38):
            at, _h = site(k, d, sign * 3.745)
            art.tube(at(0, 0, -0.23), 0.043, 0.035, 2.79, SLATE, IRON, 6)
            for z in (1.28, 1.9, 2.44):
                art.tube(at(0, 0, z), 0.045, 0.047, 0.27, RED, lin(0xEA4932), 6, cap=CHALK)


def window(art, at, h, x, y, z, width, height, trim):
    # A recessed timber frame with a light sill and two cross mullions.
    art.box(at(x, y, z), (width + 0.22, 0.14, height + 0.19), h, trim)
    art.box(at(x, y, z + 0.1), (width, 0.18, height), h, lin(0x29343E))
    art.box(at(x, y, z + 0.12), (0.046, 0.202, height - 0.03), h, lin(0xAE9278))
    art.box(at(x, y, z + height * 0.67), (width, 0.21, 0.058), h, lin(0x987C62))
    art.box(at(x, y, z - 0.058), (width + 0.34, 0.33, 0.118), h, lin(0xD0C9B5))


def lodge(k, art, facade, at, h, length, depth, z, eave, rise, style="cream", hip=0):
    # Work in the building's frame. The foundation extends down the slope,
    # while the sills and ridge remain level across the entire structure.
    x = length / 2
    y = depth / 2
    crest = eave + rise
    chalk = lin(0xE5D7C0)
    wall = {
        "cream": chalk,
        "hotel": lin(0x7E796F),
        "hut": GRANITE,
        "white": lin(0xF6F1E2),
        "stall": lin(0xC4D4D4),
    }[style]
    trim = lin(0x897261 if style == "cream" else 0xC7C1AD)
    small = style in ("hut", "stall")
    art.box(at(0, 0, z - 5), (length + 0.16, depth + 0.16, 5.32), h, SLATE)
    art.box(at(0, 0, z + 0.31), (length, depth, eave - z - 0.31), h, wall, 0.87)
    for s in (-1, 1):
        # The gable is a solid wall. Roof planes extend just past it at the verge.
        art.face(
            (at(s * x, -y, eave), at(s * (x - hip), 0, crest), at(s * x, y, eave))[::-s],
            (shade(wall, 0.95), wall, wall),
        )
        art.box(at(0, s * y, eave - 0.24), (length + 0.28, 0.22, 0.21), h, lin(0x786B5E))
        art.box(at(0, s * y, z + 0.31), (length + 0.13, 0.18, 0.21), h, GRANITE)
        art.face(
            (
                at(-x - 0.29, s * (y + 0.38), eave - 0.15),
                at(x + 0.29, s * (y + 0.38), eave - 0.15),
                at(x + 0.28 - hip, 0, crest + 0.12),
                at(-x - 0.28 + hip, 0, crest + 0.12),
            )[::-s],
            (lin(0x313D49), SLATE, IRON, SLATE),
        )
        art.box(at(0, s * (y + 0.355), eave - 0.31), (length + 0.63, 0.141, 0.21), h, INK)
        if hip:
            art.face(
                (
                    at(s * (x + 0.31), -y - 0.38, eave - 0.15),
                    at(s * (x + 0.28 - hip), 0, crest + 0.12),
                    at(s * (x + 0.31), y + 0.38, eave - 0.15),
                )[::-s],
                (SLATE, IRON, SLATE),
            )
        else:
            for v in (-1, 1):
                beam(
                    art,
                    at(s * (x + 0.28), 0, crest + 0.08),
                    at(s * (x + 0.28), v * (y + 0.37), eave - 0.16),
                    0.18,
                    INK,
                )
        ribs = math.ceil(length / 1.19)
        for j in range(ribs + 1):
            u = 2 * j / ribs - 1
            beam(
                art,
                at(u * (x + 0.14), s * (y + 0.33), eave - 0.06),
                at(u * (x + 0.14 - hip), 0, crest + 0.16),
                0.045,
                lin(0x808A93),
            )
        if style == "stall":
            art.box(at(0, s * y, z + 0.46), (length * 0.78, 0.09, 1.54), h, lin(0x4C707C))
            for k0 in range(7):
                art.box(at(0, s * y, z + 0.5 + k0 * 0.206), (length * 0.79, 0.115, 0.033), h, lin(0xA5C3CB))
            continue
        # Reuse the local wall atlas, cropping out its painted roofs and sky.
        if style in ("hut", "cream"):
            tiles = max(1, round(length / (11 if small else 16)))
            u, v, a, b = (0.674, 0.004, 0.995, 0.574) if small else (0.004, 0.003, 0.332, 0.756)
            for col in range(tiles):
                start = col * length / tiles - x
                end = start + length / tiles
                picture(
                    facade,
                    [
                        at(t, s * (y + 0.039), e)
                        for t, e in (
                            (start, z + 0.23),
                            (end, z + 0.23),
                            (end, eave - 0.21),
                            (start, eave - 0.21),
                        )
                    ],
                    ((u, v), (a, v), (a, b), (u, b)),
                )
        else:
            cols = 5 if style == "hotel" else 4
            for j in range(cols):
                for n in range(3):
                    window(
                        art,
                        at,
                        h,
                        ((j + 0.5) / cols - 0.5) * length,
                        s * y,
                        z + 0.78 + n * 2.79,
                        1.05,
                        1.53,
                        trim,
                    )

        # The elevation that faces the arriving rider.
        def endwall(u, v, w, s=s):
            return at(x * s - v, u, w)

        cols = 3 if small or hip else 5
        floors = max(1, round((eave - z) / 3.2))
        for n in range(floors):
            for j in range(cols):
                u = depth * ((j + 0.5) / cols - 0.5)
                if not n and j == cols // 2:
                    art.box(endwall(u, 0, z + 0.27), (1.57, 0.22, 2.53), h + math.pi / 2, trim)
                    art.box(endwall(u, 0, z + 0.28), (1.29, 0.26, 2.33), h + math.pi / 2, lin(0x4B372A))
                else:
                    window(
                        art,
                        endwall,
                        h + math.pi / 2,
                        u,
                        0,
                        z + (0.27 + n) * (eave - z) / floors,
                        0.73 if small else 1.0,
                        1.1 if small else 1.49,
                        trim,
                    )
                if n and style in ("hut", "cream"):
                    for direction in (-1, 1):
                        x0 = u + direction * (0.691 if small else 0.836)
                        low = z + (0.27 + n) * (eave - z) / floors
                        art.box(
                            endwall(x0, 0, low),
                            (0.421, 0.125, 1.29 if small else 1.6),
                            h + math.pi / 2,
                            lin(0x646459 if small else 0x8F7059),
                        )
        if not hip and rise > 2.1:
            for u in (-depth * 0.18, 0, depth * 0.18):
                window(art, endwall, h + math.pi / 2, u, 0, eave + 0.26, 0.65, 0.82, trim)
            if rise >= 4.6:
                window(art, endwall, h + math.pi / 2, 0, 0, eave + 2.41, 0.59, 0.75, trim)
    beam(art, at(-x - 0.29 + hip, 0, crest + 0.16), at(x + 0.29 - hip, 0, crest + 0.16), 0.19, SLATE)
    if style == "stall":
        return
    for u in (-0.29, 0.19) if not small else (0.2,):
        art.box(at(u * length, 0.13 * depth, crest - rise * 0.42), (0.87, 0.82, rise * 0.42 + 1.01), h, GRANITE)
        art.box(at(u * length, 0.13 * depth, crest + 1.01), (1.1, 1.08, 0.19), h, INK)
    if style == "cream":
        # Small dormers break the uninterrupted roof edge of the two wings.
        for n in range(5):
            for s in (-1, 1):
                u = (n - 2) * length * 0.149
                v = s * y * 0.77
                art.box(at(u, v, eave + 0.68), (1.67, 1.72, 1.77), h, wall)
                art.box(at(u, v, eave + 2.45), (1.87, 1.94, 0.17), h, SLATE)
                window(art, at, h, u, v + s * 0.89, eave + 1.0, 0.86, 1.08, INK)


def waters(k, art, facade):
    lake = pictured(k, "ColLake")
    rng = Random(2117)

    def at_water(basin, d, lateral, up=0):
        x, y, _ = k.road.pos(d, lateral * basin[3])
        return (x, y, basin[4] + up)

    for basin in WATER:
        mid, extent, _span, side, bed = basin
        last = None
        for j in range(73):
            d = mid + extent * (j / 36 - 1)
            width = shore(basin, d)
            a = at_water(basin, d, 5)
            b = at_water(basin, d, 5 + width)
            near = k.road.pos(d, 4.54 * side, -0.036)
            c = at_water(basin, d, 9 + width, 0.7 + 1.13 * math.sin(j / 2) ** 2)
            e = at_water(basin, d, 29 + width, 2.5 + 5.6 * math.sin(j / 8) ** 2)
            if last:
                p, q, r, s, t = last
                picture(lake, (p, a, b, q), (((j - 1) / 72, 0), (j / 72, 0), (j / 72, 1), ((j - 1) / 72, 1)))
                art.face((p, a, near, r), (INK, SLATE, GRANITE, GRANITE))
                art.face((q, b, c, s), (SLATE, SLATE, GRANITE, GRANITE))
                art.face((s, c, e, t), (GRANITE, GRANITE, lin(0x7E854F), lin(0x918D66)))
                art.face((t, e, (e[0], e[1], bed - 9), (t[0], t[1], bed - 9)), (GRANITE, GRANITE, SLATE, SLATE))
            last = a, b, near, c, e
            if j % 2 == 0:
                at, h = site(k, d, (16 + width) * side)
                crag(
                    art,
                    at,
                    0,
                    0,
                    bed - at(0, 0)[2],
                    rng.uniform(7, 13),
                    9,
                    rng.uniform(2.42, 9.1),
                    j + 181,
                    basin != TOULES and j % 6 == 0,
                )
        if basin != TOULES:
            for j in range(44 if basin == LAKE else 18):
                d = mid + rng.uniform(-0.79, 0.79) * extent
                width = shore(basin, d)
                v = rng.uniform(0.23, 0.83) * width
                if basin == LAKE and abs(d - 12771) < 12 and v < 53:
                    continue
                # Float each shelf a little above the last and give the
                # fractured edge a darker blue return below the white top.
                z = 0.11 + j * 0.005
                top = []
                w, l = rng.uniform(3, 12), rng.uniform(1.7, 8)
                for i in range(9):
                    a = math.tau * i / 9
                    top.append(
                        at_water(
                            basin,
                            d + w * math.cos(a) * rng.uniform(0.71, 1.17),
                            v + l * math.sin(a) * rng.uniform(0.65, 1.13),
                            z,
                        )
                    )
                art.face(
                    top if side > 0 else top[::-1],
                    (lin(rng.choice((0xD9EDF1, 0xC9E1EC, 0xE4EEEF, 0xC3D9DF))),) * len(top),
                )
                for p, q in zip(top, top[1:] + top[:1]):
                    art.face(
                        (p, q, (q[0], q[1], bed), (p[0], p[1], bed)), (lin(0x7CADBA), lin(0x729FAF), INK, INK)
                    )
            railing(k, art, mid - extent + 1, mid + extent - 1, side, True)
    # Pilot array at Lac des Toules. Seven rows separated by aluminium service walks.
    for i in range(7):
        for j in range(5):
            d = 193 + i * 8.6
            at, h = site(k, d, -31 - j * 8.5)
            z = TOULES[4] - at(0, 0)[2]
            art.box(at(0, 0, z - 0.2), (8.27, 8.18, 0.51), h, INK)
            art.box(at(0, 0, z + 0.31), (8.3, 8.3, 0.18), h, CHALK)
            for n in range(4):
                u = n * 2.02 - 3.97
                art.face(
                    (
                        at(u, -4, z + 0.56),
                        at(u, 4, z + 0.56),
                        at(u + 1.92, 4, z + 1.53),
                        at(u + 1.92, -4, z + 1.53),
                    ),
                    (lin(0x18345D), lin(0x102942), lin(0x376194), lin(0x376194)),
                )
                beam(art, at(u + 1.92, 4, z + 1.54), at(u + 1.92, -4, z + 1.54), 0.098, IRON)
                for t in (-3.83, 0, 3.83):
                    beam(art, at(u, t, z + 0.58), at(u + 1.92, t, z + 1.56), 0.094, CHALK)
                    beam(art, at(u + 1.92, t, z + 0.39), at(u + 1.92, t, z + 1.56), 0.12, IRON)
    # Irregular stockpiles of snow at the far side of the alpine lake.
    for i in range(12):
        d = 12709 + i * 12
        v = shore(LAKE, d)
        at, _ = site(k, d, -v - 18)
        crag(art, at, 0, 0, LAKE[4] - at(0, 0)[2] - 2, 13, 9, 10 + 9 * math.sin(i / 4), i + 85, True)
    for i in range(16):
        d = 12710 + i * 6
        at, h = site(k, d, 11.65 + 3.11 * math.sin(i / 2))
        crag(art, at, 0, 0, -1, 5.87, 3.2, 4.71 + 2.3 * math.sin(i / 4), i + 91, i % 3 == 0)
    # Island cross, Hotel Italia and the row of closed lakeside stalls.
    at, h = site(k, 12771, -29)
    offset = LAKE[4] - at(0, 0)[2]
    for i in range(9):
        crag(
            art,
            at,
            rng.uniform(-2.6, 2.6),
            rng.uniform(-1.95, 1.95),
            offset - 0.14,
            1.94,
            1.31,
            rng.uniform(0.55, 1.26),
            i,
        )
    art.box(at(0, 0, offset), (1.1, 1.19, 1.39), h, GRANITE)
    art.box(at(0, 0, offset + 1.39), (0.135, 0.135, 3.07), h, INK)
    art.box(at(0, 0, offset + 3.66), (1.58, 0.158, 0.152), h - 0.49, INK)
    at, h = site(k, 12805, -126)
    bed = LAKE[4] - at(0, 0)[2]
    art.box(at(-8, 5, bed - 4), (77, 29, 7.26), h, SLATE)
    art.box(at(-8, 5, bed + 3.26), (77.15, 29.15, 0.24), h, GRANITE)
    lodge(k, art, facade, at, h, 24, 13, bed + 3.5, bed + 13, 5.3, "hotel")

    def white(u, v, w):
        return at(-33 + u, 1 + v, w)

    lodge(k, art, facade, white, h, 18, 12, bed + 3.5, bed + 12.85, 5.1, "white")
    for i in range(4):

        def kiosk(u, v, w, i=i):
            return at(-17 + i * 5.9 - v, 15 + u, w)

        lodge(k, art, facade, kiosk, h + math.pi / 2, 5.83, 5.26, bed + 3.5, bed + 6.26, 1.36, "stall")
        art.box(kiosk(2.94, 0, bed + 3.72), (4.7, 0.09, 2.02), h, lin(0x688394))
        for v in range(-2, 3):
            art.box(kiosk(3.02, v, bed + 3.72), (0.078, 0.081, 2.04), h, CHALK)


def granite_walk(k, art, start, end, width):
    # Continuous sidewalks. Only steps leading into the portico are level.
    for s in (-1, 1):
        for d in (start, end):
            at, h = site(k, d, s * (width + 3.45) / 2)
            art.box(at(0, 0, -6), (0.19, width - 3.45, 6.09), h, GRANITE)
        for d in range(start, end, 4):
            for a, az, b, bz, c in (
                (3.45, -0.31, 3.45, 0.144, 0x747778),
                (3.45, 0.144, 3.69, 0.144, 0xDBD1BC),
                (3.69, 0.144, 3.69, 0.096, 0x7A756D),
                (3.69, 0.096, width, 0.096, 0xBBB4A6),
                (width, 0.096, width, -6, 0x6A6B69),
            ):
                pts = (
                    k.road.pos(d, s * a, az),
                    k.road.pos(d + 4, s * a, az),
                    k.road.pos(d + 4, s * b, bz),
                    k.road.pos(d, s * b, bz),
                )
                tint = lin(c)
                art.face(pts if s > 0 else pts[::-1], (shade(tint, 0.82), tint, tint, shade(tint, 0.82)))
            if d % 8 == 0 and d < 15529:
                at, h = site(k, d, s * 3.82)
                art.box(at(0, 0, 0.09), (0.17, 0.17, 0.79), h, SLATE)
                art.box(at(0, 0, 0.64), (0.187, 0.187, 0.079), h, CHALK)


def pilgrims(k, art):
    # Use the inlet at the court and the stone apron beside the old post,
    # leaving the entire riding corridor free, including at the crossing.
    for i, (d, v, scale, jacket) in enumerate(
        (
            (15518.6, -6.47, 1.03, 0xB84A2B),
            (15519.32, -6.2, 0.74, 0x136184),
            (15529.45, 4.31, 0.93, 0x457488),
            (15531.6, -5.35, 1.01, 0xE79C27),
            (15566, 6.11, 0.98, 0x8C4A34),
            (17098.4, 6.12, 1.04, 0x205781),
            (17112.3, -6.37, 0.89, 0xA6312D),
        )
    ):
        at, h = site(k, d, v)
        facing = 1 if v < 0 else -1

        def person(x, y, z, at=at, scale=scale, facing=facing):
            return at(x * scale, y * scale * facing, z * scale + 0.105)

        tint = lin(jacket)
        skin = lin((0xCC9570, 0xBE8E72, 0x8E614D, 0xE0AC84)[i % 4])
        for s in (-1, 1):
            foot = person(s * 0.112, s * 0.089, 0.061)
            knee = person(s * 0.107, s * 0.043 + 0.031, 0.48)
            art.box(foot, (0.121, 0.288, 0.097), h, INK)
            beam(art, foot, knee, 0.112, SLATE)
            beam(art, knee, person(s * 0.087, 0, 0.9), 0.149, INK)
            elbow = person(s * 0.239, 0.038, 1.047)
            hand = person(s * 0.213, 0.33, 0.973 + (i % 2) * 0.19)
            beam(art, person(s * 0.162, 0, 1.348), elbow, 0.13, tint)
            beam(art, elbow, hand, 0.105, tint)
            art.tube(hand, 0.05, 0.051, 0.089, skin, skin, 6, cap=skin)
        art.tube(
            person(0, 0, 0.81), 0.168 * scale, 0.23 * scale, 0.598 * scale, shade(tint, 0.58), tint, 9, cap=tint
        )
        art.tube(person(0, 0.026, 1.4), 0.101 * scale, 0.134 * scale, 0.23 * scale, skin, skin, 9, cap=skin)
        art.tube(person(0, 0.025, 1.613), 0.151 * scale, 0.097 * scale, 0.12 * scale, INK, SLATE, 9, cap=INK)
        art.box(person(0, 0.14, 1.609), (0.217 * scale, 0.179 * scale, 0.017), h, INK)
        if i % 2 == 0:
            art.box(person(0, -0.23, 0.957), (0.339 * scale, 0.225 * scale, 0.5 * scale), h, lin(0x28404D))
            art.box(person(0, -0.36, 1.08), (0.29 * scale, 0.07 * scale, 0.198 * scale), h, RED)
            beam(art, person(0.224, 0.37, 1.07), person(0.28, 0.34, 0.01), 0.022, SLATE)


def court(k, art, facade):
    # A pair of large parallel wings, running along the road. The left
    # wing comes into view first when riding up from Switzerland.
    for d, v, w, b, z, roof, hip in (
        (15546, 14.85, 47, 15.3, 15.25, 5.67, 0),
        (15553, -14.73, 36, 15.13, 13.2, 5.1, 4.5),
    ):
        at, h = site(k, d, v)
        lodge(k, art, facade, at, h, w, b, -0.85, z, roof, "cream", hip)
    at, h = site(k, 15578, 19.3)
    lodge(k, art, facade, at, h, 16, 17, -0.8, 13.3, 6.15, "cream")
    granite_walk(k, art, 15496, 15604, 11.3)
    # Covered link. Its raised underframe leaves the rider and camera clear.
    at, h = site(k, 15546)
    art.box(at(0, 0, 7.32), (3.28, 16.0, 3.42), h, CREAM)
    art.box(at(0, 0, 10.74), (3.71, 16.29, 0.27), h, SLATE)
    art.box(at(0, 0, 7.18), (3.58, 16, 0.17), h, IRON)
    art.face((at(-1.81, -8, 7.16), at(-1.81, 8, 7.16), at(1.81, 8, 7.16), at(1.81, -8, 7.16)), (INK,) * 4)
    for s in (-1, 1):
        x = s * 1.64
        for z in (6.24, 7.07):
            art.box(at(x, 0, z), (0.196, 15.44, 0.162), h, INK)
        for i in range(12):
            v = 1.25 * i - 7.5
            beam(art, at(x, v, 6.35), at(x, v + 1.25, 7.16), 0.071, SLATE)
            beam(art, at(x, v, 7.16), at(x, v + 1.25, 6.35), 0.071, INK)

        def side(u, v, w, x=x):
            return at(x - v, u, w)

        for v in (-2.8, 2.8):
            window(art, side, h + math.pi / 2, v, 0, 8.06, 1.27, 1.98, lin(0x85553C))
    art.box(at(-1.73, 0, 5.15), (0.124, 7.61, 1.23), h, lin(0x4E2B26))
    # Granite steps and railings lead up to the porch on the hospice side.
    at, h = site(k, 15529, 5.72)
    for i in range(10):
        art.box(at(i * 0.39, 0, -0.65), (0.44, 2.47, 0.605 + 0.19 * i), h, GRANITE)
        for s in (-1, 1):
            art.box(at(i * 0.39, 1.16 * s, 0.19 * i), (0.054, 0.054, 1), h, INK)
    for s in (-1, 1):
        beam(art, at(0, 1.16 * s, 1), at(3.6, 1.16 * s, 2.77), 0.085, SLATE)
    art.box(at(5.07, 0.42, -0.5), (2.85, 3.35, 2.25), h, GRANITE)
    art.box(at(5.07, 0.3, 4.95), (3.51, 3.5, 0.31), h, SLATE)
    for u in (3.64, 6.45):
        art.box(at(u, -1.17, 1.76), (0.22, 0.22, 3.24), h, INK)
    # Three adjacent runs. The front gates lean back from the gravel apron.
    copper = lin(0x93482E)
    for i, d in enumerate((15522.1, 15525.5, 15528.9)):
        at, h = site(k, d, -8)
        art.box(at(0, 0, -1.37), (3.48, 4.97, 1.408), h, lin(0xB8A58C))
        art.box(at(0, -2.17, 0.033), (3.39, 0.21, 2.25), h, lin(0x553528))
        art.box(at(0, -1.99, 0.072), (1.41, 0.19, 1.38), h, INK)
        for s in (-1, 1):
            u = s * 1.69
            for y in (-2.31, 0.26, 2.41):
                art.box(at(u, y, 0), (0.109, 0.108, 2.42), h, IRON)
            for z in (0.19, 1.1, 2.18):
                art.box(at(u, 0, z), (0.059, 4.9, 0.058), h, IRON)
            art.face((at(u, -2.38, 2.23), at(u, 0.91, 2.25), at(u, -0.33, 2.99)), (copper,) * 3)
        for v, z in ((-2.48, 2.18), (1.14, 2.17)):
            art.face(
                (at(-1.7, v, z), at(1.7, v, z), at(1.7, -0.36, 3.02), at(-1.7, -0.36, 3.02)),
                (copper, copper, lin(0xD18457), lin(0xB87044)),
            )
            beam(art, at(-1.72, v, z), at(1.72, v, z), 0.145, copper)
        for z in (0.16, 2.12):
            art.box(at(0, 2.42, z), (3.4, 0.068, 0.092), h, IRON)
        for j in range(19):
            u = j * 0.182 - 1.638
            for s in (-1, 1):
                du = s * min(1.2, 1.66 - s * u)
                beam(art, at(u, 2.42, 0.18), at(u + du, 2.42, 0.18 + abs(du) * 1.6), 0.016, IRON)
                beam(art, at(u, 2.42, 2.1), at(u + du, 2.42, 2.1 - abs(du) * 1.6), 0.016, IRON)
        if i != 1:
            art.tube(at(-1, 1.1, 0.043), 0.27, 0.22, 0.18, IRON, SLATE, 10, cap=lin(0x86C2D6))
            art.tube(at(0.79, 1, 0.04), 0.13, 0.146, 0.18, RED, RED, 8, cap=RED)
    # The visitor sign stands just outside the gate, clear of its steel mesh.
    for d, v in ((15526.6, -5.26), (17099.8, 4.95), (17106, -4.68)):
        at, h = site(k, d, v)
        art.tube(at(0, 0, -0.56), 0.063, 0.063, 2.31, SLATE, IRON, 8)
    # Twin lanterns with dark brackets at the approach to the bridge.
    for d, s in ((15518, 1), (15536, -1), (15559, 1)):
        at, h = site(k, d, s * 4.43)
        art.tube(at(0, 0, -0.45), 0.087, 0.053, 4.75, INK, SLATE, 8)
        for u in (-0.58, 0.58):
            beam(art, at(0, 0, 3.45), at(u, 0, 4.33), 0.062, INK)
            art.tube(at(u, 0, 4.23), 0.133, 0.243, 0.47, lin(0xCDAA65), lin(0xFFF9BF), 6)
            art.tube(at(u, 0, 4.7), 0.301, 0.035, 0.27, INK, SLATE, 6)


def frontier(k, art, facade):
    # The customs building stands on the same side as the last view of the lake.
    at, h = site(k, 17107, 9.82)
    lodge(k, art, facade, at, h, 14.5, 8.4, -0.42, 5.98, 3.3, "hut")
    at, h = site(k, 17116, 8.87)
    lodge(k, art, facade, at, h, 5.7, 6.6, -0.31, 3.21, 1.96, "hut")
    granite_walk(k, art, 17068, 17156, 9.8)
    at, h = site(k, 17102.65, -4.07)
    art.box(at(0, 0, -0.17), (0.83, 0.83, 1.56), h, lin(0xC5BEB1))
    art.box(at(0, 0, 1.39), (0.87, 0.87, 0.13), h, lin(0xD3CEC2))
    art.box(at(0, 0, 0.58), (0.856, 0.853, 0.082), h, SLATE)
    # The stone drum has a flared foot, staggered joints, a dark plaque and projecting cornice.
    at, h = site(k, 17120, -12.68)
    for i in range(12):
        a = i * math.tau / 12
        crag(art, at, 3.52 * math.cos(a), 3.45 * math.sin(a), -0.93, 3.53, 3.01, 4.21 + math.sin(a), i + 13)
    art.tube(at(0, 0, -3), 4.28, 2.37, 6.82, SLATE, GRANITE, 13, cap=GRANITE)
    for z, r1, r2, height in (
        (3.68, 2.13, 2.13, 0.44),
        (4.12, 1.95, 1.69, 0.57),
        (4.69, 1.67, 1.67, 0.24),
        (9.55, 1.16, 1.48, 0.45),
        (10.0, 1.54, 1.54, 0.28),
        (10.28, 1.39, 1.19, 0.29),
    ):
        art.tube(at(0, 0, z), r1, r2, height, SLATE, GRANITE, 24, cap=GRANITE)
    art.tube(at(0, 0, 4.9), 1.46, 1.108, 4.8, INK, INK, 24)
    for i in range(15):
        r = 1.517 - 0.0235 * i
        z = 4.91 + 0.311 * i
        for j in range(12):
            a = (j + 0.5 * (i % 2)) * math.pi / 6

            def point(a, r, z):
                return at(r * math.cos(a), r * math.sin(a), z)

            tint = lin((0x8C887F, 0xACA898, 0x94928F, 0xBBBAAD)[(i * 7 + j * 11) % 4])
            art.face(
                (
                    point(a, r, z),
                    point(a + 0.512, r, z),
                    point(a + 0.512, r - 0.023, z + 0.295),
                    point(a, r - 0.023, z + 0.295),
                ),
                (shade(tint, 0.71), shade(tint, 0.74), tint, tint),
            )
    art.box(at(-1.31, 0.48, 6.88), (0.14, 0.9, 1.68), h - 0.36, INK)
    # A fluted cloak, forward hand and staff on the opposite side.
    foot = 10.57
    art.tube(at(0, 0, foot), 0.92, 0.78, 0.27, INK, BRONZE, 13, cap=BRONZE)
    art.tube(at(0, 0, foot + 0.27), 0.76, 0.45, 1.92, BRONZE, lin(0x5F6652), 13)
    art.tube(at(0, 0, foot + 2.19), 0.45, 0.61, 0.94, BRONZE, BRONZE, 13, cap=BRONZE)
    for i in range(13):
        a = i * math.tau / 13
        beam(
            art,
            at(0.76 * math.cos(a), 0.76 * math.sin(a), foot + 0.28),
            at(0.47 * math.cos(a), 0.47 * math.sin(a), foot + 2.33),
            0.096,
            lin(0x4D5344),
        )
    art.tube(at(0, 0, foot + 3.08), 0.5, 0.31, 0.23, SLATE, BRONZE, 11, cap=BRONZE)
    art.tube(at(-0.08, 0, foot + 3.27), 0.275, 0.328, 0.51, BRONZE, BRONZE, 11, cap=BRONZE)
    art.tube(at(-0.035, 0, foot + 3.77), 0.338, 0.165, 0.157, BRONZE, INK, 11, cap=INK)
    art.box(at(-0.399, 0, foot + 3.43), (0.138, 0.123, 0.142), h, BRONZE)
    for a, b, width in (
        ((0, 0.49, 3.01), (-0.4, 0.97, 2.81), 0.437),
        ((-0.4, 0.97, 2.81), (-1.18, 1.43, 3.28), 0.259),
        ((0, -0.48, 3), (-0.34, -0.88, 2.51), 0.43),
        ((-0.34, -0.88, 2.51), (-0.75, -1.07, 2.88), 0.29),
        ((-0.7, -1.07, 0.2), (-0.77, -1.07, 4.67), 0.102),
    ):
        beam(art, at(a[0], a[1], foot + a[2]), at(b[0], b[1], foot + b[2]), width, BRONZE)
    art.tube(at(-0.77, -1.07, foot + 4.58), 0.161, 0.062, 0.26, BRONZE, INK, 8, cap=BRONZE)
    at, h = site(k, 17161, -23.11)
    lodge(k, art, facade, at, h, 20.74, 14.11, -1.6, 8.5, 6.81, "white")
    for s in (-1, 1):
        for i in range(5):
            at, h = site(k, 17192 + i * 13, s * (17 + 5 * i))
            crag(art, at, 0, 0, -5, 9, 9, 14 + 6 * i, 331 + i, s == 1 and i > 2)


def scenery(k):
    art = AlpineArt(k)
    facade = art.masonry
    ridges(k, art)
    traverses(k, art)
    galleries(k, art)
    snow_cuttings(k, art)
    waters(k, art, facade)
    court(k, art, facade)
    frontier(k, art, facade)
    pilgrims(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 3.45,
    "terrain": {"sea": False},
    "land": {"mid": 0x8F9479},
    "sky": [0xEDF6F4, 0xB4D7EF, 0x81B8DA, 0x5794C7, 0x3275B4],
    "haze": 0xB7D0DD,
    "light": [0xFFEAC8, 1.34],
    "fill": [0xCDDEE9, 0xB0AB98],
    "sun_altitude": 0.56,
    "sun_azimuth": -0.78,
}
