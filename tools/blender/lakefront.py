"""Chicago's Lakefront Trail from the park and harbours to North Avenue and Oak Street."""

import bisect
import math
import sys
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, pictured
from lakefront_shore import trail_marks, waterfront
from worldkit import Painted, lin, smooth


def heading(d):
    return (
        0.14 * math.sin(d / 405)
        + 0.12 * math.cos(d / 181)
        + 0.42 * (smooth(1360, 1690, d) - smooth(1870, 2230, d))
        + 0.58 * (smooth(7530, 7840, d) - smooth(8140, 8450, d))
        - 0.40 * (smooth(9230, 9550, d) - smooth(10030, 10340, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 185
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (stage["level"] - mean) * 0.00048 if 0 <= d < length else 0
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
        z += grade * bc.STEP
        x += math.cos(heading(d + bc.STEP / 2)) * bc.STEP
        y += math.sin(heading(d + bc.STEP / 2)) * bc.STEP
    return rows, stages, length, mean, 0.048


def quad(mesh, a, b, c, d, tone):
    mesh.quad(a, b, c, d)
    mesh.colours.extend([lin(tone)] * 4)


def surface(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    path = bc.Builder("LakefrontTrail", "terrain")
    paint = bc.Builder("TrailPaint", "paint")
    path.colours, paint.colours = [], []
    for i, p in enumerate(r.s[:-1]):
        for a, b, h, tone, out in (
            (-3.25, 3.65, 0, 0x474E52, path),
            (3.65, 6.65, 0, 0xA99F8F, path),
            (-0.062, 0.062, 0.023, 0xFFB223, paint),
            (-3.07, -2.95, 0.022, 0xFAF8E8, paint),
            (2.82, 2.94, 0.022, 0xFAF8E8, paint),
            (3.52, 3.64, 0.021, 0xFAF8E8, paint),
        ):
            if a == -0.062 and i % 3 == 1 and abs(p["k"]) < 0.0018:
                continue
            quad(out, r.at(i, a, h), r.at(i + 1, a, h), r.at(i + 1, b, h), r.at(i, b, h), tone)
        for d in (p["d"], p["d"] + 2):
            quad(
                paint,
                r.pos(d, 2.93, 0.023),
                r.pos(d + 0.15, 2.93, 0.023),
                r.pos(d + 0.73, 3.53, 0.023),
                r.pos(d + 0.58, 3.53, 0.023),
                0xFAF8E8,
            )
    path.build(col)
    paint.build(col)


def beach(d):
    return max(
        smooth(2800, 3290, d) * (1 - smooth(3910, 4460, d)), smooth(7130, 7470, d) * (1 - smooth(8100, 8650, d))
    )


def shore(d):
    return 13.6 + beach(d) * (46 + 7 * math.cos(d / 142))


def terrain(r, col, theme, bc):
    field = bc.Builder("LincolnPark", "terrain")
    sand = bc.Builder("LakeSand", "terrain")
    ledge = bc.Builder("LakeWall", "terrain")
    field.colours, sand.colours, ledge.colours = [], [], []
    centres = [p["x"] for p in r.s]
    water = min(p["z"] for p in r.s) - 0.8

    def height(p, off):
        d = p["d"]
        if off > 6.65:
            return (
                p["z"] - 0.055 + (water - 0.25 - p["z"] + 0.055) * smooth(min(26, shore(d) - 4), shore(d) + 2, off)
            )
        return p["z"] - 0.055 + smooth(6, 66, -off) * (1.4 * math.cos(d / 81 + off / 29) + 0.85 * math.sin(d / 44))

    def height_at(x, y):
        i = min(len(centres) - 1, bisect.bisect_left(centres, x))
        for _ in range(3):
            p = r.s[i]
            delta = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
            i = r.index(p["d"] + delta)
        p = r.s[i]
        return height(p, -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"]))

    # The apron stays at the same lake datum even as the cycle path climbs.
    # At beach entrances ease the risers into ramps and widen the treads into sand.
    def section(i):
        p = r.s[i]
        d = p["d"]
        t = beach(d)

        def at(off, z):
            return (*r.at(i, off)[:2], z)

        turf = [at(a, height(p, a)) for a in (-600, -140, -65, -21, -8, -3.2, 0, 6.63)]
        bank = [r.at(i, 6.64, -0.01)]
        drop = (p["z"] - water - 0.18) / 5
        for j, a in enumerate([7.9, 9.15, 10.4, 11.65, shore(d)]):
            left = 6.65 + j * 1.25
            start = p["z"] - (j + 1) * drop
            bank.append(at(left, start * (1 - t) + height(p, left) * t))
            if j == 4:
                for t1 in (0.17, 0.3, 0.5, 0.7, 0.88):
                    off = left + (a - left) * t1
                    bank.append(at(off, start * (1 - t) + height(p, off) * t))
            bank.append(at(a, start * (1 - t) + height(p, a) * t))
        bank.append(at(shore(d), water - 0.55))
        return turf, bank

    last = section(0)
    colours = [
        0x818481,
        0xD3CBB8,
        0x818283,
        0xCDC5B4,
        0x737675,
        0xC6C0B1,
        0x737674,
        0xBEB8A8,
        0x665F52,
        *([0x93846E] * 6),
        0x6C4A34,
    ]
    for i, p in enumerate(r.s[1:], 1):
        row = section(i)
        for j, (before, after) in enumerate(zip(last, row)):
            for n, (a, b, c, e) in enumerate(zip(before, after, after[1:], before[1:])):
                if j == 0:
                    target, tone = field, 0x83A056
                elif beach(p["d"]) > 0.35:
                    target, tone = sand, 0xF1D694 if n < 9 else 0xEDD19A
                else:
                    target, tone = ledge, colours[n]
                    if n in (1, 3, 5, 7) and (i // 4 + n) % 5 == 0:
                        tone -= 0x090806
                quad(target, a, b, c, e, tone)
        last = row
    for m in (field, sand, ledge):
        m.build(col)
    return None, height_at


def michigan(k, level):
    lake = Painted(k, "sea")
    last = None
    for i in range(0, len(k.road.s), 2):
        p = k.road.s[i]
        edge = shore(p["d"])
        row = []
        for off, tone in (
            (edge - 4, 0x6BBEAA),
            (edge + 4, 0x62CCBC),
            (edge + 24, 0x299FAC),
            (edge + 90, 0x1B7F9C),
            (180, 0x226E99),
        ):
            x, y, _ = k.road.at(i, off)
            row.append(((x, y, level), lin(tone)))
        # Run the far edge parallel to the course axis so it cannot fold on the turns.
        row.append(((p["x"], 6700, level), lin(0x497FA4)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                lake.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        last = row
    lake.face(
        ((10485, 155, level), (16900, 155, level), (16900, 6700, level), (10485, 6700, level)),
        (lin(0x236F99),) * 4,
    )


def skyline(k):
    facades = pictured(k, "MichiganTowers")
    paint = Painted(k, "peaks")
    level = min(p["z"] for p in k.road.s) - 0.8

    def tower(x, y, w, deep, height, width_top, variant):
        bottom = (
            (x - w / 2, y - deep / 2),
            (x + w / 2, y - deep / 2),
            (x + w / 2, y + deep / 2),
            (x - w / 2, y + deep / 2),
        )
        top = [(x + (a - x) * width_top, y + (b - y) * width_top) for a, b in bottom]
        u = (variant % 2) * 0.5
        v = (variant // 2) * 0.5
        for j in range(4):
            a = bottom[j]
            b = bottom[(j + 1) % 4]
            c = top[(j + 1) % 4]
            e = top[j]
            # Map floors at a constant scale so the tall towers retain readable storeys.
            sections = max(1, round(height / 58))

            def point(lo, hi, t):
                return (lo[0] + (hi[0] - lo[0]) * t, lo[1] + (hi[1] - lo[1]) * t, level + height * t)

            for f in range(sections):
                t = f / sections
                t1 = (f + 1) / sections
                picture(
                    facades,
                    (point(a, e, t), point(b, c, t), point(b, c, t1), point(a, e, t1)),
                    ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
                )
        paint.face(tuple((a, b, level + height) for a, b in top), (lin(0x61717B),) * 4)
        return bottom, top

    # Lift the low historical frontage around Michigan Avenue in front of the high rises.
    steel = lin(0x1F303A)
    ivory = lin(0xDABF95)
    for j in range(112):
        x = k.rng.uniform(10780, 13400)
        y = k.rng.uniform(-1300, 186)
        if abs(x - 11080) < 165 and abs(y + 102) < 175:
            continue
        if abs(x - 11550) < 130 and abs(y + 749) < 120:
            continue
        height = k.rng.uniform(44, 145 if x < 11400 else 222)
        w = k.rng.uniform(31, 58)
        tower(x, y, w, 46, height, 1, (j * 3 + j // 5) % 4)
        if j % 4 == 1:
            paint.box((x, y, level + height), (w * 0.72, 34, 9), 0, lin(0x9C9C93))
        if j % 9 == 3:
            paint.roof((x, y, level + height), w, 45, 31, 0, lin(0x795946))
    for j in range(23):
        x = 10464 + k.rng.uniform(-100, 240)
        y = 146 - j * 51
        height = k.rng.uniform(34, 80)
        tower(x, y, 48, 46, height, 1, 0)
        for h in (height * 0.72, height):
            paint.box((x, y, level + h), (51, 48, 3), 0, ivory)
        for dy in (-22, 0, 22):
            paint.box((x - 24, y + dy, level), (2, 2, height), 0, ivory)
        if j % 3 == 1:
            paint.roof((x, y, level + height + 2), 50, 46, 22, 0, lin(0x665D4C))

    # Gold Coast frontage. These older buildings sit on the inland side
    # before the piers, leaving gaps for the views across the lake.
    for j in range(34):
        x = 8068 + 57 * j
        y = -292 - 53 * math.sin(j)
        h = 64 + 54 * (0.5 + 0.5 * math.sin(j * 4.2))
        tower(x, y, 42, 43, h, 1, j % 3)
        paint.box((x, y, level + h), (43, 44, 2), 0, ivory)
        if j % 3 == 0:
            paint.box((x, y, level + h + 2), (26, 34, 9), 0, ivory)
            paint.roof((x, y, level + h + 11), 27, 35, 8, 0, steel)
    # Willis, successive setbacks at floors 50, 66, 90 and 110.
    # Looking south, north is -X, east is +Y.
    for i, h in enumerate((202, 442, 267, 364, 442, 364, 267, 364, 202)):
        x = 11550 + (i % 3 - 1) * 22.86
        y = -749 + (i // 3 - 1) * 22.86
        tower(x, y, 22.86, 22.86, h, 1, 3)
        for belt in (123, 251, 359, 436):
            if belt < h:
                paint.box((x, y, level + belt), (23.45, 23.45, 6), 0, steel)
        for dy in (-11.4, 11.4):
            paint.box((x - 11.4, y + dy, level), (0.9, 0.9, h), 0, steel)
    for y in (-749, -771.86):
        paint.tube((11550, y, level + 442), 3.4, 1.5, 56, steel, lin(0xD6D5C7), 8)
        paint.tube((11550, y, level + 498), 1.4, 0.55, 29, ivory, lin(0xFFFAED), 7)

    x, y = 11080, -102
    ring, top = tower(x, y, 52, 80, 344, 0.59, 2)
    for j in range(4):
        a, b = ring[j], ring[(j + 1) % 4]
        e, c = top[j], top[(j + 1) % 4]

        def corner(base, tip, t):
            return (base[0] + (tip[0] - base[0]) * t, base[1] + (tip[1] - base[1]) * t, level + 344 * t)

        beam(paint, corner(a, e, 0), corner(a, e, 1), 2.4, 2.4, steel)
        heights = [0.02, 0.20, 0.37, 0.55, 0.74, 0.91, 0.97]
        for low, hi in pairwise(heights):
            left, right = corner(a, e, hi), corner(b, c, hi)
            beam(paint, left, right, 1.8, 2.0, steel)
            if hi == 0.97:
                left = right = tuple((l + r) * 0.5 for l, r in zip(left, right))
            beam(paint, corner(a, e, low), right, 2.8, 2.8, steel)
            beam(paint, corner(b, c, low), left, 2.8, 2.8, steel)
    paint.box((x, y, level + 344), (30, 47, 5), 0, steel)
    for dy in (-14, 14):
        paint.tube((x, y + dy, level + 349), 2.4, 0.7, 106 if dy > 0 else 96, lin(0x86939A), lin(0xEDF1ED), 8)
    # The pier extends east into the lake. Keep the static pins at the wheel hub height.
    x, y = 10436, 461
    paint.box((x, y - 11, level - 1), (88, 254, 4), 0, lin(0x775C46))
    for dy in (-48, 48):
        for dx in (-26, 26):
            beam(
                paint, (x + dx, y + dy * 0.55, level + 3), (x + dx * 0.16, y, level + 34), 1.3, 1.5, lin(0xFCF9EC)
            )
        paint.box((x, y + dy * 1.47, level + 3), (48, 70, 13), 0, lin(0x994F34))
        paint.roof((x, y + dy * 1.47, level + 16), 48, 70, 4, 0, lin(0x558886))
        for a in range(-30, 35, 6):
            paint.box((x - 24, y + dy * 1.47 + a, level + 4), (0.75, 4, 8), 0, lin(0x254659))
        paint.box((x, y + dy * 1.47, level + 14), (49, 71, 1), 0, ivory)
    # Flagpoles and the covered promenade connect the two red brick halls.
    for dy in range(-116, 121, 15):
        paint.tube((x - 34, y + dy, level + 3), 0.31, 0.21, 11, steel, ivory, 6)
        beam(
            paint,
            (x - 34, y + dy, level + 13),
            (x - 34, y + dy + 4, level + 13.4),
            0.26,
            2.2,
            lin(0xCC4835 if dy % 2 else 0x61ACD0),
        )
    paint.box((x - 28, y, level + 3), (5, 232, 4), 0, ivory)
    for i in range(2):
        paint.tube(
            (x, y + 88, level + 17 + 10 * i),
            16,
            16 - 14 * i,
            10,
            lin(0x8C533E if not i else 0x235A64),
            ivory if not i else lin(0x599293),
            16,
        )


def scenery(k):
    art = Painted(k)
    trees = pictured(k, "LakefrontTrees")
    level = min(p["z"] for p in k.road.s) - 0.8
    michigan(k, level)
    skyline(k)
    trail_marks(k, Painted(k, "paint"), heading)
    waterfront(k, art, heading, level)
    for d in range(0, 10600, 13):
        off = k.rng.uniform(14, 39)
        x, y, _ = k.road.pos(d, -off)
        z = k.height_at(x, y) - 0.19
        variant = k.rng.randrange(4)
        u = variant % 2 * 0.5
        v = variant // 2 * 0.5
        h = k.rng.uniform(10, 20)
        yaw = heading(d) + k.rng.uniform(-0.59, 0.59)
        dx, dy = h * 0.56 * math.sin(yaw), h * 0.56 * math.cos(yaw)
        picture(
            trees,
            ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)),
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": terrain,
    "terrain": {"sea": False},
    "land": {"mid": 0x7E9760},
    "road_half_width": 3.25,
    "sky": [0xE2ECE6, 0xCCE5E7, 0x97CEE2, 0x679FCE, 0x3F80B9],
    "haze": 0xC3D7DC,
    "light": [0xFFF2D9, 1.63],
    "fill": [0xCADDE5, 0xAD967D],
    "sun_altitude": 0.74,
    "sun_azimuth": 0.87,
    "sun_radius": 48,
}
