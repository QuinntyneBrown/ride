"""Pike Place at dawn, from the steel public-market clock to the Elliott Bay piers."""

import math
from itertools import pairwise

from pikeplace_places import market, waterfront
from worldkit import lin, smooth

PROFILE = (
    (0, 31),
    (620, 36),
    (1680, 27),
    (2400, 39),
    (3390, 33),
    (4540, 45),
    (5200, 38),
    (6430, 44),
    (7690, 21),
    (8170, 11),
    (9720, 38),
    (10438, 31),
)


def route(c, t, bc):
    st = bc.stages(c["plan"])
    length = st[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in st) / length

    def height(d):
        d = max(0, min(length, d))
        for (a, z), (b, y) in pairwise(PROFILE):
            if d <= b:
                w = sum(
                    (s["level"] - mean) * max(0, min(d, s["to"]) - s["from"])
                    for s in st
                )
                return (
                    z
                    + (y - z) * smooth(a, b, d)
                    + 1.03 * math.sin(d / 129)
                    + 0.00047 * w
                )
        return 31

    def head(d):
        return (
            0.14 * math.sin(d / 165)
            + 0.11 * math.cos(d / 318)
            - 0.21 * smooth(7270, 7540, d)
            + 0.18 * smooth(8170, 8390, d)
        )

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = head(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": head(d + 0.5) - head(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(head(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(head(d + bc.STEP * 0.5))
    return rows, st, length, mean, 0.08


def road(r, st, length, col, bc):
    # Carry metres along and across in UV so the wet sheen and joints follow the same
    # running bond. Keep the two pavement levels and the centre contact plane.
    b = bc.Builder("MarketBrick", "terrain")
    b.colours = []
    b.uvs = []
    strips = (
        (-6.31, -4.88, 0.014, 0x948F9A),
        (-4.98, -3.9, 0.063, 0x946C69),
        (-3.9, -1.1, 0.063, 0xB78276),
        (-1.1, 1.1, 0.063, 0xB0736B),
        (1.1, 3.9, 0.063, 0xB78276),
        (3.9, 4.98, 0.063, 0x946C69),
        (4.88, 6.31, 0.014, 0x948F9A),
        (-5.03, -4.82, 0.118, 0xDBCDC3),
        (4.82, 5.03, 0.118, 0xDBCDC3),
    )
    for i in range(len(r.s) - 1):
        for left, right, z, c in strips:
            q = ((i, left), (i + 1, left), (i + 1, right), (i, right))
            b.quad(*(r.at(n, v, z) for n, v in q))
            b.colours.extend([lin(c)] * 4)
            b.uvs.extend((r.s[n]["d"], v) for n, v in q)
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Market terraces", "terrain")
    b.colours = []
    w = bc.Builder("ElliottWater", "terrain")
    w.colours = []

    def pt(i, v):
        p = r.s[i]
        x, y, z = r.at(i, v)
        f = smooth(16, 110, abs(v))
        x += (p["x"] - x) * f
        y += (p["y"] + v - y) * f
        if v > 0:
            z += (1.05 - z) * smooth(20 - 11 * smooth(6610, 6930, p["d"]), 35, v)
        else:
            z += (8 + 6 * math.sin(p["d"] / 330)) * smooth(17, 132, -v)
        return x, y, z - 0.16

    for i in range(0, len(r.s) - 3, 3):
        j = i + 3
        for a, e, c in (
            (-250, -30, 0x777581),
            (-30, 6.5, 0x7E7277),
            (6.5, 11, 0xA2988C),
            (11, 25, 0x657061),
            (25, 37, 0x74776E),
        ):
            pts = (pt(i, a), pt(j, a), pt(j, e), pt(i, e))
            b.quad(*pts)
            b.colours.extend([lin(c)] * 4)
        # The shoreline casts a cool band on the bay. Further out, the water picks
        # up the mauve and pink of the sky above the Olympic range.
        for a, e, c0, c1 in (
            (33, 68, 0x2B485C, 0x45677E),
            (68, 164, 0x45677E, 0x6791A0),
            (164, 280, 0x6791A0, 0xB99298),
            (280, 720, 0xB99298, 0xBB9CA2),
            (720, 2850, 0xBB9CA2, 0x82829B),
        ):
            pts = [(*pt(n, v)[:2], 0.13) for n, v in ((i, a), (j, a), (j, e), (i, e))]
            w.quad(*pts)
            w.colours.extend((lin(c0), lin(c0), lin(c1), lin(c1)))
    b.build(col)
    w.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        return pt(i, (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"]))[
            2
        ]

    return None, sample


def scenery(k):
    market(k)
    waterfront(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.9,
    "land": {"mid": 0x83888D},
    "sky": [0xFFD7A2, 0xF8AB8E, 0xB492A8, 0x657A9A, 0x30496F],
    "haze": 0xEAC2AE,
    "light": [0xFFD1A0, 2.15],
    "fill": [0xB9C9F5, 0x938597],
    "sun_radius": 6,
    "sun_altitude": 0.153,
    "sun_azimuth": -0.84,
}
