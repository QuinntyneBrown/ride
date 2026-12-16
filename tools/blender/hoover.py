"""Old US 93 descends to the curved crest; the road then follows the reservoir."""

import math
from itertools import pairwise

import hoover_scenery as canyon
from worldkit import Painted, lin

LENGTH = 13175
CREST = (4700, 5080)
LAKE = 342
RIVER = 172
PROFILE = (
    (0, 478),
    (650, 461),
    (1650, 431),
    (2310, 419),
    (3440, 393),
    (4310, 377),
    (4660, 373),
    (5110, 373),
    (5920, 389),
    (6810, 398),
    (7610, 386),
    (8710, 401),
    (9830, 391),
    (10630, 401),
    (11800, 405),
    (13175, 416),
)


def elevation(d):
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def ease(v):
    v = max(0, min(1, v))
    return v * v * (3 - 2 * v)


def direction(d):
    if d < CREST[0]:
        approach = 0.38 * math.sin(d / 224) + 0.24 * math.sin(d / 102)
        for centre, sign in ((690, 1), (1490, -1), (2380, 1), (3230, -1)):
            approach += 1.26 * sign * math.exp(-(((d - centre) / 114) ** 2))
        # The bypass arch is first seen from the west, looking downstream across its side.
        approach += 0.84 * math.exp(-(((d - 4345) / 128) ** 2))
        blend = ease((d - 4520) / 180)
        return approach * (1 - blend) + 0.69 * blend
    if d <= CREST[1]:
        return 0.69 - 1.38 * (d - CREST[0]) / (CREST[1] - CREST[0])
    shore = -0.21 + 0.46 * math.sin((d - 5150) / 490) + 0.25 * math.sin((d - 5060) / 158)
    blend = ease((d - CREST[1]) / 240)
    return -0.69 * (1 - blend) + shore * blend


points = [(-150.0, 0.0)]
for d in range(-149, LENGTH + 401):
    x, y = points[-1]
    a = direction(d - 0.5)
    points.append((x + math.cos(a), y + math.sin(a)))


def pos(d, off=0):
    i = max(0, min(len(points) - 2, math.floor(d) + 150))
    t = d + 150 - i
    x, y = points[i]
    u, v = points[i + 1]
    a = direction(d)
    return x + (u - x) * t - off * math.sin(a), y + (v - y) * t + off * math.cos(a)


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    rows = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = pos(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": direction(d),
                "k": direction(d + 0.5) - direction(d - 0.5),
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    return rows, stages, LENGTH, sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH, 0


def road(r, st, length, col, bc):
    paving = bc.Builder("Road", "asphalt")
    yellow = bc.Builder("CentreLine", "yellow")
    white = bc.Builder("EdgeLines", "paint")
    for i in range(len(r.s) - 1):

        def stripe(batch, lft, rgt, z, i=i):
            batch.quad(r.at(i, lft, z), r.at(i, rgt, z), r.at(i + 1, rgt, z), r.at(i + 1, lft, z))

        stripe(paving, 4.65, -4.65, 0.015)
        for u in (-0.13, 0.13):
            stripe(yellow, u + 0.065, u - 0.065, 0.028)
        for u in (-4.29, 4.29):
            stripe(white, u + 0.06, u - 0.06, 0.028)
    for b in (paving, yellow, white):
        b.build(col)


def surface(batch, vertices, tone):
    base = lin(tone)
    if batch.name == "BlackCanyon":
        from mathutils import Vector

        a, b, c = (Vector(p) for p in vertices[:3])
        n = (b - a).cross(c - a).normalized()
        if n.z < 0:
            n = -n
        light = 0.66 + 0.38 * max(0, n.x * -0.46 + n.y * 0.55 + n.z * 0.70)
        base = tuple(v * light for v in base[:3]) + (1.0,)
    batch.quad(*vertices)
    batch.colours.extend([base] * 4)


def land(r, col, theme, bc):
    from mathutils.bvhtree import BVHTree

    rock = bc.Builder("BlackCanyon", "terrain")
    rock.colours = []
    water = bc.Builder("MeadWater", "sea")
    water.colours = []

    def side(d, sign):
        z = elevation(d)

        def at(width, h):
            # Keep the first shelf perpendicular to the highway. Turning a
            # 400 m cross section around a tight bend folds it over the road.
            x, y = pos(d, sign * min(41, width))
            return (x, y + sign * max(0, width - 41), h)

        if 4696 <= d <= 5080:
            bottom = RIVER if sign == 1 else LAKE
            return [
                at(4.55, z - 0.08),
                at(7, z - 0.08),
                at(7.5, z - 1),
                at(8, z - 2),
                at(8.4, z - 5),
                at(10, bottom),
                at(15, bottom - 1),
                at(25, bottom - 3),
                at(33, bottom - 5),
            ]
        if sign == -1 and d > 5080:
            return [
                at(4.55, z - 0.09),
                at(6.5, z - 0.34),
                at(10, z - 2),
                at(18, z - 7),
                at(32, 361 + 3 * math.sin(d / 91)),
                at(40, 354),
                at(50, LAKE + 2),
                at(57, LAKE - 1),
                at(65, LAKE - 5),
            ]
        if sign == 1 and 92 <= d <= 152:
            return [
                at(w, z + h)
                for w, h in (
                    (4.55, -0.08),
                    (6.4, -0.27),
                    (10, -0.24),
                    (17, -0.16),
                    (23, 1.92),
                    (33, 8.42),
                    (57, 46),
                    (94, 65),
                    (390, 82),
                )
            ]
        if sign == 1 and 4070 < d < 4696:
            opening = ease((d - 4070) / 170)
            return [
                at(width, z + height * opening - 0.08)
                for width, height in (
                    (4.55, 0),
                    (6.4, -0.4),
                    (10, -2),
                    (18, -7),
                    (35, -21),
                    (65, -46),
                    (115, -97),
                    (214, -164),
                    (420, -219),
                )
            ]
        if sign == 1 and 5080 < d <= 5170:
            # Cut into the hillside for the plaza. The lifted terrazzo and
            # the entrance step sit above this level, even at the uphill edge.
            return [
                at(w, z + h)
                for w, h in (
                    (4.55, -0.08),
                    (6.5, -0.32),
                    (13, -0.39),
                    (22, -0.51),
                    (29, -0.23),
                    (41, 1.2),
                    (66, 5),
                    (130, 14),
                    (282, 19),
                )
            ]
        relief = 7 * math.sin(d / 43) + 11 * math.sin(d / 131)
        cut = (1 if sign == 1 else 0.64) * max(0.18, 0.58 + 0.42 * math.sin(d / 200 + sign * 0.7))
        if sign == -1:
            cut *= 1 - 0.94 * ease((d - 2135) / 129) * ease((2512 - d) / 117)
        fissure = (
            math.sin(d * 0.041 + sign) * 0.50 + math.sin(d * 0.089 + 3 * sign) * 0.32 + math.sin(d * 0.172) * 0.18
        )
        closeness = 1 - ease(max(CREST[0] - d, d - CREST[1], 0) / 240)
        row = [
            at(4.55, z - 0.08),
            at(6.4, z - 0.31),
            at(10 + 1.3 * fissure, z + 0.4),
            at(17 + 3.7 * fissure, z + (5 + 4 * fissure) * cut),
            at(25 + 7 * fissure, z + (20 + 10 * fissure) * cut),
            at(44 + 9 * fissure, z + (39 + relief + 10 * fissure) * cut - 60 * closeness),
            at(103 + 14 * fissure, z + (68 + 1.8 * relief + 18 * fissure) * cut - 160 * closeness),
            at(180 + 18 * fissure, z + (88 + 2 * relief + 23 * fissure) * cut - 225 * closeness),
            at(390, z + (104 + 27 * math.cos(d / 68) + 15 * fissure) * cut - 224 * closeness),
        ]
        if sign == 1 and 5170 < d < 5264:
            # Continue the flat apron gradually into the rubble fan behind
            # the memorial. A jump to the full section makes a sheer wall.
            t = ease((d - 5170) / 94)
            apron = (-0.08, -0.32, -0.39, -0.51, -0.23, 1.2, 5, 14, 19)
            return [(x, y, (z + a) * (1 - t) + h * t) for (x, y, h), a in zip(row, apron)]
        return row

    def mesa(d, west, east, i, t):
        """Cross the far ridge in shorter runs above the Nevada plaza."""
        x, y, z = (a + t * (b - a) for a, b in zip(west, east))
        u = i + t
        # A single 210 m edge here used to cut a ruler-straight line across
        # the skyline above the clocks. Each gully crosses several faces.
        fold = (
            8 * math.sin(d * 0.038 + u * 8.4)
            + 4 * math.sin(d * 0.101 + u * 15.2)
            + 3 * math.cos(u * 24.7 - d * 0.14)
        )
        gain = ease((d - 5184) / 80) * ease((5856 - d) / 228) * ease(u - 5)
        z += gain * (fold - 17 + 9 * math.cos(d * 0.019 + u * 4.27))
        return x, y, z

    tones = (0xBB9F7C, 0xC09870, 0xAC7050, 0x84563D, 0x574138, 0x734538, 0x835045, 0x7F625A)
    for sign in (-1, 1):
        previous = None
        for d in range(-88, LENGTH + 205, 8):
            row = side(d, sign)
            if previous:
                for i, tone in enumerate(tones):
                    if sign == -1 and d > 5080 and i >= 5:
                        tone = 0xDFD6BE
                    if sign == 1 and i >= 5 and 5184 < d <= 5856:
                        pieces = (4, 7, 15)[i - 5]
                        for j in range(pieces):
                            near = j / pieces
                            far = (j + 1) / pieces
                            surface(
                                rock,
                                (
                                    mesa(d - 8, previous[i], previous[i + 1], i, near),
                                    mesa(d, row[i], row[i + 1], i, near),
                                    mesa(d, row[i], row[i + 1], i, far),
                                    mesa(d - 8, previous[i], previous[i + 1], i, far),
                                ),
                                tone,
                            )
                    else:
                        surface(rock, (previous[i], row[i], row[i + 1], previous[i + 1]), tone)
            previous = row

    previous = None
    for d in range(4650, LENGTH + 210, 10):
        x, y = pos(d, -10)
        row = [(x, y, LAKE - 0.04), (x, y - 350, LAKE - 0.04), (x, y - 2100, LAKE - 0.04)]
        if previous:
            for i in (0, 1):
                surface(water, (previous[i], row[i], row[i + 1], previous[i + 1]), (0x1D667B, 0x205477)[i])
        previous = row

    cx, cy = pos(4890)
    # A narrow, slate-blue Colorado passes between two walls of broken breccia.
    # Beyond the bridge the channel turns west below the rider's overlook.
    for sign in (-1, 1):
        previous = None
        for y in range(0, 1370, 9):
            bend = ease((y - 338) / 475)
            centre = cx + 16 * math.sin(y / 93) + y * 0.10 - 629 * bend
            foot = 31 + 9 * math.sin(y / 101) + 32 * bend
            rim = 155 + 0.09 * y + 22 * math.sin(y / 81)
            heights = (0, 1, 10, 34, 77, 126, 188, 227, 253, 271, 287)
            row = []
            for j, (width, h) in enumerate(
                zip(
                    (
                        0,
                        foot,
                        foot + 11,
                        foot + 25,
                        foot + 47,
                        rim * 0.77,
                        rim,
                        rim + 47,
                        rim + 95,
                        rim + 201,
                        rim + 551,
                    ),
                    heights,
                )
            ):
                irregular = math.sin(y / 29 + j) * 5 + math.sin(y / 11 + j * 0.5) * 2.6
                # A low near bank opens a view through the arch. Fade the
                # far rim down to a saddle where the river turns away.
                if sign == -1:
                    h *= 1 - 0.668 * ease((702 - y) / 292)
                else:
                    h *= 1 - 0.417 * ease((j - 4) / 4) * (1 - ease(y / 197))
                    dip = 0.34 + 0.07 * math.sin(y / 61) + 0.022 * math.sin(y / 17 + j * 0.8)
                    h *= 1 - dip * ease((y - 336) / 215)
                row.append(
                    (
                        centre + sign * (width + (irregular if j > 1 else 0)),
                        cy + y,
                        RIVER + h + (irregular * 1.3 if j > 2 else 0),
                    )
                )
            if previous:
                for j, c in enumerate(
                    (
                        0x275565,
                        0x9B8B75,
                        0x796454,
                        0x684B3F,
                        0x503530,
                        0x5A4136,
                        0x96543D,
                        0x815149,
                        0x71463C,
                        0x553D34,
                    )
                ):
                    surface(water if j == 0 else rock, (previous[j], row[j], row[j + 1], previous[j + 1]), c)
            previous = row
    # Fill the valley floor well below the road cuts and the channel.
    for u in range(-1360, 1340, 80):
        surface(
            rock,
            (
                (cx + u, cy - 125, RIVER - 3),
                (cx + u + 80, cy - 125, RIVER - 3),
                (cx + u + 80, cy + 1400, RIVER - 3),
                (cx + u, cy + 1400, RIVER - 3),
            ),
            0x614539,
        )

    # The strand line stays level as the distant bluffs recede. A dark, nearly
    # horizontal basalt cap tops the rose slopes of Fortification Hill.
    previous = None
    for d in range(4550, LENGTH + 601, 24):
        x, y = pos(d, -95)
        y -= 450 + 130 * math.sin(d / 770) + 69 * math.sin(d / 267)
        spur = 47 * math.sin(d / 61) + 28 * math.cos(d / 26) + 17 * math.sin(d * 0.29)
        y += spur
        cap = ease((d - 10510) / 233) * ease((11465 - d) / 250)
        top = (142 + 45 * math.sin(d / 183) + 24 * math.sin(d / 41)) * (1 - cap) + cap * (
            263 + 2.8 * math.sin(d / 43)
        )
        row = [
            (x, y - o + drift * spur, LAKE + h)
            for o, drift, h in (
                (0, 0, -2),
                (13, 0, 6),
                (32, 0, 17),
                (48, 0, 27),
                (67, 0, 32),
                (108, -0.22, 53 + 10 * math.sin(d / 42)),
                (178, -0.35, 69 + 11 * math.cos(d / 29)),
                (272, -0.51, 71 + 0.24 * top + 0.28 * spur),
                (411, -0.86, top - 16),
                (424, -0.84, top),
                (705, -0.78, top - 8),
            )
        ]
        if previous:
            for j, c in enumerate(
                (
                    0x9AB5AC,
                    0xE8E1C8,
                    0xF6EEDA,
                    0xDDCDB3,
                    0x805041,
                    0xAB6957,
                    0x965043,
                    0x855057,
                    0x332737 if cap > 0.02 else 0x66433F,
                    0x755158,
                )
            ):
                surface(rock, (previous[j], row[j], row[j + 1], previous[j + 1]), c)
        previous = row
    for y in range(1140, 3320, 40):
        for x in range(-1550, 1460, 60):

            def ridge(u, v):
                height = 184 + 98 * math.sin(u / 435 + v / 590) + 57 * math.cos(u / 152 - v / 260)
                return (cx + u, cy + v, RIVER + height * 0.5 + (v - 1140) * 0.09)

            surface(rock, (ridge(x, y), ridge(x + 60, y), ridge(x + 60, y + 40), ridge(x, y + 40)), 0x83685C)
    # Height queries for shrubs, retaining walls and power towers use the
    # actual triangulated slope. The nearest road sample can be 100 m above it.
    ground = BVHTree.FromPolygons(rock.verts, rock.faces)

    def height_at(x, y):
        hit = ground.ray_cast((x, y, 1000), (0, 0, -1))[0]
        return hit.z if hit is not None else RIVER - 3

    for b in (rock, water):
        b.build(col)
    return None, height_at


def dam_structures(k, art, rock):
    concrete = lin(0xDDCCB1)
    shadow = lin(0xAE9678)
    face = Painted(k, "whitewash")
    face.b.name = "DamFace"
    face.b.uvs = []

    def panel(batch, pts, c, uv):
        batch.face(pts, (c,) * 4)
        batch.b.uvs.extend(uv)

    # Buttressed curved face thickens at the foot. Individual poured lifts
    # step back from the Colorado-side toe towards the crest.
    for d in range(4700, 5080, 5):
        for j in range(20):
            a = j / 20
            b = (j + 1) / 20

            def side(s, t):
                return (*pos(s, 7.5 + 43 * (1 - t) ** 1.55), RIVER + 201 * t)

            panel(
                face,
                (side(d, a), side(d + 5, a), side(d + 5, b), side(d, b)),
                concrete,
                [(d / 14, a * 14), ((d + 5) / 14, a * 14), ((d + 5) / 14, b * 14), (d / 14, b * 14)],
            )
    signs = Painted(k, "neon-pink")
    signs.b.name = "DamClocks"
    signs.b.uvs = []
    canyon.welcome(k, art, signs, pos, direction, elevation)
    canyon.bypass(k, rock, pos(4890))
    canyon.sidewalk(art, signs, pos, direction, elevation)
    canyon.intakes(k, art, signs, pos)
    canyon.elevators(art, pos, direction)
    canyon.memorial(k, art, pos, elevation, direction)
    canyon.power_lines(k, art, pos)
    # Lower powerhouse roofs on either side of the tailrace.
    for side in (-1, 1):
        d = 4890 + side * 104
        x, y = pos(d, 54)
        art.box((x, y, RIVER - 1), (89, 27, 21), 0, shadow)
        for j in range(9):
            art.box((x - 40 + 10 * j, y, RIVER + 20), (7, 20, 0.8), 0, concrete)


def sky_and_haze(k):
    # Deep landscape card, behind the parallax of the canyon and the far shoreline.
    basin = Painted(k, "sail")
    basin.b.name = "BoulderBasin"
    basin.b.uvs = []
    cx, cy = pos(6500)
    for j in range(20):
        a = j * math.tau / 20
        b = (j + 1) * math.tau / 20

        def far(t, z):
            return (cx + 7700 * math.cos(t), cy + 7700 * math.sin(t), z)

        art_colour = lin(0xFFFFFF)
        basin.face((far(a, -540), far(b, -540), far(b, 2240), far(a, 2240)), (art_colour,) * 4)
        left = (j % 5) / 5
        right = left + 0.2
        if j // 5 % 2:
            left, right = 1 - left, 1 - right
        basin.b.uvs.extend([(left, 0), (right, 0), (right, 1), (left, 1)])
    haze = Painted(k, "neon-violet")
    haze.b.name = "RoadShimmer"
    for d in range(5600, LENGTH, 96):
        for u in (-3, 0, 3):
            pts = [
                (*pos(d + t, v), elevation(d + t) + h)
                for t, v, h in ((0, u - 1.28, 0.055), (0, u + 1.28, 0.055), (9, u + 1.2, 0.09), (9, u - 1.2, 0.09))
            ]
            haze.face(pts, (lin(0xC5C6BF),) * 4)


def scenery(k):
    art = Painted(k)
    rock = Painted(k, "sail-pink")
    rock.b.name = "CanyonCrags"
    dam_structures(k, art, rock)
    canyon.shoreline(k, art, rock, pos)
    canyon.scrub(k, art, rock, pos, direction, elevation)
    canyon.masonry(k, art, pos, direction, elevation)
    # Sightseers lean on the shaded side of the parapet. Leave the lake-side
    # path clear for the visitor who walks to the Nevada clock.
    for d in (4742, 4743, 4775, 4866, 4882, 4883, 4948, 4949, 4996, 5001, 5022, 5023):
        x, y = pos(d, 6.29)
        z = elevation(d) + 0.195
        top = lin(k.rng.choice((0x995336, 0x315B74, 0xC07931, 0xDED3C1, 0x247373)))
        skin = lin(k.rng.choice((0x78482E, 0xCC8C67, 0xA56A4E)))
        for side in (-0.12, 0.12):
            art.tube((x + side, y, z), 0.066, 0.091, 0.83, lin(0x374036), lin(0x515665), 6)
            canyon.beam(art, (x + side * 1.63, y, z + 1.28), (*pos(d + side * 2, 6.84), z + 1.107), 0.066, skin)
        art.tube((x, y, z + 0.82), 0.179, 0.229, 0.539, top, top, 8, top)
        art.tube((x, y, z + 1.36), 0.141, 0.148, 0.261, skin, skin, 8, skin)
        art.tube((x, y, z + 1.57), 0.191, 0.132, 0.104, top, top, 9, top)
    sky_and_haze(k)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road,
    "land": {"mid": 0xA87C60},
    "terrain": {"sea": False},
    "haze": 0xCBD2D8,
    "sky": [0xCCD8DF, 0x90B8D7, 0x669DC6, 0x4384BA, 0x3268A5],
    "light": [0xFFF0CF, 1.85],
    "fill": [0xC3D7E4, 0xAA825D],
    "sun_altitude": 0.96,
    "sun_azimuth": 2.46,
    "palette": {"asphalt": 0x494C4E, "yellow": 0xF8BD41, "paint": 0xDFDCCD},
}
