"""A level waterfront path with six fixed views of the night skyline."""

import math

from iten_landmarks import pictured
from marinabay_foreshore import city, edge, merlion, sands, waterfront
from marinabay_landmarks import bridge, esplanade, flyer, grove, lotus
from worldkit import Painted, lin


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    radius = length / (math.tau * 0.94)
    z = 4.7
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (s["level"] - mean) * 0.00115 if 0 <= d < length else 0
        h = d / radius + 0.072 * math.sin(d / 143)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": 1 / radius + 0.072 / 143 * math.cos(d / 143),
                "g": 100 * grade,
            }
        )
        half = d + bc.STEP / 2
        h = half / radius + 0.072 * math.sin(half / 143)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.115


def promenade(r, st, length, col, bc):
    b = bc.Builder("BayPavers", "terrain")
    b.colours = []

    # Bake the pools of light into the paving at both ends of each segment.
    # Use bluer spill inside the Helix and warmer light beside the hotel.
    def paving(sample, side, base):
        d = r.s[sample]["d"]
        edge = min(1, abs(side) / 6.8)
        along = (d + 28 + side * 0.61) * math.tau / 39
        glow = (0.5 + 0.5 * math.cos(along)) ** 4
        if 5324 < d < 5444:
            ambient = (0.33, 0.46, 0.81)
            bounce = (0.083, 0.12, 0.29)
        else:
            ambient = (0.59, 0.58, 0.72)
            bounce = (0.32, 0.21, 0.083) if side < 0 else (0.11, 0.15, 0.24)
        return tuple(
            (ambient[c] + glow * (0.07 + edge * 0.25)) * base[c]
            + bounce[c] * glow * edge * 0.29
            for c in range(3)
        ) + (1.0,)

    for i in range(len(r.s) - 1):
        for a, c, shade in (
            (-13, -6.9, 0x363B4D),
            (-6.9, -4.3, 0x6A616A),
            (-4.3, -4.06, 0xEBB36C),
            (-4.06, 0, 0x514C66),
            (0, 4.06, 0x514C66),
            (4.06, 4.30, 0xEBB36C),
            (4.30, 8.4, 0x736364),
        ):
            base = lin(shade)
            ends = ((i, a), (i + 1, a), (i + 1, c), (i, c))
            b.quad(*(r.at(j, lane) for j, lane in ends))
            b.colours.extend(paving(j, lane, base) for j, lane in ends)
    b.build(col)


def shore(r, col, theme, bc):
    b = bc.Builder("BayQuay", "terrain")
    b.colours = []
    level = min(p["z"] for p in r.s) - 1.6
    for i in range(0, len(r.s) - 3, 3):
        for a, c, t in ((-910, -12, 0x343B47), (8.3, 9.4, 0x6C6872)):
            b.quad(
                r.at(i, a, -0.17),
                r.at(i + 3, a, -0.17),
                r.at(i + 3, c, -0.17),
                r.at(i, c, -0.17),
            )
            b.colours.extend([lin(t)] * 4)
        a, b0 = r.at(i, 9.4, -0.17), r.at(i + 3, 9.4, -0.17)
        b.quad(a, b0, (b0[0], b0[1], level - 0.4), (a[0], a[1], level - 0.4))
        b.colours.extend([lin(0x474D5D)] * 4)
    b.build(col)

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.17

    return None, height


def painted(k, name):
    art = Painted(k)
    art.b = type(k.B["terrain"])(name, "terrain")
    art.b.colours = []
    k.B[name] = art.b
    return art


def scenery(k):
    terrain = Painted(k)
    lights = painted(k, "BayLandmarks")
    glass = painted(k, "RafflesWindows")
    streaks = painted(k, "BayReflections")
    palms = pictured(k, "BayPalms")
    level = min(row["z"] for row in k.s) - 1.6

    # This shelf follows the inside of the loop down to the vertical quay face.
    ring = [(*k.road.pos(d, 9.16)[:2], level) for d in range(-66, 10840, 14)]
    centre = tuple(sum(p[i] for p in ring) / len(ring) for i in range(3))
    sea = Painted(k, "sea")
    for p, q in zip(ring, ring[1:] + ring[:1]):
        sea.face((p, q, centre), (lin(0x112841), lin(0x112841), lin(0x071127)))

    edge(k, terrain, palms, pictured(k, "BayVisitors"))
    waterfront(k, terrain, palms)
    city(k, terrain, glass, lights, streaks, level)
    sands(k, painted(k, "SkyParkTowers"), glass, lights, streaks, level)
    merlion(k, pictured(k, "Merlion"), lights, level)
    esplanade(k, lights, glass)
    bridge(k, lights, level)
    lotus(k, lights, glass, level)
    grove(k, terrain, lights, painted(k, "SupertreeCrowns"))
    flyer(k, lights, glass)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": shore,
    "road_builder": promenade,
    "terrain": {"sea": False},
    "road_half_width": 4.0,
    "land": {"mid": 0x303844},
    "sky": [0x26314F, 0x1C2541, 0x171F36, 0x11192D, 0x0D172B],
    "haze": 0x3E4964,
    "light": [0xB8C7E2, 1.0],
    "fill": [0xC4C9E1, 0x71819A],
    "sun_radius": 4,
    "sun_altitude": -0.45,
    "sun_azimuth": 1.98,
}
