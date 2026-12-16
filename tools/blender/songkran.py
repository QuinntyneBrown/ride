"""Four laps through the Khao San Songkran street festival."""

import math
from itertools import pairwise

from iten_landmarks import picture, pictured
from songkran_stalls import (
    compound,
    entrance,
    gantry,
    market,
    people,
    posts,
    storefronts,
    strings,
    water,
)
from worldkit import Painted, lin, smooth

LAP = 2937.5
PROFILE = (
    (0, 4),
    (430, 4),
    (780, 5),
    (1200, 4),
    (1590, 3),
    (2050, 4),
    (2450, 5),
    (LAP, 4),
)


def height(d):
    t = d % LAP
    for (a, z), (b, h) in pairwise(PROFILE):
        if t <= b:
            return z + (h - z) * (t - a) / (b - a)


def heading(d):
    u = d / (LAP / 4)
    n = math.floor(u)
    f = u - n
    return (n + smooth(0.73, 0.87, f)) * math.pi / 2 + 0.055 * math.sin(math.tau * f)


def route(course, theme, bc):
    n = 4000
    step = LAP / n
    pts = [(0, 0)]
    for j in range(n):
        h = heading((j + 0.5) * step)
        x, y = pts[-1]
        pts.append((x + step * math.cos(h), y + step * math.sin(h)))
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        t = d % LAP / step
        j = int(t)
        f = t - j
        x, y = (pts[j][k] * (1 - f) + pts[j + 1][k] * f for k in (0, 1))
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": height(d),
                "h": heading(d),
                "k": math.sin(heading(d + 0.5) - heading(d - 0.5)),
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
    return (
        rows,
        stages,
        length,
        sum((s["to"] - s["from"]) * s["level"] for s in stages) / length,
        1,
    )


def road(r, st, length, col, bc):
    mat = bc.Builder("SongkranRoad", "terrain")
    mat.uvs = []
    mat.colours = []
    kerb = bc.Builder("KhaoSanPaving", "terrain")
    kerb.colours = []
    for i, p in enumerate(r.s[:-1]):
        if not 0 <= p["d"] < LAP:
            continue

        picture(
            mat,
            [r.at(i, -4.75), r.at(i + 1, -4.75), r.at(i + 1, 4.75), r.at(i, 4.75)],
            ((0, 0), (0, 1), (1, 1), (1, 0)),
        )
        for s in (-1, 1):
            a, b = sorted((4.75 * s, 9.3 * s))
            kerb.quad(
                r.at(i, a, 0.01),
                r.at(i + 1, a, 0.01),
                r.at(i + 1, b, 0.01),
                r.at(i, b, 0.01),
            )
            kerb.colours.extend((lin(0x938E83 if i % 3 else 0x989285),) * 4)
    mat.build(col)
    kerb.build(col)


def land(r, col, theme, bc):
    m = bc.Builder("BangkokGround", "terrain")
    m.colours = []
    m.quad((-1650, -1650, -1), (2050, -1650, -1), (2050, 2050, -1), (-1650, 2050, -1))
    m.colours.extend((lin(0x9D957B),) * 4)
    return m.build(col), lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.25


def scenery(k):
    art = Painted(k)
    shops = pictured(k, "KhaoSanShops")
    crowd = pictured(k, "FestivalCrowds")
    carts = pictured(k, "BangkokCarts")
    temple = pictured(k, "ThaiTemple")
    signs = pictured(k, "KhaoSanSigns")
    storefronts(k, art, shops, signs)
    strings(k, art)
    posts(k, art)
    entrance(k, art, signs)
    gantry(k, art, signs, 112, False)
    gantry(k, art, signs, 510, True)
    water(k, art)
    market(k, art, signs, carts)
    people(k, crowd)
    compound(k, art, signs, temple)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 4.75,
    "terrain": {"sea": False},
    "land": {"mid": 0xAB987A},
    "haze": 0xD1D0BD,
    "sky": [0xFFE1B9, 0xF3DEB9, 0xADDBFA, 0x8DBAD5, 0x5B9FC9],
    "light": [0xFFE4B6, 1.44],
    "fill": [0xD7E7E9, 0xC4B69C],
    "sun_altitude": 0.89,
    "sun_azimuth": -0.82,
}
