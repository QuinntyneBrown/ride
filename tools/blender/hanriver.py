"""Seoul's south-bank cycleway, with Banpo's double-deck bridge and the northern skyline."""

import itertools
import math

from hanriver_landmarks import dusk, picnic_nights, river_landmarks
from worldkit import Painted, lin

PROFILE = (
    (0, 6),
    (1250, 8),
    (2200, 6),
    (3020, 3),
    (3720, 7),
    (4620, 4),
    (5280, 7),
    (6390, 6),
    (7530, 9),
    (8709, 6),
)
PALETTE = (0x5E49FF, 0xDB39FF, 0xFF2683, 0xFFA828, 0x37E1AE, 0x18B6FF)
BRIDGES = ((1680, 0x709FE4), (3095, 0xFFC787), (4795, 0xC894EF), (7090, 0x88B3FF), (8535, 0xEBA766))


def height(d):
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def approach(x):
    return sum(
        shift * (x - centre) * math.exp(-(((x - centre) / 100) ** 2))
        for centre, shift in ((4500, 0.66), (6215, 0.40))
    )


def shore_y(x):
    return 95 * math.sin(x / 480) + 36 * math.sin(x / 175) + 12 * math.sin(x / 83) + approach(x)


def heading(x):
    return math.atan(
        0.198 * math.cos(x / 480)
        + 0.206 * math.cos(x / 175)
        + 0.145 * math.cos(x / 83)
        + (approach(x + 0.5) - approach(x - 0.5))
    )


# Tabulate metres along the curved riverbank; the workout determines total ridden distance.
X = [-100.0]
for _ in range(9200):
    X.append(X[-1] + math.cos(heading(X[-1])))


def path(d, lane=0):
    scaled = d + 100
    i = max(0, min(len(X) - 2, math.floor(scaled)))
    x = X[i] + (scaled - i) * (X[i + 1] - X[i])
    a = heading(x)
    return x - math.sin(a) * lane, shore_y(x) + math.cos(a) * lane


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = path(d)
        h = heading(x)
        rows.append(
            {
                "x": x,
                "y": y,
                "z": height(d),
                "d": d,
                "h": h,
                "k": (heading(x + 1) - heading(x - 1)) / 2,
                "g": 100 * (height(d + 0.5) - height(d - 0.5)),
            }
        )
    return rows, stages, length, sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length, 0


def road(r, st, length, col, bc):
    asphalt = bc.Builder("Road", "asphalt")
    yellow = bc.Builder("CentreLine", "yellow")
    edge = bc.Builder("RoadPaint", "paint")
    for i, s in enumerate(r.s[:-1]):

        def band(b, a, h, z, i=i):
            b.quad(r.at(i, h, z), r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, h, z))

        band(asphalt, -3.25, 3.25, 0.006)
        if int(s["d"] // 8) % 4 != 3:
            band(yellow, -0.065, 0.065, 0.023)
        for side in (-1, 1):
            band(edge, side * 3.03 - 0.045, side * 3.03 + 0.045, 0.025)
    # Wheel rings, the two frame triangles and a direction arrow are painted flat
    # on the pavement. Their orientation follows the path at each marking.
    for d in sorted(set(range(55, 8750, 86)) | {90, 1490, 3031, 4631, 6400, 8460}):
        for lane, sign in ((-1.55, 1), (1.55, -1)):

            def mark(u, v, lane=lane, d=d, sign=sign):
                x, y = path(d + sign * u, lane + sign * v)
                return (x, y, height(d + sign * u) + 0.039)

            def line(a, b, width=0.058, mark=mark):
                dx, dy = b[0] - a[0], b[1] - a[1]
                size = math.hypot(dx, dy)
                u = -dy / size * width / 2
                v = dx / size * width / 2
                edge.quad(
                    mark(a[0] + u, a[1] + v),
                    mark(a[0] - u, a[1] - v),
                    mark(b[0] - u, b[1] - v),
                    mark(b[0] + u, b[1] + v),
                )

            for cx in (-0.59, 0.59):
                for j in range(14):
                    a = j * math.tau / 14
                    b = (j + 1) * math.tau / 14
                    line(
                        (cx + 0.35 * math.cos(a), -0.14 + 0.31 * math.sin(a)),
                        (cx + 0.35 * math.cos(b), -0.14 + 0.31 * math.sin(b)),
                    )
            for a, b in (
                ((-0.59, -0.14), (-0.21, 0.35)),
                ((-0.21, 0.35), (0, -0.14)),
                ((-0.59, -0.14), (0, -0.14)),
                ((0, -0.14), (0.36, 0.32)),
                ((-0.21, 0.35), (0.36, 0.32)),
                ((0.59, -0.14), (0.35, 0.46)),
                ((0.35, 0.46), (0.16, 0.47)),
                ((1.9, 0), (3.3, 0)),
                ((3.3, 0), (2.85, 0.32)),
                ((3.3, 0), (2.85, -0.32)),
            ):
                line(a, b, 0.08)
    for batch in (asphalt, yellow, edge):
        batch.build(col)


def land(r, col, theme, bc):
    bc.build_sky(col, theme["sun_azimuth"], theme["haze"], dusk, 176, 29)
    ground = bc.Builder("HanBank", "terrain")
    ground.colours = []
    water = bc.Builder("HanWater", "sea")
    water.colours = []

    def ribbon(batch, row, previous, colours):
        for j, c in enumerate(colours):
            batch.quad(previous[j], row[j], row[j + 1], previous[j + 1])
            batch.colours.extend([lin(c)] * 4)

    previous = oldwet = None
    for d in range(-90, 8945, 6):
        z = height(d)
        cross = (
            (-280, z + 7),
            (-90, z + 2),
            (-18, z - 0.15),
            (-5, z - 0.1),
            (3.3, z - 0.1),
            (7, z - 0.13),
            (10, z - 0.3),
            (11, z - 0.75),
            (12, z - 0.78),
            (13, z - 1.22),
            (14, z - 1.25),
            (15, z - 1.76),
            (17, z - 1.8),
            (22, -0.35),
        )
        row = [(*path(d, off), up) for off, up in cross]
        x, y = path(d, 22)
        wet = [(x, y, -0.15), (x, 950, -0.15)]
        if previous and oldwet:
            ribbon(
                ground,
                row,
                previous,
                (
                    0x213833,
                    0x3A5C46,
                    0x395243,
                    0x594248,
                    0x5D595A,
                    0x69696C,
                    0x777477,
                    0x555460,
                    0x777477,
                    0x555460,
                    0x777477,
                    0x555460,
                    0x666677,
                ),
            )
            ribbon(water, wet, oldwet, (0x123251,))
        previous, oldwet = row, wet
    ground.build(col)
    water.build(col)
    return None, lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.15


def scenery(k):
    architecture = Painted(k, "terrain")
    lights = Painted(k, "neon-cyan")
    city = Painted(k, "peaks")
    reflection = Painted(k, "neon-violet")
    reflection.b.name = "HanReflections"
    cyclist = Painted(k, "wood")
    cyclist.b.name = "HanCyclists"
    fountainTip = Painted(k, "neon-lime")
    fountainTip.b.name = "BanpoNear"
    towerArt = Painted(k, "paint")
    towerArt.b.name = "NamsanTower"

    def box(batch, x, y, z, dx, dy, dz, c, yaw=0):
        batch.box((x, y, z), (dx, dy, dz), yaw, lin(c))

    def shaft(batch, x, y, z, base, top, h, c, n=12):
        batch.tube((x, y, z), base, top, h, lin(c), lin(c), n, lin(c))

    city.b.name = "YeouidoCity"
    jets = Painted(k, "neon-pink")
    jets.b.name = "BanpoJets"
    for station, tint in BRIDGES:
        batches = [architecture.b, lights.b, reflection.b, jets.b, fountainTip.b]
        starts = [len(batch.verts) for batch in batches]
        x, y = path(station)
        floor = height(station) + 10
        box(architecture, x, y + 389, floor, 20, 1360, 1.55, 0x686779)
        box(architecture, x, y + 389, floor + 1.52, 22, 1360, 0.34, 0x9D94A3)
        for side in (-1, 1):
            box(lights, x + side * 10.7, y + 389, floor + 1.42, 0.28, 1360, 0.43, tint)
            box(lights, x + side * 10, y + 389, floor + 0.06, 0.22, 1360, 0.22, 0xFFC481)
            for m in range(-285, 1062, 18):
                # Glints from the bridge parapet and dots of warm roadway light.
                px = x + side * 9.73
                k.halo((px + (0.67 * m if station == 4795 else 0), y + m, floor + 4.98), "bulb")
                shaft(architecture, px, y + m, floor + 1.7, 0.085, 0.055, 3.24, 0x7086A8, 6)
                box(lights, px, y + m, floor + 4.88, 0.35, 0.28, 0.24, 0xFFEDC2)
        for i in range(-4, 15):
            py = y + (16 if station == 3095 else 32) + i * 70
            for dx in (-6.4, 6.4):
                shaft(architecture, x + dx, py, -0.5, 2.9, 2.35, floor + 1, 0x807A79)
                box(architecture, x + dx, py, floor - 1.9, 6, 10, 2, 0x989090)
                shaft(lights, x + dx, py, 1, 3.00, 2.98, 1.14, 0xFDB96B, 10)
                if dx < 0:
                    box(lights, x + dx - 2.95, py - 1.1, 0.1, 0.24, 1.3, floor - 1.5, 0xFFBC50)
            box(lights, x - 5, py, floor - 0.22, 2.5, 1, 0.16, 0xFFE1A4)
            # Girder seams, bearing caps and warm vertical light on the concrete.
            for dx in (-8, -3, 3, 8):
                box(architecture, x + dx, py + 30, floor - 0.41, 0.41, 70, 0.42, 0x626373)
            for dx in (-6.4, 6.4):
                box(lights, x + dx - 2.99, py, 1, 0.08, 1.12, max(2, floor - 3), tint)
                for z in (3.1, 6.0, 8.8):
                    if z < floor - 2:
                        box(architecture, x + dx, py, z, 5.2, 5.25, 0.11, 0x6E6C76)
            # Illuminated column faces continue as broken vertical streaks in the water.
            if py > y + 32:
                for j in range(8):
                    box(reflection, x - 1.8 * j, py, 0.011, 1.1 + j * 0.53, 1.5 + j * 0.37, 0.025, tint)
        if station == 4795:
            box(architecture, x, y + 389, floor - 4.8, 14, 1360, 0.95, 0x676979)
            box(lights, x - 7.03, y + 389, floor - 4.5, 0.14, 1360, 0.47, 0xFFB547)
            box(lights, x - 7.03, y + 389, floor - 3.72, 0.16, 1360, 0.10, 0xF5EDBC)
            for idx in range(92):
                by = y + 34 + idx * 8.4
                c = lin(PALETTE[(idx // 2) % len(PALETTE)])
                for step in range(12):

                    def strip(t, side, x=x, by=by, floor=floor):
                        return (x - 10.8 - 31 * t, by + side * (0.88 + 1.28 * t), (floor + 1) * (1 - t * t))

                    t = step / 12
                    u = (step + 1) / 12
                    (fountainTip if idx == 0 else jets).face(
                        (strip(t, -1), strip(u, -1), strip(u, 1), strip(t, 1)), (c,) * 4
                    )
            # Banpo crosses the riding direction diagonally. The southern approach sees
            # the coloured jets recede in depth rather than stacking up edge-on.
            for batch, first in zip(batches, starts):
                for i in range(first, len(batch.verts)):
                    px, py, pz = batch.verts[i]
                    batch.verts[i] = (px + 0.67 * (py - y), py, pz)

    def reflected_path(source, foot, colour, steps):
        sx, sy = source
        ex, ey = foot
        dx, dy = ex - sx, ey - sy
        span = math.hypot(dx, dy)
        ux, uy = -dy / span, dx / span
        for idx in range(steps):
            t = (idx + 0.5) / steps
            jitter = k.rng.uniform(-1.7, 1.7) * (1 + t)
            x = sx + dx * t + ux * jitter
            y = sy + dy * t + uy * jitter
            width = (0.25 + 3.1 * t) * k.rng.uniform(0.5, 1.5)
            length = (0.34 + t) * k.rng.uniform(0.65, 1.4)

            def corner(w, l, x=x, y=y):
                return (x + w * ux + l * dx / span, y + w * uy + l * dy / span, 0.035)

            reflection.face(
                (
                    corner(-width, -length),
                    corner(width, -length),
                    corner(width, length),
                    corner(-width, length),
                ),
                (lin(colour),) * 4,
            )

    for idx in range(26):
        x, y = path(4795)
        by = y + 34 + idx * 8.4
        hit = (x - 42 + 0.67 * (by - y), by)
        for offset in (-3, 0, 3):
            k.halo(
                (hit[0] + 1.2, by + offset, 1.25),
                ("neon-violet", "neon-pink", "neon-amber", "neon-cyan")[idx % 4],
            )
        reflected_path(hit, (hit[0] - 55, by - 14), PALETTE[(idx // 2) % len(PALETTE)], 14)

    # The gold 63 Building steps inward; Parc1's corner columns and diagonals are red.
    def tower(x, y, h, w, c, frame=None):
        box(city, x, y, 0, w, w * 0.72, h, c)
        for z in range(5, int(h) - 1, 6):
            box(city, x, y - w * 0.361, z, w * 0.94, 0.28, 0.75, 0xC9AB7C if c == 0xC57A32 else 0x83B2C8)
        for level in range(7, int(h) - 3, 8):
            for col in range(1, int(w // 3.4)):
                if k.rng.random() < 0.37:
                    continue
                dx = -w * 0.48 + col * 3.4
                window_colour = k.rng.choice((0xC5D4C8, 0xFDB462, 0xB3D8F1, 0xE6CAAA))
                box(city, x + dx, y - w * 0.365, level, 1.45, 0.27, 1.65, window_colour)
                box(city, x - w * 0.502, y + dx * 0.63, level, 0.24, 1.9, 2.65, window_colour)
        if frame:
            # On approach the near face is the narrow west side, not the river frontage.
            for sign in (-1, 1):
                box(city, x - w * 0.51, y + sign * w * 0.345, 0, 1.7, 1.6, h + 3, frame)
                for level in range(0, int(h) - 22, 26):
                    u = x - w * 0.535
                    city.face(
                        (
                            (u, y + sign * w * 0.345, level),
                            (u, y + sign * w * 0.345, level + 2.6),
                            (u, y, level + 25),
                            (u, y, level + 22.4),
                        ),
                        (lin(frame),) * 4,
                    )
            box(city, x, y, h + 1, w + 2, w * 0.74, 2.2, frame)
            for sign in (-1, 1):
                box(city, x + sign * w * 0.47, y - w * 0.365, 0, 2.2, 1.2, h + 3, frame)
            for z in range(3, int(h) - 24, 24):
                for sign in (-1, 1):
                    face = [
                        (x + sign * w * 0.47, y - w * 0.38, z),
                        (x + sign * w * 0.47, y - w * 0.38, z + 2),
                        (x, y - w * 0.38, z + 25),
                        (x, y - w * 0.38, z + 23),
                    ]
                    city.face(face, (lin(frame),) * 4)

    for x, y, h, w, c in (
        (690, 490, 179, 58, 0xC57A32),
        (865, 510, 248, 62, 0x40374C),
        (954, 575, 189, 52, 0x40374C),
        (1070, 565, 155, 42, 0x4B5D70),
        (1130, 555, 140, 35, 0x41516A),
        (1180, 580, 127, 38, 0x47516A),
    ):
        x0 = x
        x += 460
        y += 168
        tower(x, y, h, w, c, 0xFF243A if x0 in (865, 954) else None)
        for strip in range(3):
            reflected_path(
                (x + strip * 5, y - 12),
                (x * 0.24 + strip * 9, 155 + strip * 6),
                0xEAC277 if x0 == 690 else (0xF68D97 if x0 < 1000 else 0x95D2F3),
                83,
            )
        if x0 == 690:
            for j in range(5):
                box(city, x, y, h + j * 3, w - j * 5, 30 - j * 3, 3.2, 0xD3A46E)
    # Riverfront apartments and their lit windows give the landmark towers a shore.
    for i in range(85):
        x = 330 + i * 105
        y = 810 + 85 * math.sin(i * 0.41)
        w = k.rng.uniform(20, 49)
        h = k.rng.uniform(13, 49)
        box(city, x, y, -0.8, 125, 60, 4, 0x101E44)
        box(city, x, y, 2, w, 23, h, 0x202746)
        for floor in range(5, int(h), 5):
            for j in range(1, int(w // 5)):
                if k.rng.random() > 0.45:
                    box(city, x - w / 2 + j * 5, y - 11.7, floor, 2.1, 0.28, 1.06, 0xFFCF95)
        for j in range(4):
            box(city, x + j * 24 - 39, y - 29, 2.8, 1.9, 1, 1.4, 0xF6CD7E)
    # Fixed Namsan ridgeline and the tower's three observation decks.
    mx, my = 8210, 1320
    for j in range(70):
        x = mx - 1250 + j * 38
        z = 15 + 154 * math.exp(-(((x - mx) / 355) ** 2)) + 18 * math.sin(j * 0.41) ** 2
        u = x + 38
        v = 15 + 154 * math.exp(-(((u - mx) / 355) ** 2)) + 18 * math.sin((j + 1) * 0.41) ** 2
        # A wooded ridge rolls up from the embankment to the tower.
        for f, g in ((0, 0.34), (0.34, 0.70), (0.70, 1)):
            lower = lin(0x27394A if f == 0 else 0x344858)
            upper = lin(0x445766 if g == 1 else 0x3A4E60)
            city.face(
                (
                    (x, my - (1 - f) * 112, z * f),
                    (u, my - (1 - f) * 112, v * f),
                    (u, my - (1 - g) * 112, v * g),
                    (x, my - (1 - g) * 112, z * g),
                ),
                (lower, lower, upper, upper),
            )
    base = 174
    shaft(towerArt, mx, my, base, 5.5, 3.8, 94, 0x85CDFF)
    for r, z, h in ((11.2, 88, 5), (12, 93, 4), (9.8, 97, 7), (6.8, 104, 5)):
        shaft(towerArt, mx, my, base + z, r, r * 0.96, h, 0xFDB9D1 if z % 2 else 0xFCDBAC)
    shaft(towerArt, mx, my, base + 109, 1.4, 0.1, 40, 0xEB8AB1)
    for d in range(12, 8870, 28):
        z = height(d)
        x, y = path(d, -4.55)
        a = heading(x)
        shaft(architecture, x, y, z - 0.2, 0.11, 0.065, 6.4, 0x777D89, 7)
        box(architecture, x, y, z + 6.1, 0.26, 1.65, 0.14, 0x979BA4, a)
        x, y = path(d, -3.88)
        box(lights, x, y, z + 6.06, 0.27, 0.5, 0.08, 0xFFE6AF, a)
        k.halo((x, y, z + 6.04), "bulb")
        k.light((x, y, z + 6.05), "bulb", 11.8, 1.25)
        x, y = path(d + 9, 5.74)
        z = height(d + 9)
        shaft(architecture, x, y, z - 0.21, 0.13, 0.12, 0.92, 0x4D555C, 8)
        shaft(lights, x, y, z + 0.52, 0.13, 0.13, 0.18, 0xFFDBB3, 8)
        if d % 84 == 12:
            k.halo((x, y, z + 0.61), "bulb")
        for station in (d, d + 7, d + 14, d + 21):
            # Short path lights let the eye read the sloping steps down to the river.
            px, py = path(station, 7.82)
            box(lights, px, py, height(station) - 0.142, 1.38, 0.082, 0.028, 0xFFCF82, heading(px))
        k.light((x, y, z + 0.61), "neon-amber", 4.3, 0.57)
        z = height(d)
        if d % 84 == 12:
            x, y = path(d, -9)
            box(architecture, x, y, z + 0.32, 2.25, 0.55, 0.12, 0x9C7562, a)
            box(architecture, x, y - 0.19, z + 0.64, 2.25, 0.12, 0.4, 0x997567, a)
            for dx in (-0.82, 0.82):
                box(architecture, x + dx, y, z - 0.13, 0.12, 0.47, 0.51, 0x666A75, a)
    # Continue the city through the finish and inland beyond the park.
    box(city, 10220, 0, -1, 3180, 2810, 2, 0x344569)
    for j in range(260):
        x = 102 + j * 37
        y = -324 + 44 * math.sin(j * 0.64)
        h = 21 + (j * 47 % 50)
        box(city, x, y, -1, 36, 30, h, 0x252A4B)
        for u in range(7, h, 6):
            city.panel((x, y), (1, 0), (0, 1), -12, -4, u, u + 1.24, 15.17, lin(0xE1AF91))
            city.panel((x, y), (1, 0), (0, 1), 1, 11, u, u + 1.2, 15.17, lin(0x848EE5))
    for j in range(-15, 24):
        z = 25 + 32 * math.sin(j * 1.1) ** 2
        t = j * 42 - 50
        box(city, 8850, t, -1, 50, 42, z, 0x263451)
        for q in range(5, int(z) - 1, 5):
            for t0 in range(-15, 17, 6):
                city.panel(
                    (8825, t + t0),
                    (0, 1),
                    (-1, 0),
                    0,
                    3.1,
                    q,
                    q + 1.64,
                    0.28,
                    lin((0xC49253, 0x58A6FA, 0x3B5874)[(q + t0 // 6 + j // 2) % 3]),
                )
    river_landmarks(k, city, towerArt, reflected_path, path)
    park_life(k, architecture, cyclist, lights)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road,
    "night": True,
    "land": {"mid": 0x39453D},
    "terrain": {"sea": True},
    "haze": 0x253852,
    "sky": [0x15192F, 0x243956, 0x566080, 0x433A55, 0x191E39],
    "light": [0xFFD7C4, 1.24],
    "fill": [0xA6A5D2, 0x706184],
    "sun_altitude": 0.275,
    "sun_azimuth": 0.14,
    "disc_radius": 146,
    "palette": {"asphalt": 0x894454, "yellow": 0xFFCC55, "paint": 0xF1E9E7},
}


def park_life(k, art, cyclists, lights):
    """Rental racks, active riders, picnickers and tree-lined sections alongside the path."""
    from mathutils import Vector

    rng = k.rng

    def strut(batch, a, b, r, c, n=6):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))).normalized() * r
        v = axis.cross(u)
        for i in range(n):
            t = i * math.tau / n
            s = (i + 1) * math.tau / n
            e = u * math.cos(t) + v * math.sin(t)
            f = u * math.cos(s) + v * math.sin(s)
            batch.face((a + e, a + f, b + f, b + e), (lin(c),) * 4)

    def frame(d, off, yaw=0):
        x, y = path(d, off)
        a = heading(x) + yaw
        z = height(d) - (0.12 if abs(off) > 3.25 else -0.015)

        def at(u, v, w):
            return (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z + w)

        return at, a

    def bike(at, a, batch, rider=False):
        for x in (-0.54, 0.54):
            for n in range(12):
                t = n * math.tau / 12
                s = (n + 1) * math.tau / 12
                end = at(x + 0.345 * math.cos(t), 0, 0.365 + 0.345 * math.sin(t))
                strut(
                    batch, end, at(x + 0.345 * math.cos(s), 0, 0.365 + 0.345 * math.sin(s)), 0.031, 0x252737, 5
                )
                if not rider:
                    strut(
                        batch,
                        at(x + 0.29 * math.cos(t), 0, 0.365 + 0.29 * math.sin(t)),
                        at(x + 0.29 * math.cos(s), 0, 0.365 + 0.29 * math.sin(s)),
                        0.025,
                        0x85F56C,
                        5,
                    )
                if n % 3 == 0:
                    strut(batch, end, at(x, 0, 0.365), 0.009, 0xBFCBCD, 4)
        for (u, z), (v, h) in (
            ((-0.54, 0.365), (-0.18, 0.82)),
            ((-0.54, 0.365), (0, 0.38)),
            ((-0.18, 0.82), (0, 0.38)),
            ((0, 0.38), (0.33, 0.80)),
            ((-0.18, 0.82), (0.30, 0.68)),
            ((0.54, 0.365), (0.30, 0.88)),
            ((0.30, 0.88), (0.25, 1.05)),
        ):
            strut(batch, at(u, 0, z), at(v, 0, h), 0.04, 0x55C896)
        strut(batch, at(0.25, -0.21, 1.05), at(0.25, 0.21, 1.05), 0.027, 0xB1B7B6)
        batch.box(at(-0.18, 0, 0.83), (0.23, 0.15, 0.06), a, lin(0x30333C))
        if rider:
            shirt = rng.choice((0xEAA89F, 0x85B9D4, 0x9CC77C, 0xDDC980))
            for side in (-1, 1):
                knee = 0.18 if side > 0 else -0.02
                strut(batch, at(-0.18, side * 0.095, 0.96), at(knee, side * 0.115, 0.65), 0.079, 0x34364C)
                strut(
                    batch,
                    at(knee, side * 0.115, 0.65),
                    at(0.04, side * 0.13, 0.38 + side * 0.085),
                    0.06,
                    0xA78172,
                )
                strut(batch, at(-0.02, side * 0.15, 1.32), at(0.25, side * 0.17, 1.06), 0.045, 0xC7A186)
            strut(batch, at(-0.18, 0, 0.96), at(-0.03, 0, 1.34), 0.165, shirt, 9)
            batch.tube(at(0.02, 0, 1.34), 0.10, 0.115, 0.2, lin(0xBA9176), lin(0xDBB298), 8)
            batch.tube(at(0.02, 0, 1.52), 0.13, 0.09, 0.09, lin(shirt), lin(0xF7ECE2), 9)

    picnic_nights(k, art, lights, frame)
    # One origin-centred model supplies all the moving bike instances.
    bike(lambda x, y, z: (x, y, z), 0, cyclists, True)
    for d in (93, 1488, 3039, 4639, 6401, 8469):
        for j in range(5):
            at, a = frame(d + j * 1.45, -5.7, 0.95)
            bike(at, a, art)
            art.box(at(0.56, 0, 0), (0.28, 0.22, 0.48), a, lin(0x648E85))
            art.box(at(0.57, 0, 0.76), (0.26, 0.30, 0.215), a, lin(0x76B488))
            art.box(at(0.57, 0, 0.97), (0.266, 0.31, 0.021), a, lin(0xEFFFE3))
            art.box(at(0.57, 0, 0.99), (0.24, 0.28, 0.01), a, lin(0x253955))
            lights.box(at(-0.65, 0, 0.67), (0.08, 0.13, 0.06), a, lin(0xFF5253))
    for d in range(50, 8750, 41):
        for side in range(2):
            off = rng.uniform(-26, -12) if side == 0 else rng.uniform(-52, -36)
            at, a = frame(d + rng.uniform(-8, 8), off)
            h = rng.uniform(4.8, 8.5)
            strut(art, at(0, 0, -0.2), at(0.10, 0, h * 0.78), 0.20, 0x4D444B, 7)
            for b in range(4):
                t = b * math.tau / 4 + rng.uniform(-0.4, 0.4)
                dx, dy = math.cos(t) * 1.5, math.sin(t) * 1.5
                strut(art, at(0.05, 0, h * 0.40), at(dx, dy, h * 0.79), 0.09, 0x554B4A)
                pt = at(dx, dy, h * 0.64 + rng.uniform(-0.45, 0.45))
                shade = lin(rng.choice((0x345548, 0x416655, 0x354E48, 0x4D6857)))
                art.tube(pt, 0.48, 1.8, 1.05, lin(0x253B37), shade, 8)
                art.tube((pt[0], pt[1], pt[2] + 1.05), 1.8, 0.54, 1.55, shade, shade, 8, shade)
    for d in (105, 220, 1495, 1510, 3033, 4640, 6410, 8360, 8460):
        for j in range(5):
            at, a = frame(d + j * 2.8, -7.6 - rng.random() * 5)
            sitting = j % 3 == 0
            h = 0.47 if sitting else 0.82
            shirt = lin(rng.choice((0xDC827D, 0x799DB7, 0xDED187, 0x9C92B3)))
            if sitting:
                art.box(at(0, 0, 0.03), (0.38, 0.53, 0.42), a, lin(0x99654B))
                art.box(at(0, 0, 0.41), (0.42, 0.57, 0.045), a, lin(0xCE9559))
            for side in (-1, 1):
                knee = at(0.35 if sitting else 0.057, side * 0.1, 0.436)
                strut(art, at(0, side * 0.095, h), knee, 0.086, 0x394357)
                strut(art, knee, at(0.43 if sitting else 0, side * 0.12, 0.063), 0.068, 0x44416D)
                art.box(
                    at(0.49 if sitting else 0.05, side * 0.116, 0.032), (0.22, 0.13, 0.077), a, lin(0xB9D4F4)
                )
                strut(art, at(0, 0.155 * side, h + 0.395), at(0.04, 0.224 * side, h + 0.19), 0.065, 0xCA967B)
                strut(art, at(0.04, 0.224 * side, h + 0.19), at(0.24, 0.156 * side, h + 0.14), 0.054, 0xDEB097)
                strut(art, at(0, 0.122 * side, h + 0.39), at(0.03, 0.195 * side, h + 0.29), 0.088, 0xEAC5B8)
            art.tube(at(0, 0, h), 0.15, 0.21, 0.47, shirt, shirt, 8)
            art.tube(at(0, 0, h + 0.47), 0.105, 0.14, 0.25, lin(0xB78F78), lin(0xDDB59B), 8)
            art.tube(at(0, 0, h + 0.68), 0.15, 0.12, 0.11, lin(0x514044), lin(0x453540), 8)
