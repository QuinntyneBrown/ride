"""North Shore of Oahu, from the shops of Haleiwa to the shrimp trucks."""

import math

from bondi import beam
from haleiwa import towns
from iten_landmarks import picture, pictured, site
from oahu_landmarks import shore_landmarks
from worldkit import Painted, lin, smooth

UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def heading(d):
        return math.radians(14) * math.sin(d / 180) * math.cos(d / 1350)

    def height(d):
        d = max(0, min(d, length))
        effort = sum(
            (s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages
        )
        return 8 + 2.9 * math.sin(d / 280) + 1.24 * math.sin(d / 124) + effort * 0.0008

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


# Distances along Kamehameha Highway, measured from the start of this ride.
STREAMS = ((1364.4, 24.4), (6590, 12))


def road(r, st, length, col, bc):
    b = bc.Builder("KamHighway", "terrain")
    b.colours = []
    b.uvs = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        bridge = any(abs(d + 2 - centre) < half for centre, half in STREAMS)
        shoulder = 0xC4BDA9 if bridge else 0xD1B885
        surface = 0x817D73 if bridge else 0x636268
        for a, e, z, c in (
            (-5.6, 5.6, 0.012, shoulder),
            (-4.42, 4.42, 0.018, 0x888278),
            (-3.78, 3.78, 0.025, surface),
            (-0.18, -0.068, 0.04, 0xFAB735),
            (0.068, 0.18, 0.04, 0xFAB735),
            (-3.60, -3.48, 0.04, 0xE2DDCA),
            (3.48, 3.60, 0.04, 0xE2DDCA),
        ):
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
            b.uvs.extend(
                (
                    (a / 6, p["d"] / 6),
                    (a / 6, r.s[i + 1]["d"] / 6),
                    (e / 6, r.s[i + 1]["d"] / 6),
                    (e / 6, p["d"] / 6),
                )
            )
    b.build(col)


def shore(d):
    # The western point at Waimea and a short, steep beach over the reef at Pipeline.
    width = 41 + 9 * math.sin(d / 99) + 10 * math.cos(d / 375)
    for centre, target in (
        (2898, 21 + 11 * math.cos((d - 2889) / 21)),
        (4518, 21),
        (6580, 28),
    ):
        width += (target - width) * (1 - smooth(45, 205, abs(d - centre)))
    return max(18, width)


def stream(d, off=0):
    # Keep the bridge abutments fixed. The channel narrows upstream, wanders
    # through the mangroves and opens out through a crescent-shaped sand bar.
    extent = abs(off)
    edge = smooth(5, 53, extent)
    bend = edge * (10 * math.sin(off / 15) + 0.095 * off)
    width = 1 + (0.24 if off > 0 else -0.38) * edge
    return max(
        1 - smooth(width * half - 4, width * half + 2, abs(d - centre - bend))
        for centre, half in STREAMS
    )


def land(r, col, theme, bc):
    ground = bc.Builder("Beach and Koolau foothills", "terrain")
    ground.colours = []
    water = bc.Builder("NorthShoreSea", "terrain")
    water.colours = []
    water.uvs = []

    def pt(i, off):
        p = r.s[i]
        d = p["d"]
        x, y, z = r.at(i, off)
        if off > 5:
            z += (0.24 - z) * smooth(6, shore(d), off)
        elif off < -6:
            z += smooth(24, 310, -off) * (
                93
                + 42 * math.sin(d / 385)
                + 28 * math.cos(d / 140)
                + 16 * math.sin(d / 52)
            )
        z += (-0.86 - z) * stream(d, off) * (1 - smooth(59, 90, -off))
        return (x, y, z - 0.13)

    def wet(i, j, lo, hi, lo2, hi2, near, far):
        pts = []
        for ii, off in ((i, lo), (j, lo2), (j, hi2), (i, hi)):
            x, y, _ = r.at(ii, off)
            pts.append((x, y, 0.145))
        water.quad(*pts)
        water.colours.extend([lin(near)] * 2 + [lin(far)] * 2)
        water.uvs.extend([(x / 12, y / 12) for x, y, _ in pts])

    i = 0
    last = len(r.s) - 1
    while i < last:
        d = r.s[i]["d"]
        j = min(
            last,
            i + (1 if any(abs(d - c) < 95 for c in (1364, 2898, 4518, 6590)) else 3),
        )
        sl = shore(d)
        sr = shore(r.s[j]["d"])
        estuary = any(abs(d - centre) <= 59 for centre, _ in STREAMS)
        bank = (
            (
                (-88, -56, 0x38785C),
                (-56, -36, 0x447748),
                (-36, -26, 0x558342),
                (-26, -18, 0x748A3A),
                (-18, -10, 0x9D924B),
                (-10, -5.3, 0xBC9A68),
            )
            if estuary
            else ((-88, -26, 0x607E44), (-26, -5.3, 0x8C9A52))
        )
        for a, e, colour in (
            (-540, -260, 0x275D49),
            (-260, -88, 0x3D7143),
            *bank,
            (-5.3, 5.3, 0xC4AC83),
            (5.3, 9, 0xB19E59),
            (9, 14, 0xE4BB7E),
            (14, None, 0xE9C799),
        ):
            pts = (pt(i, a), pt(j, a), pt(j, e or sr), pt(i, e or sl))
            ground.quad(*pts)
            base = tuple((colour >> n) & 255 for n in (16, 8, 0))
            for x, y, z in pts:
                v = int(8 * math.sin(x * 0.043 + y * 0.087))
                ground.colours.append(
                    lin((base[0] + v) << 16 | (base[1] + v) << 8 | (base[2] + v))
                )
        if estuary:
            wet(i, j, -95, -15, -95, -15, 0x123F39, 0x307767)
            wet(i, j, -15, 6, -15, 6, 0x307767, 0x265859)
            wet(i, j, 6, 18, 6, 18, 0x265859, 0x33918B)
            wet(i, j, 18, sl, 18, sr, 0x33918B, 0x4AC6B9)
        for a, e, c, tint in (
            (0, 1.3, 0xF6FFF6, 0xC6E8CE),
            (1.3, 5, 0x80DCCC, 0x5ACBC4),
            (5, 22, 0x46C4BB, 0x118E99),
            (22, 75, 0x0C929D, 0x057589),
            (75, 245, 0x0B758B, 0x12617C),
            (245, 610, 0x165B7F, 0x275575),
        ):
            if estuary and a < 5 and stream(d, sl) > 0.49:
                c, tint = 0x4AC6B9, 0x5ACBC4
            wet(i, j, sl + a, sl + e, sr + a, sr + e, c, tint)
        i = j
    ground.build(col)
    water.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.2

    return None, sample


def scenery(k):
    art = Painted(k)
    flora = pictured(k, "ShoreFlora")
    shops = pictured(k, "HaleiwaFronts")
    trucks = pictured(k, "KahukuTruck")
    signs = pictured(k, "NorthShoreSigns")
    ridges = pictured(k, "KoolauRidges")
    breakers = pictured(k, "OahuBreakers")
    clouds = pictured(k, "TradeClouds")
    timber = lin(0x795438)
    dark = lin(0x312D29)

    def plant(d, off, n, w, h, rise=0):
        a, _ = site(k, d, off)
        u = n / 3
        z = -0.32 + rise
        if off > 6 and not rise:
            z += (0.24 - k.road.pos(d)[2]) * smooth(6, shore(d), off)
        for angle in (0.30, 1.82):
            x = 0.5 * w * math.cos(angle)
            y = 0.5 * w * math.sin(angle)
            picture(
                flora,
                (a(-x, -y, z), a(x, y, z), a(x, y, z + h), a(-x, -y, z + h)),
                ((u + 0.001, 0), (u + 0.332, 0), (u + 0.332, 1), (u + 0.001, 1)),
            )

    # Clusters of ironwoods alternate with open water, and small groves fill the ravines.
    for d in range(-55, 9040, 19):
        if stream(d) > 0:
            continue
        for side in (-1, 1):
            clear = side == 1 and any(abs(d - p) < 92 for p in (1350, 2890, 4520, 6575))
            if not clear and not any(
                a < d < b
                for a, b in ((42, 190), (1305, 1418), (6530, 6640), (8440, 8570))
            ):
                off = side * k.rng.uniform(7, 14)
                plant(
                    d,
                    off,
                    0 if k.rng.random() < 0.58 else 1,
                    k.rng.uniform(5.8, 9.3),
                    k.rng.uniform(9, 16),
                )
                if d % 3:
                    plant(d + 9, side * 6.52, 2, 3.15, 1.42)
                if side < 0:
                    plant(d + 5, -24, 1, 16, 17)
                    if d % 2:
                        plant(d + 11, -35, 1, 17, 19)
    # Plant a second and third row around the shops and at the mouths
    # of both streams. The distant crowns should overlap in projection.
    for start, end in (
        (34, 195),
        (1280, 1450),
        (2847, 2982),
        (4480, 4545),
        (6501, 6652),
        (8456, 8571),
    ):
        for d in range(start, end, 6):
            for lane in (-21, -43, -56):
                off = lane + 2.8 * math.sin(d * 0.27 + lane)
                if stream(d, off) > 0.08 or (8400 < d < 8600 and -40 < off < -19):
                    continue
                if lane == -21 and (78 < d < 185 or 6555 < d < 6580):
                    off -= 7.3
                tree = math.cos(d + off * 0.146)
                # Keep lower branches below the ridge turbines.
                scale = 0.571 if d > 8400 else 1
                plant(
                    d,
                    off,
                    0 if tree > 0.39 else 1,
                    (13 + 4 * tree) * scale,
                    (14 + 6 * math.sin(d * 1.31 + lane)) * scale,
                )
    for d in (65, 81, 89, 103, 117, 127, 137, 150, 171, 186):
        plant(d, -22, 0, 10.5, 13 + d % 5)
    for d in (87, 121, 137, 166):
        plant(d, 15 if d == 87 else 12, 0, 10.14, 14 + d % 4)
    for d in (1289, 1316, 1391, 1396, 1407, 1412):
        plant(d, 18.61, 0, 10.4, 15)
    for d in (1334, 1392, 1397, 1404, 1409, 1418):
        plant(d, -10, 1, 7.9, 11.4)
    for d in (1389, 1392, 1396, 1410):
        plant(d, 7, 2, 3.7, 1.31)
    # Keep the river mouth visible from the road.
    for j in range(9):
        d = 1321 + 1.63 * j
        plant(d, 6.53, 2, 2.5, 1.21 + 0.2 * math.cos(j))

    # Sag each wire below the cross-arm. Reserve a gap at the stream and pullouts.
    prev = None
    for d in range(-33, 9070, 55):
        if stream(d) > 0 or 8480 < d < 8538:
            if 8480 < d < 8538:
                prev = None
            continue
        a, h = site(k, d, -5.91)
        art.tube(a(0, 0, -0.22), 0.145, 0.09, 8.8, timber, timber, 8)
        art.box(a(0, 0, 7.88), (0.2, 2.4, 0.15), h, timber)
        for v in (-0.94, 0, 0.94):
            art.tube(a(0, v, 8.01), 0.065, 0.07, 0.2, dark, dark, 5)
            if prev:
                start = prev(0, v, 8.21)
                end = a(0, v, 8.21)
                last = start
                for t in (0.33, 0.67, 1):
                    knot = tuple(
                        b + (e - b) * t - (2.6 * t * (1 - t) if i == 2 else 0)
                        for i, (b, e) in enumerate(zip(start, end))
                    )
                    beam(art, last, knot, 0.026, 0.026, dark)
                    last = knot
        prev = a
    towns(k, art, plant, shops, trucks, signs)
    shore_landmarks(k, art, plant, shore)
    for centre in (2180, 2950, 4546, 5400, 6620, 7700):
        for j in range(3):
            d = centre + j * 44
            off = shore(d) + 31 + j * 7
            a, h = site(k, d, off)
            z = 0.23 - k.road.pos(d)[2]
            picture(
                breakers,
                (a(-22, 0, z), a(22, 0, z), a(22, 0, z + 3.8), a(-22, 0, z + 3.8)),
                UV,
            )
    for d in (175, 2980, 6640, 8530):
        a, h = site(k, d + 122, -259)
        picture(
            ridges,
            (a(-375, -90, -13), a(375, 90, -13), a(375, 90, 232), a(-375, -90, 232)),
            UV,
        )
    for d in (230, 1510, 2930, 4600, 6740, 8610):
        for side in (-1, 1):
            a, h = site(k, d + 420, side * 370)
            picture(
                clouds,
                (
                    a(-355, side * 130, 38),
                    a(355, -side * 130, 38),
                    a(355, -side * 130, 133),
                    a(-355, side * 130, 133),
                ),
                UV,
            )

    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.78,
    "land": {"mid": 0xB9AA74},
    "sky": [0xE9E6D6, 0xDFEBEA, 0xBCDEEA, 0x92CDDF, 0x72BDD9],
    "haze": 0xCBDDD8,
    "light": [0xFFF0C8, 2.2],
    "fill": [0xD7EAF0, 0xBEBA94],
    "sun_radius": 11,
    "sun_altitude": 0.55,
    "sun_azimuth": 0.81,
}
