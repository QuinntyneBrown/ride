"""The highland murram from the training roads of Iten to the Kerio escarpment."""

import bisect
import math
import sys

from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.14 * math.sin(d / 346)
        + 0.14 * math.sin(d / 738)
        + 0.07 * math.sin(d / 85)
        - 0.40 * (smooth(8540, 8810, d) - smooth(9080, 9430, d))
        - 0.44 * (smooth(15920, 16580, d) - smooth(17040, 17480, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    touches = []
    z = 2335
    for s in stages:
        slope = (s["level"] - mean) * 0.01
        touches.append((s["from"], s["to"], z, slope))
        z += (s["to"] - s["from"]) * slope
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, z, slope = next((r for r in touches if d < r[1]), touches[-1])
        h = bearing(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z + (min(b, max(a, d)) - a) * slope,
                "h": h,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": slope * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return rows, stages, length, mean, 1


def surface(road, st, length, col, theme):
    bc = sys.modules[type(road).__module__]
    b = bc.Builder("Murram", "terrain")
    b.colours = []
    offsets = (-3.65, -3.35, -2.06, -1.45, -0.87, -0.27, 0.246, 0.88, 1.45, 2.08, 3.32, 3.65)
    uplifts = (-0.15, -0.07, -0.01, -0.055, -0.032, 0.037, 0.037, -0.031, -0.053, -0.012, -0.06, -0.15)
    browns = (
        0x8B6030,
        0xAE5B32,
        0xB85E30,
        0xD5814B,
        0xAB4C27,
        0x8F6136,
        0xA9522A,
        0xD48349,
        0xB86132,
        0xAF5528,
        0x866033,
    )

    def edge(i, n):
        d = road.s[i]["d"]
        u = offsets[n]
        jitter = 0.121 * math.sin(d / 7.7 + n * 0.71) + 0.05 * math.cos(d / 4.3 + n * 0.88)
        return road.at(
            i,
            u + (0 if n in (0, len(offsets) - 1) else jitter),
            uplifts[n] + (0 if n in (5, 6) or abs(u) > 2 else 0.009 * math.cos(d / 2.7 + n)),
        )

    def colours(d):
        # Cross-fade the twin polished ruts into the darker shoulder and let
        # the grass disappear in the busier stretches through town.
        tones = [lin(tint) for tint in browns]
        if not 12600 < d < 13160:
            wear = 0.14 + 0.84 * smooth(-1.01, 0.52, math.sin(d / 8.1) + math.cos(d / 6.93))
            tones[5] = tuple(a * wear + c * (1 - wear) for a, c in zip(lin(0x72853C), tones[5]))
        for n, side in enumerate(offsets):
            a = tones[max(n - 1, 0)]
            c = tones[min(n, 10)]
            share = 0.942 + 0.067 * math.cos(d / 27 + n * 0.37) + 0.116 * math.sin(d * 0.812 + n * 0.94)
            # Broken shadows of the conifers and cross-arms, cast from the right.
            if 53 < d < 133 or 2780 < d < 2918 or 5580 < d < 5710:
                rays = math.sin((d - side) * 0.81) + 0.57 * math.cos((d - side) * 1.81)
                share *= 1 - 0.34 * smooth(0.24, 1.453, rays) * (1 - smooth(-2, 3.68, side))
            # Keep the high point on the centre strip free of gravel.
            if n in (5, 6):
                weight = 0.758 + 0.138 * math.cos(d * 0.921 + n * 0.31)
                share *= 1 - 0.13 * math.sin(d * 1.133 + n * 0.289)
                a = tones[5]
                c = tones[4 if n == 5 else 6]
            else:
                weight = 0.52 + 0.18 * math.cos(d * 0.453 + n * 1.15)
            yield tuple((v * weight + w * (1 - weight)) * share for v, w in zip(a[:3], c[:3])) + (1,)

    prev = list(colours(road.s[0]["d"]))
    for i in range(len(road.s) - 1):
        line = list(colours(road.s[i + 1]["d"]))
        for n in range(len(browns)):
            b.quad(edge(i, n), edge(i + 1, n), edge(i + 1, n + 1), edge(i, n + 1))
            b.colours.extend((prev[n], line[n], line[n + 1], prev[n + 1]))
        prev = line
    b.build(col)


def land(road, col, theme, bc):
    points = road.s
    xs = [p["x"] for p in points]
    stadium = road.pos(8760, 57)
    heading = road.s[road.index(8760)]["h"]
    pond = road.pos(87.4)

    def height(x, y):
        # Refine the road sample along its own tangent. A global x lookup alone
        # puts the far side of a cross-slope on a different altitude.
        index = min(len(xs) - 1, bisect.bisect_left(xs, x))
        for _ in range(3):
            p = points[index]
            dx = x - p["x"]
            dy = y - p["y"]
            sn, cs = math.sin(p["h"]), math.cos(p["h"])
            along = dx * cs + dy * sn
            side = dy * cs - dx * sn
            if abs(along) < 2.01:
                break
            index = road.index(p["d"] + along)
        d = p["d"] + along
        z = p["z"] + along * p["g"] * 0.01
        distance = abs(side)
        noise = math.sin(x / 150 + y / 118) * 14 + math.cos(y / 61 - x / 239) * 6
        # Trail edge, farmland, escarpment.
        rim = smooth(14500, 16000, d)
        drop = (
            rim
            * (0.20 * smooth(5, 73, -side) + 0.68 * smooth(25, 310, -side) + 0.12 * smooth(215, 580, -side))
            * (510 + 75 * math.cos(x / 264))
        )
        level = z - 0.31 + smooth(11, 110, distance) * noise - drop
        if 8500 < d < 9020 and side > 9:
            dx, dy = x - stadium[0], y - stadium[1]
            u = dx * math.cos(heading) + dy * math.sin(heading)
            v = -dx * math.sin(heading) + dy * math.cos(heading)
            bench = (1 - smooth(92, 132, abs(u))) * (1 - smooth(55, 92, abs(v))) * smooth(9, 14.8, side)
            level += bench * (stadium[2] - 2.28 - level)
        if 44 < d < 129 and side > 3.7:
            radius = math.hypot((d - 84) / 17, (side - 14.2) / 9.93)
            level += (1 - smooth(1.21, 1.66, radius)) * smooth(3.7, 4.6, side) * (pond[2] - 2.14 - level)
        return level

    b = bc.Builder("Keiyo highlands", "terrain")
    b.colours = []
    offsets = (
        -1650,
        -1100,
        -730,
        -455,
        -270,
        -165,
        -94,
        -53,
        -26,
        -12,
        -7,
        -3.6,
        0,
        3.6,
        4.6,
        7,
        9,
        15,
        26,
        53,
        94,
        165,
        270,
        455,
        730,
        1100,
        1650,
    )
    previous = None
    for i in range(len(points)):
        station = points[i]["d"]
        if i % 3 and not (
            42 < station < 129 or 8500 < station < 9020 or 12600 < station < 13160 or 16860 < station < 17060
        ):
            continue
        s = points[i]
        line = []
        for off in offsets:
            x, y, z = road.at(i, off)
            if abs(off) <= 3.6:
                z -= 0.24
            elif abs(off) <= 9 and (off >= 0 or s["d"] < 14500) and not (44 < station < 129 and off > 0):
                z -= 0.31
            else:
                z = height(x, y)
            if off <= -94 and station > 14500:
                # Send the outer part of the falling slope below the line of sight to the Kerio panorama.
                z = min(z, s["z"] + 0.997 * off * smooth(14500, 15750, station))
            tr = math.sin(x / 153 + y / 90) * 0.4 + math.cos(y / 46 - x / 81) * 0.3
            colr = lin(0x76864E if tr > 0.17 else 0x889153 if tr > -0.12 else 0x7A804A)
            if abs(off) < 7:
                colr = lin(0xAC733A if 12600 < station < 13180 else 0xB0854A if tr < 0 else 0x819343)
                if abs(off) <= 3.6:
                    colr = lin(0x93512C)
            if off < -165 and s["d"] > 15300:
                colr = lin(0x6D8659 if tr > 0 else 0x74856A)
            line.append(((x, y, z), colr))
        if previous:
            for a, b0, c, d in zip(previous, previous[1:], line[1:], line):
                b.quad(a[0], d[0], c[0], b0[0])
                b.colours.extend((a[1], d[1], c[1], b0[1]))
        previous = line
    return b.build(col), height


def scenery(k):
    art = Painted(k)
    # Posts are separately planted rather than extruding a wall through dips in the grade.
    for start, end, side in (
        (125, 590, 1),
        (2480, 3160, -1),
        (4600, 5580, 1),
        (5670, 6070, 1),
        (7450, 8310, -1),
        (15350, 16200, 1),
    ):
        last = None
        for d in range(start, end, 7):
            x, y, _ = k.road.pos(d, side * (5.17 + 0.14 * math.sin(d / 46)))
            z = k.height_at(x, y)
            tall = k.rng.uniform(1.2, 1.46)
            art.tube((x, y, z - 0.15), 0.063, 0.052, tall, lin(0x645341), lin(0x816D50), 6)
            if last:
                for lift in (0.55, 0.97):
                    a = (last[0], last[1], last[2] + lift)
                    b = (x, y, z + lift)
                    art.face((a, b, (x, y, z + lift + 0.018), (a[0], a[1], a[2] + 0.018)), (lin(0x656962),) * 4)
            last = (x, y, z)
    from iten_landmarks import add, vegetation
    from iten_scenery import highlands

    highlands(k, art)
    add(k)
    vegetation(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x798950},
    "road_half_width": 3.62,
    "sky": [0xF3E0BF, 0xD3DCD4, 0xA0CADC, 0x639CC0, 0x4D84B1],
    "haze": 0xC1D0C5,
    "light": [0xF9DCB5, 1.6],
    "fill": [0xC8D6DA, 0xAA8661],
    "sun_altitude": 0.41,
    "sun_azimuth": -0.8,
}
