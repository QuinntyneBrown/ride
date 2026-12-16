"""Riding Napa Valley, from a shoulder on the Silverado Trail to Oakville's mission bell."""

import itertools
import math

from napa_cellar import cellar, entrance
from napa_mission import winery
from napa_vines import estates, roadside, vineyard
from worldkit import Painted, lin, smooth


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(d, length))
        total = 0
        for s in stages:
            portion = max(0, min(d, s["to"]) - s["from"])
            total += portion * {"work": 0.012, "recover": -0.006}.get(s["kind"], 0)
        return 74 + total + 1.4 * math.sin(d / 240) + 0.52 * math.sin(d / 113)

    def heading(d):
        return math.radians(18) * math.sin(d / 130) * math.cos(d / 740)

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
    surface = bc.Builder("SilveradoTarmac", "terrain")
    surface.colours = []
    surface.uvs = []
    paint = bc.Builder("Lane paint and shoulder", "terrain")
    paint.colours = []
    strips = (
        (-6.43, 6.43, 0.005, 0xB39C73),
        (-5.65, 5.65, 0.025, 0xB3C4D6),
        (-0.17, -0.059, 0.043, 0xFFBD27),
        (0.059, 0.17, 0.043, 0xFFBD27),
        (-3.63, -3.44, 0.043, 0xFFFBE8),
        (3.44, 3.63, 0.043, 0xFFFBE8),
    )
    for i, p in enumerate(r.s[:-1]):
        for a, e, z, c in strips:
            b = surface if z == 0.025 else paint
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
            if b is surface:
                v = p["d"] / 4.7
                w = r.s[i + 1]["d"] / 4.7
                b.uvs.extend(((a / 4.7, v), (a / 4.7, w), (e / 4.7, w), (e / 4.7, v)))
    surface.build(col)
    paint.build(col)


def slope(r, i, off):
    """Ease out of the bends to a straight valley axis before lifting the two ridges."""
    p = r.s[i]
    x, y, z = r.at(i, off)
    k = abs(off)
    d = p["d"]
    turn = smooth(30, 164, k)
    x += (p["x"] - x) * turn
    y += (p["y"] + off - y) * turn
    roll = math.sin(0.016 * d + 0.028 * off) + 0.55 * math.sin(0.04 * d - 0.019 * off)
    apron = max(1 - smooth(46, 104, abs(d - centre)) for centre in (3155, 7890))
    z += 0.005 * k + smooth(32 + 26 * apron, 138, k) * (7.7 + 4.2 * roll)
    z += smooth(111, 375, k) * (42 + 18 * math.cos(d / 74 + off * 0.022) + 6.5 * roll)
    z += smooth(240, 610, k) * (83 + 39 * math.sin(d / 161 + off * 0.011) + 16 * math.sin(d / 68))
    z += smooth(535, 1220, k) * (87 + 61 * math.cos(d / 301 + off * 0.002))
    return x, y, z - 0.22


def land(r, col, theme, bc):
    fields = bc.Builder("Vaca and Mayacamas ranges", "terrain")
    fields.colours = []
    foothills = bc.Builder("NapaRange", "terrain")
    foothills.colours = []
    foothills.uvs = []
    offsets = (0, 6, 8, 11, 23, 45, 74, 98, 122, 165, 206, 260, 320, 387, 495, 640, 880, 1150, 1500)
    for side in (-1, 1):
        for i in range(0, len(r.s) - 1, 4):
            j = min(i + 4, len(r.s) - 1)
            for a, b in itertools.pairwise(offsets):
                textured = a >= 387
                layer = foothills if textured else fields
                order = ((i, a), (j, a), (j, b), (i, b))
                if side < 0:
                    order = order[::-1]
                layer.quad(*(slope(r, n, side * u) for n, u in order))
                for n, u in order:
                    d = r.s[n]["d"]
                    turn = math.sin(0.018 * d + u * 0.016) + 0.4 * math.cos(0.081 * d - 0.077 * u)
                    if textured:
                        # Sample only the distant mountains, keeping the sky out of the slopes.
                        layer.uvs.append((d / 688, 0.482 + 0.127 * (u - 387) / 1113))
                        colour = (225, 220, 196)
                    elif u <= 98:
                        colour = (204, 158, 76)
                        if u < 43:
                            shade = 0 if u <= 6 else 36 if u <= 11 else 17
                            colour = (137 - shade, 140 - shade, 51 - shade // 2)
                        if 1360 <= d <= 1580 and 7 < u <= 45:
                            colour = (118, 123, 38)
                    else:
                        shade = max(
                            0, -math.sin(d * 0.051 - u * 0.062 + side) + 0.86 * math.cos(d * 0.097 + u * 0.101)
                        )
                        colour = (202 - int(shade * 42), 154 - int(shade * 23), 65 - int(shade * 11))
                    red, green, blue = (c + int(turn * 14) for c in colour)
                    layer.colours.append(lin(red << 16 | green << 8 | blue))
    fields.build(col)
    foothills.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.22

    return None, sample


def scenery(k):
    art = Painted(k)
    vineyard(k, art, slope)
    roadside(k, art)
    estates(k, art)
    cellar(k, art)
    entrance(k, art)
    winery(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 5.65,
    "land": {"mid": 0xAAA05E},
    "sky": [0xFCE3BA, 0xE7E3CF, 0x9DCCF3, 0x5CA0DF, 0x4C93C9],
    "haze": 0xD5DFC9,
    "light": [0xFFF4B2, 2.81],
    "fill": [0xE8EEF1, 0xC2AA7A],
    "sun_radius": 10,
    "sun_altitude": 0.27,
    "sun_azimuth": 0.81,
}
