"""The traffic-free length of the Wiesn in eleven stages."""

import math

from wiesn_street import scenery as festival
from worldkit import lin, smooth


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(d, length))
        return (
            522
            + 0.005
            * sum(
                max(0, min(s["to"], d) - s["from"])
                for s in stages
                if s["kind"] == "work"
            )
            + 0.31 * math.sin(d / 140)
        )

    def heading(d):
        return math.radians(8) * math.sin(d / 150)

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
    return rows, stages, length, mean, 0.05


def road(r, st, length, col, bc):
    """Paving and festival stands are batched together in scenery()."""


def scenery(k):
    # A single chunked colour mesh for each part of the street. This also
    # keeps the lit fasciae off the meadow's procedural grass material.
    b = type(k.B["terrain"])("WiesnStreet", "terrain")
    k.B["WiesnStreet"] = b
    b.colours = []
    r = k.road
    strips = ((-17, 17, 0, 0xA99881), (-7.58, 7.58, 0.029, 0x747174))
    for i in range(len(r.s) - 1):

        def panel(x0, x1, z, c, i=i):
            b.quad(
                r.at(i, x0, z), r.at(i + 1, x0, z), r.at(i + 1, x1, z), r.at(i, x1, z)
            )
            b.colours.extend([lin(c)] * 4)

        for x0, x1, z, c in strips:
            panel(x0, x1, z, c)
        for s in (-1, 1):
            panel(s * 7.22, s * 7.57, 0.038, 0x998679)
            panel(s * 7.54, s * 7.78, 0.04, 0xDAC49E if i % 3 else 0xBBA57D)
    return festival(k)


def land(r, col, theme, bc):
    b = bc.Builder("Theresienwiese hillside", "terrain")
    b.colours = []

    def pt(i, side):
        p = r.s[i]
        x, y, z = r.at(i, side)
        w = smooth(14, 96, abs(side))
        x += (p["x"] - x) * w
        y += (p["y"] + side - y) * w
        z += (
            9.0
            * math.exp(-(((p["d"] - 5811) / 174) ** 2))
            * smooth(13, 77, max(0, side))
        )
        return x, y, z - 0.17

    for i in range(0, len(r.s) - 3, 3):
        for a, e in zip(
            (-490, -140, -26, -9, 9, 26, 75, 140), (-140, -26, -9, 9, 26, 75, 140, 490)
        ):
            b.quad(pt(i, a), pt(i + 3, a), pt(i + 3, e), pt(i, e))
            b.colours.extend([lin(0x8A945D if abs(a) > 25 else 0xA49B80)] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.17

    return None, sample


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 7.6,
    "land": {"mid": 0x92975E},
    "sky": [0xFFDAA2, 0xE6D7BF, 0x92CBE1, 0x6298D1, 0x366DB8],
    "haze": 0xCAD7E1,
    "light": [0xFFE5BB, 2.31],
    "fill": [0xD7EAFA, 0xBEA885],
    "sun_radius": 11,
    "sun_altitude": 0.31,
    "sun_azimuth": 0.79,
}
