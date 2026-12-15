"""The Hardknott and Wrynose fells, with one continuous surface beneath the folded lane."""

import itertools
import math

from hardknott_herdwicks import PASTURE, flock
from hardknott_landmarks import landmarks
from hardknott_stone import Fells, shade
from hardknott_vegetation import fields, outcrops, vegetation
from worldkit import Painted, lin, smooth

LENGTH = 10300
TURNS = (
    (1030, 33),
    (2290, -31),
    (3440, 26),
    (4550, -27),
    (5510, 25),
    (6450, -22),
    (7130, 19),
    (7420, -15),
    (7710, 16),
    (8340, -24),
    (9130, 28),
)
PROFILE = (
    (0, 64),
    (750, 79),
    (1410, 97),
    (1760, 132),
    (2630, 158),
    (3260, 210),
    (3650, 226),
    (4280, 263),
    (5030, 279),
    (5280, 298),
    (6050, 310),
    (6800, 321),
    (7040, 336),
    (7200, 344),
    (7270, 363),
    (7330, 372),
    (7420, 399),
    (7530, 410),
    (7620, 435),
    (7890, 451),
    (8340, 393),
    (8910, 325),
    (9270, 263),
    (9860, 201),
    (10300, 175),
)


def watercourse(y, eastern):
    if eastern:
        return -796 + 42 * math.sin(y / 83) + 19 * math.cos(y / 29), 72 + 0.025 * (
            y - 1290
        )
    return -270 + 46 * math.sin(y / 103) + 18 * math.cos(y / 54), 35 + 0.028 * (y + 260)


def height_at_station(d):
    for (a, z), (b, h) in itertools.pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def bearing(d):
    angle = 0.13 + 0.073 * math.sin(d / 83) + 0.049 * math.cos(d / 49)
    for centre, r in TURNS:
        arc = (math.pi - 0.24) * abs(r)
        t = min(1, max(0, (d - centre) / arc + 0.5))
        angle += math.copysign(math.pi - 0.24, r) * t
    return angle


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = bearing(d)
        if i:
            angle = bearing(d - bc.STEP / 2)
            x += math.cos(angle) * bc.STEP
            y += math.sin(angle) * bc.STEP
        rows.append(
            {
                "x": x,
                "y": y,
                "z": height_at_station(d),
                "d": d,
                "h": h,
                "k": (bearing(d + 0.5) - bearing(d - 0.5)),
                "g": 100 * (height_at_station(d + 0.5) - height_at_station(d - 0.5)),
            }
        )
    return (
        rows,
        stages,
        length,
        sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length,
        0,
    )


def stations(r):
    """Extra cross sections where a four-metre step would show at the tyres."""
    for i, row in enumerate(r.s[:-1]):
        d = int(row["d"])
        n = (
            8
            if abs(row["k"]) > 0.018
            or any(abs(d - p) <= 6 for p, _ in PROFILE)
            or 188 <= d <= 196
            or 3264 <= d <= 3312
            else 1
        )
        for j in range(n):
            yield d + 4 * j / n
    yield r.s[-1]["d"]


def curve(r, d):
    # Parabolic vertical curves join each pair of gradients. The same
    # interpolation under the rider and its shadow lives in Course.pavedPlace.
    i = r.index(d)
    if not 0 < i < len(r.s) - 1:
        return 0
    a, b, c = r.s[i - 1 : i + 2]
    t = (d - b["d"]) / 4
    return 0.5 * (a["z"] - 2 * b["z"] + c["z"]) * (0.5 - abs(t)) ** 2


def lane(d):
    bend = min(1, abs(bearing(d + 1) - bearing(d - 1)) * 8)
    passing = sum(
        smooth(13, 4, abs(d - at))
        for at in (182, 948, 1800, 3276, 4562, 5920, 7080, 7905, 9680)
    )
    return (
        1.93
        + 0.142 * math.sin(d / 39)
        + 0.072 * math.sin(d * 0.47)
        + 0.584 * bend
        + 0.69 * passing
    )


def ribbon(batch, old, row):
    for i in range(len(row) - 1):
        a, b, c, d = old[i], old[i + 1], row[i + 1], row[i]
        batch.quad(a[0], b[0], c[0], d[0])
        batch.colours.extend((a[1], b[1], c[1], d[1]))
        if batch.uvs is not None:
            batch.uvs.extend((a[2], b[2], c[2], d[2]))


def road(r, st, length, col, bc):
    asphalt = bc.Builder("Road", "asphalt")
    asphalt.colours = []
    asphalt.uvs = []
    old = None
    for d in stations(r):
        width = lane(d)
        z = curve(r, d) + 0.014
        growth = math.sin(d / 21) + 0.37 * math.cos(d / 7) + 0.28 * math.sin(d * 1.73)
        turf = smooth(0.32, 0.89, growth) * smooth(
            0.062, 0.018, abs(bearing(d + 1) - bearing(d - 1))
        )
        # Worn wheel paths either side of a ragged strip of turf.
        centre = 0.033 + 0.097 * turf
        drift = 0.048 * math.sin(d * 0.51)
        grit = 0.11 + 0.072 * math.cos(d * 0.966)
        centre_tone = mix(lin(0x515153), lin(0x7C843B), turf)
        wet = 0.89 + 0.11 * math.sin(d * 0.12) + 0.07 * math.cos(d * 0.21)
        row = []
        for u, tone in (
            (width + grit, lin(0x95876A)),
            (width, lin(0x817B72)),
            (width - 0.073, lin(0x565759)),
            (1.31, lin(0x5F6062)),
            (0.855, lin(0x777776)),
            (0.38, lin(0x595A5D)),
            (centre + drift, centre_tone),
            (-centre + drift, centre_tone),
            (-0.41, lin(0x555558)),
            (-0.876, lin(0x757474)),
            (-1.32, lin(0x606063)),
            (-width + 0.061, lin(0x575657)),
            (-width, lin(0x777369)),
            (-width - grit * 1.2, lin(0x9B8E71)),
        ):
            edge = abs(u) > width
            # Keep the centre flat. A shallow drainage fall takes the tar
            # down to the grass without a vertical drop on the corner.
            fall = 0.033 * min(1, max(0, (abs(u) - 1.32) / 1.38))
            colour = shade(tone, wet)
            if 192.71 <= d <= 195.29 and abs(u) < 2.1:
                colour = lin(0x27292C)
            row.append((r.pos(d, u, z - fall - (0.006 if edge else 0)), colour, (u, d)))
        if old:
            ribbon(asphalt, old, row)
        old = row
    # The broken inside corner of a tar repair, not a strip of road paint.
    for at, side in (
        (1047, 0.4),
        (1460, -0.51),
        (3237, 0.45),
        (5288, -0.37),
        (7000, 0.32),
        (7418, -0.17),
        (7437, 0.48),
        (9204, 0.36),
        (9893, 0.21),
    ):
        old = None
        for j in range(19):
            d = at + 0.5 * j
            shift = side + 0.17 * math.cos(0.36 * j)
            span = min(0.95, 0.19 + j * 0.45, 1.64 - 0.08 * j)
            row = []
            for sign in (1, -1):
                u = shift + sign * span * (1 + 0.083 * math.sin(j * 3.7 + sign))
                row.append((r.pos(d, u, curve(r, d) + 0.026), lin(0x48494B), (u, d)))
            if old:
                ribbon(asphalt, old, row)
            old = row
    asphalt.build(col)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def turf_at(x, y, z):
    """The high bracken runs in broad bands, lighter on exposed shoulders."""
    folds = math.sin(x / 33 + y / 17) + math.sin(x / 13 - y / 19)
    browning = 178 + 61 * math.sin(x / 170 + y / 95) + 15 * folds
    exposed = math.sin(x / 41) + 0.73 * math.cos(y / 28) + 0.28 * math.sin((x + y) / 11)
    green = mix(lin(0x697A45), lin(0x95A856), 0.5 + 0.24 * folds)
    rust = mix(lin(0x756E3D), lin(0xB47C43), 0.5 + 0.22 * folds)
    tone = mix(green, rust, smooth(browning - 19, browning + 43, z))
    tone = mix(tone, lin(0x827963), smooth(0.76, 1.61, exposed) * smooth(192, 349, z))
    # Low pasture continues down the sheltered run into the Duddon.
    tone = mix(tone, green, smooth(1600, 1710, y) * smooth(280, 150, z))
    return shade(
        tone,
        0.92 + 0.135 * math.cos(x / 57 - y / 24) + 0.107 * math.sin(x / 22 + y / 53),
    )


def land(road, col, theme, bc):
    floor = bc.Builder("FellGround", "terrain")
    floor.colours = []
    floor.uvs = []
    rows = road.s
    # Interpolate the elevation of consecutive traverses at this easting. Extending
    # the ends of each traverse avoids a vertical jump at its hairpin apex.
    from bisect import bisect_left

    centre_stations = [0] + [d for d, _ in TURNS] + [LENGTH]
    traverses = []
    for a, b in itertools.pairwise(centre_stations):
        points = sorted(rows[road.index(a) : road.index(b) + 1], key=lambda p: p["x"])
        traverses.append(([p["x"] for p in points], points))
    sections = {}

    def section(x):
        if x in sections:
            return sections[x]
        levels = []
        for xs, points in traverses:
            j = max(1, min(len(xs) - 1, bisect_left(xs, x)))
            a, b = points[j - 1 : j + 1]
            t = min(1, max(0, (x - a["x"]) / max(0.001, b["x"] - a["x"])))
            levels.append(
                (a["y"] + (b["y"] - a["y"]) * t, a["z"] + (b["z"] - a["z"]) * t)
            )
        levels.sort()
        if x == int(x):
            sections[x] = levels
        return levels

    def height(x, y):
        levels = section(x)
        j = max(1, min(len(levels) - 1, bisect_left(levels, (y, -1e9))))
        a, b = levels[j - 1 : j + 1]
        if y < a[0]:
            base = a[1] - 0.38 * (a[0] - y)
        elif y > b[0]:
            base = b[1] + 0.28 * (y - b[0])
        else:
            base = a[1] + (b[1] - a[1]) * (y - a[0]) / max(1, b[0] - a[0])
        _, i, dist = road.tree.find((x, y, 0))
        p = rows[i]
        envelope = smooth(8, 29, dist)
        relief = smooth(16, 70, dist)
        # A tilted plane below the road keeps the coarse triangles out
        # of the way, even under the outside of the hairpins.
        rise = math.cos(p["h"]) * (x - p["x"]) + math.sin(p["h"]) * (y - p["y"])
        floor = p["z"] + max(-2, min(2, rise * p["g"] * 0.01)) - 0.76 - 0.049 * dist
        # Short broken summits, not a continuous cliff on the horizon.
        hill = (
            6 * math.sin(x / 63 + y / 54)
            + 5 * math.sin(y / 37 - x / 77)
            + 1.55 * math.cos(y / 13 + x / 32)
        )
        hill += smooth(39, 250, dist) * (
            25 * math.cos(x / 109 - y / 151) + 34 * math.sin(y / 127 + x / 75)
        )
        terrace = base - 1 + relief * hill
        z = floor * (1 - envelope) + terrace * envelope
        eastern = y > 900
        low, high = (1260, 1930) if eastern else (-310, 545)
        if low - 160 < y < high + 160:
            sx, level = watercourse(y, eastern)
            offset = abs(x - sx)
            amount = min(1, max(0, (dist - 20) / 45)) * max(
                0, min(1, (y - low + 160) / 160, (high + 160 - y) / 160)
            )
            mix = amount * max(0, min(1, (265 - offset) / 170))
            floor = level - 1.1 + max(0, offset - 5) * 0.092
            z = z * (1 - mix) + floor * mix
        return z

    # A gently tilted shelf beneath the fort. Below the spur, restore the
    # road cutting. A second smaller shelf carries the farm and its yard.
    ground_height = height

    def shelf(station, left, start, end, width, grade):
        x, y, z = road.pos(station, left)
        sn, cs = math.sin(bearing(station)), math.cos(bearing(station))

        def fit(px, py, below):
            u = cs * (px - x) + sn * (py - y)
            v = cs * (py - y) - sn * (px - x)
            blend = (
                smooth(start - 13, start, u)
                * smooth(end + 13, end, u)
                * smooth(-6, -1, v)
                * smooth(width + 15, width, v)
            )
            if blend == 0:
                return below
            _, _, dist = road.tree.find((px, py, 0))
            blend *= smooth(4, 8, dist)
            return below * (1 - blend) + blend * (z + 0.21 + grade * u + 0.024 * v)

        return fit

    garrison = shelf(3298, 9, -40, 27, 53, 0.038)
    croft = shelf(153, 9, -18, 23, 24, 0.017)

    def height(x, y):
        return croft(x, y, garrison(x, y, ground_height(x, y)))

    step = 9
    xs = range(
        int(min(s["x"] for s in rows)) - 450, int(max(s["x"] for s in rows)) + 450, step
    )
    ys = range(
        int(min(s["y"] for s in rows)) - 420, int(max(s["y"] for s in rows)) + 440, step
    )
    previous = None
    for y in ys:
        current = []
        for x in xs:
            z = height(x, y)
            current.append(((x, y, z), turf_at(x, y, z), (x / 12, y / 12 + z / 45)))
        if previous:
            ribbon(floor, previous, current)
        previous = current
    floor.build(col)
    # Worn lip, green sheep pasture, gully, then the exposed fell. Extend
    # the final strip into the terrain so no daylight shows below the shelf.
    shoulders = bc.Builder("FellVerge", "terrain")
    shoulders.colours = []
    # Near the grazing ewes the shelf carries soft contact shadows.
    # Insert the extra vertices in short patches of pasture only.
    sampling = set(stations(road))
    for station, _, _, _ in PASTURE:
        sampling.update(math.floor(station) + i * 0.25 for i in range(-6, 12))

    def shoulder_row(d, side, nearby):
        row = []
        base = curve(road, d)
        rust = math.sin(0.082 * d + side) * 0.44 + 0.5
        edge = lane(d)
        pasture = (3.85, 4.17, 4.43, 4.66, 4.87, 5.14) if nearby else ()
        for j, offset in enumerate(
            (edge - 0.36, edge + 0.14, 3.4, *pasture, 5.5, 8.8, 12.8, 14.4)
        ):
            x, y, z = road.pos(d, side * offset)
            if offset <= 5.5:
                high = z + base - 0.026 - (0.009 if j == 0 else 0)
                tone = (
                    lin(0x968967) if j < 2 else mix(lin(0x64753F), lin(0x9E975B), rust)
                )
            else:
                high = height(x, y)
                if offset == 8.8:
                    high = 0.49 * high + 0.51 * (z - 0.026)
                if offset == 14.4:
                    high -= 2.1
                tone = turf_at(x, y, high)
                if offset == 8.8:
                    # Let the pale grass fade into the bracken on either
                    # side of the lane instead of leaving a straight seam.
                    blend = 0.35 + 0.19 * math.sin(x / 3.23 + y / 6.1)
                    tone = mix(tone, mix(lin(0x64753F), lin(0x9E975B), rust), blend)
            # A worn approach breaks into twin tracks at the Roman gate.
            # Let the stonework cast a narrow shadow across the turf.
            if side > 0 and 3285 < d < 3310:
                arc = smooth(3.2, 7.6, offset)
                fork = min(abs(d - 3298 - 2 * arc), abs(d - 3298 + 2 * arc))
                worn = smooth(
                    1.51, 0.47, fork + 0.25 * math.sin(d * 3 + offset)
                ) * smooth(11.5, 8, offset)
                tone = mix(tone, lin(0xC0AB84), 0.81 * worn)
            # Small changes of grass and moisture on each verge.
            noise = (
                0.92
                + 0.129 * math.sin(x / 1.93 - y / 2.5)
                + 0.082 * math.cos(x / 1.21 + y / 2.72)
            )
            if side > 0 and 3274 < d < 3322:
                contact = min(abs(d - q) for q in (3294, 3298, 3302))
                density = max(
                    smooth(1.73, 0.63, contact), smooth(4.6, 6.2, abs(d - 3298))
                )
                noise *= 1 - 0.69 * density * smooth(2.5, 0.36, abs(offset - 9))
            for m, left, a in nearby:
                u, v = d - m, side * offset - left
                dx = u * math.cos(a) + v * math.sin(a)
                dy = v * math.cos(a) - u * math.sin(a)
                noise *= 1 - 0.86 * math.exp(-1.7 * dx * dx - 5.06 * dy * dy)
            row.append(((x, y, high), shade(tone, noise)))
        if side > 0:
            row.reverse()

        return row

    samples = sorted(sampling)
    for side in (-1, 1):
        old = None
        detailed = False
        for a, b in itertools.pairwise(samples):
            nearby = [
                (m, l, angle)
                for m, l, angle, _ in PASTURE
                if a - 2 < m < b + 2 and side * l > 0
            ]
            if old is None or detailed != bool(nearby):
                old = shoulder_row(a, side, nearby)
            row = shoulder_row(b, side, nearby)
            ribbon(shoulders, old, row)
            detailed = bool(nearby)
            old = row
    shoulders.build(col)
    # Extend the native height field beneath the distant ranges. The coarse outer
    # triangles meet the same edge heights as the fine terrace grid.
    horizon = bc.Builder("FellFar", "terrain")
    horizon.colours = []
    edges = [
        [(x, ys[0]) for x in xs],
        [(xs[-1], y) for y in ys],
        [(x, ys[-1]) for x in reversed(xs)],
        [(xs[0], y) for y in reversed(ys)],
    ]
    for edge in edges:
        old = [(x, y, height(x, y) - 0.12) for x, y in edge]
        for extension in (42, 130, 270, 480, 760, 1100, 1550, 2200, 3200, 4700):
            row = []
            for x, y in edge:
                dx, dy = x - 100, y - 810
                length = math.hypot(dx, dy)
                xx = x + extension * dx / length
                yy = y + extension * dy / length
                base = (
                    45
                    + 55 * (1 + math.sin(xx / 490) * math.cos(yy / 386))
                    + 17 * math.sin(xx / 149 + yy / 164)
                )
                f = 1 - math.exp(-extension / 190)
                z = height(x, y) * (1 - f) + base * f
                row.append((xx, yy, z - 0.22))
            for j in range(len(row) - 1):
                corners = (old[j], row[j], row[j + 1], old[j + 1])
                horizon.quad(*corners)
                for xx, yy, zz in corners:
                    tint = (
                        0x798267
                        if math.sin(xx / 169) + math.cos(yy / 195) > 0.2
                        else 0x738358
                    )
                    horizon.colours.append(lin(tint))
            old = row
    horizon.build(col)

    river = bc.Builder("Esk and Duddon", "terrain")
    river.colours = []
    for low, high, eastern in ((-298, 538, False), (1268, 1925, True)):
        old = None
        for y in range(low, high, 3):
            x, z = watercourse(y, eastern)
            width = 3 + 0.7 * math.cos(y / 37)
            row = ((x - width, y, z), (x + width, y, z))
            if old:
                river.quad(old[0], old[1], row[1], row[0])
                river.colours.extend([lin(0x829FA7)] * 4)
            old = row
    river.build(col)
    return None, height


def skyline(k):
    highland = Painted(k, "peaks")
    highland.b.name = "ScafellRange"
    # Model the Scafell group and the surrounding Borrowdale volcanic ridges in fixed space.
    for cx, cy, rx, ry, high in (
        (-2950, 1970, 1950, 1210, 690),
        (-2780, 2600, 1190, 1280, 795),
        (-1900, 3060, 1140, 980, 810),
        (-940, 3270, 1450, 1230, 777),
        (1270, 3100, 1410, 1350, 624),
        (2600, 1450, 1560, 1520, 730),
        (2420, -540, 1360, 994, 558),
        (-1320, -2370, 1660, 1360, 520),
    ):
        high *= 0.68
        old = None
        for n in range(15, 0, -1):
            f = n / 15
            row = []
            for j in range(65):
                a = j * math.tau / 64
                spur = (
                    1
                    + 0.18 * math.sin(3 * a + 0.2 * cy)
                    + 0.12 * math.cos(7 * a + cx)
                    + 0.05 * math.sin(11 * a)
                )
                z = (
                    -45
                    + high * (1 - f**1.3)
                    + 83 * math.sin(5 * a + cx) * math.sin(f * math.pi)
                    + 51 * math.cos(8 * a) * f * (1 - f)
                    + 21 * math.sin(13 * a + f * 4) * math.sin(f * math.pi)
                )
                row.append(
                    (
                        cx + rx * f * spur * math.cos(a),
                        cy + ry * f * spur * math.sin(a),
                        z,
                    )
                )
            if old:
                for j in range(64):
                    corners = (old[j], old[j + 1], row[j + 1], row[j])
                    highland.face(corners, tuple(ridge_colour(*pt) for pt in corners))
            old = row
        for j in range(64):
            corners = (old[j], old[j + 1], (cx, cy, high - 43))
            highland.face(corners, tuple(ridge_colour(*pt) for pt in corners))
    # Far vistas are fixed in map space. Their near geometric foothills supply parallax.
    for material, name, cx, cy, span, bottom, top in (
        ("lamp-red", "EskdaleVale", -2050, 600, 5400, -660, 1080),
        ("lamp-green", "ScafellPikes", 2300, 1420, 5900, -610, 1260),
    ):
        panorama = k.B[material]
        panorama.name = name
        panorama.uvs = []
        dx, dy = cx - 140, cy - 920
        distance = math.hypot(dx, dy)
        ux, uy = -dy / distance, dx / distance
        panorama.quad(
            (cx + ux * span / 2, cy + uy * span / 2, bottom),
            (cx - ux * span / 2, cy - uy * span / 2, bottom),
            (cx - ux * span / 2, cy - uy * span / 2, top),
            (cx + ux * span / 2, cy + uy * span / 2, top),
        )
        panorama.uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
    clouds = k.B["cypress"]
    clouds.name = "FellMist"
    clouds.uvs = []
    for cx, cy, cz, width in (
        (-2450, 1940, 540, 1270),
        (-1760, 2530, 545, 1230),
        (-720, 2950, 585, 1610),
        (1600, 2570, 475, 1260),
        (2020, 910, 430, 1080),
        (-2100, 600, 380, 940),
    ):
        towards = math.atan2(cy - 830, cx - 120) + math.pi / 2
        dx = width * math.cos(towards) / 2
        dy = width * math.sin(towards) / 2
        clouds.quad(
            (cx - dx, cy - dy, cz - 96),
            (cx + dx, cy + dy, cz - 96),
            (cx + dx, cy + dy, cz + 190),
            (cx - dx, cy - dy, cz + 190),
        )
        clouds.uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])


def ridge_colour(x, y, z):
    shade_at_point = (
        0.94 + 0.12 * math.sin(x / 140 + y / 77) + 0.06 * math.cos(y / 92 - x / 71)
    )
    c = mix(lin(0x748166), lin(0x667987), smooth(110, 390, z))
    return shade(c, shade_at_point)


def scenery(k):
    f = Fells(k, bearing)
    skyline(k)
    landmarks(k, f)
    flock(f, k)
    fields(f)
    outcrops(f)
    vegetation(f)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road,
    "land": {"mid": 0x768151},
    "terrain": {"sea": False},
    "haze": 0xB3BFC1,
    "sky": [0xB5C3C5, 0xCDD1CA, 0xABB8BC, 0x82939E, 0x657B8D],
    "light": [0xFFEDD4, 1.48],
    "fill": [0xE4E4DF, 0x9D987D],
    "sun_altitude": 0.48,
    "sun_azimuth": 2.4,
    "chunks": {"FellVerge": 2, "HerdwickHead": 3},
    "disc_radius": 46,
    "palette": {"asphalt": 0x535454},
}
