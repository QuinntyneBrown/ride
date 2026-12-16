"""The Morfa approach and Ffordd Pen Llech's measured ramp above Tremadog Bay."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

WALL_START, WALL_END = 11084, 11220


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in st) / length

    def height(d):
        if d < 10840:
            return (
                13
                + 42 * smooth(780, 3200, d)
                + 18 * smooth(3250, 4500, d)
                - 35 * smooth(4500, 8800, d)
                + 3.4 * math.sin(d / 280) * (1 - smooth(10420, 10840, d))
            )
        if d < WALL_START:
            return 38 + 0.08 * (d - 10840) + 11 * smooth(10940, WALL_START, d)
        top = 38 + 0.08 * (WALL_START - 10840) + 11
        if d <= WALL_END:
            return top + 0.3745 * (d - WALL_START)
        return (
            top
            + 0.3745 * (WALL_END - WALL_START)
            + 15 * smooth(WALL_END, 11386, d)
            + 8 * smooth(11750, 12870, d)
            - 6 * smooth(13520, 14265, d)
        )

    def heading(d):
        base = 0.27 * math.sin(d / 212) + 0.17 * math.sin(d / 561)
        return base * (1 - smooth(10870, 11075, d) + smooth(11300, 11540, d)) + 2.53 * smooth(11198, 11222, d)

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
    return rows, st, length, mean, 0.08


def width(d):
    return 3.0 - 1.37 * smooth(10530, 10850, d) * (1 - smooth(11300, 11590, d))


def road(r, st, length, col, bc):
    b = bc.Builder("HarlechLane", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        j = i + 1
        l = width(p["d"])
        w = width(r.s[j]["d"])
        for a, e, z, c in (
            (-1.09, 1.09, 0.008, 0x8F8B76),
            (-1, 1, 0.038, 0x6B737B),
            (-0.83, -0.66, 0.044, 0x5B636F),
            (0.65, 0.81, 0.044, 0x596471),
        ):
            if 11192 <= p["d"] < 11228:
                # A twisted four-metre quad crests as much as 182 mm above
                # the centreline on this grade. Match Course.place's linear
                # centres, splitting the asphalt down the wheel track.
                cuts = (a, 0, e) if a < 0 < e else (a, e)
                for start, end in pairwise(cuts):
                    for sub in range(16):
                        d = p["d"] + bc.STEP * sub / 16
                        q = d + bc.STEP / 16
                        b.quad(
                            r.pos(d, l * start, z),
                            r.pos(q, l * start, z),
                            r.pos(q, l * end, z),
                            r.pos(d, l * end, z),
                        )
                        b.colours.extend([lin(c)] * 4)
            else:
                b.quad(r.at(i, l * a, z), r.at(j, w * a, z), r.at(j, w * e, z), r.at(i, l * e, z))
                b.colours.extend([lin(c)] * 4)

        # Keep the dashed line off the chase axis and reserve the narrow
        # upper street for chalk and rain.
        if 2880 < p["d"] < 4100:
            for v in (-2.86, -2.68, 2.68, 2.86):
                b.quad(r.at(i, v, 0.051), r.at(j, v, 0.051), r.at(j, v + 0.087, 0.051), r.at(i, v + 0.087, 0.051))
                b.colours.extend([lin(0xFFD035)] * 4)
            if i % 3 == 0:
                b.quad(r.at(i, -0.78, 0.051), r.at(j, -0.78, 0.051), r.at(j, -0.66, 0.051), r.at(i, -0.66, 0.051))
                b.colours.extend([lin(0xE2DDD0)] * 4)
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("HarlechBanks", "terrain")
    b.colours = []

    def pt(i, v):
        d = r.s[i]["d"]
        x, y, z = r.at(i, v)
        edge = smooth(5, 102, abs(v))
        # The adjoining bank drops toward the dunes after the upper switchback.
        drop = (v < 0 and 11210 < d < 13100) or (v > 0 and (d < 11198 or d > 13100))
        z += (max(3, z - 5) * -0.79 if drop else 26 + 14 * math.sin(d / 241)) * edge
        z += 5.1 * math.sin(d / 109 + v / 55) * edge
        if 0 < d < 465 and v > 12:
            # Keep a hummocky foreground between the embankment and the surf.
            z += 5 * math.sin(d / 44 + v / 23) * smooth(12, 63, v)
        if v > 5 and 13534 < d < 13820:
            # A level grass terrace under the swings and picnic tables.
            z = r.s[i]["z"] + (z - r.s[i]["z"]) * smooth(20, 35, v)

        return x, y, z - (0.32 if 11176 <= d <= 11240 else 0.14)

    for i in range(len(r.s) - 2):
        # Match the road's stations around the bend. A single eight metre
        # grass quad otherwise cuts across the inside of the hairpin.
        step = 1 if 11176 <= r.s[i & ~1]["d"] <= 11232 else 2
        if step == 2 and i % 2:
            continue
        narrow = 10340 < r.s[i]["d"] < 11780
        strips = (
            ((-4.3, -2.05, 0x7E885F), (-2.05, 2.05, 0x87916E), (2.05, 4.3, 0x76845E))
            if narrow
            else (
                (-190, -65, 0x859263),
                (-65, -22, 0x879465),
                (-22, -6, 0x76895F),
                (-6, 6, 0x86906E),
                (6, 22, 0x78845E),
                (22, 65, 0x8F9B70),
                (65, 190, 0x8C9A73),
            )
        )
        if narrow:
            # Carry the verge down to the hillside on the outside of each terrace.
            for v in (-4.3, 4.3):
                a = pt(i, v)
                e = pt(i + step, v)
                b.quad(a, e, (e[0], e[1], e[2] - 18), (a[0], a[1], a[2] - 18))
                b.colours.extend([lin(0x757A65)] * 4)
        for l, e, c in strips:
            pts = (pt(i, l), pt(i + step, l), pt(i + step, e), pt(i, e))
            b.quad(*pts)
            b.colours.extend([lin(c)] * 4)
    # Use a shared height field across both sides of the hairpin. Wide offset
    # ribbons self-intersect over the lower street where the direction reverses.
    local = [s for s in r.s if 10320 < s["d"] < 11800]
    xmin = math.floor((min(s["x"] for s in local) - 60) / 5) * 5
    xmax = math.ceil((max(s["x"] for s in local) + 60) / 5) * 5
    ymin = math.floor((min(s["y"] for s in local) - 45) / 5) * 5
    ymax = math.ceil((max(s["y"] for s in local) + 45) / 5) * 5
    pts = {}
    hill = local[::5]
    for x in range(xmin, xmax + 5, 5):
        for y in range(ymin, ymax + 5, 5):
            _, i, dist = r.tree.find((x, y, 0))
            q = r.s[i]
            # The ramp rises quickly. A small clearance under the verge keeps
            # the continuous terrain beneath the road between the grid samples.
            z = q["z"] - 3.4 - 0.22 * min(65, dist)
            if dist > 8 and 10360 < q["d"] < 11768:
                # Ease the hillside between the two ascending terraces.
                # A closest-point field alone jumps by several storeys on
                # the line equidistant from the lower and upper streets.
                total = weight = 0.0
                for other in hill:
                    r2 = (x - other["x"]) ** 2 + (y - other["y"]) ** 2
                    w = 1 / (1 + r2) ** 2
                    weight += w
                    total += w * other["z"]
                z += smooth(8, 24, dist) * (total / weight - q["z"])
            pts[x, y] = (x, y, z)
    for x in range(xmin, xmax, 5):
        for y in range(ymin, ymax, 5):
            b.quad(pts[x, y], pts[x + 5, y], pts[x + 5, y + 5], pts[x, y + 5])
            c = lin(0x78825E + int(3 * math.sin(x / 26 + y / 38)) * 0x010101)
            b.colours.extend([c] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        v = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return pt(i, v)[2]

    return None, sample


SLATE = lin(0x485269)
STONE = lin(0x999687)
IRON = lin(0x24303A)
CREAM = lin(0xF3EBD8)
WOOD = lin(0x896244)
IVY = lin(0x45692F)
MOSS = lin(0x83904C)


def swatch(mesh, points, tile, count, edge=0.004):
    u = tile / count + edge
    v = (tile + 1) / count - edge
    picture(mesh, points, ((u, edge), (v, edge), (v, 1 - edge), (u, 1 - edge)))


def pebble(art, centre, size, colour, n=7):
    """Low-poly broad leaves, rocks and the rounded backs of grazing sheep."""
    x, y, z = centre
    a, b, c = size

    def ring(i, r, height):
        angle = math.tau * i / n
        return (x + r * a * math.cos(angle), y + r * b * math.sin(angle), z + height * c)

    dark = tuple(0.46 * q for q in colour[:3]) + (1,)
    light = tuple(1.22 * q for q in colour[:3]) + (1,)
    for i in range(n):
        # Two offset shoulders soften the profile while preserving the
        # cool underside and sunlit crown at a distance.
        p, v = ring(i, 0.99, -0.24), ring(i + 1, 0.99, -0.24)
        u, w = ring(i + 0.2, 0.762, 0.61), ring(i + 1.2, 0.762, 0.61)
        art.face((p, v, w, u), (colour, colour, light, light))
        art.face((u, w, (x - 0.12 * a, y + 0.046 * b, z + c)), (light, light, light))
        art.face((v, p, (x, y, z - c)), (colour, colour, dark))


def coppice(k, art, d, v, size):
    at, _ = site(k, d, v)
    rng = k.rng
    art.tube(at(0, 0, -6), size * 0.063, size * 0.02, size * 0.72 + 6, lin(0x312A20), WOOD, 6)
    for j in range(6):
        x, y = math.cos(j * 2.41) * size * 0.19, math.sin(j * 2.41) * size * 0.21
        z = (0.51 + 0.32 * j / 6) * size
        beam(art, at(0, 0, 0.3 * size), at(x, y, z), size * 0.028, size * 0.025, WOOD)
        for _ in range(2):
            radius = rng.uniform(0.178, 0.32) * size
            c = lin(rng.choice((0x41623D, 0x395331, 0x647A3C, 0x6B863B, 0x455E38)))
            pebble(
                art,
                at(x + rng.uniform(-0.12, 0.12) * size, y + rng.uniform(-0.16, 0.16) * size, z),
                (radius, radius, radius * 1.11),
                c,
            )


def flowers(k, art, c, r=0.42, colour=0xB57BD6):
    rng = k.rng
    x, y, z = c
    for i in range(8):
        u, v = x + math.cos(i * 2.4) * r * 0.66, y + math.sin(i * 2.4) * r * 0.66
        pebble(art, (u, v, z + r * 0.72), (r * 0.75, r * 0.6, r * 0.8), rng.choice((IVY, MOSS, lin(0x29482F))), 5)
        top = z + r * rng.uniform(1.05, 1.7)
        pebble(art, (u, v, top), (r * 0.407, r * 0.419, r * 0.32), lin(colour), 6)
        pebble(art, (u - 0.05 * r, v, top + 0.13 * r), (r * 0.33, r * 0.31, r * 0.22), lin(colour + 0x131313), 5)


def fence(k, art, start, end, v, height=1.07, ground=0, wood=WOOD, step=3):
    for d in range(start, end, step):
        a, h = site(k, d, v)
        art.box(a(0, 0, ground - 0.24), (0.12, 0.14, height + 0.24), h, wood)
        b, _ = site(k, d + step, v)
        for z in (0.29, 0.61, 0.94):
            beam(art, a(0, 0, ground + z * height), b(0, 0, ground + z * height), 0.078, 0.114, wood)


def wall(k, art, stone, d, e, v, high):
    a, h = site(k, d, v)
    b, _ = site(k, e, v)
    for side in (-1, 1):
        y = side * 0.255
        pts = (a(0, y, -0.27), b(0, y, -0.27), b(0, y, high), a(0, y, high))
        t, l = (e - d) / 2.2, high / 1.15
        picture(stone, pts, ((0, 0), (t, 0), (t, l), (0, l)))
    art.face((a(0, -0.26, high), b(0, -0.26, high), b(0, 0.26, high), a(0, 0.26, high)), (MOSS,) * 4)
    if d < 260 or 10812 < d < 11270 or 13630 < d < 13730:
        # Vertical slate coping on a stepped footing.
        for j in range(19):
            at, h = site(k, d + j * (e - d) / 19, v)
            art.box(
                at(0, 0, high - 0.056),
                (0.32, 0.52, k.rng.uniform(0.10, 0.225)),
                h + 0.08,
                k.rng.choice((SLATE, STONE, lin(0x757B62))),
            )


def morfa(k, art):
    at, h = site(k, 108, 18)
    # Keep this formation straight for the two Class 158 coaches.
    art.box(at(13, 0, -5), (256, 3.49, 6.18), h, lin(0x6D6C6D))
    for side in (-1, 1):
        # Keep the normal pointing upwards on both slopes.
        lip = [
            at(-115, side * 1.73, 1.18),
            at(141, side * 1.73, 1.18),
            at(141, side * 5.5, -1.35),
            at(-115, side * 5.5, -1.79),
        ]
        art.face(lip[::side], (MOSS, MOSS, IVY, IVY))
        art.box(at(13, side * 0.717, 1.27), (256, 0.096, 0.11), h, lin(0xAAB2AC))
    for i in range(-114, 141):
        art.box(at(i, 0, 1.18), (0.18, 2.37, 0.1), h, WOOD)
    fence(k, art, 3, 234, 4.17)
    fence(k, art, -4, 252, -4.36)
    for d in (12, 22, 37, 52, 175, 189, 213, 230):
        coppice(k, art, d, 8.34, 6.3)
    for d in range(0, 370, 11):
        coppice(k, art, d, -k.rng.uniform(12, 36), k.rng.uniform(6, 11))
    # Patches of pale marram and small spikes of orchids between the slacks.
    for i in range(475):
        d = k.rng.uniform(28, 213)
        v = k.rng.choice((-1, 1)) * k.rng.uniform(3.36, 8.24)
        a, _ = site(k, d, v)
        for j in range(7):
            angle = j * 2.4
            x = math.cos(angle) * 0.22
            y = math.sin(angle) * 0.22
            art.face(
                (
                    a(x - 0.036, y, -0.28),
                    a(x + 0.036, y, -0.28),
                    a(x * 1.66 + 0.069, y * 1.79, k.rng.uniform(0.15, 0.61)),
                ),
                (IVY, MOSS, lin(0xE8CD89)),
            )
        if i % 6 == 0:
            beam(art, a(0, 0, -0.22), a(0, 0.068, 0.51), 0.022, 0.028, IVY)
            pebble(art, a(0, 0.068, 0.48), (0.062, 0.055, 0.132), lin(0xB653B2))
    for d, v in (
        (77, -6),
        (81, -8.2),
        (90, 7),
        (95, 6.4),
        (98, 8.8),
        (107, 9),
        (113, -5.7),
        (117, -7.8),
        (124, 7.2),
        (156, 8.3),
    ):
        a, h = site(k, d, v)
        for x in (-0.34, 0.34):
            for y in (-0.156, 0.156):
                art.box(a(x, y, -0.24), (0.10, 0.106, 0.64), h, lin(0x352F29))
        pebble(art, a(0, 0, 0.49), (0.81, 0.45, 0.53), CREAM)
        pebble(art, a(-0.54, 0, 0.53), (0.23, 0.244, 0.3), CREAM)
        pebble(art, a(-0.69, 0, 0.44), (0.16, 0.13, 0.19), IRON)
        pebble(art, a(0.06, 0, 0.858), (0.16, 0.163, 0.127), lin(0xA74438))
        for v0 in (-0.21, 0.21):
            pebble(art, a(-0.53, v0, 0.62), (0.10, 0.18, 0.081), IRON)


def lantern(k, art, d, v):
    at, h = site(k, d, v)
    reach = math.copysign(0.66, v)
    art.tube(at(0, 0, -0.26), 0.082, 0.049, 5.04, SLATE, lin(0xB6BAB0), 8)
    beam(art, at(0, 0, 4.77), at(0, -reach, 4.96), 0.055, 0.063, IRON)
    art.box(at(0, -reach, 4.86), (0.23, 0.43, 0.12), h, IRON)
    art.box(at(0, -reach, 4.81), (0.18, 0.36, 0.064), h, lin(0xFFE5B4))


def cottage(k, art, facades, d, v, j, detailed=False, shop=False, door=False):
    """A level floor above a masonry base on the incline, with stepped rooflines."""
    at, h = site(k, d, v)
    side = 1 if v > 0 else -1
    length = 7.88 if shop else 5.93 + j * 0.63
    high = 5.34 + (j % 3) * 0.44 + (d % 3) * 0.55 if shop else 4.92 + (j % 3) * 0.36
    z = 1.17 if WALL_START < d < WALL_END else 0.15 if shop else -0.11
    foot = 13 if 10500 < d < 11590 else 3
    wall = CREAM if j % 2 else STONE
    art.box(at(0, side * 2.665, z - foot), (length, 5.22, high + foot), h, wall)
    art.roof(at(0, side * 2.665, z + high), length - 0.22, 5.31, 2.16, h, SLATE)
    art.box(at(-length * 0.34, side * 2.72, z + high + 1.39), (0.67, 0.75, 1.94), h, lin(0x8C8272))
    # Correct texture orientation on both sides. The door jamb stays vertical.
    x = side * length / 2
    swatch(facades, (at(-x, 0, z), at(x, 0, z), at(x, 0, z + high), at(-x, 0, z + high)), j, 4)
    if not detailed:
        return
    art.box(at(-length * 0.34, side * 2.72, z + high + 3.29), (0.83, 0.93, 0.136), h, CREAM)
    for dx in (-0.18, 0.18):
        art.tube(
            at(-length * 0.34 + dx, side * 2.72, z + high + 3.4),
            0.11,
            0.094,
            0.39,
            lin(0x744333),
            lin(0xAD6343),
            8,
            IRON,
        )
    for i in range(1, 10):
        f = i / 10
        art.box(
            at(0, side * (-0.352 + 3.01 * f), z + high + 2.16 * f), (length + 0.33, 0.048, 0.031), h, lin(0x727985)
        )
    art.box(at(0, -0.32 * side, z + high - 0.08), (length + 0.42, 0.168, 0.136), h, IRON)
    art.tube(at(-length * 0.467, -0.11 * side, z - 1.62), 0.069, 0.069, high + 1.64, IRON, IRON, 7)
    for dx in (-0.28, 0.22):
        art.box(at(length * dx, -0.123 * side, z + high * 0.659), (1.72, 0.264, 0.137), h, CREAM)
    if not shop and (j == 2 or door):
        # A catslide dormer, a timber door with two upper lights and a pot.
        art.box(at(-0.96, side * 0.27, z + high - 0.19), (1.75, 1.9, 1.55), h, wall)
        art.roof(at(-0.96, side * 0.61, z + high + 1.29), 1.53, 2.22, 0.58, h + math.pi / 2, SLATE)
        art.box(at(-0.96, -0.709 * side, z + high), (0.99, 0.09, 1.08), h, CREAM)
        art.box(at(-0.96, -0.76 * side, z + high + 0.079), (0.85, 0.05, 0.92), h, IRON)
        for level in (0.359, 0.68):
            art.box(at(-0.96, -0.796 * side, z + high + level), (0.85, 0.035, 0.046), h, CREAM)
        art.box(at(-0.96, -0.795 * side, z + high + 0.08), (0.044, 0.032, 0.93), h, CREAM)
        art.box(at(side * 1.67, -0.093 * side, z), (1.33, 0.13, 2.46), h, CREAM)
        art.box(at(side * 1.67, -0.19 * side, z), (1.09, 0.092, 2.383), h, lin(0xBE2837))
        for off in (-0.225, 0.225):
            art.box(at(side * 1.67 + off, -0.255 * side, z + 1.44), (0.372, 0.05, 0.61), h, lin(0x353843))
        art.box(at(side * 1.67, -0.426 * side, z - 0.127), (1.33, 0.84, 0.137), h, SLATE)
        art.tube(at(side * 0.34, -0.42 * side, z), 0.176, 0.236, 0.354, lin(0x924130), lin(0xCA6D46), 8, IRON)
        flowers(k, art, at(side * 0.34, -0.42 * side, z + 0.29), 0.246, 0xD05592)
    if shop:
        shopfront(k, art, at, h, side, j)


def shopfront(k, art, at, h, side, j):
    fascia = lin((0x226458, 0x263644, 0x912745, 0x36527E)[j])

    def trim(x, out, z, w, t, height, tint):
        art.box(at(x, -side * out, z), (w, t, height), h, tint)

    trim(0, 0.06, 0.03, 7.7, 0.116, 3.18, fascia)
    for x in (-2.37, 2.37):
        trim(x, 0.139, 0.76, 2.52, 0.084, 1.72, lin(0x8FA6AA))
        trim(x, 0.187, 0.84, 2.32, 0.052, 1.54, lin(0x354954))
        for i in range(6):
            w = k.rng.uniform(0.15, 0.326)
            trim(
                x - 0.95 + i * 0.367,
                0.22,
                0.91,
                w,
                0.054,
                k.rng.uniform(0.134, 0.49),
                k.rng.choice((CREAM, lin(0xF2BF72), lin(0xAFCFBC))),
            )
        trim(x, 0.263, 1.89, 2.36, 0.074, 0.06, CREAM)
        for y in (-0.84, 0, 0.84):
            trim(x + y, 0.267, 0.85, 0.065, 0.07, 1.57, CREAM)
        trim(x, 0.27, 0.687, 2.64, 0.29, 0.097, CREAM)
    trim(0, 0.164, 0.07, 1.44, 0.089, 2.52, CREAM)
    trim(0, 0.23, 0.125, 1.21, 0.08, 2.38, IRON)
    for i in range(3):
        trim(0, 0.29, 0.643 + i * 0.592, 0.94, 0.05, 0.457, lin(0x567481))
    for x in (-3.68, -1.04, 1.04, 3.68):
        trim(x, 0.218, 0.08, 0.148, 0.175, 2.54, fascia)
        trim(x, 0.227, 0.06, 0.206, 0.205, 0.42, IRON)
    trim(0, 0.176, 2.62, 7.7, 0.164, 0.63, fascia)
    for z in (2.59, 3.24):
        trim(0, 0.242, z, 7.73, 0.24, 0.047, CREAM)
    # Recess the upper windows to break up the arcade.
    if j == 1:
        # Brass "CAFFI" on the Welsh tea shop fascia.
        glyphs = [
            [(1, 1), (0, 1), (0, 0), (1, 0)],
            [(0, 0), (0.44, 1), (0.56, 1), (1, 0), (0.75, 0.48), (0.25, 0.48)],
            [(0, 0), (0, 1), (1, 1), (0, 1), (0, 0.52), (0.81, 0.52)],
        ]
        for i in range(5):
            glyph = glyphs[i] if i < 3 else glyphs[2] if i == 3 else [(0.5, 0), (0.5, 1)]

            def letter(x, z, i=i):
                return at(side * ((i - 2) * 0.59 + 0.376 * (x - 0.5)), -side * 0.315, 2.735 + z * 0.397)

            for p, q in pairwise(glyph):
                beam(art, letter(*p), letter(*q), 0.048, 0.049, lin(0xF5D476))
    elif j == 3:
        for x in (-2.43, 2.43):
            trim(x, 0.53, 1.83, 2.81, 0.89, 0.139, fascia)
            trim(x, 0.96, 1.85, 2.84, 0.09, 0.14, CREAM)
            for dx in (-1.27, 1.27):
                beam(art, at(x + dx, -side * 0.875, 1.86), at(x + dx, -side * 0.27, 1.31), 0.079, 0.073, IRON)
    else:
        # Narrow individual scallops on the outer edge of a striped awning.
        for i in range(22):
            x = i * 0.33 - 3.63
            tint = fascia if i % 2 else CREAM
            pts = (
                at(x, -side * 0.28, 3.1),
                at(x + 0.333, -side * 0.28, 3.1),
                at(x + 0.333, -side * 1.39, 2.63),
                at(x, -side * 1.39, 2.63),
            )
            art.face(pts, (tint,) * 4)
            trim(x + 0.167, 1.39, 2.44, 0.334, 0.064, 0.198, tint)
    for x in (-3.39, 3.39):
        art.tube(at(x, -side * 0.68, 0.141), 0.186, 0.251, 0.41, WOOD, WOOD, 8, IRON)
        flowers(k, art, at(x, -side * 0.68, 0.534), 0.238, 0xC64876 if j % 2 else 0xD99A2D)


def flower_bike(k, art):
    a, h = site(k, 3428, -3.74)
    # Two dark wicker baskets hung from a bicycle leaning on the white rail.
    for i in range(20):
        art.box(a(-1.84 + 0.19 * i, -0.27, 0.15), (0.048, 0.051, 0.79), h, CREAM)
    for z in (0.29, 0.92):
        art.box(a(0, -0.27, z), (3.74, 0.071, 0.062), h, CREAM)
    for side in (-1, 1):
        x = side * 0.586

        def rim(angle, x=x):
            return a(x + math.cos(angle) * 0.347, 0, 0.497 + math.sin(angle) * 0.347)

        for i in range(21):
            p, q = rim(i * math.tau / 21), rim((i + 1) * math.tau / 21)
            beam(art, p, q, 0.05, 0.048, IRON)
            if i % 3 == 0:
                beam(art, p, a(x, 0, 0.497), 0.009, 0.009, SLATE)
        art.tube(a(x, 0, 0.865), 0.136, 0.214, 0.21, IRON, WOOD, 8, IRON)
        flowers(k, art, a(x, 0, 1.061), 0.204, 0xDF8021 if side > 0 else 0xEADBCA)
    for x, z, u, w in (
        (-0.586, 0.49, -0.12, 0.49),
        (-0.586, 0.49, -0.24, 0.92),
        (-0.12, 0.49, -0.24, 0.92),
        (-0.12, 0.49, 0.364, 0.86),
        (-0.24, 0.91, 0.364, 0.86),
        (0.586, 0.49, 0.31, 1.03),
    ):
        beam(art, a(x, 0, z), a(u, 0, w), 0.047, 0.044, IRON)
    art.box(a(-0.24, 0, 0.902), (0.212, 0.129, 0.079), h, IRON)
    art.box(a(0.32, 0, 1.01), (0.078, 0.462, 0.051), h, IRON)


def stryd_fawr(k, art, facades):
    for side in (-1, 1):
        for d in range(2876, 4100, 8):
            if 3392 <= d <= 3476:
                j = (d // 8 + (0 if side > 0 else 1)) % 4
                if d == 3436 and side > 0:
                    j = 1
                cottage(k, art, facades, d, side * 5.19, j, True, True)
            else:
                cottage(k, art, facades, d, side * (5.23 + k.rng.uniform(-0.12, 0.4)), k.rng.randrange(4))
            a, h = site(k, d, 4.16 * side)
            art.box(a(0, 0, -0.71), (8.1, 2.11, 0.85), h, lin(0x989796))
            art.box(a(0, -1.07 * side, -0.09), (8.12, 0.195, 0.235), h, lin(0xC9BDA7))
            if d % 32 == 4:
                lantern(k, art, d, side * 3.29)
    # Cast iron projecting bracket meets the animated sign hinge.
    a, h = site(k, 3432, 3.94)
    art.box(a(0, 0.46, 3.46), (0.09, 1.76, 0.093), h, IRON)
    beam(art, a(0, 1.18, 3.98), a(0, -0.19, 3.49), 0.044, 0.064, IRON)
    a, h = site(k, 3429, 3.55)
    for low, r1, r2, height, tint in (
        (0.15, 0.312, 0.309, 0.276, IRON),
        (0.39, 0.285, 0.28, 1.043, lin(0xCD2033)),
        (1.406, 0.349, 0.359, 0.086, lin(0xBA1424)),
        (1.49, 0.33, 0.08, 0.074, lin(0xDB2736)),
    ):
        art.tube(a(0, 0, low), r1, r2, height, tint, tint, 14, tint)
    art.box(a(-0.28, 0, 1.187), (0.05, 0.298, 0.065), h, IRON)
    art.box(a(-0.282, 0, 0.86), (0.023, 0.157, 0.219), h, CREAM)
    flower_bike(k, art)


def spectator(k, art, d, v, ground=0, marshal=False):
    a, h = site(k, d, v)
    rng = k.rng
    size = 1.04 if marshal else rng.uniform(0.86, 1.08)
    coat = (
        lin(0xF47925)
        if marshal
        else lin(rng.choice((0xDC3532, 0x20859B, 0x2A3F54, 0x457ABB, 0xDF9643, 0xAC2E6F, 0x448469)))
    )
    skin = lin(rng.choice((0xEABB9C, 0xAA6B4B, 0xF3C2A5, 0x865B41)))
    face = 1 if v < 0 else -1
    yaw = -0.77 if marshal else rng.uniform(-0.84, 0.39)
    c, s = math.cos(yaw), math.sin(yaw)

    def p(x, y, z):
        return a((c * x + s * y) * size, (c * y - s * x) * size * face, ground + z * size)

    leg = lin(rng.choice((0x273946, 0x334455, 0x242021, 0x3E3E38)))
    for x in (-0.104, 0.104):
        foot = x * 1.39
        rise = (c * foot) * 0.3745 if not marshal else 0
        knee = p(x * 1.17, 0.038, 0.438 + rise * 0.46)
        beam(art, p(foot, 0, 0.079 + rise), knee, 0.142, 0.141, leg)
        beam(art, knee, p(x, 0, 0.896), 0.176, 0.149, leg)
        art.box(p(foot, 0.061, -0.007 + rise), (0.159, 0.294, 0.129), h - yaw * face, IRON)
    art.tube(p(0, 0, 0.819), 0.19, 0.253, 0.62 * size, coat, coat, 9, coat)
    if marshal:
        for level in (1.01, 1.23):
            art.tube(p(0, 0, level), 0.245, 0.252, 0.079, CREAM, lin(0xF5E642), 9)
    art.tube(p(0, 0, 1.42), 0.094, 0.104, 0.12, skin, skin, 7)
    art.tube(p(0, 0, 1.5), 0.121, 0.146, 0.241 * size, skin, skin, 8, skin)
    art.tube(p(0, 0, 1.704), 0.162, 0.091, 0.103, IRON, coat, 9, coat)
    art.box(p(0, 0.137, 1.644), (0.224, 0.049, 0.047), h - yaw * face, IRON)
    art.box(p(0, 0.141, 1.587), (0.069, 0.067, 0.061), h - yaw * face, skin)
    if marshal or rng.random() < 0.61:
        art.box(p(0, 0.157, 1.721), (0.257, 0.163, 0.036), h - yaw * face, coat)
    for sign in (-1, 1):
        reach = 0.26 if marshal else rng.uniform(0.22, 0.47)
        height = 1.08 if marshal else rng.uniform(1.04, 1.639)
        elbow = p(sign * reach, 0.13, height)
        hand = p(
            sign * (reach + 0.02),
            0.36,
            height + (0.32 if marshal or height > 1.36 else rng.choice((-0.21, 0.18, 0.25))),
        )
        beam(art, p(sign * 0.172, 0, 1.36), elbow, 0.128, 0.135, coat)
        beam(art, elbow, hand, 0.102, 0.109, coat)
        pebble(art, hand, (0.093, 0.094, 0.132), skin, 6)


def road_sign(k, art, signs, d, v, tile):
    a, h = site(k, d, v)
    art.box(a(0, 0, -0.27), (0.105, 0.105, 2.84), h, SLATE)
    art.box(a(-0.058, 0, 1.45), (0.068, 1.404, 1.084), h, IRON)
    swatch(
        signs,
        (a(-0.098, 0.683, 1.48), a(-0.098, -0.683, 1.48), a(-0.098, -0.683, 2.498), a(-0.098, 0.683, 2.498)),
        tile,
        3,
    )


def chalk(k, art, d):
    # Welsh encouragement on the slope. Put every endpoint on the same
    # road plane, including the zigzags and the two uphill arrows.
    strokes = (
        ((0, 0), (0, 1), (0.63, 1), (1, 0.71), (1, 0.29), (0.63, 0), (0, 0)),
        ((1, 1), (0, 1), (0, 0), (1, 0)),
        ((0, 1), (0.27, 0), (0.51, 0.62), (0.77, 0), (1, 1)),
        ((1, 1), (0.22, 1), (0, 0.76), (0, 0.23), (0.25, 0), (1, 0)),
        ((0, 1), (0, 0), (0, 0.51), (1, 0.51), (1, 0), (1, 1)),
    )

    def p(x, y):
        return k.road.pos(d + y, 1.162 - 0.4 * x, 0.062)

    for j, glyph in enumerate(strokes):
        colour = CREAM if j % 2 == 0 else lin(0xE58B9C)
        for (x, y), (u, v) in pairwise(glyph):
            beam(art, p(j * 1.19 + x, y), p(j * 1.19 + u, v), 0.051, 0.009, colour)
    beam(art, p(1.19, 0.51), p(1.93, 0.51), 0.053, 0.008, CREAM)
    for centre in (1, 4.8):
        for off in (-0.71, 0.71):
            beam(art, p(centre + off, 1.26), p(centre, 1.94), 0.068, 0.01, CREAM)


def climb(k, art, facades, stone, fans, signs):
    for d in range(10344, 11672, 8):
        for side in (-1, 1):
            if 11176 <= d < 11256 or (side < 0 and 11096 <= d < 11176):
                continue
            wall(k, art, stone, d, d + 8, side * (width(d) + 0.39), 1.08 if side > 0 else 0.747)
    for d in range(10772, 11338, 11):
        if 11170 < d < 11252:
            continue
        for side in (-1, 1):
            if 10842 < d < 10896 and side > 0 or 11103 <= d < 11169:
                continue
            cottage(k, art, facades, d, side * 3.61, k.rng.randrange(4), 10840 < d < 10903)
    # The bottom of the real street is one way. A marshal and race barrier
    # separate the staged ascent from the public road.
    road_sign(k, art, signs, 10874, -2.42, 1)
    road_sign(k, art, signs, 10888, 2.46, 2)
    a, h = site(k, 10865.5, 2.32)
    art.tube(a(0, 0, -0.25), 0.053, 0.053, 2.91, SLATE, SLATE, 7)
    for j in range(28):

        def point(i):
            return a(-0.064, 0.438 * math.cos(i * math.tau / 28), 2.18 + 0.438 * math.sin(i * math.tau / 28))

        art.face((a(-0.064, 0, 2.18), point(j + 1), point(j)), (lin(0xE02131),) * 3)
    art.box(a(-0.078, 0, 2.086), (0.025, 0.627, 0.19), h, CREAM)
    spectator(k, art, 10870.1, 2.745, -0.118, True)
    for d in (10865, 10867, 10869, 10874):
        a, h = site(k, d, 1.79)
        art.box(a(0, 0, 0.027), (0.29, 0.29, 0.071), h, IRON)
        art.tube(a(0, 0, 0.09), 0.14, 0.036, 0.54, lin(0xCA4718), lin(0xF57428), 8)
        art.tube(a(0, 0, 0.31), 0.109, 0.081, 0.13, CREAM, CREAM, 8)
    for d in range(10845, 10948, 6):
        coppice(k, art, d, k.rng.uniform(11, 16), k.rng.uniform(13, 22))
    for d in range(10838, 10929, 9):
        coppice(k, art, d, 6.86, 7.68)
        flowers(k, art, k.road.pos(d + 2, -2.21, 0.77), 0.327, 0xCE3959)
    lantern(k, art, 10879, -2.44)
    for d in (10916, 10937, 10978, 11031, 11088, 11153, 11269, 11305):
        lantern(k, art, d, 2.65)
    # Banks of spectators and flowering hedges, with a clear riding lane
    # between the stepped terrace and the toe of the opposite wall.
    for d in range(11095, 11173, 2):
        a, h = site(k, d, -2.85)
        art.face(
            tuple(k.road.pos(d + x, v, 0.008) for x, v in ((-1, -4.3), (1, -4.3), (1, -1.79), (-1, -1.79))),
            (IVY, IVY, MOSS, MOSS),
        )
        for off in (-0.31, 0.49):
            if k.rng.random() < 0.65:
                step_back = 1.38 if d == 11117 else 0.0
                spectator(k, art, d + off, -k.rng.uniform(2.31, 2.81) - step_back)
        if d % 6 == 1:
            flowers(k, art, a(0.36, -0.42, 0.04), 0.56, 0xCB87D2)
    for d in (11109, 11114, 11124, 11142, 11151, 11158, 11166):
        coppice(k, art, d, -6.84, k.rng.uniform(4.11, 9.21))
    for d in (11110, 11123, 11141, 11156):
        chalk(k, art, d)
    cottage(k, art, facades, 11130, 4.2, 2, True, door=True)
    cottage(k, art, facades, 11144, 4.04, 1, True, door=True)
    cottage(k, art, facades, 11151, 4.04, 0, True)
    for d in (11108, 11114, 11128, 11144, 11153):
        at, h = site(k, d, 3.79)
        # A level platform under the cheering family at the door.
        art.box(at(0, 0, -5.2), (6.32, 3, 6.36), h, STONE)
    for i, d in enumerate((11114, 11143, 11152)):
        at, _ = site(k, d, 3.4)
        swatch(
            fans, (at(-0.469, 0, 1.16), at(0.469, 0, 1.16), at(0.469, 0, 2.934), at(-0.469, 0, 2.934)), i, 3, 0.024
        )
    fence(k, art, 11104, 11160, 2.39, 1.06, 1.08, lin(0x383937), 2)
    for d in (11122, 11130.16):
        at, h = site(k, d, 1.86)
        art.box(at(0, 0, 1.07), (0.089, 0.09, 1.91), h, IRON)

    def knot(x):
        return k.road.pos(11122 + x, 1.86, 2.94 - 0.22 * math.sin(math.pi * x / 8.16))

    for j in range(12):
        beam(art, knot(j * 0.68), knot((j + 1) * 0.68), 0.023, 0.025, CREAM)
    # Side wall of the first uphill house faces the incoming riders.
    # Set the sash windows and ivy above the stepped foundation.
    at, h = site(k, 11130, 4.2)
    for offset in (1.64, 3.61):
        for level in (1.92, 4.99):
            art.box(at(-3.644, offset, level), (0.15, 1.18, 1.523), h, CREAM)
            art.box(at(-3.74, offset, level + 0.076), (0.06, 0.989, 1.365), h, IRON)
            art.box(at(-3.786, offset, level + 0.077), (0.061, 0.055, 1.362), h, CREAM)
            for dz in (0.423, 0.864, 1.134):
                art.box(at(-3.789, offset, level + dz), (0.064, 0.994, 0.05), h, CREAM)
            art.box(at(-3.746, offset, level - 0.063), (0.371, 1.33, 0.107), h, STONE)
    for i in range(58):
        x = i / 57
        pebble(
            art,
            at(-3.731, 0.37 + 0.132 * math.sin(i * 0.632), 5.5 * x + 0.34),
            (0.169, 0.243, 0.263),
            IVY if i % 5 else MOSS,
            5,
        )
    for d in range(11096, 11175):
        at, h = site(k, d, 1.82)
        if d % 3:
            for j in range(8):
                pebble(
                    art,
                    at(k.rng.uniform(-0.42, 0.42), k.rng.uniform(-0.062, 0.07), k.rng.uniform(0.71, 1.32)),
                    (0.22, 0.142, 0.262),
                    k.rng.choice((IVY, MOSS)),
                )
        if d % 7 == 0:
            flowers(k, art, at(0, 0.97, 1.08), 0.5)
    # Beyond the narrow street the hairpin runs between green banks. Keep
    # tall objects clear of the inside radius where the two decks converge.
    lantern(k, art, 11204, 2.74)
    for d in range(11178, 11256, 3):
        a, h = site(k, d, -3.33)
        flowers(k, art, a(0, 0, -0.05), k.rng.uniform(0.5, 0.98), k.rng.choice((0xB77ED8, 0x9A88CE, 0xC56DA1)))
        if d % 2 == 0:
            coppice(k, art, d, -7.17, k.rng.uniform(6.43, 10.3))
        for j in range(6):
            x = k.rng.uniform(-1.44, 1.34)
            pebble(
                art, a(x, -0.69, -0.06), (0.92, 1.39, k.rng.uniform(0.91, 2.18)), k.rng.choice((IVY, STONE, MOSS))
            )
    fence(k, art, 11178, 11249, -3.85, 1.01, 0, WOOD, 2)
    for d in (11181, 11187, 11195, 11226, 11234, 11241, 11251):
        a, h = site(k, d, 3.29)
        flowers(k, art, a(0, 0, -0.19), 0.52, 0xAA83D7)
    a, h = site(k, 11196, -0.85)
    for i in range(9):
        beam(
            art,
            a(-0.37 + i * 0.091, -0.38, 0.06 - 0.139 + i * 0.0341),
            a(-0.37 + i * 0.091, 0.38, 0.06 - 0.139 + i * 0.0341),
            0.073,
            0.016,
            IRON,
        )
    # Keep the inside of the hairpin legible against the hillside.
    for i in range(18):
        a, _ = site(k, 11196 + i * 0.61, 3.43)
        pebble(art, a(0, 0, -0.23), (0.63, 0.458, k.rng.uniform(0.52, 0.88)), k.rng.choice((IVY, MOSS)))
        if i in (2, 7, 11):
            flowers(k, art, a(0, -0.32, 0.046), 0.381, 0xBA81C4)


def gate_tower(k, art, stone, at, h, x, y, radius, high):
    # Broken parapets reveal a dark inner rim. Draw the thin slit openings
    # against the rough stone, with surviving corbels below the lip.
    n = 26

    def p(j, r, z):
        t = j * math.tau / n
        return at(x + r * math.cos(t), y + r * math.sin(t), z)

    rim = [high + k.rng.uniform(-0.67, 0.36) for _ in range(n)]
    for i, z in enumerate(rim):
        j = i + 1
        top = rim[j % n]
        for a, b, l, r in ((-0.71, 2.17, radius * 1.17, radius), (2.17, z, radius, radius)):
            u0, u1 = i * 0.56, j * 0.56
            pts = (p(i, l, a), p(j, l, a), p(j, r, top if b == z else b), p(i, r, b))
            picture(stone, pts, ((u0, a / 2.6), (u1, a / 2.6), (u1, b / 2.6), (u0, b / 2.6)))
            # Bake the same directional relief into both quality tiers.
            # A dimmer battered foot keeps the round towers distinct from
            # the straight curtain even under flat coastal light.
            for n0, height in enumerate((a, a, b, b)):
                side = i + (n0 in (1, 2))
                exposure = (0.73 + 0.38 * math.sin(math.tau * side / n + 0.02)) * (0.56 if height < 0 else 1)
                stone.colours[n0 - 4] = (exposure, exposure, exposure, 1)
        art.face(
            (p(i, radius, z), p(j, radius, top), p(j, radius - 0.68, top), p(i, radius - 0.68, z)), (STONE,) * 4
        )
        art.face(
            (p(i, radius - 0.68, z), p(j, radius - 0.68, top), p(j, radius - 0.68, 2), p(i, radius - 0.68, 2)),
            (IRON,) * 4,
        )
        if high > 11 and i % 3 == 0:
            art.box(p(i, radius, high - 1.08), (0.61, 0.45, 0.58), h + i * math.tau / n, STONE)
        for level in (4.67, 9.47, 14.43):
            if level > high - 2.2 or i % 4:
                continue
            angle = h + i * math.tau / n
            art.box(p(i, radius, level), (0.192, 0.65, 1.92), angle, lin(0x9D9883))
            art.box(p(i, radius + 0.095, level + 0.08), (0.051, 0.32, 1.72), angle, IRON)
            art.box(p(i, radius + 0.112, level + 0.04), (0.23, 0.79, 0.145), angle, lin(0xC1B79D))


def arch(art, stone, at, x, r, high):
    # Open passages through both walls instead of a dark painted doorway.
    def p(i, scale):
        a = i * math.pi / 16
        return at(x, scale * r * math.cos(a), 2.28 + scale * r * math.sin(a))

    for i in range(16):
        a, b = p(i, 1.22), p(i + 1, 1.22)
        art.face((p(i, 1), p(i + 1, 1), b, a), (STONE if i % 2 else lin(0xC9BDA6),) * 4)

        def roof(j):
            return at(x, r * 1.22 * math.cos(j * math.pi / 16), high)

        picture(
            stone,
            (a, b, roof(i + 1), roof(i)),
            ((i * 0.14, 0), ((i + 1) * 0.14, 0), ((i + 1) * 0.14, high / 2.8), (i * 0.14, high / 2.8)),
        )

        def inner(j):
            s = j * math.pi / 16
            return at(x + 2.6, r * math.cos(s), 2.28 + r * math.sin(s))

        art.face((p(i, 1), p(i + 1, 1), inner(i + 1), inner(i)), (IRON,) * 4)
    for side in (-1, 1):
        art.face(
            (
                at(x, r * side, -0.06),
                at(x + 2.6, r * side, -0.06),
                at(x + 2.6, r * side, 2.28),
                at(x, r * side, 2.28),
            ),
            (IRON,) * 4,
        )


def bridge(k, art, at, h):
    # The dogleg brings the visitor path over the ditch in three spans.
    def pos(i, v, z):
        t = i / 36
        x = -35.5 + 24.5 * t
        y = -10.5 + 10.5 * min(1, t * 1.73)
        return at(x, y + v, z - 0.32 * (1 - t))

    metal = lin(0xD7E1DF)
    for i in range(36):
        art.face((pos(i, -1.21, 0), pos(i, 1.21, 0), pos(i + 1, 1.21, 0), pos(i + 1, -1.21, 0)), (SLATE,) * 4)
        for v in (-1.19, 1.19):
            for z in (0, 1.15):
                beam(art, pos(i, v, z), pos(i + 1, v, z), 0.105, 0.094, metal)
            beam(art, pos(i, v, 0), pos(i, v, 1.14), 0.057, 0.061, metal)
            beam(art, pos(i, v, 0), pos(i + 0.5, v, -0.62), 0.11, 0.115, SLATE)
            beam(art, pos(i + 0.5, v, -0.62), pos(i + 1, v, 0), 0.11, 0.115, SLATE)
            beam(art, pos(i, v, -0.62), pos(i + 1, v, -0.62), 0.13, 0.14, IRON)
    for i in (0, 12, 24, 36):
        art.tube(pos(i, 0, -11.56), 0.624, 0.461, 11.16, IRON, SLATE, 12)
        art.box(pos(i, 0, -0.9), (0.89, 2.44, 0.32), h, SLATE)
    # A pale strip of visitor path meets the road at the playground.
    art.box(pos(0, -1.24, -4.38), (4.3, 4.39, 4.37), h, STONE)
    # Return steps drop from the landing towards the picnic terrace.
    for i in range(8):
        height = -0.16 - i * 0.141
        art.box(pos(0, -3.51 - i * 0.328, -2.45), (2.213, 0.41, height + 2.45), h, STONE)
        art.box(pos(0, -3.51 - i * 0.328, height), (2.257, 0.42, 0.035), h, SLATE)


def castle(k, art, stone):
    anchor, heading = site(k, 13728, 43)
    turn = 1.025
    h = heading + turn
    c, s = math.cos(turn), math.sin(turn)

    def at(x, y, z):
        return anchor(c * x - s * y, s * x + c * y, z + 1.41)

    def rock(i, f, z):
        t = math.tau * i / 52
        return at(22 + f * 37 * math.cos(t), f * 41 * math.sin(t), z)

    for i in range(52):
        a, b = rock(i, 1, 0), rock(i + 1, 1, 0)
        art.face((a, b, at(18, 0, 0)), (MOSS, MOSS, IVY))
        art.face(
            (rock(i, 1.35, -27), rock(i + 1, 1.35, -27), b, a),
            (IRON, SLATE, STONE, k.rng.choice((MOSS, STONE, IVY))),
        )
        # Split the outcrop into uneven, overlapping beds. Stop short of the
        # bridge and keep irregular pockets of greenery among the stone.
        if i not in range(22, 30):
            for level in range(3):
                z = -2.6 - 4.3 * level + k.rng.uniform(-2.3, 0.1)
                pebble(
                    art,
                    rock(i + 0.46 * level, 1 - 0.0085 * z, z),
                    (k.rng.uniform(2.3, 5.6), k.rng.uniform(2.5, 4.3), k.rng.uniform(1.07, 3.2)),
                    k.rng.choice((STONE, IVY, MOSS) if not level else (STONE, SLATE, SLATE)),
                )
    for side in (-1, 1):
        for u in (5, 43):
            gate_tower(k, art, stone, at, h, u, side * 27.6, 5.25, 14.4 if u == 5 else 16.45)
        gate_tower(k, art, stone, at, h, 0, side * 7.45, 5.48, 18.35)
        gate_tower(k, art, stone, at, h, 7.5, side * 5.2, 3.94, 20.84)
        gate_tower(k, art, stone, at, h, -10, side * 4.41, 2.57, 5.82)
        # Inner and outer curtains flank the gate but leave both portals open.
        for u, y1, y2, z in (
            (4, 8, 28, 11.45),
            (-8, 5.2, 27, 3.15),
            (-2, 2.25, 6.2, 17.7),
            (-11, 1.9, 4.38, 5.43),
        ):
            art.box(at(u + 0.49, side * (y1 + y2) / 2, -0.21), (0.945, y2 - y1, z), h, STONE)
            for i in range(6):
                t = i / 6
                y = y1 + (y2 - y1) * t
                q = y + (y2 - y1) / 6
                a = z + k.rng.uniform(-0.58, 0.126)
                picture(
                    stone,
                    (at(u, side * y, -0.47), at(u, side * q, -0.47), at(u, side * q, a), at(u, side * y, a)),
                    ((i, 0), (i + 1, 0), (i + 1, z / 2.2), (i, z / 2.2)),
                )
                stone.colours[-4:] = [(0.58, 0.59, 0.64, 1)] * 4
        art.box(at(23, side * 27, -0.11), (37.9, 2.14, 11.2), h, STONE)
        for j in range(18):
            art.box(at(6 + j * 2, side * 27, 10.73), (1.34, 1.69, k.rng.uniform(0.3, 1.17)), h, STONE)
    arch(art, stone, at, -2, 1.98, 17.42)
    arch(art, stone, at, -11, 1.64, 5.66)
    art.box(at(4, 0, 0.03), (0.86, 6.1, 6.04), h, IRON)
    # Projecting blocks and iron teeth mark the outer portcullis.
    art.box(at(-8.23, 0, 0.026), (0.55, 4.42, 4.09), h, lin(0x11161A))
    for i in range(-7, 8):
        art.box(at(-10.76, i * 0.215, 2.67), (0.133, 0.057, 2.65), h, IRON)
    for side in (-1, 1):
        for i in range(6):
            art.box(at(-11, 1.82 * side, i * 0.383), (0.231, 0.312, 0.373), h, STONE)
    for z in (8, 12.87, 15.23):
        art.box(at(-2.19, 0, z), (0.46, 0.96, 1.78), h, IRON)
    art.box(at(42, 0, 0), (2.2, 54, 10.36), h, STONE)
    bridge(k, art, at, h)


def playground(k, art):
    # Match the yaw and pivot of the central hanging tyre in HarlechWeather.
    local, heading = site(k, 13691, 14.0)
    yaw = 0.44
    h = heading + yaw
    c, s = math.cos(yaw), math.sin(yaw)

    def at(x, y, z):
        return local(c * x - s * y, s * x + c * y, z)

    art.box(at(0, 0, -4.08), (4.49, 8.26, 4.04), h, lin(0x37594B))
    for y in (-3.2, 3.2):
        for x in (-1.12, 1.12):
            beam(art, at(x, y, -0.05), at(0, y, 3.08), 0.19, 0.23, WOOD)
        beam(art, at(-0.65, y, 1.46), at(0.65, y, 1.46), 0.151, 0.152, WOOD)
    art.box(at(0, 0, 2.93), (0.21, 7.03, 0.22), h, WOOD)
    for y in (-2.01, 2.01):
        for t in (-0.172, 0.172):
            beam(art, at(0, y + t, 2.97), at(0, y + t, 1.22), 0.038, 0.038, IRON)

        def hoop(i, y=y):
            a = i * math.tau / 17
            return at(0, y + 0.329 * math.cos(a), 0.972 + 0.329 * math.sin(a))

        for i in range(17):
            beam(art, hoop(i), hoop(i + 1), 0.192, 0.187, IRON)
    for d in (13685, 13690, 13697, 13702):
        flowers(k, art, k.road.pos(d, 8.88, -0.21), 0.47, 0xAA83D7)
    # A short path and hedge anchor the playground on the level lawn.
    for i in range(17):
        a, h = site(k, 13690 + i * 1.67, 4.28)
        art.box(a(0, 0, -0.32), (1.654, 1.324, 0.211), h, lin(0xC4B59D))
    for i in range(20):
        a, _ = site(k, 13683 + i * 0.61, 9.15)
        pebble(art, a(0, 0, 0.081), (0.53, 0.507, k.rng.uniform(0.41, 0.64)), k.rng.choice((IVY, MOSS)))
    for d, v in ((13689, 5.87), (13703, 6.7), (13708, 9.94), (13714, 6.59)):
        a, h = site(k, d, v)
        for x in (-0.75, 0.75):
            for y in (-0.63, 0.63):
                beam(art, a(x, y, -0.48), a(x, -0.51 * y, 0.78), 0.092, 0.081, WOOD)
        art.box(a(0, 0, 0.78), (2.11, 0.93, 0.12), h, lin(0xC2AA7D))
        for y in (-0.72, 0.72):
            art.box(a(0, y, 0.42), (2.1, 0.36, 0.129), h, WOOD)
            for x in (-0.75, 0.75):
                art.box(a(x, y, -0.39), (0.12, 0.17, 0.88), h, WOOD)


def coast(k, art, vista):
    # Bend the far panorama around the rider so its lower edge disappears
    # below the bay and its short sides fall behind the headlands.
    for d, base, span, radius in ((108, -113, 215, 570), (13732, -195, 287, 674)):
        a, _ = site(k, d)

        def border(t, q, radius=radius, a=a, base=base, span=span):
            angle = 2.37 - 2.74 * t
            r = radius + q * 25
            return a(r * math.cos(angle), r * math.sin(angle), base + q * span)

        for j in range(48):
            t = j / 48
            n = t + 1 / 48
            picture(
                vista,
                (border(t, 0), border(n, 0), border(n, 1), border(t, 1)),
                ((0.11 + 0.89 * t, 0), (0.11 + 0.89 * n, 0), (0.11 + 0.89 * n, 1), (0.11 + 0.89 * t, 1)),
            )
    # Successive bands follow the shallow curve of the beach. Pin the foam
    # to the shore and let the distant mountain painting fill the skyline.
    a, _ = site(k, 108)
    for i in range(50):
        x = (i - 25) * 18

        def edge(u, v, z, x=x):
            return a(x + u, v + 16 * math.sin((x + u) / 151), z)

        for y, w, z, tint in (
            (76, 28, -3.85, 0xDFC390),
            (104, 7, -4.02, 0xEDE4CC),
            (111, 42, -4.17, 0x75B2B0),
            (153, 346, -4.24, 0x608BA3),
        ):
            art.face((edge(0, y, z), edge(18, y, z), edge(18, y + w, z), edge(0, y + w, z)), (lin(tint),) * 4)
    for i in range(142):
        pebble(
            art,
            a(k.rng.uniform(-166, 268), k.rng.uniform(40, 96), -6.1),
            (k.rng.uniform(7, 21), k.rng.uniform(9, 15), k.rng.uniform(4, 8)),
            k.rng.choice((lin(0xD2AE6D), lin(0xBAB36E), MOSS)),
        )


def scenery(k):
    art = Painted(k)
    facades = pictured(k, "GwyneddCottages")
    stone = pictured(k, "WelshStone")
    fans = pictured(k, "HarlechLocals")
    signs = pictured(k, "GwyneddSigns")
    vista = pictured(k, "TremadogBay")
    for d in range(264, 14408, 8):
        if 2872 <= d < 4104 or 10336 <= d < 11680:
            continue
        for side in (-1, 1):
            town = 13290 < d < 14040
            if side > 0 and 13586 < d < 13843:
                continue
            if town or (d // 96 + side) % 4 == 0:
                wall(k, art, stone, d, d + 8, side * 3.49, 0.79)
            if town and d % 16 == 0 or not town and (d + side * 24) % 264 == 0:
                cottage(
                    k,
                    art,
                    facades,
                    d,
                    side * (5.94 if town else 9.26),
                    k.rng.randrange(4),
                    town and 13644 <= d <= 13722,
                )
        if d % 248 == 0 and not 13550 < d < 13885:
            for j in range(2):
                coppice(k, art, d + j * 5, k.rng.uniform(-17, -9), k.rng.uniform(5, 10))
    road_sign(k, art, signs, 161, -3.98, 0)
    road_sign(k, art, signs, 13694, -3.86, 0)
    morfa(k, art)
    stryd_fawr(k, art, facades)
    climb(k, art, facades, stone, fans, signs)
    castle(k, art, stone)
    playground(k, art)
    coast(k, art, vista)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 1.63,
    "land": {"mid": 0x87926B},
    "sky": [0xD9DADA, 0xC7D2D6, 0xA8B6C1, 0x8899AA, 0x778A9D],
    "haze": 0xB8C1C8,
    "light": [0xF1EBDA, 1.75],
    "fill": [0xCED6DE, 0x9AA18B],
    "sun_radius": 7,
    "sun_altitude": 0.42,
    "sun_azimuth": 0.75,
}
