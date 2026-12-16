"""Lummus Park and the Atlantic side of the course."""

import math
import random

from arenberg import beam
from iten_landmarks import picture, pictured
from southbeach_street import (
    CREAM,
    GLASS,
    GREEN,
    INK,
    NAVY,
    ROSE,
    SAND,
    STEEL,
    SUN,
    SURF,
    Block,
)
from worldkit import lin

TOWERS = (720, 1790, 3045, 4074, 5164, 6240)
LIME, PINK, TANGERINE, AMETHYST = map(lin, (0xCAD846, 0xF958B0, 0xFF7842, 0xAE60CC))


def hut(k, art, d, variant):
    """Bright cabin on a sled. A rail opening and separate treads lead down to the Atlantic."""
    b = Block(k, art, d, -26)
    body, trim, roof = (
        (SURF, SUN, NAVY),
        (PINK, LIME, TANGERINE),
        (TANGERINE, ROSE, SUN),
        (AMETHYST, SUN, PINK),
        (lin(0x61FFEF), lin(0xFFA19C), lin(0xEDFC59)),
        (PINK, SUN, AMETHYST),
    )[variant]
    deck = 2.07
    for s in (-1, 1):
        b.box(s * 2.29, 0, -0.25, 0.29, 7.5, 0.39, trim)
        b.box(0, s * 3.21, 0.077, 4.7, 0.24, 0.21, trim)
        for v in (-1.57, 1.57):
            b.bar((s * 2.29, v, 0.13), (s * 1.61, v, deck - 0.09), 0.24, body)
            b.bar((s * 2.29, v, 0.15), (-s * 1.61, v, deck - 0.14), 0.104, STEEL)
        b.bar((s * 2.22, 1.55, 0.19), (s * 1.65, -1.55, deck - 0.15), 0.089, STEEL)
        b.bar((s * 2.22, -1.55, 0.19), (s * 1.65, 1.55, deck - 0.15), 0.089, STEEL)
    b.box(0.75, 0, 0.57, 1.29, 3.38, 0.56, trim)
    b.box(0, 0, deck - 0.26, 4.98, 4.88, 0.26, trim)
    # Lower deck, mid and top rail. Keep the centre of the bottom edge free for the ramp.
    for s in (-1, 1):
        for y in (-2.37, -1.21, 0, 1.21, 2.37):
            b.box(2.41 * s, y, deck, 0.073, 0.073, 1.21, STEEL)
        for x in (0.81, 1.63):
            for y in (-2.37, 2.37):
                b.box(x * s, y, deck, 0.08, 0.08, 1.22, STEEL)
        for lift in (0.52, 1.16):
            b.box(2.41 * s, 0, deck + lift, 0.097, 4.85, 0.085, trim)
            b.box(1.61 * s, -2.37, deck + lift, 1.66, 0.095, 0.085, trim)
            if s > 0:
                b.box(0, 2.37, deck + lift, 4.86, 0.095, 0.085, trim)
        b.bar((s * 0.78, -2.42, deck - 0.15), (s * 0.78, -5.35, -0.19), 0.15, body)
        b.bar((s * 0.78, -2.42, deck + 1.18), (s * 0.78, -5.35, 0.96), 0.09, trim)
        b.box(s * 0.78, -5.21, -0.19, 0.09, 0.09, 1.27, STEEL)
        b.box(s * 1.58, 2.445, deck + 0.09, 0.69, 0.077, 0.88, CREAM)
        for i in range(3):
            b.box(s * 1.58, 2.49, deck + 0.24 + i * 0.22, 0.49, 0.04, 0.087, (NAVY, ROSE, SURF)[i])
    for j in range(1, 10):
        b.box(0, -2.37 - j * 0.31, deck - j * 0.223 - 0.084, 1.61, 0.29, 0.096, trim)

    # Round cap and ornamental hoops, a winged crown or a projecting wave roof.
    if variant in (1, 5):
        b.drum(0, 0.53, deck, 1.46, 2.72, body, 20)
        b.drum(0, 0.53, deck + 2.65, 2.71, 0.22, roof, 28)
        for i in range(10):
            a = math.tau * i / 10
            b.drum(1.46 * math.cos(a), 0.53 + 1.46 * math.sin(a), deck, 0.063, 2.71, trim, 6)
        for j in range(3):
            radius = 1.14 - 0.24 * j
            for i in range(16):

                def ring(n, radius=radius, j=j):
                    t = math.tau * n / 16
                    return radius * math.sin(t), 0.53 + radius * math.cos(t), deck + 3.12 + j * 0.36

                b.bar(ring(i), ring(i + 1), 0.078, STEEL)
        b.drum(0, 0.53, deck + 2.84, 0.069, 1.4, STEEL)
        b.drum(0, 0.53, deck + 4.17, 0.155, 0.26, SUN, 8)
        return

    b.box(0, 0.75, deck, 2.85, 2.64, 2.72, body)
    b.box(0, 0.08, deck + 2.64, 5.14, 4.32, 0.21, trim)
    b.box(0, 0.08, deck + 2.82, 5.22, 4.37, 0.088, roof)
    b.box(0, 2.11, deck + 1.34, 0.96, 0.11, 1.03, trim)
    b.box(0, 2.19, deck + 1.42, 0.76, 0.08, 0.85, GLASS)
    for s in (-1, 1):
        # Extended hatch and framed side glazing.
        x = s * 1.44
        b.box(x, 0.68, deck + 1.1, 0.095, 1.93, 1.31, trim)
        b.box(x + s * 0.059, 0.68, deck + 1.22, 0.07, 1.7, 1.09, GLASS)
        b.box(x + s * 0.21, 0.68, deck + 2.37, 0.63, 2.13, 0.09, trim)
        for j in (-1, 1):
            b.box(x, j * 1.29 + 0.75, deck, 0.13, 0.14, 2.69, trim)
            b.bar(
                (x + s * 0.087, 0.62 + j * 0.75, deck + 0.17),
                (x + s * 0.087, 0.62 - j * 0.75, deck + 1.01),
                0.087,
                trim,
            )
        if variant in (2, 4):
            # Double pitch, dipping in the centre. The outline reads from across the road.
            wing = ((0, -0.33, 4.92), (s * 1.85, -0.33, 6.03), (s * 1.46, -0.33, 4.92))
            for y in (-0.33, 2.11):
                pts = [b.at(a, y, z) for a, _, z in wing]
                b.fill(pts, body)
                b.fill(pts[::-1], body)
                b.bar((0, y, 4.92), (s * 1.85, y, 6.03), 0.13, trim)
            panel = [b.at(x, y, z) for x, y, z in (wing[0], wing[1], (s * 1.85, 2.11, 6.03), (0, 2.11, 4.92))]
            b.fill(panel, roof)
            b.fill(panel[::-1], roof)
            b.bar((s * 1.85, -0.33, 6.03), (s * 1.85, 2.11, 6.03), 0.13, trim)
        else:
            b.bar((x, 2.051, 3.21), (x, 2.77, 5.47), 0.21, trim)
            b.bar((x, 2.77, 5.47), (x, -0.21, 4.91), 0.18, trim)
            b.bar((x, 2.77, 5.47), (-x, 2.77, 5.47), 0.16, trim)
    # Life ring just off the near rail.
    for i in range(16):

        def hoop(j):
            a = math.tau * j / 16
            return (-2.504, -0.56 + 0.362 * math.sin(a), 2.84 + 0.362 * math.cos(a))

        b.bar(hoop(i), hoop(i + 1), 0.131, CREAM if i % 4 == 0 else TANGERINE)
    if variant == 4:
        # Alternate coral and cream around the shore-side life ring.
        def buoy(n):
            angle = math.tau * n / 20
            return 0.48 * math.cos(angle), 2.51, deck + 0.71 + 0.48 * math.sin(angle)

        for i in range(20):
            b.bar(buoy(i), buoy(i + 1), 0.164, CREAM if i % 5 < 2 else TANGERINE)
        for z in (2.38, 2.64):
            b.box(0, 2.112, z + 1.79, 2.79, 0.099, 0.097, CREAM)
        # The modelled pennant starts at the mast and is driven by ride time.
        b.drum(-2.36, 1.82, deck, 0.054, 4.95, STEEL, 7)
        b.drum(-2.36, 1.82, 7.02, 0.096, 0.12, SUN, 7)


def lamp(k, art, d, offset):
    b = Block(k, art, d, offset)
    for z, r0, r1, rise, tint in (
        (-0.21, 0.18, 0.12, 0.78, STEEL),
        (0.55, 0.07, 0.062, 3.44, STEEL),
        (3.93, 0.165, 0.19, 0.39, SUN),
        (4.31, 0.32, 0.54, 0.105, CREAM),
        (4.415, 0.54, 0.18, 0.077, STEEL),
    ):
        b.art.tube(b.at(0, 0, z), r0, r1, rise, tint, tint, 7, cap=tint if z > 4.4 else None)


def gallery(k, art, d, stands):
    b = Block(k, art, d, -10.15)
    for j in (-1, 1):
        b.box(0, j * 1.04, -0.29, 0.091, 0.093, 2.96, STEEL)
    b.box(0, 0, 0.54, 0.143, 2.18, 2.25, INK)
    b.box(-0.089, 0, 0.62, 0.056, 2.04, 2.09, SAND)
    u = (int(d) % 2) * 0.5 + 0.003
    picture(
        stands, b.wall((-0.133, 1), (-0.133, -1), 0.68, 2.67), ((u, 0), (u + 0.493, 0), (u + 0.493, 1), (u, 1))
    )


def court(k, art, d):
    b = Block(k, art, d, -32)
    blue = lin(0x6498DF)
    for s in (-1, 1):
        b.box(0, 5 * s, -0.29, 0.17, 0.17, 3.16, blue)
    for j in range(10):
        y = j - 5
        z0 = 2.37 - 0.15 * math.sin(j * math.pi / 10)
        z1 = 2.37 - 0.15 * math.sin((j + 1) * math.pi / 10)
        for dz in (-1, 0):
            b.bar((0, y, z0 + dz), (0, y + 1, z1 + dz), 0.091, CREAM)
        b.bar((0, y, z0 - 1), (0, y, z0), 0.025, INK)
    for dz in (1.54, 1.86):
        b.bar((0, -5, dz), (0, 5, dz), 0.026, INK)


def palm(k, art, palms, d, y, t, ht):
    b = Block(k, art, d, y)
    w = ht * 0.615
    u = (t + 0.02) / 3

    def frond(mesh, pts, lo=0):
        picture(mesh, pts, ((u, lo), (u + 0.32, lo), (u + 0.32, 0.747), (u, 0.747)))

    # The second plane is only the leafy crown. A single trunk reaches the planting well.
    for angle, base in ((1.86, 0), (0.36, 0.31)):
        dx = w * 0.5 * math.cos(angle)
        dy = w * 0.5 * math.sin(angle)
        frond(palms, b.wall((-dx, -dy), (dx, dy), base * ht - 0.22, ht - 0.22), base * 0.747)
    foot = lin(0x714A40)
    b.art.tube(b.at(0, 0, -0.27), 0.78, 0.78, 0.112, foot, foot, 7, cap=foot)
    # A shadow uses the same silhouette as its tree. Each end samples road height separately.
    if y < -13 or any(mark - 7 < d < mark + 17 for mark in SPRINTS):
        return
    # Clip to the road. Split the strip over the grade so the crown cannot float above a crest.
    reach = min(4.96, y + 1.24 * ht)
    for j in range(2):
        pts = []
        for du, i in ((-1, j), (1, j), (1, j + 1), (-1, j + 1)):
            v = -5.45 + (reach + 5.45) * i * 0.5
            pts.append(k.road.pos(d + du * w * 0.66 - 0.48 * (v - y), v, 0.025))

        def tex(a, i):
            v = -5.45 + (reach + 5.45) * i * 0.5
            return u + a, (v - y) * 0.747 / (reach - y)

        picture(palms, pts, (tex(0, j), tex(0.32, j), tex(0.32, j + 1), tex(0, j + 1)))
        # One batch and one alpha mask. The asphalt projection has black vertex colour.
        palms.colours[-4:] = (lin(0),) * 4


SPRINTS = (530, 1490, 2510, 3160, 3850, 4520, 5280, 5950, 6770)


def seafront(k, art):
    palms = pictured(k, "RoyalPalms")
    stands = pictured(k, "LifeguardTowers")
    rng = random.Random(510)
    for j, d in enumerate(TOWERS):
        hut(k, art, d, j)
    for d in (3294, 3315, 3336, 3357, 3964, 3985, 6272, 6293):
        court(k, art, d)
    for d in (2247, 2268, 2289, 2310, 3951, 3964, 3977, 3990, 5011, 5024, 5037, 5050):
        gallery(k, art, d, stands)
    for d in range(4, 7030, 37):
        if not 5140 < d < 5186 and not 4002 < d < 4041:
            lamp(k, art, d, -8.55)
    for i, d in enumerate(range(-28, 7090, 14)):
        if 5140 < d < 5184 or 4009 < d < 4041:
            continue
        palm(
            k,
            art,
            palms,
            d + rng.uniform(-2, 2),
            rng.uniform(-12.76, -9.54),
            i % 3,
            rng.uniform(9.4, 13.9),
        )

    # Sea oats beyond slack ropes. Leave the station approaches and sand strips open.
    for i, d in enumerate(range(8, 7026, 7)):
        if min(abs(d - x) for x in TOWERS) < 14 or i % 15 == 0:
            continue
        b = Block(k, art, d, -19.94)
        b.box(0, 0, -0.26, 0.14, 0.14, 1.08, INK)
        if i % 15 != 14 and min(abs(d + 7 - x) for x in TOWERS) >= 14:
            mid = k.road.pos(d + 3.5, -19.94, 0.44)
            for x in (d, d + 7):
                beam_point = k.road.pos(x, -19.94, 0.75)
                beam(art, beam_point, mid, 0.049, CREAM)
        for j in range(5):
            x = rng.uniform(-2.66, 2.66)
            y = rng.uniform(-2.53, -0.67)
            h = rng.uniform(0.51, 1.16)
            root = b.at(x, y, -0.19)
            for s in (-1, 1):
                pts = [root, b.at(x + 0.083, y + 0.3 * s, h * 0.53), b.at(x + s * 0.34, y + s * 0.48, h)]
                b.fill(pts, GREEN if j % 2 else SAND)
                b.fill(pts[::-1], SAND)
