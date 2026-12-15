"""Ocean Drive after rain, with Lummus Park and the Atlantic on the left."""

import math
from itertools import pairwise

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin


def heading(distance):
    # scene-bend.ts counts clockwise, while Blender counts anticlockwise from +X.
    return -math.radians(5) * math.sin(distance / 250) * math.cos(distance / (2.7 * 250) + 1)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 4.4
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (s["level"] - mean) * 0.00055 if 0 <= d < length else 0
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
    return rows, stages, length, mean, 0.055


def pavement(r, st, length, col, bc):
    b = bc.Builder("OceanDrive", "terrain")
    # The OceanDrive mesh group also carries the road on South Beach.
    # Provide continuous UVs through bends for both the assembler and grit.
    b.colours = []
    b.uvs = []
    for i, p in enumerate(r.s[:-1]):
        bands = [
            (-18, -6, 0.17, 0x51435B),
            (-6, -5.8, 0.17, 0xB08040),
            (-5.8, 5.8, 0, 0x282730),
            (5.8, 6.0, 0.15, 0x9FA1AD),
            (3.77, 5.63, 0.006, 0x215158),
            (3.63, 3.75, 0.008, 0xA0999D),
            (5.64, 5.75, 0.008, 0x899CA4),
            (6, 15, 0.15, 0x34354E),
            (-0.14, -0.05, 0.016, 0xCD9859),
            (0.05, 0.14, 0.016, 0xCD9859),
            (-4.64, -4.51, 0.014, 0xB4B3C2),
        ]
        if 1 <= i % 48 <= 2:
            for j in range(-5, 6):
                bands.append((j - 0.24, j + 0.24, 0.023, 0xC8BFD3))
        start, end = p["d"], r.s[i + 1]["d"]
        for a, e, z, t in bands:
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(t)] * 4)
            b.uvs.extend(((a, start), (a, end), (e, end), (e, start)))
        for edge, level in ((-5.8, 0.17), (5.8, 0.15)):
            b.quad(r.at(i, edge, 0), r.at(i + 1, edge, 0), r.at(i + 1, edge, level), r.at(i, edge, level))
            b.colours.extend([lin(0x685061)] * 4)
            b.uvs.extend(((0, start), (0, end), (level, end), (level, start)))
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Oceanfront land", "terrain")
    b.colours = []
    sea = bc.Builder("AtlanticSurf", "terrain")
    sea.colours = []
    for i in range(0, len(r.s) - 4, 4):
        for a, e, y, shade in (
            (-530, -6, -0.11, 0x352944),
            (6, 15, 0.10, 0x415047),
            (15, 25, -0.38, 0x65586B),
            (25, 52, -0.73, 0x9B8490),
        ):
            b.quad(r.at(i, a, y), r.at(i + 4, a, y), r.at(i + 4, e, y), r.at(i, e, y))
            b.colours.extend([lin(shade)] * 4)
        for a, e, c in ((51, 58, 0x63768F), (58, 83, 0x283A58), (83, 240, 0x20334F), (240, 2800, 0x17223C)):
            sea.quad(r.at(i, a, -0.80), r.at(i + 4, a, -0.80), r.at(i + 4, e, -0.80), r.at(i, e, -0.80))
            sea.colours.extend([lin(c)] * 4)

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.12

    b.build(col)
    sea.build(col)
    return None, height


def panel(mesh, at, u, v, z, w, h, tile, angle=0):
    dx = math.cos(angle) * w / 2
    dy = math.sin(angle) * w / 2
    a, b = tile % 2 * 0.5, (1 - tile // 2) * 0.5
    picture(
        mesh,
        (at(u - dx, v - dy, z), at(u + dx, v + dy, z), at(u + dx, v + dy, z + h), at(u - dx, v - dy, z + h)),
        ((a + 0.007, b + 0.007), (a + 0.493, b + 0.007), (a + 0.493, b + 0.493), (a + 0.007, b + 0.493)),
    )


def car(art, a, h, colour):
    chrome = lin(0xB9C1CF)
    dark = lin(0x211D30)
    old = None
    for u, width, top in (
        (-2.53, 0.65, 0.84),
        (-2.32, 0.89, 1.14),
        (-1.60, 0.96, 1.05),
        (-0.6, 0.99, 1.02),
        (1.08, 0.96, 1.05),
        (1.96, 0.9, 0.93),
        (2.43, 0.69, 0.82),
    ):
        loop = [
            a(u, -width * 0.83, 0.43),
            a(u, -width, 0.64),
            a(u, -width, top - 0.12),
            a(u, -width * 0.83, top),
            a(u, width * 0.83, top),
            a(u, width, top - 0.12),
            a(u, width, 0.64),
            a(u, width * 0.83, 0.43),
        ]
        if old:
            for j in range(8):
                q = (j + 1) % 8
                shade = colour if j in (2, 3, 4) else tuple(x * 0.74 for x in colour[:3]) + (1,)
                art.face((old[j], loop[j], loop[q], old[q]), (shade,) * 4)
        else:
            art.face(tuple(loop), (colour,) * 8)
        old = loop
    art.face(tuple(reversed(old)), (colour,) * 8)
    art.box(a(-0.23, 0, 0.98), (1.55, 1.55, 0.11), h, dark)
    for u in (-0.74, 0.17):
        art.box(a(u, 0, 1.07), (0.20, 1.39, 0.38), h, lin(0xB6ACAA))
    glass = lin(0x7296A9)
    art.face(
        (a(0.86, -0.82, 1.03), a(0.86, 0.82, 1.03), a(0.60, 0.76, 1.62), a(0.60, -0.76, 1.62)), (glass,) * 4
    )
    for v in (-0.82, 0.82):
        beam(art, a(0.86, v, 1.04), a(0.60, v * 0.92, 1.64), 0.052, 0.047, chrome)
    beam(art, a(0.60, -0.77, 1.63), a(0.60, 0.77, 1.63), 0.052, 0.065, chrome)
    for side in (-1, 1):
        art.box(a(0, side * 0.965, 0.69), (4.35, 0.04, 0.073), h, chrome)
        for u in (-1.46, 1.39):
            for r, v, tint in ((0.407, 0.978, dark), (0.314, 0.986, lin(0xBFB8BD)), (0.206, 0.989, chrome)):
                for j in range(12):
                    lo = j * math.tau / 12
                    hi = (j + 1) * math.tau / 12
                    # Face the lens on either side. The tyre has a
                    # tread as well as a white sidewall, right down
                    # to the asphalt at the bottom of the circle.
                    if side > 0:
                        lo, hi = hi, lo
                    p = a(u + r * math.cos(lo), side * v, 0.407 + r * math.sin(lo))
                    q = a(u + r * math.cos(hi), side * v, 0.407 + r * math.sin(hi))
                    colours = (tint,) * 3
                    if tint == chrome:
                        # A narrow chrome glint, dark enamel recess
                        # and raised centre catch distinct bands of light.
                        edge = lin(0x6494B6 if j % 3 == 0 else 0x313949)
                        colours = (lin(0xE2E1D7), edge, edge)
                    art.face((a(u, side * v, 0.407), p, q), colours)
                    if tint == dark:
                        art.face(
                            (
                                q,
                                p,
                                a(u + r * math.cos(lo), side * (v - 0.228), 0.407 + r * math.sin(lo)),
                                a(u + r * math.cos(hi), side * (v - 0.228), 0.407 + r * math.sin(hi)),
                            ),
                            (tint,) * 4,
                        )
        art.box(a(-2.46, side * 0.65, 0.79), (0.07, 0.28, 0.16), h, lin(0xFA3862))
        art.box(a(2.41, side * 0.62, 0.78), (0.07, 0.31, 0.18), h, lin(0xE7CDA6))
    for u in (-2.49, 2.48):
        art.box(a(u, 0, 0.48), (0.12, 1.84, 0.12), h, chrome)


def lifeguard(art, tubes, k, d):
    a, h = site(k, d, 28)
    mint = lin(0x489FA0)
    pink = lin(0xC85882)
    yellow = lin(0xDBAA4A)
    for u in (-2.3, 2.3):
        for v in (-1.6, 1.6):
            art.box(a(u, v, -1), (0.22, 0.23, 3.45), h, pink)
    art.box(a(0, 0, 2.38), (6.6, 5.5, 0.25), h, mint)
    art.box(a(0, 0.25, 2.62), (4.8, 3.0, 2.47), h, pink)
    art.box(a(0, -1.27, 3.48), (4.45, 0.12, 1.05), h, lin(0x394D63))
    art.roof(a(0, 0, 5.22), 6.5, 4.85, 1.17, h, yellow)
    for j in range(8):
        art.box(a(-2.8, -2.7 - j * 0.32, 2.4 - j * 0.43), (1.05, 0.38, 0.12), h, mint)
    for u in (-3, -1.5, 0, 1.5, 3):
        art.box(a(u, -2.44, 2.56), (0.10, 0.1, 0.87), h, yellow)
    art.box(a(0, -2.44, 3.4), (6.25, 0.13, 0.09), h, yellow)


# The street is on the left of these buildings. Face the lettering towards
# it, with local +X reading left to right and negative Y towards the kerb.
def frontage(k, d, offset=14.2, angle=0):
    base, h = site(k, d, -offset)
    turn = math.pi + angle
    c, s = math.cos(turn), math.sin(turn)

    def at(x, y, z=0):
        return base(x * c - y * s, y * c + x * s, z)

    return at, h + turn


def inscription(tubes, a, h, x, y, z, label, size, width, tint, lean=0):
    right = (math.cos(h), math.sin(h), 0)
    up = (lean * right[0], lean * right[1], 1)
    words(tubes, label, a(x, y, z), right, up, size, width, tint)


def glazing(facades, a, x, y, bottom, width, height, cut):
    # Sample lit interiors, not the full building or its sign, from the
    # existing four-panel Deco atlas. UVs use fractions of the whole image.
    u, v, r, t = cut
    left, right = x - width / 2, x + width / 2
    picture(
        facades,
        (a(left, y, bottom), a(right, y, bottom), a(right, y, bottom + height), a(left, y, bottom + height)),
        ((u, v), (r, v), (r, t), (u, t)),
    )


def contour(span, radius, reach):
    # Two quadrant returns and a longer straight between them.
    path = []
    for side in (-1, 1):
        for j in range(7):
            angle = math.pi * (6 - j if side < 0 else j) / 12
            path.append(
                (
                    side * (span - radius + (radius + reach) * math.sin(angle)),
                    radius - (radius + reach) * math.cos(angle),
                )
            )
    return path


def band(art, a, span, radius, reach, z, height, foot, head, soffit=False):
    lo, hi = lin(foot), lin(head)
    rim = contour(span, radius, reach)
    for u, v in pairwise(rim):
        art.face((a(*u, z), a(*v, z), a(*v, z + height), a(*u, z + height)), (lo, lo, hi, hi))
        if soffit:
            for level, tint in ((z, lo), (z + height, hi)):
                # Return to the centre line to close the underside and top
                # of brows even where the windows wrap around the corner.
                art.face((a(*v, level), a(*u, level), a(0, radius + 2, level)), (tint,) * 3)


def corner(art, tubes, facades, a, h, cafe):
    span = 11.4
    radius = 3.3 if cafe else 1.95
    wall, light = (0x548378, 0xA4FDD9) if cafe else (0x3461A2, 0x8CE4FF)
    line = 0x33F59C if cafe else 0x13ADFF
    wash = 0x2AA47F if cafe else 0x2359E3
    art.box(a(0, 7.4, 0), (2 * span, 8.2, 11.9), h, lin(wall))
    art.box(a(0, 2.1, 3.54), (2 * (span - radius), 4, 8.37), h, lin(wall))
    # A warm recessed lobby with a row of lit rooms behind the porch.
    art.box(a(0, 2.65, 0.14), (19, 1.22, 3.5), h, lin(0x805D60))
    for x in (-7.2, -2.4, 2.4, 7.2):
        glazing(facades, a, x, 2, 0.23, 4.73, 3.21, (0.034, 0.506, 0.172, 0.595))
    for x in (-9.1, -6.2, -3.3, 3.3, 6.2, 9.1):
        art.tube(a(x, 0.16, 0.14), 0.19, 0.18, 3.38, lin(wall), lin(light), 12)
        for j in (-1, 0, 1):
            art.box(a(x + j * 0.087, -0.018, 0.29), (0.037, 0.048, 3.14), h, lin(light))
        tubes.tube(a(x, -0.09, 2.45), 0.089, 0.088, 0.58, lin(0xF88A45), lin(0xFFF3BA), 7)
    for x in (-1.23, 1.23):
        art.box(a(x, -0.03, 0.13), (0.18, 0.23, 3.62), h, lin(0xE2C796))
    if cafe:
        glazing(facades, a, 0, -0.06, 0.22, 2.31, 2.91, (0.194, 0.51, 0.294, 0.595))
    band(art, a, span, radius, 0, 3.42, 8.5, wall, light)
    for floor, z in enumerate((3.48, 6.92, 10.36)):
        band(art, a, span, radius, 0, z + 0.35, 1.09 if floor == 2 else 0.72, wall, light)
        band(art, a, span, radius, 0.77, z, 0.36, wash, light, True)
        band(tubes, a, span, radius, 0.79, z + 0.2, 0.088, line, line)
        band(tubes, a, span, radius, 0.79, z + 0.101, 0.026, 0xFFE79A if floor == 0 else line, light)
        if floor == 2:
            continue
        # Steel corner windows carry the straight divisions into the curve.
        for sign in (-1, 1):
            x = sign * 5.32
            width = 5.16 if cafe else 6.76
            glazing(
                facades,
                a,
                x,
                -0.042,
                z + 1.08,
                width,
                2.34,
                (0.042, 0.68, 0.168, 0.751) if floor == 0 else (0.044, 0.791, 0.167, 0.866),
            )
            for j in range(-2, 3):
                art.box(a(x + width * j / 4, -0.073, z + 1.08), (0.066, 0.081, 2.33), h, lin(0x9AAFC0))
            for dy in (1.6, 2.81):
                art.box(a(x, -0.083, z + dy), (width, 0.11, 0.045), h, lin(0xAABFC8))
            for j in range(8):

                def edge(u, dz, sign=sign, z=z):
                    t = math.pi * u / 16
                    return a(
                        sign * (span - radius + (radius + 0.05) * math.sin(t)),
                        radius - (radius + 0.05) * math.cos(t),
                        z + dz,
                    )

                shade = lin((0x2C4F67, 0x294354, 0xB5825F, 0x526384)[(j + floor) % 4])
                art.face(
                    (edge(j, 1.06), edge(j + 1, 1.06), edge(j + 1, 3.38), edge(j, 3.38)),
                    (shade, shade, lin(0x26435E), lin(0x263050)),
                )
                beam(art, edge(j, 1.07), edge(j, 3.38), 0.074, 0.084, lin(light))
                for dz in (1.62, 2.23, 2.84):
                    beam(art, edge(j, dz), edge(j + 1, dz), 0.059, 0.043, lin(0xB5D7D5))
    band(art, a, span, radius, 0.1, 11.7, 0.34, wall, wash, True)
    for dz in (11.52, 11.96):
        band(tubes, a, span, radius, 0.22, dz, 0.079, line, line)


def colony(art, tubes, facades, k):
    # The projecting T has its own angled face. Its horizontal word is
    # mounted on a deep marquee rather than painted onto a window.
    a, h = frontage(k, 100, 14.2, 0.17)
    corner(art, tubes, facades, a, h, False)

    # The side of the building is in view across a narrow alley.
    def side_room(x, y, z):
        return a(11.425 - y, x, z)

    for x in (4.99, 8.41):
        for z in (4.5, 7.68):
            glazing(facades, side_room, x, 0, z, 2.34, 1.83, (0.344, 0.68, 0.459, 0.746))
            art.box(a(11.487, x, z - 0.18), (0.246, 2.73, 0.186), h, lin(0x3264A2))
    for z in (3.39, 6.64, 9.95):
        tubes.box(a(11.489, 6.67, z), (0.067, 6.76, 0.066), h, lin(0x377FE6))

    for span, z in ((3.8, 11.82), (2.87, 12.21), (1.93, 12.56)):
        art.box(a(0, 0.04, z), (2 * span, 2.25, 0.46), h, lin(0x3C77CD))
        tubes.box(a(0, -1.12, z + 0.33), (2 * span, 0.056, 0.055), h, lin(0x4FCAFF))
    art.box(a(0, -1.1, 3.5), (2.9, 2.86, 9.93), h, lin(0x173579))
    for side in (-1, 1):
        art.box(a(1.49 * side, -1.16, 4.22), (0.24, 1.78, 8.64), h, lin(0x56A9F9))
        tubes.box(a(1.25 * side, -2.55, 4.1), (0.061, 0.053, 9.19), h, lin(0x12A8FF))
    tubes.box(a(0, -2.55, 13.24), (2.53, 0.061, 0.071), h, lin(0x15ADFF))
    for j, ch in enumerate("COLONY"):
        base = 11.94 - j * 1.43
        inscription(tubes, a, h, 0, -2.6, base - 0.07, ch, 1.71, 1.82, 0x154BE0)
        inscription(tubes, a, h, 0, -2.63, base, ch, 1.57, 1.7, 0x7DDFFF)
    art.box(a(0, -1.49, 3.12), (8.14, 3.54, 1.49), h, lin(0x163670))
    for dz in (3.15, 4.48):
        tubes.box(a(0, -3.29, dz), (8.12, 0.075, 0.065), h, lin(0x1AAFFF))
    inscription(tubes, a, h, 0, -3.34, 3.36, "H O T E L", 1.37, 7.41, 0x8BDFFF)
    for j in range(13):
        tubes.tube(
            a((j - 6) * 0.58, -2.99, 3.062), 0.055, 0.077, 0.087, lin(0xFFBB78), lin(0xFFE2C8), 6, lin(0xFFDC81)
        )


def carlyle(art, tubes, facades, k):
    a, h = frontage(k, 1460, 14.45, 0.17)
    corner(art, tubes, facades, a, h, True)
    # The central flute continues up past its neighbours. Fins are pierced
    # by a warm ribbon before they meet the gold-lit entrance canopy.
    for j in (-1, 0, 1):
        x = j * 0.83
        height = 9.2 if j == 0 else 8.6
        art.box(a(x, -0.48, 4.27), (0.71, 1.71, height), h, lin(0xAEDDC2))
        for u in (-0.18, 0, 0.18):
            tubes.box(a(x + u, -1.36, 4.31), (0.055, 0.061, height - 0.07), h, lin(0x41DCA3))
    for side in (-1, 1):
        for i in range(2):
            for j in range(8):
                art.box(
                    a(side * (1.59 + i * 0.37), -1.22, 4.48 + j * 0.84),
                    (0.34, 0.21, 0.78),
                    h,
                    lin((0x538A84, 0x90C3B5, 0x537E8E)[(i + j) % 3]),
                )
    art.box(a(0, -1.1, 3.07), (9.58, 2.87, 1.39), h, lin(0x375366))
    inscription(tubes, a, h, -0.08, -2.59, 3.3, "The Carlyle", 1.5, 8.94, 0xFF77BD, 0.19)
    tubes.box(a(0, -2.6, 3.12), (9.46, 0.08, 0.093), h, lin(0xFFBC6B))
    tubes.box(a(0, -2.6, 4.4), (9.46, 0.08, 0.056), h, lin(0xF34087))


def cafe_table(art, tubes, guests, k, d, off, cloth, occupied):
    a, h = frontage(k, d, off)
    shaft = lin(0x6B5458)
    floor = 0.193
    art.tube(a(0, 0, floor), 0.13, 0.081, 2.86, shaft, lin(0xD1A583), 8)
    art.tube(a(0, 0, 2.99), 0.08, 0.025, 0.23, shaft, lin(0xD1A583), 8)
    for j in range(10):

        def rim(i, z):
            return a(1.72 * math.cos(math.tau * i / 10), 1.72 * math.sin(math.tau * i / 10), z)

        light = lin(cloth[j % 2])
        art.face((rim(j, 2.55), rim(j + 1, 2.55), a(0, 0, 3.13)), (light, light, lin(0xFFE1A5)))
        art.face((rim(j, 2.43), rim(j + 1, 2.43), rim(j + 1, 2.55), rim(j, 2.55)), (light,) * 4)
        beam(art, rim(j, 2.54), a(0, 0, 3.114), 0.029, 0.031, shaft)
        tubes.tube(rim(j, 2.394), 0.033, 0.033, 0.045, lin(0xFFB961), lin(0xFFE7AB), 5)
    if occupied:
        # The existing atlas also includes an umbrella above the diners.
        # Use just the seats, so a camera circulating past sees one canopy.
        picture(
            guests,
            (a(-1.68, -0.17, floor), a(1.68, -0.17, floor), a(1.68, -0.17, 1.86), a(-1.68, -0.17, 1.86)),
            ((0.002, 0.005), (0.496, 0.005), (0.496, 0.237), (0.002, 0.237)),
        )
        return
    art.tube(a(0, 0, 0.93), 0.71, 0.72, 0.05, lin(0x70585A), lin(0xFFCE84), 14, lin(0xD99C6E))
    for side in (-1, 1):
        x = side * 0.98
        art.box(a(x, 0, 0.56), (0.45, 0.50, 0.062), h, lin(0xAB6D4B))
        for sign in (-1, 1):
            for t in (-1, 1):
                leg = x + t * 0.20
                art.box(a(leg, sign * 0.22, floor), (0.047, 0.049, 0.4 if t != side else 1.01), h, shaft)
        for z in (0.85, 1.04, 1.17):
            art.box(a(x + side * 0.20, 0, z), (0.054, 0.47, 0.061), h, lin(0xCE8256))
        art.tube(a(side * 0.49, 0, 0.98), 0.14, 0.15, 0.025, lin(0xDDDBD0), lin(0xF4DEB3), 9, lin(0xFBDFC6))
        tubes.tube(a(side * 0.29, -0.17, 0.98), 0.047, 0.06, 0.21, lin(0xDE701F), lin(0xFFD361), 7)
        art.tube(a(side * 0.31, -0.17, 1.17), 0.039, 0.046, 0.065, lin(0x7FAA55), lin(0xBED878), 7)
    tubes.tube(a(-0.08, -0.21, 1.05), 0.134, 0.081, 0.17, lin(0xF9A84F), lin(0xFFE498), 8)


def terrasse(art, tubes, guests, k, center, palette):
    a, h = frontage(k, center, 10.36)
    # Staggered thin brick pavers, inset planters and short polished rails
    # leave a continuous pedestrian strip between the tables and the kerb.
    for x in range(-23, 23):
        for j in range(4):
            art.box(
                a(x * 0.56 + j % 2 * 0.28, -3.97 + 0.32 * j, 0.164),
                (0.548, 0.303, 0.017),
                h,
                lin((0x8D5260, 0x77495C, 0x945962)[(x + 2 * j) % 3]),
            )
    for side in (-1, 1):
        for j in range(2):
            x = side * (4.95 + j * 4.21)
            cafe_table(art, tubes, guests, k, center - x, 10.50, palette[j], (side, j) not in ((1, 0), (-1, 1)))
            art.box(a(x, -2.1, 0.158), (3.78, 0.39, 0.44), h, lin(0x5D344A))
            for i in range(11):
                p = a(x - 1.65 + i * 0.33, -2.08, 0.57)
                art.tube(
                    p,
                    0.154,
                    0.213,
                    0.28 + 0.094 * math.cos(i * 1.3),
                    lin(0x1D4143),
                    lin((0x5A9962, 0x348864)[i % 2]),
                    7,
                    lin(0x62916D),
                )
            tubes.box(a(x, -2.32, 0.49), (3.66, 0.05, 0.052), h, lin(0xE7A54D))
        for x in (1.85, 2.75):
            art.tube(a(side * x, -1.4, 0.14), 0.064, 0.049, 0.91, shaft := lin(0x9B918C), shaft, 7)
        art.box(a(side * 2.3, -1.4, 1.02), (0.98, 0.097, 0.059), h, lin(0xD5C1AC))


def marquees(art, tubes, facades, k, d, colour, letter, wall, sign):
    # Neighbouring storefronts with a cooler shadow between the signs.
    a, h = frontage(k, d, 14.2)
    art.box(a(0, 5.4, -0.1), (23.7, 10.8, 12.5), h, lin(wall))
    for x in (-8.9, -3.05, 3.05, 8.9):
        glazing(facades, a, x, -0.058, 0.2, 5.54, 2.99, (0.042, 0.506, 0.169, 0.6))
        for z in (4.06, 7.21, 10.36):
            glazing(facades, a, x, -0.044, z, 4.9, 1.6, (0.064, 0.68, 0.165, 0.748))
        for j in (-1, 1):
            art.box(a(x + j * 2.69, -0.25, 0.18), (0.17, 0.58, 12.22), h, lin(wall))
    for z in (3.2, 6.34, 9.52, 12.29):
        art.box(a(0, -0.44, z), (24.62, 1.43, 0.36), h, lin(wall))
        tubes.box(a(0, -1.17, z + 0.103), (24.62, 0.074, 0.107), h, lin(colour))
    art.box(a(0, -0.8, 3.44), (17, 1.29, 1.76), h, lin(0x382A43))
    inscription(tubes, a, h, 0, -1.51, 3.71, sign, 1.81, 16.36, letter, 0.21)
    for x in (-10.57, 10.57):
        tubes.box(a(x, -1.28, 4.03), (0.13, 0.11, 7.84), h, lin(colour))
    for side in (-1, 1):
        x = side * 3.92
        for j in range(3):
            art.box(a(x, -1.13 - j * 0.38, 2.92 - 0.17 * j), (7.39, 0.4, 0.19), h, lin(colour))
        tubes.box(a(x, -1.94, 2.49), (7.4, 0.18, 0.097), h, lin(letter))


def festoon(art, tubes, k, d, offset, tint):
    # The bulbs wind around a real trunk, with a slim shaft and a fan of
    # long separated leaflets which catch the hotel colour at their base.
    a, _ = site(k, d, offset)
    trunk = lin(0x4A3948)
    art.tube(a(0, 0, 0), 0.24, 0.135, 6.86, trunk, lin(0x836C74), 8)
    art.tube(a(0, 0, 6.83), 0.19, 0.14, 1.07, lin(0x285746), lin(0x4E856D), 9)
    if tint:
        for i in range(72):
            theta = i * 0.86
            tubes.tube(
                a(0.206 * math.cos(theta), 0.206 * math.sin(theta), 1 + 0.069 * i),
                0.045,
                0.041,
                0.075,
                lin(tint),
                lin(0xFFEAA0),
                5,
            )
    for j in range(13):
        theta = j * 2.4
        dx, dy = math.cos(theta), math.sin(theta)
        scale = 2.71 + j % 5 * 0.29

        def leaf(u, v, z, dx=dx, dy=dy, j=j, scale=scale):
            return a(
                dx * u * scale + dy * v,
                dy * u * scale - dx * v,
                7.69 + (1.57 + j % 4 * 0.42) * math.sin(u * 2.65) - 1.71 * u + z,
            )

        tip = lin((0x224849, 0x153445, 0x2E625D)[j % 3])
        root = lin(0x539E7C if tint else 0x406051)
        for i in range(11):
            s = i / 11
            width = 0.22 + 0.28 * math.sin(math.pi * s)
            for side in (-1, 1):
                art.face(
                    (
                        leaf(s, 0, 0),
                        leaf(s + 0.094, 0, 0),
                        leaf(s + 0.116, width * side * 0.85, -0.36),
                        leaf(s + 0.063, width * side, -0.27),
                    ),
                    (root, root, tip, tip),
                )


def wet_patch(wet, k, d, tint):
    # Lay separate broken falls of light along the kerb, tapering into
    # much darker gaps in the middle of the road. Conform to the road
    # samples so highlights do not float above grade changes.
    rng = k.rng
    for j in range(26):
        x = d + rng.uniform(-11.6, 9.5)
        y = rng.uniform(-5.45, 1.63) if j > 9 else rng.uniform(-5.43, -3.22)
        reach = rng.uniform(2.91, 10.87)
        width = min(5.85 + y, rng.uniform(0.073, 0.38) if j % 4 else rng.uniform(0.48, 1.21))
        sway = rng.uniform(-0.101, 0.12)

        def patch(u, v, x=x, y=y, reach=reach, width=width, sway=sway):
            return k.road.pos(x - u * reach, y - v * width + u * sway, 0.019)

        colour = lin(tint if j % 7 else 0xFFAE5E)
        strength = rng.uniform(0.69, 1.32) if y < -2 else rng.uniform(0.21, 0.58)
        head = tuple(t * strength for t in colour[:3]) + (1,)
        dark = tuple(t * 0.14 for t in head[:3]) + (1,)
        picture(wet, (patch(0, 0), patch(1, 0), patch(1, 1), patch(0, 1)), ((0, 0), (1, 0), (1, 1), (0, 1)))
        wet.colours[-4:] = (head, dark, dark, head)


def avenue(art, tubes, facades, guests, k):
    colony(art, tubes, facades, k)
    terrasse(art, tubes, guests, k, 100, ((0xEDE3CF, 0xDBCBAF), (0xDFCDB6, 0xCCB88E)))
    marquees(art, tubes, facades, k, 124, 0xFF264B, 0xFFF0D9, 0xBA3958, "BOULEVARD")
    for d in (82, 116, 137):
        festoon(art, tubes, k, d, -7.57, 0xFFB658)
    carlyle(art, tubes, facades, k)
    marquees(art, tubes, facades, k, 1436, 0xF79A46, 0xFFF0B5, 0x845365, "P A L M S")
    terrasse(art, tubes, guests, k, 1460, ((0xFE9E2D, 0xE6701F), (0x2973A9, 0x5AA7BD)))
    marquees(art, tubes, facades, k, 1485, 0x5BBBE1, 0xFFE4BD, 0x477189, "T H E   T I D E S")
    for d in (1441, 1474, 1496):
        festoon(art, tubes, k, d, -7.75, 0xAFDBF1)


def street_block(art, tubes, facades, blades, guests, k, d, index):
    a, h = frontage(k, d, 13.1)
    variant = index % 5
    trim = (0xCB4248, 0xBD639D, 0x4F97BC, 0x43CCA4, 0xCD7949)[variant]
    stucco = (0x985874, 0x725A81, 0x3B567E, 0x528891, 0xA17573)[variant]
    height = (12.5, 14, 11.25, 11.7, 13.33)[variant]
    art.box(a(0, 5.14, -0.1), (25.07, 10.42, height + 0.1), h, lin(stucco))
    # Use neutral window bays to connect the named landmarks. The atlas
    # reads from left to right on this side of the road.
    if variant == 3:
        panel(facades, a, 0, -0.11, 0.14, 24.97, height, 3)
    else:
        cut = (0.527, 0.507, 0.665, 0.883) if index % 2 else (0.032, 0.507, 0.166, 0.91)
        for x in (-9.18, -3.059, 3.059, 9.18):
            glazing(facades, a, x, -0.092, 0.15, 5.81, height * 0.894, cut)
    for z in (height * 0.34, height * 0.63, height * 0.93):
        art.box(a(0, -0.32, z - 0.14), (25.16, 0.88, 0.24), h, lin(stucco))
        tubes.box(a(0, -0.794, z), (25.16, 0.058, 0.069), h, lin(trim))
    if variant in (1, 3):
        panel(blades, a, 5.15, -1.61, height * 0.34, 1.63, height * 0.61, 3, math.pi / 2)
        art.box(a(5.12, -0.78, height * 0.34), (0.12, 1.36, height * 0.65), h, lin(0x263445))
    if variant in (0, 2):
        for j in range(2):
            art.box(a(0, 0.93, height + j * 0.74), (8 - j * 3, 2.79, 0.77), h, lin(stucco))
            tubes.box(a(0, -0.59, height + j * 0.74 + 0.66), (8 - j * 3, 0.07, 0.068), h, lin(trim))
    if index % 3:
        panel(guests, a, 2.94, -3.17, 0.179, 4.98, 3.21, 2)
    return trim


def show_cars(art, tubes, facades, k):
    # The hotel opens towards the kerb. The cruiser passes in the
    # running lane, with the parked classic well clear of its path.
    marquees(art, tubes, facades, k, 2903, 0x23D273, 0x79FFB6, 0xAD8451, "A V A L O N")
    a, h = site(k, 2890.64, -8.43)
    car(art, lambda x, y, z: a(x, y, z + 0.174), h, lin(0xFFC73F))
    cream = lin(0xFFEBBC)
    for side in (-1, 1):
        art.box(a(-1.59, side * 0.97, 0.965), (1.33, 0.045, 0.292), h, cream)
        art.box(a(-1.44, side * 0.978, 1.21), (1.68, 0.052, 0.042), h, cream)
    for side in (-1, 1):
        tubes.box(a(-2.5, side * 0.65, 0.965), (0.108, 0.288, 0.151), h, lin(0xFC2C3F))
        tubes.box(a(-1.64, side * 0.975, 0.93), (1.29, 0.065, 0.29), h, lin(0xEFDBA7))
        tubes.box(a(0.511, side * 0.984, 1.018), (2.87, 0.047, 0.16), h, lin(0xFBC42D))
    art.box(a(-1.67, 0, 1.221), (1.40, 1.76, 0.076), h, cream)
    art.box(a(0, 0, 0.189), (4.77, 1.94, 0.011), h, lin(0x271A33))
    for d in (2886, 2915):
        festoon(art, tubes, k, d, -8.61, 0xFFD269)


def patrol(art, tubes, glow, k):
    # Slender braces under a round deck, cast shadow on the sand.
    a, h = site(k, 4371, 19.81)
    orange = lin(0xE65327)
    coral = lin(0xEB3273)
    plum = lin(0x9A1D5F)
    yellow = lin(0xE6C52F)
    steel = lin(0xCEDAE2)
    night = lin(0x362641)
    art.tube(a(0, 0, -0.43), 4.28, 4.27, 0.101, night, night, 30, night)
    for x in (-1, 1):
        for y in (-1, 1):
            base = a(1.73 * x, 1.73 * y, -0.5)
            beam(art, base, a(1.46 * x, 1.46 * y, 2.41), 0.276, 0.26, plum)
            beam(art, base, a(-1.46 * x, 1.46 * y, 2.42), 0.093, 0.087, steel)
            beam(art, base, a(1.46 * x, -1.46 * y, 2.42), 0.09, 0.087, steel)
    rings = [
        (2.25, 3.68, 0.38, orange, coral),
        (2.64, 2.05, 0.44, coral, plum),
        (3.061, 2.17, 1.063, plum, coral),
        (4.12, 2.21, 0.112, steel, steel),
        (4.18, 2.069, 1.633, lin(0x243155), lin(0x17253A)),
        (5.78, 2.13, 0.34, coral, plum),
        (6.06, 3.42, 0.325, orange, coral),
    ]
    for z, r, dy, c1, c2 in rings:
        layer = glow if z in (2.25, 2.64, 3.061, 5.78, 6.06) else art
        layer.tube(a(0, 0, z), r, r, dy, c1, c2, 32, c2)
    for z, r, c in ((2.47, 3.701, orange), (4.163, 2.217, steel), (6.14, 3.43, orange), (6.34, 3.43, coral)):
        tubes.tube(a(0, 0, z), r, r, 0.07, c, c, 40)

    def ring(i, r, z):
        angle = math.tau * i / 24
        return a(r * math.cos(angle), r * math.sin(angle), z)

    for j in range(24):
        art.tube(ring(j, 3.54, 2.64), 0.035, 0.034, 1.08, steel, steel, 7)
        # Leave an opening for the landing.
        if j not in (17, 18):
            for z, w in ((2.81, 0.027), (3.23, 0.026), (3.71, 0.051)):
                beam(art, ring(j, 3.54, z), ring(j + 1, 3.54, z), w, w, steel)
        art.tube(ring(j, 2.107, 4.11), 0.057, 0.064, 1.767, steel, steel, 8)
        if j % 4 == 0:
            tubes.tube(ring(j, 2.15, 2.66), 0.134, 0.104, 3.438, yellow, lin(0x96C549), 9)
            glow.tube(ring(j, 2.99, 5.92), 0.149, 0.089, 0.14, yellow, orange, 9, yellow)
    art.box(a(0, -2.163, 3.235), (1.53, 0.177, 0.72), h, yellow)
    inscription(tubes, a, h, 0, -2.26, 3.39, "10", 0.62, 1.13, 0xFFF0CA)
    # Steps run down towards the illuminated path.
    for i in range(14):
        art.box(a(0, -3.64 - i * 0.294, 2.48 - i * 0.215), (1.38, 0.326, 0.152), h, steel)
        for side in (-0.66, 0.66):
            if i % 3 == 0:
                art.tube(a(side, -3.64 - i * 0.294, 2.52 - i * 0.215), 0.032, 0.031, 1.16, steel, steel, 6)
    for side in (-0.66, 0.66):
        beam(art, a(side, -3.58, 2.531), a(side, -7.69, -0.448), 0.112, 0.199, orange)
        beam(art, a(side, -3.58, 3.676), a(side, -7.55, 0.778), 0.055, 0.067, steel)
    art.tube(a(0, 0, 6.31), 0.058, 0.047, 3.132, steel, steel, 8)


def lummus(art, tubes, glow, k):
    patrol(art, tubes, glow, k)
    path = lin(0x705765)
    low = lin(0x352D46)

    def bend(d):
        return 10.69 + 1.74 * math.sin((d - 4368) * 0.086)

    for d in range(4280, 4460, 2):
        for y, r, tint in ((0, 2.13, path), (-2.16, 0.04, lin(0xBF988F)), (2.16, 0.04, lin(0xA28B77))):
            art.face(
                [
                    k.road.pos(d + x, bend(d + x) + y + s * r, 0.167)
                    for x, s in ((0, -1), (2, -1), (2, 1), (0, 1))
                ],
                (tint,) * 4,
            )
    for d in (4293, 4312, 4332, 4354, 4383, 4401, 4425, 4443):
        a, h = site(k, d, bend(d) - 2.51)
        art.tube(a(0, 0, 0.12), 0.134, 0.097, 4.41, low, lin(0x917276), 10)
        art.tube(a(0, 0, 4.41), 0.28, 0.133, 0.28, low, lin(0xB7A192), 10)
        glow.tube(a(0, 0, 4.69), 0.192, 0.371, 0.226, lin(0xED9C43), lin(0xFFDE9B), 18)
        art.tube(a(0, 0, 4.93), 0.473, 0.143, 0.125, low, lin(0x998998), 16)
        for i in range(18):

            def ring(r, j, point=a):
                return point(math.sin(j * math.tau / 18) * r, math.cos(j * math.tau / 18) * r, 0.184)

            art.face(
                [ring(0.18, i), ring(2.45, i), ring(2.45, i + 1), ring(0.18, i + 1)],
                (lin(0xBB8041), low, low, lin(0xBB8041)),
            )
    for d, off in ((4335, 15), (4358, 13.9), (4391, 13.7), (4398, 22.3), (4431, 16.3)):
        festoon(art, tubes, k, d, off, 0)
    # Low irregular groups of sea oats behind the path, leaving a
    # clean gap in front of the tower steps.
    for i in range(31):
        d = 4323 + i * 3.01
        if 4363 < d < 4377:
            continue
        a, h = site(k, d, 17.27 + 0.41 * math.sin(d * 0.52))
        for j in range(12):
            x = 1.34 * math.sin(i + 1.597 * j)
            y = 0.24 * math.cos(i + 4 * j)
            grow = 0.71 + 0.44 * math.sin(j * 7.3 + i)
            art.face(
                (
                    a(x - 0.093, y, -0.448),
                    a(x + 0.093, y, -0.448),
                    a(x + math.cos(i + j) * 0.21, y - 0.159, grow - 0.33),
                ),
                (low, lin(0x34484B), lin(0x9A9960)),
            )
    # Slatted benches and bollards on the seawalk.
    for d in (4353, 4383, 4395, 4422):
        a, h = site(k, d, bend(d) + 2.68)
        for x in (-0.88, 0.88):
            art.box(a(x, 0, 0.115), (0.12, 0.58, 0.539), h, low)
            art.box(a(x, 0.235, 0.26), (0.103, 0.103, 0.921), h, low)
        for j in range(4):
            art.box(a(0, j * 0.145 - 0.213, 0.613), (2.21, 0.114, 0.069), h, lin(0xAC7365))
            art.box(a(0, 0.239, 0.799 + j * 0.113), (2.21, 0.082, 0.098), h, lin(0x926466))
    for d in range(4340, 4410, 7):
        a, h = site(k, d, 6.49)
        art.tube(a(0, 0, 0.129), 0.079, 0.076, 0.526, low, lin(0x9B8488), 8)
        glow.tube(a(0, 0, 0.627), 0.078, 0.076, 0.068, lin(0xFFA92F), lin(0xFFF2C2), 8)
        art.tube(a(0, 0, 0.693), 0.082, 0.021, 0.046, low, low, 8)
    # Make a broken lip for each wave instead of a flat ocean edge.
    for i in range(5):
        for d in range(4198, 4498, 2):

            def water(x, y, z, i=i, d=d):
                return k.road.pos(
                    d + x,
                    52 + i * 8 + y + math.sin((d + x) * 0.162 + i) * 1.43,
                    z - 0.772 + 0.158 * math.sin(d * 0.23 + x * 0.23 + i),
                )

            col = lin(0xD3F3FC if math.sin(0.46 * d + i) > 0.11 else 0x7198C1)
            art.face(
                (water(0, -2, 0), water(2, -2, 0), water(2, 0, 0.593), water(0, 0, 0.593)),
                (lin(0x33465C), lin(0x3A4B68), col, col),
            )
            art.face(
                (water(0, 0, 0.593), water(2, 0, 0.593), water(2, 0.42, 0.57), water(0, 0.64, 0.57)), (col,) * 4
            )
    for j in range(218):
        reach = 58 + j * 1.036
        centre = 4360 + reach * 0.45 + math.sin(j * 34) * reach * 0.37
        a, h = site(k, centre, reach)
        tint = lin((0x627D9F, 0xB0CFF4, 0x6B98D5)[j % 3])
        glow.box(a(0, 0, -0.72), (0.37 + 2.49 * math.sin(j) ** 2, 0.19, 0.034), h, tint)


def breakwater(art, tubes, facades, guests, k):
    a, h = frontage(k, 6059, 14.39, 0.19)
    blue = lin(0x2D4598)
    pink = lin(0xB44978)
    chrome = lin(0xAAB6CB)
    flat = lin(0x5A405E)
    art.box(a(0, 5.62, -0.17), (23.84, 10.12, 11.97), h, flat)
    # A deep porch and pink stepped wings with paired sashes. The
    # sleeping floors recede at the edges and project over the terrace.
    art.box(a(0, 3.21, 0.14), (22.98, 2.81, 3.97), h, pink)
    for j in range(6):
        glazing(facades, a, 1.9 * (2 * j - 5), 0.52, 0.21, 3.51, 3.63, (0.533, 0.506, 0.657, 0.589))
    for side in (-1, 1):
        for j in range(3):
            x = side * (3.56 + j * 3.17)
            edge = -1.66 + 0.456 * j
            wall = (0x984A93, 0xB54576, 0x88488B)[j]
            top = 13.42 - 0.74 * j
            art.box(a(x, edge + 1.27, 4.03), (3.22, 2.56, top - 4.03), h, lin(wall))
            for z in (4.69, 8.28):
                glazing(
                    facades,
                    a,
                    x,
                    edge - 0.045,
                    z,
                    2.72,
                    2.17,
                    (0.531, 0.74, 0.657, 0.789) if (z < 7) == (j % 2 == 1) else (0.844, 0.642, 0.983, 0.698),
                )
                for off in (-1.39, 0, 1.39):
                    art.box(a(x + off, edge - 0.087, z - 0.06), (0.119, 0.191, 2.32), h, chrome)
                art.box(a(x, edge - 0.108, z - 0.129), (2.84, 0.281, 0.178), h, lin(0xB73966))
                for off in range(3):
                    tubes.box(
                        a(x, edge - 0.18, z + 2.369 + 0.114 * off), (3.22, 0.076, 0.061), h, lin(0xFE3357)
                    )
            art.box(a(x, edge - 0.064, top - 0.21), (3.34, 0.776, 0.238), h, lin(0xFAACC0))
            tubes.box(a(x, edge - 0.481, top - 0.183), (3.38, 0.088, 0.135), h, lin(0xFB427A))
            art.box(a(x, edge + 1, top - 0.31), (3.17, 2.52, 0.647), h, lin(0xBB6485))
            for off in (-1.46, 0, 1.46):
                art.box(a(x + off, edge, top + 0.18), (0.056, 0.057, 0.796), h, chrome)
            art.box(a(x, edge, top + 0.95), (3.17, 0.065, 0.054), h, chrome)
        # Up-lit fluted support columns.
        for x in (2.13, 5.71, 9.97):
            art.box(a(x * side, -0.376, 0.203), (0.672, 0.532, 3.91), h, pink)
            for j in (-1, 0, 1):
                tubes.box(a(side * x + j * 0.161, -0.657, 0.21), (0.073, 0.064, 3.822), h, lin(0xDB475B))
            art.box(a(side * x, -0.413, 0.206), (0.932, 0.814, 0.62), h, flat)
        art.box(a(side * 6.76, -0.421, 0.164), (8.64, 0.374, 0.56), h, flat)
        tubes.box(a(side * 6.76, -0.426, 0.695), (8.79, 0.449, 0.089), h, lin(0xEA884C))
    # Blue-edged pylon. Return the luminous face through one additional
    # shallow angle to make the full name readable on approach.
    for w, y, z, c in (
        (5.5, -1.56, 13.96, 0xAF5382),
        (4.82, -1.88, 14.71, 0x584DB3),
        (4.07, -2.08, 15.57, 0x345197),
    ):
        art.box(a(0, y + 1.69, 3.67), (w, 3.38, z - 3.67), h, lin(c))
        tubes.box(a(0, y - 0.059, z - 0.18), (w, 0.069, 0.125), h, lin(0x1D5AF3))
        for x in (-1, 1):
            tubes.box(a(x * (w / 2 - 0.115), y - 0.047, 3.92), (0.088, 0.078, z - 4.01), h, lin(0x2596FF))
    face, g = frontage(k, 6059.3, 11.62, 0.508)
    art.box(face(0, 0.59, 3.56), (2.89, 1.39, 12.96), g, lin(0x142971))
    for i, ch in enumerate("BREAKWATER"):
        z = 14.97 - i * 1.129
        inscription(tubes, face, g, 0, -0.123, z - 0.074, ch, 1.51, 1.97, 0x1E56F1)
        inscription(tubes, face, g, 0, -0.152, z, ch, 1.364, 1.91, 0x68D6FF)
    for x in (-1.36, 1.36):
        tubes.box(face(x, -0.129, 4.08), (0.076, 0.067, 12.26), g, lin(0x2991FF))
    for sign in (-1, 1):
        for i in range(3):
            x = sign * (1.36 - i * 0.097)
            tubes.box(face(x, -0.147, 4.042), (0.033, 0.06, 12.39), g, lin(0x3A78F8))
    for y, w, c in ((-0.148, 2.81, 0x3579F6), (-0.149, 2.18, 0x2D68FD)):
        tubes.box(face(0, y, 16.29 + w * 0.059), (w, 0.063, 0.088), g, lin(c))
    art.box(a(0, -1.03, 3.29), (23.52, 3.64, 0.859), h, blue)
    for z in (3.357, 3.715, 3.972):
        tubes.box(a(0, -2.89, z), (23.61, 0.084, 0.092), h, lin(0x2969FA))
    art.box(a(0, -3.298, 3.22), (6.737, 2.109, 1.152), h, blue)
    inscription(tubes, a, h, 0, -4.412, 3.352, "H O T E L", 1.23, 6.23, 0x71C5FF)
    for j in range(17):
        tubes.tube(a(j * 1.32 - 10.56, -2.571, 3.199), 0.138, 0.12, 0.128, lin(0xEAA352), lin(0xFCF6BA), 9)
    terrasse(art, tubes, guests, k, 6059, ((0xD03150, 0xA02341), (0x965686, 0x8258A9)))
    marquees(art, tubes, facades, k, 6031, 0xF9894C, 0xFFF4BE, 0x784171, "S E A S I D E")
    marquees(art, tubes, facades, k, 6085, 0x62EA94, 0x9DEEC1, 0x4F7F87, "T R O P I C A L")
    for d in (6038, 6073, 6098):
        festoon(art, tubes, k, d, -7.59, 0xE7599D)
    # Dish beside the lit planter and the pedestal for the turning fan.
    a, h = site(k, 6058.72, -8.17)
    art.tube(a(0, 0, 0.16), 0.163, 0.076, 0.856, flat, chrome, 8)
    art.tube(a(0, 0, 1.03), 0.68, 0.68, 0.071, flat, chrome, 22, lin(0xD68962))
    art.tube(a(0, 0, 1.11), 0.117, 0.236, 0.146, chrome, lin(0xF1D1B3), 15, lin(0xDFA177))
    for u in (-0.75, 0.75):
        art.box(a(u, 0, 0.185), (0.352, 0.436, 0.514), h, flat)
        tubes.tube(a(u * 0.71, -0.041, 1.148), 0.047, 0.049, 0.197, lin(0xFF9741), lin(0xFFE39E), 7)
    a, h = site(k, 6061, -8.23)
    art.tube(a(0, 0, 0.186), 0.39, 0.201, 0.11, flat, chrome, 11)
    art.tube(a(0, 0, 0.292), 0.054, 0.046, 2.074, flat, chrome, 10)


def bay_lights(art, tubes, lights, water, k):
    # A collection of varied, shallow ripples below each bank of colour.
    # Spokes in plan radiate from the viewing path, growing broader as
    # they approach the far bank.
    dark = lin(0x112644)
    for d in range(7816, 8376, 4):
        water.face(
            [k.road.pos(d + x, y, -0.288) for x, y in ((0, 13), (4, 13), (4, 255), (0, 255))], (dark,) * 4
        )
    rng = k.rng
    palette = [0xFAA85B, 0x3D8AFD, 0x88E6E9, 0xBD5BDD, 0xFF8A68]
    for j in range(65):
        slope = -0.526 + j * 0.048
        colour = lin(palette[j % 5])
        for m in range(31):
            y = rng.uniform(15.4, 107)
            reach = rng.uniform(0.29, 1.49)
            width = y * rng.uniform(0.002, 0.036)
            d = 8060 + y * (slope + rng.uniform(-0.018, 0.018))
            colour_scale = 1.22 if m % 4 else 2.45
            shade = tuple(v * colour_scale for v in colour[:3]) + (1,)
            water.face(
                [
                    k.road.pos(d + u + v * slope, y + v, -0.242)
                    for u, v in ((-width, 0), (width, 0), (0.67 * width, reach), (-0.74 * width, reach))
                ],
                (dark, shade, shade, dark),
            )
    # Seawall with a low rail and regularly spaced blue marker lamps.
    for d in range(7864, 8332, 4):
        a, h = site(k, d, 11.96)
        art.box(a(0, 0, 0.116), (4.036, 0.346, 0.208), h, lin(0x9987A5))
        art.box(a(0, 0, 0.302), (0.109, 0.123, 0.648), h, lin(0x433D5A))
        for z in (0.52, 0.91):
            art.box(a(0, 0, z), (4.024, 0.062, 0.064), h, lin(0x776889))
        if d % 12 == 0:
            tubes.box(a(0, 0, 0.954), (0.151, 0.165, 0.109), h, lin(0x75BBE7))
    for d in (7916, 7972, 8004, 8056, 8088, 8101, 8122, 8176, 8243):
        festoon(art, tubes, k, d, 8.75, 0xFFCE6A if d in (8056, 8088) else 0)
    # Island under the wheel and the causeway leading away from it.
    a, h = frontage(k, 8160, -111, -math.pi - 0.36)
    lights.box(a(-79, 3.56, -2), (112, 29, 2.84), h, lin(0x192B3C))
    lights.box(a(-79, -10.94, 0.48), (112, 0.138, 0.197), h, lin(0xFFAF6B))
    for j in range(12):
        x = -137 + 5.99 * j
        height = 2 + 3.61 * math.sin(j * 1.09) ** 2
        lights.tube(a(x, -7, 0.7), 0.111, 0.094, height, lin(0x315261), lin(0x125C45), 6)
        for i in range(6):
            beam(
                lights,
                a(x, -7, height + 0.78),
                a(x + 1.36 * math.sin(i * 1.05), -7 + 1.38 * math.cos(i * 1.05), height + 0.976),
                0.519,
                0.323,
                lin(0x2A7459),
            )
    for j in range(21):
        x = -134 + 3.41 * j
        ht = 2.9 + 2.15 * math.sin(j * 0.61) ** 2
        lights.box(a(x, 2.91, 0.8), (3.19, 9, ht), h, lin(0x343A60))
        lights.box(a(x, -1.69, 1.25), (2.78, 0.146, 1.87), h, lin(palette[j % 5]))
        lights.box(a(x, -1.74, 1.41 + ht * 0.81), (3.07, 0.175, 0.141), h, lin(0xDAC595))
    pier = lin(0x513F79)
    for j in range(15):
        x = -29 + j * 12.9
        rise = 3.21 + 7.43 * math.sin(j * math.pi / 14) ** 2
        next_rise = 3.21 + 7.43 * math.sin((j + 1) * math.pi / 14) ** 2
        for side in (-3.1, 3.1):
            lights.box(a(x, side, -2), (1.57, 1.58, rise + 2), h, pier)
            lights.box(a(x, side, rise - 0.86), (3.39, 1.71, 0.84), h, lin(0x834CB2))
            lights.box(a(x, side - 0.926, 0.341), (1.24, 0.108, 0.31), h, lin(0xAA6FFF))
            lights.box(a(x, side - 0.868, 0.03), (0.418, 0.099, rise), h, lin(0xB970FF))
        if j == 14:
            break
        for y, z, w, c in (
            (0, 0, 8.7, 0x735695),
            (-4.42, 0.35, 0.29, 0xC55FFF),
            (-4.45, 0.92, 0.176, 0xF3AB6A),
        ):
            beam(lights, a(x, y, rise + z), a(x + 12.91, y, next_rise + z), w, 0.96 if not z else 0.262, lin(c))
        lights.tube(a(x, -3.829, rise), 0.084, 0.076, 2.763, lin(0xA69AB3), lin(0xBBBADB), 6)
        lights.tube(a(x, -3.829, rise + 2.69), 0.198, 0.283, 0.417, lin(0xFFF98C), lin(0xFF9668), 7)
    # Foreground offices around the panoramic skyline. The tower's
    # rounded terraces step inwards in three distinct lighted tiers.
    a, h = frontage(k, 8193, -177, -math.pi - 0.59)
    lights.box(a(0, 0, -4), (422, 38, 4.64), h, lin(0x212D48))
    for j, (x, w, ht) in enumerate(
        (
            (-185, 14, 43),
            (-162, 20, 45),
            (-138, 18, 58),
            (-107, 15, 39),
            (-83, 27, 35),
            (-26, 15, 22),
            (23, 18, 66),
            (63, 21, 32),
            (115, 19, 43),
            (147, 21, 52),
            (172, 16, 50),
            (190, 11, 43),
        )
    ):
        colour = lin(palette[(j + 1) % 5])
        lights.box(a(x, -5, 0.61), (w, 13, ht), h, lin(0x20334C))
        for side in (-1, 1):
            lights.box(a(x + side * (w * 0.5 - 0.13), -11.629, 1), (0.272, 0.14, ht - 0.44), h, colour)
        if j % 4 == 2:
            # Stepped penthouse, narrow vertical cut and a pair of masts.
            for step in range(3):
                span = w - step * 2.04 - 0.98
                lights.box(a(x, -5, ht + 0.47 + step * 1.696), (span, 12 - step * 2.07, 1.69), h, lin(0x233553))
                lights.box(a(x, -11 + step * 1.035, ht + 1.87 + step * 1.696), (span, 0.27, 0.184), h, colour)
            for i in (-1, 1):
                lights.box(a(x + i * 0.97, -11.72, 1), (0.142, 0.227, ht), h, lin(0x6BBDD8))
                lights.tube(a(x + i * 0.97, -4.5, ht + 5), 0.157, 0.113, 5, lin(0xAFA9A8), colour, 6)
        if j % 3 == 1:
            # Individual condominium balcony slabs continue around the
            # corner and catch white light under each glass bay.
            for n in range(1, int(ht / 3.3)):
                lights.box(
                    a(x, -11.29, n * 3.3), (w + 1.3, 1.51, 0.211), h, lin(0x6DA7C7 if n % 4 else 0xABDAFF)
                )
        for row in range(1, int(ht / 2)):
            for col in range(6):
                if not rng.randrange(3):
                    continue
                tint = lin((0xB498B7, 0xFAC078, 0xACDEFF, 0x3875A7)[rng.randrange(4)])
                xx = x + w * (col - 2.5) / 6.5
                lights.face(
                    [
                        a(xx + u, -11.6, row * 2 + v)
                        for u, v in ((-w * 0.054, 0), (w * 0.054, 0), (w * 0.054, 0.77), (-w * 0.054, 0.77))
                    ],
                    (tint,) * 4,
                )
        for z in (ht - 0.41, ht + 0.24):
            lights.box(a(x, -5, z), (w + 0.28, 13.51, 0.192), h, colour)
    for i, (x, r, z, ht) in enumerate(
        ((2, 10.69, 0.64, 28.3), (3.94, 9.18, 28.94, 18.31), (5.38, 7.67, 47.25, 12.45))
    ):
        lights.tube(a(x, -8.73, z), r, r, ht, lin(0x2F375B), lin(0x273777), 28, lin(0x434368))
        for row in range(int(ht / 1.84)):
            colour = lin((0xE34EF8, 0x814FCB, 0xCE57FA)[i])
            lights.tube(a(x, -8.73, z + row * 1.84 + 0.19), r + 0.127, r + 0.127, 0.413, colour, colour, 28)
        lights.tube(a(x, -8.73, z + ht - 0.44), r + 0.17, r + 0.17, 0.683, lin(0xDD5EFF), lin(0xFF6BDD), 28)


def scenery(k):
    art = Painted(k)
    facades = pictured(k, "DecoFronts")
    foliage = pictured(k, "LummusPalms")
    blades = pictured(k, "DecoBlades")
    for name in ("NeonTubes", "WetNeon", "BeachGlow", "Biscayne", "BayRipples"):
        k.B[name] = type(k.B["terrain"])(name, "terrain")
    tubes = Painted(k, "NeonTubes")
    wet = pictured(k, "WetNeon")
    glow = Painted(k, "BeachGlow")
    avenue(art, tubes, facades, foliage, k)
    show_cars(art, tubes, facades, k)
    lummus(art, tubes, glow, k)
    breakwater(art, tubes, facades, foliage, k)
    for i, d in enumerate(range(-61, 8550, 26)):
        if d in (6023, 6049, 6075, 6101):
            colour = 0xF52768 if d == 6049 else 0x237BFE if d == 6075 else 0x2C9969
        elif d in (95, 121):
            colour = 0x2BA4FF if d == 95 else 0xF43543
        elif d == 2903:
            colour = 0x51F389
        elif d in (1421, 1447, 1473, 1499):
            colour = 0xEE5691 if d == 1447 else 0x23B994 if d == 1473 else 0x34A7D2
        else:
            colour = street_block(art, tubes, facades, blades, foliage, k, d, i)
            if d != 69 and i % 3 and not (2723 < d < 3178 or 4333 <= d < 4425 or 7894 < d < 8272):
                ca, ch = site(k, d + 6, -4.57)
                car(art, ca, ch, lin((0xE87561, 0x579BAF, 0xB04F85)[i % 3]))
        if d == 69:
            colour = 0x2197FF
        if d == 1421:
            colour = 0x23E2B9
        if 4325 < d < 4428:
            colour = 0x39618C
        wet_patch(wet, k, d, colour)
        for side in (-1, 1):
            if side < 0 and (
                85 < d < 155 or 1435 < d < 1521 or 2860 < d < 2954 or 6002 < d < 6132 or 7999 < d < 8148
            ):
                continue
            if side > 0 and (4280 < d < 4474 or 7870 < d < 8302):
                continue
            off = (-8.53 if side < 0 else 10.8) + k.rng.uniform(-0.75, 0.75)
            a, _ = site(k, d - 9.5, off)
            height = k.rng.uniform(8.2, 12.3)
            tile = 0 if (side > 0) == (i % 3 == 0) else 1
            for angle in (0.28, 1.64):
                panel(foliage, a, 0, 0, 0.14, height * 0.723, height, tile, angle)
        if 4270 < d < 4455 or 7870 < d < 8302:
            continue
        a, _ = site(k, d + 10, 6.5)
        art.tube(a(0, 0, 0), 0.12, 0.075, 6.4, lin(0x484454), lin(0x635E72), 7)
        glow.tube(a(0, 0, 6.34), 0.22, 0.19, 0.27, lin(0xE5B875), lin(0xFFDAA3), 8)
    for d in (4495, 7080):
        lifeguard(art, tubes, k, d)
    bay_lights(art, tubes, Painted(k, "Biscayne"), Painted(k, "BayRipples"), k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": pavement,
    "terrain": {"sea": False},
    "road_half_width": 5.8,
    "land": {"mid": 0x303147},
    "sky": [0x291A38, 0x1C1533, 0x111332, 0x080E23, 0x050817],
    "haze": 0x3A344C,
    "light": [0xC2C7E8, 1.1],
    "fill": [0xAAA5CD, 0x785F80],
    "sun_radius": 10,
    "sun_altitude": 0.16,
    "sun_azimuth": 0.46,
}
