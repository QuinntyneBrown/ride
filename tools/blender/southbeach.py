"""Ocean Drive at first light. Positive left offset is the west hotel frontage."""

import math
from itertools import pairwise

from iten_landmarks import picture, pictured
from southbeach_park import SPRINTS, seafront
from southbeach_street import boulevard, finish
from worldkit import Painted, lin

PROFILE = (
    (0, 26),
    (1275, 7.154),
    (2125, 9.8901),
    (2443.75, 5.1786),
    (2800, 15.9441),
    (3118.75, 11.2326),
    (3475, 21.998),
    (3793.75, 17.2866),
    (4150, 28.052),
    (4468.75, 23.3405),
    (4825, 34.106),
    (5143.75, 29.3945),
    (5500, 40.16),
    (5818.75, 35.4485),
    (6175, 46.214),
    (7025, 26),
)


def height(d):
    if d <= 0:
        return PROFILE[0][1]
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * (d - a) / (b - a)
    return PROFILE[-1][1]


def heading(d):
    return 0.095 * math.sin(d / 405) + 0.08 * math.cos(d / 820) + 0.05 * math.sin(d / 148)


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
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    asphalt = bc.Builder("OceanDrive", "terrain")
    asphalt.uvs = []
    asphalt.colours = []
    kerb = bc.Builder("BeachPavement", "terrain")
    kerb.colours = []

    def quad(corners, tone):
        kerb.quad(*corners)
        kerb.colours.extend((lin(tone),) * 4)

    for i, p in enumerate(r.s[:-1]):
        picture(
            asphalt,
            [r.at(i, -5.5), r.at(i + 1, -5.5), r.at(i + 1, 5.5), r.at(i, 5.5)],
            ((0, 0), (0, 1), (1, 1), (1, 0)),
        )

        def band(a, b, up, tone, i=i):
            quad((r.at(i, a, up), r.at(i + 1, a, up), r.at(i + 1, b, up), r.at(i, b, up)), tone)

        # Coral concrete slabs on the hotel side. The outer walk winds between the park and dunes.
        for a, b, c in ((5.5, 11.79, 0xDCAA95), (-8.2, -5.5, 0xE7B89C), (-19.5, -16.4, 0xEDC9A2)):
            band(a, b, 0.14, c if i % 4 else c - 0x050406)
            for v in (a, b):
                quad((r.at(i, v, -0.26), r.at(i + 1, v, -0.26), r.at(i + 1, v, 0.14), r.at(i, v, 0.14)), 0xAB8B80)
        band(5.5, 5.67, 0.158, 0xFBC662)
        band(-5.67, -5.5, 0.158, 0xDBB9A4)
        band(5.68, 5.79, 0.157, 0xAC7264)
        for a in (-0.14, 0.072):
            band(a, a + 0.071, 0.032, 0xFDC452 if i % 7 else 0xE6A84D)
        band(-3.38, -3.29, 0.032, 0xFFF3D1)
        if i % 2 == 0:
            # Parking bays stop short of the sprint markings.
            band(3.21, 3.28, 0.033, 0xFFF3DA)
            d = p["d"] + 2
            quad([r.pos(d + u, v, 0.034) for u, v in ((0, 3.27), (0.08, 3.27), (0.08, 4.15), (0, 4.15))], 0xFFF3DA)
    asphalt.build(col)
    kerb.build(col)


def land(r, col, theme, bc):
    m = bc.Builder("BeachAndDunes", "terrain")
    m.colours = []
    last = None

    def level(d, v):
        if v > -21:
            return height(d) - 0.21
        if v > -42:
            return height(d) - 0.21 + 0.28 * math.sin((v + 21) * math.pi / 21) ** 2
        return max(0.4, height(d) - 0.018 * (-v - 42)) - 0.26

    for i in range(0, len(r.s), 3):
        d = r.s[i]["d"]
        line = []
        wash = 2.73 * math.cos(d * 0.027) + 1.23 * math.sin(d * 0.091)
        tuft = math.sin(d * 0.086)
        # Pale surf, a wet strip, then the raised line of sea oats and the two paved paths.
        for v, c in (
            (-720, 0x9CD4DA),
            (-258, 0x4B95AF),
            (-113, 0x318E9A),
            (-77 + wash, 0x3EA5AF),
            (-68 + wash, 0x7ACCBF),
            (-64 + wash, 0xDFF3DF),
            (-61.2 + wash, 0xFBEBD2),
            (-59 + wash, 0xD2AC8A),
            (-54 + wash, 0xE3B685),
            (-48, 0xF4D3A8),
            (-31, 0xF8DBA8),
            (-23.9 + tuft, 0xCBB773),
            (-20.1, 0xA2AD56),
            (-16, 0x96AA62),
            (-12.3 + tuft, 0x7E9F50),
            (-8, 0x9EB062),
            (0, 0x98805F),
            (12, 0xA69074),
            (72, 0xA69074),
        ):
            x, y, _ = r.at(i, v)
            line.append(((x, y, level(d, v)), lin(c)))
        if last:
            for a, b, c, e in zip(last, last[1:], line[1:], line):
                m.quad(a[0], e[0], c[0], b[0])
                m.colours.extend((a[1], e[1], c[1], b[1]))
        last = line
    return m.build(col), lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.2


def scenery(k):
    art = Painted(k)
    boulevard(k, art, pictured(k, "DecoHotels"))
    seafront(k, art)
    finish(k, art)

    # Use each row of the local road lettering, pitched to the grade at both ends.
    paint = pictured(k, "SprintPaint")
    for n, d in enumerate(SPRINTS):
        pts = [k.road.pos(d + a, v, 0.055) for a, v in ((0, 1.8), (0, -1.8), (6, -1.8), (6, 1.8))]
        lo = 1 - (1 + n % 3) / 3 + 0.002
        hi = 1 - (n % 3) / 3 - 0.002
        picture(paint, pts, ((0.002, lo), (0.998, lo), (0.998, hi), (0.002, hi)))

    # The seaward sky is sampled by bearing. The backing extends beyond both ends of the ride.
    dawn = pictured(k, "AtlanticDawn")
    for u in range(-9000, 16000, 1000):
        picture(
            dawn,
            [(u + x, -4900, z) for x, z in ((0, -1800), (1000, -1800), (1000, 3400), (0, 3400))],
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "land_builder": land,
    "road_half_width": 5.5,
    "terrain": {"sea": False},
    "land": {"mid": 0xC9B98B},
    "sky": [0xFAD7BC, 0xF3C7B6, 0xE3C8CE, 0xB6CBD6, 0x91BBD6],
    "haze": 0xEDCFBA,
    "light": [0xFFD2A3, 1.45],
    "fill": [0xCCDEE1, 0xC6AF96],
    "sun_altitude": 0.085,
    "sun_azimuth": -1.53,
}
