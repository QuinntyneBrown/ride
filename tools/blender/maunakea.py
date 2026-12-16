"""The summit access road above Hawaiʻi's Saddle Road, in metres above sea level."""

import math
from itertools import pairwise

from maunakea_ridge import summit
from maunakea_saddle import saddle
from maunakea_visitor import visitor
from worldkit import Painted, lin, smooth

VISITOR = 8980


def heading(d):
    switch = smooth(6200, 10500, d)
    return math.sin(d / 430) * (0.22 + switch * 0.47) + switch * math.sin(d / 172) * 0.65


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def integrated(a, b):
        return sum(max(0, min(b, s["to"]) - max(a, s["from"])) * s["level"] for s in stages)

    lowmean = integrated(0, VISITOR) / VISITOR
    highmean = integrated(VISITOR, length) / (length - VISITOR)

    def altitude(d):
        t = max(0, min(d, length))
        if t <= VISITOR:
            return 2170 + (2800 - 2170) * t / VISITOR + 0.0065 * (integrated(0, t) - lowmean * t)
        span = t - VISITOR
        return (
            2800 + (4207 - 2800) * span / (length - VISITOR) + 0.0065 * (integrated(VISITOR, t) - highmean * span)
        )

    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = altitude(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": (altitude(d + bc.STEP) - z) * 100 / bc.STEP,
            }
        )
        mid = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(mid)
        y += bc.STEP * math.sin(mid)
    return rows, stages, length, mean, 0.65


def surface(r, st, length, col, bc):
    b = bc.Builder("SummitRoad", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        if VISITOR + 64 < d < 21800:
            # Pairs of compacted tyre paths. The dark spine wanders a little on each bend.
            q = 0.106 * math.sin(d * 0.035)
            edges = (
                -4.25,
                -3.65,
                -2.96 + q,
                -2.24 + q,
                -1.31 + q,
                -0.61 + q,
                0.59 + q,
                1.27 + q,
                2.23 + q,
                2.94 + q,
                3.65,
                4.25,
            )
            tones = (
                0x816456,
                0xA0836C,
                0xD2B7A1,
                0xB79C85,
                0xCFB097,
                0xAC8D76,
                0xD1AF95,
                0xB7977B,
                0xD6B99F,
                0xA18269,
                0x855F51,
            )
        else:
            # Keep road paint flush with both lanes, including the crossing.
            asphalt = 0x49494B if d < 22000 else 0x464443
            edges = (-4.25, -3.65, -3.48, -3.38, -0.158, -0.041, 0.041, 0.158, 3.38, 3.48, 3.65, 4.25)
            tones = (
                0x866E5A,
                asphalt,
                0xF2EEE0,
                asphalt,
                0xFFB829,
                asphalt,
                0xFFB829,
                asphalt,
                0xF3EFDD,
                asphalt,
                0x866E5A,
            )
        if d == 92:
            # White bars across the approach at the access crossing.
            edges = (-4.25, -3.65) + tuple(-3.4 + j * 0.4 for j in range(18)) + (3.65, 4.25)
            tones = (
                (0x866E5A, asphalt)
                + tuple(0xF6F4E6 if j % 2 == 0 else asphalt for j in range(17))
                + (asphalt, 0x866E5A)
            )
        # Reuse the next row's lateral offsets, so no cracks open on gravel.
        for a, c, tone in zip(edges, edges[1:], tones):
            v = 0.106 * (math.sin((d + bc.STEP) * 0.035) - math.sin(d * 0.035)) if VISITOR + 64 < d < 21800 else 0
            end_a = a + v if abs(a) < 3.65 else a
            end_c = c + v if abs(c) < 3.65 else c
            b.quad(r.at(i, a), r.at(i + 1, end_a), r.at(i + 1, end_c), r.at(i, c))
            b.colours.extend([lin(tone)] * 4)
    b.build(col)


def height(p, off):
    """Local road section in the normal plane. Ease the bank out under the buildings."""
    d = p["d"]
    v = abs(off)
    pad = 1 - max(1 - smooth(64, 169, abs(d - u)) for u in (9002, 14754, 22036, 25300))
    relief = smooth(5.8, 37, v) * pad
    mount = smooth(5700, 10200, d)
    rough = math.sin(d / 76 + off / 21) + 0.44 * math.cos(off / 8 - d / 32)
    grade = -off * (0.061 + mount * 0.173) + min(8, v * 0.101) * rough
    return p["z"] - 0.18 + relief * grade - smooth(54, 142, v) * (7 + mount * 27)


def land(r, col, theme, bc):
    b = bc.Builder("CinderSlope", "terrain")
    b.colours = []
    last = None
    for i in range(0, len(r.s), 2):
        p = r.s[i]
        d = p["d"]
        row = []
        # Tighter than the smallest bend radius. Never shear into a world-axis
        # strip. On the steep switchbacks that folds the road through itself.
        for off in (-140, -96, -54, -35, -19, -11, -6, -4, 4, 6, 11, 19, 35, 54, 96, 140):
            x, y, _ = r.at(i, off)
            palette = (0x302F36, 0x535449, 0x9F8337, 0xB0A252, 0x675C43)
            if 2120 < d < 8900:
                palette = (0x4B4D31, 0x676637, 0x9A8D3C, 0x808342, 0x686242)
            if d > 9472:
                palette = (0x703C33, 0x874D39, 0xB36742, 0xC18555, 0x7E4B3D)
            if d > 21100:
                palette = (0x663B3C, 0x815341, 0x944738, 0xB56742, 0x875642)
            tone = palette[
                int((math.sin(d / 67 + off * 0.17) + 0.41 * math.cos(d / 16 - off * 0.13) + 1.41) * 1.72)
            ]
            row.append(((x, y, height(p, off)), lin(tone)))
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
        along = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
        return height(p, off) + along * p["g"] * 0.01

    return None, sample


def cone(art, x, y, z, width, height, phase, shield=False):
    """Broken scoria ridges around an open crater. Erode more on the leeward side."""
    layers = []
    sectors = 24
    aspect = 0.79 + 0.08 * math.sin(phase)
    for up, radius in (
        (-0.72, 1.32),
        (0.16, 0.93),
        (0.52, 0.67),
        (0.86, 0.45),
        (1, 0.34),
        (0.89, 0.28),
        (0.59, 0.01),
    ):
        ring = []
        for n in range(sectors):
            a = n * math.tau / sectors
            r = width * radius * (1 + 0.095 * math.sin(3 * a + phase) + 0.065 * math.cos(7 * a + phase))
            lip = 0.067 * math.sin(2 * a + phase) + 0.039 * math.sin(7 * a - phase) + 0.018 * math.cos(n * 6 + up)
            ring.append(
                (
                    x + r * math.cos(a) + width * 0.09 * up,
                    y + r * aspect * math.sin(a),
                    z + height * (up + lip * (0.23 if shield else 1)),
                )
            )
        layers.append(ring)
    tints = (0x513134, 0x8B4A39, 0x9C5438, 0xB26447, 0x6F3730, 0x47282B)
    if shield:
        tints = (0x5D565D, 0x6A5D61, 0x716468, 0x766970, 0x6A5D61, 0x5D565D)
    for j, (lo, hi) in enumerate(pairwise(layers)):
        for n in range(sectors):
            m = (n + 1) % sectors
            c = lin(tints[j])
            shade = 0.76 + 0.25 * math.sin(n * math.tau / sectors + phase) + 0.11 * math.cos(n * 2.5)
            c = tuple(v * shade for v in c[:3]) + (1,)
            art.face((lo[n], lo[m], hi[m], hi[n]), (c,) * 4)


def horizon(k):
    # All sectors share a second, coarse ground surface. Use a world grid and
    # the nearest station height so the far ground cannot pierce the near mesh.
    far = Painted(k, "peaks")
    previous = None
    top = k.s[-1]["x"]
    for x in range(-500, int(top) + 2900, 110):
        row = []
        for y in range(-3000, 3001, 138):
            _, i, dist = k.road.tree.find((x, y, 0))
            p = k.s[i]
            z = p["z"] - 17 - min(365, dist * 0.32)
            z += smooth(100, 600, dist) * (29 * math.sin(x / 315 + y / 235) + 14 * math.cos(x / 181 - y / 103))
            color = lin(0x625557 if p["d"] < 9700 else 0x774438)
            row.append(((x, y, z), color))
        if previous:
            for a, b, c, e in zip(previous, previous[1:], row[1:], row):
                far.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        previous = row
    for d in range(132, 26060, 690):
        for side in (-1, 1):
            x, y, z = k.road.pos(d)
            y += side * k.rng.uniform(740, 1620)
            _, _, clear = k.road.tree.find((x, y, 0))
            if clear < 367:
                continue
            r = min(clear * 0.66, k.rng.uniform(355, 613))
            if d < 9200:
                cone(far, x, y, z - 121, r, k.rng.uniform(145, 207), d * 0.013 + side, True)
            else:
                cone(far, x, y, z - 151, r, k.rng.uniform(170, 317), d * 0.013 + side)
    # Broad, blue-grey shield above the trade wind clouds and smaller cinder ridges.
    x, y, z = k.road.pos(17890)
    cone(far, x + 310, y + 4650, 2620, 3420, 1326, 4, True)
    for d, dy, rise in (
        (1210, -382, 186),
        (1840, 558, 224),
        (4840, 372, 150),
        (9060, 714, 240),
        (14840, 621, 151),
        (15250, -480, 271),
        (22180, -580, 218),
        (22500, 809, 210),
        (25430, -842, 112),
    ):
        x, y, z = k.road.pos(d)
        _, _, clear = k.road.tree.find((x, y + dy, 0))
        if clear > 199:
            cone(far, x, y + dy, z - 66, min(clear * 0.69, 358), rise, d * 0.03, d < 9270)


def scenery(k):
    horizon(k)
    art = Painted(k)
    saddle(k, art)
    visitor(k, art)
    summit(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": surface,
    "terrain": {"sea": False},
    "road_half_width": 3.65,
    "land": {"mid": 0x9F8170},
    "sky": [0xDDE1E8, 0x7EBCF3, 0x2A80D6, 0x0650AD, 0x10275E],
    "haze": 0xC3D9EC,
    "light": [0xFFEAC7, 2.16],
    "fill": [0xD4EDFF, 0xD7A076],
    "sun_radius": 12,
    "sun_altitude": 0.45,
    "sun_azimuth": 0.68,
}
