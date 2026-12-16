"""Distinct town squares on the Letras road, from the photos in the rider view study."""

import math

from bondi import words
from iten_landmarks import picture, pictured, site
from worldkit import lin


def bar(art, a, b, size, tint):
    """Narrow beam between two points, with a square cross-section."""
    dx, dy, dz = [y - x for x, y in zip(a, b)]
    if abs(dz) > 0.99 * math.hypot(dx, dy, dz):
        axis = (1, 0, 0)
    else:
        axis = (0, 0, 1)

    def normal(u, v):
        cross = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        factor = size / (2 * math.hypot(*cross))
        return tuple(c * factor for c in cross)

    x = normal((dx, dy, dz), axis)
    y = normal((dx, dy, dz), x)

    def corner(p, j):
        return tuple(
            q + ((1 if j in (0, 1) else -1) * u) + ((1 if j in (0, 3) else -1) * v)
            for q, u, v in zip(p, x, y)
        )

    color = lin(tint)
    for j in range(4):
        nxt = (j + 1) % 4
        art.face(
            (corner(a, j), corner(a, nxt), corner(b, nxt), corner(b, j)), (color,) * 4
        )


def sign(art, at, h, name, z, w, height, wood=0x305747, paint=0xFFF4D5, u=0):
    art.box(at(u, 0, z), (0.115, w, height), h, lin(wood))
    words(
        art,
        name,
        at(u - 0.073, 0, z + height * 0.216),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        height * 0.75,
        w * 0.9,
        paint,
    )


def stall(k, art, d, name, tint):
    at, h = site(k, d, -6.81)
    walnut = lin(0x653515)
    for a in (-1.04, 1.04):
        for b in (-1.34, 1.34):
            art.box(at(a, b, -0.32), (0.096, 0.096, 2.99), h, walnut)
    art.box(at(0, 0, -0.17), (2.16, 2.84, 0.28), h, walnut)
    for j in range(9):
        y = (j - 4) * 0.4
        color = lin(0xFFF3CC if j % 2 else tint)
        art.face(
            (
                at(-1.48, y - 0.2, 2.53),
                at(1.32, y - 0.2, 2.82),
                at(1.32, y + 0.2, 2.82),
                at(-1.48, y + 0.2, 2.53),
            ),
            (color,) * 4,
        )
        art.box(at(-1.48, y, 2.32), (0.043, 0.4, 0.24), h, color)
    sign(art, at, h, name, 1.87, 2.81, 0.48, 0xFFDE85, 0x56280E, -1.094)
    art.box(at(-0.65, 0, 0.11), (0.87, 2.66, 0.57), h, lin(tint))
    art.box(at(-0.65, 0, 0.68), (1, 2.86, 0.115), h, walnut)
    art.box(at(0.14, -1.03, 0.17), (2.04, 0.54, 0.61), h, lin(0xBC7047))
    for i in range(3):
        for j in range(8):
            y = -1.08 + 0.307 * j
            x = -1 + i * 0.289
            if name == "AREPAS":
                art.tube(
                    at(x, y, 0.79),
                    0.135,
                    0.136,
                    0.108,
                    lin(0xB78036),
                    lin(0xDDAD52),
                    8,
                    lin(0xE6BA58),
                )
            elif name == "AGUAPANELA":
                if j % 2:
                    art.tube(
                        at(x, y, 0.8),
                        0.086,
                        0.096,
                        0.17,
                        lin(0xF1E0CE),
                        lin(0xEDF5DA),
                        7,
                        lin(0x8B481E),
                    )
                else:
                    art.box(at(x, y, 0.8), (0.23, 0.22, 0.18), h, lin(0xC58839))
            else:
                c = lin((0x64335F, 0xF6A623, 0x9EB91B)[j // 3])
                art.tube(at(x, y, 0.77), 0.117, 0.13, 0.19, walnut, c, 7, c)
    for i in range(3):
        z = 1.1 + i * 0.22
        art.box(at(0.96, 0, z), (0.27, 2.66, 0.07), h, lin(0xBB733A))
        for j in range(8):
            c = lin((0xEFC234, 0xD46224, 0x8EAB2B)[i])
            art.tube(
                at(0.93, -1.04 + j * 0.287, z + 0.058),
                0.11,
                0.075,
                0.155,
                walnut,
                c,
                6,
                c,
            )


def house(k, art, fronts, d, side, i):
    at, h = site(k, d, side * 11.8)
    high = 6.8 + (i % 3) * 0.32
    w = 5.64
    adobe = lin((0xF5E7C2, 0xD3C58C, 0xE6D4AE, 0xCAA073)[i % 4])
    trim = lin((0x557666, 0x426888, 0x773523, 0x9A5032)[i % 4])
    art.box(at(0, 0, -0.92), (2 * w, 7.5, high + 0.92), h, adobe)
    art.roof(
        at(0, 0, high),
        2 * w + 1.12,
        8.69,
        1.48,
        h,
        lin((0xA24828, 0x7A4530, 0x823626)[i % 3]),
    )
    y = -side * 3.78
    if i % 3:
        # The two shopfronts in letras-paint each occupy half of the lower row.
        u = (i % 2) * 0.5
        picture(
            fronts,
            (
                at(-side * w, y, -0.42),
                at(side * w, y, -0.42),
                at(side * w, y, high),
                at(-side * w, y, high),
            ),
            (
                (u + 0.004, 0.004),
                (u + 0.496, 0.004),
                (u + 0.496, 0.494),
                (u + 0.004, 0.494),
            ),
        )
    else:
        # Fresno's ochre and green painted houses have tall timber window openings.
        art.box(at(0, y, 0.01), (2 * w, 0.11, 1.08), h, trim)
        for x in (-4, -2, 0, 2, 4):
            for base in (0.5, 3.98):
                art.box(at(x, y, base), (1.37, 0.17, 2.34), h, trim)
                art.box(
                    at(x, y - side * 0.09, base + 0.18),
                    (1.11, 0.05, 1.91),
                    h,
                    lin(0x5B3522),
                )
                art.box(
                    at(x, y - side * 0.14, base + 0.23), (0.09, 0.07, 1.89), h, adobe
                )
                art.box(
                    at(x, y - side * 0.08, base + 2.37), (1.66, 0.35, 0.15), h, trim
                )
    for yy in (-2.41, 0, 2.41):
        for z in (1.1, 4.12):
            art.box(at(-w, yy, z), (0.12, 1.27, 1.82), h, trim)
            art.box(at(-w - 0.075, yy, z + 0.16), (0.04, 0.95, 1.47), h, lin(0x392B21))
            art.box(at(-w - 0.14, yy, z + 1.87), (0.51, 1.65, 0.16), h, lin(0xAB4929))
    if i % 4 != 3:
        z = high * 0.515
        art.box(at(0, y - side * 0.45, z), (10.98, 1.03, 0.14), h, trim)
        art.box(at(0, y - side * 0.97, z + 1.03), (10.94, 0.094, 0.106), h, trim)
        for j in range(-12, 13):
            art.box(
                at(j * 0.448, y - side * 0.98, z + 0.11), (0.07, 0.077, 0.94), h, trim
            )
        for x in (-5.38, -2.66, 0, 2.66, 5.38):
            art.box(at(x, y - side * 0.96, z), (0.103, 0.12, high - z), h, trim)
            art.box(at(x, y - side * 0.57, z - 0.34), (0.16, 0.95, 0.34), h, trim)


def church(k, art, d, padua):
    # West of the road, with the main entrance facing riders coming up the pass.
    at, h = site(k, d, 15.1)
    pale = lin(0xFFF5D8)
    accent = lin(0x337CB1 if padua else 0xAF3525)
    middle = lin(0x9CD5E6 if padua else 0xE79977)
    roof = lin(0x345466 if padua else 0x713D2F)
    dark = lin(0x35241F)
    art.box(at(3, 0, -1.52), (15, 14, 10.14), h, middle)
    art.roof(at(3, 0, 8.62), 15.98, 14.33, 3, h, roof)
    for side in (-1, 1):
        art.box(at(-4.63, 4.78 * side, -0.47), (0.68, 4.01, 10.16), h, pale)
        for j in (3.12, 4.7, 6.47):
            art.box(at(-4.99, side * j, 0.14), (0.4, 0.36, 9.74), h, accent)
        for j in (4.8, 8.99, 9.71):
            art.box(at(-4.99, side * 4.79, j), (0.46, 4.02, 0.34), h, accent)
        for z in (0.82, 5.84):
            art.box(at(-5.02, side * 4.81, z), (0.54, 1.23, 2.58), h, dark)
            art.box(at(-5.32, side * 4.81, z + 0.14), (0.16, 0.102, 2.35), h, pale)
            art.box(at(-5.31, side * 4.81, z + 1.87), (0.13, 1.25, 0.11), h, pale)
    art.box(at(-4.26, 0, -0.91), (4.81, 5.49, 17.8), h, accent)
    for z in (4.4, 8.35, 12.51, 16.68):
        art.box(at(-4.26, 0, z), (5.36, 5.84, 0.39), h, pale)
    for side in (-1, 1):
        art.box(at(-6.71, side * 2.42, 0.18), (0.26, 0.41, 16.68), h, pale)
        for y in (0.91, 1.44):
            art.box(at(-6.73, side * y, 13.56), (0.22, 0.39, 2.24), h, dark)
            art.box(at(-6.73, side * y, 5.16), (0.22, 0.4, 2.68), h, pale)
    art.box(at(-6.71, 0, 0.04), (0.5, 3.34, 3.91), h, pale)
    art.box(at(-7, 0, 0.06), (0.22, 2.68, 3.41), h, dark)
    art.box(at(-7.12, 0, 0.16), (0.092, 0.09, 3.31), h, accent)
    # Light dial and dark hands on the red tower. Padua has narrow lancets here.
    if padua:
        for side in (-1, 1):
            art.tube(at(-4.75, side * 4.99, 9.63), 1.46, 1.46, 2.8, pale, accent, 8)
            art.tube(at(-4.75, side * 4.99, 12.4), 1.57, 0.075, 3.6, roof, accent, 8)
            art.box(at(-6.16, side * 4.99, 10), (0.11, 0.44, 2.09), h, dark)
        for j in (-1, 0, 1):
            art.box(at(-6.76, j * 1.04, 9.24), (0.32, 0.73, 2.73), h, pale)
            art.box(at(-6.94, j * 1.04, 9.39), (0.12, 0.4, 2.46), h, dark)
    else:
        for i in range(24):
            q = i * math.pi / 12

            def rim(a):
                return at(-7.02, 1.53 * math.cos(a), 10.65 + 1.53 * math.sin(a))

            art.face((at(-7.02, 0, 10.65), rim(q + math.pi / 12), rim(q)), (pale,) * 3)
            if i % 2 == 0:
                art.box(
                    at(-7.06, 1.3 * math.cos(q), 10.58 + 1.3 * math.sin(q)),
                    (0.12, 0.13, 0.13),
                    h,
                    dark,
                )
        art.box(at(-7.08, 0, 10.53), (0.11, 0.16, 1.26), h, dark)
        art.box(at(-7.08, -0.41, 10.59), (0.11, 0.92, 0.16), h, dark)
    for j in range(4):
        c = accent if j % 2 else pale
        art.tube(
            at(-4.26, 0, 17.07 + 0.46 * j),
            2.39 - 0.24 * j,
            2.15 - 0.24 * j,
            0.46,
            c,
            c,
            8,
        )
    art.tube(at(-4.26, 0, 18.91), 1.53, 0.14, 4 if padua else 2.76, roof, accent, 8)
    top = 22.72 if padua else 21.45
    art.box(at(-4.26, 0, top), (0.16, 0.17, 1.88), h, dark)
    art.box(at(-4.26, 0, top + 1.05), (0.16, 1.21, 0.16), h, dark)


def cable(k, art):
    at, h = site(k, 11864, -10.25)
    art.box(at(0, 0, -0.27), (4.6, 4.6, 1.12), h, lin(0xD6C8A3))
    for q in range(4):

        def leg(turn, z, q=q):
            r = 2.32 - 0.093 * z
            a = (q + turn) * math.pi * 0.5 + math.pi * 0.25
            return at(r * math.cos(a), r * math.sin(a), z)

        bar(art, leg(0, 0.8), leg(0, 16), 0.19, 0x4D4539)
        for j in range(5):
            z = 0.8 + 3 * j
            bar(art, leg(0, z), leg(1, z), 0.14, 0x625247)
            for v in (0, 1):
                bar(art, leg(v, z), leg(1 - v, z + 3), 0.093, 0x6A4533)
    art.box(at(0, 0, 15.9), (1.53, 5.24, 0.42), h, lin(0x514A3C))
    for side in (-1, 1):
        bar(art, at(0, side * 0.54, 14), at(0, side * 2.52, 16), 0.18, 0x645346)
        for v in range(2):
            art.box(
                at(-0.19 + 0.39 * v, side * 2, 16.35),
                (0.29, 0.56, 0.42),
                h,
                lin(0x78452F),
            )
    sign(art, at, h, "CABLE AEREO", 0.22, 3.16, 0.53, u=-2.38)


def bakery(k, art, fronts, d, padua):
    # The shop on the corner faces the market. Allow a deep gallery under
    # a timber balcony. Each half of the existing atlas supplies one facade.
    at, h = site(k, d + 18.9, -15.45)
    cream = lin(0xEDD39C if padua else 0xF6CD6E)
    timber = lin(0x1F587A if padua else 0x276246)
    roof = lin(0x934123 if padua else 0x94452E)
    art.box(at(0, 0, -1.8), (8.6, 10.2, 8.9), h, cream)
    art.roof(at(0, 0, 7.1), 10.3, 11.7, 1.5, h + math.pi / 2, roof)
    u = 0 if padua else 0.5
    picture(
        fronts,
        (
            at(-4.32, 5, -0.28),
            at(-4.32, -5, -0.28),
            at(-4.32, -5, 7.1),
            at(-4.32, 5, 7.1),
        ),
        (
            (u + 0.003, 0.003),
            (u + 0.497, 0.003),
            (u + 0.497, 0.497),
            (u + 0.003, 0.497),
        ),
    )
    art.box(at(-4.99, 0, 3.36), (1.72, 10.77, 0.19), h, timber)
    art.box(at(-4.99, 0, 7.02), (2.18, 10.86, 0.16), h, timber)
    art.box(at(-5.72, 0, 4.41), (0.13, 10.63, 0.116), h, timber)
    art.box(at(-5.72, 0, 6.91), (0.25, 10.72, 0.17), h, roof)
    for j in range(-16, 17):
        y = j * 0.32
        art.box(at(-5.72, y, 3.53), (0.064, 0.063, 0.86), h, timber)
        if j % 8 == 0:
            art.box(at(-5.72, y, -0.69), (0.154, 0.143, 7.66), h, timber)
            art.box(at(-5.72, y, -0.69), (0.35, 0.35, 1.39), h, cream)
            art.box(at(-5.72, y, 3.07), (0.34, 0.39, 0.31), h, timber)
            bar(art, at(-5.72, y, 5.98), at(-4.53, y, 6.99), 0.095, 0xBA5C28)
    for x in (-2.65, -0.4, 1.85):
        for z in (0.6, 4.01):
            art.box(at(x, 5.1, z), (1.52, 0.14, 2.31), h, timber)
            art.box(at(x, 5.21, z + 0.16), (1.11, 0.06, 1.9), h, lin(0x443127))
            art.box(at(x, 5.26, z + 2.19), (1.72, 0.35, 0.14), h, roof)
    sign(
        art,
        at,
        h,
        "PANADERIA" if not padua else "CAFETERIA",
        2.55,
        6.82,
        0.82,
        0x1F587A if padua else 0x276246,
        0xFFF1CC,
        -5.91,
    )


def square(k, art, d, padua):
    # The western pavement opens onto a tiled forecourt. The walk through the
    # square is level with the kerb, even where the street is climbing steeply.
    stone = lin(0xD4BD93 if padua else 0xE4CEAA)
    edge = lin(0xA36E49 if padua else 0x877851)
    for start in range(0, 31, 2):
        for left, right in ((8.64, 9.1), (9.1, 19.4), (19.4, 20.0)):
            surface = stone if left == 9.1 else edge
            q = tuple(
                k.road.pos(d + start + x, y, 0.112)
                for x, y in ((0, left), (1.97, left), (1.97, right), (0, right))
            )
            art.face(q, (surface,) * 4)
    # Slatted timber seats supported by white masonry feet and iron lamps.
    rail = lin(0x373B39)
    wood = lin(0x984420 if padua else 0x774020)
    for u in (6, 15, 24):
        at, h = site(k, d + u, 9.71)
        for x in (-0.95, 0.95):
            art.box(at(x, 0, -0.34), (0.19, 0.73, 0.86), h, stone)
            art.box(at(x, 0.29, 0.45), (0.082, 0.084, 0.72), h, rail)
        for j in range(3):
            art.box(at(0, j * 0.19 - 0.19, 0.54), (2.41, 0.166, 0.064), h, wood)
            art.box(at(0, 0.25, 0.77 + j * 0.138), (2.41, 0.066, 0.117), h, wood)
        at, h = site(k, d + u + 1.88, 10.5)
        art.tube(at(0, 0, -0.24), 0.24, 0.18, 1.06, rail, rail, 7)
        art.tube(at(0, 0, 0.79), 0.077, 0.045, 2.49, rail, rail, 7)
        for v in (-0.41, 0.41):
            bar(art, at(0, 0, 2.66), at(0, v, 3.26), 0.065, 0x373B39)
            art.tube(at(0, v, 3.23), 0.13, 0.20, 0.47, rail, lin(0xFFF2C2), 6)
            art.tube(at(0, v, 3.7), 0.27, 0.03, 0.145, rail, rail, 6)
    # Low planters bound the walkway on the church side.
    for u in (5, 11, 17, 23):
        at, h = site(k, d + u, 12.9)
        art.box(at(0, 0, -0.31), (4.65, 1.25, 0.86), h, edge)
        art.box(at(0, 0, 0.55), (4.87, 1.42, 0.18), h, stone)
        for j in range(12):
            a = j * 2.39996
            x, y = -2.11 + j * 0.374, 0.28 * math.cos(a)
            c = lin((0x397547, 0x77923D, 0x5D7823)[j % 3])
            art.tube(at(x, y, 0.71), 0.36, 0.29, 0.29 + 0.14 * math.sin(a), c, c, 6, c)
            bloom = lin((0xDA3020, 0xFAA937, 0xEF5A62)[(j + u // 3) % 3])
            for t in (-0.09, 0.09):
                art.tube(
                    at(x + t, y - 0.08, 0.97 + 0.14 * math.sin(a)),
                    0.08,
                    0.105,
                    0.13,
                    c,
                    bloom,
                    6,
                    bloom,
                )


def towns(k, art):
    fronts = pictured(k, "FresnoWalls")
    for d in (3620, 11840):
        padua = d == 11840
        # Narrow stepped curbs and raised pavements continue on both sides of each market.
        for u in range(d - 69, d + 115, 4):
            for side in (-1, 1):
                for a, b, z, color in (
                    (4.64, 4.88, 0.126, 0xDEA636),
                    (4.88, 8.64, 0.108, 0xBCAB90),
                ):
                    q = tuple(
                        k.road.pos(u + x, side * y, z)
                        for x, y in ((0, a), (4, a), (4, b), (0, b))
                    )
                    art.face(q if side > 0 else q[::-1], (lin(color),) * 4)
                    face = (
                        q[0],
                        q[1],
                        k.road.pos(u + 4, side * a, -0.17),
                        k.road.pos(u, side * a, -0.17),
                    )
                    art.face(face[::-1] if side > 0 else face, (lin(0x71685A),) * 4)
        square(k, art, d, padua)
        bakery(k, art, fronts, d, padua)
        for side in (-1, 1):
            for i, x in enumerate(
                (-54, -42, -30, -18, -6, 6, 17, 29, 41, 53, 65, 77, 89, 101)
            ):
                if (side > 0 and 0 < x < 54) or (
                    side < 0 and 0 < x < (36 if padua else 26)
                ):
                    continue
                house(k, art, fronts, d + x, side, i + int(padua))
        church(k, art, d + (44 if padua else 41), padua)
        stall(
            k,
            art,
            d + 10,
            "AGUAPANELA" if padua else "FRUTAS",
            0x247567 if padua else 0xC34426,
        )
        stall(k, art, d + 18 if not padua else d + 34, "AREPAS", 0xD78C29)
        if padua:
            stall(k, art, d + 16, "FRUTAS", 0x328B99)
        at, h = site(k, d + 27, 7.63)
        sign(art, at, h, "PADUA" if padua else "FRESNO", 1.42, 4.18, 0.95)
        for v in (-1.65, 1.65):
            art.box(at(0, v, -0.3), (0.15, 0.15, 1.78), h, lin(0x72644A))
        last = None
        for i in range(-2, 5):
            at, h = site(k, d + 13 + i * 22, -7.21)
            art.tube(at(0, 0, -0.45), 0.154, 0.12, 9, lin(0x574635), lin(0x806244), 7)
            art.box(at(0, 0, 7.89), (0.13, 2.73, 0.14), h, lin(0x72593F))
            now = [at(0, t, 8.08) for t in (-1.17, 0.06, 1.17)]
            if last:
                for a, b in zip(last, now):
                    mid = (
                        (a[0] + b[0]) / 2,
                        (a[1] + b[1]) / 2,
                        (a[2] + b[2]) / 2 - 0.46,
                    )
                    bar(art, a, mid, 0.029, 0x302C2C)
                    bar(art, mid, b, 0.029, 0x302C2C)
            last = now
    cable(k, art)


def summit(k, art):
    for d in (21510, 22115):
        at, h = site(k, d, -7.72)
        wood = lin(0x553822)
        art.box(at(0, 0, -2.43), (4.32, 5.48, 2.52), h, lin(0xA79A7E))
        for x in (-1.74, 1.74):
            for y in (-2.39, 2.39):
                art.box(at(x, y, 0.02), (0.19, 0.19, 3.88), h, wood)
        art.roof(at(0, 0, 3.8), 4.81, 6.33, 0.81, h, lin(0x42595F))
        for i in range(-5, 6):
            for v in (-1, 1):
                bar(
                    art,
                    at(0.43 * i, 0, 4.63),
                    at(0.43 * i, v * 3.1, 3.84),
                    0.061,
                    0x8A9C98,
                )
        for i in range(4):
            art.box(
                at(0, 0, 1.01 + i * 0.56),
                (0.14, 4.55, 0.54),
                h,
                lin(0x5B301B if i % 2 else 0x6C4122),
            )
        sign(art, at, h, "ALTO DE LETRAS", 2.03, 4.51, 0.98, 0x542B15, 0xFFF1C9, -1.93)
        sign(art, at, h, "3679 m", 1.25, 4.51, 0.73, 0x6C4122, 0xFFE251, -1.93)
        art.box(at(-1, 0, 0.58), (0.65, 4.46, 0.17), h, wood)
        for y in (-1.83, 1.83):
            art.box(at(-1, y, 0.08), (0.43, 0.34, 0.51), h, wood)
