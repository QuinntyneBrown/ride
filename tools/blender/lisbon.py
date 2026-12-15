"""Alfama's tram alignment, terraced roofs, river and hilltop landmarks."""

import math
import sys

from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth


def heading(d):
    return 0.52 * math.sin(d / 121) + 0.28 * math.sin(d / 62) + 0.38 * math.sin(d / 385)


def opening(d):
    return max(
        smooth(2980, 3200, d) * (1 - smooth(3510, 3700, d)), smooth(4320, 4570, d) * (1 - smooth(4850, 5050, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 28
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = bc.STEP * i - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        g = 0.023 + (s["level"] - mean) * 0.008 if 0 <= d < length else 0
        h = heading(d)
        rows.append(
            {"d": d, "x": x, "y": y, "z": z, "h": h, "k": heading(d + 0.5) - heading(d - 0.5), "g": 100 * g}
        )
        z += bc.STEP * g
        x += bc.STEP * math.cos(heading(d + bc.STEP / 2))
        y += bc.STEP * math.sin(heading(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.8


def paving(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    b = bc.Builder("Calcada", "terrain")
    b.colours = []
    steel = bc.Builder("TramRails", "paint")
    steel.colours = []
    for i, p in enumerate(r.s[:-1]):
        ribbons = [
            (-5.3, 5.3, 0, 0x92918B, b),
            (-5.3, -3.83, 0.09, 0xE6DBC1, b),
            (3.83, 5.3, 0.09, 0xE4D9BE, b),
        ]
        if 5992 <= p["d"] < 6156:
            ribbons.append((5.3, 15.21, 0.088, 0xE2D1B0, b))
        if 1004 <= p["d"] < 1120:
            ribbons.append((-36.0, -5.3, 0.088, 0xE7DDC2, b))
        for left in (-2.38, 2.38):
            for dx in (-0.45, 0.45):
                mid = left + dx
                ribbons.extend(
                    (
                        (mid - 0.074, mid + 0.074, 0.018, 0x575752, steel),
                        (mid - 0.022, mid + 0.041, 0.028, 0xBEC1B9, steel),
                    )
                )
        for a, c, h, t, out in ribbons:
            out.quad(r.at(i, a, h), r.at(i + 1, a, h), r.at(i + 1, c, h), r.at(i, c, h))
            out.colours.extend([lin(t)] * 4)
    b.build(col)
    steel.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("AlfamaHill", "terrain")
    b.colours = []

    def height(p, off):
        if off < 0:
            return p["z"] - 0.22 + smooth(6, 218, -off) * 21
        slope = max(0, off - 8) * (0.27 + 0.09 * math.sin(p["d"] / 811))
        z = p["z"] - 0.22 - slope
        if opening(p["d"]) > 0.05:
            river_z = p["z"] - 0.22 - (p["z"] - 3) * (0.38 * smooth(6, 32, off) + 0.62 * smooth(26, 135, off))
            z += (river_z - z) * opening(p["d"])
        return z

    last = None
    for i in range(0, len(r.s), 3):
        p = r.s[i]
        row = []
        for off, t in (
            (-530, 0x9C9971),
            (-100, 0x91916A),
            (-18, 0xB19E79),
            (-6, 0xC0B18D),
            (6, 0xD0BE97),
            (16, 0xB09B77),
            (50, 0xA7A27A),
            (220, 0xA89C83),
            (540, 0x8C8B79),
        ):
            x, y, _ = r.at(i, off)
            row.append(((x, y, height(p, off)), lin(t)))
        if last:
            for a, c, e, f in zip(last, last[1:], row[1:], row):
                b.quad(a[0], f[0], e[0], c[0])
                b.colours.extend((a[1], f[1], e[1], c[1]))
        last = row
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return height(p, off)

    return None, sample


def arch(art, at, across, z, width, height, colour):
    # A rounded dark recess on a wall facing the approach, with a shallow spring line.
    r = width / 2
    spring = z + height - r
    pts = [at(-0.04, across - r, z), at(-0.04, across + r, z)]
    pts.extend(
        at(-0.04, across + r * math.cos(j * math.pi / 12), spring + r * math.sin(j * math.pi / 12))
        for j in range(13)
    )
    art.face(pts[::-1], (colour,) * len(pts))


def front(walls, at, x, centre, width, lo, hi, tile):
    u, v = tile
    picture(
        walls,
        (
            at(x, centre + width / 2, lo),
            at(x, centre - width / 2, lo),
            at(x, centre - width / 2, hi),
            at(x, centre + width / 2, hi),
        ),
        ((u + 0.003, v + 0.003), (u + 0.497, v + 0.003), (u + 0.497, v + 0.497), (u + 0.003, v + 0.497)),
    )


def roundel(art, at, face_x, v, z, radius, tone, n=32):
    # Face the approaching cyclist (-u), including the backs of the recessed openings.
    points = [
        at(face_x, v + radius * math.cos(-j * math.tau / n), z + radius * math.sin(-j * math.tau / n))
        for j in range(n)
    ]
    art.face(points, (lin(tone),) * n)


def voussoirs(art, at, x, v, z, radius, thick, stone, shade, full=False):
    sectors = 32 if full else 16

    def point(i, r):
        return at(x, v + r * math.cos(i * math.pi / 16), z + r * math.sin(i * math.pi / 16))

    for i in range(sectors):
        a, b = i + 0.019, i + 0.981
        face = [point(a, radius), point(b, radius), point(b, radius + thick), point(a, radius + thick)]
        art.face(face, (shade, shade, stone, stone))


def rose(art, at, z):
    # Gold limestone tracery projects ahead of the stone relief.
    for i, (r, c) in enumerate(
        ((3.22, 0x675242), (3.07, 0xF9D895), (2.93, 0xA58059), (2.69, 0x28333E), (2.34, 0x244453))
    ):
        roundel(art, at, -0.57 - i * 0.05, 0, z, r, c, 48)
    cream = lin(0xF0D0A1)
    voussoirs(art, at, -0.81, 0, z, 2.58, 0.43, cream, lin(0xAC835E), True)
    for j in range(12):
        a = j * math.tau / 12
        cs, sn = math.cos(a), math.sin(a)
        beam(
            art,
            at(-0.878, 0.41 * cs, z + 0.41 * sn),
            at(-0.878, 2.715 * cs, z + 2.715 * sn),
            0.122,
            0.134,
            cream,
        )
        b = a + math.pi / 12
        tone = (0x486983, 0x8E4A3A, 0x33748A)[j % 3]
        roundel(art, at, -0.833, 1.963 * math.cos(b), z + 1.963 * math.sin(b), 0.467, 0xE2BC88, 12)
        roundel(art, at, -0.855, 1.963 * math.cos(b), z + 1.963 * math.sin(b), 0.346, tone, 12)
    roundel(art, at, -0.968, 0, z, 0.695, 0xFFE6BD)
    roundel(art, at, -0.989, 0, z, 0.471, 0x6B3C2B)
    roundel(art, at, -1.015, 0, z, 0.254, 0xE8B450)


def clock(art, at):
    v, z = -8, 14.24
    for j, (r, c) in enumerate(((1.776, 0x775138), (1.662, 0xDEC597), (1.531, 0x3B3A3B), (1.433, 0xFFEAC0))):
        roundel(art, at, -0.961 - 0.043 * j, v, z, r, c)
    for i in range(12):
        a = i * math.pi / 6
        cs, sn = math.cos(a), math.sin(a)
        beam(
            art,
            at(-1.177, v + 1.081 * cs, z + 1.081 * sn),
            at(-1.177, v + 1.324 * cs, z + 1.324 * sn),
            0.069,
            0.103,
            lin(0x473A36),
        )
    for x, y in ((1.052, 0.535), (-0.643, 0.492)):
        beam(art, at(-1.239, v, z), at(-1.239, v + x, z + y), 0.14, 0.085, lin(0x283338))
    roundel(art, at, -1.36, v, z, 0.16, 0x503424)


def square(k, art, walls, vines):
    # Tiled and plastered houses along the upper and lower edges of the cathedral square.
    for j in range(11):
        d = 1000 + 11 * j
        at, h = site(k, d, -(33.5 + 1.35 * math.sin(j)))
        height = (9.63, 12.516, 14.26, 10.32)[j % 4]
        art.box(at(0, 0, -1.39), (11.15, 8.63, height + 1.39), h, lin((0xDCB08B, 0xF5DEBB, 0xDFB4A0)[j % 3]))
        art.roof(at(0, 0, height), 11.28, 8.751, 1.785, h, lin((0xAF573D, 0xB56545, 0xD3794B)[j % 3]))
        art.box(at(2.03, 1.35, height + 0.56), (0.66, 0.53, 1.675), h, lin(0xF1D6BB))
        art.box(at(2.03, 1.35, height + 2.218), (0.774, 0.604, 0.285), h, lin(0xB55C38))
        u, v = (j % 2) * 0.5, (j // 2 % 2) * 0.5
        picture(
            walls,
            (
                at(-5.562, 4.453, 0.165),
                at(5.562, 4.453, 0.165),
                at(5.562, 4.453, height),
                at(-5.562, 4.453, height),
            ),
            ((u + 0.003, v + 0.003), (u + 0.497, v + 0.003), (u + 0.497, v + 0.497), (u + 0.003, v + 0.497)),
        )
        front(walls, at, -5.631, 0, 8.63, 0.19, height, (u, v))
        if j % 2:
            picture(
                vines,
                (
                    at(-4.881, 4.599, 2.468),
                    at(0.994, 4.599, 2.468),
                    at(0.994, 4.599, 6.232),
                    at(-4.881, 4.599, 6.232),
                ),
                ((0, 0), (0.5, 0), (0.5, 1), (0, 1)),
            )
    # Street lamps with a tapered cast shaft and lit glass under a copper cap.
    for d, lane in ((1050, -15.78), (1063, -10.42), (1063, -22.416)):
        at, h = site(k, d, lane)
        metal, glow = lin(0x263431), lin(0xFFF2CE)
        art.tube(at(0, 0, 0.025), 0.265, 0.223, 0.605, metal, metal, 8)
        art.tube(at(0, 0, 0.613), 0.134, 0.073, 2.992, metal, metal, 8)
        art.tube(at(0, 0, 3.592), 0.294, 0.336, 0.128, metal, metal, 6, metal)
        art.tube(at(0, 0, 3.705), 0.211, 0.372, 0.717, glow, glow, 6, glow)
        art.tube(at(0, 0, 4.411), 0.446, 0.035, 0.276, metal, metal, 6)
        for j in range(6):
            c, s = math.cos(j * math.pi / 3), math.sin(j * math.pi / 3)
            beam(art, at(0.219 * c, 0.219 * s, 3.687), at(0.378 * c, 0.378 * s, 4.445), 0.041, 0.039, metal)
        for sign in (-1, 1):
            art.box(at(sign * 0.81, 0, -0.038), (0.784, 0.769, 0.633), h, lin(0xAB5831))
            art.box(at(sign * 0.81, 0, 0.557), (0.83, 0.871, 0.125), h, lin(0xCD7957))
            art.tube(
                at(sign * 0.81, 0, 0.671), 0.359, 0.432, 0.282, lin(0x405634), lin(0x6E8A36), 9, lin(0x6E8A36)
            )
            for i in range(7):
                tone = lin(0xDD3064 if i % 2 else 0x923148)
                art.tube(
                    at(sign * 0.81 + 0.339 * math.sin(i), 0.349 * math.cos(i), 0.865),
                    0.149,
                    0.132,
                    0.166,
                    tone,
                    tone,
                    6,
                    tone,
                )


def cathedral(k, art, carved):
    # The two towers look down the hill toward the tram, with the rose and the three
    # concentric arch rings between them. Align the open belfry with LisbonBelfry.
    at, h = site(k, 1076, -17)
    stone, shade, light = lin(0xD4AF7A), lin(0xA17B52), lin(0xF7DDB1)
    art.box(at(6, 0, -3), (15, 10.4, 17.8), h, stone)
    art.roof(at(6, 0, 14.8), 15.29, 10.27, 2.02, h, lin(0xAD6240))
    # Draw the door behind the rim, with a broad flight of steps, handrails and brass fittings.
    art.box(at(-2, 0, -2), (19.4, 22.94, 1.935), h, lin(0xEBD6B6))
    for j in range(6):
        art.box(at(-6.1 + 0.903 * j, 0, -0.136), (1.01, 9.6, 0.266 + 0.185 * j), h, light if j % 2 else stone)
    for v in (-4.26, 4.26):
        for j in range(5):
            art.tube(at(-6 + 0.944 * j, v, 0.041 + 0.18 * j), 0.057, 0.051, 0.849, shade, shade, 8)
        beam(art, at(-6.081, v, 0.852), at(-2.209, v, 1.605), 0.103, 0.093, shade)
    front(carved, at, -1.564, 0, 10.73, 1.02, 14.65, (0, 0.5))

    def doorway(u, v, z):
        return at(u - 1.612, v, z)

    arch(art, doorway, 0, 0.99, 3.72, 4.522, lin(0x47332B))
    for i in range(4):
        r = 1.87 + i * 0.449
        x = -1.721 - 0.18 * i
        voussoirs(art, at, x, 0, 3.646, r, 0.404, light if i % 2 else stone, shade)
        for sign in (-1, 1):
            art.tube(at(x + 0.017, sign * (r + 0.19), 0.875), 0.193, 0.178, 2.79, shade, stone, 10)
            art.box(at(x, sign * (r + 0.19), 3.508), (0.512, 0.446, 0.193), h, light)
    for v in (-0.798, 0.798):
        art.box(at(-1.685, v, 0.99), (0.088, 1.528, 2.983), h, lin(0x53382B))
        art.tube(at(-1.76, v * 0.33, 1.94), 0.075, 0.075, 0.445, shade, light, 8)
    rose(art, lambda u, v, z: at(u - 1.10, v, z), 10.99)
    for side in (-8, 8):
        # Keep worn stone below the openings. Do not tile the painted bells over the working bell or clock.
        art.box(at(2.5, side, -1.5), (6.63, 5.91, 18.6), h, stone)
        for level, w in ((0.32, 0.54), (6.912, 0.183), (11.88, 0.353), (16.82, 0.534)):
            art.box(at(2.5, side, level), (7.07, 6.292, w), h, light)
        picture(
            carved,
            (
                at(-0.858, side + 2.94, 0.121),
                at(-0.858, side - 2.94, 0.121),
                at(-0.858, side - 2.94, 11.952),
                at(-0.858, side + 2.94, 11.952),
            ),
            ((0.503, 0.502), (0.997, 0.502), (0.997, 0.832), (0.503, 0.832)),
        )
        for i in range(5):
            art.box(
                at(-0.37 + i * 1.432, side + math.copysign(2.587, side), 17.351), (0.69, 0.811, 0.94), h, stone
            )
            for v in (side - 2.21, side - 0.735, side + 0.735, side + 2.21):
                if i in (0, 4):
                    art.box(at(-0.713 if i == 0 else 5.532, v, 17.369), (0.804, 0.648, 0.971), h, stone)
        for edge in (-2.786, 2.786):
            art.box(at(-0.855, side + edge, -0.04), (0.635, 0.491, 16.984), h, lin(0xD6B788))
            for level in range(1, 17, 2):
                art.box(at(-1.123, side + edge, level), (0.213, 0.619, 0.452), h, stone)
        for u in (1.167, 3.321):
            for z in (2.721, 8.253, 13.364):
                art.box(at(u, side + math.copysign(2.967, side), z), (0.281, 0.081, 1.47), h, lin(0x694E39))
    clock(art, at)

    def chamber(u, v, z):
        return at(u - 0.876, v, z)

    arch(art, chamber, 8, 12.217, 3.438, 4.295, lin(0x2F2622))
    voussoirs(art, at, -1.094, 8, 14.793, 1.71, 0.312, light, shade)
    for v in (6.137, 9.863):
        art.tube(at(-1.073, v, 12.082), 0.174, 0.146, 2.719, shade, light, 10)
        art.box(at(-1.085, v, 14.65), (0.452, 0.453, 0.211), h, light)
    art.box(at(-1.227, 8, 12.201), (0.762, 3.81, 0.201), h, light)
    for v in (-9.18, -6.91, 6.91, 9.18):
        art.tube(at(-7.759, v, -0.086), 0.159, 0.14, 0.869, shade, light, 9, light)
    art.box(at(-1.242, 0, 15.672), (0.152, 0.216, 2.075), h, lin(0x695343))
    art.box(at(-1.242, 0, 17.094), (0.152, 1.345, 0.199), h, lin(0x695343))


def sao_vicente(k, art, carved):
    at, h = site(k, 4806, 73)
    stone = lin(0xE2E0CC)
    roof = lin(0xA16A4B)
    dark = lin(0x514F49)
    base = -9
    tower_height = 30
    # São Vicente stands on its own Alfama spur above the river.
    rings = []
    for radius, drop in ((1, 0), (1.5, 3.2), (2.15, 12), (3.2, 26)):
        ring = []
        for j in range(24):
            a = math.tau * j / 24
            x, y, z = at(8 + 19 * radius * math.cos(a), 18 * radius * math.sin(a), base - drop)
            if radius == 3.2:
                z = min(z, k.height_at(x, y) - 2)
            ring.append((x, y, z))
        rings.append(ring)
    paving = lin(0xC9BCA2)
    grass = lin(0x919269)
    rock = lin(0x9D937B)
    art.face(rings[0], (paving,) * 24)
    for inner, outer, upper, lower in zip(rings, rings[1:], (paving, grass, rock), (grass, rock, grass)):
        for j in range(24):
            n = (j + 1) % 24
            art.face((inner[j], outer[j], outer[n], inner[n]), (upper, lower, lower, upper))
    art.box(at(8, 0, base), (16, 21, 13.8), h, stone)
    art.roof(at(8, 0, base + 13.8), 16.4, 20.2, 2.75, h, roof)
    front(carved, at, -0.34, 0, 12.35, base + 0.03, base + 13.73, (0, 0))
    for side in (-8, 8):
        art.box(at(2.5, side, base), (6, 5.7, tower_height), h, stone)
        art.box(at(2.5, side, base + tower_height - 0.25), (6.4, 6.2, 0.65), h, lin(0xD9CCB4))

        def face(u, v, z):
            return at(u - 0.56, v, z)

        for j in (-0.9, 0.9):
            arch(art, face, side + j, base + tower_height - 4, 1.22, 2.8, dark)
        front(carved, at, -0.67, side, 5.72, base + 0.03, base + 15.91, (0.5, 0.5))
        art.tube(at(2.5, side, base + tower_height + 0.36), 3.0, 0.77, 3.35, lin(0x75938A), lin(0x889A90), 8)
        art.tube(at(2.5, side, base + tower_height + 3.65), 0.21, 0.10, 1.38, stone, stone, 7)

    arch(art, at, 0, base + 0.1, 4.55, 5.18, dark)
    for j in (-4.3, 0, 4.3):
        art.box(at(-0.08, j, base + 6.2), (0.15, 0.45, 6.2), h, lin(0xC4C1AD))


def north_monastery(k, art):
    """Bell towers read separately from the pale monastic wings around the cloister."""
    at, h = site(k, 4806, 73)
    stone, shade, ash = lin(0xF5EACE), lin(0xDBCFB3), lin(0xA29785)
    glass, terracotta = lin(0x454C4C), lin(0xBC5D38)
    for side in (-8, 8):
        for z, thick in ((7.048, 0.73), (10.74, 0.48), (15.491, 0.613), (20.928, 0.6)):
            art.box(at(2.5, side, z), (6.493, 6.148, thick), h, shade)
            art.box(at(2.5, side, z - 0.135), (6.241, 5.991, 0.135), h, ash)
        for location in (-2.312, 2.312):
            art.box(at(-0.591, side + location, -8.66), (0.343, 0.598, 29.429), h, stone)
            art.box(at(2.456 + location, side - 2.764, -8.66), (0.406, 0.383, 29.424), h, stone)
            for v in (-2.476, 2.476):
                art.tube(at(2.55 + location, side + v, 21.398), 0.345, 0.107, 1.322, stone, shade, 8, stone)
        for j in (-1, 1):
            art.box(at(2.5 + 1.09 * j, side - 2.899, 16.38), (0.996, 0.162, 3.88), h, glass)
            art.box(at(2.5 + 1.09 * j, side - 2.904, 11.992), (0.337, 0.161, 2.019), h, glass)
        for z in (2.761, 7.927, 12.19):
            art.box(at(-0.651, side, z), (0.139, 1.28, 1.921), h, glass)
        art.tube(at(2.5, side, 24.283), 0.693, 0.414, 1.318, stone, shade, 8, stone)
        art.tube(at(2.5, side, 25.573), 0.519, 0.068, 0.857, lin(0x72948E), shade, 8)
    # Convent windows below the pediment and a long return down the slope.
    for u, v, w, d in ((11, 17, 22, 12), (19, -3, 8, 28), (9.1, -14.4, 16.4, 7)):
        art.box(at(u, v, -21), (w, d, 24.398), h, shade)
        art.box(at(u, v, 2.983), (w + 0.515, d + 0.583, 0.601), h, stone)
        art.roof(at(u, v, 3.562), w + 0.737, d + 0.68, 2.392, h, terracotta)
        for j in range(round(w / 2.47)):
            for z in (-7.673, -4.051, -0.482):
                art.box(
                    at(u - w / 2 + 1.111 + j * 2.467, v - d / 2 - 0.052, z), (0.891, 0.143, 1.938), h, glass
                )
        for j in range(round(d / 2.56)):
            for z in (-7.762, -4.339, -0.396):
                art.box(
                    at(u - w / 2 - 0.091, v - d / 2 + 1.216 + j * 2.616, z), (0.195, 1.018, 2.071), h, glass
                )
    art.box(at(0, 0, 5.04), (1.279, 10.713, 0.586), h, stone)
    art.face((at(-0.628, 5.247, 5.614), at(-0.628, -5.247, 5.614), at(-0.628, 0, 9.069)), (stone,) * 3)
    for v in (-5.55, 5.55):
        beam(art, at(-0.694, v, 5.549), at(-0.694, 0, 9.113), 0.583, 0.509, shade)
    roundel(art, at, -0.675, 0, 6.826, 0.684, 0x675D4A)
    art.box(at(-0.731, 0, 9.04), (0.187, 0.197, 1.905), h, ash)
    art.box(at(-0.731, 0, 10.238), (0.187, 1.161, 0.241), h, ash)


def engracia(k, art):
    # A distant faceted lantern, copper-grey ribs over a raised drum.
    at, h = site(k, 4810, 37)
    light, shade, smoke = lin(0xF6E9CD), lin(0xD8CDAF), lin(0x5A6058)
    metal, patina, seam = lin(0x768F8B), lin(0xABB7AC), lin(0xA5A994)
    art.box(at(0, 0, -47), (19, 20, 48), h, shade)
    for side in (-1, 1):
        art.box(at(0, side * 9.746, -28), (12.236, 5.596, 28.726), h, light)
        art.box(at(0, side * 9.746, 0.71), (12.577, 6.202, 0.56), h, shade)
        for j in range(5):
            art.box(at(-6.174, side * 9.746 - 1.879 + j * 0.92, -5), (0.348, 0.579, 3.449), h, smoke)
    for base, top, foot, width in (
        (0.964, 2.284, 9.326, 8.264),
        (2.263, 2.782, 8.446, 8.565),
        (2.775, 8.791, 7.492, 7.491),
        (8.777, 9.454, 7.957, 8.302),
    ):
        art.tube(at(0, 0, base), foot, width, top - base, shade, light, 24, light)

    def polar(a, r, z):
        return at(r * math.cos(a), r * math.sin(a), z)

    for i in range(16):
        a = i * math.tau / 16
        art.box(polar(a, 7.446, 3.276), (0.246, 1.272, 4.791), h + a, smoke)
        art.tube(polar(a + math.pi / 16, 7.433, 2.693), 0.344, 0.317, 6.151, light, light, 8)
        last = None
        for j in range(8):
            angle = j * 0.188
            p = polar(a, 7.559 * math.cos(angle), 9.417 + 8.697 * math.sin(angle))
            if last:
                beam(art, last, p, 0.192, 0.184, seam)
            last = p
    for i in range(7):
        a, b = i * 0.188, (i + 1) * 0.188
        art.tube(
            at(0, 0, 9.398 + 8.657 * math.sin(a)),
            7.514 * math.cos(a),
            7.514 * math.cos(b),
            8.657 * (math.sin(b) - math.sin(a)),
            metal,
            patina,
            32,
        )
    art.tube(at(0, 0, 17.631), 2.03, 1.681, 0.519, shade, light, 12, light)
    art.tube(at(0, 0, 18.136), 1.375, 1.37, 2.029, smoke, smoke, 12, smoke)
    for j in range(8):
        art.tube(polar(j * math.pi / 4, 1.352, 18.129), 0.162, 0.162, 2.113, light, light, 7)
    art.tube(at(0, 0, 20.192), 1.718, 0.48, 1.425, metal, patina, 14, light)
    art.box(at(0, 0, 21.567), (0.22, 0.22, 1.632), h, smoke)
    art.box(at(0, 0, 22.57), (0.176, 1.127, 0.167), h, smoke)


def entrance(k, art, walls):
    """Set the visitor gate into the stone terrace in front of the medieval keep."""
    sandstone = lin(0xCBB494)
    limestone = lin(0xF7ECD4)
    shade = lin(0xC4B397)
    brown = lin(0x422F22)
    deep = lin(0x23201C)
    ash = lin(0x726A59)
    at, h = site(k, 6042, 13.186)
    # A narrow street behind the parapet. Cut each level into the bank as the steps rise.
    art.box(at(-7.475, 0, -8.84), (15.655, 9.688, 8.783), h, shade)
    for j in range(12):
        along = -6.096 + j * 0.415
        top = 0.161 + j * 0.154
        art.box(at(along, 0, -0.41), (0.418, 5.485, top + 0.405), h, sandstone)
        art.box(at(along, 0, top - 0.011), (0.46, 5.494, 0.069), h, limestone)
        for side in (-1, 1):
            art.box(at(along, side * 2.952, -0.35), (0.449, 0.514, top + 1.064), h, shade)
    for side in (-1, 1):
        beam(art, at(-6.304, side * 2.946, 0.886), at(-1.262, side * 2.946, 2.703), 0.605, 0.124, limestone)
        art.tube(at(-6.132, side * 2.954, 0.882), 0.269, 0.183, 0.746, limestone, shade, 9, limestone)
    art.box(at(-0.564, 0, -0.69), (1.618, 6.45, 2.601), h, limestone)
    art.box(at(1.337, 0, -4.773), (2.674, 15.994, 11.545), h, sandstone)
    for j in range(9):
        art.box(at(1.354, -8.019, 0.038 + j * 0.739), (2.824, 0.16, 0.086), h, shade)
    for side in (-1, 1):
        for j in range(9):
            art.box(
                at(-0.118, side * 7.73, 0.063 + j * 0.738),
                (0.321, 0.634, 0.701),
                h,
                limestone if j % 2 else shade,
            )
        x = 4.404 * side
        art.box(at(-0.486, x, 0.31), (0.749, 3.971, 0.934), h, sandstone)
        for j in range(5):
            leaf = lin(0x6C813D if j % 2 else 0x4C692F)
            art.tube(
                at(-0.553, x - 1.479 + j * 0.721, 1.242),
                0.451,
                0.33,
                0.719 + 0.328 * math.sin(4.252 * j),
                leaf,
                leaf,
                7,
                leaf,
            )

    art.box(at(0.586, 0, 6.751), (1.953, 15.975, 0.267), h, shade)
    for j in range(14):
        for side in (-1, 1):
            v = side * (2.442 + (j * 1.831) % 4.519)
            z = 0.629 + (j * 1.342) % 5.727
            art.box(at(-0.029, v, z), (0.068, 1.075, 0.398), h, shade if j % 3 else limestone)
    # Recess, boarded gate and a raised arch in white lioz.
    arch(art, at, 0, 1.864, 3.43, 4.16, deep)

    def timber(u, v, z):
        return at(u - 0.031, v, z)

    arch(art, timber, 0, 1.905, 2.72, 3.574, brown)
    for i in range(13):
        v = (i - 6) * 0.208
        z = 2.227 + math.sqrt(1.359**2 - v**2)
        art.box(at(-0.077, v, 1.913), (0.028, 0.02, z), h, lin(0x6E5036))
    for side in (-1, 1):
        for j in range(6):
            art.box(
                at(-0.183, side * 1.944, 1.831 + j * 0.432),
                (0.47, 0.572, 0.424),
                h,
                limestone if j % 2 else lin(0xEBDCC5),
            )
        art.box(at(-0.284, side * 1.974, 1.679), (0.728, 0.792, 0.584), h, shade)
        art.box(at(-0.31, side * 1.922, 4.236), (0.812, 0.787, 0.21), h, limestone)
        for z in (2.453, 3.686):
            art.box(at(-0.115, side * 0.7, z), (0.06, 1.204, 0.098), h, deep)
            for j in range(4):
                roundel(art, at, -0.159, side * (0.275 + j * 0.321), z + 0.049, 0.026, 0xC19C52, 8)
        art.box(at(-0.193, side * 2.716, 1.612), (0.448, 0.428, 5.311), h, limestone)
        art.box(at(-0.461, side * 2.716, 6.29), (1.076, 0.855, 0.344), h, shade)
        art.tube(at(-0.082, side * 2.732, 6.995), 0.231, 0.058, 1.17, limestone, limestone, 7, limestone)
    voussoirs(art, at, -0.336, 0, 4.316, 1.667, 0.565, limestone, shade)
    art.box(at(-0.298, 0, 6.495), (1.126, 6.392, 0.323), h, limestone)
    art.box(at(-0.283, 0, 6.776), (1.04, 5.773, 0.231), h, shade)
    for side in (-1, 1):
        beam(art, at(-0.296, side * 3.264, 6.951), at(-0.296, 0, 8.395), 0.816, 0.258, limestone)
    art.face((at(-0.268, 3.004, 6.954), at(-0.268, -3.004, 6.954), at(-0.268, 0, 8.367)), (shade,) * 3)
    roundel(art, at, -0.351, 0, 7.436, 0.589, 0xF7ECD4, 16)
    crest = [(-0.37, 7.752), (0.37, 7.752), (0.344, 7.301), (0, 7.049), (-0.347, 7.301)]
    art.face(tuple(at(-0.385, v, z) for v, z in crest), (lin(0x9F3F32),) * 5)
    for v, z in ((-0.164, 7.448), (0, 7.623), (0.164, 7.448), (0, 7.267)):
        roundel(art, at, -0.409, v, z, 0.063, 0xDFB164, 8)
    # Pale retaining wall and red pitched roofs on the approach, set back behind the bird.
    at, h = site(k, 6028, 0)
    art.box(at(-2.478, 11.538, -4.816), (18.752, 7.835, 4.863), h, limestone)
    art.box(at(2.623, 9.914, -1.28), (11.574, 0.778, 3.732), h, lin(0xF1E9D4))
    art.box(at(2.623, 9.915, 2.421), (11.661, 0.928, 0.261), h, lin(0xB66143))
    perch, rail = site(k, 6026.43, 0)
    art.box(perch(0.001, 6.437, -1.007), (4.395, 1.561, 1.609), rail, sandstone)
    art.box(perch(0.001, 6.437, 0.602), (4.512, 1.649, 0.201), rail, limestone)
    art.tube(perch(0.009, 6.336, 0.804), 0.317, 0.317, 0.006, ash, ash, 12, ash)
    for j in (-1, 1):
        flowerpot(art, perch, j * 1.819, 6.614, 0.812, j, 1.372)
    for j in range(10):
        v = 5.731 + 0.418 * j
        z = 0.069 + j * 0.243
        art.box(at(-6.458, v, -0.443), (4.97, 0.422, z + 0.447), h, sandstone)
        art.box(at(-6.458, v, z), (4.98, 0.462, 0.069), h, limestone)
    for side in (-1, 1):
        u = -6.458 + side * 2.239
        beam(art, at(u, 5.711, 1.033), at(u, 9.634, 3.235), 0.081, 0.075, lin(0x2F4144))
        for j in range(0, 10, 2):
            art.tube(at(u, 5.754 + j * 0.418, 0.115 + j * 0.243), 0.039, 0.039, 0.957, ash, ash, 8)
    art.box(at(-6.429, 10.073, -0.349), (5.219, 1.019, 2.672), h, limestone)
    art.box(at(-7.875, 14.192, -2.615), (8.126, 7.691, 10.552), h, lin(0xFAE8BC))
    art.roof(at(-7.875, 14.192, 7.92), 8.325, 7.85, 1.463, h, lin(0xB76241))
    picture(
        walls,
        (
            at(-11.911, 10.311, 1.714),
            at(-3.821, 10.311, 1.714),
            at(-3.821, 10.311, 7.914),
            at(-11.911, 10.311, 7.914),
        ),
        ((0.504, 0.502), (0.992, 0.502), (0.992, 0.993), (0.504, 0.993)),
    )


def pine(art, at, u, v, z, size, phase):
    bark = lin(0x715138)

    def loc(x, y, high):
        return at(u + x * size, v + y * size, z + high * size)

    art.tube(loc(0, 0, 0), 0.412 * size, 0.216 * size, 6.441 * size, bark, lin(0x986C41), 8)
    for i in range(7):
        a = phase + math.tau * i / 7
        x = 2.219 * math.cos(a)
        y = 2.344 * math.sin(a)
        high = 6.972 + 0.616 * math.sin(i * 4.643 + phase)
        beam(art, loc(0, 0, 4.65 + 0.181 * i), loc(x, y, high), 0.265 * size, 0.214 * size, bark)
        base = lin((0x234732, 0x35543A, 0x475E32)[i % 3])
        leaf = lin((0x527242, 0x6E813E, 0x496E37)[i % 3])
        art.tube(loc(x, y, high - 0.451), 0.67 * size, 2.141 * size, 1.134 * size, base, leaf, 9)
        art.tube(loc(x, y, high + 0.658), 2.156 * size, 1.011 * size, 1.207 * size, leaf, leaf, 9, leaf)
    art.tube(
        loc(0, 0, 7.067),
        2.719 * size,
        1.437 * size,
        2.253 * size,
        lin(0x455C2A),
        lin(0x687F39),
        9,
        lin(0x85994D),
    )


def castle(k, carved):
    # Two towers flank a rising curtain, plus the higher keep, as seen from the final lane.
    bare = type(k.B["terrain"])("CastleStone", "terrain")
    bare.colours = []
    k.B["CastleStone"] = bare
    art = Painted(k)
    art.b = bare
    at, h = site(k, 6096, 23)
    wall = lin(0xC6B48E)
    for u, v, L in ((-6, -8, 43), (23, 2, 19), (46, 4, 29)):
        art.box(at(u, v, -5), (L, 3.8, 13.4), h, wall)
        for j in range(round(L / 2.4)):
            art.box(at(u - L / 2 + 1 + j * 2.4, v, 8.36), (1.34, 3.7, 1.42), h, wall)
    for u, v, size, hi in ((-26, -8, 7.2, 18.4), (14, -8, 8.3, 16), (36, 4, 10, 19), (56, 5, 7.7, 15)):
        art.box(at(u, v, -6), (size, size, hi + 6), h, wall)
        art.box(at(u, v, hi - 0.65), (size + 0.38, size + 0.38, 0.7), h, lin(0xCFBD96))
        for j in range(4):
            for side in (-1, 1):
                v0 = -size / 2 + 0.72 + j * (size - 1.44) / 3
                art.box(at(u + v0, v + side * (size / 2 - 0.5), hi), (1.08, 1.16, 1.5), h, wall)
                if j in (1, 2):
                    art.box(at(u + side * (size / 2 - 0.5), v + v0, hi), (1.08, 1.16, 1.5), h, wall)

    def gate(u, v, z):
        return at(-29.7 + u, -8 + v, z)

    arch(art, gate, 0, 0, 3.15, 4.85, lin(0x554F44))
    front(carved, at, -29.73, -8, 6.93, -0.05, 12.90, (0.5, 0))
    for v in (-10.103, -5.897):
        art.box(at(-29.653, v, 14.291), (0.128, 0.383, 1.615), h, lin(0x493E35))
    for u, v, span, hi in ((14, -8, 8.3, 16), (36, 4, 10, 19)):
        for j in (-1, 1):
            art.box(
                at(u + j * span * 0.22, v - span / 2 - 0.04, hi * 0.57), (0.20, 0.08, 1.22), h, lin(0x4C4B42)
            )


def flowerpot(art, at, u, v, z, index, scale=1):
    earth, clay = lin(0x8A3F25), lin(0xCE7045)
    top = z + 0.437 * scale
    art.tube(at(u, v, z), 0.164 * scale, 0.244 * scale, top - z, earth, clay, 9, earth)
    art.tube(at(u, v, top - 0.084 * scale), 0.269 * scale, 0.269 * scale, 0.078 * scale, earth, clay, 9)
    for j in range(8):
        a = j * 2.395
        r = 0.153 * scale * (0.76 + 0.18 * math.sin(j * 1.297))
        x, y = u + r * math.cos(a), v + r * math.sin(a)
        leaf = lin((0x537239, 0x405F36, 0x769746)[j % 3])
        tone = lin((0xF23E37, 0xFCD472, 0xD5347C)[index % 3])
        t = top + (0.221 + 0.052 * math.sin(j * 5.702)) * scale
        art.tube(at(x, y, top - 0.04), 0.074 * scale, 0.1 * scale, t - top, leaf, leaf, 5, leaf)
        art.tube(at(x, y, t - 0.061 * scale), 0.065 * scale, 0.084 * scale, 0.105 * scale, tone, tone, 5, tone)


def beco(k, art, walls, vines):
    at, h = site(k, 2184.5, 0)
    edge = lin(0xF1DDBF)
    limestone = lin(0xDAC9AA)
    slate = lin(0xA39073)
    iron = lin(0x273739)
    # The lower landing is exactly under the player's chair.
    art.box(at(2, -9, -1), (7.1, 8.04, 1.23), h, limestone)
    art.box(at(0, -6.87, 0.226), (2.73, 2.36, 0.146), h, edge)
    for u, v in ((-0.2, -7.646), (-1.328, -6.985), (1.435, -8.423), (1.395, -9.037)):
        flowerpot(art, at, u, v, 0.372 if u < 1 else 0.23, round(abs(v) * 3))
    # A shadow beneath the chair keeps the four wooden feet on the limestone.
    art.tube(at(0.058, -6.32, 0.373), 0.514, 0.514, 0.003, slate, slate, 16, slate)
    # Step fronts and a black iron banister disappear between two flanking houses.
    for j in range(21):
        u = 1.68 + 0.441 * j
        z = 0.241 + j * 0.201
        art.box(at(u, -8.27, -0.864), (0.469, 4.625, z + 1.031), h, slate)
        art.box(at(u, -8.27, z + 0.153), (0.491, 4.63, 0.061), h, edge if j % 2 else limestone)
        if j % 3 == 0:
            flowerpot(art, at, u, -6.227, z + 0.209, j // 3, 0.745)
            for v in (-6.597, -9.921):
                art.tube(at(u, v, z + 0.198), 0.035, 0.032, 0.835, iron, iron, 7)
    for v in (-6.597, -9.921):
        beam(art, at(1.597, v, 1.256), at(10.675, v, 5.396), 0.073, 0.07, iron)
        beam(art, at(1.597, v, 0.676), at(10.675, v, 4.816), 0.047, 0.052, iron)
    art.box(at(11.678, -8.215, -1.112), (2.622, 5.537, 5.512), h, limestone)
    for i, (u, v, w, d, top) in enumerate(
        (
            (-8.75, -10.446, 8.115, 8.121, 9.865),
            (2.235, -14.651, 12.751, 8.087, 12.265),
            (12.113, -14.681, 7.640, 8.19, 14.63),
            (17.406, -8.362, 10.432, 5.061, 13.782),
            (27.456, -9.591, 9.612, 7.533, 10.652),
        )
    ):
        tone = lin((0xF4DFBC, 0xEDAF94, 0xEAC872, 0xFBDB9E, 0xE0D5AA)[i])
        art.box(at(u, v, -1.486), (w, d, top + 1.486), h, tone)
        art.roof(at(u, v, top), w + 0.061, d + 0.046, 1.485, h, lin(0xA65032))
        a, b = ((i + 1) % 2) * 0.5, ((i + 1) // 2 % 2) * 0.5
        x, y = u - w / 2, v + d / 2 + 0.063
        picture(
            walls,
            (at(x, y, -0.06), at(x + w, y, -0.06), at(x + w, y, top), at(x, y, top)),
            ((a + 0.003, b + 0.003), (a + 0.497, b + 0.003), (a + 0.497, b + 0.497), (a + 0.003, b + 0.497)),
        )
        front(walls, at, x - 0.061, v, d, 0.016, top, (a, b))
        z = top * 0.489
        # A projected iron balcony casts a deep coloured rim against the tile.
        art.box(at(u, y + 0.321, z - 0.16), (w * 0.863, 0.826, 0.177), h, edge)
        for j in range(19):
            art.box(at(u + (j - 9) * w * 0.0464, y + 0.722, z), (0.033, 0.033, 0.882), h, iron)
        art.box(at(u, y + 0.722, z + 0.842), (w * 0.835, 0.054, 0.058), h, iron)
        for j in (-1, 0, 1):
            flowerpot(art, at, u + j * w * 0.286, y + 0.414, z + 0.012, j + i, 0.755)
        if i in (1, 3):
            picture(
                vines,
                (
                    at(x + 0.174, y + 0.821, z - 2.181),
                    at(u, y + 0.821, z - 2.181),
                    at(u, y + 0.821, z + 1.139),
                    at(x + 0.174, y + 0.821, z + 1.139),
                ),
                ((0, 0), (0.5, 0), (0.5, 1), (0, 1)),
            )

    # Wire with coloured wash hanging at the pegs, parallel to the tram rather than across the track.
    def line(t):
        return at(-1.891 + 14.146 * t, -7.402 - 0.212 * t, 5.614 + 2.32 * t - 1.831 * t * (1 - t))

    for i in range(10):
        beam(art, line(i * 0.1), line(i * 0.1 + 0.1), 0.022, 0.024, iron)
        a, b = line(i * 0.1 + 0.014), line(i * 0.1 + 0.092)
        depth = 0.891 + 0.302 * math.sin(i * 3.891)
        c = (b[0], b[1], b[2] - depth)
        e = (a[0], a[1], a[2] - depth)
        dye = lin((0xF7DFC4, 0xF2B652, 0xE57A68, 0xBEE8F6, 0x8D9DD5)[i % 5])
        art.face((a, b, c, e), (dye, dye, dye, dye))
        for p in (a, b):
            art.box(p, (0.072, 0.048, 0.126), h, lin(0x7A5534))


def tiled_bench(art, at, h, u, v):
    cream = lin(0xF5E8D6)
    cobalt = lin(0x204883)
    light = lin(0x5783B0)
    art.box(at(u, v, 0.14), (6.28, 0.539, 0.813), h, cream)
    art.box(at(u, v, 0.942), (6.35, 0.609, 0.103), h, cobalt)
    art.box(at(u, v - 0.461, 0.409), (6.291, 0.611, 0.107), h, cream)
    for i in range(18):
        x = u - 2.924 + 0.344 * i
        a = [at(x + dx, v - 0.284, 0.729 + dz) for dx, dz in ((-0.154, 0), (0, 0.154), (0.154, 0), (0, -0.154))]
        art.face(a, (cobalt, light, cobalt, light))
        a = [at(x + dx, v - 0.291, 0.729 + dz) for dx, dz in ((-0.063, 0), (0, 0.063), (0.063, 0), (0, -0.063))]
        art.face(a, (cream,) * 4)


def luzia(k, art, vines):
    at, h = site(k, 3368, 0)
    brick = lin(0xAE5E38)
    cream = lin(0xF3E8CF)
    dark = lin(0x392C1E)
    # A level, tiled terrace in the lee of the beams.
    art.box(at(0, 9.663, -10.16), (21.612, 8.318, 10.371), h, brick)
    for i in range(21):
        for j in range(7):
            tint = lin((0xBD6B43, 0xC4744A, 0xD28249, 0xCE7747)[(7 * i + j) % 4])
            x = -10.128 + i * 1.016
            y = 6.186 + j * 1.083
            pts = [
                at(x + a, y + b, 0.226) for a, b in ((-0.5, -0.532), (0.5, -0.532), (0.5, 0.532), (-0.5, 0.532))
            ]
            art.face(pts, (tint,) * 4)
    for u in (-10.594, -3.523, 3.523, 10.594):
        for v in (7.376, 11.694):
            art.box(at(u, v, 0.211), (0.657, 0.629, 0.462), h, cream)
            art.box(at(u, v, 0.651), (0.467, 0.476, 2.821), h, cream)
            art.box(at(u, v, 3.417), (0.545, 0.542, 0.153), h, cream)
            art.box(at(u, v, 3.553), (0.816, 0.767, 0.172), h, cream)
            art.box(at(u, v, 0.473), (0.66, 0.649, 0.162), h, lin(0x315888))
        art.box(at(u, 9.53, 3.682), (0.201, 5.551, 0.241), h, dark)
        if u < 10:
            tiled_bench(art, at, h, u + 3.53, 12.882)
            x = u + 3.531
            picture(
                vines,
                (
                    at(x - 3.61, 7.216, 2.755),
                    at(x + 3.61, 7.216, 2.755),
                    at(x + 3.61, 7.216, 4.71),
                    at(x - 3.61, 7.216, 4.71),
                ),
                ((0, 0), (0.5, 0), (0.5, 1), (0, 1)),
            )
        flowerpot(art, at, u, 6.56, 0.226, int(u), 1.46)
    for v in (7.27, 11.72):
        art.box(at(0, v, 3.775), (22.44, 0.208, 0.231), h, dark)
    for side in (-1, 1):
        art.box(at(10.629 * side, 9.997, 0.219), (0.332, 6.573, 0.547), h, cream)
        art.box(at(10.629 * side, 9.997, 0.766), (0.424, 6.651, 0.096), h, lin(0x355784))
    for j in range(31):
        u = -10.721 + j * 0.716
        art.box(at(u, 9.53, 3.933), (0.136, 5.557, 0.132), h, dark)
        for side in (-1, 1):
            v = 9.546 + side * 2.18
            tone = lin((0xB22A68, 0xDC5784, 0x44683A, 0xD5276A, 0x719335)[(j + side) % 5])
            art.tube(at(u, v, 3.861), 0.605, 0.339, 0.336 + 0.187 * math.sin(j * 3.99), tone, tone, 7, tone)
    art.box(at(11.267, 9.531, -1.088), (0.702, 6.553, 4.715), h, cream)
    art.roof(at(11.267, 9.531, 3.627), 0.91, 6.737, 0.897, h, brick)

    def door(x, v, z):
        return at(10.902 + x, v, z)

    arch(art, door, 9.531, 0.212, 2.221, 2.932, lin(0xA74127))
    art.box(at(10.806, 9.531, 0.221), (0.061, 0.056, 2.78), h, lin(0x722613))
    for v in (9.348, 9.701):
        art.box(at(10.725, v, 1.256), (0.155, 0.091, 0.315), h, lin(0xEDB86E))


def roofs(k, art, centre):
    # The broad terracotta slopes are visible just behind the parapet.
    # Nearest rooflines cut the sky in places, lower rows leave gaps for the Tagus.
    walls = (0xF6EDCA, 0xDBB86A, 0xF3DCCB, 0xD4BDAE, 0xF7E6DC)
    clay = (0xB74E2F, 0xD5683B, 0x9C452C, 0xC7623A)
    eye = k.road.pos(centre)[2]
    for j, off in enumerate((23, 39, 58, 78)):
        for i in range(13):
            if centre == 3360 and 3 <= i <= 4 and j <= 2:
                continue
            if centre == 4700 and (i < 5 or (j >= 2 and (i <= 6 or i >= 9)) or (j == 1 and i in (5, 10, 11))):
                continue
            d = centre - 37 + i * 13 + j * 5
            u = off + 2.88 * math.sin(i * 1.29)
            at, h = site(k, d, u)
            x, y, _ = at(0, 0)
            base = min(eye - 21, k.height_at(x, y) - 3)
            high = eye - 2.033 - j * 1.579 + 1.807 * math.sin(i + j * 2.1) + 0.512 * math.cos(i * 3.7)
            width = 11.493 + 1.774 * math.sin(i * 0.342)
            wall = lin(walls[(i + j) % len(walls)])
            roof = lin(clay[(i + 2 * j) % len(clay)])
            art.box((x, y, base), (width, 9.614, high - base), h, wall)
            art.roof((x, y, high), width + 0.289, 9.931, 2.329, h, roof)
            for side in (-1, 1):
                for loc in (-2.36, 0.058, 2.44):
                    a, b, _ = at(side * (width / 2 + 0.024), loc)
                    art.box((a, b, high - 3.014), (0.093, 1.073, 2.019), h, lin(0x425C54))
                tone = lin(0xE1DDD0)
                a, b, _ = at(2.818 * side, 0.949 * side)
                art.box((a, b, high + 0.767), (0.691, 0.792, 2.499), h, tone)
                art.box((a, b, high + 3.255), (0.792, 0.94, 0.261), h, roof)
                for loc in (-3.766, -1.257, 1.257, 3.766):
                    a, b, _ = at(loc, 4.835 * side)
                    art.box((a, b, high - 2.507), (0.977, 0.104, 1.76), h, lin(0x3A5858))


def south_bank(art):
    # A low broken shore gives the estuary a far edge.
    for i in range(54):
        x = 302 + 145 * i
        y = 2554 + 193 * math.sin(i * 0.38)
        high = 91 + 25 * math.sin(i * 0.76) + 17 * math.sin(i * 2.417)
        art.tube((x, y, -24), 310, 74, high, lin(0x7E9F9C), lin(0xA9BDC1), 9, lin(0xA9BDC1))
        for j in range(4):
            art.box(
                (x + 32 * j, y - 241, 4), (26, 26, 17 + 23 * math.sin(j + i * 0.565) ** 2), 0, lin(0xCBD4CC)
            )


def scenery(k):
    art = Painted(k)
    background = Painted(k, "peaks")
    river = Painted(k, "sea")
    walls = pictured(k, "Azulejos")
    carved = pictured(k, "LisbonCarving")
    vines = pictured(k, "AlfamaVines")
    tiles = (0xB96547, 0xAE6249, 0xCA7951, 0xAF6952)
    square(k, art, walls, vines)
    beco(k, art, walls, vines)
    luzia(k, art, vines)
    roofs(k, background, 3360)
    south_bank(background)
    cathedral(k, art, carved)
    sao_vicente(k, art, carved)
    north_monastery(k, art)
    engracia(k, art)
    roofs(k, background, 4700)
    entrance(k, art, walls)
    castle(k, carved)
    ridge, _ = site(k, 6043, 0)
    for j, (u, v, base, scale) in enumerate(
        (
            (-17, 16.726, -4.2, 1.451),
            (-9.143, 23.89, -6.388, 1.807),
            (5.125, 10.484, -2.158, 0.867),
            (9.215, 18.077, -5.88, 1.517),
            (10.768, 19.674, -3.11, 1.102),
            (24.146, 20.083, -5.821, 2.031),
        )
    ):
        pine(art, ridge, u, v, base, scale, j * 0.592)

    river.face(
        ((-1100, 450, 0), (9000, 450, 0), (9000, 11000, 0), (-1100, 11000, 0)),
        tuple(lin(t) for t in (0x5FABB7, 0x5FABB7, 0x83B6C0, 0x86B9C5)),
    )
    last = None
    for d in range(-70, 6650, 27):
        row = []
        for off, tone in (
            (126, 0x71B4C1),
            (158, 0x60AEBD),
            (390, 0x519BB4),
            (2000, 0x5196AF),
            (6500, 0x8ABCC8),
        ):
            x, y, _ = k.road.pos(d, off)
            row.append(((x, y, 5.25), lin(tone)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                river.face((a[0], e[0], c[0], b[0]), (a[1], e[1], c[1], b[1]))
        last = row
    for d in range(-60, 6660, 13):
        for side in (-1, 1):
            if (
                (opening(d) > 0.15 and side > 0)
                or (1010 < d < 1112 and side < 0)
                or (2168 < d < 2220 and side < 0)
                or (5984 < d < 6160 and side > 0)
                or (d // 13 + side) % 12 in (3, 4)
            ):
                continue
            width = k.rng.uniform(9.3, 13.7)
            depth = k.rng.uniform(5.7, 8.2)
            high = k.rng.uniform(6.4, 13.3)
            at, h = site(k, d, side * (5.7 + depth / 2))
            t = k.rng.randrange(4)
            art.box(at(0, 0, -2), (width, depth, high + 2), h, lin((0xDBC5AD, 0xEBCEAE, 0xCBC8AE, 0xD9BBA8)[t]))
            art.roof(at(0, 0, high), width + 0.18, depth + 0.32, 1.46, h, lin(tiles[t]))
            y = -side * (depth / 2 + 0.045)
            u = (t % 2) * 0.5
            v = (t // 2) * 0.5
            picture(
                walls,
                (
                    at(-width / 2, y, -0.23),
                    at(width / 2, y, -0.23),
                    at(width / 2, y, high),
                    at(-width / 2, y, high),
                ),
                (
                    (u + 0.003, v + 0.003),
                    (u + 0.497, v + 0.003),
                    (u + 0.497, v + 0.497),
                    (u + 0.003, v + 0.497),
                ),
            )
            if (t == 3 and d % 3 == 0) or (68 < d < 122 and (d // 13 + side) % 3 == 0):
                y2 = y - side * 0.28
                picture(
                    vines,
                    (at(-3.5, y2, 2.38), at(-0.60, y2, 2.38), at(-0.60, y2, 5.23), at(-3.5, y2, 5.23)),
                    ((0, 0), (0.5, 0), (0.5, 1), (0, 1)),
                )
            if t == 1:
                art.box(at(0, y - side * 0.32, 3.75), (width * 0.67, 0.70, 0.17), h, lin(0xCCC0A5))
                for j in range(9):
                    art.box(
                        at(-width * 0.32 + j * width * 0.08, y - side * 0.65, 3.88),
                        (0.038, 0.041, 0.82),
                        h,
                        lin(0x485354),
                    )
                art.box(at(0, y - side * 0.65, 4.69), (width * 0.67, 0.06, 0.05), h, lin(0x404B4C))
        if d % 39 == 18:
            # Set back the poles by one wire span to open the two approaches.
            pole = d - 13 if d in (4698, 6024) else d
            at, h = site(k, pole, 0)
            beam(art, at(0, -5.158, 6.11), at(0, 5.158, 6.11), 0.027, 0.027, lin(0x505859))
            for v in (-5.158, 5.158):
                art.tube(at(0, v, -0.30), 0.079, 0.062, 6.57, lin(0x4F5C52), lin(0x3A4D4A), 7)
                beam(art, at(0, v, 5.29), at(0, v * 0.76, 6.093), 0.053, 0.053, lin(0x516054))
            for a in (-2.38, 2.38):
                beam(art, at(0, a, 6.11), at(0, a, 5.48), 0.025, 0.025, lin(0x505859))
        for a in (-2.38, 2.38):
            top = k.road.pos(d, a, 5.50)
            middle = k.road.pos(d + 6.5, a, 5.50)
            beam(art, top, middle, 0.031, 0.031, lin(0x414A48))
            beam(art, middle, k.road.pos(d + 13, a, 5.50), 0.031, 0.031, lin(0x414A48))
    for d in range(20, 6520, 51):
        at, h = site(k, d, 0)
        if d % 153 == 20 and not 1010 < d < 1110:
            for j in range(11):
                art.box(
                    at(0, -6 - j * 0.43, -0.12 + j * 0.175),
                    (2.4, 0.46, 0.18),
                    h,
                    lin(0xCEC5AB if j % 2 else 0xB9B09C),
                )
        for off in (29, 46, 63, 83, 105) if opening(d) > 0.1 else (36, 61, 97, 153, 213, 294):
            x, y, _ = at(0, off)
            base = k.height_at(x, y)
            high = k.rng.uniform(5, 11)
            w = k.rng.uniform(10, 20)
            depth = k.rng.uniform(7, 12)
            background.box(
                (x, y, base - 3), (w, depth, high + 3), h, lin(k.rng.choice((0xE4CCA7, 0xD9C6B1, 0xDDBEAA)))
            )
            background.roof((x, y, base + high), w, depth, k.rng.uniform(1.7, 3), h, lin(k.rng.choice(tiles)))
    for d in (120, 3360, 4754):
        at, h = site(k, d, 0)
        for j in range(4):
            u = -4.8 + j * 3.3
            v = -4.75
            art.tube(at(u, v, 0.12), 0.085, 0.085, 0.74, lin(0x555B51), lin(0x62645A), 6)
            art.tube(at(u, v, 0.84), 0.60, 0.60, 0.074, lin(0xAB9877), lin(0xD7C6A6), 12)
            for side in (-1, 1):
                art.box(at(u + side * 0.86, v, 0.36), (0.45, 0.45, 0.09), h, lin(0x6B6D53))
                art.box(at(u + side * 1.06, v, 0.45), (0.065, 0.45, 0.46), h, lin(0x6B6D53))
    # Roofs step down to the quays through a strip of greenery along the slope.
    for i in range(7):
        d = 4688 - i * 3
        at, h = site(k, d, 18 + i * 3.457)
        x, y, z = at(0, 0)
        root = min(-20, k.height_at(x, y) - z - 2)
        art.tube(at(0, 0, root), 0.62, 0.488, -13.664 - i * 0.584 - root, lin(0x715138), lin(0x715138), 8)
        pine(art, at, 0, 0, -13.668 - i * 0.584, 1.247 + i * 0.023, i * 1.563)
    for d in range(4672, 4740, 9):
        at, h = site(k, d, 6.4)
        art.box(at(0, 0, -5.373), (9.396, 2.616, 5.451), h, lin(0xDDD3BA))
        if d in (4681, 4690, 4717, 4726):
            flowerpot(art, at, 0, -0.651, 0.079, d, 1.56)
    for d in (*range(3260, 3450, 8), *range(4610, 4810, 8)):
        if 3362 <= d <= 3378:
            continue
        at, h = site(k, d, 6.7)
        if 4680 < d < 4731:
            art.box(at(0, 0, -1.033), (8.194, 0.61, 1.357), h, lin(0xF5E9D4))
            for section in range(14):
                art.tube(
                    at(-3.806 + 0.573 * section, 0, 0.319), 0.111, 0.07, 0.627, lin(0xB9A686), lin(0xDDD1BA), 8
                )
        else:
            art.box(at(0, 0, -0.17), (8.18, 0.56, 1.1), h, lin(0xE3DDC8))
        art.box(at(0, 0, 0.93), (8.20, 0.65, 0.10), h, lin(0x6B8794))
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": paving,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0xB4A27C},
    "road_half_width": 3.83,
    "sky": [0xFFE8C8, 0xACCFE4, 0x5CA6C6, 0x3386B1, 0x236498],
    "haze": 0xE0D9C6,
    "light": [0xFFF0D3, 1.72],
    "fill": [0xC9E0F1, 0xB5A285],
    "sun_radius": 14,
    "sun_altitude": 0.89,
    "sun_azimuth": 0.79,
}
