"""Seven Mile Bridge, its parallel railway and the timber cottages on Pigeon Key."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

START, END = 402, 7780
RAIL = -39.0  # Gulf side. Blender measures to the left of this southbound road.
DECK = 6.24
ARCHES = 5802
ARCH_PITCH = 13.1
WARM = lin(0xD8CCAE)
CREAM = lin(0xFFF3D4)
SHADE = lin(0x647375)
STONE = lin(0xB4A489)
TIMBER = lin(0x895531)
RUST = lin(0x8B4326)
STEEL = lin(0x8DA8BA)
INK = lin(0x262E3C)
WHITE = lin(0xFAF9ED)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        deck = smooth(210, 510, d) * (1 - smooth(7700, 7970, d))
        hump = smooth(3510, 4440, d) * (1 - smooth(4440, 5310, d))
        return 2.3 + 4.65 * deck + 15.65 * hump

    def heading(d):
        return 0.10 * (1 - smooth(70, 610, d)) - 0.053 * smooth(6850, 7660, d) + 0.042 * smooth(7870, 8250, d)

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
    return rows, stages, length, mean, 0.04


def road(r, st, length, col, bc):
    b = bc.Builder("KeysPavement", "terrain")
    b.colours = []

    def tile(pts, c):
        b.quad(*pts)
        b.colours.extend([lin(c)] * 4)

    def strip(d, to, a, t, z, c):
        tile((r.pos(d, a, z), r.pos(to, a, z), r.pos(to, t, z), r.pos(d, t, z)), c)

    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        to = r.s[i + 1]["d"]
        strip(d, to, -5.96, 5.96, 0.012, 0xBEB8A1)
        for s in (-1, 1):
            strip(d, to, s * 3.71, s * 5.54, 0.039, 0x70777A)
            strip(d, to, 0, s * 3.71, 0.039, 0x7E8486)
            strip(d, to, s * 3.60, s * 3.76, 0.051, 0xF0F3EA)
            if s == -1 and (d < START or d > END):
                strip(d, to, -4.12, -3.99, 0.051, 0xE3E7DA)
            # No passing on the single crest. Dashes start on the downhill side first.
            clear = (
                (615 < d < 4120 or 4770 < d < 7620)
                or (s == 1 and 4120 <= d < 4340)
                or (s == -1 and 4600 < d <= 4770)
            )
            if not clear or i % 3 == 0:
                strip(d, to, s * 0.074, s * 0.204, 0.052, 0xFFC034)
        if START < d < END and i % 9 == 0:
            strip(d, d + 0.089, -5.55, 5.55, 0.064, 0x454B4B)
        if i % 4 == 0:
            for v in (-0.208, 0, 0.208):
                strip(d + 1.7, d + 1.83, v - 0.055, v + 0.055, 0.073, 0xFFD35B)

    # Solid arrows on paired dark rectangles indicate the two directions.
    for d in range(96, 8150, 480):
        for s in (-1, 1):

            def pt(u, v, d=d, s=s):
                return r.pos(d + u * s, (-1.86 + v) * s, 0.069)

            strip(d - 2.9, d + 2.9, -1.86 * s - 0.88, -1.86 * s + 0.88, 0.056, 0x343A3B)
            tile((pt(-2.42, -0.15), pt(0.8, -0.15), pt(0.8, 0.15), pt(-2.42, 0.15)), 0xFCF8E9)
            for side in (-1, 1):
                tile((pt(0.38, side * 0.7), pt(2.45, 0), pt(1.15, 0), pt(0.38, side * 0.31)), 0xFCF8E9)
                tile((pt(0.38, side * 0.31), pt(1.15, 0), pt(0.8, 0), pt(0.38, side * 0.15)), 0xFCF8E9)
    b.build(col)


def shore_width(d, sign):
    if d >= END and sign > 0:
        return 51 + 5 * math.sin(d * 0.044)
    if sign < 0 and (d < START or END <= d < 7940):
        return 52 + 4 * math.sin(d * 0.02)
    return 29 + 5 * math.cos(d / 47) + 3 * math.sin(d / 31)


def land(r, col, theme, bc):
    water = bc.Builder("KeysFlats", "terrain")
    water.colours = []
    water.uvs = []
    sand = bc.Builder("Mangrove shore", "terrain")
    sand.colours = []

    def xy(i, v):
        p = r.s[i]
        x, y, _ = r.at(i, v)
        k = smooth(10, 130, abs(v))
        return x + (p["x"] - x) * k, y + (p["y"] + v - y) * k

    def water_vertex(row, v):
        x, y = xy(row, v)
        d = r.s[row]["d"]
        # Dark seagrass streaks between chalky sandbars and a much deeper Moser Channel.
        bed = (
            math.sin(0.093 * d - 0.011 * v)
            + 0.72 * math.sin(d * 0.043 + 0.14 * v)
            + 0.38 * math.sin(0.27 * d - 0.341 * v)
        )
        channel = math.exp(-(((d - 4482 + v * 0.045) / 112) ** 2))
        c = 0x12619C if abs(v) > 540 else 0x0E92B3 if abs(v) > 155 else 0x26C6CA if bed < 0.64 else 0x179D9C
        if abs(v) < 80 and bed < -1.27:
            c = 0x8ADCD7
        if channel > 0.34 and abs(v) < 540:
            c = 0x006695 if channel > 0.75 else 0x077CA8
        # Shade the shelf beneath the old deck and the still darker water
        # beside each pier. Leave the open channel and the other two cuts lit.
        if (
            START < d < END
            and -43 <= v <= -36
            and not (
                3018 < d < 3042 or 4434 < d < 4530 or ARCHES + 105 * ARCH_PITCH < d < ARCHES + 106 * ARCH_PITCH
            )
        ):
            pitch = 24 if d < ARCHES else ARCH_PITCH
            from_pier = abs(math.remainder(d - ARCHES, pitch))
            c = 0x115965 if from_pier < 3.4 else 0x167E83
        return (x, y, 0.035), lin(c), ((x + 0.094 * y) / 105, (y - 0.071 * x) / 89)

    def water_tile(*corners):
        points, colours, uvs = zip(*(water_vertex(row, v) for row, v in corners))
        water.faces.append(tuple(water.v(p) for p in points))
        water.colours.extend(colours)
        water.uvs.extend(uvs)

    offsets = (
        -3800,
        -840,
        -339,
        -191,
        -130,
        -84,
        -62,
        -49,
        -43,
        -39,
        -36,
        -32,
        -21,
        -8,
        4,
        26,
        67,
        130,
        202,
        470,
        840,
        3800,
    )
    for i in range(0, len(r.s) - 3, 3):
        j = i + 3
        d = r.s[i]["d"]
        for a, b in pairwise(offsets):
            # Join finer pier samples to the open sea on both sides.
            # Match every boundary vertex to prevent pinholes in bends.
            if b == -49:
                water_tile((i, a), (j, a), (j, b))
                for row in range(i, j):
                    water_tile((i, a), (row + 1, b), (row, b))
            elif a == -32:
                for row in range(i, j):
                    water_tile((row, a), (row + 1, a), (j, b))
                water_tile((i, a), (j, b), (i, b))
            elif -49 <= a < -32:
                for row in range(i, j):
                    water_tile((row, a), (row + 1, a), (row + 1, b), (row, b))
            else:
                water_tile((i, a), (j, a), (j, b), (i, b))
        if START <= d < END - 12:
            continue
        for s in (-1, 1):
            for a, t, c in (
                (0, 0.32, 0xCFBE92),
                (0.32, 0.65, 0xEBD5AA if d > END and s > 0 else 0x7A9445),
                (0.65, 0.81, 0xEADBBA),
                (0.81, 0.835, 0x948257),
                (0.835, 1, 0xEED7AD),
            ):
                points = []
                for row, v in ((i, a), (j, a), (j, t), (i, t)):
                    x, y = xy(row, s * v * shore_width(r.s[row]["d"], s))
                    z = r.s[row]["z"] - 0.18 - (r.s[row]["z"] - 0.10) * smooth(0.65, 1, v)
                    points.append((x, y, z))
                sand.quad(*(points if s > 0 else points[::-1]))
                sand.colours.extend([lin(c)] * 4)
    water.build(col)
    sand.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.19

    return None, sample


def level(k, d, offset=0):
    """Coordinates on an island or pier, relative to sea level."""
    a, h = site(k, d, offset)
    sea = -k.road.pos(d)[2]
    return lambda u, v, z: a(u, v, sea + z), h


def surface(art, points, tint):
    art.face(points, (tint,) * len(points))


def shadow(art, p, w, h, yaw, tint):
    x, y, z = p
    cs, sn = math.cos(yaw), math.sin(yaw)
    for j in range(8):

        def rim(n):
            u = w * math.cos(n * math.tau / 8)
            v = h * math.sin(n * math.tau / 8)
            return x + cs * u - sn * v, y + sn * u + cs * v, z

        surface(art, (p, rim(j), rim(j + 1)), tint)


def plant(trees, a, variant, w, h, z, yaw):
    # The trunk of the leaning coconut meets the ground at 21% of the atlas tile.
    u = variant * 0.5
    anchor = 0.5 if variant else 0.21
    for ang in (yaw, yaw + 1.45) if variant else (yaw,):

        def pt(t, height, ang=ang):
            x = w * (t - anchor)
            return a(x * math.cos(ang), x * math.sin(ang), z + height)

        picture(
            trees,
            (pt(0, 0), pt(1, 0), pt(1, h), pt(0, h)),
            ((u + 0.001, 0), (u + 0.499, 0), (u + 0.499, 1), (u + 0.001, 1)),
        )


def modern_bridge(k, art):
    # A continuous low crash rail sits on a much deeper beam below the riding surface.
    for d in range(START, END, 12):
        end = min(d + 12, END)
        for s in (-1, 1):
            for z, w, ht, c in ((-0.57, 0.53, 1.1, SHADE), (0.22, 0.46, 0.48, WARM), (0.89, 0.4, 0.24, CREAM)):
                beam(art, k.road.pos(d, s * 5.83, z), k.road.pos(end, s * 5.83, z), w, ht, c)
            for j in (0, 4, 8):
                if d + j >= end:
                    break
                a, h = site(k, d + j, s * 5.83)
                art.box(a(0, 0, 0.45), (0.54, 0.35, 0.36), h, WARM)
                if j == 0:
                    art.box(a(0, -s * 0.215, 0.889), (0.17, 0.04, 0.13), h, lin(0xFFCA46 if s > 0 else 0xFFFAD9))
        if (d - START) % 36 == 0 and not 4450 < d < 4515:
            a, h = level(k, d)
            z = k.road.pos(d)[2]
            for s in (-1, 1):
                art.box(a(0, s * 3.78, -0.3), (1.5, 1.56, z - 1.18), h, WARM)
            art.box(a(0, 0, z - 1.79), (2.0, 11.7, 0.86), h, SHADE)
    # Fender walls flank the navigation opening.
    for s in (-1, 1):
        a, h = level(k, 4482 + s * 30)
        for y in range(-17, 18, 4):
            art.tube(a(0, y, -0.1), 0.35, 0.31, 2.6, INK, TIMBER, 6, CREAM)
        for z in (0.45, 1.06, 1.67):
            art.box(a(0, 0, z), (0.31, 35, 0.38), h, INK)


def pier(art, a, h, width, arch):
    # Taper, tidal staining, salt line and projecting cap of an old concrete pier.
    top = 4.63 if not arch else 1.8
    art.box(a(0, 0, -0.18), (3.18, width + 0.36, 0.83), h, lin(0x675D40))
    for low, high, r1, r2, c in ((0.60, 1.06, 1.32, 1.25, lin(0x998055)), (1.06, top, 1.25, 0.78, WARM)):

        def ring(z, r):
            y = width * 0.5 + (r - 0.78) * 0.25
            return [a(x, v, z) for x, v in ((-r, -y), (r, -y), (r, y), (-r, y))]

        lo, hi = ring(low, r1), ring(high, r2)
        for j in range(4):
            q = (j + 1) % 4
            art.face((lo[j], lo[q], hi[q], hi[j]), (STONE, STONE, c, c))
    if not arch:
        art.box(a(0, 0, top - 0.19), (2.38, width + 0.26, 0.34), h, WARM)


def pacet_arch(art, a, pitch, width):
    def underside(t):
        return 1.32 + 4.04 * math.sqrt(max(0, 1 - (2 * t - 1) ** 2))

    for j in range(10):
        x, y = pitch * j / 10, pitch * (j + 1) / 10
        u, v = underside(j / 10), underside((j + 1) / 10)
        for s in (-1, 1):
            q = s * width / 2
            points = (a(x, q, u), a(y, q, v), a(y, q, 5.91), a(x, q, 5.91))
            art.face(
                points if s < 0 else points[::-1],
                (STONE, STONE, WARM, WARM) if s < 0 else (WARM, WARM, STONE, STONE),
            )
        surface(art, (a(x, -width / 2, u), a(y, -width / 2, v), a(y, width / 2, v), a(x, width / 2, u)), SHADE)


def railway(k, art):
    # Marathon through Moser Channel is steel. The filled-spandrel Pacet arches start farther west.
    spans = [(d, 24, False, False, d == 3018 or 4434 <= d < 4530) for d in range(START, ARCHES, 24)]
    spans.extend((ARCHES + i * ARCH_PITCH, ARCH_PITCH, True, i > 105, i == 105) for i in range(151))
    for d, pitch, arched, fishing, missing in spans:
        if 4434 < d < 4530:
            continue
        a, h = level(k, d, RAIL)
        width = 3.46 if fishing else 4.74
        pier(art, a, h, width, arched)
        if missing:
            continue
        if arched:
            pacet_arch(art, a, pitch, width)
        else:
            steel = lin(0x165480 if d < 3018 else 0x804C36)
            for s in (-1, 1):
                y = s * 2.04
                art.box(a(pitch * 0.5, y, 4.73), (pitch - 0.1, 0.31, 1.16), h, steel)
                art.box(a(pitch * 0.5, y, 4.72), (pitch - 0.1, 0.5, 0.14), h, STEEL if d < 3018 else RUST)
                for j in range(2, 24, 4):
                    art.box(a(j, y + s * 0.17, 4.77), (0.14, 0.13, 1.1), h, steel)
                    beam(art, a(j, y, 5.04), a(j, s * 3.13, 5.92), 0.14, 0.12, SHADE)
        half = 1.86 if fishing else 3.33
        art.box(a(pitch * 0.5, 0, 5.84), (pitch + 0.06, half * 2, 0.34), h, WARM)
        art.box(a(pitch * 0.5, 0, 6.18), (pitch + 0.06, half * 2 - 0.26, 0.06), h, lin(0x505958))
        if d < 3018:
            for y, colour in ((0, lin(0xEDB32B)), (2.38, WHITE), (-2.38, WHITE)):
                art.box(a(pitch * 0.5, y, DECK), (pitch, 0.098, 0.008), h, colour)
        for s in (-1, 1):
            y = (half - 0.13) * s
            c = CREAM if fishing else STEEL if d < 3018 else RUST
            for z in (0.41, 1.06):
                art.box(
                    a(pitch * 0.5, y, DECK + z),
                    (pitch + 0.045, 0.18 if fishing else 0.1, 0.17 if fishing else 0.095),
                    h,
                    c,
                )
            posts = 7 if fishing or not arched else 4
            for i in range(posts):
                art.box(a((i + 0.25) * pitch / posts, y, DECK), (0.24 if fishing else 0.12, 0.16, 1.07), h, c)
    # Visitors stop at the water-side rail on the restored section. Keep
    # the tram’s lane clear. One person in each pair lifts binoculars.
    for d in (643, 1053, 1298, 1526, 1552, 1620, 2048, 2204, 2502, 2713, 2880):
        for j in (0, 1):
            a, h = level(k, d + j * 1.27, RAIL - 2.49)
            z = DECK
            colour = lin((0xDB5321, 0x268EA6, 0x3A4F7B, 0xF3DB63)[(d + j) % 4])
            skin = lin((0xB36B3F, 0xE5AA7A, 0x8E5635)[(d + j) % 3])
            for side in (-1, 1):
                x = 0.144 * side
                art.box(a(x, 0, z), (0.155, 0.29, 0.102), h, WHITE)
                beam(art, a(x, 0, z + 0.096), a(x, 0, z + 0.62), 0.13, 0.133, skin)
                art.box(a(x, 0, z + 0.56), (0.24, 0.29, 0.36), h, INK)
                beam(art, a(x * 1.67, 0, z + 1.32), a(x * 1.71, -0.28, z + 1.1), 0.156, 0.13, colour)
                beam(art, a(x * 1.71, -0.28, z + 1.1), a(x, -0.41, z + (1.54 if j else 1.15)), 0.108, 0.109, skin)
            art.tube(a(0, 0, z + 0.9), 0.218, 0.268, 0.57, colour, colour, 7)
            art.tube(a(0, 0, z + 1.45), 0.143, 0.169, 0.304, skin, skin, 8)
            art.tube(a(0, 0, z + 1.69), 0.243, 0.142, 0.122, CREAM, WHITE, 9, WHITE)
            if j:
                art.box(a(0, -0.38, z + 1.54), (0.35, 0.32, 0.116), h, INK)

    end = ARCHES + 151 * ARCH_PITCH
    p, h = level(k, end, RAIL)
    pier(art, p, h, 3.46, True)
    for d in (3018, 3042, 4434, 4530, ARCHES + 105 * ARCH_PITCH, ARCHES + 106 * ARCH_PITCH):
        p, h = level(k, d, RAIL)
        w = 3.6 if d > 7180 else 6.57
        art.box(p(0, 0, DECK), (0.18, w, 1.09), h, STONE)
        for v in (-w * 0.4, w * 0.4):
            art.box(p(0, v, DECK + 1.09), (0.24, 0.24, 0.36), h, lin(0xFC7623))

    # Both dead ends meet the shared-use paths at shore, well outside the highway.
    for d, step in ((START, -1), (end, 1)):
        for i in range(16):
            x = d + step * i * 8
            y = x + step * 8
            h0 = DECK - 0.21 - 0.028 * i * 8
            h1 = h0 - 0.028 * 8
            a, _ = level(k, x, RAIL)
            b, _ = level(k, y, RAIL)
            beam(art, a(0, 0, h0), b(0, 0, h1), 3.83, 0.42, STONE)
            for s in (-1, 1):
                beam(art, a(0, 1.8 * s, h0 + 1.2), b(0, 1.8 * s, h1 + 1.2), 0.13, 0.13, STEEL)
                for j in (0, 4):
                    art.tube(a(j * step, 1.8 * s, 0), 0.13, 0.13, h0 + 1.2 - 0.028 * j, STONE, WARM, 6)


def island(k, art, d, off, length, width, sandy=False):
    a, h = level(k, d, off)

    def rim(n, r, z):
        angle = n * math.tau / 48
        vary = 1 + 0.063 * math.sin(angle * 5 + 0.32) + 0.045 * math.sin(angle * 9)
        return a(length * r * math.cos(angle) * vary, width * r * math.sin(angle) * vary, z)

    for j in range(48):
        for outer, inner, lo, hi, c in (
            (1.12, 0.98, -0.1, 0.6, WARM),
            (0.98, 0.87, 0.6, 1.22, lin(0xDFCD97 if sandy else 0x81964F)),
            (0.87, 0, 1.22, 1.22, lin(0xD6C58B if sandy else 0x72954B)),
        ):
            p = (rim(j, outer, lo), rim(j + 1, outer, lo), rim(j + 1, inner, hi))
            surface(art, (*p, rim(j, inner, hi)) if inner else p, c)
        if sandy:
            art.box(rim(j, 0.99, 0.28), (1.65, 2.07, 0.53 + 0.25 * math.sin(j)), h + j * 0.5, STONE)
    return a, h


def cottage(k, art, cottages, d, v, yellow, cupola=False):
    home, h = level(k, d, v)
    wall = lin(0xF2B53E) if yellow else WHITE
    roof = lin(0x687B7D) if cupola else lin(0x5D8D76 if yellow else 0xB5B2A6)
    blind = lin(0x356754)
    # Raised pilings and a cool, shaded veranda facing the road.
    shadow(art, home(0, 0, 1.24), 10, 6.8, h, lin(0x867A4E))
    for x in (-5.63, 0, 5.63):
        for y in (-3.38, 3.38):
            art.box(home(x, y, 0.69), (0.29, 0.29, 2), h, STONE)
    art.box(home(0, 0.94, 2.48), (12.75, 9.02, 0.23), h, TIMBER)
    art.box(home(0, 0, 2.71), (12.4, 6.8, 3.62), h, wall)
    art.roof(home(0, 0, 6.33), 12.98, 7.12, 2.14, h, roof)
    for s in (-1, 1):
        x = 6.212 * s
        for y in (-1.86, 0.93):
            art.box(home(x, y, 3.52), (0.06, 1.82, 1.88), h, CREAM)
            art.box(home(x + s * 0.05, y, 3.61), (0.08, 1.51, 1.66), h, INK)
            art.box(home(x + s * 0.09, y, 4.96), (0.18, 1.65, 0.78), h, blind)
            art.box(home(x + s * 0.12, y, 3.61), (0.08, 0.09, 1.49), h, WHITE)
        for y in (-3.68, 3.68):
            beam(art, home(s * 6.88, y, 6.28), home(s * 6.88, 0, 8.49), 0.16, 0.18, WHITE)

    u = 0 if yellow else 0.5
    picture(
        cottages,
        (home(6.2, 3.43, 2.71), home(-6.2, 3.43, 2.71), home(-6.2, 3.43, 6.33), home(6.2, 3.43, 6.33)),
        ((u, 0.143), (u + 0.5, 0.143), (u + 0.5, 1), (u, 1)),
    )
    art.box(home(0, 4.49, 5.81), (13.29, 2.55, 0.22), h, roof)
    for s in (-1, 1):
        x = s * 3.73
        for dx in (-2.31, 0, 2.31):
            art.box(home(x + dx, 5.29, 2.7), (0.14, 0.14, 3.18), h, WHITE)
        art.box(home(x, 5.31, 3.56), (4.73, 0.13, 0.12), h, CREAM)
        for n in range(12):
            art.box(home(x + (n - 5.5) * 0.38, 5.30, 2.71), (0.07, 0.08, 0.88), h, WHITE)
        beam(art, home(s * 1.33, 5.34, 3.56), home(s * 1.33, 7.83, 2.10), 0.13, 0.12, WHITE)
        art.box(home(s * 1.33, 7.84, 1.19), (0.15, 0.15, 0.99), h, WHITE)
    for j in range(7):
        art.box(home(0, 5.55 + j * 0.35, 1.1), (2.48, 0.38, 1.51 - j * 0.205), h, lin(0xA0754F))
    if cupola:
        art.box(home(0, 0, 7.9), (2.71, 2.03, 1.68), h, WHITE)
        for j in range(5):
            art.box(home(0, 1.04, 8.56 + j * 0.15), (1.56, 0.07, 0.088), h, SHADE)
        art.roof(home(0, 0, 9.58), 2.73, 2.16, 0.73, h, roof)


def chickee(art, a, h, floor, size):
    for u in (-size * 0.63, size * 0.63):
        for v in (-size * 0.55, size * 0.55):
            art.tube(a(u, v, floor - 0.3), 0.12, 0.10, 2.91, STONE, TIMBER, 6)
    for j in range(3):
        # Ochre layers of palm thatch, overhanging the frame.
        r = size * (1.05 - j * 0.3)
        z = floor + 2.29 + 0.41 * j
        peak = z + 0.57
        lower = [a(u * r, v * r, z) for u, v in ((-1, -0.87), (1, -0.87), (1, 0.87), (-1, 0.87))]
        upper = [
            a(u * (r - size * 0.38), v * (r - size * 0.38), peak)
            for u, v in ((-1, -0.87), (1, -0.87), (1, 0.87), (-1, 0.87))
        ]
        for i in range(4):
            n = (i + 1) % 4
            art.face((lower[i], lower[n], upper[n], upper[i]), (TIMBER, TIMBER, WARM, WARM))
        surface(art, upper, STONE)
    for side in (-1, 1):
        beam(art, a(-0.49, side * 0.45, floor + 3.3), a(0.39, -side * 0.32, floor + 3.99), 0.12, 0.12, TIMBER)
    art.box(a(0, 0, floor + 0.78), (3.04, 0.82, 0.12), h, lin(0xD17840))
    for s in (-1, 1):
        art.box(a(0, s * 0.86, floor + 0.39), (3.04, 0.37, 0.12), h, lin(0xB36139))
        for v in (-0.86, 0, 0.86):
            art.box(a(s * 1.04, v, floor), (0.16, 0.17, 0.84 if v == 0 else 0.44), h, STEEL)


def pigeon_ramp(art, p, h):
    # Descend west along the near side of the railway, then swing clear of the supports.
    points = [(x, 3.29 + max(x - 4, 0) * 0.055, 6.24 - x * 0.066) for x in range(0, 57, 4)]
    for n in range(1, 9):
        t = n * math.pi / 16
        points.append((56 + 9 * math.sin(t), 6.15 + 9 * (1 - math.cos(t)), 2.544 - n * 0.156))
    prev = None
    for j, (u, v, z) in enumerate(points):
        t = max(j - 14, 0) * math.pi / 16

        def pt(y, w, u=u, v=v, t=t):
            return p(u - y * math.sin(t), v + y * math.cos(t), w)

        for s in (-1, 1):
            art.box(pt(s * 1.45, 0.83), (0.18, 0.18, z + 0.13), h, TIMBER)
        if prev:
            x0, y0, z0 = prev
            surface(art, (x0, y0, pt(1.53, z), pt(-1.53, z)), lin(0xAB7956))
            for s, left in ((-1, x0), (1, y0)):
                right = pt(s * 1.53, z)
                for rise, c in ((-0.18, TIMBER), (0.45, WARM), (0.92, WHITE)):
                    beam(art, (*left[:2], z0 + rise), (*right[:2], z + rise), 0.17, 0.16, c)
                if z > 2.3:
                    beam(art, (*left[:2], z0 - 0.2), (*right[:2], 1.09), 0.16, 0.16, TIMBER)
                    beam(art, (*left[:2], 1.09), (*right[:2], z - 0.2), 0.16, 0.16, TIMBER)
        prev = pt(-1.53, z), pt(1.53, z), z


def sea_kayak(art, p, h, colour):
    """A double-ended beach kayak with a dark cockpit and light two-ended paddle."""
    sections = []
    for j in range(-4, 5):
        u = j / 4
        r = math.sqrt(1.005 - u * u)
        z = 0.125 * u**2
        sections.append(
            [
                p(u * 2.48, v * r, z + ht)
                for v, ht in ((0, 0), (0.58, 0.32), (0.37, 0.48), (-0.37, 0.48), (-0.58, 0.32))
            ]
        )
    for a, b in pairwise(sections):
        for j in range(5):
            nxt = (j + 1) % 5
            c = colour if j == 2 else WHITE if j in (1, 3) else TIMBER
            surface(art, (a[j], a[nxt], b[nxt], b[j]), c)
    shadow(art, p(0, 0, 0.492), 0.82, 0.33, h, INK)
    beam(art, p(-0.27, -1.16, 0.49), p(0.27, 1.16, 0.49), 0.043, 0.047, INK)
    for side in (-1, 1):
        art.box(p(0.24 * side, side * 1.13, 0.49), (0.26, 0.52, 0.042), h - 0.245, colour)


def coastal_scrub(trees, p, w, angle):
    # Intersect the leafy top of the local canopy on three planes, clipped at
    # the soil. Only the trees by the salt flats have exposed roots.
    for j in range(3):
        a = j * 1.06 + angle
        u, v = math.cos(a) * w, math.sin(a) * w
        h = w * (0.58 + 0.12 * math.sin(2 * a))
        picture(
            trees,
            (
                p(-u, -v, -0.26),
                p(u, v, -0.26),
                p(u, v, h),
                p(-u, -v, h),
            ),
            ((0.506, 0.424), (0.999, 0.424), (0.999, 0.746), (0.506, 0.746)),
        )


def beach_chair(art, p, h, colour):
    # The canvas slings face the ocean with a short bent frame under each side.
    for s in (-1, 1):
        beam(art, p(-0.64, 0.38 * s, 0), p(0.52, 0.38 * s, 0.58), 0.067, 0.07, WHITE)
        beam(art, p(0.64, 0.38 * s, 0), p(-0.55, 0.38 * s, 0.6), 0.067, 0.07, WHITE)
        beam(art, p(-0.53, 0.38 * s, 0.56), p(-0.83, 0.38 * s, 1.35), 0.073, 0.073, WHITE)
    art.box(p(0, 0, 0.5), (1.08, 0.75, 0.086), h, colour)
    for i in range(5):
        v = (i - 2) * 0.15
        beam(art, p(-0.53, v, 0.56), p(-0.83, v, 1.35), 0.16, 0.073, WHITE if i % 2 else colour)


def pigeon_key(k, art, cottages, trees):
    island(k, art, 2941, -49, 81, 34, True)

    # The raised timber rails keep the class's kayaks above the sand.
    p, h = level(k, 2886, -28)
    for offset in (-1.27, 1.27):
        art.box(p(0, offset, 0.86), (5.65, 0.32, 0.64), h, TIMBER)
    for d, c in ((2884, 0xD94121), (2886, 0xFFC014), (2888, 0x158DA3)):
        p, h = level(k, d, -28)

        def kayak(x, y, z, p=p):
            return p(-y, x, 1.43 + z)

        sea_kayak(art, kayak, h + math.pi / 2, lin(c))
    for j, (d, v) in enumerate(
        (
            (2875, -40),
            (2878, -35),
            (2897, -38),
            (2899, -35),
            (2905, -43),
            (2907, -49),
            (2894, -45),
            (2877, -38),
            (2899, -24),
            (2964, -30),
            (2911, -23),
        )
    ):
        p, h = level(k, d, v)

        def bush(x, y, z, p=p):
            return p(x, y, 1.12 + z)

        coastal_scrub(trees, bush, 1.55 + j % 3 * 0.36, j * 0.12)
    for d, v in ((2875, -38), (2878, -35), (2880, -48), (2897, -33), (2907, -50)):
        p, h = level(k, d, v)
        plant(trees, p, 1, 6.65, 4.11, 0.75, d * 0.23)
    for d, v, yellow, cupola in (
        (2898, -49, True, False),
        (2920, -27, False, True),
        (2942, -27, True, False),
        (2946, -54, False, False),
        (2963, -52, True, False),
        (2982, -55, False, False),
    ):
        cottage(k, art, cottages, d, v, yellow, cupola)
    p, h = level(k, 2900, RAIL)
    pigeon_ramp(art, p, h)
    # Rectangular tidal classroom with a bevelled gate and photovoltaic canopy.
    pool, h = level(k, 2933, -14)
    outline = ((-11, -3.4), (11, -3.4), (11, 3.4), (-7.4, 3.4), (-11, 0.63))
    for i, (x, y) in enumerate(outline):
        u, v = outline[i - 1]
        beam(art, pool(x, y, 0.71), pool(u, v, 0.71), 0.39, 1.58, WARM)
        beam(art, pool(x, y, 2.13), pool(u, v, 2.13), 0.12, 0.11, STEEL)
        art.box(pool(x, y, 1.35), (0.16, 0.16, 0.89), h, STEEL)
    # Water level within the pool covers the sloping beach below its western retaining wall.
    surface(art, [pool(x, y, 1.25) for x, y in outline], lin(0x169DAE))
    for i in range(7):
        x = i * 2.62 - 8
        art.box(pool(x, -4.01, 0.6), (0.15, 0.16, 3.28), h, STEEL)
        for j in range(3):
            y = -4.97 + j * 0.97
            art.box(pool(x, y, 3.72 - j * 0.16), (2.57, 0.92, 0.14), h, lin(0x213756))
    for d, v in (
        (2893, -32),
        (2899, -29),
        (2903, -56),
        (2910, -20),
        (2929, -30),
        (2932, -47),
        (2947, -19),
        (2956, -20),
        (2973, -25),
        (2974, -32),
        (2971, -65),
        (2984, -58),
        (2991, -52),
        (2916, -59),
    ):
        a, _ = level(k, d, v)
        plant(trees, a, 0, 8.5, 10.86 + d % 4, 0.86, 0.79 if d % 3 else -1.4)
    for j in range(18):
        a, _ = level(k, 2895 + 5 * j, -65 - k.rng.uniform(-2, 3))
        plant(trees, a, 1, 5 + j % 4, 3.5 + j % 3, 0.91, j * 0.5)
    # L dock on the Gulf side. Four paired pilings and a thatched boat stop.
    pier, h = level(k, 2930, -79)
    art.box(pier(0, -13.1, 1.11), (2.5, 33.4, 0.29), h, TIMBER)
    art.box(pier(8, -29.82, 1.11), (18.5, 3.4, 0.29), h, TIMBER)
    for i in range(8):
        for s in (-1, 1):
            art.tube(pier(s * 1.25, -4 * i, -0.38), 0.19, 0.19, 2.57, INK, TIMBER, 7, WARM)
    for i in range(4):
        for s in (-1, 1):
            art.tube(pier(4 + 4 * i, -29.82 + s * 1.55, -0.38), 0.19, 0.19, 2.57, INK, TIMBER, 7, WARM)
    dock, h = level(k, 2944, -108.8)
    chickee(art, dock, h, 1.4, 2.6)
    for d, x in ((2939, -114), (2943, -103)):
        a, h = level(k, d, x)
        art.box(a(0, 0, 0.04), (7.15, 2.46, 0.86), h, WHITE)
        art.box(a(0, 0, 0.91), (1.7, 1.42, 1.04), h, STEEL)
        art.box(a(0, 0, 1.93), (2.8, 2.08, 0.24), h, lin(0x124181))
        art.box(a(-3.7, 0, 0.42), (0.58, 0.6, 1.23), h, INK)


def utilities(k, art):
    # On the approach the lines cross to the Gulf, then back to the Atlantic beyond Fred.
    def lane(d):
        return 15 - 30 * smooth(440, 690, d) + 53 * smooth(6410, 6730, d)

    prev = None
    for d in range(-40, 8500, 114):
        if 2910 < d < 2947:
            d += 53
        off = lane(d)
        if abs(off) < 11.5 or 4380 < d < 4570:
            continue
        a, h = level(k, d, off)
        z = k.road.pos(d)[2]
        foot = 0 if START < d < END else z - 0.42
        if foot == 0:
            art.tube(a(0, 0, -0.24), 1.69, 1.59, 1.85, SHADE, STONE, 10, WARM)
        art.tube(a(0, 0, foot), 0.37, 0.17, z + 17.6 - foot, SHADE, CREAM, 8, CREAM)
        arms = []
        for j, s in enumerate((1, -1, 1, 0)):
            y = 2.65 * s
            height = z + 11.8 + j * 1.89
            if s != 0:
                art.box(a(0, y * 0.47, height), (0.17, 2.9, 0.18), h, STEEL)
                beam(art, a(0, 0, height - 1.19), a(0, y * 0.79, height), 0.085, 0.085, STEEL)
            p = a(0, y, height + 0.38)
            art.tube(a(0, y, height), 0.123, 0.123, 0.39, INK, STEEL, 6)
            arms.append(p)
            if prev:
                p0 = prev[j]

                def wire(t, p0=p0, p=p):
                    return tuple(u + (v - u) * t for u, v in zip(p0, p))[:2] + (
                        p0[2] * (1 - t) + p[2] * t - 7.48 * t * (1 - t),
                    )

                for n in range(4):
                    beam(art, wire(n / 4), wire((n + 1) / 4), 0.046, 0.05, SHADE)
        prev = arms


def approaches(k, art, trees):
    # The silver W rails begin outside the shoulder and meet the concrete at both ends.
    for start, end in ((116, START), (END, 8012)):
        for s in (-1, 1):
            for d in range(start, end, 4):
                a, h = site(k, d, s * 5.91)
                art.box(a(0, 0, -0.37), (0.16, 0.18, 1.22), h, STEEL)
                for z, c in ((0.57, SHADE), (0.73, STEEL), (0.87, CREAM)):
                    beam(art, k.road.pos(d, s * 5.76, z), k.road.pos(min(end, d + 4), s * 5.76, z), 0.12, 0.14, c)
    for d in list(range(-61, START - 3, 7)) + list(range(END + 4, 8460, 7)):
        for s in (-1, 1):
            if s > 0 and 7980 < d < 8122 or s < 0 and 86 < d < 139:
                continue
            offset = s * k.rng.uniform(10.9, 15.6)
            a, _ = site(k, d, offset)
            plant(trees, a, 1, 6.3 + d % 4, 4.8 + d % 2, -0.58, k.rng.uniform(0, math.pi))
            if d % 3 == 0:
                plant(trees, a, 0, 10.1, 12 + d % 5, -0.56, -1.8 * s)
    # Short, coconut-lined shore at Knights Key. Oxide red shared-use path behind the barrier.
    for i in range(-72, 259, 6):
        beam(art, k.road.pos(i, -8.13, -0.11), k.road.pos(i + 6, -8.13, -0.11), 2.34, 0.19, lin(0xB16B53))
    for d, v in ((69, -13.4), (95, -10.7), (104, -14.8), (111, -14.1), (123, -10.4), (103, 10.4), (135, 13.5)):
        a, _ = site(k, d, v)
        plant(trees, a, 0, 10, 13 + d % 4, -0.49, 1.23 if v < 0 else -1.23)


def fishing_pier(k, art):
    # The angler’s forearms meet the moving rod over the inside rail (SevenMileChannel).
    for d in (7195, 7218, 7240, 7270):
        a, h = level(k, d, RAIL)
        for i, v in enumerate((-0.74, -0.18)):
            art.tube(a(-1.86, v, DECK), 0.23, 0.28, 0.6, STEEL, WHITE, 9, SHADE)
            art.tube(a(-1.86, v, DECK + 0.58), 0.29, 0.29, 0.08, WHITE, CREAM, 9, WARM)
            art.tube(a(-3.09, v, DECK + 0.18), 0.057, 0.057, 2.21 + i * 0.26, INK, SHADE, 5)
        art.box(a(-2.98, -0.5, DECK + 0.23), (1.21, 0.92, 0.61), h, lin(0x21678A))
        art.box(a(-2.98, -0.5, DECK + 0.84), (1.28, 0.98, 0.15), h, WHITE)
        for s in (-1, 1):
            art.box(a(-3.1, -0.5 + s * 0.53, DECK), (0.45, 0.18, 0.46), h, INK)
            art.box(a(s * 0.15, 1.18, DECK), (0.15, 0.17, 0.84), h, lin(0x40596D))
            beam(art, a(s * 0.25, 1.21, 7.56), a(s * 0.041, 1.79, 7.62), 0.105, 0.12, lin(0xC99169))
        art.box(a(0, 1.18, 7.05), (0.56, 0.35, 0.64), h, WHITE)
        art.tube(a(0, 1.18, 7.66), 0.14, 0.17, 0.31, TIMBER, lin(0xCD9064), 8)
        art.tube(a(0, 1.2, 7.95), 0.34, 0.21, 0.12, STONE, CREAM, 9, CREAM)
        if d != 7195:
            beam(art, a(0, 1.66, 7.58), a(0.4, 4.18, 9.72), 0.055, 0.055, INK)
    a, h = level(k, 7198, RAIL)
    art.tube(a(0, -0.75, DECK), 0.06, 0.06, 2.68, TIMBER, STEEL, 6)
    for i in range(12):

        def rim(n):
            t = n * math.tau / 12
            return a(1.54 * math.cos(t), -0.75 + 1.54 * math.sin(t), 8.28)

        surface(art, (rim(i), rim(i + 1), a(0, -0.75, 8.92)), lin((0xE04F35, 0xFFC83D, 0x1095A9, 0x2C4989)[i % 4]))


def veterans_beach(k, art, trees):
    # Chickees, picnic tables and short timber bollards on the Atlantic side of Little Duck Key.
    for d, v in ((8028, 27), (8049, 30), (8064, 28)):
        a, h = site(k, d, v)
        shadow(art, a(0, 0, -0.147), 4.2, 3.7, h, lin(0xA38056))
        chickee(art, a, h, -0.16, 3.07)
        art.box(a(3.81, 1.46, -0.2), (0.13, 0.13, 1.16), h, SHADE)
        art.box(a(3.81, 1.46, 0.96), (0.7, 0.45, 0.32), h, INK)
    for d in range(8000, 8116, 3):
        if 8021 < d < 8030:
            continue
        a, _ = site(k, d, 9.62)
        art.tube(a(0, 0, -0.25), 0.17, 0.16, 1.07, TIMBER, STONE, 7, WARM)
    for d, v in ((8020, 20), (8032, 19), (8055, 21), (8060, 17), (8070, 13), (8075, 24), (8088, 25), (8092, 16)):
        a, _ = site(k, d, v)
        plant(trees, a, 0, 10, 11.32 + d % 6, -0.57, -0.92 - d % 2 * 0.64)
    for j, (d, v) in enumerate(((8029, 16.4), (8034, 17.6), (8038, 18.3), (8042, 18.6), (8056, 17.4))):
        p, h = site(k, d, v)

        def chair(x, y, z, p=p):
            return p(-y, x, z - 0.168)

        beach_chair(art, chair, h + math.pi / 2, lin(0xDB492F if j % 3 else 0x126EA0))
    for j in range(3):
        p, h = site(k, 8019 + 1.7 * j, 26)

        def kayak(x, y, z, p=p):
            return p(-y, x, z - 0.165)

        sea_kayak(art, kayak, h + math.pi / 2, lin((0x0D8B99, 0xFFB416, 0xDF4329)[j]))
    for j, d in enumerate((8012, 8015, 8019, 8031, 8045, 8047, 8055, 8058, 8065, 8067, 8074)):
        p, h = site(k, d, 13 + j % 3 * 0.64)
        coastal_scrub(trees, p, 1.28 + j % 4 * 0.30, j)
    p, h = site(k, 8037, 16.31)
    shadow(art, p(0, 0, -0.142), 2.33, 1.72, h, lin(0x9C704F))
    bath, h = site(k, 8077, 20)
    art.box(bath(0, 0, -0.42), (6.42, 4.8, 3.5), h, WARM)
    art.roof(bath(0, 0, 3.08), 7.16, 5.16, 1.17, h, WHITE)
    for s in (-1, 1):
        art.box(bath(1.81 * s, -2.47, -0.14), (1.13, 0.24, 2.29), h, lin(0x218098))


def signboards(k, art, signs):
    # First six faces come from the local atlas. The last six are US 1 wayfinding plates.
    for i, d, offset, w, ht in (
        (0, 88, -6.87, 1.73, 1.2),
        (6, 118, -7.03, 3.09, 1.97),
        (7, 445, -5.96, 1.1, 1.48),
        (1, 1460, -5.95, 2.4, 1.47),
        (2, 2826, -5.95, 2.5, 1.54),
        (3, 4401, -5.96, 2.76, 1.65),
        (4, 6245, -5.96, 2.45, 1.6),
        (5, 8181, -6.52, 2.46, 1.62),
        (8, 8034, -7.23, 2.24, 2.39),
        (9, 1806, -5.97, 0.54, 1.14),
        (10, 5460, -5.97, 0.54, 1.14),
        (11, 7034, -5.97, 0.54, 1.14),
    ):
        # Attach the post to the parapet. Long plates project out over the sea.
        post = offset
        offset = min(offset, -5.35 - w / 2)
        a, h = site(k, d, offset)
        art.tube(a(0, post - offset, -0.33), 0.082, 0.08, 2.33, STEEL, SHADE, 7)
        art.box(a(0, 0, 1.53), (0.134, w, ht), h, STEEL)
        u = i % 3 / 3
        v = (3 - i // 3) * 0.25
        picture(
            signs,
            (
                a(-0.124, w / 2, 1.53),
                a(-0.124, -w / 2, 1.53),
                a(-0.124, -w / 2, 1.53 + ht),
                a(-0.124, w / 2, 1.53 + ht),
            ),
            ((u + 0.001, v + 0.001), (u + 0.332, v + 0.001), (u + 0.332, v + 0.249), (u + 0.001, v + 0.249)),
        )


def cloudbanks(k, clouds):
    # Rounded cloud towers at the horizon, angled toward the road. Vary thickness and which edge rises.
    for j, d in enumerate(range(150, 9070, 665)):
        for s in (-1, 1):
            a, _ = level(k, d, s * (1230 + 190 * math.sin(j * 0.81)))
            w = 712 + 131 * math.sin(1.19 * j)
            z = 202 + 78 * math.cos(1.07 * j + s)
            u, v = (0, 1) if j % 2 else (1, 0)
            picture(
                clouds,
                (a(-w, 0, -6), a(w, 0, -6), a(w, 0, z), a(-w, 0, z)),
                ((u, 0), (v, 0), (v, 1), (u, 1)),
            )


def scenery(k):
    art = Painted(k)
    trees = pictured(k, "KeysMangroves")
    modern_bridge(k, art)
    railway(k, art)
    utilities(k, art)
    approaches(k, art, trees)
    pigeon_key(k, art, pictured(k, "PigeonCottages"), trees)
    fishing_pier(k, art)
    veterans_beach(k, art, trees)
    signboards(k, art, pictured(k, "KeysMarkers"))
    cloudbanks(k, pictured(k, "StraitsCumulus"))
    for d, off, length, w in (
        (730, 148, 44, 25),
        (2328, 268, 75, 23),
        (5110, 255, 118, 33),
        (5240, 228, 32, 15),
        (5320, 182, 34, 16),
        (6970, -231, 82, 25),
        (7510, 124, 52, 24),
    ):
        a, _ = island(k, art, d, off, length, w)
        for j in range(30):
            u = k.rng.uniform(-length * 0.74, length * 0.74)
            v = k.rng.uniform(-w * 0.52, w * 0.52)

            def base(x, y, z, a=a, u=u, v=v):
                return a(x + u, y + v, z)

            plant(trees, base, 1, 9 + j % 6, 6 + j % 3, 0.96, 0.42 + j * 0.7)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 5.54,
    "land": {"mid": 0x92A47D},
    "sky": [0xBCE4E9, 0xA2DCF0, 0x6AC0EB, 0x429CDD, 0x1B7CCD],
    "haze": 0xA7D4E5,
    "light": [0xFFF1D2, 2.27],
    "fill": [0xD9ECE6, 0xB9CAB6],
    "sun_radius": 10,
    "sun_altitude": 0.75,
    "sun_azimuth": 0.77,
}
