"""A sprint down Johari Bazaar, through two walled-city gates."""

import itertools
import math

from jaipur_palaces import (
    GOLD,
    LIGHT,
    LIME,
    OCHRE,
    PLUM,
    ROSE,
    SHADOW,
    WOOD,
    Front,
    gate,
    palace,
)
from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.16 * math.sin(d / 290)
        + 0.43 * (smooth(2760, 2900, d) - smooth(2970, 3120, d))
        - 0.28 * (smooth(6050, 6180, d) - smooth(6320, 6480, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length
    stretches = []
    z = 431
    for s in stages:
        grade = 0.0025 * (s["level"] - mean)
        stretches.append((s["from"], s["to"], z, grade))
        z += grade * (s["to"] - s["from"])
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, h, grade = next((p for p in stretches if d < p[1]), stretches[-1])
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": h + grade * (min(b, max(a, d)) - a),
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * grade,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.25


def surface(road, st, length, col, bc):
    asphalt = bc.Builder("Road", "asphalt")
    pavement = bc.Builder("Pink sandstone footway", "terrain")
    asphalt.colours = []
    pavement.colours = []
    offsets = (-19, -11, -8.2, -7.5, -7.15, -3.8, -1, 2.6, 5.5, 7.15, 7.5, 8.2, 11, 19)
    tones = (
        0xB9A28A,
        0xB69C83,
        0xDAAD8E,
        0x69594C,
        0x605A57,
        0x655E5C,
        0x605B59,
        0x625D5B,
        0x615B57,
        0x69594C,
        0xDAAD8E,
        0xB69C83,
        0xB9A28A,
    )
    for i in range(len(road.s) - 1):
        for j, (a, e) in enumerate(itertools.pairwise(offsets)):
            z = 0.1 if abs((a + e) / 2) > 7.45 else 0
            b = asphalt if abs((a + e) / 2) < 7.45 else pavement
            b.quad(
                road.at(i, a, z),
                road.at(i + 1, a, z),
                road.at(i + 1, e, z),
                road.at(i, e, z),
            )
            b.colours.extend([lin(tones[j])] * 4)
    asphalt.build(col)
    pavement.build(col)


def veranda(f, width, tint, detail):
    # The shop interior stays behind the covered walk. Piers stand in front of the
    # displays and a deep cornice joins their tops to the upper storey.
    f.box(0, -2.8, -0.79, width, 4.48, 4.25, SHADOW)
    f.box(0, 1.12, 3.24, width, 3.88, 0.30, PLUM)
    # The walk is open below. Give the projecting canopy a shaded soffit.
    x = width / 2
    f.face(((-x, -0.81, 3.24), (-x, 3, 3.24), (x, 3, 3.24), (x, -0.81, 3.24)), WOOD)
    f.box(0, 1.12, 3.47, width, 4.16, 0.22, tint)
    f.panel(0, 3.22, 3.59, width, 0.095, LIME)
    for x in (-width * 0.5, 0):
        f.box(x, 2.59, -0.43, 0.49, 0.79, 3.83, tint)
        if detail:
            f.box(x, 2.59, 0.03, 0.74, 0.86, 0.46, 0x8A4439)
            f.panel(x, 3.01, 0.46, 0.13, 2.12, LIGHT)
            f.box(x, 2.59, 2.87, 0.68, 0.97, 0.34, LIME)
    for s in (-1, 1):
        x = s * width * 0.25
        if detail:
            # Curved haunches, painted on the sides and recessed over the passage.
            for side in (-1, 1):
                u = x + side * width * 0.25
                a, b = u - 0.21 * side, u - 0.91 * side
                f.face(
                    (
                        (a, 2.98, 2.58),
                        (a, 2.98, 3.28),
                        (b, 2.98, 3.28),
                        (b, 2.98, 3.19),
                    ),
                    tint,
                )
            f.panel(x, 3.21, 3.69, width * 0.44, 0.57, LIME)
            for j in range(9):
                h = 0.14 + 0.15 * ((j * 7 + int(width)) % 3) / 2
                f.panel(
                    x + (j - 4) * width * 0.027,
                    3.24,
                    3.94 - h * 0.5,
                    width * 0.019,
                    h,
                    PLUM,
                )
        else:
            f.panel(x, 3.21, 3.69, width * 0.37, 0.37, LIME)


def canopy(f, x, width, tint):
    for i in range(9):
        a = x + (i / 9 - 0.5) * width
        b = a + width / 9
        c = tint if i % 2 == 0 else LIGHT
        f.face(((a, 2.98, 3.33), (a, 4.93, 2.54), (b, 4.93, 2.54), (b, 2.98, 3.33)), c)
        f.panel((a + b) / 2, 4.93, 2.32, b - a, 0.22, c)
    f.box(x, 4.8, 2.38, width, 0.12, 0.13, WOOD)


def stall(f, u, kind):
    tones = (0xD81F61, 0xF7B719, 0x19835A, 0x317AC2, 0xF95617)
    f.box(u, 2.98, 0.14, 2.57, 0.83, 0.66, WOOD)
    f.box(u, 2.97, 0.8, 2.72, 0.92, 0.11, LIGHT)
    if kind == 0:
        # Small gulal gota shells laid out in one tray beside open bowls.
        for i in range(3):
            x = u + (i - 1) * 0.82
            f.tube(x, 3.03, 0.91, 0.23, 0.37, 0.17, SHADOW, LIME, 7)
            f.tube(x, 3.03, 1.07, 0.32, 0.07, 0.36, tones[i], tones[i], 7)
        f.box(u, 3.48, 0.92, 2.07, 0.26, 0.09, 0x187488)
        for i in range(9):
            f.tube(u + (i - 4) * 0.22, 3.49, 1.01, 0.086, 0.07, 0.14, ROSE, GOLD, 5)
    else:
        # Folded cloth and stacks of bangles under the shade.
        for i in range(4):
            for j in range(3 + (i % 2)):
                x = u + (i - 1.5) * 0.585
                c = tones[(i * 2 + j + kind) % len(tones)]
                f.panel(x, 3.45, 0.91 + j * 0.14, 0.54, 0.13, c)
                if kind == 1:
                    f.panel(x + 0.17, 3.47, 0.91 + j * 0.14, 0.04, 0.12, LIGHT)
        if kind == 2:
            for i in range(5):
                f.tube(u + (i - 2) * 0.45, 3, 1.39, 0.12, 0.1, 0.29, PLUM, GOLD, 6)


def shop(f, w, height, rng, detail, powder):
    wall = rng.choice((ROSE, OCHRE, 0xDE624B, 0xE07B56, 0xD17158))
    veranda(f, w, wall, detail)
    f.box(0, -0.9, 3.65, w, 8.09, height - 3.65, wall)
    f.box(0, -0.8, height - 0.26, w + 0.13, 8.52, 0.25, LIGHT)
    f.box(0, 2.98, height - 0.01, w, 0.42, 0.51, wall)
    f.panel(0, 3.23, height + 0.33, w, 0.08, LIME)
    for i in (-1, 1):
        x = i * w * 0.25
        if not detail:
            for s in (-1, 1):
                f.panel(x + s * w * 0.083, 3.17, 4.46, w * 0.108, 1.32, SHADOW)
            continue
        f.panel(x, 3.17, 4.31, w * 0.455, 0.12, LIME)
        for j in (-1, 0, 1):
            f.window(
                x + j * w * 0.137, 3.18, 4.7, w * 0.089, 1.45, SHADOW if j else 0x703934
            )
        if height > 8.1:
            f.box(x, 3.34, 6.52, w * 0.42, 1.07, 0.17, PLUM)
            f.panel(x, 3.18, 6.87, w * 0.25, 0.88, WOOD)
            for j in range(5):
                f.panel(x + (j - 2) * w * 0.06, 3.27, 6.78, 0.082, 1, LIGHT)
        if rng.random() < 0.76:
            canopy(f, x, w * 0.43, rng.choice((0x166659, 0xC83A2C, 0x153D57, 0xD07915)))
        if rng.random() < (0.82 if powder else 0.4):
            stall(f, x, 0 if powder and i < 0 else rng.choice((1, 2)))
    if detail and rng.random() < 0.12:
        f.pavilion(0, 0.57, height, 1.12)


def lantern(f):
    # The sunburst seen on the central boulevard, moved to the pedestrian side.
    f.tube(0, 0, 0.05, 0.16, 0.08, 4.74, PLUM, LIME, 7)
    f.tube(0, 0, 0.14, 0.23, 0.20, 0.68, WOOD, ROSE, 7)
    f.box(0, 0, 4.68, 2.08, 0.11, 0.14, PLUM)
    for s in (-1, 1):
        f.tube(s * 0.93, 0, 4.81, 0.2, 0.28, 0.58, LIGHT, LIME, 6)
        f.tube(s * 0.93, 0, 5.39, 0.34, 0.03, 0.31, PLUM, GOLD, 6)
    f.flower(0, 0.09, 5.41, 0.75, GOLD)
    f.flower(0, 0.11, 5.41, 0.48, LIME)


def paving(k, art):
    # The road follows the stage grade. Build stripes between the same samples so
    # short marks never float over, or dip beneath, a grade break.
    road = k.road
    marks = (0xE8D1B5, 0xC0AC98)
    for i, row in enumerate(road.s[:-1]):
        for side in (-1, 1):

            def band(a, b, y, tint, i=i, side=side):
                a, b = sorted((a * side, b * side))
                art.face(
                    (
                        road.at(i, a, y),
                        road.at(i + 1, a, y),
                        road.at(i + 1, b, y),
                        road.at(i, b, y),
                    ),
                    (lin(tint),) * 4,
                )

            if i % 3 == 0:
                band(3.29, 3.41, 0.016, marks[(i // 3) % 2])
            band(6.9, 7.02, 0.017, 0xEADCC9)
            band(7.55, 7.79, 0.117, 0xA6503F if i % 2 else LIGHT)
            if i % 3 == 2:
                band(8, 11.7, 0.111, 0xC08868)
            band(10.84, 16.4, 0.126, 0x815444)
        if 4200 < row["d"] < 4920:
            # Separated powder stains. A low stone-colour puddle holds a sliver of sky.
            for side in (-1, 1):
                x = side * k.rng.uniform(2.9, 5.9)
                ink = k.rng.choice((0xC93668, 0xEDA133, 0x516C93, 0x478675, 0x9BA1AB))
                v = row["d"] + 2
                radii = [k.rng.uniform(0.64, 1.31) for _ in range(9)]
                n = 19
                points = []
                for j in range(n):
                    a = j * math.tau / n
                    spread = 0.84 + 0.12 * math.sin(a * 3) + 0.15 * math.cos(a * 7)
                    points.append(
                        road.pos(
                            v + 1.71 * math.cos(a) * spread,
                            x + math.sin(a) * radii[j % 9] * spread,
                            0.026,
                        )
                    )
                for j in range(n):
                    art.face(
                        (road.pos(v, x, 0.027), points[j - 1], points[j]),
                        (lin(ink), lin(0x957773), lin(0x876E68)),
                    )


def scenery(k):
    art = Painted(k)
    road = k.road
    paving(k, art)
    for side in (-1, 1):
        d = -65
        while d < k.length + 70:
            w = k.rng.uniform(10.7, 14.5)
            mid = d + w / 2
            near = any(-61 < mid - x < 144 for x in (80, 1360, 2920, 4580, 6210, 8120))
            # Clear the forecourt and both sets of gate returns.
            if (
                not (side == 1 and 2911 < mid < 3015)
                and min(abs(mid - t) for t in (151, 8184)) > 5.5
            ):
                front = Front(
                    art,
                    road.pos(mid, side * 14.22),
                    bearing(mid) + (math.pi if side == 1 else 0),
                )
                shop(
                    front,
                    w + 0.09,
                    k.rng.uniform(6.7, 9.74),
                    k.rng,
                    near,
                    4230 < mid < 4900,
                )
            d += w
    for distance, is_chandpole in ((151, False), (8184, True)):
        gate(
            Front(art, road.pos(distance), bearing(distance) + math.pi / 2),
            is_chandpole,
        )
    palace(Front(art, road.pos(2984, 38), bearing(2984) + math.pi - 0.93))
    # Close the return at the north end of the forecourt. Step the shop roofs back
    # into the palace backdrop without obstructing its nearest drum.
    for i in range(6):
        front = Front(
            art, road.pos(2920 + i * 10, 36 + i * 5), bearing(2940) + math.pi + 0.45
        )
        shop(front, 11.6, 7.24 + (i % 3), k.rng, True, True)
        if i % 2:
            lantern(
                Front(art, road.pos(2920 + i * 10, 22 + i * 4), bearing(2940) - 0.45)
            )
        # Rows of bright cloth hang inside the open bays, well behind the
        # freestanding displays. The foreground sightline stays clear.
        for sign in (-1, 1):
            for j in range(6):
                x = 2.9 * sign + (j - 2.5) * 0.81
                c = (0xA62545, 0xCA6B2B, 0x188279, 0xDB8421, 0x9E3159, 0x214459)
                front.panel(x, -0.52, 0.39, 0.77, 2.45, c[(i + j) % len(c)])
                for height in (0.53, 0.68, 2.53):
                    front.panel(x, -0.49, height, 0.77, 0.07, LIME)
    for station in (103, 1339, 1377, 1421, 4598, 4672, 6242, 6275, 8147):
        for side in (-1, 1):
            lantern(
                Front(
                    art, road.pos(station, side * 8.79), bearing(station) + math.pi / 2
                )
            )
    # Fort ramparts follow the successive crests of the Aravalli ridge.
    far = Painted(k, "peaks")
    previous = None
    for j in range(106):
        centre = road.pos(8170, 0)
        x = centre[0] + 274 + j * 10
        y = centre[1] + 532 - j * 10
        z = centre[2] + 128 + 38 * math.cos(j / 10) + 13 * math.sin(j / 4)
        # Draw the face of the ridge once. Keep the shades continuous along each
        # contour and let shallow gullies catch the late light under the ramparts.
        bank = []
        for i in range(8):
            slope = i / 7
            fold = math.sin(j * 0.84 - 0.76 * i) + math.cos(j * 0.32 + 1.33 * i)
            shade = (0xA79073, 0xAD916D, 0xBAA17A, 0xB7A07A, 0xB19B74)
            index = max(0, min(4, round(fold + 2)))
            colour = 0xB09A72 if i == 0 else shade[index]
            bank.append(
                (
                    (
                        x - 74 * slope,
                        y - 182 * slope,
                        z
                        - (z - centre[2] + 46) * slope
                        + 6.5 * fold * math.sin(math.pi * slope),
                    ),
                    lin(colour),
                )
            )
        if previous:
            for i in range(7):
                a, b = previous[i : i + 2]
                c, d = bank[i : i + 2]
                far.face((a[0], b[0], c[0]), (a[1], b[1], c[1]))
                far.face((c[0], b[0], d[0]), (c[1], b[1], d[1]))
        previous = bank
        if 35 < j < 76:
            far.box((x, y, z - 5), (18, 7, 11), -0.78, lin(0xBE9472))
            for step in (-7, -2, 3, 8):
                far.box(
                    (x + step * 0.71, y - step * 0.71, z + 6),
                    (3, 4, 2.8),
                    -0.78,
                    lin(0xBE9472),
                )
            if j % 6 == 0:
                far.tube(
                    (x, y, z - 5),
                    8,
                    7.5,
                    19,
                    lin(0xA98264),
                    lin(0xD1A67F),
                    10,
                    lin(0xD5AE80),
                )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": surface,
    "terrain": {"rise": 2},
    "land": {"low": 0xAC9279, "mid": 0xB69B83, "high": 0xC4A991, "rock": 0xA18B79},
    "chunks": {"Land": 1},
    "road_half_width": 7.15,
    "sky": [0xFCD496, 0xABCFE3, 0x7FC0EB, 0x5DA8DB, 0x4485C1],
    "haze": 0xF3C999,
    "light": [0xFFDEAB, 1.87],
    "fill": [0xDFDFDA, 0xC78E72],
    "sun_altitude": 0.51,
    "sun_azimuth": -0.78,
}
