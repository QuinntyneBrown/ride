"""Okinawa's coral village, Kouri crossing and open limestone arch at Manzamo."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from okinawa_kouri import BRIDGE, crossing
from okinawa_reef import beach, heart_rocks, manzamo, tidal_site, wooded
from okinawa_village import fukugi, village
from worldkit import Painted, lin, smooth

UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def mask(d):
        return smooth(BRIDGE[0] - 250, BRIDGE[0], d) * (1 - smooth(BRIDGE[1], BRIDGE[1] + 250, d))

    def height(d):
        d = max(0, min(d, length))
        progress = d / length
        effort = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        shore = 9 + 3.8 * math.sin(d / 552) + 1.55 * math.sin(d / 182) + effort * 0.00035 + 5 * progress
        k = mask(d)
        return (
            shore * (1 - k)
            + (7.8 + 3.15 * math.sin(math.pi * max(0, min(1, (d - BRIDGE[0]) / (BRIDGE[1] - BRIDGE[0]))))) * k
        )

    def heading(d):
        return math.radians(20) * math.sin(d / 120) * math.cos(d / 720) * (1 - mask(d))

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
    b = bc.Builder("OkinawaAsphalt", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        bridge = BRIDGE[0] <= p["d"] <= BRIDGE[1]
        for a, e, z, c in (
            (-4.65, 4.65, 0.006, 0xA3A29A if bridge else 0xBCB69E),
            (-3.85, 3.85, 0.03, 0x505358),
            (-0.087, 0.087, 0.048, 0xFA981E),
            (-3.63, -3.53, 0.047, 0xF9F5E8),
            (3.53, 3.63, 0.047, 0xF9F5E8),
        ):
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
    b.build(col)


def district(d, centre, radius, fade):
    return 1 - smooth(radius, radius + fade, abs(d - centre))


def section(d):
    """Cross-section, in metres left of the road, following the headland at the cape."""
    beach = district(d, 11869, 69, 54)
    cape = district(d, 16231, 93, 48)
    thinu = district(d, 8947, 64, 42)
    ordinary = 1 - beach - cape - thinu
    coast = (
        ordinary * (29 + 4 * math.cos(d / 88) + 3 * math.sin(d / 117))
        + beach * (42 + 7 * math.cos((d - 11868) / 46))
        + cape * 20
        + thinu * 23
    )
    crest = ordinary * 10.9 + beach * 5.18 + cape * 11.08 + thinu * 6.5
    return beach, cape, thinu, coast, crest


def land(r, col, theme, bc):
    """Keep the crest tangent to the road. Straighten the distant sea floor
    beyond the reef to avoid folding back on itself on concave corners."""
    land = bc.Builder("Yanbaru hills and sand", "terrain")
    lagoon = bc.Builder("OkinawaLagoon", "terrain")
    lagoon.uvs = []
    land.colours = []
    lagoon.colours = []

    def xy(d, off, z):
        x, y, _ = r.pos(d, off)
        if abs(off) > 110:
            a, b, _ = r.pos(d)
            k = smooth(110, 245, abs(off))
            x += (a - x) * k
            y += (b + off - y) * k
        return x, y, z

    def profile(d):
        z = r.pos(d)[2] - 0.113
        beach, cape, _thinu, shore, start = section(d)
        # At low tide a broad strip of sand remains above the water. At
        # Manzamo it gives way to a thin dark ledge below the grass.
        slopes = 85 + 31 * math.sin(d / 215) + 18 * math.cos(d / 573)
        # At both abutments the land tapers to sand rather than exposing
        # the entire cross-section of the mountains above the causeway.
        near_span = min(abs(d - BRIDGE[0]), abs(d - BRIDGE[1]))
        slopes *= 0.038 + 0.962 * smooth(0, 157, near_span)
        market = district(d, 6972, 25, 22)
        start += market * 26
        shore += market * 24
        toe = (shore - 4) * (1 - beach) + 21 * beach
        toe_z = 0.74 + 0.31 * cape + market * (z - 1.04)
        c1 = 0x639A31 if cape > 0.2 else 0x78A335 if _thinu > 0.2 else 0xB9BF83
        c2 = 0x857063 if cape > 0.2 else 0xE5C593
        hill = 0x396E4D
        bands = [
            (-600, z + slopes * 1.62, hill),
            (-281, z + slopes, hill),
            (-130, z + slopes * 0.67, 0x41683B),
            (-42, z + slopes * 0.23, 0x5A8342),
            (-21, z + 0.16, 0x617F41),
            (-5.02, z, 0x7A953F),
            (4.5, z, 0x81A73D if cape + _thinu > 0.17 else 0xB1AD8D),
            (start, z, c1),
        ]
        bands.extend(
            [
                (toe, toe_z, c2),
                (shore - 1, 0.53 if cape else 0.57, c2 if cape else 0xF4E1BD),
                (shore, -0.08, 0x614C42 if cape else 0xFDF3CA),
            ]
        )
        return [(xy(d, u, v), c) for u, v, c in bands]

    def water(d, side):
        # Both sides meet underneath the girder rather than ending in a
        # vertical band of sea when the view reaches either abutment.
        bank = 0 if side < 0 or BRIDGE[0] <= d <= BRIDGE[1] else section(d)[3] - 4
        ripple = math.sin(d / 22) + 0.65 * math.cos(d / 13)
        return [
            (xy(d, side * (bank + off), 0.04), c)
            for off, c in (
                (0, 0xC0F3E3),
                (10, 0x81E6CF),
                (27 + 4 * ripple, 0x03BFBF),
                (47 + 7 * ripple, 0x029EAB),
                (72 + 4 * ripple, 0x016E81),
                (106 + 12 * ripple, 0x13B3BF),
                (179, 0x035FA8),
                (299, 0x085283),
                (1290, 0x0A4970),
            )
        ]

    def connect(b, first, last):
        for (v, w), (q, p) in zip(itertools.pairwise(first), itertools.pairwise(last), strict=True):
            pts = (v, q, p, w)
            b.quad(*(point for point, c in pts))
            for (x, y, z), c in pts:
                if b is lagoon:
                    lagoon.uvs.append((x / 40, y / 40))
                b.colours.append(lin(c))

    def close(d):
        profile_3d = profile(d)
        for ((x, y, z), c), ((u, v, h), colour) in itertools.pairwise(profile_3d):
            face = ((x, y, -1), (u, v, -1), (u, v, h), (x, y, z))
            paint = (lin(0x665E4D), lin(0x665E4D), lin(colour), lin(c))
            direction = 1 if d == BRIDGE[0] else -1
            land.quad(*face[::direction])
            land.colours.extend(paint[::direction])

    stations = sorted({r.s[-1]["d"], *BRIDGE, *(p["d"] for p in r.s[::3])})
    for d, e in itertools.pairwise(stations):
        bridge = BRIDGE[0] <= d < BRIDGE[1]
        if not bridge:
            connect(land, profile(d), profile(e))
        else:
            connect(lagoon, water(d, -1), water(e, -1))
        connect(lagoon, water(d, 1), water(e, 1))
    for d in BRIDGE:
        close(d)
    land.build(col)
    lagoon.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.113

    return None, sample


def road_edge(k, art):
    """Each length of seawall ends at a real post or a faced corner."""

    def strip(d, e, side, width, base, height, colour):
        beam(art, k.road.pos(d, side, base), k.road.pos(e, side, base), width, height, colour)

    # The glazed shelter has its own paved bay with a lower three-rail fence.
    for d in range(44, 221, 4):
        strip(d, d + 4, 7.02, 6.26, 0.046, 0.113, lin(0xC8B99B))
        strip(d, d + 4, 4.05, 0.24, 0.112, 0.124, lin(0xDDDBCD))
        if d < 88 or d >= 104:
            for z in (0.35, 0.58, 0.81):
                strip(d, d + 4, 4.42, 0.054, z, 0.062, lin(0x683F2F))
            a, h = site(k, d, 4.42)
            art.box(a(0, 0, 0.07), (0.072, 0.081, 0.84), h, lin(0x6E422B))
    for d in (80, 84, 88, 92, 96, 100, 104):
        strip(d, d + 2, 3.29, 0.138, 0.049, 0.011, lin(0xFFFFFF))

    # The continuous wall turns along the verge. Avoid scenery across the
    # landing and the two open paths to the beach.
    for d in range(-80, 17001, 16):
        if d < BRIDGE[1] and d + 16 > BRIDGE[0]:
            continue
        if any(a <= d < b for a, b in ((8816, 9056), (11712, 12064), (16112, 16384))):
            continue
        side = 10.03 if 48 <= d < 224 else 4.67
        strip(d, d + 16, side, 0.47, 0.168, 0.952, lin(0x9A9B8B))
        strip(d, d + 16, side, 0.535, 0.678, 0.114, lin(0xD6D5C9))
        a, h = site(k, d, side)
        art.box(a(0, 0, -0.38), (0.34, 0.62, 1.21), h, lin(0xB3B3A8))
        if d % 32 == 0:
            art.box(a(-0.184, -0.12, 0.53), (0.034, 0.204, 0.095), h, lin(0xFFCA00))


def margins(k, art):
    """Pandanus near the water, tall foliage on the inland face of the cut."""
    plants = pictured(k, "RyukyuPlants")

    def plant(d, off, tall, n, root):
        a, _h = site(k, d, off)
        u = n / 3
        for angle in (0.29, 1.79):
            dx = tall * 0.415 * math.cos(angle)
            dy = tall * 0.415 * math.sin(angle)
            picture(
                plants,
                (a(-dx, -dy, root), a(dx, dy, root), a(dx, dy, tall + root), a(-dx, -dy, tall + root)),
                ((u + 0.001, 0), (u + 0.332, 0), (u + 0.332, 1), (u + 0.001, 1)),
            )

    for d in range(-74, 17011, 12):
        if BRIDGE[0] - 17 < d < BRIDGE[1] + 67:
            continue
        b, c, t, _coast, _crest = section(d)
        protected = max(b, c, t) > 0
        if not protected and not (41 < d < 227 or 2620 < d < 2942) and k.rng.uniform(0, 1) < 0.51:
            plant(d, 8.52, k.rng.uniform(3.7, 7.2), k.rng.randrange(2), -0.31)
        if not any(
            abs(d - x) < 21
            for x in (
                145,
                173,
                212,
                1278,
                2710,
                2733,
                2771,
                2788,
                2816,
                2842,
                2902,
                7460,
                7491,
                10120,
                13948,
                13976,
            )
        ):
            plant(d, -k.rng.uniform(9.05, 16), k.rng.uniform(4.3, 9), k.rng.randrange(3), -0.38)
        plant(d, -24, k.rng.uniform(11, 17), k.rng.randrange(2), -0.64)
        if d % 24 == -74 % 24:
            rise = (0.038 + 0.962 * smooth(0, 157, min(abs(d - BRIDGE[0]), abs(d - BRIDGE[1])))) * (
                85 + 31 * math.sin(d / 215) + 18 * math.cos(d / 573)
            )
            plant(d + 6, -33, k.rng.uniform(11, 18), k.rng.choice([0, 1]), rise * 0.089 - 1)
            plant(d, -44, k.rng.uniform(11, 17), 1, rise * 0.208 - 1.93)
        if d % 24 == -62 % 24 and any(abs(d - x) < 205 for x in (94, 2770, 6960, 8920, 11870, 16213)):
            a, _ = site(k, d, -18)
            for n in range(4):
                fukugi(
                    art,
                    a,
                    n * 3.51,
                    -2 * k.rng.random(),
                    -0.6,
                    k.rng.uniform(5.84, 10.32),
                    k.rng.uniform(1.83, 3.41),
                )
    for d, off, r, n in (
        (85, -9.6, 7.93, 0),
        (90, -8.8, 6.48, 1),
        (102, -8.9, 8.3, 0),
        (123, -9.2, 9.15, 1),
        (129, 8, 6.25, 1),
        (153, 8, 8, 0),
        (2760, -11, 9, 1),
        (2763, -8.7, 8.88, 0),
        (2780, -17, 11, 0),
        (2798, -8, 10, 1),
        (2817, 7, 13, 0),
        (6940, 8.53, 5.47, 1),
        (6946, 8.97, 7.24, 0),
        (6951, 7.8, 7.23, 1),
        (6992, 7.8, 6.95, 0),
        (6995, 8.37, 4.63, 1),
        (8902, 5.68, 1.8, 2),
        (8906, 5.66, 1.9, 2),
        (8949, 5.94, 1.78, 2),
        (8953, 5.88, 1.95, 2),
        (8877, 5.81, 5.3, 1),
        (8975, 6.07, 5.5, 1),
        (9013, 6, 6.1, 1),
        (11770, 4.9, 8, 0),
        (11978, 6, 9.2, 0),
        (11903, 5.13, 1.73, 2),
        (11904.5, 5.23, 1.93, 2),
        (11907.1, 5.11, 1.93, 2),
        (16159, 8.61, 5.28, 2),
        (16297, 13, 4.05, 1),
    ):
        plant(d, off, r, n, -0.19 if n == 2 else -0.41)
    # Wooded points either side of Kouri. Recede into the same blue haze as
    # the banks past Ogimi, marking the individual coves at the horizon.
    skyline = Painted(k, "peaks")
    for d, off, rx, ry, rz in (
        (620, 167, 226, 72, 58),
        (6815, 222, 330, 139, 43),
        (7050, 334, 476, 161, 72),
        (6864, 236, 284, 104, 52),
        (6580, -321, 381, 217, 50),
        (9353, 250, 241, 121, 40),
        (12178, 225, 212, 131, 38),
        (16890, 613, 281, 163, 52),
    ):
        a, _ = tidal_site(k, d, off)
        wooded(skyline if 6550 < d < 7100 else art, a, rx, ry, rz)
    clouds = pictured(k, "KouriCumulus")
    for d in (190, 2900, 5710, 9090, 12010, 16340):
        for side in (-1, 1):
            a, _h = site(k, d + 380, side * 420)
            picture(
                clouds,
                (
                    a(-340, side * 105, 38),
                    a(340, -side * 105, 38),
                    a(340, -side * 105, 146),
                    a(-340, side * 105, 146),
                ),
                UV,
            )


def scenery(k):
    art = Painted(k)
    signs = pictured(k, "OkinawaSigns")
    road_edge(k, art)
    village(k, art, signs)
    crossing(k, art, signs)
    heart_rocks(k, art)
    beach(k, art)
    manzamo(k, art)
    margins(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.85,
    "land": {"mid": 0x849E6C},
    "sky": [0xE7F1E7, 0xC8EAF0, 0x94D6EF, 0x5EB5EA, 0x378FE0],
    "haze": 0xAFDFEB,
    "light": [0xFFF3D4, 2.15],
    "fill": [0xDEEBE4, 0xB5C5A9],
    "sun_radius": 10,
    "sun_altitude": 0.66,
    "sun_azimuth": 0.76,
}
