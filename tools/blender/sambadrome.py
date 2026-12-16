"""Four 700m parade passes on Marquês de Sapucaí, with the shared Apoteose finish."""

import math
from itertools import pairwise

from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin, smooth

RUNWAY = 700.0
LAP = 5600 / 3
R = (LAP - 2 * RUNWAY) / (2 * math.pi)
PROFILE = ((0, 5.8), (280, 6.1), (700, 5.9), (790, 6.4), (1000, 8.6), (1390, 7.6), (1650, 6.2), (LAP, 5.8))


def height(d):
    d %= LAP
    for (a, z), (b, w) in pairwise(PROFILE):
        if d <= b:
            return z + (w - z) * smooth(a, b, d)


def centre(d):
    q = d % LAP
    if q < RUNWAY:
        return q, 0, 0
    q -= RUNWAY
    if q < math.pi * R:
        a = q / R
        return RUNWAY + R * math.sin(a), R * (1 - math.cos(a)), a
    q -= math.pi * R
    if q < RUNWAY:
        return RUNWAY - q, 2 * R, math.pi
    a = math.pi + (q - RUNWAY) / R
    return R * math.sin(a), R * (1 - math.cos(a)), a


def pos(d, v=0, up=0):
    x, y, h = centre(d)
    return x - v * math.sin(h), y + v * math.cos(h), height(d) + up


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, h = centre(d)
        z = height(d)
        dh = centre(d + 0.5)[2] - centre(d - 0.5)[2]
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": math.atan2(math.sin(dh), math.cos(dh)),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
    return rows, stages, length, sum((s["to"] - s["from"]) * s["level"] for s in stages) / length, 1


def road(r, st, length, col, bc):
    paved = bc.Builder("SapucaiConcrete", "terrain")
    paved.colours = []
    paved.uvs = []

    def width(t):
        # Both ends of the strip share the same width through the plaza.
        return 7.3 + (8 + 19 * smooth(575, 697, t)) * (1 - smooth(700, 793, t)) + 8 * smooth(LAP - 53, LAP, t)

    for i in range(math.ceil(LAP / 2)):
        d = i * 2
        e = min(LAP, d + 2)
        uv = [(d, -width(d)), (e, -width(e)), (e, width(e)), (d, width(d))]
        picture(paved, [pos(t, v, 0.1) for t, v in uv], [(v / 5, t / 5) for t, v in uv])
    paved.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("SapucaiGround", "terrain")
    b.colours = []

    def ground(x, y):
        _, i, radius = r.tree.find((x, y, 0))
        z = r.s[i]["z"] - 0.3
        return z + smooth(80, 170, radius) * 2 * math.sin(x / 74 + y / 58)

    for x in range(-200, 955, 12):
        for y in range(-210, 399, 12):
            vs = [(x + u, y + v) for u, v in ((0, 0), (12, 0), (12, 12), (0, 12))]
            b.quad(*[(u, v, ground(u, v) - 0.28) for u, v in vs])
            b.colours.extend([lin(0x504D55)] * 4)
    b.build(col)
    return None, ground


def tile(mesh, vertices, index, cols, rows):
    u = index % cols / cols
    v = 1 - (index // cols + 1) / rows
    picture(
        mesh,
        vertices,
        (
            (u + 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 0.003),
            (u + 1 / cols - 0.003, v + 1 / rows - 0.003),
            (u + 0.003, v + 1 / rows - 0.003),
        ),
    )


UNIT = ((0, 0), (1, 0), (1, 1), (0, 1))


def runway_point(d, v, z=0):
    return (d, v, height(d) + z)


def carros(art, details, shade, squad, glow, pearl):
    def band(x, y, z, w, h, tint):
        glow([(x + u, y, z + v) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))], tint)

    def orbit(c, a, b, tint, width, tilt=0):
        x, y, z = c

        def point(t):
            angle = math.tau * t / 40
            u, v = a * math.cos(angle), b * math.sin(angle)
            return (x, y + u * math.cos(tilt) - v * math.sin(tilt), z + u * math.sin(tilt) + v * math.cos(tilt))

        for i in range(40):
            beam(art, point(i), point(i + 1), width, lin(tint))
            if i % 2 == 0:
                px, py, pz = point(i)
                pearl(px - width * 0.7, py, pz, 0.103, 0xFFF5A6)

    def globe(cx, cy, cz, radius, tint):
        for n in range(10):
            low, high = [math.pi * (q / 10 - 0.5) for q in (n, n + 1)]
            art.tube(
                (cx, cy, cz + radius * math.sin(low)),
                radius * math.cos(low),
                radius * math.cos(high),
                radius * (math.sin(high) - math.sin(low)),
                lin(tint),
                lin(tint),
                18,
            )
        pearl(cx - radius - 0.04, cy, cz, radius * 0.25, 0xFFF5CF)

    # Each escola has its own carro. Mirrored scallops sit between gold rails and pearl lights.
    for index, (d, v, paint, trim) in enumerate(
        ((112, -10, 0x342280, 0xA157E8), (362, -9.8, 0x006BA4, 0x28CBD0), (502, 10, 0x8E164B, 0xFF6B78))
    ):
        side = 1 if v < 0 else -1
        shade(d, v, 9.73, 4.75)
        art.box(runway_point(d, v, 0.15), (12.5, 4.88, 0.54), 0, lin(0x151427))
        for level in range(3):
            x = d + level * 0.79
            z = 0.55 + level * 1.225
            width = 13.3 - level * 2.34
            depth = 5.94 - level * 0.91
            art.box(runway_point(x, v, z), (width, depth, 1.22), 0, lin(paint))
            art.box(runway_point(x, v, z + 1.03), (width + 0.23, depth + 0.19, 0.18), 0, lin(0xFFC631))
            near = v + side * (depth / 2 + 0.13)
            band(x, near, height(d) + z + 0.95, width, 0.115, 0xFFE685)
            for n in range(6 - level):
                edge = width / (6 - level)
                u = x - width / 2 + (n + 0.5) * edge
                for sign in (-1, 1):
                    beam(
                        art,
                        runway_point(u, near, z + 0.12),
                        runway_point(u + sign * 0.5 * edge, near, z + 0.98),
                        0.117,
                        lin(trim),
                    )
                    band(u + sign * 0.28 * edge, near + side * 0.1, height(d) + z + 0.92, 0.11, 0.135, 0xFFF2A2)
            front = x - width / 2 - 0.032
            for n in range(13):
                y = v + (n - 6) * depth / 13
                pearl(front, y, height(d) + z + 0.82 - 0.28 * math.cos(math.pi * n / 3), 0.107, 0xFFDC60)
            for offset in (-1, 1):
                tile(
                    details,
                    [
                        runway_point(front - 0.02, v + depth * 0.245 * offset + u, z + up)
                        for u, up in ((-0.61, 0.23), (0.61, 0.23), (0.61, 0.86), (-0.61, 0.86))
                    ],
                    0,
                    1,
                    1,
                )
        for u in (-1, 1):
            squad(d - 0.7, v + u * 2.23, 2.99, 0, 2.15, 2.43, 1.12 + u * 0.26)
        if index == 1:
            # The giant blue-and-gold macaw is articulated on the ride clock.
            continue
        x, y, z = runway_point(d, v, 7.38)
        art.tube(runway_point(d, v, 4.19), 0.81, 0.43, 2.53, lin(trim), lin(0xFFD776), 16)
        if index == 0:
            orbit((x, y, z), 3.85, 3.85, 0xF8AB32, 0.225)
            orbit((x - 0.6, y, z), 4.67, 1.59, 0x539FF8, 0.133, 0.56)
            orbit((x - 0.74, y, z), 4.18, 2.18, 0xFFBE43, 0.145, -0.84)
            globe(x - 0.65, y, z, 1.31, 0xFFAA21)
            for dy, dz, r, t in (
                (-3.62, -2.15, 0.53, 0x53D0CA),
                (3.11, 2.7, 0.52, 0xF65A87),
                (-1.33, 3.62, 0.69, 0x3B8AFF),
            ):
                globe(x - 0.88, y + dy, z + dz, r, t)
        else:
            for petal in range(16):
                a = petal * math.pi / 8

                def petal_tip(length, turn, x=x, y=y, z=z, a=a):
                    return (x, y + length * math.cos(a + turn), z + length * math.sin(a + turn))

                glow(
                    [
                        petal_tip(1, 0),
                        petal_tip(2.53, 0.16),
                        petal_tip(3.1 + 0.69 * (petal % 2), 0),
                        petal_tip(2.53, -0.16),
                    ],
                    0xF7A634 if petal % 2 else 0xFB486B,
                )
            orbit((x - 0.1, y, z), 1.92, 1.92, 0xFFC33D, 0.23)
            globe(x - 0.45, y, z, 1.62, 0xE54564)


def arquibancadas(art, spectators, beams, glow, pearl):
    # The two rows of towers serve different audiences. The low T columns hold three
    # speakers each. Above the concrete rake six white lamps share a bank with the
    # colour row and the three long-throw beams.
    def stand(d, side, number):
        bend = max(0, d - 584)
        angle = 0.377 if bend else 0
        c, s = math.cos(angle), math.sin(angle)

        def pt(u, v, h):
            return runway_point(d + u * c - v * s, side * (14.8 + 0.389 * bend + u * s + v * c), h)

        def block(u, v, h, w, depth, rise, tint):
            art.box(pt(u, v, h), (w, depth, rise), angle * side, lin(tint))

        def strip(u, v, h, w, rise, tint):
            glow(
                [pt(u + du, v, h + dz) for du, dz in ((-w / 2, 0), (w / 2, 0), (w / 2, rise), (-w / 2, rise))],
                tint,
            )

        def audience(u, v, h, w, rise, index):
            tile(
                spectators,
                [pt(u + du, v, h + dz) for du, dz in ((-w / 2, 0), (w / 2, 0), (w / 2, rise), (-w / 2, rise))],
                index % 4,
                2,
                2,
            )

        span = 29 if not bend else 28
        tint = (0x18ADCF, 0xF75F92, 0x9950ED, 0x208AE2)[(number + side) % 4]
        edge = (0x5EE8FF, 0xFFD178, 0xFF87DF, 0x8AB4FF)[(number + side) % 4]
        concrete = 0xC6C3D9
        # Three short rows of frisas behind the blue rail. Break for cross aisles.
        for row in range(3):
            top = 0.38 + row * 0.54
            block(0, 1.22 + row * 1.33, -0.41, span + 1, 1.42, top + 0.41, 0x48568D)
            for j in range(4):
                audience((j - 1.5) * 7, 0.98 + row * 1.33, top, 6.93, 1.29, number + j + row)
            block(0, 0.63 + row * 1.33, top + 0.78, span, 0.067, 0.067, 0xD7DCE5)
        for h in (0.16, 0.76, 1.25):
            strip(0, 0.02, h, span + 0.8, 0.079, 0x469DD4)
        for j in range(10):
            strip((j - 4.5) * 3.26, 0, 0.2, 0.081, 1.14, 0x459ADD)
        for u in (-8, 8):
            block(u, 0.49, 0.2, 0.23, 0.23, 4.79, 0x1A1928)
            block(u, 0.49, 4.85, 2.05, 1.27, 0.15, 0x2A283B)
            block(u, 0.04, 4.28, 1.68, 0.47, 0.47, 0x111322)
            block(u, 0.81, 5.04, 1.75, 0.62, 0.61, 0x1B1B22)
            block(u, 0.1, 5.04, 1.31, 0.48, 0.42, 0x1F2237)
            strip(u, -0.22, 4.39, 0.091, 0.091, 0x79E5FB)
        if number in (3, 9, 14):
            # The spaces between stands house independent covered hospitality areas.
            block(0, 10, -0.48, span, 9.3, 9.11, 0x241F45)
            for h in (3.34, 6.55):
                for j in range(5):
                    audience((j - 2) * 5.74, 5.15, h, 5.49, 1.68, number + j)
                    block((j - 1.5) * 5.74, 5.06, h, 0.22, 0.23, 1.95, 0x493A60)
                strip(0, 4.96, h - 0.56, span, 0.47, tint)
                strip(0, 4.96, h + 1.75, span, 0.12, edge)
            for q in range(5):
                for i in range(8):

                    def rib(k, v, q=q):
                        a = math.pi * k / 8
                        return pt(5.82 * (q - 2) + 2.91 * math.cos(a), v, 8.58 + 1.71 * math.sin(a))

                    glow(
                        (rib(i, 4.6), rib(i, 13.5), rib(i + 1, 13.5), rib(i + 1, 4.6)), tint if i < 4 else 0x4A3668
                    )
                    glow((rib(i, 4.55), rib(i + 1, 4.55), rib(i + 1, 4.32), rib(i, 4.32)), edge)
        else:
            # Two balcony levels below stepped concrete. Dark bays keep the crowd legible.
            block(0, 12, -0.62, span, 12.5, 8.68, 0x292239)
            for h in (3.21, 5.89):
                block(0, 10, h - 0.53, span + 0.28, 9, 0.58, concrete)
                strip(0, 5.436, h - 0.39, span, 0.22, tint)
                strip(0, 5.43, h + 1.78, span, 0.12, edge)
                for j in range(4):
                    u = (j - 1.5) * 7.21
                    audience(u, 5.70, h + 0.08, 6.51, 1.41, number + j)
                    block(u + 3.45, 5.61, h, 0.31, 0.39, 2.22, concrete)
                    strip(u, 5.38, h + 0.47, 6.87, 0.087, 0xE3DDEA)
            for row in range(9):
                top = 8.35 + row * 0.98
                v = 6.27 + row * 1.39
                block(0, v, 8, span, 1.442, top - 8, 0x7B7F9A)
                for j in range(4):
                    u = (j - 1.5) * 7.08
                    audience(u, v - 0.55, top, 6.89, 1.46, number + j + row * 3)
                    px, py, pz = pt(u + ((row * 3 + j) % 5) - 2, v - 0.61, top + 1 + j * 0.11)
                    pearl(px, py, pz, 0.062, 0xD5EBFF if j % 2 else 0xFFE8CA)
            for h in (8.64, 9.22, 17.07, 17.59):
                v = 5.21 if h < 10 else 16.1
                strip(0, v, h, span, 0.092, 0xBFBFD3)
            for u in (-14, -7, 0, 7, 14):
                strip(u, 5.19, 8.16, 0.076, 1.14, 0xD2D8E2)
            block(0, 17.74, 16.32, span, 0.72, 0.49, concrete)
            # The stairs and ends of each sector break up the tiers.
            for i in range(14):
                block(15.07, 6.19 + i * 0.86, 7.25, 1.29, 0.89, 1.03 + i * 0.611, 0xB2AFC7)
            for u in (-13.92, 13.92):
                beam(art, pt(u, 5.72, 8.38), pt(u, 17.77, 16.92), 0.35, lin(concrete))
        # Crest-mounted lighting on the back wall, outside the spectator volume.
        block(0, 18.81, -0.48, 0.54, 0.54, 21.33, 0x9A9BA8)
        beam(art, pt(0, 18.81, 19.5), pt(0, 13.09, 20.87), 0.37, lin(concrete))
        block(0, 12.92, 19.62, 4.22, 0.61, 3.22, 0x21172B)
        for j in (-1, 0, 1):
            for row in range(3):
                strip(j * 1.35, 12.557, 19.77 + row, 1.18, 0.843, 0xFFFDF2 if row else edge)
            u = j * 1.36
            block(u, 12.93, 22.88, 0.62, 0.73, 0.63, 0x282338)
            a = (u, 12.93, 23.3)
            b = (u + j * 20 + side * 4, 12.93 - 26, 57 + 0.8 * j)
            # Feather the beam into the sky without a transparent wall across the track.
            wash = [0x6E92EB, 0xC465B5, 0x7AA7E2][j + 1]
            for sign in (-1, 1):
                picture(
                    beams,
                    (pt(*a), pt(a[0] + 0.22 * sign, a[1], a[2]), pt(b[0] + 3.32 * sign, b[1], b[2]), pt(*b)),
                    UNIT,
                )
                beams.colours[-4:] = [lin(wash), lin(0), lin(0), lin(0x142354)]
        # A round halo around the lamp array, fading smoothly to the sky.
        for i in range(16):
            for scale, tint in ((6.24, 0x827ABB), (3.15, 0xFFF9E9)):
                corners = []
                for j, r in ((i, 0.014), (i + 1, 0.014), (i + 1, scale), (i, scale)):
                    a = j * math.tau / 16
                    corners.append(pt(r * math.cos(a), 12.42, 21.18 + 0.83 * r * math.sin(a)))
                picture(beams, corners, UNIT)
                beams.colours[-4:] = [lin(tint), lin(tint), lin(0), lin(0)]

    for side in (-1, 1):
        for number, d in enumerate(range(17, 679, 32)):
            stand(d, side, number)


def apoteose(art, peaks, lamps, glow):
    # Praça da Apoteose. The thin outer arc envelops two openings.
    # The cusp tapers into a pendant supporting a shallow acoustic plate.
    front, back = 698.99, 701.01
    for side in (-1, 1):

        def section(t, side=side):
            y = 26 * t
            outer = 26 * (1 - t * t)
            inner = max(-0.18, outer - 1.24 - 13.8 * math.exp(-y / 2.01))
            return ((side * (0.16 + 24.55 * t), inner), (side * y, outer))

        for i in range(74):
            a, b = section((i / 74) ** 1.64), section(((i + 1) / 74) ** 1.64)
            near = [runway_point(front, *v) for v in (a[0], b[0], b[1], a[1])]
            far = [runway_point(back, *v) for v in (a[0], b[0], b[1], a[1])]
            # Four genuine faces so both the approach and the bend see the sculpted depth.
            for corners, arch_colour in (
                (near, 0xFDF9EB),
                (far[::-1], 0xA3AAD0),
                ([near[3], near[2], far[2], far[3]], 0xF5F0FF),
                ([near[0], far[0], far[1], near[1]], 0xA491BC),
            ):
                peaks.face(corners[::-1] if side > 0 else corners, (lin(arch_colour),) * 4)

            # Pool violet at the feet and raise a warm white key on the two shoulders.
            def gel(v):
                if v[1] < 6:
                    return 0x8864FF
                if v[1] < 14:
                    return 0x8AC9FF
                return 0xFFFAEF

            picture(lamps, [(x - 0.053, y, z) for x, y, z in near], UNIT)
            lamps.colours[-4:] = [lin(gel(v)) for v in (a[0], b[0], b[1], a[1])]
            for j in (0, 1):
                u, v = a[j], b[j]
                glow(
                    [
                        runway_point(front - 0.092, u[0], u[1]),
                        runway_point(front - 0.092, v[0], v[1]),
                        runway_point(front - 0.092, v[0], v[1] + 0.13),
                        runway_point(front - 0.092, u[0], u[1] + 0.13),
                    ],
                    0xFF8BDC if j == 0 else 0xFFF7DD,
                )
        art.box(runway_point(700, side * 25.3, -0.42), (4.9, 3.52, 0.93), 0, lin(0xDFDED4))
    # Close the slim triangular gap where the two halves join the pendant.
    for x, reverse in ((front, True), (back, False)):
        vertices = [runway_point(x, u, h) for u, h in ((-0.16, 10.96), (0.16, 10.96), (0, 26))]
        peaks.face(vertices[::-1] if reverse else vertices, (lin(0xFAF2E2),) * 3)
    glow(
        [runway_point(front - 0.053, u, h) for u, h in ((-0.16, 10.95), (0.16, 10.95), (0.001, 26), (-0.001, 26))],
        0xFFF7E9,
    )
    peaks.box(runway_point(700, 0, 7.67), (1.96, 0.32, 3.61), 0, lin(0xF0EEFA))
    glow(
        [
            runway_point(front - 0.05, y, z)
            for y, z in ((-0.16, 7.68), (0.16, 7.68), (0.16, 11.02), (-0.16, 11.02))
        ],
        0xFFF1E2,
    )
    peaks.tube(runway_point(700, 0, 6.41), 5.84, 9.28, 1.18, lin(0x554975), lin(0xCCC5FA), 56)
    peaks.tube(runway_point(700, 0, 7.59), 9.28, 9.28, 0.36, lin(0xEDC99B), lin(0xFFFCE8), 56, lin(0xEBCAC6))
    for n in range(56):

        def plate(j, r, z):
            return runway_point(700 + r * math.cos(j * math.tau / 56), r * math.sin(j * math.tau / 56), z)

        glow(
            (plate(n, 9.31, 7.58), plate(n + 1, 9.31, 7.58), plate(n + 1, 9.31, 7.92), plate(n, 9.31, 7.92)),
            0xFFF4CF,
        )
        peaks.face(
            (plate(n + 1, 5.84, 6.41), plate(n, 5.84, 6.41), runway_point(700, 0, 6.41)), (lin(0x9686CC),) * 3
        )
        glow(
            (plate(n, 5.8, 6.35), plate(n + 1, 5.8, 6.35), plate(n + 1, 5.51, 6.35), plate(n, 5.51, 6.35)),
            0xF6BD59,
        )
    # Low podium on the far side of the connector. The loop bends away to the left.
    for i in range(6):
        art.box((739 + 0.88 * i, -26, 4.68), (24, 43, 1.65 + i * 0.44), 0, lin(0xABAABF))
    art.box((735, -26, 8.94), (1, 37, 0.68), 0, lin(0x6C5381))


def plaza_boxes(art, spectators, glow):
    """Low photography terraces along the plaza leave a view across the steps and hills."""
    steel = lin(0x3D415E)
    for side in (-1, 1):
        for i in range(4):
            x = 651.5 + 10.62 * i
            edge = side * (14.72 + i * 1.46)
            colour = 0x753AB8 if i % 2 else 0x1267BD

            def at(u, v, z, x=x, edge=edge, side=side):
                return runway_point(x + u, edge + side * v, z)

            art.box(at(0, 2.76, -0.73), (10.22, 5.9, 1.23), 0, steel)
            for j in range(3):
                z = 0.46 + 0.44 * j
                depth = 1.61 * j
                art.box(at(0, depth + 0.71, 0.38), (10.22, 1.63, z), 0, steel)
                tile(
                    spectators,
                    [at(dx, depth + 0.41, z + 0.31 + dz) for dx, dz in ((-5, 0), (5, 0), (5, 1.44), (-5, 1.44))],
                    (i + j) % 4,
                    2,
                    2,
                )
            glow([at(u, -0.31, z) for u, z in ((-5.16, 0.21), (5.16, 0.21), (5.16, 1.24), (-5.16, 1.24))], colour)
            for z in (1.26, 1.81):
                art.box(at(0, -0.3, z), (10.33, 0.09, 0.08), 0, lin(0xB3DBFE))
            for j in range(5):
                art.box(at(j * 2.52 - 5, -0.26, 0.75), (0.094, 0.13, 1.13), 0, lin(0xAEEDFF))
                for sign in (-1, 1):
                    u = (j - 2) * 1.99
                    glow(
                        (
                            at(u, -0.365, 0.921),
                            at(u + sign * 0.63, -0.365, 0.381),
                            at(u + sign * 0.82, -0.365, 0.381),
                            at(u, -0.365, 1.13),
                        ),
                        0x74E0FF,
                    )
        # Camera jib and counterweight over the outside aisles, well away from the rider.
        x, y, z = runway_point(684, side * 20, 0)
        art.box((x, y, z), (1.06, 1.19, 5.42), 0, steel)
        beam(art, (x, y + side * 2, z + 4.7), (x - 3.66, y - side * 7.72, z + 7.83), 0.35, steel)
        beam(art, (x, y, z + 4.95), (x - 1.45, y - side * 3.99, z + 6.68), 0.23, lin(0xEBBD4A))
        art.box((x + 0.33, y + side * 1.7, z + 4.18), (1.12, 1.48, 0.84), 0, steel)
        art.box((x - 3.61, y - side * 7.72, z + 6.93), (0.95, 1.21, 0.91), 0, lin(0x202342))
        beam(art, (x - 3.64, y - side * 7.72, z + 7.35), (x - 4.41, y - side * 7.72, z + 7.16), 0.51, steel)
        for j in range(5):
            u = x + j * 2.71
            art.box((u, y - side * 1.65, z + 0.01), (1.19, 0.96, 0.81), 0, steel)
            glow(
                [
                    (u - 0.68, y - side * 1.65 + v, z + h)
                    for v, h in ((-0.35, 0.22), (0.35, 0.22), (0.35, 0.73), (-0.35, 0.73))
                ],
                0xFFC86C,
            )


def salette(art, glow, pearl):
    # Paired louvres, rose window and pinnacles of the Catumbi skyline.
    tower_x, tower_y = 817, -28

    def church(x, y, z):
        return (tower_x + x, tower_y + y, z + 5.96)

    def lancet(y, z, w, h, tint):
        glow([church(-5.24, y + u, z + v) for u, v in ((-w, 0), (w, 0), (w, h), (-w, h))], tint)
        glow(
            [
                church(-5.26, y + u, z + v)
                for u, v in ((-w, h), (w, h), (0.032, h + 1.45 * w), (-0.032, h + 1.45 * w))
            ],
            tint,
        )

    ivory = lin(0xF4C887)
    art.box(church(3, 0, -2), (14, 18, 18), 0, lin(0xC19967))
    art.box(church(0, 0, -2), (10, 9.42, 33.7), 0, ivory)
    for y in (-3.97, -1.11, 1.11, 3.97):
        art.box(church(-5, y, 19.14), (0.48, 0.46, 12.68), 0, ivory)
    for z in (17.94, 20.08, 29.64, 31.65):
        art.box(church(0, 0, z), (10.52, 10.32, 0.57), 0, lin(0x956349))
    for side in (-1, 1):
        for shift in (0.88, 2.78):
            lancet(side * shift, 21.18, 0.61, 6.38, 0x303043)
        y = side * 3.78
        art.tube(church(-3.72, y, 30.03), 0.85, 0.16, 4.19, ivory, ivory, 7)
        art.tube(church(-2.44, side * 6.84, 11), 1.27, 1.27, 8, ivory, ivory, 8)
        art.tube(church(-2.44, side * 6.84, 19), 1.57, 0.09, 4.18, ivory, ivory, 8)
    art.tube(church(0, 0, 31.84), 3.06, 0.21, 10.65, lin(0xB48252), lin(0xFFDC94), 12)
    art.box(church(0, 0, 42.31), (0.42, 0.42, 2.02), 0, ivory)
    art.box(church(0, 0, 43.49), (0.42, 1.84, 0.36), 0, ivory)
    for i in range(12):
        a = math.tau * i / 12
        pearl(tower_x - 5.45, tower_y + math.cos(a) * 2.23, 19.51 + math.sin(a) * 2.23, 0.51, 0xFFD574)
    for y in (-3.39, 3.39):
        lancet(y, 3.13, 0.74, 4.79, 0xFFD56A)


def performers(k, squad, shade):
    # The near ranks are individually spaced; farther outfit rows stay in the same geometry batch.
    for d in range(26, 646, 4):
        for s in (-1, 1):
            if any(abs(d - f) < gap for f, gap in ((112, 9), (362, 9), (502, 9), (220, 13), (484, 12), (563, 9))):
                continue
            index = 4 if 410 < d < 510 else (0, 1, 5)[(d // 31 + (s + 1)) % 3]
            for row in range(3):
                v = s * (6.6 + row * 2.55 + k.rng.uniform(-0.35, 0.35))
                squad(
                    d + k.rng.uniform(-0.6, 0.6),
                    v,
                    0.12,
                    index,
                    3.15 if index in (1, 4, 5) else 2.15,
                    2.13 + k.rng.uniform(-0.12, 0.22),
                    k.rng.uniform(0.83, 1.55),
                )

    # Keep foot shadows at the parade marks for the stepping actors.
    for side in (-1, 1):
        for i in range(4):
            shade(
                214.2 + (4 if i >= 2 else 0) + (1.6 if side < 0 else 0) + (i % 2) * 0.88,
                -side * (5.35 + 3.13 * (i % 2)),
                1.38,
                1.45,
            )
        for i in range(6):
            shade(
                477.82 + (i // 3) * 2.42 + (i % 3) * 0.57 + (1.7 if side > 0 else 0),
                -side * (5.05 + i % 3 * 1.52),
                0.84,
                0.75,
            )
    for i in range(6):
        shade(224 + (i // 2) * 2.08, -5.6 - (i % 2) * 1.55, 0.76, 0.76)
    shade(562.62, -6.85, 1.38, 1.47)
    shade(562.73, -4.67, 0.97, 0.8)


def skyline(k, peaks, glow):
    # Rio beyond the stadium: hills cut against the night sky, with irregular clusters of house lights.
    for side in (-1, 1):
        old = None
        for n in range(76):
            x = -370 + n * 21
            y = side * (290 + 30 * math.sin(n * 0.19))
            high = 54 + 36 * math.cos(n * 0.14) + 23 * math.sin(n * 0.30) + 11 * math.sin(n * 0.61)
            b = (x, y, 0)
            t = (x, y, high)
            if old:
                peaks.face((old[0], b, t, old[1]), (lin(0x24273A), lin(0x262A40), lin(0x34374D), lin(0x39394D)))
            old = b, t
            if side == 1 and high > 15:
                for j in range(3):
                    hy = y - side * 25
                    h = min(high * 0.72, 9 + 12 * (1 + math.sin(j + n)))
                    peaks.box((x + 7 * j - 6, hy, 2), (6.8, 6.6, h), 0, lin(0x37354A if j else 0x3D3141))
                    for r in range(int(h // 3)):
                        gx = x + 7 * j - 6
                        glow(
                            [
                                (gx + u, hy - 3.45, 3 + r * 3 + v)
                                for u, v in ((-0.66, 0), (0.66, 0), (0.66, 1.23), (-0.66, 1.23))
                            ],
                            0xA67755 if (j + r) % 3 else 0x433B55,
                        )
            for i in range(7):
                u = x + k.rng.uniform(-8, 8)
                h = k.rng.uniform(12, max(13, high - 4))
                v = y - side * 1.2
                glow(
                    [(u, v, h), (u + 1.3, v, h), (u + 1.3, v, h + 0.87), (u, v, h + 0.87)],
                    k.rng.choice((0xDDAD6A, 0xD9C9A0, 0xC48268)),
                )

    # Catumbi in front of the ridge. Clusters stop below the skyline rather
    # than forming a level ring of lights around the course.
    def silhouette(y, z):
        return (
            z
            + 63 * math.exp(-(((y + 113) / 96) ** 2))
            + 43 * math.exp(-(((y - 73) / 55) ** 2))
            + 7 * math.cos(y * 0.063)
        )

    for layer in (0, 1):
        x = 1068 - layer * 131
        base = 48 - layer * 24
        for y in range(-397, 421, 9):
            h = silhouette(y, base)
            edge = silhouette(y + 9, base)
            face = ((x, y, 0), (x, y, h), (x, y + 9, edge), (x, y + 9, 0))
            low, high = map(lin, ((0x16162A, 0x171934), (0x241D30, 0x272242))[layer])
            peaks.face(face, (low, high, high, low))
            if not layer:
                continue
            for n in range(max(1, int(h // 6))):
                # Vary the street depth and leave vegetated gaps between lit blocks.
                if k.rng.random() < 0.17:
                    continue
                z = 3.95 + n * 5.54 + 1.31 * math.cos(y * 0.093 + n)
                y0 = y + k.rng.uniform(-2.81, 2.61)
                x0 = x - 65 + n * 3.9
                tint = lin(k.rng.choice((0x524354, 0x483849, 0x3D394A, 0x544349)))
                w = k.rng.uniform(4.84, 8.3)
                peaks.box((x0, y0, z - 1.12), (8.46, w, 6.74), 0, tint)
                for j in range(k.rng.randint(1, 3)):
                    window = k.rng.choice((0xE8AF62, 0xFFF3BF, 0xFFCA95, 0xAAB3E2, 0xBE876B))
                    x1 = x0 - 4.32
                    a = y0 - w * 0.34 + j * 1.79
                    b = z + (3.82 if j % 2 else 1.29)
                    glow([(x1, a + u, b + v) for u, v in ((0, 0), (0.9, 0), (0.9, 0.74), (0, 0.74))], window)


def connector(k, art, glow, pearl):
    # The elevated road crosses over the two outside bends, parallel to the arena.
    steel = lin(0x605E76)
    art.box((360, 68, 14.28), (1052, 11.8, 1.31), 0, steel)
    art.face(
        ((-166, 62.1, 14.28), (-166, 73.9, 14.28), (886, 73.9, 14.28), (886, 62.1, 14.28)), (lin(0x231E2E),) * 4
    )
    for x in range(-161, 889, 38):
        art.box((x, 68, 1.0), (2.22, 2.24, 11.28), 0, steel)
        for side in (-1, 1):
            beam(art, (x, 68, 10.1), (x, 68 + side * 3.83, 14.6), 1.39, steel)
            art.box((x, 68 + side * 5.52, 15.57), (37.95, 0.47, 0.72), 0, lin(0xB1AAC8))
        art.box((x, 68, 15.57), (0.18, 0.18, 5.69), 0, steel)
        art.box((x, 68, 21.13), (0.16, 5.61, 0.139), 0, steel)
        for side in (-1, 1):
            pearl(x, 68 + side * 2.68, 21.12, 0.37, 0xFFE9A7)
    # Recessed shutters, projecting cornices and low balcony rails on the return.
    for side in (-1, 1):
        for j in range(49):
            x = 13.82 * j + 14
            d = 700 + R * math.pi + 700 - x
            y = 2 * R + side * 16.36
            z = height(d)
            w = 13.68 if j % 7 else 9.13
            depth = 9.72
            facade = y - side * (depth / 2 + 0.031)
            storeys = k.rng.choice((2, 2, 2, 3, 4))
            h = storeys * 3.27 + 0.47
            tint = k.rng.choice((0xCC8264, 0x6D808D, 0xC29A68, 0x9F5C58, 0x4B897F, 0xB79F80, 0x879044))
            stone = lin(0xCFB99D)
            art.box((x, y, z - 1.83), (w, depth, h + 1.71), 0, lin(tint))
            art.box((x, y, z + h - 0.24), (w + 0.058, depth + 0.51, 0.48), 0, stone)
            if j % 3:
                art.roof((x, y, z + h), w - 0.74, depth - 0.35, 1.61, 0, lin(0x874B43))
            else:
                art.box((x + 2.13, y, z + h), (3.4, 3.15, 2.94), 0, lin(0x797581))
            for level in range(storeys):
                b = z + 3.27 * level
                for u in (-4.65, -1.55, 1.55, 4.65) if w > 10 else (-2.81, 0, 2.81):
                    size = 1.71 if level else 1.92
                    colour = k.rng.choice((0x191930, 0x273044, 0xFFC285, 0xFFDF9A, 0x30203B))
                    glow(
                        [
                            (x + u + a, facade, b + v)
                            for a, v in ((-0.72, 0.76), (0.72, 0.76), (0.72, 0.76 + size), (-0.72, 0.76 + size))
                        ],
                        colour,
                    )
                    art.box((x + u, facade, b + 0.67), (1.91, 0.41, 0.17), 0, stone)
                    art.box((x + u, facade, b + 0.76), (0.088, 0.28, size), 0, lin(0x534657))
                    if j % 3 and level == 1:
                        for sign in (-1, 1):
                            art.box((x + u + sign * 1.05, facade, b + 0.82), (0.46, 0.19, 1.61), 0, lin(0x2B5459))
            if j % 3 != 2:
                for h0 in (3.63, 4.6):
                    art.box((x, facade - side * 0.69, z + h0), (w - 0.9, 0.11, 0.124), 0, lin(0x272332))
                for n in range(9):
                    art.box(
                        (x + (n - 4) * (w - 0.93) / 8, facade - side * 0.69, z + 3.59),
                        (0.085, 0.12, 1.096),
                        0,
                        steel,
                    )
                art.box((x, facade - side * 0.34, z + 3.38), (w - 0.49, 0.99, 0.25), 0, stone)
            if j % 2 == 0:
                lane = 2 * R + side * 8.42
                art.box((x, lane, z - 0.65), (0.181, 0.184, 6.43), 0, steel)
                beam(art, (x, lane, z + 5.43), (x, lane - side * 1.38, z + 5.96), 0.13, steel)
                pearl(x, lane - side * 1.38, z + 5.98, 0.33, 0xFFDD85)
        for d in range(939, 1630, 4):
            # Pavement is built from the route profile so it clears the tilted ground.
            art.box((centre(d)[0], 2 * R + side * 9.47, height(d) - 0.92), (4.03, 4.38, 1.17), 0, lin(0xAFA5A0))


def avenue(k, art, glow, pearl):
    """Lamps and trees beside the outside bends, leading back to the starting straight."""
    iron = lin(0x43364A)
    for d in range(733, 1842, 7):
        for side in (-1, 1):
            glow(
                [pos(d + x, side * v, 0.124) for x, v in ((0, 2.97), (2.43, 2.97), (2.43, 3.075), (0, 3.075))],
                0xB6B3CB,
            )
            if 923 < d < 1646:
                continue
            if d % 21 == 19 and d > 787 and abs(d - 812) > 7 and abs(d - 1742) > 7:
                lane = side * (12.77 if d > 778 and d < 1791 else 32)
                x, y, z = pos(d, lane)
                art.tube((x, y, z - 0.9), 0.2, 0.091, 8.98, iron, iron, 6)
                for spread in (-1, 1):
                    tip = pos(d + spread * 1.85, lane, 8.74)
                    beam(art, (x, y, z + 7.76), tip, 0.18, iron)
                    pearl(*tip, 0.29, 0xFFDC7A)
            if d % 14 != 5 or not (826 <= d < 925 or 1650 < d < 1828):
                continue
            x, y, z = pos(d, side * (21.24 if d < 1793 else 27.33))
            h = k.rng.uniform(4.77, 7.81)
            art.tube((x, y, z - 2.65), 0.55, 0.21, h + 2.66, iron, iron, 7)
            for j in range(3):
                a = math.tau * j / 3 + d * 0.37
                cx = x + math.cos(a) * 2.22
                cy = y + math.sin(a) * 2.22
                radius = k.rng.uniform(2.56, 4.02)
                cz = z + h + k.rng.uniform(0.8, 2.67)
                beam(art, (x, y, z + h - 1.9), (cx, cy, cz), 0.33, iron)
                dark = lin(0x132638)
                tint = lin(k.rng.choice((0x45614B, 0x4C7464, 0x5D6960)))
                art.tube((cx, cy, cz - 1.63), 0.89, radius, 1.87, dark, tint, 7)
                art.tube((cx, cy, cz + 0.24), radius, 0.73, 2.16, tint, tint, 7, tint)
    # Presidente Vargas beyond the start. Two staggered rows show through tree cover.
    for i in range(20):
        y = -87 + i * 16.44
        x = -172 + 19.81 * math.sin(i * 1.9)
        floors = k.rng.randint(4, 16)
        roof = 4 + floors * 3.55
        art.box((x, y, 1), (19.42, 16.4, roof), 0, lin(0x353040 if i % 3 else 0x474765))
        art.box((x, y, roof), (9.91, 6.47, 3.47), 0, lin(0x262438))
        for floor in range(floors):
            z = 5.88 + floor * 3.55
            glow([(x + 9.76, y + u, z + v) for u, v in ((-7.6, 0), (7.6, 0), (7.6, 1.75), (-7.6, 1.75))], 0x181B36)
            for j in range(4):
                if k.rng.random() > 0.46:
                    continue
                a = y - 7 + j * 3.69
                tint = k.rng.choice((0xE1BE91, 0x829CDD, 0xFFF1BA))
                glow([(x + 9.95, a + u, z + v) for u, v in ((0, 0), (2.84, 0), (2.84, 1.7), (0, 1.7))], tint)


def road_paint(k, art, glow):
    # Coloured confetti rests on the concrete. White edge marks turn out with
    # the stands. The pale yellow centre dashes continue through the show floor.
    for side in (-1, 1):
        for d in range(0, 675, 5):
            base = 14.42 + 0.389 * max(0, d - 584)
            end = 14.42 + 0.389 * max(0, d + 5 - 584)
            glow(
                (
                    runway_point(d, side * base, 0.13),
                    runway_point(d + 5, side * end, 0.13),
                    runway_point(d + 5, side * (end - 0.11), 0.13),
                    runway_point(d, side * (base - 0.11), 0.13),
                ),
                0xE2D3BB,
            )
    for d in range(1, 700, 6):
        glow(
            [runway_point(d + x, y, 0.124) for x, y in ((0, -0.074), (2.35, -0.074), (2.35, 0.074), (0, 0.074))],
            0xF4C649,
        )
    for i in range(2380):
        d = k.rng.uniform(0, 700)
        v = k.rng.uniform(-14.52, 14.52)
        w = k.rng.uniform(0.018, 0.061)
        art.face(
            (
                runway_point(d - w, v, 0.134),
                runway_point(d + w, v, 0.134),
                runway_point(d + w * 0.6, v + w * 1.8, 0.134),
            ),
            (lin(k.rng.choice((0xF3627D, 0x7AE8EF, 0xFFDD68, 0xA25AE4))),) * 3,
        )


def scenery(k):
    art = Painted(k)
    peaks = Painted(k, "peaks")
    spectators = pictured(k, "RioArquibancadas")
    wings = pictured(k, "Alas")
    details = pictured(k, "EscolaPaint")
    lamps = pictured(k, "SapucaiLamps")
    beams = pictured(k, "SapucaiBeams")
    shadows = pictured(k, "ParadeShadows")

    def shade(x, y, w, d):
        picture(
            shadows, [runway_point(x + u, y + v, 0.119) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))], UNIT
        )

    def squad(d, v, z, index, width, high, angle):
        if z < 0.26:
            shade(d, v, 0.87, 0.71)
        dx = width * 0.5 * math.cos(angle)
        dy = width * 0.5 * math.sin(angle)
        tile(
            wings,
            [
                runway_point(d - dx, v - dy, z),
                runway_point(d + dx, v + dy, z),
                runway_point(d + dx, v + dy, z + high),
                runway_point(d - dx, v - dy, z + high),
            ],
            index,
            3,
            2,
        )

    def glow(pts, tint):
        picture(lamps, pts, ((0, 0), (1, 0), (1, 1), (0, 1)))
        lamps.colours[-4:] = [lin(tint)] * 4

    def pearl(x, y, z, r, tint):
        glow([(x, y + u, z + w) for u, w in ((-r, 0), (0, r), (r, 0), (0, -r))], tint)

    carros(art, details, shade, squad, glow, pearl)
    arquibancadas(art, spectators, beams, glow, pearl)
    apoteose(art, peaks, lamps, glow)
    salette(art, glow, pearl)
    plaza_boxes(art, spectators, glow)
    performers(k, squad, shade)
    skyline(k, peaks, glow)
    connector(k, art, glow, pearl)
    road_paint(k, art, glow)
    avenue(k, art, glow, pearl)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 15.3,
    "land": {"mid": 0x52515E},
    "sky": [0x101126, 0x0B1035, 0x0C1234, 0x071528, 0x050B1E],
    "light": [0xFFF3D6, 1.79],
    "haze": 0x353054,
    "fill": [0xDEDDEB, 0x826884],
    "night": True,
    "sun_altitude": 0.48,
    "sun_azimuth": 2.2,
    "sun_radius": 72,
}
