"""Bay Street, Parliament Square and the turn north to Prince George Wharf."""

import math

from junkanoo_scenery import BayStreet
from worldkit import lin, smooth


def bearing(d):
    return (
        0.08 * math.sin(d / 290)
        + 0.53 * smooth(6960, 7210, d)
        - 0.58 * smooth(7290, 7560, d)
        + 0.87 * smooth(11640, 11950, d)
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length
    elevation = 4
    sections = []
    for stage in stages:
        grade = (stage["level"] - mean) * 0.0019
        sections.append((stage["from"], stage["to"], grade, elevation))
        elevation += grade * (stage["to"] - stage["from"])
    x = y = 0
    points = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, grade, base = next((s for s in sections if d < s[1]), sections[-1])
        points.append(
            {
                "x": x,
                "y": y,
                "z": base + grade * (max(a, min(b, d)) - a),
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "d": d,
                "g": grade * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return points, stages, length, mean, 0.19


def road(r, stages, length, col, bc):
    for name, material, strips in (
        ("Road", "asphalt", [(-4.7, 4.7, 0, 0x49424D)]),
        (
            "Bay Street sidewalks",
            "terrain",
            [
                (-14, -4.95, 0.15, 0x988A86),
                (-4.95, -4.7, 0.075, 0xB9A99C),
                (4.7, 4.95, 0.075, 0xB9A99C),
                (4.95, 14, 0.15, 0x988A86),
            ],
        ),
    ):
        mesh = bc.Builder(name, material)
        mesh.colours = []
        for i in range(len(r.s) - 1):
            for a, b, h, colour in strips:
                # The open quayside ends at the coping, inside the width
                # reserved for the shops along the rest of the street.
                near = min(b, 12.22) if r.s[i]["d"] >= 11600 else b
                far = min(b, 12.22) if r.s[i + 1]["d"] >= 11600 else b
                mesh.quad(r.at(i, a, h), r.at(i + 1, a, h), r.at(i + 1, far, h), r.at(i, near, h))
                mesh.colours.extend([lin(colour)] * 4)
        mesh.build(col)


def scenery(k):
    street = BayStreet(k, bearing)
    street.shops()
    street.stands()
    street.parliament()
    street.pier()
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "road_half_width": 4.7,
    "night": True,
    "wet": 0.16,
    "chunks": {"Land": 1},
    "terrain": {"rise": 0.3},
    "land": {"low": 0x64616B, "mid": 0x76727A, "high": 0x7D7A78, "rock": 0x77747A},
    "sky": [0x735875, 0x54435E, 0x34334E, 0x242841, 0x181D34],
    "haze": 0x77627E,
    "light": [0xFFDEB1, 1.55],
    "fill": [0xFFE4D4, 0xF5C8D6],
    "sun_altitude": 0.167,
    "sun_azimuth": 1.63,
}
