"""Presidential ridge, alpine tundra, Cog trestle and Auto Road weather instruments."""

from math import cos, sin, tau

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from mountwashington_woods import terrace, tree
from worldkit import lin, smooth

DARK = lin(0x382E28)
ROCK = lin(0x827B70)
MOSS = lin(0xABA570)
WOOD = lin(0x9C7250)
SILVER = lin(0xCBCCBE)
IRON = lin(0x2E3135)


def range_view(k, art):
    """Curve a continuous panorama above overlapping spurs on the Gulf side."""
    mesh = pictured(k, "PresidentialRange")

    # Fold the photo back across its own ends and tuck the lower edge into
    # actual slopes. Sample just inside the soft crop on the sides and base.
    def wall(x, row):
        d = x / 0.94
        y = 238 + 16 * sin(x / 149) + 8 * sin(x / 74)
        z = k.road.pos(d)[2]
        return x, y + row * 47, z - 324 + row * 394

    def u(n):
        return 0.5 + 0.419 * (1 - abs(n % 78 - 39) / 19.5)

    for j in range(-48, 400):
        x = 5350 + j * 24
        picture(
            mesh,
            (wall(x, 0), wall(x + 24, 0), wall(x + 24, 1), wall(x, 1)),
            ((u(j), 0.173), (u(j + 1), 0.173), (u(j + 1), 0.999), (u(j), 0.999)),
        )

    def ridge(x, row):
        depth = (135, 177, 490, 950)[row]
        climb = k.road.pos(x / 0.94)[2]
        up = (
            (-79, -84, 15, 56)[row]
            + 13 * sin(x / 96 + row * 2.1)
            + 7 * sin(x / 43 + row * 0.67)
            + 4 * sin(x / 33 + row * 0.7)
            + 2 * sin(x / 8)
        )
        return x, depth + 17 * sin(x / 120 + row), climb + up

    for row, colour in enumerate((0x888868, 0x85907A, 0x769192, 0x8AA4AE)):
        crest = lin(colour)
        shade = lin((0x645D48, 0x636756, 0x657D7A, 0x7E969B)[row])
        for x in range(4020, 14520, 20):
            p = ridge(x, row)
            q = ridge(x + 20, row)
            a = (x, p[1] - 36, p[2] - 50)
            b = (x + 20, q[1] - 36, q[2] - 50)
            t = (x, p[1] - 62, p[2] - 250)
            v = (x + 20, q[1] - 62, q[2] - 250)
            art.face((a, b, q, p), (shade, shade, crest, crest))
            art.face((t, v, b, a), (shade,) * 4)


def slab(art, p, r, height, angle, light, shade=ROCK):
    """Fractured granite with a tilted exposed face."""
    x, y, z = p

    def corner(i, top):
        a = tau * i / 5 + angle
        radius = r * (0.72 if top else 1)
        return (
            x + radius * cos(a),
            y + 0.74 * radius * sin(a),
            z + height * (0.795 + 0.24 * sin(a)) if top else z - height * 0.92,
        )

    for i in range(5):
        a, b = corner(i, 1), corner(i + 1, 1)
        art.face((corner(i, 0), corner(i + 1, 0), b, a), (DARK, shade, shade, light))
        art.face((a, b, (x, y, z + height * 0.795)), (light,) * 3)


def sedge(a, art, n, x, y, z, high):
    straw = (lin(0xE3BA66), lin(0xD48536), lin(0xC08E3E), lin(0xA99147))[n % 4]
    for j in range(7):
        t = j * 2.41 + n
        u, v = x + high * 0.47 * cos(t), y + high * 0.52 * sin(t)
        tip = a(u - high * 0.48, v + 0.24 * high * cos(t), z + high * (0.76 + 0.17 * sin(t)))
        art.face(
            (a(u - high * 0.086, v + 0.027, z - 0.18), a(u + high * 0.081, v - 0.026, z - 0.18), tip),
            (DARK, straw, straw),
        )


def alpine(k, art, woods):
    rng = k.rng
    for d in range(4554, 12801, 6):
        for side in (-1, 1):
            if 12298 < d < 12428 or (10327 < d < 10352 and side < 0):
                continue
            a, h = site(k, d, 0)
            bank = 1 - smooth(11930, 12276, d)
            for i in range(2):
                off = rng.uniform(5.46, 8.28) if i == 0 else rng.uniform(10, 21)
                r = min(off - 4.67, rng.uniform(0.34, 1.24) * (1 + i * 0.94))
                foot = (off - 5) * (0.3 if side < 0 else -0.521)
                x = rng.uniform(0, 4)
                p = a(x, off * side, foot * bank - 0.13 + x * 0.112)
                col = MOSS if d < 9300 and rng.random() < 0.42 else lin(0xB6AC98)
                slab(art, p, r, r * rng.uniform(0.36, 1.27), d, col)
            if d < 8370 or rng.random() < 0.39:
                for j in range(4):
                    off = rng.uniform(5.28, 6.55)
                    foot = (off - 5) * (0.27 if side < 0 else -0.52)
                    sedge(
                        a,
                        art,
                        j + d,
                        j * 1.46,
                        side * off,
                        foot * bank + j * 0.149 - 0.013,
                        rng.uniform(0.21, 0.55),
                    )
    for d in range(6330, 6471, 4):
        a, h = site(k, d, 0)
        y = rng.uniform(-7.8, -6.95)
        if d > 6391:
            tree(woods, a, 0, y, 0.17, 2.37, 1.81, 2, 0.23)
        for j in range(4):
            p = a(0.22 * j, y, 0.26 + 0.064 * j)
            art.tube(p, 0.017, 0.013, 0.36, lin(0x4F6128), MOSS, 4)
            art.tube((p[0], p[1], p[2] + 0.338), 0.028, 0.093, 0.082, MOSS, SILVER, 6, lin(0xFFFFF3))
    a, h = terrace(k, 6384, 5.32, -0.52)
    art.box(a(0, 0, -0.58), (0.19, 0.2, 2.96), h, WOOD)
    for z, label, width in ((1.79, "GREAT GULF", 2.03), (1.27, "CHANDLER BROOK", 2.77)):
        art.box(a(0, -0.115, z), (width, 0.17, 0.483), h, DARK)
        words(art, label, a(0, -0.224, z + 0.148), (cos(h), sin(h), 0), (0, 0, 1), 0.273, width - 0.14, 0xFFE6A7)
    for i in range(6):
        slab(art, a(2.21, 0, i * 0.23 - 0.15), 0.663 - 0.085 * i, 0.29, i, lin(0xA19881))
    # A bleached snag leans over the last patch of krummholz.
    a, h = site(k, 6400, 6.61)
    bleached = lin(0xE3D3B4)
    beam(art, a(0, 0, -1.69), a(-1.59, 0, 1.47), 0.26, 0.24, bleached)
    for i in range(8):
        x = 0.11 * i
        beam(
            art,
            a(-1.54 + x, 0, 1.39 - x * 2),
            a(-2.68 + x, 0.62 * sin(i * 3.5), 1.29 + 0.49 * sin(i)),
            0.098,
            0.12,
            bleached,
        )
    tree(woods, a, -0.6, -0.17, -1.33, 2.31, 1.91, 2, 0)


def rack(k, art):
    """The rail head is 1.97 m above road height at the 8504 m tangent."""
    a, h = site(k, 8504, 19)

    def steel(x, y, z=0):
        return a(x, y, 1.97 + 0.17 * x + z)

    for j in range(-12, 13):
        x = 4 * j
        ground = -19 - 0.005 * x * x
        for y in (-0.838, 0.838):
            foot = steel(x, y, ground)
            art.box(foot, (0.36, 0.31, -ground - 0.26), h, WOOD)
            if j == 12:
                continue
            for z in (-1.2, -4.67, -8.14, -11.61):
                beam(art, steel(x, y, z), steel(x + 4, y, z - 3.47), 0.18, 0.21, DARK)
                beam(art, steel(x, y, z - 3.47), steel(x + 4, y, z), 0.185, 0.21, WOOD)
                beam(art, steel(x, y, z), steel(x + 4, y, z), 0.17, 0.18, WOOD)
            beam(art, steel(x, y, -0.56), steel(x + 4, y, -0.56), 0.31, 0.42, DARK)
            beam(art, steel(x, y, -0.082), steel(x + 4, y, -0.082), 0.128, 0.164, SILVER)
        if j == 12:
            continue
        for i in range(6):
            u = x + i * 2 / 3
            art.box(steel(u, 0, -0.337), (0.25, 2.62, 0.176), h, WOOD)
            art.box(steel(u + 0.31, 0, -0.115), (0.11, 0.37, 0.192), h, SILVER)
            art.box(steel(u, 0, -0.115), (0.11, 0.37, 0.192), h, SILVER)
        for y in (-0.16, 0.16):
            beam(art, steel(x, y, 0.02), steel(x + 4, y, 0.02), 0.073, 0.18, IRON)
    # Seat both ends on cut stone instead of stopping midair over the gully.
    for sign in (-1, 1):
        art.box(steel(sign * 47, 0, -36), (2.2, 3.32, 35.63), h, ROCK)
        for j in range(4):
            slab(art, steel(sign * (48 + j), 0.67 * sin(j), -3.85), 3.36, 2.81, j, lin(0xA79682))


def instruments(k, art):
    a, h = terrace(k, 10336, -6.7, 0.17)
    art.tube(a(0, 0, -0.66), 0.71, 0.628, 1.07, ROCK, ROCK, 9, SILVER)
    beam(art, a(0, 0, 0.39), a(0, 0, 5.65), 0.17, 0.17, IRON)
    for i in range(9):
        z = 1.37 + i * 0.44
        art.tube(a(0, 0, z), 0.145, 0.145, 0.071, SILVER, SILVER, 8)
    for x, y in ((1.95, -1.33), (-2.24, -1.19), (0.63, 1.29)):
        beam(art, a(0, 0, 4.47), a(x, y, 0.062), 0.017, 0.017, IRON)
        slab(art, a(x, y, -0.17), 0.37, 0.43, 1.65, SILVER)
    for side in (-1, 1):
        art.box(a(0, 0.49 * side, 0.47), (0.371, 0.7, 0.94), h, IRON)
        art.box(a(-0.202, 0.49 * side, 0.67), (0.047, 0.53, 0.47), h, lin(0x8E989D))
        beam(art, a(0.08, 0.54 * side, 1.41), a(0.08, 0.54 * side, 2.21), 0.048, 0.044, IRON)

    # Aluminium frame and sixteen blue PV cells.
    def panel(u, v):
        return a(-0.586 + 0.495 * v, u, 2.71 + 0.87 * v)

    for i in range(9):
        y = -1.18 + i * 0.295
        beam(art, panel(y, 0), panel(y, 1.18), 0.035, 0.04, SILVER)
        if i == 8:
            continue
        for j in range(2):
            v = 0.59 * j
            c = lin(0x367BBD if (i + j) % 3 else 0x1C508A)
            art.face((panel(y, v + 0.59), panel(y + 0.295, v + 0.59), panel(y + 0.295, v), panel(y, v)), (c,) * 4)
    for v in (0, 0.59, 1.18):
        beam(art, panel(-1.21, v), panel(1.21, v), 0.052, 0.051, SILVER)
    for y in (-0.79, 0.79):
        beam(art, a(0, 0, 2.51), panel(y, 0.44), 0.075, 0.066, IRON)
    beam(art, a(0, 0, 4.22), a(0, 1.24, 4.22), 0.095, 0.084, SILVER)
    for i in range(7):
        art.tube(a(0, 1.1, 3.78 + 0.069 * i), 0.195, 0.119, 0.061, SILVER, SILVER, 9, lin(0xF6F5E6))
    beam(art, a(-0.633, 0, 5.65), a(0.91, 0, 5.65), 0.131, 0.13, IRON)
    art.face((a(0.49, 0, 5.71), a(0.94, 0, 6), a(0.94, 0, 5.29), a(0.49, 0, 5.65)), (IRON,) * 4)
