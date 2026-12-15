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
        front(carved, at, -0.67, side, 5.72, base + 0.03, base + tower_height - 0.31, (0.5, 0.5))
        art.tube(at(2.5, side, base + tower_height + 0.36), 3.0, 0.77, 3.35, lin(0x75938A), lin(0x889A90), 8)
        art.tube(at(2.5, side, base + tower_height + 3.65), 0.21, 0.10, 1.38, stone, stone, 7)

    arch(art, at, 0, base + 0.1, 4.55, 5.18, dark)
    for j in (-4.3, 0, 4.3):
        art.box(at(-0.08, j, base + 6.2), (0.15, 0.45, 6.2), h, lin(0xC4C1AD))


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
    for u, v, size, hi in ((-26, -8, 7.2, 14), (14, -8, 8.3, 16), (36, 4, 10, 19), (56, 5, 7.7, 15)):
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
    castle(k, carved)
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
                or (abs(d - 6096) < 60 and side > 0)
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
            at, h = site(k, d, 0)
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
    for centre in (4700,):
        for d in range(centre - 150, centre + 194, 16):
            for j, off in enumerate((26, 49, 72, 95)):
                at, h = site(k, d + j % 2 * 6, off)
                x, y, _ = at(0, 0)
                base = k.height_at(x, y)
                w = k.rng.uniform(10, 15)
                depth = k.rng.uniform(6, 10)
                high = k.rng.uniform(5, 9)
                background.box(
                    (x, y, base - 2),
                    (w, depth, high + 2),
                    h,
                    lin(k.rng.choice((0xE8C5AC, 0xE5D4B4, 0xCFB5A5, 0xDDD2BD))),
                )
                background.roof((x, y, base + high), w + 0.2, depth + 0.2, 2.10, h, lin(k.rng.choice(tiles)))
                background.box((x + 2, y, base + high + 1.6), (0.7, 0.62, 1.02), h, lin(0xDDD0B2))
    for d in (120, 3360, 4705):
        at, h = site(k, d, 0)
        for j in range(4):
            u = -4.8 + j * 3.3
            v = -4.75
            art.tube(at(u, v, 0.12), 0.085, 0.085, 0.74, lin(0x555B51), lin(0x62645A), 6)
            art.tube(at(u, v, 0.84), 0.60, 0.60, 0.074, lin(0xAB9877), lin(0xD7C6A6), 12)
            for side in (-1, 1):
                art.box(at(u + side * 0.86, v, 0.36), (0.45, 0.45, 0.09), h, lin(0x6B6D53))
                art.box(at(u + side * 1.06, v, 0.45), (0.065, 0.45, 0.46), h, lin(0x6B6D53))
    for d in (*range(3260, 3450, 8), *range(4610, 4810, 8)):
        if 3362 <= d <= 3378:
            continue
        at, h = site(k, d, 6.7)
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
