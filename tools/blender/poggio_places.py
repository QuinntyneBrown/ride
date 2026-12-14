"""Street details along the Via Aurelia, the Poggio and the Via Roma finishing straight."""

import math

from bondi import beam, words
from iten_landmarks import site
from worldkit import lin

PALE = lin(0xF7EBD2)
OCHRE = lin(0xDDA75E)
TERRA = lin(0xB55A3B)
INK = lin(0x23323B)
SHUTTER = lin(0x195443)
METAL = lin(0x9AA8AC)
CREAM = lin(0xEAC892)
WALL = lin(0xB4AC98)
WHITE = lin(0xFFFCED)
GLASS = lin(0x496372)
NAVY = lin(0x194272)
PINK = lin(0xDF9282)
GOLD = lin(0xF1B332)


def sheet(art, points, colours):
    """Thin glazing, fascia and rail skins can be seen from either side."""
    art.face(points, colours)
    art.face(points[::-1], colours[::-1])


def label(art, at, h, label, u, v, z, size, length, tint, angle=0):
    """Read across the road by default. Positive angle turns towards the left bank."""
    direction = (math.sin(h + angle), -math.cos(h + angle), 0)
    words(art, label, at(u, v, z), direction, (0, 0, 1), size, length, tint)


def ring(art, at, x, y, z, radius, rim, tint, segments=18):
    for j in range(segments):
        a = j * math.tau / segments
        b = (j + 1) * math.tau / segments
        beam(
            art,
            at(x, y + radius * math.cos(a), z + radius * math.sin(a)),
            at(x, y + radius * math.cos(b), z + radius * math.sin(b)),
            rim,
            rim,
            tint,
        )


def crown(art, p, rise, radius, tint):
    """Two planes of colour keep the umbrella crown flatter than the olives."""
    x, y, z = p
    dark = tuple(v * 0.58 for v in tint[:3]) + (1,)
    art.tube(p, radius * 0.39, radius, rise * 0.48, dark, tint, 7)
    art.tube(
        (x, y, z + rise * 0.48), radius, radius * 0.48, rise * 0.52, tint, tint, 7, tint
    )


def pine(art, at, u, v, z, scale):
    top = 6.1 * scale
    bark = lin(0x79503C)
    art.tube(at(u, v, z), 0.26 * scale, 0.15 * scale, top, bark, bark, 6)
    for j in range(4):
        angle = j * math.pi * 0.5 + 0.4
        x = u + 1.36 * scale * math.cos(angle)
        y = v + 1.36 * scale * math.sin(angle)
        end = at(x, y, z + top - (j % 2) * 0.48 * scale)
        beam(art, at(u, v, z + top * 0.57), end, 0.17 * scale, 0.17 * scale, bark)
        crown(
            art,
            end,
            1.88 * scale,
            (2 + j * 0.075) * scale,
            lin((0x6A8A45, 0x557C45, 0x617E4A, 0x698741)[j]),
        )


def railing(k, art, start, stop, v, step=4, double=False):
    for d in range(start, stop, step):
        a = k.road.pos(d, v, -0.6)
        b = k.road.pos(d, v, 0.79)
        beam(art, a, b, 0.084, 0.13, METAL)
        for z in (0.49, 0.8) if double else (0.72,):
            beam(
                art,
                k.road.pos(d, v, z),
                k.road.pos(min(d + step, stop), v, z),
                0.09,
                0.19,
                METAL,
            )
            beam(
                art,
                k.road.pos(d, v, z + 0.1),
                k.road.pos(min(d + step, stop), v, z + 0.1),
                0.13,
                0.038,
                PALE,
            )


def chevrons(k, art, d, v, turn):
    at, h = site(k, d, v)
    for offset in (-1.1, 1.1):
        art.box(at(0, offset, -1.6), (0.082, 0.08, 3.89), h, METAL)
    art.box(at(-0.09, 0, 1.7), (0.10, 2.96, 0.83), h, INK)
    for j in (-1, 0, 1):
        for end in (-1, 1):
            beam(
                art,
                at(-0.16, j * 0.88 + turn * 0.20, 2.115),
                at(-0.16, j * 0.88 - turn * 0.20, 2.115 + end * 0.335),
                0.06,
                0.17,
                WHITE,
            )


def shore(k, art):
    # Thin paving flanks the promenade. The trunks sit on its pavement, not in the sea.
    for d in range(-64, 780, 4):
        corners = [
            k.road.pos(d, 4.57, 0.146),
            k.road.pos(d + 4, 4.57, 0.146),
            k.road.pos(d + 4, 7.71, 0.146),
            k.road.pos(d, 7.71, 0.146),
        ]
        sheet(art, corners, (WALL, PALE, PALE, WALL))
        for i in (0, 2):
            x, y = corners[i], corners[i + 1]
            sheet(art, (x, y, (*y[:2], -3.5), (*x[:2], -3.5)), (WALL, WALL, INK, INK))
        if d % 8 == 0:
            at, h = site(k, d, 7.48)
            art.box(at(0, 0, 0.14), (0.54, 0.5, 0.92), h, PALE)
            art.box(at(0, 0, 1.04), (0.63, 0.59, 0.115), h, WHITE)
        for z in (0.58, 0.95):
            beam(
                art,
                k.road.pos(d, 7.5, z),
                k.road.pos(d + 4, 7.5, z),
                0.074,
                0.077,
                WHITE,
            )
        for j in range(4):
            post = d + j
            beam(
                art,
                k.road.pos(post, 7.5, 0.14),
                k.road.pos(post, 7.5, 0.96),
                0.044,
                0.044,
                PALE,
            )
    for d in range(20, 722, 37):
        at, h = site(k, d, 5.46)
        for dy in (-0.14, 0.04, 0.22):
            art.box(at(0, dy, 0.6), (2.16, 0.157, 0.053), h, TERRA)
        for u in (-0.8, 0.8):
            art.box(at(u, 0, 0.14), (0.145, 0.43, 0.46), h, INK)
        for z in (0.8, 1):
            art.box(at(0, 0.25, z), (2.16, 0.06, 0.14), h, TERRA)
        for u in (-0.8, 0.8):
            art.box(at(u, 0.26, 0.5), (0.1, 0.09, 0.62), h, INK)
        lamp(art, at, h, 5, 0.12, 0.14)
    for d in range(789, 2750, 17):
        at, _ = site(k, d, 8.5)
        base = -k.road.pos(d)[2]
        for j in range(3):
            z = 1.4 + k.rng.random() * 3
            art.tube(
                at(j * 4, k.rng.uniform(0, 5), base - 1),
                4.4,
                1.9,
                z,
                lin(0x554E49),
                WALL,
                6,
                WALL,
            )


def lamp(art, at, h, u, v, z):
    art.tube(at(u, v, z), 0.115, 0.055, 4.32, INK, INK, 7)
    art.tube(at(u, v, z), 0.21, 0.145, 0.53, INK, INK, 8)
    art.tube(at(u, v, z + 4.28), 0.18, 0.32, 0.55, CREAM, WHITE, 6)
    for j in range(4):
        a = j * math.pi * 0.5
        dx, dy = math.cos(a), math.sin(a)
        beam(
            art,
            at(u + 0.18 * dx, v + 0.18 * dy, z + 4.28),
            at(u + 0.32 * dx, v + 0.32 * dy, z + 4.83),
            0.041,
            0.041,
            INK,
        )
    art.tube(at(u, v, z + 4.83), 0.42, 0.038, 0.35, INK, INK, 6)


def gallery(k, art, distance, end):
    """Shallow open rockfall canopy. Each bay follows the sampled grade and bearing."""
    railing(k, art, distance - 24, end + 24, 4.57, double=True)
    stone = lin(0xA8A08C)
    shadow = lin(0x726E62)
    for d in range(distance, end, 4):

        def p(a, v, z, d=d):
            return k.road.pos(d + a, v, z)

        art.tube(p(0, 5.09, -1.8), 0.39, 0.36, 7.7, stone, PALE, 10)
        art.tube(p(0, 5.09, 5.24), 0.38, 0.63, 0.54, WALL, PALE, 10)
        # Slab underside, outward fascia and back wall. Raised planting roots the cover.
        for v, z, w, top, c in (
            (-5.66, 5.7, 5.76, 5.7, shadow),
            (5.76, 5.7, 5.76, 6.71, PALE),
            (5.76, 6.71, -11, 6.71, WALL),
            (-5.66, -5, -5.66, 5.7, stone),
            (-11, 6.71, -11, -3, WALL),
        ):
            sheet(art, (p(0, v, z), p(4, v, z), p(4, w, top), p(0, w, top)), (c,) * 4)
        for v in (-5.28, 5.35):
            beam(art, p(0, v, 5.56), p(4, v, 5.56), 0.68, 0.42, WALL)
        beam(art, p(0, -5.62, -0.24), p(0, -5.62, 5.65), 0.16, 0.42, shadow)
        if d % 8 == 0:
            beam(art, p(0, -5.25, 0.86), p(0.32, -5.25, 0.86), 0.13, 0.28, TERRA)
            crown(art, p(0, -5.3, 6.6), 2, 2.9, lin(0x536139))
    for d in (distance, end):
        at, h = site(k, d)
        art.box(at(0, 0, 5.45), (0.94, 11.76, 1.26), h, PALE)
        art.box(at(0, -8.3, -5), (0.76, 5.64, 11.68), h, WALL)
        art.box(at(0, 5.13, -3), (0.83, 0.76, 8.65), h, PALE)
        sheet(
            art,
            (
                at(-0.5, -5.74, 5.45),
                at(0.5, -5.74, 5.45),
                at(0.5, 5.74, 5.45),
                at(-0.5, 5.74, 5.45),
            ),
            (shadow,) * 4,
        )
    at, h = site(k, distance)
    label(art, at, h, "CAPO MELE", -0.51, 0, 5.69, 0.98, 8.4, 0x354545)


def lighthouse(k, art):
    """Rust keeper's quarters, white masonry and the narrow twelve-sided lantern."""
    at, h = site(k, 1906, -17.4)
    art.box(at(3, -2, -9), (34, 16, 16.24), h, WALL)
    art.box(at(2, -3, 7.18), (15, 10.05, 10.84), h, lin(0xBA5034))
    art.roof(at(2, -3, 18.02), 15.35, 10.3, 1.23, h, TERRA)
    for i in range(3):
        z = 7.27 + i * 3.53
        art.box(at(2, -3, z + 3.32), (15.14, 10.24, 0.21), h, PALE)
        for y in (-6, -3, 0):
            art.box(at(-5.54, y, z + 0.73), (0.135, 1.21, 2), h, PALE)
            art.box(at(-5.63, y, z + 0.85), (0.12, 1, 1.81), h, GLASS)
            for side in (-1, 1):
                art.box(
                    at(-5.64, y + side * 0.84, z + 0.82), (0.15, 0.47, 1.89), h, SHUTTER
                )

    def drum(z, r0, r1, dz, tint, sides=8):
        art.tube(at(-5.61, 2.37, z), r0, r1, dz, tint, tint, sides, tint)

    drum(7.06, 3.34, 2.73, 15.5, WHITE)
    drum(13.8, 3.37, 3.37, 0.28, CREAM)
    drum(18.5, 3.23, 3.23, 0.3, WALL)
    drum(22.48, 2.8, 3.24, 0.58, CREAM)
    drum(23, 3.29, 3.26, 0.3, PALE)
    drum(23.26, 2.55, 2.33, 2.1, WHITE, 12)
    drum(25.22, 2.99, 3.01, 0.34, WALL, 12)
    drum(25.48, 1.93, 1.93, 3.28, GLASS, 12)
    for z in (25.54, 26.54, 27.56, 28.6):
        drum(z, 1.99, 1.99, 0.09, INK, 12)
    for j in range(24):
        a = j * math.tau / 24

        def on_ring(angle, radius, z):
            return at(
                -5.61 + radius * math.cos(angle), 2.37 + radius * math.sin(angle), z
            )

        beam(art, on_ring(a, 2.9, 25.5), on_ring(a, 2.9, 26.6), 0.094, 0.08, WHITE)
        beam(
            art,
            on_ring(a, 2.9, 26.6),
            on_ring(a + math.tau / 24, 2.9, 26.6),
            0.09,
            0.084,
            WHITE,
        )
        beam(art, on_ring(a, 2.63, 22.02), on_ring(a, 3, 22.94), 0.26, 0.24, CREAM)
        if j % 2 == 0:
            beam(art, on_ring(a, 1.96, 25.6), on_ring(a, 1.96, 28.7), 0.11, 0.11, INK)
    drum(28.68, 2.37, 2.12, 0.46, METAL, 12)
    drum(29.14, 2.12, 1.45, 0.94, METAL, 12)
    drum(30.08, 1.45, 0.25, 0.47, PALE, 12)
    drum(30.54, 0.13, 0.063, 1.37, INK)
    for j in (10, 15, 19.24):
        art.box(at(-8.65, 2.36, j), (0.45, 1.29, 1.73), h, SHUTTER)
    for u in (-10, 11, 15):
        pine(art, at, u, -4.3, 6.87, 1.11)


def capes(k, art):
    gallery(k, art, 1728, 1788)
    gallery(k, art, 1876, 1936)
    lighthouse(k, art)
    # A sequence of anchored ledges, not a texture stretched around the entire road.
    for d in range(1620, 2710, 12):
        at, h = site(k, d, -8.83)
        high = 4.1 + 1.4 * math.sin(d / 33) + 0.82 * math.sin(d / 23)
        if 1718 < d < 1793 or 1855 < d < 1948:
            continue
        art.box(at(0, -4.2, -6), (12.45, 14.4, high + 5.95), h, WALL)
        for i in (0, 1, 2):
            art.box(
                at(0, 2.76, high * (i + 1) / 3 - 0.18), (12.49, 0.66, 0.28), h, CREAM
            )
        art.box(at(-4.45, 2.99, -0.08), (0.86, 0.75, high + 0.23), h, PALE)
        art.box(at(-4.45, 3.46, 1.26), (0.29, 0.12, 0.26), h, TERRA)
        if d % 36 == 0:
            pine(art, at, 1, -0.5, high - 0.14, 1.09)
        crown(art, at(-3, 2, high - 0.21), 1.5, 3.14, lin(0x586837))
        for j in range(6):
            crown(
                art,
                at(-4 + j * 0.69, 2.96, high - 0.5 * k.rng.random()),
                0.74,
                0.68,
                lin(0xBD4572 if j % 2 else 0xDB6E88),
            )
    chevrons(k, art, 1975, 6.6, 1)
    chevrons(k, art, 2452, 6.6, 1)


def glasshouse(art, at, h, u, v, z, weathered=False):
    """Galvanised frame, glass gable ends and open ventilators along the ridge."""
    width = 4.36
    bay = 1.55
    half = 4 * bay
    eaves = z + 3.53
    ridge = z + 5.15
    light = lin(0xCEDFE2)
    shade = lin(0x6D8980)
    glass = lin(0x9CBBB9 if not weathered else 0x90A39F)
    frame = lin(0x677374)
    art.box(at(u, v, z - 8), (2 * half + 0.22, 2 * width + 0.22, 8.14), h, WALL)
    for side in (-1, 1):
        a = u + side * half
        sheet(
            art,
            (
                at(a, v - width, z),
                at(a, v + width, z),
                at(a, v + width, eaves),
                at(a, v - width, eaves),
            ),
            (SHUTTER, shade, glass, light),
        )
        sheet(
            art,
            (at(a, v - width, eaves), at(a, v + width, eaves), at(a, v, ridge)),
            (glass, light, light),
        )
        for j in range(-3, 4):
            y = v + j * width / 3
            beam(
                art,
                at(a, y, z),
                at(a, y, ridge - (ridge - eaves) * abs(j) / 3),
                0.08,
                0.06,
                frame,
            )
        beam(art, at(a, v - width, eaves), at(a, v + width, eaves), 0.09, 0.08, PALE)
        art.box(at(a + side * 0.09, v, z + 0.12), (0.08, 1.36, 2.41), h, GLASS)
        for j in (-1, 1):
            art.box(
                at(a + side * 0.14, v + j * 0.7, z + 0.16),
                (0.055, 0.069, 2.39),
                h,
                METAL,
            )
        y = v + side * width
        for j in range(8):
            x = u + j * bay - half
            edge_tint = light if j % 3 else glass
            sheet(
                art,
                (
                    at(x, y, z),
                    at(x + bay, y, z),
                    at(x + bay, y, eaves),
                    at(x, y, eaves),
                ),
                (SHUTTER, shade, glass, edge_tint),
            )
            sheet(
                art,
                (
                    at(x, y, eaves),
                    at(x + bay, y, eaves),
                    at(x + bay, v, ridge),
                    at(x, v, ridge),
                ),
                (glass, edge_tint, light, edge_tint),
            )
            if j > 0:
                beam(art, at(x, y, z), at(x, y, eaves), 0.072, 0.072, frame)
                beam(art, at(x, y, eaves), at(x, v, ridge), 0.064, 0.053, frame)
            if j % 3 and side == 1:
                vent_y = v + 1.12
                sheet(
                    art,
                    (
                        at(x, vent_y, ridge + 0.3),
                        at(x + bay, vent_y, ridge + 0.3),
                        at(x + bay, v, ridge),
                        at(x, v, ridge),
                    ),
                    (light, glass, PALE, light),
                )
                beam(
                    art,
                    at(x, vent_y, ridge + 0.29),
                    at(x + bay, vent_y, ridge + 0.29),
                    0.079,
                    0.059,
                    frame,
                )
                beam(
                    art,
                    at(x, vent_y, ridge + 0.32),
                    at(x, vent_y, ridge - 0.48),
                    0.04,
                    0.04,
                    frame,
                )
        for top in (z + 1.56, eaves):
            beam(art, at(u - half, y, top), at(u + half, y, top), 0.072, 0.069, METAL)
    beam(art, at(u - half, v, ridge), at(u + half, v, ridge), 0.093, 0.083, PALE)


def cistern(art, at, x, y, z):
    art.tube(at(x, y, z - 6), 2.5, 2.5, 8.34, WALL, METAL, 16, GLASS)
    for dz in (0.56, 1.5, 2.34):
        art.tube(at(x, y, z + dz), 2.56, 2.56, 0.1, PALE, PALE, 16)
    for j in range(16):
        a = math.tau * j / 16
        b = math.tau * (j + 1) / 16
        beam(
            art,
            at(x + 2.5 * math.cos(a), y + 2.5 * math.sin(a), z + 2.46),
            at(x + 2.5 * math.cos(b), y + 2.5 * math.sin(b), z + 2.46),
            0.2,
            0.14,
            WALL,
        )


def nursery(k, art, flowers, tile):
    petals = [lin(colour) for colour in (0xD03946, 0xFFF6D3, 0xF7B73B, 0xAE5798)]
    # Cultivated terraces avoid the insides of the very tight hairpins.
    for d in range(3410, 6910, 91):
        if 4690 < d < 5060 or any(
            abs(k.s[k.road.index(d + j)]["k"]) > 0.007 for j in range(-24, 25, 4)
        ):
            continue
        side = 1 if d % 3 else -1
        at, h = site(k, d, side * 11)
        glasshouse(art, at, h, -6, 0, 0.74, d % 2 == 1)
        art.box(at(6, 0, -8), (12, 8.7, 8.38), h, WALL)
        for j in range(6):
            y = j * 1.32 - 3.32
            tile(
                flowers,
                (
                    at(0.1, y - 0.55, 0.41),
                    at(11.9, y - 0.55, 0.41),
                    at(11.9, y + 0.55, 0.41),
                    at(0.1, y + 0.55, 0.41),
                ),
                2.8,
                1,
            )
        if d % 2:
            cistern(art, at, -16, 0, 0)
        pine(art, at, 14, 2, -1, 0.99)
    # Stack the hero beds high enough for riders to see the rows in profile.
    for side in (-1, 1):
        at, h = site(k, 4836, side * 5.6)
        for j in range(8):
            z = 0.82 + j * 0.23
            y = side * (0.7 + 1.06 * j)
            art.box(at(0, y, -4), (21, 1.075, z + 4), h, WALL)
            art.box(at(0, y, z), (20.94, 0.87, 0.31), h, lin(0x45612C))
            tile(
                flowers,
                (
                    at(-10.45, y - 0.45, z + 0.32),
                    at(10.45, y - 0.45, z + 0.32),
                    at(10.45, y + 0.45, z + 0.32),
                    at(-10.45, y + 0.45, z + 0.32),
                ),
                6,
                1,
            )
            for n in range(54):
                x = n * 0.39 - 10.35
                top = z + 0.43 + k.rng.random() * 0.16
                for offset in (-0.21, 0.21):
                    centre = y + offset + k.rng.uniform(-0.09, 0.09)
                    c = petals[(j + 1) % 4 if n % 7 else j % 4]
                    sheet(
                        art,
                        (
                            at(x - 0.21, centre, top - 0.23),
                            at(x, centre - 0.14, top),
                            at(x + 0.21, centre, top - 0.23),
                            at(x, centre + 0.14, top + 0.16),
                        ),
                        (c, PALE, c, c),
                    )
            if j % 2:
                for x in range(-10, 11, 4):
                    art.box(at(x, y, z), (0.059, 0.059, 0.83), h, CREAM)
                beam(art, at(-10, y, z + 0.63), at(10, y, z + 0.63), 0.035, 0.028, PALE)
        for j in range(3):
            glasshouse(art, at, h, -11 + j * 12.9, side * 13.86, 2.99, j == 1)
        cistern(art, at, -8, side * 22, 4)
        pine(art, at, 4, side * 22, 3, 1.32)
    at, h = site(k, 4854, 12.4)
    glasshouse(art, at, h, 0, 0, 1.18)
    glasshouse(art, at, h, 13.18, 0, 1.35, True)
    cistern(art, at, 7, -6, 1.42)
    for j in range(3):
        pine(art, at, 18 + j * 3, 9 + j, 1, 1.48 - j * 0.22)
    # Three pairs of letters on the exposed return wall below the wire fence.
    at, h = site(k, 4833, 3.66)
    art.box(at(0, 0.3, -4), (14.2, 0.61, 6.1), h, lin(0x8B887B))
    for j, (part, tint) in enumerate(
        (("PO", 0x146035), ("GG", 0xFFFAEB), ("IO", 0xBB322D))
    ):
        label(
            art,
            at,
            h,
            part,
            (j - 1) * 3.54,
            -0.052,
            0.22,
            2.37,
            3.48,
            tint,
            math.pi * 0.5,
        )
    for j in range(-7, 8, 2):
        art.box(at(j, 0.2, 2.086), (0.063, 0.063, 0.97), h, INK)
    for z in (2.39, 2.72, 3.05):
        beam(art, at(-7, 0.2, z), at(7, 0.2, z), 0.027, 0.022, INK)


def piazza(k, art):
    at, h = site(k, 7180, 4.6)
    art.box(at(5, 13, -22), (50, 26, 22.07), h, lin(0xA69F97))
    for j in range(-18, 31, 4):
        art.box(at(j, 13, 0.074), (0.27, 25.9, 0.024), h, PALE)
    for j in range(1, 25, 4):
        art.box(at(5, j, 0.076), (49.9, 0.28, 0.025), h, PALE)
    for j in (-13, 21):
        art.box(at(j, 10, 0.108), (3.65, 3.65, 0.52), h, WALL)
        art.box(at(j, 10, 0.63), (3.75, 3.75, 0.12), h, TERRA)
        art.tube(at(j, 10, 0.7), 0.29, 0.21, 4.18, INK, WALL, 8)
        for u, v in ((-1, 0), (1, 0.6), (0, -1), (0, 0.93)):
            crown(art, at(j + u, 10 + v, 4.41), 2.9, 2.54, lin(0x688439))
        for side in (-1, 1):
            art.box(at(j + side * 2.63, 10, 0.11), (0.59, 3.67, 0.46), h, PALE)
            art.box(at(j + side * 2.63, 10, 0.57), (0.61, 3.74, 0.11), h, lin(0x9F643F))
    for u in (-14, -3, 11, 23):
        lamp(art, at, h, u, 1.61, 0.14)
    # A weathering-steel rhythm of linked wheels on a stone plinth. Each pair
    # shares its trailing wheel with the following bike.
    at, h = site(k, 7172, 8.96)
    steel = lin(0x994324)
    art.box(at(0, 0, 0.13), (1.32, 5.3, 0.75), h, PALE)
    art.box(at(0, 0, 0.88), (1.41, 5.44, 0.13), h, WHITE)
    label(art, at, h, "POGGIO", -0.675, 0, 0.31, 0.5, 2.96, 0x68412B)
    for j in range(4):
        ring(art, at, 0, 1.79 - j * 1.19, 1.58, 0.565, 0.114, steel)
    for j in range(3):
        v = 1.79 - j * 1.19
        for a, b in (
            ((0, 1.58), (-0.64, 1.58)),
            ((0, 1.58), (-0.38, 2.18)),
            ((-0.38, 2.18), (-0.64, 1.58)),
            ((-0.38, 2.18), (-1, 2.18)),
            ((-0.64, 1.58), (-1, 2.18)),
            ((-1.19, 1.58), (-0.96, 2.39)),
            ((-0.96, 2.39), (-1.22, 2.39)),
            ((-0.27, 2.28), (-0.58, 2.28)),
        ):
            beam(art, at(0, v + a[0], a[1]), at(0, v + b[0], b[1]), 0.11, 0.086, steel)
    # Projecting pharmacy cross and the small letter box by the shops.
    at, h = site(k, 7172, -5.31)
    art.box(at(0, -0.6, 4.16), (0.12, 1.55, 0.12), h, INK)
    for dv, dz in ((1.3, 0.5), (0.5, 1.3)):
        art.box(at(0, 0, 3.6 - dz / 2), (0.21, dv, dz), h, SHUTTER)
        art.box(
            at(-0.13, 0, 3.6 - dz / 2 + 0.065),
            (0.09, dv - 0.13, dz - 0.13),
            h,
            lin(0x4AD067),
        )
    art.box(at(3, -0.75, 0.61), (0.67, 0.42, 1.05), h, lin(0xC13D32))
    art.box(at(3, -0.52, 1.47), (0.51, 0.04, 0.059), h, INK)


def margherita(k, art):
    """Cream stucco, a curved pediment and the lobed window above the timber portal."""
    at, h = site(k, 7184, 15.36)
    plaster = lin(0xEDCA8C)
    timber = lin(0x6F3922)
    art.box(at(9, 0, -0.6), (18, 10.5, 10.88), h, plaster)
    art.roof(at(9, 0, 10.28), 18.09, 10.76, 1.78, h, TERRA)
    art.box(at(0.02, 0, 0.19), (0.84, 10.99, 11.88), h, plaster)
    for y in (-5.12, -4.13, -2.15, 2.15, 4.13, 5.12):
        art.box(at(-0.48, y, 0.16), (0.34, 0.53, 11.86), h, PALE)
        for z in (0.18, 1.32, 6.16, 6.61, 11.32, 11.66):
            art.box(at(-0.57, y, z), (0.42, 0.74, 0.22), h, WHITE)
    for z, dz in (
        (0.23, 0.71),
        (6.36, 0.18),
        (6.72, 0.15),
        (11.83, 0.38),
        (12.31, 0.2),
    ):
        art.box(at(-0.4, 0, z), (0.76, 11.42, dz), h, PALE)
    for i in range(24):

        def pediment(j, offset):
            a = math.pi * j / 24
            return at(
                -0.59,
                (4.59 + offset) * math.cos(a),
                12.46 + (2.92 + offset) * math.sin(a),
            )

        sheet(
            art,
            (at(-0.59, 0, 12.46), pediment(i, 0), pediment(i + 1, 0)),
            (plaster,) * 3,
        )
        for offset in (-0.42, 0):
            beam(art, pediment(i, offset), pediment(i + 1, offset), 0.35, 0.21, WHITE)
    for y in (-5, 5):
        art.tube(at(-0.25, y, 12.46), 0.32, 0.2, 0.94, PALE, WHITE, 8)
        art.tube(at(-0.25, y, 13.4), 0.34, 0.045, 0.57, PALE, WHITE, 8, PALE)
    # Portal, bronze studs and the grille in the lobed opening.
    for j in range(3):
        art.box(at(-0.94 - j * 0.32, 0, 0.12), (0.42, 4.3, 0.55 - 0.17 * j), h, WALL)
    art.box(at(-0.61, 0, 0.68), (0.32, 3.74, 4.56), h, WHITE)
    art.box(at(-0.81, 0, 0.67), (0.16, 3.05, 4.19), h, timber)
    for j in (-1, 1):
        for side in (0, 1):
            art.box(
                at(-0.92, j * 0.76, 1 + side * 1.94),
                (0.12, 1.18, 1.56),
                h,
                lin(0x844A2D),
            )
        art.box(at(-1.01, j * 0.21, 2.31), (0.1, 0.115, 0.23), h, OCHRE)
        art.box(at(-0.73, j * 1.63, 0.61), (0.31, 0.24, 4.5), h, CREAM)
    art.box(at(-0.74, 0, 5.11), (0.47, 4.32, 0.34), h, PALE)
    art.box(at(-0.71, 0, 8.71), (0.27, 1.78, 1.86), h, INK)
    for q in range(4):

        def lobe(i, r, q=q):
            t = q * math.pi * 0.5
            a = t + i * math.pi / 12
            return at(
                -0.86,
                0.87 * math.cos(t) + r * math.cos(a),
                9.64 + 0.87 * math.sin(t) + r * math.sin(a),
            )

        for j in range(-6, 6):
            sheet(art, (lobe(0, 0), lobe(j, 0.87), lobe(j + 1, 0.87)), (INK,) * 3)
            beam(art, lobe(j, 0.91), lobe(j + 1, 0.91), 0.19, 0.18, PALE)
    for j in range(-3, 4):
        span = 1.47 if abs(j) < 3 else 0.84
        beam(
            art,
            at(-0.93, j * 0.35, 9.64 - span),
            at(-0.93, j * 0.35, 9.64 + span),
            0.05,
            0.042,
            METAL,
        )
        beam(
            art,
            at(-0.93, -span, 9.64 + j * 0.35),
            at(-0.93, span, 9.64 + j * 0.35),
            0.05,
            0.042,
            METAL,
        )
    for x in (2, 6, 10, 14):
        art.box(at(x, -5.3, 6.3), (1.51, 0.12, 2.64), h, GLASS)
        art.box(at(x, -5.37, 6.14), (1.87, 0.18, 0.22), h, PALE)


def bend(k, art):
    """Protect the lower road from the two elevated spans of this compressed route."""
    for start, stop in ((8090, 8134), (8210, 8246)):
        for d in (start - 3, stop + 3):
            at, h = site(k, d)
            art.box(at(0, 0, -32), (5.1, 7.59, 31.37), h, WALL)
            art.box(at(0, 0, -2.35), (5.6, 7.69, 1.75), h, PALE)
        for side in (-1, 1):
            railing(k, art, start - 12, stop + 12, side * 3.44, double=True)
            for d in range(start - 2, stop + 2, 4):
                beam(
                    art,
                    k.road.pos(d, side * 3.58, -1.02),
                    k.road.pos(d + 4, side * 3.58, -1.02),
                    0.38,
                    1.54,
                    WALL,
                )
    for start, stop, side in (
        (3312, 4228, 1),
        (4526, 4817, 1),
        (5128, 5728, 1),
        (6112, 6412, 1),
        (7520, 8044, 1),
        (8310, 8530, -1),
        (8750, 9020, 1),
        (9240, 9540, 1),
    ):
        railing(k, art, start, stop, 3.34 * side)
    # Metal studs and a coursed stone cap follow the changing grade.
    for d in range(8300, 8500, 4):
        beam(
            art,
            k.road.pos(d, 3.51, 1.48),
            k.road.pos(d + 4, 3.51, 1.48),
            0.62,
            0.15,
            PALE,
        )
        if d % 12 == 0:
            at, h = site(k, d, 3.19)
            art.box(at(0, 0, 1.06), (0.24, 0.086, 0.2), h, TERRA)
    for d in (8358, 8388, 8412, 8436):
        at, h = site(k, d, 5.57)
        for i in range(8):
            crown(
                art,
                at(i * 0.66 - 2, 0, 1.22 + k.rng.random()),
                1.22,
                1.55,
                lin(0x527137),
            )
            crown(
                art,
                at(i * 0.67 - 2, -1.29, 1.52 + k.rng.random()),
                0.65,
                0.76,
                lin(0xC54A72),
            )
        pine(art, at, 0, 4, -2.4, 0.95)
    chevrons(k, art, 8421, -4.92, -1)
    chevrons(k, art, 8910, 5.15, 1)
    # Flat blue stop marker and timetable in an inset on Via Val d'Olivi.
    at, h = site(k, 8395, -4.14)
    art.box(at(0, -0.5, -6), (6, 2.79, 6.14), h, WALL)
    blue = lin(0x165790)
    art.box(at(0, 0, 0.14), (0.12, 0.12, 3.26), h, blue)
    art.box(at(-0.09, 0, 2.6), (0.13, 1.31, 0.87), h, blue)
    label(art, at, h, "FERMATA", -0.17, 0, 3.11, 0.24, 1.16, 0xFCF6E1)
    art.box(at(-0.17, 0, 2.72), (0.028, 0.99, 0.31), h, WHITE)
    label(art, at, h, "14/5", -0.21, 0, 2.79, 0.26, 0.89, 0x1B4268)
    art.box(at(-0.07, 0, 1.32), (0.15, 0.64, 0.9), h, blue)
    art.box(at(-0.16, 0, 1.37), (0.05, 0.55, 0.8), h, WHITE)
    for i in range(6):
        art.box(at(-0.19, 0, 1.47 + i * 0.11), (0.025, 0.46, 0.042), h, GLASS)
    for d in (8350, 8370, 8401, 8436, 8462):
        at, h = site(k, d, -5.8)
        art.box(at(0, 0, -4), (0.16, 0.16, 11.4), h, METAL)
        beam(art, at(0, 0, 7.2), at(0, 1.5, 7.58), 0.089, 0.082, INK)
        art.box(at(0, 1.51, 7.41), (0.22, 0.69, 0.19), h, PALE)
    # The street wires sag just below the tops of the poles.
    for d, e in ((8350, 8370), (8370, 8401), (8401, 8436), (8436, 8462)):
        a, b = k.road.pos(d, -5.8, 7.32), k.road.pos(e, -5.8, 7.32)
        mid = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, (a[2] + b[2]) * 0.5 - 0.56)
        beam(art, a, mid, 0.033, 0.03, INK)
        beam(art, mid, b, 0.033, 0.03, INK)


def balcony(art, at, h, x, y, z, size, side):
    art.box(at(x, y - side * 0.37, z), (size, 0.82, 0.19), h, PALE)
    art.box(at(x, y - side * 0.74, z + 1.04), (size, 0.074, 0.07), h, INK)
    for j in range(9):
        art.box(
            at(x + size * (j / 8 - 0.5), y - side * 0.74, z + 0.17),
            (0.046, 0.054, 0.89),
            h,
            INK,
        )
    for s in (-1, 1):
        art.box(
            at(x + size * 0.5 * s, y - side * 0.37, z + 1.04),
            (0.071, 0.74, 0.07),
            h,
            INK,
        )
        art.box(
            at(x + size * 0.39 * s, y - side * 0.22, z - 0.31),
            (0.23, 0.54, 0.31),
            h,
            CREAM,
        )


def palazzo(art, at, h, side, rose, levels):
    """Stack narrow iron balconies and pale window hoods above the shops."""
    paint = PINK if rose else CREAM
    height = levels * 3.26 + 3.67
    art.box(at(0, side * 4.11, -6), (10.99, 8.22, height + 6), h, paint)
    art.roof(at(0, side * 4.11, height), 11, 8.33, 1.21, h, TERRA)
    for z in (3.51, height - 0.3, height):
        art.box(at(0, side * 4, z), (11.18, 8.64, 0.24), h, PALE)
    for corner in (-5.18, 5.18):
        art.box(at(corner, -side * 0.08, 0.08), (0.56, 0.24, height - 0.12), h, PALE)
    for j in range(levels):
        z = j * 3.26 + 4.05
        for column in (-1, 0, 1):
            x = column * 3.16
            art.box(at(x, -side * 0.064, z), (1.5, 0.17, 2.39), h, PALE)
            art.box(at(x, -side * 0.163, z + 0.07), (1.24, 0.08, 2.2), h, GLASS)
            for offset in (-1, 1):
                art.box(
                    at(x + offset * 0.93, -side * 0.13, z + 0.14),
                    (0.46, 0.12, 2.14),
                    h,
                    SHUTTER,
                )
            art.box(at(x, -side * 0.21, z + 0.15), (0.055, 0.036, 2.14), h, WHITE)
            art.box(at(x, -side * 0.12, z + 2.34), (1.9, 0.31, 0.16), h, WHITE)
            for s in (-1, 1):
                beam(
                    art,
                    at(x, -side * 0.16, z + 2.8),
                    at(x + s * 0.97, -side * 0.16, z + 2.47),
                    0.19,
                    0.14,
                    PALE,
                )
            if j % 2 == 0 or column == 0:
                balcony(art, at, h, x, 0, z - 0.15, 2.43, side)
        # Glazed returns on the corner, visible from the road.
        for y in (1.95, 4.68, 7):
            art.box(at(-5.55, side * y, z), (0.17, 1.48, 2.28), h, PALE)
            art.box(at(-5.67, side * y, z + 0.09), (0.09, 1.23, 2.07), h, SHUTTER)
        art.box(at(-5.6, side * 4.1, z - 0.26), (0.23, 8.25, 0.14), h, PALE)
    for x in (-3.27, 0, 3.27):
        art.box(at(x, -side * 0.04, 0.16), (2.78, 0.23, 2.88), h, INK)
        art.box(at(x, -side * 0.19, 0.52), (2.54, 0.094, 2.34), h, GLASS)
        for s in (-1, 1):
            art.box(at(x + s * 1.48, -side * 0.19, 0.08), (0.26, 0.27, 3.21), h, PALE)
    for j in range(29):
        x = j * 0.35 - 5.07
        tint = WHITE if j % 2 else SHUTTER if rose else TERRA
        sheet(
            art,
            (
                at(x, 0, 3.33),
                at(x + 0.36, 0, 3.33),
                at(x + 0.36, -side * 1.29, 2.72),
                at(x, -side * 1.29, 2.72),
            ),
            (tint,) * 4,
        )
        art.box(at(x + 0.18, -side * 1.29, 2.46), (0.35, 0.055, 0.27), h, tint)


def finish(k, art):
    for d in range(11330, 11574, 19):
        a = k.road.pos(d, 7.21, 11.32)
        b = k.road.pos(d, -7.21, 11.32)
        c = k.road.pos(d, 0, 10.66)
        beam(art, a, c, 0.028, 0.044, INK)
        beam(art, b, c, 0.028, 0.044, INK)
        at, h = site(k, d)
        art.box(at(0, 0, 10.42), (0.54, 0.5, 0.24), h, INK)
    # Recessed legs leave the race line clear. Coordinates share the clock's datum.
    at, h = site(k, 11458)
    for side in (-1, 1):
        art.box(at(0, side * 5.48, 0.05), (1.24, 1.24, 6.76), h, NAVY)
        for z in (0.59, 0.89, 3.31, 3.53):
            art.box(at(-0.635, side * 5.48, z), (0.073, 1.14, 0.11), h, GOLD)
        for j in range(3):
            art.box(
                at(-0.655, side * 5.48, 4.46 + j * 0.67),
                (0.087, 0.95, 0.46),
                h,
                (SHUTTER, WHITE, TERRA)[j],
            )
    art.box(at(0, 0, 4.93), (1.53, 9.96, 1.91), h, WHITE)
    art.box(at(-0.78, 0, 6.33), (0.09, 9.9, 0.51), h, INK)
    sheet(
        art,
        (
            at(-0.768, -4.96, 4.93),
            at(0.768, -4.96, 4.93),
            at(0.768, 4.96, 4.93),
            at(-0.768, 4.96, 4.93),
        ),
        (INK,) * 4,
    )
    label(art, at, h, "ARRIVO    •    VIA ROMA", -0.86, 0, 6.46, 0.47, 8.96, 0xFEF1D4)
    label(art, at, h, "SANREMO", -0.85, 0, 5.15, 1.52, 8.58, 0x00573E)
    art.box(at(0, -3.42, 4.11), (1.57, 2.94, 0.92), h, INK)
    for offset, tint in ((-0.24, INK), (0, WHITE), (0.24, INK)):
        art.box(at(offset, 0, 0.078), (0.234, 8.4, 0.015), h, tint)
    for dist in (25, 50, 75, 100, 150):
        for side in (-1, 1):
            at, h = site(k, 11458 - dist, side * 4.79)
            art.box(at(0, 0, 0.13), (0.12, 0.13, 3.72), h, METAL)
            art.box(
                at(-0.13, 0, 2.75), (0.16, 1.28, 1.1), h, GOLD if dist <= 50 else NAVY
            )
            label(
                art,
                at,
                h,
                str(dist),
                -0.24,
                0,
                3,
                0.86,
                1.15,
                0x122841 if dist <= 50 else 0xFFF7E5,
            )
    for side in (-1, 1):
        for d in range(11258, 11542, 4):
            a = k.road.pos(d, side * 4.39, 0.13)
            b = k.road.pos(d + 4, side * 4.39, 0.13)
            c = k.road.pos(d + 4, side * 4.82, 1.12)
            e = k.road.pos(d, side * 4.82, 1.12)
            tint = (GOLD, WHITE, NAVY, WHITE)[(d // 12) % 4]
            sheet(art, (a, b, c, e), (tint,) * 4)
            beam(art, e, c, 0.054, 0.082, INK)
            if d % 12 == 2:
                at, h = site(k, d + 2, side * 4.42)
                # Keep the board text parallel to its slope.
                forward = (side * math.cos(h), side * math.sin(h), 0)
                up = (-0.43 * side * math.sin(h), 0.43 * side * math.cos(h), 1)
                words(
                    art,
                    "VIA ROMA",
                    at(0, side * 0.071, 0.38),
                    forward,
                    up,
                    0.56,
                    3.48,
                    0xFCF3D2 if tint == NAVY else 0x094C40,
                )
