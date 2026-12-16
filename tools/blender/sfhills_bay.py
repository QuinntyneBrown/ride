"""A single world-space skyline, Telegraph Hill, Alcatraz and the western spans."""

import math

from arenberg import beam
from iten_landmarks import picture, pictured
from sfhills_blocks import (
    GLASS,
    IRON,
    IVORY,
    STONE,
    Frame,
    face,
    leafy,
    pane,
    rail,
    tree,
    wire,
)
from worldkit import Painted, lin

# In the route's local street grid, +x points east and +y points north.
C, S = math.cos(0.14), math.sin(0.14)


def city_coordinates(x, y):
    return C * x + S * y, C * y - S * x


CITY = Frame((0, 0, 0), 0.14)


def skyline(sky):
    blue = lin(0x768F9A)
    pale = lin(0xC3D5D5)
    shell = lin(0xE9DDD0)
    # Financial District, viewed between the gables across Alamo Square.
    for i in range(20):
        x = 586 + (i % 4) * 49
        y = -65 + (i // 4) * 63
        f = CITY.shift(x, y)
        h = 66 + (i * 317) % 66
        sky.box(f(), (38, 39, h), f.yaw, (blue, pale, STONE)[i % 3])
        for j in range(29, h, 6):
            sky.box(f(0, 0, j), (38.4, 39.4, 2.73), f.yaw, GLASS)
        sky.box(f(0, 0, h), (12, 23, 6), f.yaw, blue)
    f = CITY.shift(545, 83, 0, 0.18)
    for sign in (-1, 1):
        sky.box(f(sign * 16, 0, 78), (11, 16, 79), f.yaw, shell)
        sky.box(f(sign * 16, 0, 128), (11.1, 16.1, 3), f.yaw, GLASS)
    for j in range(4):
        side = f.shift(0, 0, 0, j * math.pi / 2)

        def point(z, s, side=side):
            a = 28 - 0.119 * z
            return side(s * a, -a, z)

        face(sky, (point(0, -1), point(0, 1), point(227, 1), point(227, -1)), shell)
        for z in range(41, 173, 5):
            face(
                sky,
                tuple(
                    (p[0], p[1], p[2] + 0.4)
                    for p in (
                        point(z, -0.86),
                        point(z, 0.86),
                        point(z + 2, 0.86),
                        point(z + 2, -0.86),
                    )
                ),
                blue,
            )
    f = CITY.shift(634, 220)
    for z in range(0, 259, 4):

        def r(h):
            return 29 - 11 * (h / 265) ** 4

        sky.tube(
            f(0, 0, z),
            r(z),
            r(z + 4),
            4,
            pale if z > 232 else blue,
            pale,
            18,
            pale if z == 256 else None,
        )
        sky.tube(f(0, 0, z), r(z) + 0.44, r(z) + 0.44, 1, pale, pale, 18)


def telegraph(b, sky):
    art = b.art
    # Terraced hillside across the hollow. The lower flats vary in height
    # along each contour, leaving the dark canopy to frame the crown.
    hill = CITY.shift(1811, 1062)
    green = lin(0x3B6952)
    sky.tube(hill(), 161, 86, 69, green, green, 34)
    sky.tube(hill(0, 0, 69), 86, 31, 24, green, green, 34, green)
    for j in range(5):
        for i in range(-12, 13):
            x = 13 * i + 3 * (j % 3)
            if j >= 3 and abs(i) < j and j > 3:
                continue
            z = 59 + 5 * j - abs(i) * 1.28
            f = hill.shift(x, -111 + 11 * j + 0.19 * abs(x), z)
            if (i + 2 * j) % 5 == 0:
                tree(art, f.shift(0, 0, 4), 1.86, True, True)
            else:
                b.lot(f, 12.85, 9 + (j * 3 + i) % 7, (i + j) % 4)
    for j in range(33):
        a = j * math.tau / 33
        f = hill.shift(43 * math.cos(a), 46 * math.sin(a), 83)
        tree(art, f, 1.7 + 0.69 * math.sin(j * 1.72), True, True)
    ivory = lin(0xF8ECDC)
    shade = lin(0xB8A692)
    f = hill.shift(0, 0, 93)
    for radius, h, z in ((17, 1, 0), (13, 4, 1), (8, 3, 5)):
        sky.tube(f(0, 0, z), radius, radius, h, STONE, ivory, 24, ivory)
    sky.tube(f(0, 0, 8), 6.73, 5.42, 38, shade, ivory, 32, ivory)
    for j in range(16):
        wall = f.shift(0, 0, 0, j * math.pi / 8)
        beam(sky, wall(0, -6.61, 8), wall(0, -5.51, 46), 0.65, ivory)
    for j in range(8):
        wall = f.shift(0, 0, 0, j * math.pi / 4)
        for z in (12, 22, 32, 41):
            pane(sky, wall, 0.94, -6.84 + (z - 8) * 0.034, z, 0.56, 1.47, GLASS)
    # Open arches reveal sky through the opposite side of the lantern.
    for z, h, r in ((45.8, 1.17, 6.52), (52.95, 0.62, 6.56), (55.52, 1.14, 6.75)):
        sky.tube(f(0, 0, z), r, r + 0.12, h, shade, ivory, 32, ivory)
    for j in range(8):
        wall = f.shift(0, 0, 0, j * math.pi / 4)
        sky.box(wall(0, -5.72, 46.84), (1.54, 1.32, 6.32), wall.yaw, ivory)
        for z, count, r in ((51.19, 1, 1.66), (54.82, 3, 0.48)):
            for i in range(count):
                window = wall.shift(0, 0, z, (i + 0.5) * math.pi / (4 * count)).shift(
                    0, -5.69
                )
                if count > 1:
                    sky.box(
                        window(-0.75, 0, -1.37), (0.36, 0.88, 2.24), window.yaw, ivory
                    )
                for k in range(7):
                    a = k * math.pi / 7
                    t = (k + 1) * math.pi / 7
                    x = r * math.cos(a)
                    xx = r * math.cos(t)
                    face(
                        sky,
                        (
                            window(x, -0.56, r * math.sin(a)),
                            window(x, -0.56, r + 0.33),
                            window(xx, -0.56, r + 0.33),
                            window(xx, -0.56, r * math.sin(t)),
                        ),
                        ivory,
                    )


def island(sky):
    f = CITY.shift(3960, 1324, 0, -0.21)
    rock = lin(0x978D7F)
    green = lin(0x606D49)
    white = lin(0xF2EDE0)
    # Layered headland, prison cellhouse and parade ground.
    for x, r, h in (
        (-61, 57, 23),
        (-20, 69, 31),
        (19, 61, 36),
        (74, 51, 18),
        (117, 25, 9),
    ):
        sky.tube(f(x, 0, -4), r, 0.51 * r, h, rock, rock, 12, green)
        sky.tube(f(x, 0, h - 4), 0.52 * r, 0.33 * r, 4, green, green, 12, green)
    # The exposed south-facing scarp, cove wall and cypress grove.
    for i in range(37):
        x = -97 + 6 * i
        y = -44 - 20 * math.cos(x / 48) + 4 * math.sin(1.92 * i)
        h = 5 + 2 * (i % 4)
        point = f.shift(x, y, 0, 0.21 * math.sin(i))
        sky.tube(point(0, 0, -2), 10, 6, h, rock, STONE, 6, rock)
        leafy(sky, point(0, 5, h - 3), 5 + (i % 2), 4 + i % 4, green, lin(0x484A30), 6)
        if i % 5 == 0:
            tree(sky, point.shift(1, 9, h - 1), 2.61, True, True)
    for x, h in ((-72, 12), (-19, 16), (31, 17), (77, 13)):
        sky.box(f(x, -34, 4), (42, 8, h), f.yaw, STONE)
        sky.box(f(x, -34, 4 + h), (43, 8.8, 0.9), f.yaw, IVORY)
        for i in range(-18, 19, 4):
            pane(sky, f, x + i, -38.1, h - 2, 2.18, 4.16, GLASS)
    for x, y, z, w, h in (
        (74, -13, 6, 26, 18),
        (-51, -22, 9, 27, 14),
        (-12, -27, 10, 35, 15),
        (5, 0, 24, 92, 21),
    ):
        sky.box(f(x, y, z), (w, 24, h), f.yaw, lin(0xCDC2A9))
        sky.box(f(x, y, z + h), (w + 1, 24.8, 0.92), f.yaw, white)
        for row in range(3):
            for j in range(2, w - 1, 3):
                pane(
                    sky,
                    f,
                    x - w * 0.5 + j,
                    y - 12.18,
                    z + h - 12 + row * 4,
                    1.48,
                    2.71,
                    GLASS,
                )
    tower = f.shift(56, -16, 19)
    sky.box(tower(), (11, 12, 11), f.yaw, IVORY)
    sky.tube(tower(0, 0, 7), 3.7, 2, 27, white, white, 8, white)
    for z, h, r, c in (
        (34, 1, 3.7, IRON),
        (35, 3.7, 2.1, GLASS),
        (38.7, 1.24, 2.74, IRON),
    ):
        sky.tube(tower(0, 0, z), r, r, h, c, c, 10, c)
    tank = f.shift(-70, 0, 16)
    sky.tube(tank(0, 0, 22), 8, 8, 13, STONE, white, 18, white)
    sky.tube(tank(0, 0, 35), 8.45, 1, 2, STONE, STONE, 18, STONE)
    for j in range(6):
        a = tank.shift(0, 0, 0, j * math.pi / 3)
        beam(sky, a(0, -7), a(0, -7, 22), 0.86, IRON)
        for z in (0, 11):
            for s in (-1, 1):
                beam(sky, a(0, -7, z), a(s * 6.06, -3.5, z + 11), 0.43, IRON)


def bridge(sky):
    # Two back-to-back suspension spans and one massive central anchorage.
    f = CITY.shift(4085, 1605, 0, -0.14)
    steel = lin(0x697C89)
    shadow = lin(0x475565)
    concrete = lin(0xADA79C)
    # Connect the suspension decks to land with a twin approach viaduct.
    for side in (-1, 1):
        x = -1 if side < 0 else 1481
        for d in range(0, 435, 36):
            u = x + side * d
            z = 58 - 0.085 * d
            sky.box(f(u, 0, -3), (4.2, 21, z + 2), f.yaw, steel)
            for offset in (0, -7):
                beam(
                    sky,
                    f(u, 0, z + offset),
                    f(u + 36 * side, 0, z - 3.06 + offset),
                    3.06,
                    steel,
                )
                sky.box(
                    f(u + 18 * side, 0, z + offset - 2), (37, 23, 2.56), f.yaw, steel
                )
        for j in range(10):
            at = f.shift(x + side * (139 + 57 * j), 81 + 36 * math.sin(j * 6.41))
            sky.tube(
                at(0, 0, -5),
                142,
                106,
                27 + 4 * (j % 3),
                lin(0x90897F),
                lin(0x6F856F),
                13,
                lin(0x718269),
            )
    for x in (0, 740, 1480):
        sky.box(f(x, 0, -3), (36, 27, 63), f.yaw, concrete)
        sky.box(f(x, 0, -3), (44, 36, 11), f.yaw, steel)
        sky.box(f(x, 0, 48), (38, 30, 4), f.yaw, steel)
        for u in (-13, 0, 13):
            sky.box(f(x + u, -14, 7), (4, 3, 39), f.yaw, lin(0x978F81))
    # Give the far shore a low fringe of lights and irregular warehouses.
    for j in range(103):
        x = 2630 + j * 27
        if 4130 < x < 4630:
            continue
        h = 15 + 4 * (j % 4) + 22 * math.cos(j * 1.9) ** 6
        sky.box(
            CITY(x, 1860 + 49 * math.cos(j * 0.54), -5),
            (21 + j % 8, 32, h),
            CITY.yaw,
            (lin(0x9FAEB4), lin(0xCABFB1), lin(0xACAB95))[j % 3],
        )
    for x in (226, 514, 966, 1254):
        sky.box(f(x, 0, -3), (27, 34, 20), f.yaw, concrete)
        for sign in (-1, 1):
            v = 12 * sign
            sky.box(f(x, v, 17), (6.4, 5.6, 128), f.yaw, steel)
            for z in (20, 44, 68, 92, 116):
                beam(sky, f(x, v, z), f(x, -v, z + 24), 2.4, shadow)
                if sign == 1:
                    beam(sky, f(x, v, z + 24), f(x, -v, z + 24), 2.47, steel)
    for h in (48, 57):
        sky.box(f(740, 0, h), (1480, 26, 2.95), f.yaw, steel)
    for origin in (0, 740):
        for a, b, za, zb, dip in (
            (0, 226, 61, 144, 17),
            (226, 514, 144, 144, 73),
            (514, 740, 144, 61, 17),
        ):

            def cable(t, za=za, zb=zb, dip=dip):
                return za + t * (zb - za) - 4 * dip * t * (1 - t)

            for side in (-12, 12):
                for i in range(18):
                    t = i / 18
                    u = (i + 1) / 18
                    x = origin + a + t * (b - a)
                    xx = origin + a + u * (b - a)
                    beam(sky, f(x, side, cable(t)), f(xx, side, cable(u)), 1.53, shadow)
                    beam(sky, f(x, side, 58), f(x, side, cable(t)), 0.7, steel)
                    beam(sky, f(x, side, 50), f(xx, side, 57), 1.31, shadow)


def bay(sky, b):
    water = pictured(b.k, "SFBay")
    for x in range(-1200, 7500, 740):
        for y in range(1013, 3350, 740):
            picture(
                water,
                (
                    CITY(x, y),
                    CITY(x + 740, y),
                    CITY(x + 740, y + 740),
                    CITY(x, y + 740),
                ),
                ((0, 0), (1, 0), (1, 1), (0, 1)),
            )
    # Overlapping coastal ridges in progressively lighter air.
    for y, h, scale, tint in (
        (3060, 154, 116, 0xB6C6CD),
        (2380, 112, 78, 0x90A3AC),
        (2040, 77, 58, 0x6D868D),
    ):

        def peak(x, h=h, scale=scale):
            return h + scale * (
                0.44 * math.sin(x / 287)
                + 0.29 * math.cos(x / 135)
                + 0.16 * math.sin(x / 42)
                + 0.08 * math.cos(x / 191)
            )

        for x in range(-1000, 8100, 44):
            face(
                sky,
                (
                    CITY(x, y, -7),
                    CITY(x + 44, y, -7),
                    CITY(x + 44, y, peak(x + 44)),
                    CITY(x, y, peak(x)),
                ),
                lin(tint),
            )
    island(sky)
    bridge(sky)
    for x in (3830, 3875, 4123, 4168, 4213):
        sky.box(CITY(x, 1040, -3), (21, 146, 6), CITY.yaw, STONE)
        for i in range(7):
            mast = CITY(x - 14, 1039 + 10 * i, 1)
            sky.box(mast, (6, 4, 1.28), CITY.yaw, IVORY)
            sky.tube(mast, 0.41, 0.18, 16 + i % 3, IRON, IVORY, 6)


def descent(b, x, y, z, slope, length):
    art = b.art
    f = CITY.shift(x, y, z)
    # Grade falls away on the continuation of the street below the crest.
    for d in range(0, length, 9):
        g = f.shift(0, d, -slope * d)

        def p(v, t, g=g):
            return g(v, t, -slope * t)

        face(art, (p(-98, 0), p(98, 0), p(98, 9), p(-98, 9)), lin(0x767670))
        for sign in (-1, 1):
            if d < 36:
                continue
            if d < length - 15 and d % 18 == 9:
                for j in range(4):
                    site = g.shift(
                        (29 + 19 * j) * sign,
                        0,
                        -4,
                        (1 if sign < 0 else -1) * math.pi / 2,
                    )
                    b.lot(site, 17.71, 9 + (d + j * 7) % 8, (d + j + sign) % 4, True)
            if d % 18 == 0:
                tree(art, g.shift(11 * sign, 0, -1), 1.82, True, True)
    for sign in (-1, 1):
        rail(art, f(9 * sign, 0), f(9 * sign, 27, -slope * 27), 10)
    # The turn is level. A stone apron joins the curbs to the downhill continuation.
    art.box(f(0, -5, -4), (31, 18, 4.82), f.yaw, lin(0x77746E))
    art.box(f(0, -14, -4), (29, 11, 4.69), f.yaw, lin(0xB4A699))


def overlook(b):
    art = b.art
    # Keep the opening centred on the ferry. Crest lots stand back at the
    # corners, with lines running along Hyde and across to the next block.
    for side in (-1, 1):
        for i in range(4):
            d = 8320 + 12 * i
            f = b.site(d, side * 11.52).shift(0, 0, -0.28, 0 if side == 1 else math.pi)
            b.lot(f, 11.89, 11 + (i + side) % 4, (i + side) % 4, True)
            art.box(f(0, -1.9, -4), (11.93, 4, 4.41), f.yaw, STONE)
        f = b.site(8359, 8.54 * side)
        tree(art, f, 1.14, True)
        art.box(f(0, 0, 0.17), (1.9, 1.53, 0.18), f.yaw, IRON)
        for i in range(3):
            b.garden(f.shift(1.5 + 1.56 * i, 0.19 * side, 0.27), 0.83)
        # Flush stepped stone edges, with space for the right turn.
        trans = CITY.shift(4050 + side * 13, 791, 74.8)
        art.box(trans(0, 0, -4), (8.88, 10.5, 4.34), trans.yaw, STONE)
        for i in range(3):
            rail(
                art,
                trans(-side * 4.36, -5 + 3 * i, 0.32),
                trans(-side * 4.36, -2 + 3 * i, 0.32),
                3,
            )
        pole = CITY.shift(4050 + side * 10.65, 795, 75)
        art.tube(pole(), 0.17, 0.13, 12.74, IRON, STONE, 8)
        for h in (9.68, 10.61, 12.32):
            art.box(pole(0, 0, h), (0.24, 2.67, 0.17), pole.yaw, IRON)
            for dy in (-1, 0.92):
                art.tube(
                    pole(0, dy, h + 0.17), 0.092, 0.136, 0.26, STONE, IVORY, 6, IVORY
                )
    for dy, h in (
        (0.92, 10.94),
        (-0.68, 10.94),
        (0.53, 12.76),
        (-1, 12.76),
        (0.84, 9.87),
    ):
        wire(
            art,
            CITY(4039.35, 795 + dy, 75 + h),
            CITY(4060.65, 795 + dy, 75 + h),
            0.61,
            0.043,
        )
    for side in (-1, 1):
        for j in range(3):
            x = 4050 + side * (29 + 15 * j)
            if side == 1:
                f = CITY.shift(x, 815, 71)
            else:
                f = CITY.shift(x, 797, 73)
            b.lot(f, 14.85, 9 + (j * 2) % 5, (j + side) % 4, True)
            if side == 1:
                art.box(f(0, -2.65, -6), (15.1, 6, 6.19), f.yaw, STONE)
    for sign in (-1, 1):
        for i in range(5):
            x = 4050 + sign * (12 + 2.28 * i)
            site = CITY.shift(x, 798, 72)
            art.box(site(), (2.31, 3.25, 2.43), site.yaw, STONE)
            if sign == 1:
                continue
            leafy(art, site(0, -1, 2.49), 1.64, 1.43, lin(0x829448), lin(0x466434))
            b.garden(site.shift(0, -0.89, 2.94), 1.1)
    for i in range(2):
        f = CITY.shift(1811 - 12 * i, 903, 83)
        tree(art, f, 1.72, True, True)
        f = CITY.shift(1865 + 12 * i, 906, 83)
        tree(art, f, 1.85, True, True)
    for side in (-1, 1):
        p = CITY.shift(1835 + side * 15.2, 907, 85)
        rail(art, p(), p(side * 12), 12)
        art.box(p(side * 6, 0, -5), (12.02, 0.72, 5.37), p.yaw, STONE)


def waterfront(b):
    sky = Painted(b.k, "peaks")
    skyline(sky)
    telegraph(b, sky)
    bay(sky, b)
    descent(b, 1827, 907, 84, 0.23, 81)
    descent(b, 4050, 809, 74, 0.301, 252)
    overlook(b)
