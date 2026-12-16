"""Fieldstone cellar, tasting patio, farm stand and the vineyard wind pump."""

from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import picture, pictured, site
from napa_vines import IRON, MILK, STEM, UV, WOOD, crown, cypress, oak
from worldkit import lin

BLOCK = lin(0xC5A579)
ASHLAR = lin(0xE1C492)
FLINT = lin(0x908570)
GLASS = lin(0x314654)
PAVED = lin(0xC7AA83)


def frame(k, d, left, yaw):
    a, h = site(k, d, left)

    def at(x, y, z):
        return a(x * cos(yaw) - y * sin(yaw), x * sin(yaw) + y * cos(yaw), z)

    return at, h + yaw


def arch(art, a, h, x, y, bottom, spring, radius, trim=ASHLAR, door=False):
    """A recessed opening with radial blocks, sill and deep trim. The facade faces local +Y."""
    wall = lin(0x50332B) if door else GLASS
    art.box(a(x, y, bottom), (2 * radius, 0.083, spring - bottom), h, wall)
    if not door:
        art.box(a(x, y + 0.056, bottom), (0.068, 0.051, spring - bottom + radius), h, WOOD)
        art.box(a(x, y + 0.053, spring - 0.065), (2 * radius, 0.063, 0.065), h, WOOD)
        art.box(a(x, y + 0.054, bottom - 0.1), (2 * radius + 0.51, 0.24, 0.127), h, trim)
    else:
        for j in range(-4, 5):
            art.box(a(x + j * 0.21 * radius, y + 0.055, bottom), (0.025, 0.018, spring - bottom), h, STEM)
        for z in (bottom + 0.34, spring - 0.17):
            art.box(a(x, y + 0.062, z), (1.94 * radius, 0.025, 0.13), h, IRON)
    for sign in (-1, 1):
        art.box(a(x + sign * (radius + 0.095), y, bottom), (0.19, 0.32, spring - bottom), h, trim)

    def point(t, r, offset):
        return a(x + r * cos(t), y + offset, spring + r * sin(t))

    for j in range(11):
        t = j * pi / 11
        w = (j + 1) * pi / 11
        art.face((a(x, y + 0.041, spring), point(w, radius, 0.041), point(t, radius, 0.041)), (wall,) * 3)
        extra = 0.27 if j == 5 else 0.18
        edge = (
            point(t, radius, 0.154),
            point(w, radius, 0.154),
            point(w, radius + extra, 0.154),
            point(t, radius + extra, 0.154),
        )
        art.face(edge, (trim if j % 2 else MILK,) * 4)
        art.face((edge[0], edge[1], point(w, radius, 0.041), point(t, radius, 0.041)), (FLINT,) * 4)


def cellar(k, art):
    # Aim the gable down the approach. The side of the building cuts back into the hillside.
    a, h = frame(k, 3154, -33, 0.78)
    art.box(a(0, 0, -1), (16, 17, 10.15), h, FLINT)
    art.roof(a(0, 0, 9.15), 17, 16, 3.21, h + pi / 2, lin(0x794133))
    art.face((a(-8, 8.53, 9.14), a(0, 8.53, 12.24), a(8, 8.53, 9.14)), (FLINT,) * 3)
    for sign in (-1, 1):
        beam(art, a(sign * 8.51, 8.91, 9.08), a(0, 8.91, 12.49), 0.27, 0.29, STEM)
        for j in range(18):
            length = 0.83 if j % 2 else 1.04
            art.box(a(sign * (8.04 - length / 2), 8.54, j * 0.5), (length, 0.296, 0.48), h, ASHLAR)
        for j in range(4):
            art.box(a(sign * 8.04, 6.87 - j * 4.12, 0.16), (0.33, 0.72, 8.83), h, FLINT)
            for z in (2, 5.86):
                art.box(a(sign * 8.065, 5.06 - j * 4.12, z), (0.19, 1.95, 2.14), h, GLASS)
        arch(art, a, h, sign * 4.87, 8.57, 2.4, 4.1, 0.77)
        arch(art, a, h, sign * 4.65, 8.57, 5.78, 7.13, 0.82)
        arch(art, a, h, sign * 1.87, 8.57, 9.23, 10, 0.46)
        cypress(art, a(sign * 8.91, 8.83, -0.34), 11.7 if sign < 0 else 9.5)
    arch(art, a, h, 0, 8.57, 5.78, 7.13, 0.82)
    # The lower doors reuse the original stone and wood finish.
    picture(
        pictured(k, "WineryStone"),
        (a(2.84, 8.59, 1.37), a(-2.84, 8.59, 1.37), a(-2.84, 8.59, 5.61), a(2.84, 8.59, 5.61)),
        UV,
    )
    for j in range(6):
        art.box(a(0, 11.64 - j * 0.5, 0.18), (5.23, 0.58, 0.205 * (j + 1)), h, BLOCK)
    art.box(a(0, 8.79, 0.1), (5.6, 0.64, 1.31), h, BLOCK)
    # A second lower wing and the metal ribs of two silos.
    art.box(a(-11.6, -0.18, -0.61), (7.32, 11.18, 5.44), h, BLOCK)
    art.roof(a(-11.6, -0.18, 4.83), 11.18, 7.32, 1.49, h + pi / 2, STEM)
    arch(art, a, h, -11.65, 5.47, 0.27, 2.9, 1.12, door=True)
    for u in (3178, 3186):
        tank, _ = site(k, u, -30)
        art.tube(tank(0, 0, -0.65), 3.22, 3.22, 11, lin(0x646566), lin(0xC9CBBA), 20)
        for i in range(20):
            t = tau * i / 20
            art.tube(tank(3.21 * cos(t), 3.21 * sin(t), 0.1), 0.062, 0.062, 10.2, FLINT, MILK, 5)
        art.tube(tank(0, 0, 10.32), 3.4, 0.3, 1.7, lin(0x828585), MILK, 20)
    a, h = site(k, 3150, -18.6)
    art.box(a(0, 0, -1), (45, 22.7, 1.102), h, PAVED)
    art.box(a(-0.5, 1.3, 0.1), (17.5, 10, 0.21), h, BLOCK)
    for u in (-17, -12, 10, 15):
        for i in range(2):
            art.box(a(u, 10.64, 0.07 + i * 0.34), (4.84, 0.8, 0.33), h, BLOCK if i else FLINT)
        art.box(a(u, 10.64, 0.74), (4.95, 0.93, 0.148), h, ASHLAR)
    terrace(art, a, h)
    a, h = frame(k, 3138, -12.4, 0.66)
    wagon(art, a, h)
    # Warm planting beds screen the edge of the raised tasting terrace.
    for d in (3131, 3133, 3135, 3162, 3164, 3166):
        bed, heading = site(k, d, -9.3)
        art.box(bed(0, 0, 0.097), (1.97, 0.83, 0.39), heading, BLOCK)
        for i in range(5):
            x = (i - 2) * 0.42
            crown(art, bed(x, 0, 0.63), 0.48, 0.42, 0x57772A, i, 6)
            crown(art, bed(x, 0.17, 0.78), 0.26, 0.31, 0xA4342C, i + 2, 5)
    for d in (3130, 3134, 3138):
        tree, _ = site(k, d, -22)
        cypress(art, tree(0, 0, 0.05), 7.44 + 0.78 * cos(d))
    tree, _ = site(k, 3172, -23)
    oak(art, tree, 0, 0, 1, 9)


def terrace(art, a, h):
    redwood = lin(0x863824)
    for u in (-7.4, -1.1, 5.2):
        for v in (-1.8, 5.13):
            art.box(a(u, v, 0.27), (0.22, 0.22, 3.66), h, redwood)
    for v in (-1.8, 5.13):
        art.box(a(-1.1, v, 3.76), (14.34, 0.15, 0.27), h, redwood)
    for j in range(18):
        art.box(a(-7.98 + j * 0.81, 1.61, 4.03), (0.145, 8.39, 0.21), h, redwood)
    for u in (-4.42, 1.8, 8.3):
        for x, w, z in ((0, 1.38, 0.78), (-1.13, 0.42, 0.43), (1.13, 0.42, 0.43)):
            art.box(a(u + x, 1.73, z + 0.28), (w, 4.75, 0.1), h, WOOD)
            for v in (-0.15, 3.61):
                art.box(a(u + x, v, 0.3), (w * 0.64, 0.15, z), h, STEM)
    for u in (-6.17, 1.09, 6.97):
        art.tube(a(u, 7.21, 0.08), 0.063, 0.05, 2.49, IRON, IRON, 7)
        for j in range(12):

            def shade(i, u=u):
                t = i * tau / 12
                return a(u + 2.26 * cos(t), 7.21 + 2.26 * sin(t), 2.44)

            cloth = lin(0xE15717) if j % 2 else MILK
            art.face((shade(j), shade(j + 1), a(u, 7.21, 3.36)), (cloth, cloth, MILK))
            edge = tuple((x, y, z - 0.18) for x, y, z in (shade(j + 1), shade(j)))
            art.face((shade(j), shade(j + 1), *edge), (cloth,) * 4)
        art.tube(a(u, 7.21, 0.07), 0.45, 0.45, 1, STEM, WOOD, 11, WOOD)
        for z in (0.16, 0.53, 0.9):
            art.tube(a(u, 7.21, z), 0.47, 0.47, 0.051, IRON, IRON, 11)


def wagon(art, a, h):
    art.box(a(0, 0, 1.11), (3.67, 1.91, 0.13), h, WOOD)
    art.box(a(0, 0, 0.76), (3.1, 1.42, 0.32), h, STEM)
    for u, r in ((1.27, 0.55), (-1.24, 0.44)):
        for side in (-1, 1):

            def p(t, u=u, r=r, side=side):
                return a(u + r * cos(t), side * 1.02, 0.106 + r * (1 + sin(t)))

            for j in range(16):
                beam(art, p(j * tau / 16), p((j + 1) * tau / 16), 0.064, 0.048, IRON)
                beam(art, a(u, side * 1.02, 0.106 + r), p(j * tau / 16), 0.025, 0.036, IRON)
    for j in range(3):
        x = -1.2 + j * 1.16
        art.box(a(x, 0, 1.22), (0.93, 1.42, 0.32), h, lin(0xCC9A58))
        for i in range(12):
            crown(
                art,
                a(x + (i % 3 - 1) * 0.22, (i // 3 - 1.5) * 0.239, 1.56),
                0.125,
                0.146,
                (0x9CB633, 0xF7B21B, 0xAD231D)[j],
                j,
                5,
            )
        art.box(a(x, -0.43, 1.6), (0.43, 0.063, 0.31), h, IRON)


def entrance(k, art):
    a, h = frame(k, 4652, 13.9, -0.49)
    art.box(a(0, 9, -0.48), (8.60, 31, 0.46), h, PAVED)
    # The diagonal approach widens into a gravel apron before the gate.
    apron, _ = site(k, 4649, 6.42)
    art.face(
        (apron(-7.3, 0, -0.012), apron(5.9, 0, -0.012), a(4, -3.2, -0.01), a(-4.0, -3.2, -0.01)),
        (lin(0xAF996A), lin(0xBAA771), PAVED, PAVED),
    )
    for side in (-1, 1):
        x = side * 4.4
        for n in range(7):
            art.box(a(x, 0, -0.31 + n * 0.46), (1.28, 1.28, 0.452), h, ASHLAR if n % 2 else BLOCK)
        art.box(a(x, 0, 2.89), (1.56, 1.56, 0.22), h, MILK)
        art.tube(a(x, 0, 3.1), 1.05, 0.08, 0.48, ASHLAR, MILK, 4)
        for i in range(4):
            for j in range(5):
                art.box(
                    a(x + side * (1.22 + 1.17 * j), 0, -0.36 + i * 0.47),
                    (1.158, 0.985, 0.458),
                    h,
                    BLOCK if (i + j) % 3 else ASHLAR,
                )
        art.box(a(x + side * 3.5, 0, 1.51), (5.88, 1.13, 0.26), h, MILK)
        for j in range(5):
            u = side * (5.52 + j * 1.05)
            crown(art, a(u, -1.32, 0.24), 0.82, 0.47, 0x644294, j)
            crown(art, a(u, -1.16, 0.093), 1.05, 0.45, 0x636D35, j + 24)
        gate_leaf(art, a, side)
    for d in range(4669, 4698, 7):
        tree, _ = site(k, d, 10.65)
        oak(art, tree, 0, 0, 0.79, d, olive=True)
    pump(k, art)


def gate_leaf(art, a, side):
    """Open the two leaves toward the vines, with spears above and wrought circles below."""

    def point(u, z):
        return a(side * (3.78 - u * 0.83), u * 0.56, z)

    def rail(p, q, r=0.061):
        beam(art, p, q, r, r, IRON)

    for z in (0.25, 0.66):
        rail(point(0, z), point(3.7, z))

    def top(u):
        return 2.02 + 0.31 * (1 - cos(u * 0.85))

    for i in range(13):
        u = i * 0.3
        z = top(u)
        rail(point(u, 0.13), point(u, z + 0.12))
        art.tube(point(u, z + 0.093), 0.092, 0.003, 0.232, lin(0xB98729), MILK, 5)
        if i == 12:
            continue
        rail(point(u, z), point(u + 0.3, top(u + 0.3)))
        rail(point(u, z - 0.48), point(u + 0.3, top(u + 0.3) - 0.48))

        def loop(j, height, u=u):
            return point(u + 0.15 + 0.135 * cos(j * tau / 10), height + 0.148 * sin(j * tau / 10))

        for j in range(10):
            for v in (0.456, z - 0.22):
                rail(loop(j, v), loop(j + 1, v), 0.031)


def pump(k, art):
    # The moving wheel is seated on the same 9.70 m bearing in SilveradoTrail.
    a, h = frame(k, 4664, 21.2, 0.31)

    def p(i, j, z):
        radius = 1.64 - 0.146 * z
        return a(i * radius, j * radius, z)

    for side in (-1, 1):
        for corner in (-1, 1):
            beam(art, p(side, corner, -0.21), p(side, corner, 9.7), 0.105, 0.119, IRON)
            for z in (0, 2, 4, 6):
                beam(art, p(side, corner, z), p(-side, corner, z + 2), 0.058, 0.054, IRON)
                beam(art, p(side, corner, z), p(side, -corner, z + 2), 0.058, 0.054, IRON)
    art.box(a(0, 0, 8.78), (1.28, 1.59, 0.18), h, WOOD)
    art.box(a(0, 0, 9.7 - 0.17), (1.47, 0.48, 0.34), h, IRON)
    for z in (8.8, 10.52):
        beam(art, a(0, 0, 9.7), a(3.61, 0, z), 0.107, 0.107, IRON)
    tail = (a(1.78, 0, 9.15), a(3.79, 0, 8.75), a(3.79, 0, 10.6), a(1.78, 0, 10.19))
    art.face(tail, (MILK,) * 4)
    art.face(tail[::-1], (ASHLAR,) * 4)
