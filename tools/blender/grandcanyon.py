"""Desert View Drive with fixed tributaries, temples and the eastern rim below the rider."""

import math
from itertools import pairwise

from grandcanyon_scenery import overlooks
from worldkit import Painted, lin

LENGTH = 13425
PROFILE = (
    (0, 2160),
    (1050, 2194),
    (2050, 2220),
    (3210, 2180),
    (4480, 2198),
    (5980, 2230),
    (7110, 2242),
    (7290, 2229),
    (8580, 2208),
    (10160, 2251),
    (11580, 2234),
    (13425, 2240),
)
POINTS = (2050, 4480, 7220, 10160, 13240)


def elevation(d):
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def direction(d):
    yaw = 0.22 * math.sin(d / 184) + 0.17 * math.sin(d / 77)
    for point in POINTS:
        dx = d - point
        if -420 < dx < 390:
            yaw += 0.72 * math.exp(-(((dx + 59) / 157) ** 2)) - 0.69 * math.exp(-(((dx - 136) / 96) ** 2))
    for point in POINTS:
        dx = d - point
        if -175 < dx < 160:
            blend = min(1, (dx + 175) / 112, (160 - dx) / 110)
            if point == 13240:
                angle = 0.53 - 0.44 * min(1, max(0, (dx - 19) / 62))
            else:
                angle = 1.09 - 0.97 * min(1, max(0, (dx - 30) / 105))
            weight = max(0, blend)
            yaw = yaw * (1 - weight) + angle * weight
    return yaw


path = [(-150.0, 0.0)]
for d in range(-149, LENGTH + 501):
    x, y = path[-1]
    h = direction(d - 0.5)
    path.append((x + math.cos(h), y + math.sin(h)))


def pos(d, off=0):
    j = max(0, min(len(path) - 2, math.floor(d) + 150))
    f = d + 150 - j
    x, y = path[j]
    a, b = path[j + 1]
    h = direction(d)
    return x + (a - x) * f - off * math.sin(h), y + (b - y) * f + off * math.cos(h)


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    samples = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = pos(d)
        h = direction(d)
        samples.append(
            {
                "x": x,
                "y": y,
                "z": elevation(d),
                "h": h,
                "k": (direction(d + 1) - direction(d - 1)) / 2,
                "d": d,
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    return samples, stages, LENGTH, sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH, 0


def rim(d):
    near = min(abs(d - point) for point in POINTS)
    if abs(d - 7220) < 145:
        near_lipan = abs(d - 7220)
        return 5.2 + 0.09 * max(0, near_lipan - 44) + 0.90 * max(0, near_lipan - 106)
    return 10.85 + min(135, near * 0.33) * (1 + 0.23 * math.sin(d / 89))


def land(road, col, theme, bc):
    apron = bc.Builder("Forest floor and Kaibab rim", "terrain")
    apron.colours = []
    strata = bc.Builder("CanyonStrata", "terrain")
    strata.colours = []
    strata.uvs = []
    far = bc.Builder("FarRim", "terrain")
    far.colours = []
    far.uvs = []
    temple = bc.Builder("GrandviewTemple", "terrain")
    temple.colours = []
    temple.uvs = []
    water = bc.Builder("Colorado River", "terrain")
    water.colours = []
    bend = bc.Builder("ColoradoBend", "terrain")
    bend.colours = []
    lipan_x, _ = pos(7220)
    axis = direction(7227) + 0.255
    target_x = lipan_x + 7620 * math.cos(axis)

    def width_factor(x):
        # A long oblique meander at the mouth of the tributary can be read in silhouette
        # against its gravel bars from the rim, high above the bedrock.
        plateau = math.exp(-((max(0, lipan_x - x, x - target_x - 550) / 740) ** 2))
        outer = 1.62 * math.exp(-(((x - 7590) / 415) ** 2))
        spit = 0.78 * math.exp(-(((x - 8210) / 330) ** 2))
        inner = 0.71 * math.exp(-(((x - 8840) / 280) ** 2))
        return 1 + plateau * (5.72 + 2.18 * math.sin((x - target_x) / 510) + outer - spit + inner)

    palette = (0xF5DCAB, 0xBC7848, 0xF0B579, 0xC56037, 0x752F26, 0xCD794E, 0xA4482B, 0xF6AF72, 0x80443D)

    def face(batch, pts, tone, uv=False):
        batch.quad(*pts)
        batch.colours.extend([lin(tone)] * 4)
        if uv:
            batch.uvs.extend([((x + 0.38 * y) / 39, z / 34) for x, y, z in pts])

    def shore(d):
        x, y = pos(d, rim(d))
        return x, y, elevation(d) - 0.22

    def terraces(d):
        x, y, z = shore(d)
        cut = math.exp(-(((d - 7760) / 858) ** 2))
        ravine = 65 * math.sin(d / 211) + 37 * math.sin(d / 77) + 18 * math.sin(d / 32)
        rings = []
        for i, (off, depth) in enumerate(
            (
                (0, 0),
                (2, 3),
                (3, 13),
                (16, 15),
                (24, 32),
                (48, 38),
                (57, 76),
                (101, 81),
                (130, 108),
                (165, 118),
                (183, 178),
                (226, 184),
                (260, 216),
                (320, 225),
                (362, 287),
                (409, 297),
                (510, 388),
                (553, 393),
                (620, 450),
                (715, 470),
            )
        ):
            f = min(1, off / 460)
            # Across from Lipan, the tributary eats into the near shelves.
            run = off + f * ravine
            length = run * (1 + (width_factor(x) - 1) * (1 - 0.71 * cut * (1 - min(1, off / 715) ** 2)))
            rings.append(
                (
                    x + 0.24 * off * math.sin(d / 275 + i * 0.09),
                    y + length,
                    z - depth + f * 11 * math.sin(d / 144) - cut * min(90, depth * 0.61),
                )
            )
        return rings

    # Build the road shoulders and the overlook plazas against one terrain
    # surface. Query its triangles when planting trees and laying boulders.
    from mathutils.bvhtree import BVHTree

    def apronrow(d):
        pts = []
        for v in (-575, -290, -130, -64, -46, -32, -24, -14, -11, -5.35, -4.4, 0, 5, (rim(d) + 5) / 2, rim(d)):
            x, y = pos(d, v)
            base = elevation(d) - 0.23
            lift = min(1, max(0, (-v - 7) / 35))
            rate = max(0, min(1, (abs(d - 96) - 44) / 36, (abs(d - 10162) - 57) / 30, (abs(d - 13259) - 49) / 81))
            z = base + rate * lift * (6 + 4 * math.sin(x * 0.009) + 2.7 * math.sin(y * 0.025))
            if -46 <= v <= -5.35 and abs(d - 10163) < 42:
                z = 2250.43
            pts.append((x, y, z))
        return pts

    a = apronrow(-100)
    prev = terraces(-100)
    for d in range(-90, LENGTH + 150, 10):
        b = apronrow(d)
        for i in range(len(a) - 1):
            face(apron, (a[i], b[i], b[i + 1], a[i + 1]), 0xDEB584 if i > 10 else 0x8E7656 if i < 7 else 0xAD8966)
        a = b
        if d % 20:
            continue
        nxt = terraces(d)
        for i in range(len(prev) - 1):
            tone = palette[min(8, i // 2)]
            face(strata, (prev[i], nxt[i], nxt[i + 1], prev[i + 1]), tone, True)
        prev = nxt

    # The opposite rim and the river stay in world coordinates even where the road bends inland.
    def distant(d, j):
        x, y, z = shore(min(d, LENGTH))
        # The opposite rim continues east beyond the last bend at Desert View.
        x += max(0, d - LENGTH)
        z += 27 * math.sin(d / 33) + 11 * math.sin(d / 11)
        depth = (1220, 1180, 1150, 1060, 1010, 910, 820, 770, 680, 630, 510, 460, 340, 275, 150, 80, -35, -150)[j]
        off = (
            735,
            905,
            999,
            1125,
            1168,
            1270,
            1350,
            1365,
            1450,
            1500,
            1540,
            1660,
            1780,
            1860,
            1920,
            2040,
            2180,
            2295,
        )[j]
        return (
            x,
            y + (off + 124 * math.sin(d / 398) + 57 * math.sin(d / 147)) * width_factor(x),
            z - depth * 0.66 + 75 * math.sin(d / 488) + 34 * math.sin(d / 160) + 398 * (j / 17) ** 2,
        )

    last = [distant(-95, j) for j in range(18)]
    for d in range(-64, LENGTH + 6130, 32):
        nxt = [distant(d, j) for j in range(18)]
        for j in range(17):
            pts = (last[j], nxt[j], nxt[j + 1], last[j + 1])
            face(far, pts, 0xFFFFFF)
            far.uvs.extend(
                [
                    (d / 3250, 1 - j / 17),
                    ((d + 32) / 3250, 1 - j / 17),
                    ((d + 32) / 3250, 1 - (j + 1) / 17),
                    (d / 3250, 1 - (j + 1) / 17),
                ]
            )
        last = nxt

    # A low bench underneath the tributaries closes the gaps between
    # switchbacks where a deeply incised shelf doubles back on itself.
    def bench(x, y):
        return x, y, 1490 + 67 * math.sin(y / 677) + 98 * math.cos(x / 397 - y / 532)

    for y in range(0, 14000, 310):
        for x in range(-2400, 19200, 271):
            face(
                strata,
                (bench(x, y), bench(x + 271, y), bench(x + 271, y + 310), bench(x, y + 310)),
                0x86462C,
                True,
            )

    last = None
    prev_near = prev_far = None
    for d in range(-96, LENGTH + 150, 16):
        x, y, z = shore(d)
        scale = width_factor(x)
        centre = y + (828 + 49 * math.sin(d / 267) + 17 * math.sin(d / 78)) * scale
        level = 1755.0 - d * 0.0007
        # Silt flats, a gravel fan at Unkar and white ribbons of broken
        # water. Opposing bends turn the near bank toward the rider's eye.
        channel = 142 + 27 * math.sin(d / 107) + 11 * math.cos(d / 31)
        flats = 93 + 23 * math.sin(d / 178) ** 2
        spit = 146 * math.exp(-(((x - 8170) / 165) ** 2))
        foam = math.exp(-(((x - 8640) / 58) ** 2))
        tooth = 0.041 * math.sin(0.686 * d)
        offsets = (
            (-channel - flats - spit - 171, 8),
            (-channel - flats - spit, 3),
            (-channel - 31, 0.5),
            (-channel, 0),
            (-channel * 0.824, 0),
            (-channel * 0.57, 0),
            (channel * (0.16 + tooth), 0),
            (channel * (0.29 + tooth), 0),
            (channel * 0.648, 0),
            (channel * 0.927, 0),
            (channel, 0),
            (channel + 29, 1),
            (channel + flats, 4),
            (channel + flats + 195, 9),
        )
        row = [(x, centre + offset, level + up) for offset, up in offsets]
        near = terraces(d)[-1]
        outer = distant(d, 0)
        if last:
            # Connect each gravel fan to the nearest terrace and the foot
            # of the opposite wall. These banks continue beyond the bend.
            face(strata, (prev_near, near, row[0], last[0]), 0x974631, True)
            face(strata, (last[-1], row[-1], outer, prev_far), 0xB8704D, True)
            colours = [
                0x79402D,
                0xAB6744,
                0xF3C880,
                0x469570,
                0x16847B,
                0x196F75,
                0x318886,
                0x277D7C,
                0x4C9B7A,
                0x73AC88,
                0xFFE193,
                0xC88F51,
                0x8E4731,
            ]
            for j, tone in enumerate(colours):
                if j in (4, 6, 8) and (foam > 0.31 or foam > 0.061 and math.sin(j * 0.8 + d * 0.36) > 0):
                    tone = 0xDFE4D2 if math.sin(d * 0.421 + 3 * j) > 0.16 else 0x8FCEB8
                pts = (last[j], row[j], row[j + 1], last[j + 1])
                if target_x - 1090 < x < target_x + 945:
                    face(bend, pts, tone)
                elif 3 <= j <= 9:
                    face(water, pts, tone)
                else:
                    face(strata, pts, tone, True)
        prev_near, prev_far, last = near, outer, row
    # Eroded isolated temples. Their scalloped outlines change at each ledge.
    cliff_tones = [
        lin(t)
        for t in (
            0x633E29,
            0xAC5533,
            0x7F3628,
            0xE49C6B,
            0x8F3927,
            0xBA5832,
            0x763223,
            0xAC532B,
            0xD37B40,
            0x994B31,
            0xDB9359,
            0xF5CF87,
        )
    ]
    for d, off, radius, top in (
        (1730, 620, 156, -28),
        (2440, 478, 116, 15),
        (4620, 550, 172, 49),
        (4960, 910, 155, 75),
        (7380, 580, 132, 36),
        (7950, 790, 213, 56),
        (10190, 605, 174, 69),
        (11210, 810, 146, 38),
        (13380, 590, 165, 58),
    ):
        x, y, z = shore(d)
        y += off
        last = None
        foreground = {
            2440: (2050, 595, 55),
            4620: (4480, 675, -82),
            7380: (7220, 625, 445),
            10190: (10160, 710, 44),
            13380: (13240, 610, 94),
        }
        peak = foreground.get(d)
        batch = temple if d == 2440 else strata
        if peak:
            station, forward, across = peak
            u, v = pos(station)
            h = direction(station + 9)
            x = u + forward * math.cos(h) - across * math.sin(h)
            y = v + forward * math.sin(h) + across * math.cos(h)
            z = elevation(station)
            top, spread = {
                2440: (73, 0.71),
                4620: (34, 0.52),
                7380: (44, 0.53),
                10190: (61, 0.49),
                13380: (30, 0.57),
            }[d]
            radius *= spread

        # Wind and water undercut the red beds. Preserve sharp shoulders
        # between the darker steep flanks and the pale flat cap rock.
        lean = 0.41 * math.cos(d)
        shoulder = 0.53 * math.sin(d * 0.03)
        crown = 0.7 + 0.31 * math.sin(d * 0.005)

        for i, (factor, level) in enumerate(
            (
                (2.05, -485),
                (1.73, -379),
                (1.59, -362),
                (1.35, -275),
                (1.31, -260),
                (1.07, -164),
                (0.81, -159),
                (0.69, -91),
                (0.87, -86),
                (0.76, -64),
                (0.45 * crown, -36),
                (0.43 * crown, -5),
                (0.37 * crown, 0),
            )
        ):
            ring = []
            for k in range(74):
                a = k * math.tau / 74
                radial_scale = 1 + 0.21 * math.sin(3 * a + 0.9 * d) + 0.16 * math.sin(7 * a + d * 0.1)
                shelf = min(1, max(0, (level + 150) / 150))
                runoff = 0.145 * math.sin(a * 15 + d) + 0.084 * math.sin(27 * a + d)
                radial_scale += runoff + shelf * 0.208 * math.sin(5 * a + d)
                r = (
                    radius
                    * factor
                    * (radial_scale + 0.047 * math.sin(17 * a) + 0.025 * math.sin(29 * a + 0.24 * i))
                )
                ring.append(
                    (
                        x + (1.35 + lean) * r * math.cos(a) + radius * shelf * lean,
                        y + (0.93 - lean * 0.69) * r * math.sin(a) + radius * shelf * shoulder,
                        z
                        + top
                        + level
                        + 5 * math.sin(3 * a + d)
                        + 3.2 * math.sin(11 * a + 0.23 * i)
                        + shelf * 18 * math.sin(2 * a + d * 0.012),
                    )
                )
            if last:
                for k in range(74):
                    n = (k + 1) % 74
                    gain = 0.83 + 0.329 * math.sin(6.2 * k + d * 0.9) + 0.212 * math.sin(1.27 * k + d + 0.062 * i)
                    if math.sin(0.719 * k + 0.04 * i + d) > 0.878:
                        gain *= 0.55
                    tone = tuple(gain * v for v in cliff_tones[i - 1][:3]) + (1.0,)
                    pts = (last[k], last[n], ring[n], ring[k])
                    batch.quad(*pts)
                    batch.colours.extend([tone] * 4)
                    batch.uvs.extend([((u + v * 0.43) / 61, w / 43) for u, v, w in pts])
            last = ring
        for k in range(1, 73):
            points = (last[0], last[k], last[k + 1])
            batch.tri(*points)
            batch.colours.extend([lin(0xCBAD88)] * 3)
            batch.uvs.extend([(u / 40, v / 40) for u, v, _ in points])
    for b in (apron, strata, temple, far, water, bend):
        b.build(col)
    floor = BVHTree.FromPolygons(apron.verts, apron.faces)

    def height_at(x, y):
        point = floor.ray_cast((x, y, 2400), (0, 0, -1))[0]
        return point.z if point else road.s[road.tree.find((x, y, 0))[1]]["z"] - 0.23

    return None, height_at


def road_surface(road, st, length, col, bc):
    tar = bc.Builder("Road", "asphalt")
    line = bc.Builder("Road markings", "yellow")
    edge = bc.Builder("RoadPaint", "paint")
    scree = bc.Builder("Gravel shoulder", "terrain")
    scree.colours = []
    for i in range(road.index(-70), road.index(length + 40)):

        def band(batch, left, right, z, i=i):
            batch.quad(
                road.at(i, left, z), road.at(i, right, z), road.at(i + 1, right, z), road.at(i + 1, left, z)
            )

        band(tar, 4.45, -4.45, 0.01)
        for side in (-1, 1):
            band(line, *sorted((side * 0.075, side * 0.18), reverse=True), 0.03)
            band(edge, *sorted((side * 4.12, side * 4.22), reverse=True), 0.03)
            # The carriageway is 24 cm above the dry forest soil. A thin
            # stone shoulder seals its vertical edge between the pullouts.
            for a, b, top, base, colour in (
                (4.441, 4.573, 0.009, -0.017, 0x827465),
                (4.573, 5.04, -0.017, -0.365, 0x9F815B),
            ):
                start, end = (i, i + 1) if side > 0 else (i + 1, i)
                scree.quad(
                    road.at(start, a * side, top),
                    road.at(end, a * side, top),
                    road.at(end, b * side, base),
                    road.at(start, b * side, base),
                )
                scree.colours.extend((lin(colour),) * 4)
    for b in (tar, line, edge, scree):
        b.build(col)


def scenery(k):
    art = Painted(k)
    rng = k.rng

    def frame(d, left):
        x, y = pos(d, left)
        z = k.height_at(x, y) - 0.14
        h = direction(d)

        def pt(u, v, w):
            return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), z + w

        return pt, h

    greens = [lin(c) for c in (0x163C33, 0x23523E, 0x466839, 0x748049)]
    for d in range(-50, LENGTH + 50, 9):
        for side in (-1, 1):
            near = min(abs(d - p) for p in POINTS)
            if side > 0 and near < 170:
                continue
            if side < 0 and (45 < d < 150 or abs(d - 10162) < 91 or abs(d - 13260) < 51):
                continue
            lane = side * rng.uniform(10.45, 47)
            if side > 0 and lane > rim(d) - 2:
                continue
            q, _ = frame(d, lane)
            a = rng.uniform(0.62, 1.43)
            if rng.random() < 0.64 and (d < 1500 or near > 380):
                # Long clean reddish trunk and an irregular tiered ponderosa crown.
                art.tube(q(0, 0, 0), 0.34 * a, 0.17 * a, 9 * a, lin(0x7E5E46), lin(0x8C7156), 8)
                for whorl in range(5):
                    for branch in range(7):
                        angle = branch * math.tau / 7 + whorl * 0.93
                        length = a * (2.5 - 0.29 * whorl) * (1 + 0.17 * math.sin(branch + d))
                        base = (4.15 + whorl * 1.43) * a

                        def needle(f, width, lift, q=q, length=length, angle=angle, base=base, a=a):
                            return q(
                                length * f * math.cos(angle) - width * math.sin(angle),
                                length * f * math.sin(angle) + width * math.cos(angle),
                                base + lift * a,
                            )

                        tip = needle(1, 0, -0.35)
                        peak = needle(0.56, 0, 0.43)
                        for side in (-1, 1):
                            art.face(
                                (needle(0.12, 0, 0.14), needle(0.62, side * 0.46, -0.16), tip, peak),
                                (greens[(whorl + branch) % 4],) * 4,
                            )
                for j in range(4):
                    u = 0.3 * math.sin(j * 2.4 + d)
                    v = 0.28 * math.cos(j * 2 + d)
                    art.tube(
                        q(u, v, (4.1 + j * 1.9) * a),
                        (1.46 - 0.25 * j) * a,
                        0.14 * a,
                        (2.6 - 0.25 * j) * a,
                        greens[j],
                        greens[min(3, j + 1)],
                        10,
                    )
            else:
                art.tube(q(0, 0, 0), 0.33 * a, 0.18 * a, 2.5 * a, lin(0x75634E), lin(0x81715A), 7)
                for j in range(4):
                    u = a * 1.22 * math.cos(j * 2.4)
                    v = a * 1.1 * math.sin(j * 2.4)
                    art.tube(
                        q(u, v, (1.4 + j * 0.28) * a),
                        1.1 * a,
                        (1.68 - j * 0.13) * a,
                        1.12 * a,
                        greens[j],
                        greens[j],
                        9,
                    )
                    art.tube(
                        q(u, v, (2.52 + j * 0.28) * a),
                        (1.68 - j * 0.13) * a,
                        0.22 * a,
                        1.1 * a,
                        greens[j],
                        greens[min(3, j + 1)],
                        9,
                    )
    overlooks(k, art, pos, elevation, direction, rim)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road_surface,
    "land": {"mid": 0xAE9578},
    "terrain": {"sea": False},
    "haze": 0xD7A999,
    "sky": [0x6085B8, 0x749EC1, 0xCBD0D0, 0xEDA975, 0xB6AAAF],
    "light": [0xFFD6A0, 1.65],
    "fill": [0xD1DFE5, 0x997A63],
    "sun_altitude": 0.31,
    "sun_azimuth": 2.77,
    "palette": {"asphalt": 0x575656, "paint": 0xEADEBF, "yellow": 0xFFB32D},
}
