"""St. Charles Avenue parade route across the neutral ground to Canal Street."""

import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin


def heading(distance):
    # scene-bend.ts counts clockwise, while Blender counts anticlockwise from +X.
    return -math.radians(6) * math.sin(distance / 250) * math.cos(distance / (2.7 * 250) + 1)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 2.4
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (s["level"] - mean) * 0.00082 if 0 <= d < length else 0
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": heading(d),
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * grade,
            }
        )
        turn = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(turn)
        y += bc.STEP * math.sin(turn)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.082


# Lateral coordinates in the bake increase to the left. The cycling lanes run
# through the middle, the parade travels beside them and both tracks lie right.
TRACKS = (-6.6, -10.1)
PALETTE = (0xAC55EC, 0x36C988, 0xFFD34E)
GOLD = lin(0xFFC559)
IRON = lin(0x302D43)
IVORY = lin(0xFBE5BF)
AMBER = lin(0xFFB450)


def pavement(r, st, length, col, bc):
    del st, length
    lane = bc.Builder("ParadeAvenue", "terrain")
    lane.colours = []
    lane.uvs = []
    sections = [
        (-30, -20, 0.14, 0x625967),
        (-20, -13, 0, 0x484457),
        (-13, -12.73, 0.15, 0xB8A7A2),
        (-12.73, -11.43, 0.13, 0x596145),
        (-8.77, -7.93, 0.13, 0x4F5B42),
        (-5.27, -3.97, 0.13, 0x5F6D43),
        (-3.97, -3.76, 0.14, 0xC0ABA4),
        (-3.76, -3.45, 0.005, 0x51495D),
        (-3.45, 3.45, 0, 0x474358),
        (3.45, 7.95, 0, 0x484154),
        (7.95, 8.22, 0.12, 0xAB9895),
        (8.22, 12.4, 0.12, 0x6D6371),
        (12.4, 28, 0.10, 0x514F4D),
    ]
    for centre in TRACKS:
        # The city's five foot two and a half inch gauge, polished heads and
        # narrow strips of shadow on either side of the steel.
        sections.append((centre - 0.73, centre + 0.73, 0.08, 0x53553C))
        for side in (-1, 1):
            x = centre + 0.794 * side
            a, b = sorted((centre + 1.33 * side, x + 0.064 * side))
            sections.extend(
                (
                    (a, b, 0.08, 0x596045),
                    (x - 0.064, x + 0.064, 0.087, 0x242537),
                    (x - 0.045, x + 0.045, 0.11, 0xDFC8BB),
                )
            )
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        downtown = d >= 6780
        for left, right, z, c in sections:
            if downtown and c in (0x53553C, 0x596045, 0x5F6D43, 0x4F5B42, 0x596145):
                c = 0x5B5363
            lane.quad(r.at(i, left, z), r.at(i + 1, left, z), r.at(i + 1, right, z), r.at(i, right, z))
            lane.colours.extend([lin(c)] * 4)
            lane.uvs.extend(
                (
                    (d / 32, left / 16),
                    ((d + bc.STEP) / 32, left / 16),
                    ((d + bc.STEP) / 32, right / 16),
                    (d / 32, right / 16),
                )
            )
        for x, z in ((-13, 0.15), (-3.76, 0.14), (7.95, 0.12)):
            lane.quad(r.at(i, x, -0.05), r.at(i + 1, x, -0.05), r.at(i + 1, x, z), r.at(i, x, z))
            lane.colours.extend([lin(0x4A4351)] * 4)
            lane.uvs.extend(
                ((d / 32, x / 16), ((d + bc.STEP) / 32, x / 16), ((d + bc.STEP) / 32, x / 16), (d / 32, x / 16))
            )
    lane.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("StCharlesGround", "terrain")
    b.colours = []
    for i in range(0, len(r.s) - 5, 5):
        b.quad(r.at(i, -680, -0.20), r.at(i + 5, -680, -0.20), r.at(i + 5, 680, -0.20), r.at(i, 680, -0.20))
        b.colours.extend([lin(0x685F56)] * 4)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.20

    b.build(col)
    return None, sample


def image_panel(mesh, coords, tile):
    u, v = tile
    picture(
        mesh,
        coords,
        ((u + 0.004, v + 0.004), (u + 0.496, v + 0.004), (u + 0.496, v + 0.496), (u + 0.004, v + 0.496)),
    )


def panel(art, at, x, y, z, width, height, tint):
    vertices = [at(x + u * width, y, z + v * height) for u, v in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))]
    art.face(vertices, (tint,) * 4)


def bunting(art, at, centre, y, z, width):
    # A fan of fabric hung between the two posts, with three nested scallops.
    for i, colour in enumerate(PALETTE):
        tint = lin(colour)
        for j in range(8):

            def rim(q, r):
                a = q * math.pi / 8
                return at(centre + width * 0.5 * math.cos(a), y, z - (0.25 + r * 0.21) * math.sin(a))

            art.face((rim(j, i), rim(j + 1, i), rim(j + 1, i + 1), rim(j, i + 1)), (tint,) * 4)


def mansion(k, art, d):
    at, h = site(k, d, 19)
    wood = lin(0xF7E2CA)
    shutter = lin(0x213B39)
    art.box(at(0, 6, -0.2), (17, 12, 11.65), h, lin(0xC6937D))
    art.roof(at(0, 6, 11.45), 18, 13, 3, h, lin(0x373249))
    for floor in (1.24, 5.94):
        art.box(at(0, -1.51, floor - 0.3), (17.9, 3.65, 0.3), h, wood)
        for j in (-7.86, -2.62, 2.62, 7.86):
            art.box(at(j, -2.98, floor), (0.42, 0.46, 4.5), h, wood)
            for z, w, thick in ((0, 0.71, 0.34), (4.17, 0.62, 0.19), (4.36, 0.86, 0.23)):
                art.box(at(j, -2.98, floor + z), (w, w, thick), h, IVORY)
        for j in (-5.24, 0, 5.24):
            door = floor < 2 and j == 0
            foot = floor + 0.04
            panel(art, at, j, -0.025, foot, 2.18, 3.68, wood)
            panel(art, at, j, -0.04, foot + 0.11, 1.93, 3.39, lin(0xFFCA77))
            for post in (-0.98, 0, 0.98):
                panel(art, at, j + post, -0.07, foot, 0.07, 3.54, IRON)
            for z in (0.8, 1.58, 2.34, 3.05):
                panel(art, at, j, -0.08, foot + z, 1.98, 0.074, IRON)
            if door:
                art.box(at(j, -0.12, floor), (2, 0.18, 2.68), h, shutter)
                for a in (-0.5, 0.5):
                    panel(art, at, j + a, -0.22, foot + 1, 0.73, 1.38, AMBER)
            for side in (-1, 1):
                art.box(at(j + side * 1.61, -0.095, foot), (0.91, 0.15, 3.66), h, shutter)
                for slat in range(14):
                    panel(art, at, j + side * 1.61, -0.19, foot + 0.18 + slat * 0.25, 0.79, 0.05, lin(0x607263))
            if door:
                continue
            for rail in (0.12, 1):
                art.box(at(j, -3.12, floor + rail), (4.9, 0.12, 0.088), h, IRON)
            for post in range(-9, 10):
                u = j + post * 0.25
                art.box(at(u, -3.12, floor + 0.16), (0.045, 0.06, 0.88), h, IRON)
                for s in (-1, 1):
                    beam(
                        art,
                        at(u, -3.13, floor + 0.57),
                        at(u + 0.125, -3.13, floor + 0.57 + s * 0.29),
                        0.047,
                        0.047,
                        IRON,
                    )
            if floor > 2:
                bunting(art, at, j, -3.28, floor + 0.99, 4.92)
    for n in range(7):
        art.box(at(0, -5.86 + n * 0.42, 0.08), (4.34, 0.43, 0.16 * (n + 1)), h, wood)
    for side in (-1, 1):
        beam(art, at(side * 2.09, -6.04, 1.17), at(side * 2.09, -3.09, 2.22), 0.085, 0.085, IRON)
        for i in range(7):
            art.box(at(side * 2.09, -5.89 + i * 0.42, 0.16 + i * 0.16), (0.05, 0.06, 1.01), h, IRON)
        for j in (2.76, 8.3):
            art.box(at(side * j, -6.45, 0.06), (0.62, 0.62, 1.68), h, wood)
            art.tube(at(side * j, -6.45, 1.74), 0.29, 0.12, 0.38, AMBER, IVORY, 8, IVORY)
        for z in (0.47, 1.52):
            art.box(at(side * 5.5, -6.45, z), (5, 0.13, 0.08), h, IRON)
        for j in range(19):
            art.box(at(side * (3.17 + j * 0.259), -6.45, 0.1), (0.058, 0.055, 1.6), h, IRON)
    for z, w in ((10.41, 17.9), (10.78, 18.43), (11.36, 18.68)):
        art.box(at(0, -1.49, z), (w, 4.04, 0.38), h, wood)


def frontages(k, art, avenue):
    for block, d in enumerate(range(-54, 8575, 21)):
        downtown = d > 6310
        for side in (1, -1):
            if side == 1 and (abs(d - 1578) < 23 or abs(d - 7500) < 36):
                continue
            if side == -1 and (abs(d - 7050) < 48 or abs(d - 7500) < 40):
                continue
            if min(abs(d - 6770), abs(d - 6805)) < 18:
                continue
            if block % 9 == 8 and not downtown:
                continue
            width = 20.86 if downtown else k.rng.uniform(12.5, 18.5)
            height = k.rng.uniform(9.6, 13.3) if downtown else k.rng.uniform(7.6, 10.1)
            dist = (14.2 if side == 1 else 22) + (0 if downtown else k.rng.uniform(1.3, 5.4))
            at, h = site(k, d, side * dist)
            wall = lin(k.rng.choice((0xB58D82, 0xAB928B, 0xDFA878, 0xD4BA98, 0xA0A299, 0x89969B)))
            art.box(at(0, side * 5, -0.25), (width, 10, height + 0.28), h, wall)
            if downtown:
                art.box(at(0, side * 5, height), (width + 0.21, 10.46, 0.49), h, IVORY)
                for z in (height * 0.36, height * 0.68):
                    art.box(at(0, -side * 0.95, z), (width, 2, 0.22), h, IRON)
                    for n in range(5):
                        art.box(at((n - 2) * 4.95, -side * 1.79, 0.11), (0.12, 0.12, z + 0.89), h, IRON)
                    art.box(at(0, -side * 1.78, z + 1), (width, 0.11, 0.08), h, IRON)
                    if 7820 < d < 8250:
                        for n in range(65):
                            panel(art, at, (n - 32) * 0.31, -side * 1.8, z + 0.19, 0.067, 0.82, IRON)
                        for n in (-7.4, -2.5, 2.5, 7.4):
                            bunting(art, at, n, -side * 1.91, z + 1, 4.82)
                if block % 3 == 0:
                    art.box(at(6, -side * 2.02, 5), (1, 2.18, 8), h, lin(0x373047))
                    neon = lin(k.rng.choice((0xF166B9, 0x36D6BB, 0xF7A23B)))
                    for n in range(8):
                        art.box(at(6, -side * 2.04, 5.26 + n * 0.98), (1.12, 2.27, 0.43), h, neon)
            else:
                art.roof(at(0, 5 * side, height), width + 0.31, 10.4, 2.14, h, lin(0x3D3748))
                if block % 3 != 1:
                    for n in (-0.39, -0.13, 0.13, 0.39):
                        art.box(at(width * n, -side * 1.23, 0.08), (0.3, 0.3, height - 0.19), h, IVORY)
                    for z in (height * 0.51, height - 0.18):
                        art.box(at(0, -side * 0.72, z), (width, 1.75, 0.21), h, IVORY)
                else:
                    art.box(at(0, -side * 1.76, 0.08), (width, 0.62, 1.12), h, lin(0x394731))
            if abs(d - 1578) < 190 or abs(d - 3180) < 60 or abs(d - 4740) < 80 or abs(d - 6240) < 66:
                for end in (-1, 1):
                    for n in (2.1, 6.7):
                        for level in (0.21, 0.62):
                            window(
                                art,
                                at,
                                end,
                                width * 0.5 + 0.05,
                                side * n,
                                height * level,
                                1.45,
                                2.23,
                                AMBER if level > 0.5 else IRON,
                            )
            # Deep corner windows keep the blocks legible on a grazing approach.
            for end in (-1, 1):
                for n in (2.1, 6.7):
                    art.box(at(end * (width / 2 + 0.02), side * n, height * 0.21), (0.042, 1.45, 2.23), h, IRON)
                    art.box(
                        at(end * (width / 2 + 0.02), side * n, height * 0.62), (0.044, 1.45, 2.23), h, AMBER
                    )
            facade = (
                at(-width / 2, -side * 0.05, 0.07),
                at(width / 2, -side * 0.05, 0.07),
                at(width / 2, -side * 0.05, height),
                at(-width / 2, -side * 0.05, height),
            )
            image_panel(avenue, facade, (0.5 if downtown else 0, 0))
    mansion(k, art, 1578)


def harmony(k, civic):
    # The low deck and ramp mark the transition from houses to downtown.
    for d, z in ((6770, 7.15), (6805, 10.2)):
        at, h = site(k, d)
        civic.box(at(0, 0, z), (16.2, 173, 1.08), h, lin(0x625F6B))
        for x in (-7.8, 7.8):
            civic.box(at(x, 0, z + 1.08), (0.54, 173, 0.82), h, lin(0x9F9396))
            for y in range(-76, 83, 14):
                civic.box(at(x, y, z + 1.92), (0.14, 0.12, 3.16), h, IRON)
                civic.box(at(x, y, z + 4.99), (0.76, 0.54, 0.22), h, IVORY)
        for y in (-45, -24, -12, 10.2, 27, 44):
            civic.box(at(0, y, -0.3), (2.4, 1.74, z - 0.5), h, lin(0x888089))
            civic.box(at(0, y, z - 1.51), (12.8, 2, 1.55), h, lin(0xB3A7A4))
            for x in (-5, 0, 5):
                civic.box(at(x, y, z - 0.16), (0.57, 2.3, 0.17), h, AMBER)
    at, h = site(k, 7050, -40)
    turf = lin(0x466341)
    stone = lin(0xCBB9AA)
    for z, r, next_r, high, tint in (
        (-0.6, 24.8, 24.8, 0.94, stone),
        (0.34, 22.4, 21, 1.22, turf),
        (1.56, 21, 20, 0.18, stone),
        (1.74, 18.9, 15.7, 1.24, turf),
        (2.98, 14, 14, 0.18, stone),
    ):
        civic.tube(at(0, 0, z), r, next_r, high, tint, tint, 48, tint)
    for n in range(4):
        angle = n * math.pi / 2
        for i in range(20):
            r = 24 - i * 0.89
            civic.box(
                at(math.cos(angle) * r, math.sin(angle) * r, 0.29), (1, 3.54, 0.155 * (i + 1)), h + angle, stone
            )
        for q in range(10):
            a = angle + 0.22 + q * 0.124
            civic.box(at(math.cos(a) * 14.94, math.sin(a) * 14.94, 2.87), (1.25, 2.02, 1), h + a, lin(0x284132))
        a = angle + math.pi / 4
        u, v = math.cos(a) * 8.74, math.sin(a) * 8.74
        civic.box(at(u, v, 3.16), (1.35, 1.35, 1.37), h, stone)
        civic.tube(at(u, v, 4.53), 0.4, 0.89, 0.92, IRON, lin(0x93775E), 12, IRON)
    for z, w, height in (
        (3.16, 10, 0.44),
        (3.6, 8.55, 0.55),
        (4.15, 7.56, 2.82),
        (6.97, 7.98, 0.63),
        (7.6, 5.85, 0.43),
    ):
        civic.box(at(0, 0, z), (w, w, height), h, stone)
    for z, r, rt, height in (
        (8.03, 2.73, 2.73, 0.53),
        (8.56, 2.39, 2.09, 0.71),
        (9.27, 2.08, 1.72, 16.91),
        (26.18, 1.73, 2.32, 0.86),
        (27.04, 2.52, 2.52, 0.4),
    ):
        civic.tube(at(0, 0, z), r, rt, height, stone, IVORY, 32, stone)
    for q in range(24):
        a = q * math.tau / 24
        beam(
            civic,
            at(math.cos(a) * 2.08, math.sin(a) * 2.08, 9.27),
            at(math.cos(a) * 1.72, math.sin(a) * 1.72, 26.18),
            0.083,
            0.09,
            lin(0xE5D1BB),
        )
    civic.box(at(0, 0, 27.44), (5.46, 5.46, 0.61), h, IVORY)


def gallier(k, civic, people):
    at, h = site(k, 7500)
    granite = lin(0xAB9696)
    marble = lin(0xECD9B9)
    civic.box(at(0, 44, 0), (38, 29, 16.6), h, lin(0x8B655E))
    for row in range(2):
        for j in range(-2, 3):
            y = 29.4
            x = j * 6.1
            z = 3.6 + row * 5.5
            panel(civic, at, x, y, z, 3.76, 4.58, marble)
            panel(civic, at, x, y - 0.06, z + 0.21, 3.05, 3.91, IRON)
            for a in (-0.62, 0.62):
                panel(civic, at, x + a, y - 0.13, z + 1.65, 1.03, 2.15, AMBER)
    for step in range(23):
        civic.box(at(0, 16 + step * 0.53, 0.08), (36.2, 0.55, 0.16 * (step + 1)), h, granite)
    civic.box(at(0, 29, 0), (36.2, 2.55, 3.76), h, granite)
    for row, count in ((21, 6), (26.8, 4)):
        for j in range(count):
            x = (j - (count - 1) * 0.5) * 6.08
            civic.box(at(x, row, 1.47), (2.64, 2.67, 2.33), h, granite)
            for z, r, r2, height in (
                (3.8, 1.29, 1.29, 0.3),
                (4.1, 1.18, 1, 0.46),
                (4.56, 1, 0.83, 9.36),
                (13.92, 1, 1.32, 0.87),
            ):
                civic.tube(at(x, row, z), r, r2, height, granite, IVORY, 16, marble)
            for flute in range(14):
                a = flute * math.tau / 14
                beam(
                    civic,
                    at(x + math.cos(a), row + math.sin(a), 4.56),
                    at(x + math.cos(a) * 0.84, row + math.sin(a) * 0.84, 13.92),
                    0.075,
                    0.066,
                    IVORY,
                )
            civic.box(at(x, row, 14.79), (2.83, 2.83, 0.54), h, marble)
    for width, z in ((36, 15.33), (37, 15.99), (37.6, 16.65)):
        civic.box(at(0, 24, z), (width, 10.8, 0.66), h, marble)
    civic.face((at(-18.8, 18.6, 17.31), at(18.8, 18.6, 17.31), at(0, 18.6, 21.85)), (granite, marble, marble))
    for side in (-1, 1):
        beam(civic, at(0, 18.6, 21.85), at(side * 18.85, 18.6, 17.31), 0.77, 0.62, IVORY)
        for j in range(7):
            u = (j + 0.55) * 1.48 * side
            civic.tube(at(u, 18.46, 17.36), 0.68, 0.29, 2.11 - j * 0.24, granite, IVORY, 6)
    for x in (-18.52, 0, 18.52):
        z = 21.95 if x == 0 else 17.61
        civic.tube(at(x, 18.55, z), 0.67, 0.13, 1.22, marble, IVORY, 7, IVORY)
    for j in range(5):
        panel(civic, at, (j - 2) * 6.08, 19.47, 9.06, 2.82, 6.2, lin(PALETTE[j % 3]))
        panel(civic, at, (j - 2) * 6.08, 19.41, 9.34, 2.54, 0.31, GOLD)
    for n in range(4):
        civic.box(at(0, 11.9 + n * 1.29, 0.12), (40, 1.35, 1.3 + n * 0.69), h, lin(0x632A8A))
        for j in range(12):
            u = (j - 5.5) * 3.23
            crowd(people, at, u, 11.95 + n * 1.29, 1.42 + n * 0.69, 2.55, 3.34)
    for j in range(10):
        bunting(civic, at, j * 4 - 18, 11.19, 1.35, 3.96)
    for i in range(-9, 10):
        civic.tube(at(i * 2.07, 11.13, 1.29), 0.092, 0.086, 0.18, AMBER, IVORY, 6, IVORY)
    # Lafayette Square across the avenue, a lit green between taller blocks.
    civic.box(at(0, -39, 0.13), (74, 36, 0.10), h, lin(0x354D33))
    for i in range(-3, 4):
        civic.box(at(i * 9.7, -40, 0.23), (1.85, 36, 0.082), h, granite)


def skyline(k, art):
    for d in range(5460, 8590, 37):
        for side in (-1, 1):
            height = k.rng.uniform(19, 41) + (k.rng.uniform(0, 33) if d > 6660 else 0)
            dist = k.rng.uniform(62, 96)
            if side < 0 and abs(d - 7050) < 105:
                dist += 41
                height *= 0.57
            at, h = site(k, d, side * dist)
            wide = k.rng.uniform(19, 34)
            art.box(
                at(0, 0, -0.36),
                (wide, 25, height),
                h,
                lin(k.rng.choice((0x3D3652, 0x423D5A, 0x665467, 0x635564))),
            )
            # Narrow, unevenly lit bays on both elevations. On approach
            # the end wall occupies more of the view than the long face.
            for level in range(3, int(height) - 1, 3):
                glow = k.rng.random()
                for n in range(7):
                    x = (n - 3) * wide / 7
                    tint = lin(0xE2B582 if (glow * 10 + n * 1.13) % 4 < 0.96 else 0x666885)
                    panel(art, at, x, -side * 12.61, level, wide * 0.097, 1.29, tint)
                for end in (-1, 1):
                    for n in range(6):
                        y = (n - 2.5) * 3.91
                        tint = lin(0xF5AB61 if (glow * 13 + n * 1.43 + end) % 4 < 0.86 else 0x585770)
                        art.face(
                            [
                                at(end * (wide * 0.5 + 0.088), y + dy, level + up)
                                for dy, up in ((-1.41, 0), (1.41, 0), (1.41, 1.41), (-1.41, 1.41))
                            ],
                            (tint,) * 4,
                        )
            art.box(at(0, 0, height - 0.4), (wide * 0.67, 19, 3.1), h, lin(0x473D57))


def crowd(people, at, u, v, z, height, width, skew=0):
    if len(people.faces) % 7 in (0, 2, 3):
        width = -width
    a, b = width / 2, skew * width / 2
    image_panel(
        people,
        (at(u - a, v - b, z), at(u + a, v + b, z), at(u + a, v + b, z + height), at(u - a, v - b, z + height)),
        (0.5, 0.5),
    )


def spectators(k, art, people):
    for d in range(-36, 8550, 7):
        busy = any(
            abs(d - centre) < width
            for centre, width in ((3180, 201), (4740, 225), (6240, 199), (7500, 112), (7960, 214))
        )
        for side in (-1, 1):
            if not busy and k.rng.random() < 0.54:
                continue
            if side == 1 and (abs(d - 1578) < 19 or abs(d - 7500) < 25):
                continue
            if side == -1 and abs(d - 7050) < 45:
                continue
            if side == 1:
                y = 8.48
            else:
                # Keep people off both tram tracks. Once the last streetcar is
                # past, the crowd also lines the close edge of the median.
                # Leave a gap for the camera as it pans across the road.
                setback = any(abs(d - m) < 53 for m in (3196, 4754, 6253, 7496, 7974))
                y = -4.59 if d > 2740 and not setback else -12.37
            at, h = site(k, d, y)
            height = k.rng.uniform(2.16, 2.69)
            for j in (-1, 1):
                crowd(people, at, 1.69 * j, side * 0.16, 0.14, height, k.rng.uniform(3.13, 3.85), j * 0.16)
            if busy and side > 0:
                for j in (-2.2, 1.44):
                    crowd(people, at, j, 1.47, 0.18, height + 0.39, 4.05, -0.15)
            # Welded barricade, with two feet and a narrow centre rail.
            for z in (0.42, 1.14):
                beam(art, at(-3.41, -side * 0.42, z), at(3.41, -side * 0.42, z), 0.064, 0.076, lin(0x9E94A2))
            for x in (-3.28, 3.28):
                art.box(at(x, -side * 0.42, 0.13), (0.071, 0.077, 1.03), h, IRON)
                if busy:
                    art.box(at(x, -side * 0.42, 0.12), (0.13, 0.84, 0.073), h, IRON)
            if not busy:
                continue
            for j in range(11):
                panel(art, at, j * 0.57 - 2.85, -side * 0.42, 0.46, 0.052, 0.69, lin(0xABA0A7))
            if side < 0 or d % 3:
                continue
            # A parade ladder with a painted seat box, braced on the sidewalk.
            tint = lin(k.rng.choice(PALETTE))
            for x in (-0.39, 0.39):
                for a in (-1, 1):
                    beam(art, at(x, 1 + a * 0.75, 0.12), at(x, 1, 2.32), 0.081, 0.10, tint)
            for j in range(1, 6):
                art.box(at(0, 0.25 + j * 0.114, 0.12 + j * 0.34), (0.86, 0.13, 0.055), h, AMBER)
            art.box(at(0, 1, 2.17), (1.07, 0.81, 0.41), h, tint)
            panel(art, at, 0, 0.58, 2.27, 0.99, 0.11, GOLD)


def ribbons(k, art, at, z):
    for q in range(6):
        u = k.rng.uniform(-2.9, 2.9)
        drop = k.rng.uniform(0.25, 1.81)
        v = k.rng.uniform(-1, 0.8)
        color = lin(k.rng.choice((*PALETTE, 0xD8CFEE, 0xD95C84)))
        for j in range(16):
            t = j / 15
            a = t * math.pi
            art.box(
                at(u - 0.32 * math.cos(a), v + 0.22 * t, z - math.sin(a) * drop),
                (0.069, 0.069, 0.083),
                a,
                color,
            )


def avenue_trees(k, art, people):
    for side in (-1, 1):
        for d in range(-38 + (side + 1) * 5, 7840, 27):
            if (side == 1 and (abs(d - 1578) < 20 or abs(d - 7500) < 35)) or abs(d - 7050) < 48:
                continue
            if 6600 < d < 6880 or d % 7 == 0:
                continue
            at, _ = site(k, d, side * (11.62 if side == 1 else 20.23))
            height = k.rng.uniform(10.8, 15.7)
            span = height * 0.59
            # Two canopy planes, offset in angle from the road, and a real
            # trunk branching away from the walk to break the flat silhouette.
            for angle in (0.27, 1.82):
                u = math.cos(angle) * span
                v = math.sin(angle) * span

                # Keep the trunk narrow at head height. Only the branches
                # span the parade strip, above the highest of the plumes.
                clearance = 6.1 if min(abs(d - 4753), abs(d - 7973)) < 32 else 4.4
                fork = clearance / (height - 0.13)
                for a, b, low, high in ((-0.37, 0.37, 0, fork), (-1, 1, fork, 1)):
                    points = [(q, w) for q, w in ((a, low), (b, low), (b, high), (a, high))]
                    coords = [at(u * q, v * q, 0.13 + w * (height - 0.13)) for q, w in points]
                    uv = [(0.25 + q * 0.246, 0.504 + 0.492 * w) for q, w in points]
                    picture(people, coords, uv)

            art.tube(at(0, 0, 0.01), 0.74, 0.41, 3.42, lin(0x503532), lin(0x38252B), 7)
            for x in (-1, 1):
                beam(art, at(0, 0, 2.43), at(x * 3, -side * 1.62, 5.72), 0.41, 0.46, lin(0x352735))
                beam(
                    art,
                    at(x * 3, -side * 1.62, 5.72),
                    at(x * 5.3, -side * 2.45, 6.3),
                    0.26,
                    0.28,
                    lin(0x463239),
                )
            if side == 1 and any(abs(d - m) < 44 for m in (80, 1560, 3180, 4740, 6240)):
                ribbons(k, art, at, 5.79)
    for d in range(7666, 8530, 31):
        at, _h = site(k, d, -12.52)
        high = k.rng.uniform(7.8, 13.2)
        art.tube(at(0, 0, 0.11), 0.32, 0.23, high, lin(0x52333A), lin(0xB38354), 8)
        for z in range(2, int(high)):
            art.tube(at(0, 0, z), 0.292, 0.29, 0.13, AMBER, IVORY, 6)
        for j in range(19):
            a = j * 2.4
            x, y = math.cos(a), math.sin(a)
            end = k.rng.uniform(-2.65, 1.53)
            arc = at(2.15 * x, 2.15 * y, high + 0.97)
            color = lin(k.rng.choice((0x50764D, 0x839050, 0x3B6547)))
            p = at(0, 0, high)
            l = at(x * 2.15 - 0.45 * y, y * 2.15 + 0.45 * x, high + 0.81)
            r = at(x * 2.15 + 0.45 * y, y * 2.15 - 0.45 * x, high + 0.81)
            tip = at(4 * x, 4 * y, high + end)
            art.face((p, l, arc, r), (color,) * 4)
            art.face((l, tip, r, arc), (color,) * 4)


def wires(k, art):
    for y in TRACKS:
        for d in range(-76, 8530, 16):
            beam(art, k.road.pos(d, y, 5.7), k.road.pos(d + 16, y, 5.7), 0.041, 0.044, IRON)
    for d in range(-64, 8530, 32):
        at, h = site(k, d, -8.35)
        art.tube(at(0, 0, 0.14), 0.166, 0.096, 6.96, IRON, lin(0x665965), 7)
        art.tube(at(0, 0, 0.14), 0.29, 0.225, 1.22, IRON, IRON, 7, IRON)
        for z in (5.79, 6.14):
            beam(art, at(0, -2.64, z), at(0, 2.64, z), 0.097, 0.086, IRON)
        for side in (-1, 1):
            beam(art, at(0, 0, 7.1), at(0, side * 2.37, 6.13), 0.063, 0.062, IRON)
            art.box(at(0, side * 1.75, 5.69), (0.21, 0.18, 0.22), h, lin(0xAA8F79))
    # The lights stand just outside the barrier. The paving shader uses
    # this same 32 metre rhythm for the bands of reflected light.
    for d in range(-64, 8520, 32):
        for side in (-1, 1):
            if side > 0 and (abs(d - 1578) < 11 or abs(d - 7500) < 20):
                continue
            at, h = site(k, d, side * (10.73 if side > 0 else 12.59))
            art.tube(at(0, 0, 0.12), 0.163, 0.061, 5.63, IRON, IRON, 7)
            for arm in (-1, 0, 1) if d >= 7430 else (0,):
                z = 5.75 - 0.74 * abs(arm)
                if arm:
                    beam(art, at(0, 0, 4.36), at(0.78 * arm, 0, z), 0.091, 0.091, IRON)
                art.tube(at(0.78 * arm, 0, z), 0.15, 0.31, 0.46, AMBER, IVORY, 7)
                art.tube(at(0.78 * arm, 0, z + 0.46), 0.31, 0.04, 0.29, IVORY, IVORY, 7)
            if 2450 < d < 7530 and d % 96 == 0:
                panel(art, at, 0, -side * 0.23, 2.2, 0.91, 2.08, lin(PALETTE[(d // 96) % 3]))
                panel(art, at, 0, -side * 0.26, 2.36, 0.91, 0.13, GOLD)


def throws(k, art):
    # Dense patches where a float has passed. Leave the rider's line clean.
    for centre in (3190, 4750, 6250, 7500, 7960):
        for j in range(76):
            d = centre + k.rng.uniform(-80, 71)
            v = k.rng.choice((-3.59, 3.62, 7.81))
            at, h = site(k, d, v)
            tint = lin(k.rng.choice((*PALETTE, 0xC2A9DF, 0xE56066)))
            if j % 4 == 0:
                art.tube(at(0, 0, 0.013), 0.054, 0.083, 0.144, lin(0xAB4C4F), IVORY, 6, lin(0x745058))
            if j % 2 == 0:
                angle = h + k.rng.random() * math.pi
                for i in range(16):
                    t = i * math.tau / 16
                    art.box(
                        at(0.195 * math.sin(t), 0.092 * math.cos(t), 0.017),
                        (0.047, 0.038, 0.029),
                        angle + t,
                        tint,
                    )
            for i in range(8):
                art.box(
                    at(k.rng.uniform(-0.91, 0.81), k.rng.uniform(-0.165, 0.165), 0.012),
                    (0.092, 0.05, 0.008),
                    i,
                    lin(k.rng.choice(PALETTE)),
                )


def window(art, at, end, x, y, z, wide, high, tint):
    # A side elevation viewed along the avenue. Draw all reveals outside
    # the wall, including the cornice shadow and sill.
    def rect(offset, span, bottom, height, color):
        coords = [
            at(end * (x + offset), y + dy * span, bottom + up * height)
            for dy, up in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
        ]
        art.face(coords, (color,) * 4)

    rect(0.03, wide + 0.27, z - 0.08, high + 0.28, IVORY)
    rect(0.044, wide, z, high, tint)
    rect(0.064, 0.092, z, high, IRON)
    for dv in (0.31, 0.65):
        rect(0.058, wide, z + dv * high, 0.063, IRON)
    rect(0.091, wide + 0.33, z - 0.18, 0.125, lin(0x917261))


def distant_gardens(k, art, people):
    # A second row of live oaks and boundary walls behind the street.
    # Properties have side yards. Keep a canopy visible through the gaps.
    for d in range(-57, 6385, 16):
        for side in (-1, 1):
            if side == 1 and 1441 < d < 1672:
                continue
            at, h = site(k, d, side * (42 + 3 * math.sin(d)))
            high = 14 + 3 * math.cos(d * 0.84 + side)
            w = 11.3 + math.sin(d * 0.41) * 1.9
            image_panel(people, (at(-w, -2, 0), at(w, 2, 0), at(w, 2, high), at(-w, -2, high)), (0, 0.5))
            art.box(at(0, 0, -0.15), (18, 0.85, 2.67), h, lin(0x374836))


def grounds(k, art, people):
    # Continue the tree line around the garden, including the recessed
    # properties that show through the gap beside the two-storey gallery.
    for d in range(1448, 1664, 11):
        at, h = site(k, d, 34 + 3 * math.cos(d))
        x, high = 9, 14 + 3 * math.cos(d * 2.15)
        image_panel(people, (at(-x, 0, 0.11), at(x, 0, 0.11), at(x, 0, high), at(-x, 0, high)), (0, 0.5))
        art.box(at(0, -3, 0.11), (12, 0.9, 2.67), h, lin(0x384E39))
    for d in (1549, 1563, 1592, 1605):
        at, h = site(k, d, 16.1)
        image_panel(people, (at(-6, -2, 0.125), at(6, 2, 0.125), at(6, 2, 13), at(-6, -2, 13)), (0, 0.5))
        art.tube(at(0, 0, 0.11), 0.52, 0.31, 4.42, lin(0x564144), lin(0x302636), 9)
        for side in (-1, 1):
            beam(art, at(0, 0, 3.11), at(side * 3.99, side * 1.41, 6.29), 0.36, 0.38, lin(0x432E2A))
        ribbons(k, art, at, 5.91)
        art.box(at(0, -3, 0.13), (9.8, 1.14, 1.28), h, lin(0x465A31))
    at, h = site(k, 1578, 19)
    for end in (-1, 1):
        for y in (1.81, 5.71, 9.63):
            for z in (1.61, 6.17):
                window(art, at, end, 8.51, y, z, 1.85, 3.28, AMBER)
        art.box(at(5.63 * end, -4.69, 0.149), (5.81, 2.07, 0.85), h, lin(0x34502D))
        for q in range(21):
            art.tube(
                at((3.26 + q * 0.235) * end, -4.39 + 0.4 * math.cos(q), 0.91),
                0.169,
                0.221,
                0.243 + math.sin(q) * 0.115,
                IRON,
                AMBER,
                6,
                lin((0xD84175, 0xEEBCEA, 0xFFC56E)[q % 3]),
            )
        # Exposed timber ends below the gallery and a wraparound fascia.
        for z in (1.22, 5.94, 11.32):
            art.box(at(end * 8.55, 5.9, z), (0.22, 12.24, 0.23), h, IVORY)
        for z in (2.54, 7.68):
            for x in (2.47, 7.64):
                art.box(at(x * end, -2.75, z), (0.11, 0.84, 0.169), h, IRON)
                art.tube(at(x * end, -3.29, z), 0.156, 0.211, 0.449, AMBER, IVORY, 7, IVORY)
                art.tube(at(x * end, -3.29, z + 0.449), 0.264, 0.037, 0.189, IRON, IRON, 7, IRON)
    art.box(at(0, -1.4, 0.12), (16.94, 3.24, 0.802), h, lin(0x795858))


def markings(k, art):
    # Dashed line of worn white paint separating the rolling parade lane.
    for d in range(-64, 8590, 12):
        for lane in (3.51, -16.48):
            pts = (
                k.road.pos(d, lane - 0.058, 0.018),
                k.road.pos(d + 3.1, lane - 0.058, 0.018),
                k.road.pos(d + 3.1, lane + 0.058, 0.018),
                k.road.pos(d, lane + 0.058, 0.018),
            )
            art.face(pts, (lin(0xA9A0AB),) * 4)
    for d in (3090, 3781, 4860, 6102, 6682, 6892, 7257, 7546, 7728, 7883, 8079, 8220, 8372):
        at, h = site(k, d)
        for j in range(14):
            art.box(at(0, -3.25 + j * 0.807, 0.011), (3.26, 0.419, 0.009), h, lin(0xAEA4A9))


def city_lights(k, civic):
    # A ring of gallery windows and stoops behind Harmony Circle.
    for d in range(6926, 7160, 13):
        at, h = site(k, d, -75)
        high = 11.47 + 3.65 * math.cos(d * 3.2)
        civic.box(at(0, 0, -0.27), (12.97, 10, high), h, lin((0x6B5E6B, 0xAF7465, 0xA4867D)[d % 3]))
        civic.box(at(0, 0, high - 0.27), (13.27, 10.7, 0.55), h, IVORY)
        for n in (-5, -2.5, 0, 2.5, 5):
            for z in range(1, int(high) - 2, 3):
                panel(civic, at, n, 5.03, z, 1.55, 2.52, IVORY)
                panel(civic, at, n, 5.08, z + 0.1, 1.36, 2.26, AMBER if (d + n + z) % 4 < 1.65 else IRON)
                panel(civic, at, n, 5.11, z + 1.34, 1.43, 0.086, IRON)
    at, h = site(k, 7050, -40)
    for j in range(36):
        a = (j + 0.55) * math.tau / 36
        if min(abs(math.cos(a)), abs(math.sin(a))) < 0.16:
            continue
        u, v = 19.6 * math.cos(a), 19.6 * math.sin(a)
        civic.tube(at(u, v, 1.35), 0.68, 0.58, 0.89, lin(0x38592A), lin(0x799055), 8, lin(0x52763F))
        if j % 2:
            continue
        civic.tube(at(u, v, 1.96), 0.092, 0.068, 2.78, IRON, IRON, 8)
        civic.tube(at(u, v, 4.74), 0.17, 0.263, 0.51, AMBER, IVORY, 7, IVORY)
        civic.tube(at(u, v, 5.25), 0.313, 0.012, 0.17, IRON, IRON, 7, IRON)


def scenery(k):
    art = Painted(k)
    avenue = pictured(k, "GardenDistrict")
    people = pictured(k, "KreweCrowd")
    k.B["Civic"] = type(k.B["terrain"])("Civic", "terrain")
    civic = Painted(k, "Civic")
    frontages(k, civic, avenue)
    harmony(k, civic)
    gallier(k, civic, people)
    skyline(k, civic)
    avenue_trees(k, art, people)
    spectators(k, art, people)
    wires(k, civic)
    throws(k, civic)
    city_lights(k, civic)
    markings(k, civic)
    grounds(k, civic, people)
    distant_gardens(k, civic, people)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": pavement,
    "terrain": {"sea": False},
    "road_half_width": 3.2,
    "land": {"mid": 0x524858},
    "sky": [0xF59B7F, 0xAD6588, 0x59457F, 0x342E66, 0x191846],
    "haze": 0x8F6382,
    "light": [0xFFCBA3, 1.23],
    "fill": [0xD3BBED, 0xA17C80],
    "sun_radius": 11,
    "sun_altitude": 0.087,
    "sun_azimuth": 0.51,
}
