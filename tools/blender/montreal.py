"""Rue Sainte-Catherine and the festival at Place des Arts, Montréal."""

import math

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin

UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    rows = []
    x = y = 0
    z = 25

    def heading(d):
        return -math.radians(4) * math.sin(d / 300) * math.cos(d / 810 + 1)

    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (0.3 if stage["kind"] == "work" else 0) + 0.1 * math.sin(d / 76)
        h = heading(d)
        rows.append(
            {"d": d, "x": x, "y": y, "z": z, "h": h, "k": heading(d + 0.5) - heading(d - 0.5), "g": grade}
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
        z += grade * bc.STEP / 100
    return rows, stages, length, mean, 0.003


def road(r, st, length, col, bc):
    b = bc.Builder("FestivalAsphalt", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        for a, e, z, c in (
            (-100, 100, -0.22, 0x999293),
            (-24, 24, 0.005, 0x878592),
            (-6.6, 6.6, 0.02, 0x474554),
            (-6.73, -6.58, 0.07, 0xC9C5B9),
            (-6.58, -6.10, 0.04, 0x33303C),
            (6.1, 6.58, 0.04, 0x33303C),
            (6.58, 6.73, 0.07, 0xC9C5B9),
        ):
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
        if i % 43 == 0:
            for side in range(-6, 7, 2):
                b.quad(
                    r.at(i, side, 0.038),
                    r.at(i + 1, side, 0.038),
                    r.at(i + 1, side + 0.63, 0.038),
                    r.at(i, side + 0.63, 0.038),
                )
                b.colours.extend([lin(0xD9C8AF)] * 4)
    b.build(col)


def tile(mesh, points, index):
    u = (index % 2) * 0.5
    v = (1 - index // 2) * 0.5
    picture(
        mesh,
        points,
        ((u + 0.006, v + 0.006), (u + 0.494, v + 0.006), (u + 0.494, v + 0.494), (u + 0.006, v + 0.494)),
    )


# Local +X follows a stage or shop window to the right. +Y goes into the building.
def frame(k, d, off, turn=0):
    a, h = site(k, d, off)
    c, s = math.cos(turn), math.sin(turn)
    return lambda x, y, z=0: a(x * c - y * s, y * c + x * s, z), h + turn


def sign(light, a, h, x, y, z, text, size, width, colour=0xFFDEA2):
    words(light, text, a(x, y, z), (math.cos(h), math.sin(h), 0), (0, 0, 1), size, width, colour)


def panel(art, pts, c):
    art.face(pts, (c,) * len(pts))


def disk(art, a, x, y, z, radius, colour, n=12):
    for i in range(n):
        t = i * math.tau / n
        t1 = (i + 1) * math.tau / n
        panel(
            art,
            [
                a(x, y, z),
                a(x + radius * math.cos(t), y, z + radius * math.sin(t)),
                a(x + radius * math.cos(t1), y, z + radius * math.sin(t1)),
            ],
            colour,
        )


def globe(art, p, r, c, n=6):
    x, y, z = p
    art.tube((x, y, z - 0.93 * r), 0.28 * r, 0.94 * r, 0.93 * r, c, c, n)
    art.tube((x, y, z), 0.94 * r, 0.28 * r, 0.93 * r, c, c, n, c)


INK = lin(0x1C1B35)
SLATE = lin(0x373655)
STEEL = lin(0x858499)
CREAM = lin(0xEACDA6)
SCARLET = lin(0xB62647)
GOLD = lin(0xFFC065)
LIGHT = lin(0xFFE2B4)
ROSE = lin(0xFF397D)
SKY = lin(0x4CBADF)
PURPLE = lin(0x7352D7)


def frontages(k, art, light, front):
    """Three widths of bay, projecting ledges and irregular pockets of evening light."""

    def building(d, off, w, high, index, detail=False):
        a, h = frame(k, d, off, 0 if off > 0 else math.pi)
        deep = 8 if high < 23 else 16
        art.box(a(0, deep * 0.5), (w, deep, high), h, SLATE)
        edge = 0.12
        left, right = -w * 0.5, w * 0.5
        tile(front, (a(left, -edge), a(right, -edge), a(right, -edge, high), a(left, -edge, high)), index)
        for s in (-1, 1):
            x = (w / 2 + edge) * s
            lo, hi = (0, deep) if s > 0 else (deep, 0)
            tile(front, (a(x, lo), a(x, hi), a(x, hi, high), a(x, lo, high)), index)
        trim = STEEL if index else k.rng.choice([CREAM, lin(0xA48376), lin(0x755753)])
        art.box(a(0, deep * 0.5, high), (w + 0.6, deep + 0.6, 0.35), h, trim)
        if high < 23:
            # The existing stone atlas has an awning at a quarter of the height.
            art.box(
                a(0, -0.44, high * 0.24),
                (w, 1.15, 0.27),
                h,
                k.rng.choice([SCARLET, INK, lin(0x1C706C), lin(0xAA5945)]),
            )
            if not index:
                for j in range(3):
                    start = k.rng.randrange(4)
                    # Pick only one window per storey. The stone mullion splits
                    # the lower two panes of each arched window in the atlas.
                    middle = w * (-0.322 + 0.205 * start)
                    z = high * (0.316, 0.556, 0.765)[j]
                    glow = k.rng.choice([lin(0xFFB24F), lin(0xD7A273), lin(0xFE8148), lin(0x664C68)])
                    for side in (-1, 1):
                        panel(
                            light,
                            [
                                a(middle + (side * 0.024 + du) * w, -0.182, z + dv * high)
                                for du, dv in ((-0.016, 0), (0.016, 0), (0.016, 0.048), (-0.016, 0.048))
                            ],
                            glow,
                        )
        if detail:
            for j in (-1, 1):
                art.box(a(j * (w * 0.5 - 0.28), -0.25), (0.55, 0.44, high), h, trim)
                art.box(a(j * (w * 0.5 - 0.28), -0.25, high - 0.58), (0.82, 0.68, 0.48), h, CREAM)
            for z in (0.275, 0.708, 0.934):
                art.box(a(0, -0.23, high * z), (w + 0.12, 0.36, 0.18), h, trim)
            for j in range(-4, 5):
                art.box(a(j * w / 9, -0.31, high - 0.36), (0.36, 0.43, 0.37), h, trim)
            for j in range(-2, 3):
                art.box(a(j * w / 5, -0.2, 0), (0.25, 0.32, high * 0.24), h, trim)

    for d in range(-55, 9810, 21):
        for s in (-1, 1):
            plaza = s < 0 and (1660 < d < 1900 or 3180 < d < 3440 or 6700 < d < 6880)
            hill = s > 0 and 9060 < d < 9200
            if not (plaza or hill):
                detail = any(abs(d - c) < 53 for c in (85, 1765, 3320, 4900, 6775, 9125))
                index = 0 if k.rng.random() < 0.77 else 3
                building(
                    d,
                    s * k.rng.uniform(13.2, 15.8),
                    k.rng.uniform(16.4, 20.5),
                    k.rng.uniform(10.5, 17.2),
                    index,
                    detail,
                )
            if (
                d % 42 == -55 % 42
                and not (9020 < d < 9250 and s > 0)
                and not (s < 0 and (1740 < d < 1840 or 3264 < d < 3381))
            ):
                building(d + 13, s * k.rng.uniform(36, 56), k.rng.uniform(20, 31), k.rng.uniform(24, 55), 1)
    return building


def planter(art, a, x, y):
    art.tube(a(x, y), 0.35, 0.54, 0.71, SCARLET, lin(0xDD303E), 8, INK)
    for j in range(7):
        t = j * math.tau / 7
        top = a(x + 0.54 * math.cos(t), y + 0.54 * math.sin(t), 1.15 + 0.16 * (j % 3))
        beam(art, a(x, y, 0.65), top, 0.17, 0.09, lin((0x416E4C, 0x92AD62, 0x507044)[j % 3]))


def street(k, art, light, posters, trees):
    for d in range(-36, 9780, 26):
        if 9060 < d < 9200:
            continue
        # Advertising faces the approaching rider. Alternate the side of the mast.
        side = 1 if (d // 26) % 3 else -1
        if any(abs(d - c) < 27 for c in (92, 1775, 3332, 4903, 6780)):
            continue
        a, h = frame(k, d, 8 * side, -math.pi / 2 + 0.32 * side)
        art.tube(a(0, 0), 0.1, 0.065, 5.35, INK, INK, 7, INK)
        beam(art, a(0, 0, 5.2), a(1.32 * side, 0, 5.2), 0.07, 0.07, INK)
        x = 0.67 * side
        tile(posters, (a(x - 0.59, 0, 2.8), a(x + 0.59, 0, 2.8), a(x + 0.59, 0, 5.15), a(x - 0.59, 0, 5.15)), 0)
        if d % 78 == -36 % 78:
            p, _ = site(k, d, -9.82 * side)
            for angle in (0.12, 1.69):
                dx = 3.30 * math.cos(angle)
                dy = 3.30 * math.sin(angle)
                picture(trees, (p(-dx, -dy, 0.04), p(dx, dy, 0.04), p(dx, dy, 7.25), p(-dx, -dy, 7.25)), UV)
        # A pair of scarlet light tracks leads across the sidewalk into each venue.
        for row in (-0.45, 0.45):
            for j in range(7):
                center = k.road.pos(d + row, (7.55 + 0.82 * j) * side, 0.058)
                cx, cy, cz = center
                panel(
                    light,
                    [
                        (cx + 0.15 * math.cos(t * math.tau / 6), cy + 0.15 * math.sin(t * math.tau / 6), cz)
                        for t in range(6)
                    ],
                    ROSE,
                )
    # The sag, light colour and spacing vary along the route.
    for d in [92, 101, 114, *range(0, 9750, 42)]:
        if any(
            left < d < right
            for left, right in ((1728, 1820), (3270, 3400), (4710, 5100), (6740, 6820), (9010, 9250))
        ):
            continue
        a, h = site(k, d)
        for s in (-1, 1):
            art.box(a(0, s * 10.5), (0.13, 0.13, 7.5), h, INK)
        previous = None
        for i in range(-8, 9):
            t = i / 8
            point = a(0, 10.5 * t, 5.8 + t * t * 1.57)
            if previous:
                beam(art, previous, point, 0.022, 0.022, INK)
            previous = point
            c = (LIGHT, GOLD, ROSE, LIGHT, SKY)[(i + d // 42) % 5]
            # Two diamond silhouettes read as lamps even at grazing angles.
            x, y, z = point
            for dx, dy in ((0.094, 0), (0, 0.094)):
                panel(
                    light,
                    ((x - dx, y - dy, z - 0.135), (x, y, z - 0.24), (x + dx, y + dy, z - 0.135), (x, y, z)),
                    c,
                )


def towers(k, art, light, front):
    # Two unequal glass towers and a bridge high over Sainte-Catherine.
    a, h = frame(k, 182, -37, -2.36)
    for x, height in ((-14, 64), (14, 78)):
        art.box(a(x, 0), (18, 16, height), h, SLATE)
        for level in range(4):
            z = height * level / 4
            tile(front, [a(x + i, -8.06, z + j * height / 4) for i, j in ((-9, 0), (9, 0), (9, 1), (-9, 1))], 1)
        for j in range(-4, 5):
            art.box(
                a(x + j * 2, -8.2), (0.33 if j % 2 else 0.78, 0.3, height + 0.45), h, INK if j % 3 else STEEL
            )
        for j in range(1, int(height / 3.4)):
            art.box(a(x, 0, j * 3.4), (18.76, 16.86, 0.19), h, STEEL)
            light.box(
                a(x - 6 + (j * 11) % 12, -8.19, j * 3.4 + 0.28), (1.1, 0.1, 1.57), h, GOLD if j % 3 else LIGHT
            )
    art.box(a(0, -5, 31), (12, 5, 3.8), h, SLATE)
    for j in range(-4, 5):
        light.box(a(j, -7.59, 31.32), (0.84, 0.12, 2.94), h, lin(0xD39772))


def listener(art, a, h, x, y, z, n):
    """Vary hair, hats, height, skin tone and the arms that reach over the crowd."""
    shirt = lin((0x8B548C, 0x284452, 0x2E99B1, 0xF1BA52, 0xDE514D, 0x884F4F, 0xFFFFFF)[n % 7])
    skin = lin((0xF0B28B, 0x99533B, 0xB0794F, 0x643B33, 0xCA895F)[(n * 3) % 5])
    scale = 0.863 + (n % 8) * 0.035
    shade = lin(0x514757)
    panel(
        art,
        [
            a(x + 0.34 * math.cos(i * math.tau / 9), y + 0.21 * math.sin(i * math.tau / 9), z + 0.017)
            for i in range(9)
        ],
        shade,
    )
    trousers = lin((0x282639, 0x263446, 0x37426E, 0x384352, 0x624B51, 0x744850, 0x9D7A5C)[(n // 2) % 7])

    def p(u, v, w):
        return a(x + u * scale, y + v * scale, z + w * scale)

    for side in (-1, 1):
        beam(art, p(side * 0.16, 0, 0.04), p(side * 0.10, 0, 0.86), 0.138, 0.167, trousers)
        up = 1.66 if (n + side) % 3 == 0 else 1.09
        elbow = p(side * 0.35, 0.05, up)
        beam(art, p(side * 0.15, 0, 1.33), elbow, 0.125, 0.125, shirt)
        beam(art, elbow, p(side * 0.24, 0.19, up + 0.245), 0.088, 0.088, skin)
    art.tube(p(0, 0, 0.79), 0.19, 0.259, 0.64 * scale, shirt, shirt, 6, shirt)
    art.tube(p(0, 0, 1.41), 0.115, 0.152, 0.31 * scale, skin, skin, 7)
    hair = INK if n % 3 else lin(0x764C3B)
    art.tube(p(0, 0, 1.64), 0.165, 0.12, 0.14 * scale, hair, hair, 7, hair)
    if n % 4 == 0:
        art.box(p(0, 0.08, 1.74), (0.36, 0.39, 0.047), h, shirt)


def tables(art, a, h, n, linen):
    for i in range(n):
        x = (i - (n - 1) / 2) * 2.95
        art.tube(a(x, 0, 0.036), 0.12, 0.08, 0.74, INK, STEEL, 6)
        art.tube(a(x, 0, 0.65), 0.61, 0.59, 0.155, linen, linen, 12, linen)
        for s in (-1, 1):
            art.tube(a(x + 0.25 * s, 0, 0.81), 0.125, 0.14, 0.02, CREAM, CREAM, 10, CREAM)
            art.tube(a(x + 0.2 * s, 0.23, 0.8), 0.041, 0.05, 0.14, CREAM, LIGHT, 7, LIGHT)
            cx = x + s * 0.922
            for edge in (-1, 1):
                for side in (-1, 1):
                    beam(
                        art,
                        a(cx + edge * 0.23, side * 0.2, 0.02),
                        a(cx - edge * 0.19, side * 0.2, 0.49),
                        0.04,
                        0.05,
                        CREAM,
                    )
                art.box(a(cx + s * 0.18, edge * 0.2, 0.47), (0.045, 0.05, 0.45), h, CREAM)
            art.box(a(cx, 0, 0.44), (0.44, 0.48, 0.06), h, CREAM)
            art.box(a(cx + s * 0.18, 0, 0.74), (0.054, 0.48, 0.18), h, CREAM)


def brass_corner(k, art, light, posters):
    # The low riser is shared with the articulated street players.
    a, h = frame(k, 85, 9.36, -0.34)
    art.box(a(0, 0), (4.18, 1.89, 0.48), h, INK)
    light.box(a(0, -0.955, 0.18), (4.1, 0.015, 0.063), h, GOLD)
    for x in (-1.93, 1.93):
        art.box(a(x, 0.79), (0.071, 0.071, 3.47), h, INK)
    for j in range(-6, 7):
        art.box(a(0.3 * j, 0.76, 0.48), (0.298, 0.16, 2.69), h, SLATE if j % 2 else INK)
        globe(light, a(0.3 * j, 0.72, 3.284), 0.089, LIGHT)
    beam(art, a(-1.94, 0.76, 3.454), a(1.94, 0.76, 3.454), 0.068, 0.068, INK)
    for x in (-1.93, 0, 1.93):
        light.box(a(x, 0.687, 0.53), (0.037, 0.046, 2.51), h, ROSE if x else SKY)
    for d in (79.2, 91.3):
        for row in (-0.39, 0.39):
            for j in range(8):
                cx, cy, cz = k.road.pos(d + row, 7.05 + j * 0.702, 0.056)
                panel(
                    light,
                    [
                        (cx + 0.17 * math.cos(t * math.tau / 8), cy + 0.17 * math.sin(t * math.tau / 8), cz)
                        for t in range(8)
                    ],
                    lin(0xFF123D),
                )
    # A dark semicircle leaves air in front of the players.
    for i in range(16):
        t = -1.59 + i * 0.212
        if abs(t) < 0.63:
            continue
        listener(art, a, h, 3.23 * math.sin(t), 2.51 * math.cos(t) + 0.27, 0.04, i + 3)
    for x in (-2.48, 2.48):
        art.box(a(x, 0), (0.5, 0.53, 0.94), h, INK)
        disk(art, a, x, -0.275, 0.35, 0.2, SLATE)
        disk(art, a, x, -0.275, 0.68, 0.096, STEEL)
    a, h = frame(k, 99, 9.63, -0.222)
    tables(art, a, h, 3, SCARLET)
    for x in (-4.55, 4.55):
        planter(art, a, x, -1)
    for x in (-4.1, 4.1):
        art.box(a(x, -0.8), (0.115, 0.115, 3.28), h, INK)
    for j in range(-8, 9):
        x = j * 0.5
        c = SCARLET if j % 2 else CREAM
        panel(
            art,
            [
                a(x + u, v, z)
                for u, v, z in ((-0.25, -1.1, 3.2), (0.25, -1.1, 3.2), (0.25, 2.3, 4.04), (-0.25, 2.3, 4.04))
            ],
            c,
        )
        art.box(a(x, -1.1, 2.95), (0.505, 0.12, 0.263), h, c)
        globe(light, a(x, -1.1, 2.82), 0.077, LIGHT)
    art.box(a(0, -1.21, 3.13), (5.65, 0.18, 1.05), h, INK)
    sign(light, a, h, 0, -1.318, 3.35, "CAFÉ MUSIQUE", 0.87, 5.34)
    # Alternate a satin pennant with the district's concert poster.
    for d, side in ((81, -1), (81, 1), (93, 1), (103, -1), (112, 1), (1759, 1), (1774, 1)):
        a, h = frame(k, d, 10.72 * side, -1.57 + side * 0.4)
        art.tube(a(0, 0), 0.096, 0.082, 6.45, INK, STEEL, 8, STEEL)
        beam(art, a(0, 0, 6.32), a(1.64 * side, 0, 6.32), 0.066, 0.066, INK)
        x = 0.84 * side
        art.box(a(x, 0, 2.38), (1.49, 0.08, 3.77), h, lin(0x293B77))
        sign(light, a, h, x, -0.065, 5.45, "JAZZ", 0.71, 1.35)
        # U-shaped bow, tilted bell and three valve highlights.
        for start, end in (
            ((-0.5, 5), (-0.20, 5.15)),
            ((-0.2, 5.15), (-0.32, 3.39)),
            ((-0.32, 3.39), (-0.04, 3.1)),
            ((-0.04, 3.1), (0.32, 3.35)),
            ((0.32, 3.35), (0.27, 3.96)),
        ):
            beam(light, a(x + start[0], -0.078, start[1]), a(x + end[0], -0.078, end[1]), 0.114, 0.115, GOLD)
        panel(
            light,
            [a(x + u, -0.09, w) for u, w in ((0.21, 3.72), (0.38, 3.72), (0.56, 4.28), (-0.015, 4.17))],
            GOLD,
        )
        for j in range(3):
            disk(light, a, x - 0.088, -0.117, 3.77 + j * 0.235, 0.071, LIGHT, 7)
        sign(light, a, h, x, -0.065, 2.58, "MONTRÉAL", 0.33, 1.3)
    for d, s in ((113, -1), (134, 1), (1670, -1)):
        a, h = frame(k, d, 8.16 * s, -1.5 + 0.32 * s)
        art.tube(a(0, 0), 0.11, 0.09, 5.2, INK, INK, 6, INK)
        tile(
            posters, [a(x, -0.12, z) for x, z in ((-0.97, 2.79), (0.97, 2.79), (0.97, 4.78), (-0.97, 4.78))], 0
        )


def truss(art, a, x, y, height):
    for dx in (-0.4, 0.4):
        for dy in (-0.34, 0.34):
            beam(art, a(x + dx, y + dy), a(x + dx, y + dy, height), 0.11, 0.11, STEEL)
    for n in range(math.floor(height)):
        for side in (-1, 1):
            v = 0.4 * side
            beam(art, a(x - v, y - 0.34, n), a(x + v, y - 0.34, n + 1), 0.064, 0.064, STEEL)
            beam(art, a(x + v, y + 0.34, n), a(x + v, y - 0.34, n + 1), 0.064, 0.064, STEEL)


def main_stage(k, art, light, posters, crowd, band):
    a, h = frame(k, 1776, -22, -2.46)
    art.box(a(0, 3.5), (21.4, 8.2, 1.74), h, INK)
    art.box(a(0, 7, 1.7), (21, 0.45, 10.3), h, lin(0x241551))
    art.box(a(0, 3.12, 11.69), (22.6, 9.3, 0.74), h, INK)
    panel(art, [a(x, y, 11.68) for x, y in ((-11.3, -1.53), (-11.3, 7.77), (11.3, 7.77), (11.3, -1.53))], SLATE)
    # Backlit bars and striplights, framing the open area around the band.
    for i in range(-23, 24):
        if abs(i) < 7:
            continue
        top = 3.6 + 1.2 * math.sin(i * 0.36) + 0.52 * math.cos(i * 2.5)
        light.box(a(i * 0.406, 6.68, 2.12), (0.28, 0.08, top), h, (PURPLE, ROSE, SKY)[i % 3])
    for j in (-1, 1):
        for y in (0, 6.8):
            truss(art, a, 10.28 * j, y, 12)
        # Each cluster fans toward the front rail below.
        for i in range(9):
            x = 8.74 * j
            y = -0.69 - 0.019 * i**2
            z = 10.24 - 0.591 * i
            art.box(a(x, y, z), (1.53, 1.0, 0.545), h, INK)
            art.box(a(x, y - 0.509, z + 0.03), (1.42, 0.06, 0.47), h, SLATE)
            light.box(a(x + 0.56, y - 0.55, z + 0.16), (0.12, 0.05, 0.074), h, SKY)
        for i in range(3):
            x = j * (6.4 + i * 1.64)
            art.box(a(x, -0.91, 0.05), (1.60, 0.7, 0.99), h, INK)
            for side in (-1, 1):
                disk(art, a, x + 0.39 * side, -1.28, 0.525, 0.351, SLATE)
        # The portrait signs flank the stage instead of replacing live musicians.
        x = j * 12.93
        art.box(a(x, 0, 0.02), (4.23, 0.86, 11.5), h, INK)
        light.box(a(x, -0.445, 1.36), (3.88, 0.09, 9.8), h, PURPLE)
        for i in range(12):
            light.box(
                a(x - 1.65 + 0.3 * i, -0.513, 1.38),
                (0.20, 0.064, 0.6 + 1.74 * math.sin(0.5 * i) ** 2),
                h,
                ROSE if i % 3 else GOLD,
            )
        tile(
            posters,
            [a(x + u, -0.55, z) for u, z in ((-1.92, 7.36), (1.92, 7.36), (1.92, 11.12), (-1.92, 11.12))],
            1 if j > 0 else 0,
        )
        picture(
            band,
            [a(x + u, -0.55, z) for u, z in ((-1.93, 4.02), (1.93, 4.02), (1.93, 7.06), (-1.93, 7.06))],
            UV,
        )
        for x in (3, 6):
            for y in (1.15, 4.41):
                beam(art, a(j * x, y, 11.81), a(j * x, y, 10.83), 0.12, 0.12, INK)
        for i in range(4):
            beam(
                light,
                a(j * (1.75 + i * 1.52), 6.4, 10.4),
                a(j * (5.32 + i * 0.91), 6.4, 4.51),
                0.092,
                0.12,
                SKY,
            )
    for i in range(-10, 11):
        x = i
        beam(art, a(x, -1, 11.52), a(x + 1, -1, 10.83), 0.091, 0.091, STEEL)
        beam(art, a(x, -1, 10.83), a(x + 1, -1, 11.52), 0.097, 0.097, STEEL)
        for y in (-1, 2.45):
            art.box(a(x, y, 10.06), (0.63, 0.46, 0.72), h, INK)
            disk(light, a, x, y - 0.241, 10.39, 0.245, (ROSE, SKY, GOLD, LIGHT)[(i + int(y)) % 4])
    sign(light, a, h, 0, -1.571, 11.79, "J A Z Z    •    M O N T R É A L", 0.81, 19.7, 0xFFF1BC)
    sign(light, a, h, 0, 6.14, 7.03, "JAZZ", 2.9, 8.5, 0xF7BBEB)
    for z in (1.27, 1.6):
        light.box(a(0, -0.64, z), (20.6, 0.07, 0.08), h, ROSE)
    # Alternating row lengths leave small sightlines through the crowd.
    for i in range(4):
        for j in range(-12, 13):
            x = j * 0.74 + k.rng.uniform(-0.09, 0.09) + i % 2 * 0.25
            y = -3.15 - i * 0.95 + k.rng.uniform(-0.18, 0.18)
            if i == 3 and -3 < x < 3:
                continue
            listener(art, a, h, x, y, 0.064, k.rng.randrange(100))
    for x in (-9, -4.5, 0, 4.5, 9):
        art.box(a(x, -2.38), (0.1, 0.1, 1.11), h, INK)
    beam(art, a(-9, -2.38, 1.07), a(9, -2.38, 1.07), 0.096, 0.096, STEEL)
    for i in range(6):
        x = -8.75 + i * 3.5
        picture(
            crowd,
            (a(x - 1.75, -2.68), a(x + 1.75, -2.68), a(x + 1.75, -2.68, 2.03), a(x - 1.75, -2.68, 2.03)),
            UV,
        )


def flagstones(art, a, width, depth):
    """Sawn grey granite with warm and cool highlights across the joints."""
    palette = (0x787587, 0x87818B, 0x847E88, 0x777486, 0x786F80)
    for col in range(-width, width):
        for row in range(-depth, depth):
            x = col * 1.28
            y = row * 1.03
            p = (x, y, 0.056)
            i = (col * 17 + row * 3 + col * row) % len(palette)
            panel(
                art,
                [a(*p), a(x + 1.26, y, 0.056), a(x + 1.26, y + 1, 0.056), a(x, y + 1, 0.056)],
                lin(palette[i]),
            )


def woodbench(art, a, h, x, y):
    for leg in (-1.22, 1.22):
        art.box(a(x + leg, y), (0.185, 0.7, 0.42), h, CREAM)
    for j in range(4):
        art.box(a(x, y - 0.24 + j * 0.159, 0.42), (3.14, 0.144, 0.092), h, lin(0xB67550))
    art.box(a(x, y + 0.32, 0.51), (3.14, 0.111, 0.34), h, lin(0x955C49))


def balmoral(k, art, light, front, trees):
    # Two glazed masses above a scarlet atrium, separated by its diagonal cut.
    a, h = frame(k, 1751, -51, -2.69)
    for side in (-1, 1):
        x = side * 12.5
        art.box(a(x, 9), (19, 17.9, 28), h, SLATE)
        for floor in range(3):
            tile(
                front,
                [
                    a(x + u, -0.04, floor * 9.34 + z)
                    for u, z in ((-9.5, 0), (9.5, 0), (9.5, 9.36), (-9.5, 9.36))
                ],
                1,
            )
        for j in range(-5, 6):
            art.box(a(x + j * 1.8, -0.18), (0.28, 0.33, 28.39), h, STEEL)
        for j in range(10):
            art.box(a(x, 9, 2.97 * j), (19.45, 18.76, 0.17), h, STEEL)
        for j in range(4):
            art.box(a(x - 6 + j * 4, -0.5), (0.56, 0.59, 5.34), h, CREAM)
        beam(light, a(-3 + side * 2.3, -0.354, 1), a(3 + side * 2.3, -0.354, 28.1), 0.8, 0.71, SCARLET)
    art.box(a(0, 5), (8, 6, 27.78), h, lin(0x651E3F))
    for z in (6, 12, 18, 24):
        light.box(a(0, 1.18, z), (9, 1.44, 0.66), h, ROSE)
    a, h = site(k, 1774, -20)
    flagstones(art, a, 20, 12)
    for x, y in ((-1, 11), (5.68, 11.5), (-12, -12.7), (17, -5), (19, 2.8)):
        woodbench(art, a, h, x, y)
        for side in (-1, 1):
            planter(art, a, x + 2 * side, y)
    for x, y in ((-12, -17), (-18, -16), (-21, -11), (1, -20), (19, -8), (25, -4), (30, 6)):
        for angle in (-0.70, 0.87):
            dx = 4.16 * math.cos(angle)
            dy = 4.16 * math.sin(angle)
            picture(
                trees,
                (a(x - dx, y - dy), a(x + dx, y + dy), a(x + dx, y + dy, 9.3), a(x - dx, y - dy, 9.3)),
                UV,
            )
    # Stagger spectators by the crosswalk. Keep the whole near curb clear.
    for j in range(6):
        listener(art, a, h, -10.45 + j * 0.65, 9.86 + 0.24 * math.sin(j * 3.4), 0.065, j * 8 + 1)
    for j in range(4):
        listener(art, a, h, -6.12 + j * 0.57, 10.06 - j * 0.24, 0.065, j * 13 + 8)


def booths(k, art, light, trees):
    a, h = frame(k, 114, -9.52, -2.89)
    tables(art, a, h, 3, lin(0x176363))
    for j in (-3, 0, 3):
        art.tube(a(j, 0, 0.82), 0.033, 0.033, 1.94, INK, STEEL, 6)
        for i in range(10):
            c = SCARLET if i % 2 else CREAM
            t = i * math.tau / 10
            u = (i + 1) * math.tau / 10
            right = 1.34 * math.cos(t)
            nxt = 1.34 * math.cos(u)
            p = j + right
            q = j + nxt
            y1 = 1.34 * math.sin(t)
            y2 = 1.34 * math.sin(u)
            panel(art, [a(j, 0, 2.98), a(p, y1, 2.57), a(q, y2, 2.57)], c)
            panel(art, [a(p, y1, 2.57), a(q, y2, 2.57), a(q, y2, 2.39), a(p, y1, 2.39)], c)
    for i in range(7):
        x = i * 0.81 - 2.5
        listener(art, a, h, x, 1.42 + 0.095 * (i % 3), 0.06, i + 5)
    for d, side in ((87, -1), (109, 1), (126, -1), (133, 1), (1756, 1), (1778, 1)):
        a, h = site(k, d, side * 9.29)
        planter(art, a, 0, 0)
        for dx, dy in ((3, 2), (-2, 3)):
            picture(trees, (a(-dx, -dy, 0.27), a(dx, dy, 0.27), a(dx, dy, 8.14), a(-dx, -dy, 8.14)), UV)


def place_des_arts(k, art, light, front, trees):
    # The divided fan of jets and nine central outlets are animated in MontrealFestival.
    a, h = site(k, 3326, -18.4)
    art.box(a(0, 0), (45.4, 22.35, 0.115), h, lin(0x575875))
    wet = lin(0x3A4660)
    art.box(a(0, 0, 0.105), (31.6, 16.3, 0.039), h, wet)
    for row in range(-8, 9):
        art.box(a(0, row, 0.145), (31.6, 0.021, 0.009), h, STEEL)
    for col in range(-15, 16):
        art.box(a(col, 0, 0.145), (0.021, 16.2, 0.009), h, STEEL)
    for side in (-1, 1):
        art.box(a(0, 8.31 * side, 0.12), (31.9, 0.18, 0.036), h, INK)
        art.box(a(0, 8.64 * side, 0.12), (31.9, 0.32, 0.037), h, CREAM)
        for j in range(-13, 14):
            c = ROSE if (j % 3) else LIGHT
            light.tube(a(j * 1.12, 9.18 * side, 0.134), 0.14, 0.14, 0.027, c, c, 8, c)
        for j in range(5):
            woodbench(art, a, h, side * 18, -8 + j * 4)
    for x in (-21, 21):
        for y in (-9, 0, 9):
            planter(art, a, x, y)
    for x in (-23, -17, 16, 22):
        for j in range(3):
            listener(art, a, h, x + j * 0.65, 9 + 0.39 * math.sin(j * 7), 0.135, j * 3 + x)
    # Four elbowed light masts. Give each one a line of downlights.
    for x in (-22, -3.4, 10, 22):
        art.box(a(x, -9.76, 0.12), (1.43, 1.29, 1.44), h, SLATE)
        beam(art, a(x, -9.76, 1.5), a(x, -10.18, 8.52), 0.58, 0.601, CREAM)
        beam(art, a(x, -10.18, 8.37), a(x, -4.3, 13.67), 0.615, 0.626, CREAM)
        for j in range(5):
            y = -8.9 + j * 1.085
            z = 9.08 + j * 0.982
            art.box(a(x, y, z - 0.202), (0.84, 0.67, 0.39), h, STEEL)
            panel(
                light,
                [
                    a(x + u, y + v, z - 0.219)
                    for u, v in ((-0.38, -0.33), (-0.38, 0.33), (0.38, 0.33), (0.38, -0.33))
                ],
                LIGHT,
            )
    for i in range(7):
        art.box(a(0, -32 + i * 0.57, -0.08), (58, 3.92, 1.95 - i * 0.247), h, lin(0xC8B9B5))
    art.box(a(0, -44, -0.08), (64, 22, 1.92), h, lin(0x475C50))
    # This scene brings the hall and its raised esplanade next to the fountain court.
    hall, axis = frame(k, 3328, -53, -2.59)

    def ring(j, r, z):
        t = math.tau * j / 40
        return hall(r * math.sin(t), -r * math.cos(t), z)

    for j in range(40):
        pos = ring(j, 18.95, 1.8)
        art.tube(pos, 0.435, 0.385, 15, CREAM, LIGHT, 8, CREAM)
        for z, thick, radius in ((1.64, 0.33, 19.77), (9.2, 0.43, 19.1), (16.52, 1.21, 19.51)):
            beam(art, ring(j, radius, z), ring(j + 1, radius, z), 1.32, thick, CREAM)
        for floor in range(2):
            z = 1.83 + 7.3 * floor
            tile(
                front, [ring(i, 17.88, v) for i, v in ((j, z), (j + 1, z), (j + 1, z + 7.29), (j, z + 7.29))], 1
            )
            for kx in range(3):
                q = j + 0.23 + kx * 0.27
                p = ring(q, 17.99, z + 0.22)
                light.box(p, (0.47, 0.16, 5.73), axis + q * math.tau / 40, GOLD if (j + kx) % 3 else SKY)
    art.tube(hall(0, 0, 16.88), 19.97, 17.85, 1.8, CREAM, SLATE, 40, SLATE)
    art.tube(hall(0, 0, 18.65), 17.36, 13.14, 3.33, SLATE, STEEL, 40, STEEL)
    art.box(hall(0, -19.91, 16.1), (13.92, 1.21, 1.44), axis, SLATE)
    sign(light, hall, axis, 0, -20.59, 16.45, "PLACE DES ARTS", 1.22, 13.1, 0xFFDEA2)
    for x, height in ((-52, 24), (-34, 19), (36, 22), (53, 17)):
        art.box(a(x, -44), (17.46, 14, height), h, SLATE)
        for z in (0, height * 0.5):
            tile(
                front,
                (
                    a(x + 8.78, -36.95, z),
                    a(x - 8.78, -36.95, z),
                    a(x - 8.78, -36.95, z + height * 0.5),
                    a(x + 8.78, -36.95, z + height * 0.5),
                ),
                1,
            )
        for y in range(2, int(height), 3):
            art.box(a(x, -44, y), (18.1, 14.45, 0.24), h, STEEL)
    for w in (-43, -31):
        art.box(a(w, -26), (11.9, 16.4, 10.97), h, STEEL)
        tile(
            front,
            (a(w + 5.99, -17.77), a(w - 5.99, -17.77), a(w - 5.99, -17.77, 10.96), a(w + 5.99, -17.77, 10.96)),
            3,
        )
    for x in (-28, -23, 23, 28):
        for y in (-27, -18, -12):
            for dx, dy in ((4, 1), (-1, 4)):
                picture(
                    trees,
                    (a(x - dx, y - dy), a(x + dx, y + dy), a(x + dx, y + dy, 9.78), a(x - dx, y - dy, 9.78)),
                    UV,
                )


def bike_dock(k, art, light):
    # Small stagger at the front wheels and variation in colour help the row read in motion.
    for j in range(7):
        d = 4896 + 1.65 * j
        a, h = frame(k, d, 8.44, -0.83)
        art.box(a(0.955, 0), (0.24, 0.36, 0.868), h, STEEL)
        light.box(a(0.93, -0.19, 0.726), (0.109, 0.032, 0.065), h, SKY)
        if j == 4:
            continue
        for x in (-0.579, 0.579):

            def wheel(angle, cx=x, point=a):
                return point(cx + 0.313 * math.cos(angle), 0, 0.356 + 0.313 * math.sin(angle))

            for i in range(16):
                p = wheel(i * math.pi / 8)
                beam(art, p, wheel((i + 1) * math.pi / 8), 0.057, 0.056, INK)
                if not i % 2:
                    beam(art, a(x, 0, 0.356), p, 0.017, 0.013, STEEL)
            art.box(a(x, 0, 0.322), (0.067, 0.081, 0.067), h, STEEL)
        pipe = lin(0x2D8EB2) if j % 2 else STEEL
        for p, q in (
            ((-0.579, 0.356), (-0.114, 0.323)),
            ((-0.579, 0.356), (-0.211, 0.651)),
            ((-0.114, 0.323), (-0.238, 0.956)),
            ((-0.114, 0.323), (0.448, 0.762)),
            ((-0.21, 0.582), (0.457, 0.721)),
            ((0.579, 0.356), (0.38, 1.051)),
        ):
            beam(art, a(p[0], 0, p[1]), a(q[0], 0, q[1]), 0.061, 0.061, pipe)
        panel(
            art,
            [a(-0.811, -0.03, 0.346), a(-0.34, -0.03, 0.346), a(-0.36, -0.03, 0.663), a(-0.745, -0.03, 0.689)],
            pipe,
        )
        art.box(a(-0.223, 0, 0.927), (0.285, 0.152, 0.065), h, INK)
        art.box(a(0.38, 0, 1.05), (0.058, 0.59, 0.045), h, INK)
        art.box(a(0.629, 0, 0.78), (0.273, 0.351, 0.192), h, SLATE)


def village(k, art, light, posters, trees):
    a, h = frame(k, 4903, -11.7, -2.88)
    art.box(a(0, 1.52), (10.91, 3.35, 4.22), h, SLATE)
    art.box(a(0, 0.11, 4.17), (11.44, 3.83, 0.48), h, CREAM)
    art.box(a(0, -1.65, 3.46), (11.32, 0.403, 0.75), h, INK)
    sign(light, a, h, 3.15, -1.875, 3.57, "BEAUDRY", 0.713, 4.11)
    for j in range(-5, 6):
        light.box(a(j, -0.18, 0.25), (0.9, 0.071, 2.81), h, lin(0x557182))
        art.box(a(j, -0.23, 1.14), (0.94, 0.077, 0.172), h, GOLD)
    for j, colour in enumerate((0xE32E46, 0xF9853D, 0xFFC643, 0x46C279, 0x2C85D2, 0x9557BE)):
        x = -4.99 + j * 0.76
        light.box(a(x, -1.25), (0.376, 1.09, 3.54), h, lin(colour))
    tile(posters, (a(-1, -1.89, 3.21), a(1, -1.89, 3.21), a(1, -1.89, 5.21), a(-1, -1.89, 5.21)), 2)
    for j in range(1, 6):
        art.box(a(j, -0.32, 1.44), (0.047, 0.212, 0.35), h, STEEL)
        art.box(a(j, -0.31, 0.12), (0.92, 0.12, 0.084), h, INK)
        art.box(a(j, -0.31, 2.78), (0.92, 0.12, 0.06), h, STEEL)
        light.box(a(j, -0.358, 2.89), (0.824, 0.034, 0.14), h, LIGHT)
    for j in range(6):
        listener(art, a, h, 2 + j * 0.616, -1.826 + 0.312 * (j % 2), 0.046, j + 1)
    for d in (4861, 4883, 4917, 4942, 4959):
        for side in (-1, 1):
            p, b = site(k, d, side * 10.93)
            planter(art, p, 0, 0)
            for dx, dy in ((2.71, 1.28), (-1, 3)):
                picture(trees, (p(-dx, -dy, 0.1), p(dx, dy, 0.1), p(dx, dy, 6.841), p(-dx, -dy, 6.841)), UV)
            woodbench(art, p, b, 2.43, 0)
    bike_dock(k, art, light)
    shades = (0xE64092, 0xFF70AE, 0xE75BA5, 0xF196B3, 0xE15AD9, 0xC354CA, 0xAA79DD, 0xEF84BD)
    # A separate articulated row takes over at 4896 m.
    for i in range(-78, 100):
        d = 4896 + i * 1.79
        a, h = site(k, d)
        if i % 7 == 0:
            for side in (-1, 1):
                art.box(a(0, 10.61 * side), (0.134, 0.134, 7.56), h, SLATE)
                beam(art, a(0, 10.61 * side, 7.23), a(12.54, 10.61 * side, 7.23), 0.057, 0.057, INK)
        if i == 0:
            continue
        prev = None
        for j in range(-9, 10):
            v = j * 1.18
            up = 5.46 + 1.77 * (j / 9) ** 2
            if prev:
                beam(art, prev, a(0, v, up), 0.019, 0.022, INK)
            prev = a(0, v, up)
            tint = lin(shades[(i // 5 + 1 + (j // 3) % 2) % len(shades)])
            radius = (0.131, 0.197, 0.238)[(j * 2 + i) % 3]
            # Extra profile rings keep the near strands rounded against the sky.
            cx, cy, cz = a(0, v, up - radius)
            if abs(i) < 26:
                dark = tuple(value * 0.56 for value in tint[:3]) + (1,)
                light.tube((cx, cy, cz - radius), 0.243 * radius, 0.836 * radius, 0.487 * radius, dark, tint, 7)
                light.tube((cx, cy, cz - 0.513 * radius), 0.836 * radius, radius, 0.513 * radius, tint, tint, 7)
                light.tube((cx, cy, cz), radius, 0.834 * radius, 0.514 * radius, tint, tint, 7)
                light.tube(
                    (cx, cy, cz + 0.514 * radius),
                    0.834 * radius,
                    0.25 * radius,
                    0.486 * radius,
                    tint,
                    tint,
                    7,
                    tint,
                )
            else:
                globe(light, (cx, cy, cz), radius, tint, 5)


def scenery(k):
    art = Painted(k)
    k.B["FestivalBulbs"] = type(k.B["terrain"])("FestivalBulbs", "terrain")
    light = Painted(k, "FestivalBulbs")
    front = pictured(k, "MontrealFront")
    printwork = pictured(k, "JazzPrint")
    crowd = pictured(k, "FestAudience")
    band = pictured(k, "JazzBand")
    trees = pictured(k, "SummerTrees")
    ridge = pictured(k, "RoyalRidge")
    building = frontages(k, art, light, front)
    street(k, art, light, printwork, trees)
    towers(k, art, light, front)
    booths(k, art, light, trees)
    balmoral(k, art, light, front, trees)
    brass_corner(k, art, light, printwork)
    main_stage(k, art, light, printwork, crowd, band)
    steel = lin(0x626977)
    char = lin(0x242634)
    cream = lin(0xE2D0B6)
    blue = lin(0x2F6986)
    red = lin(0xD94464)
    warm = lin(0xFFD28C)

    def crowdrow(d, side, n):
        for j in range(n):
            a, _ = site(k, d + 8.8 * j, side)
            width = k.rng.uniform(6.5, 8.8)
            sgn = 1 if (j % 2) else -1
            picture(
                crowd,
                (
                    a(-width * 0.5 * sgn, 0, 0),
                    a(width * 0.5 * sgn, 0, 0),
                    a(width * 0.5 * sgn, 0, 2.15),
                    a(-width * 0.5 * sgn, 0, 2.15),
                ),
                UV,
            )

    for d in (6832,):
        a, h = site(k, d, -18.4)
        art.box(a(0, -4.8, 0), (24, 9.6, 1.4), h, char)
        art.box(a(0, -4.8, 10.7), (25.8, 11.3, 0.65), h, char)
        art.box(a(0, -9, 1.4), (22.9, 0.5, 8.5), h, lin(0x393045))
        for x in (-11.2, 11.2):
            truss(art, a, x, 0, 10.75)
            truss(art, a, x, -8.9, 10.75)
            for i in range(8):
                lamp = lin((0xF87796, 0x88B5ED, 0xFFC582)[i % 3])
                art.tube(a(x + 0.71, -0.26, 3.55 + i * 0.82), 0.19, 0.20, 0.27, lamp, lamp, 10, lamp)
            for i in range(5):
                art.box(a(x, -0.2, 5.2 + i * 0.81), (1.6, 1.06, 0.75), h, char)
        for side in (-1, 1):
            tile(
                printwork,
                (
                    a(6.5 * side, -8.68, 3.2),
                    a(10.3 * side, -8.68, 3.2),
                    a(10.3 * side, -8.68, 8.5),
                    a(6.5 * side, -8.68, 8.5),
                ),
                3,
            )
        for j in range(-5, 6):
            beam(art, a(j * 2, 0, 10.3), a(j * 2 + 2, 0, 9.63), 0.09, 0.09, steel)
            art.tube(a(j * 2.0, -0.1, 9.46), 0.22, 0.19, 0.36, red if j % 2 else blue, warm, 8, warm)

        for row in range(3):
            crowdrow(d - 43 + row * 1.5, -8.4 - row * 2.32, 9)
    place_des_arts(k, art, light, front, trees)
    village(k, art, light, printwork, trees)
    for d in (6740, 6794, 6823):
        building(d, 8.3, 7.8, 3.9, 2)
        a, h = site(k, d, -8)
        for j in (-2, 0, 2):
            art.tube(a(j, 0, 0), 0.08, 0.09, 0.82, char, char, 8, char)
            art.tube(a(j, 0, 0.82), 0.52, 0.52, 0.08, cream, cream, 14, cream)
    for d in (6791,):
        a, h = site(k, d, -7.4)
        for j in range(7):
            art.box(a(j * 0.95, 0, 0), (0.35, 0.5, 0.89), h, steel)
            beam(art, a(j * 0.95, 0.68, 0.58), a(j * 0.95 + 0.52, 0.68, 0.99), 0.08, 0.08, blue)
        tile(printwork, (a(0, -1.5, 2.7), a(2, -1.5, 2.7), a(2, -1.5, 4.0), a(0, -1.5, 4.0)), 2)
    a, h = site(k, 9190, 156)
    picture(ridge, (a(-81, 24, -1), a(81, -24, -1), a(81, -24, 37), a(-81, 24, 37)), UV)
    far = Painted(k, "peaks")
    a, h = site(k, 9190, 181)
    for j in range(-8, 9):
        height = 15 + 12 * math.cos(j * 0.17)
        far.tube(a(j * 10, 15, -10), 19.5, 13, height, lin(0x63755F), lin(0x435C50), 12, lin(0x486954))
    far.box(a(0, 15, 30), (1.1, 1.1, 11), h, cream)
    far.box(a(0, 15, 37), (5.3, 1.1, 1.1), h, cream)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 6.6,
    "land": {"mid": 0xA69A92, "low": 0x8F9987, "high": 0x70816A, "rock": 0x897D78},
    "sky": [0xFFB888, 0xC98899, 0x825F94, 0x534F8D, 0x333F73],
    "haze": 0x9D8AA6,
    "light": [0xFFD3A5, 1.85],
    "fill": [0xD4D4EC, 0xA29188],
    "sun_radius": 12,
    "sun_altitude": 0.28,
    "sun_azimuth": 0.8,
}
