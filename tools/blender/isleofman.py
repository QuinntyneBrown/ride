"""The A18 rises to the Bungalow before descending toward Creg-ny-Baa and the sea."""

import math
import sys
from itertools import pairwise

from isleofman_fell import land
from worldkit import Painted, lin, smooth

HEIGHTS = [
    (0, 182),
    (690, 218),
    (1810, 297),
    (2680, 337),
    (3540, 365),
    (3870, 373),
    (4420, 388),
    (5090, 363),
    (6100, 303),
    (7410, 253),
    (8133.333333, 237),
]


def bearing(d):
    return (
        0.08
        + 0.29 * math.sin(d / 420)
        + 0.16 * math.sin(d / 193)
        + 0.93 * (smooth(6070, 6200, d) - smooth(6360, 6630, d))
        - 0.58 * smooth(6750, 7160, d)
    )


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    spans = []
    for (start, bottom), (end, top) in pairwise(HEIGHTS):
        intervals = []
        for stage in stages:
            a, b = max(stage["from"], start), min(stage["to"], end)
            if b > a:
                resistance = stage["level"] / mean
                weight = resistance if top > bottom else 1 / resistance
                intervals.append((a, b, weight))
        weighted_length = sum((b - a) * weight for a, b, weight in intervals)
        z = bottom
        for a, b, weight in intervals:
            grade = (top - bottom) * weight / weighted_length
            spans.append((a, b, z, grade))
            z += (b - a) * grade
    samples = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = bearing(d)
        a, b, base, g = next((span for span in spans if d < span[1]), spans[-1])
        z = base + (max(a, min(d, b)) - a) * g
        samples.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": g * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return samples, stages, length, mean, 0.25


def surface(road, stages, length, col, theme):
    bc = sys.modules[type(road).__module__]
    asphalt = bc.Builder("Road", "asphalt")
    paint = bc.Builder("RoadPaint", "paint")
    for i, sample in enumerate(road.s[:-1]):

        def band(batch, left, right, up, i=i):
            batch.quad(
                road.at(i, right, up),
                road.at(i + 1, right, up),
                road.at(i + 1, left, up),
                road.at(i, left, up),
            )

        # Adjacent strips share their edges, so quantisation cannot bury white paint in asphalt.
        dashed = math.floor(sample["d"] / 4) % 3 != 0
        double = 5440 <= sample["d"] < 5610
        centre = (
            ((0.186, 0.066, paint), (0.066, -0.066, asphalt), (-0.066, -0.186, paint))
            if double
            else ((0.081, -0.081, paint if dashed else asphalt),)
        )
        border = centre[0][0]
        for left, right, material in (
            (3.58, 3.45, asphalt),
            (3.45, 3.33, paint),
            (3.33, border, asphalt),
            *centre,
            (-border, -3.33, asphalt),
            (-3.33, -3.45, paint),
            (-3.45, -3.58, asphalt),
        ):
            band(material, left, right, 0.025)
    asphalt.build(col)
    paint.build(col)


def fieldstone(art, base, length, width, height, angle, tint, phase):
    # Split face, staggered beds and the lean of stones set on end above the wall.
    x, y, z = base
    co, si = math.cos(angle), math.sin(angle)
    lean = 0.105 * height * math.sin(phase * 5)
    bottom, top = [], []
    for i, (u, v) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        a, b = u * length * 0.5, v * width * 0.5
        bottom.append((x + a * co - b * si, y + a * si + b * co, z))
        a = a * (0.9 + 0.088 * math.sin(phase + i * 7.73)) + lean
        b *= 0.86 + 0.146 * math.cos(phase + i * 3.71)
        top.append(
            (
                x + a * co - b * si,
                y + a * si + b * co,
                z + height * (1 + 0.137 * math.cos(i * 1.49 + phase)),
            )
        )
    dark = tuple(c * 0.53 for c in tint[:3]) + (1,)
    for i in range(4):
        j = (i + 1) % 4
        art.face((bottom[i], bottom[j], top[j], top[i]), (dark, dark, tint, tint))
    art.face(top, (tint,) * 4)


def scenery(k):
    from isleofman_landmarks import add

    art = Painted(k)
    # The upper stones sit on end. Gates leave openings through both layers.
    for start, end, side in (
        (-48, 110, -1),
        (116, 355, -1),
        (-48, 73, 1),
        (79, 268, 1),
        (521, 622, 1),
        (1080, 1205, -1),
        (1671, 1772, -1),
    ):
        for row in range(4):
            d = start
            while d < end - 0.066:
                length = min(
                    end - d,
                    k.rng.uniform(0.44, 0.89)
                    if row < 3
                    else k.rng.uniform(0.228, 0.403),
                )
                angle = k.road.s[k.road.index(d)]["h"] + k.rng.uniform(-0.106, 0.106)
                base = k.road.pos(
                    d + length * 0.5,
                    side * (4.21 + k.rng.uniform(-0.063, 0.07)),
                    row * 0.245 - 0.067,
                )
                tint = lin(k.rng.choice((0x737164, 0x867F72, 0x7C7E75, 0x665F58)))
                if row == 3 and start < 200:
                    tint = lin(k.rng.choice((0xC4BAA6, 0xB8B9AA, 0xDDD5BD, 0xD5C6AE)))
                height = (
                    k.rng.uniform(0.245, 0.307)
                    if row < 3
                    else k.rng.uniform(0.31, 0.481)
                )
                fieldstone(
                    art,
                    base,
                    length + 0.014,
                    0.64 - 0.052 * row,
                    height + 0.017,
                    angle,
                    tint,
                    d * 3.98 + row,
                )
                d += length
    add(k, art)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "surface_builder": surface,
    "land_builder": land,
    "chunks": {"ManxMoor": 3, "Land": 2},
    "road_half_width": 3.58,
    "terrain": {"sea": False},
    "land": {"mid": 0x697850},
    "sky": [0xD7DFDC, 0xC6D0D0, 0xADBFC7, 0x8199A9, 0x6D8495],
    "light": [0xFFF0D7, 2.08],
    "fill": [0xE0E5ED, 0xA1A28F],
    "haze": 0xC4CFCF,
    "sun_altitude": 0.29,
    "sun_azimuth": -0.93,
    "palette": {"asphalt": 0x4C4E4C, "paint": 0xE4E1D5},
}
