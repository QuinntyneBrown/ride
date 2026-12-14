"""The Trafoi ascent, with a continuous road folded through all forty-eight tornanti."""

import json
import math
from itertools import pairwise
from pathlib import Path

from iten_landmarks import picture, pictured
from stelvio_details import build_villages, climbing_bends, roadside, snowfields
from worldkit import Painted, lin, smooth

PROFILE = [
    [0, 2127],
    [800.0, 2177.6789],
    [1225.0, 2210.9771],
    [1625.0, 2236.3165],
    [2025.0, 2270.056],
    [2250.0, 2291.7344],
    [2650.0, 2325.4739],
    [2875.0, 2347.1523],
    [3275.0, 2380.8917],
    [4075.0, 2429.1706],
    [4475.0, 2462.9101],
    [4700.0, 2484.5885],
    [5100.0, 2518.328],
    [5325.0, 2540.0064],
    [5725.0, 2573.7459],
    [6525.0, 2622.0248],
    [6750.0, 2643.7032],
    [7150.0, 2677.4427],
    [7375.0, 2699.1211],
    [7775.0, 2732.8606],
    [8175.0, 2757.0],
]
TURNS = json.loads(
    (Path(__file__).resolve().parent / "courses/stelvio.json").read_text()
)["tornantiMetres"]


def heading(d):
    i = min(range(len(TURNS)), key=lambda j: abs(d - TURNS[j]))
    angle = 2.69
    half_arc = angle * (11 + (i * 7) % 9) * 0.5
    t = max(0, min(1, (d - TURNS[i] + half_arc) / (2 * half_arc)))
    return 0.20 + angle * (t if i % 2 == 0 else 1 - t) + 0.025 * math.sin(d / 28)


def height(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return PROFILE[-1][1]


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
    return (
        rows,
        stages,
        length,
        sum((s["to"] - s["from"]) * s["level"] for s in stages) / length,
        1,
    )


def road(r, st, length, col, bc):
    path = bc.Builder("TornanteRoad", "terrain")
    path.colours = []
    path.uvs = []
    stripes = bc.Builder("StelvioLines", "terrain")
    stripes.colours = []
    for i, p in enumerate(r.s[:-1]):
        picture(
            path,
            [r.at(i, -3.04), r.at(i + 1, -3.04), r.at(i + 1, 3.04), r.at(i, 3.04)],
            ((0, 0), (0, 1), (1, 1), (1, 0)),
        )
        # Only edge lines on this narrow road. Leave a darker open drain outside each stripe.
        for a, b in ((-2.91, -2.79), (2.79, 2.91)):
            stripes.quad(
                r.at(i, a, 0.023),
                r.at(i + 1, a, 0.023),
                r.at(i + 1, b, 0.023),
                r.at(i, b, 0.023),
            )
            stripes.colours.extend((lin(0xEFEAD9),) * 4)
    path.build(col)
    stripes.build(col)


def land(r, col, theme, bc):
    face = bc.Builder("TrafoiScree", "terrain")
    face.colours = []
    face.uvs = []
    verge = bc.Builder("StelvioShoulder", "terrain")
    verge.colours = []
    rows = r.s

    def altitude(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        p = rows[i]
        # Each shelf is level immediately under the road. Outside the cut,
        # blend towards the mean climb so the next road has visible fill.
        folds = 5.6 * math.sin(x / 49 + y / 56) + 1.6 * math.sin(y / 13 + x / 17)
        valley = smooth(24, 160, dist) * (-0.36 * abs(158 - x) + 11 * math.sin(y / 63))
        return (
            p["z"]
            - 1.48
            + smooth(6, 24, dist) * (0.214 * (y - p["y"]) + folds)
            + valley
        )

    xs = range(
        int(min(s["x"] for s in rows)) - 260, int(max(s["x"] for s in rows)) + 280, 8
    )
    last = None
    for y in range(int(rows[0]["y"]) - 310, int(rows[-1]["y"]) + 320, 8):
        row = [(x, y, altitude(x, y)) for x in xs]
        if last:
            for j in range(len(row) - 1):
                pts = (last[j], last[j + 1], row[j + 1], row[j])
                picture(face, pts, [(x / 19, y / 19) for x, y, z in pts])
        last = row
    for side in (-1, 1):
        last = None
        for i, p in enumerate(rows):
            line = [
                r.at(i, v * side, z)
                for v, z in [(3, -0.008), (3.19, -0.055), (3.45, -0.021), (4.35, -0.09)]
            ]
            x, y, _ = r.at(i, side * 8)
            line.append((x, y, altitude(x, y) - 0.33))
            if last:
                for j, c in enumerate((0x656563, 0x93928B, 0xABA898)):
                    verge.quad(last[j], line[j], line[j + 1], last[j + 1])
                    verge.colours.extend((lin(c),) * 4)
                bank = last[3], line[3], line[4], last[4]
                picture(face, bank, [(x / 19, y / 19) for x, y, z in bank])
            last = line
    face.build(col)
    verge.build(col)
    return None, altitude


def tile(mesh, pts, n, cols, rows):
    u = n % cols / cols
    v = 1 - (n // cols + 1) / rows
    picture(
        mesh,
        pts,
        (
            (u + 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 1 / rows - 0.002),
            (u + 0.002, v + 1 / rows - 0.002),
        ),
    )


def scenery(k):
    art = Painted(k)
    walls = pictured(k, "TornanteMasonry")
    trees = pictured(k, "TrafoiLarches")
    paint = pictured(k, "RiderWriting")
    signs = pictured(k, "TornantePlaques")
    huts = pictured(k, "PassHuts")
    peaks = pictured(k, "OrtlerMassif")
    roadside(k, art, walls, trees, tile, TURNS)
    climbing_bends(k, art, paint, signs, tile, TURNS)
    build_villages(k, art, huts, tile, walls)
    snowfields(k, art, TURNS)

    # Fixed glaciated massif; the compact 48 traverses remain separate below it.
    cx = k.s[len(k.s) // 2]["x"]
    cy = k.s[len(k.s) // 2]["y"]
    for j in range(64):
        a = math.tau * j / 64
        b = math.tau * (j + 1) / 64
        u = j % 16 / 16
        v = u + 1 / 16
        if j // 16 % 2:
            u, v = 1 - u, 1 - v

        def rim(angle, z):
            return cx + 4200 * math.cos(angle), cy + 4200 * math.sin(angle), z

        picture(
            peaks,
            (rim(a, 800), rim(b, 800), rim(b, 4110), rim(a, 4110)),
            ((u, 0), (v, 0), (v, 1), (u, 1)),
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 3.04,
    "terrain": {"sea": False},
    "land": {"mid": 0x969A7D},
    "sky": [0xEBF3FA, 0xC5E3F7, 0x84BFE7, 0x4D94D0, 0x246CB6],
    "haze": 0xBDCCD1,
    "light": [0xFFEAD1, 1.88],
    "fill": [0xE8F3FF, 0xD0C7B1],
    "sun_altitude": 0.66,
    "sun_azimuth": -0.88,
}
