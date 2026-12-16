"""A condensed South Coast ride from the waterfall escarpment to the glacier lagoon."""

import math
from bisect import bisect_right

from worldkit import Painted, lin, smooth

LENGTH = 12000
STATIONS = []


def height(d):
    # Each stage starts at the previous stage's final height.
    for start, end, base, grade in STATIONS:
        if d <= end:
            return base + max(0, d - start) * grade
    start, end, base, grade = STATIONS[-1]
    return base + (end - start) * grade


def profile(st):
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in st) / LENGTH
    base_grade = 21 / LENGTH

    def gain(factor):
        return sum(
            (s["to"] - s["from"]) * max(0, base_grade + (s["level"] - mean) * factor)
            for s in st
        )

    lo, hi = 0, 0.1
    for _ in range(40):
        mid = (lo + hi) / 2
        if gain(mid) < 91:
            lo = mid
        else:
            hi = mid
    scale = (lo + hi) / 2
    z = 28
    STATIONS.clear()
    for stage in st:
        a, b = stage["from"], stage["to"]
        grade = base_grade + (stage["level"] - mean) * scale
        STATIONS.append((a, b, z, grade))
        z += (b - a) * grade
    return mean, 100 * scale


def bearing(d):
    return (
        0.27 * math.sin(d / 460)
        + 0.15 * math.sin(d / 190)
        + 0.32 * math.exp(-(((d - 4030) / 290) ** 2))
    )


# The strip follows a centreline sampled at one metre. Keep stage distance independent of curvature.
CENTRE = [(-150.0, 0.0)]
for metre in range(-149, LENGTH + 401):
    x, y = CENTRE[-1]
    a = bearing(metre - 0.5)
    CENTRE.append((x + math.cos(a), y + math.sin(a)))


def at(d, offset, z):
    j = max(0, min(len(CENTRE) - 2, math.floor(d) + 150))
    t = d + 150 - j
    x, y = CENTRE[j]
    u, v = CENTRE[j + 1]
    a = bearing(d)
    return (
        x + (u - x) * t - math.sin(a) * offset,
        y + (v - y) * t + math.cos(a) * offset,
        z,
    )


def lay(course, theme, bc):
    st = bc.stages(course["plan"])
    mean, per_level = profile(st)
    rows = []
    for j in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = j * bc.STEP - bc.LEAD_IN
        x, y, z = at(d, 0, height(d))
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
    return rows, st, LENGTH, mean, per_level


def width(d):
    return 3.58 - 1.42 * smooth(8430, 8480, d) * (1 - smooth(8590, 8640, d))


def road(r, st, length, col, bc):
    asphalt = bc.Builder("Road", "asphalt")
    mark = bc.Builder("WhiteLines", "paint")
    for i, p in enumerate(r.s[:-1]):
        w = width(p["d"])
        v = width(r.s[i + 1]["d"])

        def band(batch, l, rgt, ll, rr, h, i=i):
            batch.quad(
                r.at(i, l, h), r.at(i, rgt, h), r.at(i + 1, rr, h), r.at(i + 1, ll, h)
            )

        band(asphalt, w, -w, v, -v, 0.012)
        for side in (-1, 1):
            band(
                mark,
                side * (w - 0.16) + 0.05,
                side * (w - 0.16) - 0.05,
                side * (v - 0.16) + 0.05,
                side * (v - 0.16) - 0.05,
                0.032,
            )
        if i % 3 == 0 and (p["d"] < 8430 or p["d"] > 8640):
            band(mark, 0.065, -0.065, 0.065, -0.065, 0.032)
    for batch in (asphalt, mark):
        batch.build(col)


# The sea and lagoon are on opposite sides of the route. Sample the same
# cross-section for farms, feet, fence posts and the triangulated landscape.
OFFSETS = (3.55, 4.3, 5.4, 7, 10, 15, 23, 35, 54, 86, 135, 212, 335, 550, 860, 1420)
STEP = 8


def reach(d, start, end, fade):
    return smooth(start - fade, start, d) * (1 - smooth(end, end + fade, d))


def shore(d):
    return (
        20
        + 2.5 * math.cos(d / 56)
        + 1.6 * math.sin(d / 23)
        - 3.2 * reach(d, 4415, 4452, 48)
    )


def shelf(d, x):
    return 13 * reach(d, 4420, 4460, 109) * smooth(23, 38, x)


def level(d, side, x):
    base = height(d) - 0.1
    # Gravel shoulder blending to a windswept plain.
    roll = math.sin(d / 73 + x * 0.041) * 1.3 + math.sin(d / 22 - x * 0.083) * 0.32
    ground = base + roll * smooth(6, 32, x) - 3.5 * smooth(32, 95, x)
    if side > 0:
        ground += (
            reach(d, 1160, 3080, 480)
            * smooth(90, 209, x)
            * (65 + 12 * math.sin(d / 130) + 5 * math.sin(d / 24))
        )
        ground += shelf(d, x)
        if d > 9400:
            ground += (43.5 - ground) * reach(d, 9800, 11770, 380) * smooth(5.5, 13, x)
    else:
        beach = base - 4.6 * smooth(4, shore(d) + 3, x)
        ground += (beach - ground) * reach(d, 3830, 4980, 270)
        # The pool opens up under both falls.
        for fall in (1665, 2661):
            ground += (
                (base - 2.2 - ground)
                * reach(d, fall - 51, fall + 5, 55)
                * smooth(6, 38, x)
            )
    bed = height(8530) - 5.25
    valley = reach(d, 8468, 8600, 68 + min(280, x))
    ground += (bed - ground) * valley * smooth(4, 10, x)
    return ground + (bed - ground) * reach(d, 8472, 8598, 13)


def soil(d, off):
    rank = min(len(OFFSETS) - 1, max(1, bisect_right(OFFSETS, abs(off))))
    lo, hi = OFFSETS[rank - 1 : rank + 1]
    a = (abs(off) - lo) / (hi - lo)
    side = 1 if off >= 0 else -1

    def across(station):
        return (1 - a) * level(station, side, lo) + a * level(station, side, hi)

    d0 = STEP * math.floor(d / STEP)
    return across(d0) * (1 - (d - d0) / STEP) + across(d0 + STEP) * (d - d0) / STEP


def land(r, col, theme, bc):
    b = bc.Builder("IcelandLand", "terrain")
    b.colours = []
    for side in (-1, 1):
        last = None
        for d in range(-96, LENGTH + 224, STEP):
            row = []
            for x in OFFSETS:
                tone = 0x898D54 if x < 86 else 0x778257
                if 3580 < d < 5230 and side < 0:
                    tone = 0x33353B
                if 5410 < d < 7300:
                    tone = 0x464644
                if 8230 < d < 8780 or (d > 9620 and side > 0):
                    tone = 0x645E56
                if x < 5:
                    tone = 0x655F57 if 5410 < d < 7300 else 0x726B62
                shade = (
                    0.92
                    + 0.12 * math.sin(d / 29 + x * 0.43)
                    + 0.07 * math.cos(d / 10 - x * 0.23)
                )
                rgb = lin(tone)
                row.append(
                    (
                        at(d, x * side, level(d, side, x)),
                        tuple(v * shade for v in rgb[:3]) + (1,),
                    )
                )
            if last:
                for j in range(len(row) - 1):
                    points = (last[j], row[j], row[j + 1], last[j + 1])
                    b.quad(*(p for p, _ in points))
                    b.colours.extend(c for _, c in points)
            last = row
    b.build(col)
    return None, lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.15


def scenery(k):
    from iceland_landmarks import landmarks

    art = Painted(k)
    for d in range(-52, LENGTH + 90, 47):
        for side in (-1, 1):
            if 8450 < d < 8620:
                continue
            a = bearing(d)
            off = side * (width(d) + 0.99)
            z = soil(d, off) - 0.07
            art.box(at(d, off, z), (0.10, 0.165, 1.22), a, lin(0xFABA20))
            for h in (0.992,) if side < 0 else (0.87, 1.055):
                art.box(at(d, off, z + h), (0.112, 0.168, 0.09), a, lin(0xFDFAE5))
    landmarks(k, art)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road,
    "land": {"mid": 0x778358},
    "terrain": {"sea": False},
    "sky": [0xFFE6B7, 0xE9BC9F, 0xB9B2BD, 0x8FADC2, 0x7092A8],
    "haze": 0xCABDAF,
    "light": [0xFFE4AF, 1.7],
    "fill": [0xC6D3DE, 0x80796A],
    "sun_altitude": 0.072,
    "sun_azimuth": 0.40,
    "palette": {"asphalt": 0x37383D, "paint": 0xE2DFD3},
}
