"""Queen Kaʻahumanu Highway, its coastal lava bench and the Aliʻi Drive finish."""

import bisect
import math
import sys

from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.085 * math.sin(d / 660)
        + 0.055 * math.cos(d / 210)
        + 0.62 * (smooth(6100, 7040, d) - smooth(7520, 8490, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    z = 125
    joins = []
    for stage in stages:
        grade = (stage["level"] - mean) * 0.006
        joins.append((stage["from"], stage["to"], z, grade))
        z += grade * (stage["to"] - stage["from"])
    rows = []
    x = y = 0
    for i in range(math.ceil((bc.LEAD_IN + length + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, base, grade = next((j for j in joins if d < j[1]), joins[-1])
        rows.append(
            {
                "x": x,
                "y": y,
                "z": base + grade * (max(a, min(b, d)) - a),
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "d": d,
                "g": grade * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP / 2))
        y += bc.STEP * math.sin(bearing(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.6


def surface(road, stages, length, col, theme):
    bc = sys.modules[type(road).__module__]
    pavement = bc.Builder("Road", "asphalt")
    paint = bc.Builder("RoadPaint", "paint")
    pavement.colours = []
    paint.colours = []
    for i, p in enumerate(road.s[:-1]):

        def strip(mesh, a, b, height, tone, i=i):
            mesh.quad(
                road.at(i, a, height),
                road.at(i + 1, a, height),
                road.at(i + 1, b, height),
                road.at(i, b, height),
            )
            mesh.colours.extend([lin(tone)] * 4)

        d = p["d"]
        strip(pavement, -6.1, 6.1, 0, 0x494D56)
        if d < 9496:
            for side in (-1, 1):
                for a, b, h, c in (
                    (0.052, 0.167, 0.023, 0xF9BB23),
                    (3.56, 3.70, 0.02, 0xF4EFD9),
                    (5.91, 6.10, 0.014, 0x343338),
                ):
                    strip(paint, min(a * side, b * side), max(a * side, b * side), h, c)
        else:
            strip(paint, -4.38, 4.38, 0.023, 0x242737)
            for side in (-1, 1):
                a, b = sorted((side * 4.38, side * 5.80))
                strip(paint, a, b, 0.023, 0xDA3037)
                x = side * 4.38
                tooth = [
                    road.at(i, x, 0.032),
                    road.at(i + 1, x, 0.032),
                    road.pos(d + 2, side * 3.81, 0.032),
                ]
                paint.tri(*tooth[::-side])
                paint.colours.extend([lin(0xDA3037)] * 3)
    pavement.build(col)
    return paint.build(col)


def cove(d):
    return smooth(5960, 7100, d)


def town(d):
    return max(smooth(4610, 4810, d) - smooth(5100, 5350, d), smooth(8970, 9290, d))


def coast_distance(d):
    return 182 - 150 * cove(d) + (7 * math.sin(d / 23) + 3 * math.cos(d / 9)) * (1 - town(d))


# Compress the relief of the waterline as well as the distances between bays.
# Leave a shelf on either side of each cove for the beacon and the town.
def bench(d, off, base):
    t = town(d)
    a = abs(off)
    fold = (1 - t) * smooth(10, 30, a)
    waves = (
        1.4 * math.sin(d / 37 + off / 19)
        + 0.86 * math.sin(d / 8 - off / 11)
        + 0.56 * math.cos(d / 16 + off / 5)
    )
    z = base - 0.19 + fold * waves
    if off < 0:
        cut = smooth(1440, 1500, d) - smooth(1586, 1650, d)
        z += cut * (smooth(7, 14, a) - smooth(17, 31, a)) * (4.7 + 0.26 * math.sin(d / 7))
        z += smooth(26, 180, a) * (9 + 5 * math.sin(d / 97) + 4 * math.cos(d / 61)) * (1 - 0.62 * t)
        z += smooth(110, 590, a) * (64 + 27 * math.sin(d / 162 + off / 94)) + smooth(250, 1620, a) * 90
        return z
    coast = coast_distance(d)
    shelf = max(11, coast * 0.52)
    hollow = smooth(6980, 7160, d) - smooth(7530, 7710, d)
    fall = smooth(shelf * (1 - hollow) + 8.3 * hollow, coast * (1 - 0.29 * hollow), off)
    return z + fall * (base - 7.3 - z)


def land(road, col, theme, bc):
    mesh = bc.Builder("KonaLava", "terrain")
    mesh.colours = []
    centres = [p["x"] for p in road.s]

    def height_at(x, y):
        i = min(len(centres) - 1, bisect.bisect_left(centres, x))
        for _ in range(3):
            p = road.s[i]
            along = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
            i = road.index(p["d"] + along)
        p = road.s[i]
        along = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
        offset = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        return bench(p["d"] + along, offset, p["z"] + p["g"] * 0.01 * along)

    last = None
    for i in range(0, len(road.s), 2):
        p = road.s[i]
        d = p["d"]
        coast = coast_distance(d)
        row = []
        for off in (
            -1620,
            -780,
            -390,
            -240,
            -150,
            -82,
            -48,
            -31,
            -17,
            -14,
            -11,
            -9,
            -7,
            -6,
            6,
            8,
            11,
            max(11.75, coast * 0.56),
            coast * 0.79,
            coast,
            coast + 10,
        ):
            x, y, _ = road.at(i, off)
            streak = math.sin(d / 45 + off / 14) + 0.5 * math.cos(d / 28 - off / 5)
            pasture = (3610 < d < 5600 and abs(off) > 11) or town(d) > 0.5
            if pasture:
                tone = 0x7D923C if streak > 0.2 else 0xBCA762 if streak > -0.45 else 0x728343
            else:
                tone = 0x725348 if streak > 0.67 else 0x383440 if streak > -0.55 else 0x242330
            if 1450 < d < 1640 and -21 < off < -6:
                tone = 0x262332 if streak < 0.25 else 0x17192A
            if off < -55:
                tone = 0x665A4E if streak > 0.39 else 0x617046 if pasture else 0x504655
            if off < -299:
                tone = 0x637773 if streak > 0.11 else 0x495666
            row.append(((x, y, bench(d, off, p["z"])), lin(tone)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                mesh.quad(a[0], e[0], c[0], b[0])
                mesh.colours.extend((a[1], e[1], c[1], b[1]))
        last = row
    return mesh.build(col), height_at


def island(k):
    # Fragmented, narrow shelves and two bands of foam turn with the road.
    ocean = Painted(k, "sea")
    last = None
    for d in range(-80, 10061, 8):
        coast = coast_distance(d)
        row = []
        for radius, up, tone in (
            (-9, 0, 0x23888C),
            (-1, 0.17, 0xCCF8EF),
            (1, 0, 0x65D3C4),
            (6, 0.02, 0x29AFAE),
            (18, 0, 0x138CAC),
            (58, 0, 0x156196),
            (175, 0, 0x135485),
            (480, 0, 0x577F98),
        ):
            row.append((k.road.pos(d, coast + radius, up - 5.9), lin(tone)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                ocean.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        last = row
        if d > 6670:
            for _ in range(3):
                off = coast + k.rng.uniform(-2, 13)
                x, y, z = k.road.pos(d + k.rng.uniform(-5, 5), off, -5.82)
                r = k.rng.uniform(1, 5)
                ocean.face(
                    (
                        (x - r, y, z),
                        (x, y - r * 0.48, z + 0.18),
                        (x + r, y, z + 0.05),
                        (x + 0.7, y + 0.4, z + 0.34),
                    ),
                    tuple(map(lin, (0x1599AB, 0xF8FFFF, 0x3BBAAE, 0xC6F4EB))),
                )
                if off < coast + 6 and r > 2.8:
                    ocean.tube(
                        (x, y, z - 1),
                        r * 0.65,
                        r * 0.42,
                        1.56,
                        lin(0x151C28),
                        lin(0x383543),
                        6,
                        lin(0x504950),
                    )

    # Three broad, fixed volcanic profiles. The nearer ridges hide part of the high plateau.
    peaks = Painted(k, "peaks")
    for cx, cy, rx, ry, h, tone in (
        (7900, -2200, 3900, 2040, 770, 0x607383),
        (11340, -4650, 7500, 3980, 1090, 0x8193A0),
        (15200, -2600, 5200, 2820, 1530, 0x99A8B0),
    ):
        prev = None
        for scale, up in (
            (1.16, -0.27),
            (1, 0),
            (0.81, 0.18),
            (0.62, 0.44),
            (0.43, 0.68),
            (0.27, 0.82),
            (0.13, 0.94),
            (0.045, 0.98),
            (0.001, 1),
        ):
            ring = []
            for j in range(84):
                a = j * math.tau / 84
                cut = 1 + 0.047 * math.sin(5 * a) + 0.022 * math.cos(9 * a) + 0.022 * math.sin(25 * a + up)
                ring.append(
                    (
                        cx + rx * scale * cut * math.cos(a),
                        cy + ry * scale * cut * math.sin(a),
                        84 + h * (up + 0.03 * math.sin(7 * a) * scale + 0.012 * math.cos(28 * a + up)),
                    )
                )
            if prev:
                for j in range(84):
                    n = (j + 1) % 84
                    shape = (prev[j], prev[n], ring[n], ring[j])
                    colours = []
                    for x, y, z in shape:
                        light = 0.91 + 0.07 * math.sin(x / 204 + y / 421) + 0.04 * math.cos(x / 62 - y / 94)
                        shade = smooth(85, h * 0.85, z)
                        colours.append(
                            tuple(
                                v * (1 - shade) + w * shade * light
                                for v, w in zip(lin(0x768593)[:3], lin(tone)[:3])
                            )
                            + (1,)
                        )
                    peaks.face(shape, colours)
            prev = ring


def lava(k, art):
    # Broken, angular clinker in the cut, overlapping ropes along the low shelves.
    rng = k.rng
    for d in range(0, 9200, 4):
        if town(d) > 0.11 or 3650 < d < 5460:
            continue
        side = rng.choice((-1, 1))
        if side < 0 and 1440 < d < 1640:
            side = 1
        off = side * rng.uniform(8.2, 18)
        x, y, _ = k.road.pos(d, off)
        z = k.height_at(x, y)
        jagged = math.sin(d / 90 + off * 0.17) > -0.18
        r = min((abs(off) - 6.3) * 0.82, rng.uniform(0.69, 3.1))
        shade = lin(rng.choice((0x332D32, 0x413942, 0x342E37, 0x57362D)))
        top = lin(rng.choice((0x62565A, 0x575055, 0x403B45, 0x93543E)))
        p = []
        for j in range(7):
            a = j * math.tau / 7
            rim = r * rng.uniform(0.65, 1.07)
            bx, by = x + rim * math.cos(a), y + rim * 0.71 * math.sin(a)
            h = r * (rng.uniform(0.11, 0.68) if jagged else rng.uniform(0.01, 0.09))
            p.append(((bx, by, z - r * 0.5), (x + (bx - x) * 0.84, y + (by - y) * 0.86, z + h)))
        cap = (x + r * 0.14, y - r * 0.11, z + r * (0.79 if jagged else 0.112))
        for (a, b), (c, e) in zip(p, p[1:] + p[:1]):
            art.face((a, c, e, b), (shade, shade, top, shade))
            art.face((b, e, cap), (shade, top, top))
        if not jagged:
            for j in range(-2, 3):
                u = x + j * r * 0.17
                art.face(
                    (
                        (u - 0.09 * r, y - 0.32 * r, z + 0.103 * r),
                        (u + 0.03 * r, y + 0.04 * r, z + 0.124 * r),
                        (u - 0.09 * r, y + 0.36 * r, z + 0.11 * r),
                        (u - 0.06 * r, y, z + 0.15 * r),
                    ),
                    (shade, top, shade, lin(0x847A74)),
                )
        if rng.random() < 0.46:
            for _ in range(9):
                a = rng.random() * math.tau
                dx, dy = 0.56 * math.cos(a), 0.56 * math.sin(a)
                ax, ay = x + r * 0.79 + dx, y + dy
                art.face(
                    (
                        (ax - 0.11, ay, z - 0.4),
                        (ax + 0.11, ay, z - 0.4),
                        (ax + dx + 0.56, ay + dy, z + rng.uniform(0.32, 1.35)),
                    ),
                    (shade, lin(0x9A793D), lin(0xF0D28B)),
                )


def fragments(k, art):
    # Gravelly toes of flows between the larger outcrops. Vary the spill direction
    # and cluster size instead of lining the road with equally spaced boulders.
    rng = k.rng
    for d in range(18, 9180, 13):
        if town(d) > 0.12 or 3670 < d < 5450:
            continue
        side = rng.choice((-1, 1))
        if side < 0 and 1420 < d < 1650:
            continue
        off = rng.uniform(7.57, 14.1)
        count = rng.randint(4, 12)
        for j in range(count):
            station = d + j * 0.83 + rng.uniform(-0.65, 0.54)
            edge = side * (off + rng.uniform(-0.53, 1.28))
            r = rng.uniform(0.16, 0.68)
            x, y, _ = k.road.pos(station, edge)
            z = k.height_at(x, y)
            a = (x - r, y - r * 0.67, z - 0.33)
            b = (x + r * 1.33, y - r * 0.7, z - 0.29)
            c = (x + r * 0.72, y + r * 0.65, z - 0.26)
            e = (x - r * 0.87, y + r * 0.52, z - 0.25)
            p = (x - r * 0.52, y, z + r * rng.uniform(0.24, 0.81))
            q = (x + r * 0.54, y + 0.042, z + r * rng.uniform(0.32, 0.74))
            base = lin(0x1F1B27)
            top = lin(rng.choice((0x564F56, 0x352D36, 0x55423C, 0x7D5E49)))
            art.face((a, b, q, p), (base, base, top, top))
            art.face((b, c, q), (base, base, top))
            art.face((c, e, p, q), (base, base, top, top))
            art.face((e, a, p), (base, base, top))


def coral(k, art):
    # Face the rider looking across the road. Each glyph is built from loose stones.
    alphabet = {
        "K": ("101", "110", "100", "110", "101"),
        "O": ("111", "101", "101", "101", "111"),
        "N": ("1001", "1101", "1011", "1001", "1001"),
        "A": ("010", "101", "111", "101", "101"),
        "G": ("111", "100", "101", "101", "111"),
        "I": ("111", "010", "010", "010", "111"),
    }
    for end, message in ((1562, "GO"), (1550, "KONA"), (1528, "KAI")):
        for j, char in enumerate(message):
            for row, bits in enumerate(alphabet[char]):
                for col, bit in enumerate(bits):
                    if bit != "1":
                        continue
                    d = end - j * 4.35 - col * 0.936 + k.rng.uniform(-0.064, 0.064)
                    off = -13.02 + row * 0.97 + k.rng.uniform(-0.091, 0.091)
                    x, y, _ = k.road.pos(d, off)
                    z = k.height_at(x, y)
                    r = k.rng.uniform(0.41, 0.52)
                    art.tube(
                        (x, y, z - 0.62), r, r * 0.86, 0.78, lin(0xD6C7AB), lin(0xFFEFCC), 6, lin(0xFFF9DF)
                    )
                    art.tube(
                        (x, y, z + 0.155),
                        r * 0.86,
                        r * 0.46,
                        0.15,
                        lin(0xF5E0BD),
                        lin(0xFFF7E0),
                        6,
                        lin(0xFFFCED),
                    )


def coconut(art, rng, x, y, z, height):
    # Shallow, ringed bend below the crown. A pair of long ribbons and a fringe of
    # hanging leaflets give the high fronds a very different outline from the low ones.
    rotation = rng.random() * math.tau
    previous = None
    for j in range(12):
        t = j / 11
        radius = 0.266 - 0.108 * t + 0.028 * (j % 2) + 0.093 * (j == 0)
        cx = x + math.cos(rotation) * 1.32 * t * t
        cy = y + math.sin(rotation) * 1.32 * t * t
        crown = z + height * t
        row = []
        for k in range(7):
            a = k * math.tau / 7
            row.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius, crown))
        if previous:
            for k in range(7):
                n = (k + 1) % 7
                shade = lin(0x664B3B if j % 2 else 0x675040)
                light = lin(0xA88767 if j % 2 else 0x947055)
                art.face((previous[k], previous[n], row[n], row[k]), (shade, shade, light, light))
        previous = row

    for n in range(13):
        a = rotation + 2.4 * n
        dx, dy = math.cos(a), math.sin(a)
        reach = rng.uniform(3.45, 4.42) if n < 9 else rng.uniform(2.55, 3.24)
        lift = 2.36 + 0.122 * n
        bend = 4.84 - 0.277 * n
        base = lin(0x16482B if n > 2 else 0x544326)
        top = lin(rng.choice((0x84A644, 0x50893B, 0xA3B64D)) if n > 2 else 0x947135)
        mid = lin(0x3A732A if n > 2 else 0x80612D)

        def tip(u, lateral=0, drop=0, dx=dx, dy=dy, reach=reach, lift=lift, bend=bend):
            return (
                cx + dx * u * reach - dy * lateral,
                cy + dy * u * reach + dx * lateral,
                crown + lift * u - bend * u * u - drop,
            )

        for j in range(7):
            u = j / 7
            v = (j + 1) / 7
            art.face((tip(u, -0.056), tip(v, -0.046), tip(v, 0.046), tip(u, 0.056)), (mid, top, top, mid))
            spread = 0.51 * math.sin(math.pi * (0.07 + u * 0.86))
            for side in (-1, 1):
                width = spread * rng.uniform(0.82, 1.22)
                fin = tip(min(1, v + 0.07), side * width, 0.14 + width * 0.56)
                blade = (tip(u), tip(v), fin, tip(v - 0.073, side * width * 0.83, 0.21 + width * 0.46))
                art.face(blade[::side], (base, mid, top, mid)[::side])


def scenery(k):
    from kona_shore import scenes

    island(k)
    art = Painted(k)
    lava(k, art)
    fragments(k, art)
    coral(k, art)
    scenes(k)
    for start, end, gap in ((176, 426, 26), (4570, 4810, 22), (5088, 5240, 27), (9110, 9910, 22)):
        for d in range(start, end, gap):
            for side in (-1, 1):
                if side < 0 and 9400 < d < 9510:
                    continue
                if side > 0 and 9700 < d < 9840:
                    continue
                off = side * (8.12 if side < 0 else 13.16)
                x, y, _ = k.road.pos(d + k.rng.uniform(-6, 6), off)
                coconut(art, k.rng, x, y, k.height_at(x, y) - 0.43, k.rng.uniform(8.7, 14))
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x4D4241},
    "road_half_width": 6.1,
    "sky": [0xF5EFD6, 0xC8E4F1, 0x77C8F6, 0x358BDC, 0x255DA1],
    "haze": 0xBAD1DC,
    "light": [0xFFEDD1, 2.12],
    "fill": [0xBFD9E2, 0xB99E85],
    "sun_altitude": 0.74,
    "sun_azimuth": 1.0,
    "sun_radius": 48,
}
