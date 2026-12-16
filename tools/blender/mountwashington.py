"""The Mount Washington Auto Road. Leave The Climb's route and effort profile unchanged."""

import math
from itertools import pairwise
from math import cos, sin

from iten_landmarks import picture, pictured, site
from mountwashington_gulf import alpine, instruments, rack, range_view
from mountwashington_summit import summit
from mountwashington_woods import clearing, forest, radiator
from worldkit import Painted, lin, smooth


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    grades = {"work": 0.126, "recover": 0.089, "warm-up": 0.067, "cool-down": 0.080, "steady": 0.11}

    def altitude(d):
        d = max(0, min(d, length))
        total = sum(max(0, min(d, s["to"]) - s["from"]) * grades[s["kind"]] for s in stages)
        wall = max(0, min(d, 12430) - 12100) * 0.117
        return 478 + total + wall + 2.7 * math.sin(d / 193)

    def heading(d):
        return -math.radians(45) * math.sin(d / 60) * math.cos(d / 162 + 1)

    rows = []
    x = y = 0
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
                "g": 100 * (altitude(d + bc.STEP) - z) / bc.STEP,
            }
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    return rows, stages, length, mean, 0.105


def road(r, st, length, col, bc):
    """Rough shoulders outside a continuous 7.64 m strip of dark bitumen."""
    b = bc.Builder("AutoPavement", "terrain")
    b.colours = []

    for i, p in enumerate(r.s[:-1]):
        d = p["d"]

        def band(left, right, z, colour, dl=0, dr=0, i=i):
            b.quad(r.at(i, left, z), r.at(i + 1, left + dl, z), r.at(i + 1, right + dr, z), r.at(i, right, z))
            b.colours.extend([lin(colour)] * 4)

        band(-5.13, 5.13, 0.006, 0xA69880)
        band(-3.82, 3.82, 0.025, 0x45464A if d < 6600 else 0x484848)
        band(-0.074, 0.074, 0.037, 0xFFBD3D)
        for sign in (-1, 1):
            # Join the pavement skirt to the sloping talus even on tight turns.
            u = sign * 5.13
            b.quad(r.at(i, u, 0.006), r.at(i + 1, u, 0.006), r.at(i + 1, u, -0.38), r.at(i, u, -0.38))
            b.colours.extend([lin(0x8A7457)] * 4)
            edge = 3.65 * sign
            band(edge - 0.062, edge + 0.062, 0.036, 0xFAF5DE)
            gravel = 3.93 + 0.13 * cos(0.813 * i * sign)
            band(
                sign * gravel, 4.88 * sign, 0.012, 0x92816C, 0.13 * sign * (cos(0.813 * (i + 1)) - cos(0.813 * i))
            )
        if i % 13 == 2:
            band(-3.53, -1.88, 0.031, 0x555153, 0.09, -0.27)
        if i % 17 == 8:
            band(0.85, 2.9, 0.031, 0x3B3E42, 0.4, 0.32)
        if i % 3:
            x = 0.82 * sin(0.38 * i) + 2.49
            band(x, x + 0.024, 0.033, 0x343639, 0.21, 0.21)
    b.build(col)


def land(r, col, theme, bc):
    ground = bc.Builder("Auto slopes", "terrain")
    ground.colours = []
    talus = bc.Builder("AlpineTalus", "terrain")
    talus.colours = []
    offsets = (-830, -350, -199, -115, -73, -38, -17, -10, -5.1, 0, 5.1, 10, 17, 38, 73, 115, 199, 350)

    visitor_pad = r.pos(12361)[2]
    tip_top_pad = r.pos(12349)[2]

    def point(i, u):
        p = r.s[i]
        d = p["d"]
        x, y, z = r.at(i, u)
        # Transition from the curving verges to a continuous east-west ridge.
        bend = smooth(12, 68, abs(u))
        x += (p["x"] - x) * bend
        y += (p["y"] + u - y) * bend
        fall = max(0, abs(u) - 5)
        cross = 0.29 if u < 0 else -0.54
        if d < 4600:
            cross = 0.17 if u < 0 else -0.12
        if d < 156 or 3612 < d < 3656:
            cross = 0 if abs(u) < 21 else cross
        # Ease the shoulder onto the summit plateau. Keep the downhill
        # grade beyond the observatory so the two antennae break the skyline.
        crest = smooth(11930, 12276, d)
        cross += ((-0.138 * smooth(22, 84, abs(u))) - cross) * crest
        bend *= 1 - 0.67 * crest
        rubble = smooth(8, 42, abs(u)) * (2.8 * sin(d / 48 + u * 0.16) + 1.9 * sin(u * 0.061 + d * 0.13))
        bluff = bend * (13 * sin(d * 0.018 + u * 0.04) + 8 * sin(0.043 * d - u * 0.12))
        bench = smooth(12304, 12347, d) * (1 - smooth(12364, 12398, d))
        grading = smooth(5.1, 15, abs(u)) * (1 - smooth(21, 52, abs(u)))
        pad = ((tip_top_pad if u > 0 else visitor_pad) - z - rubble - bluff) * grading * bench
        return x, y, z - 0.15 + fall * cross + rubble + bluff + pad

    for i in range(0, len(r.s) - 1, 2):
        j = min(i + 2, len(r.s) - 1)
        d = r.s[i]["d"]
        for l, h in pairwise(offsets):
            b = talus if d > 5500 and (l < -5.1 or h > 5.1) else ground
            b.quad(point(i, l), point(j, l), point(j, h), point(i, h))
            for n, left in ((i, l), (j, l), (j, h), (i, h)):
                along = r.s[n]["d"]
                v = sin(along * 0.083 + left * 0.24) * 0.53 + 0.47 * cos(along * 0.28 - left * 0.79)
                if b == talus:
                    c = (225, 204, 154) if along < 7860 else (234, 220, 195)
                elif along < 160:
                    c = (146, 154, 78)
                elif along > 4580:
                    c = (140, 127, 91)
                else:
                    c = (92, 107, 58)
                b.colours.append(
                    lin(sum(int(max(0, min(255, m + 19 * v))) << shift for m, shift in zip(c, (16, 8, 0))))
                )
    ground.build(col)
    talus.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.15

    return None, sample


def signs(k, art):
    board = pictured(k, "AutoSigns")
    for d, n in (
        (119, 0),
        (1724, 1),
        (3266, 1),
        (4632, 1),
        (6480, 1),
        (7824, 1),
        (9732, 1),
        (10383, 2),
        (12382, 3),
    ):
        a, h = site(k, d, -5.45)
        for v in (-0.83, 0.83):
            art.box(a(0, v, -0.45), (0.13, 0.13, 2.7), h, lin(0x543820))
        u = n % 2 * 0.5
        v = (1 - n // 2) * 0.5
        picture(
            board,
            (a(-0.074, 1.14, 1.04), a(-0.074, -1.14, 1.04), a(-0.074, -1.14, 2.37), a(-0.074, 1.14, 2.37)),
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )


def scenery(k):
    art = Painted(k)
    woods = pictured(k, "AutoForest")
    forest(k, woods, art)
    clearing(k, art)
    radiator(k, art)
    signs(k, art)
    range_view(k, art)
    alpine(k, art, woods)
    rack(k, art)
    instruments(k, art)
    summit(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.82,
    "land": {"mid": 0x8C927B},
    "sky": [0xF9EFD6, 0xCDDDEF, 0x99C0E3, 0x689CCA, 0x3F7EBD],
    "haze": 0xB4C9D6,
    "light": [0xFFF0CF, 1.83],
    "fill": [0xD2E1EA, 0x9B9384],
    "sun_radius": 10,
    "sun_altitude": 0.53,
    "sun_azimuth": 0.64,
}
