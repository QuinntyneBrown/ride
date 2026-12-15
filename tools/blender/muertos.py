"""A Día de Muertos procession on Paseo de la Reforma in Ciudad de México."""

import math
from math import cos, sin, tau

from iten_landmarks import picture, pictured, site
from muertos_centro import arcades, candles, flower_gate, ofrenda
from muertos_landmarks import (
    GOLD,
    IRON,
    LIGHT,
    Facade,
    angel,
    estela,
    leones,
    palacio,
    reforma_towers,
)
from worldkit import Painted, lin

UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def heading(d):
        return -math.radians(4) * math.sin(d / 300) * math.cos(
            d / 810 + 1
        ) + 0.13 * math.exp(-(((d - 3950) / 125) ** 2))

    x = y = 0
    z = 2240
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        g = (0.5 if s["kind"] == "work" else 0) + 0.3 * math.sin(d / 114)
        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": g,
            }
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
        z += g * bc.STEP / 100
    return rows, stages, length, mean, 0.005


def road(r, st, length, col, bc):
    b = bc.Builder("ReformaAsphalt", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        for a, e, z, c in (
            (-115, 115, -0.15, 0x3F3646),
            (-22, 22, 0.006, 0x726273),
            (-12.4, 12.4, 0.026, 0x474356),
            (-12.63, -12.4, 0.08, 0xBCAB9A),
            (12.4, 12.63, 0.08, 0xBCAB9A),
        ):
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
        if i % 4 == 0:
            for s in (-8, -4, 4, 8):
                b.quad(
                    r.at(i, s, 0.038),
                    r.at(i + 1, s, 0.038),
                    r.at(i + 1, s + 0.12, 0.038),
                    r.at(i, s + 0.12, 0.038),
                )
                b.colours.extend([lin(0xAFA09E)] * 4)
    b.build(col)


def tile(mesh, points, n):
    u = n % 2 * 0.5
    v = (1 - n // 2) * 0.5
    picture(
        mesh,
        points,
        (
            (u + 0.003, v + 0.003),
            (u + 0.497, v + 0.003),
            (u + 0.497, v + 0.497),
            (u + 0.003, v + 0.497),
        ),
    )


VIEWS = (80, 1440, 2680, 3960, 5520, 7470)


def skyline(k, b, front):
    def block(d, off, w, height, kind):
        a, h = site(k, d, off)
        side = 1 if off > 0 else -1
        depth = 9 if height < 17 else 15
        b.box(
            a(0, side * depth / 2, -0.34), (w, depth, height + 0.34), h, lin(0x433653)
        )
        edges = (side * w / 2, -side * w / 2)
        tile(
            front,
            (
                a(edges[0], -side * 0.15, 0),
                a(edges[1], -side * 0.15, 0),
                a(edges[1], -side * 0.15, height),
                a(edges[0], -side * 0.15, height),
            ),
            kind,
        )
        x = -w / 2 - 0.09
        tile(
            front,
            (
                a(x, 0, 0),
                a(x, side * depth, 0),
                a(x, side * depth, height),
                a(x, 0, height),
            ),
            kind,
        )
        b.box(
            a(0, side * depth / 2, height),
            (w + 0.27, depth + 0.47, 0.31),
            h,
            lin(0x282947),
        )
        if d > 7300 and abs(off) > 50:
            return
        color = k.rng.choice((GOLD, 0x4FC1E1, 0xFCCEAB, 0xF05785))
        if height < 17:
            b.box(
                a(0, -side * 0.58, 3.72),
                (w - 0.63, 1.14, 0.33),
                h,
                lin(k.rng.choice((0x31303D, 0x981946, 0x34635E))),
            )
        else:
            b.box(
                a(-w * 0.5, -side * 0.1, 0.2), (0.43, 0.5, height - 0.3), h, lin(color)
            )
            b.box(
                a(0, side * depth / 2, height + 0.25),
                (w + 0.16, depth + 0.18, 0.13),
                h,
                lin(color),
            )

    for n, d in enumerate(range(-66, 8190, 26)):
        for side in (-1, 1):
            # Open the street into distinct spaces. Offset each skyline instead of mirroring it.
            if 45 < d < 260 or 3880 < d < 4136 or 5516 < d < 5650 or 7380 < d < 7620:
                continue
            u = d + side * 5
            if n % 4 != 1 or d > 5930:
                block(
                    u,
                    side * k.rng.uniform(20, 25),
                    k.rng.uniform(21, 25.7),
                    k.rng.uniform(9, 15.7),
                    2,
                )
            if d < 6030 and k.rng.random() < 0.48:
                block(
                    u + 13,
                    side * k.rng.uniform(41, 65),
                    k.rng.uniform(19, 25),
                    k.rng.uniform(26, 66),
                    k.rng.choice((0, 3)),
                )
    # Keep the skyline behind the parade route on both approaches into the square.
    for s in (-1, 1):
        for j in range(10):
            block(7385 + 26.72 * j, s * 53.7, 27.15, 10.7 + 1.91 * sin(j), 2)
    for station in (80, 3960, 5520):
        for j in range(7):
            side = -1 if j % 2 else 1
            d = station + 12 + 35 * j
            block(
                d, side * k.rng.uniform(88, 111), 31, k.rng.uniform(35, 71), j % 2 * 3
            )

    # Inland blocks set back from the three open plazas. Keep a lower,
    # leafier edge on the Chapultepec side and behind the Alameda.
    for start, end in ((48, 263), (3885, 4132), (5524, 5651)):
        for d in range(start, end, 38):
            for s in (-1, 1):
                if s == -1 and start == 48:
                    continue
                if s == 1 and 5542 < d < 5621:
                    continue
                back = 46 if d < 300 else 51
                height = k.rng.uniform(8, 13) if s == 1 or start == 5524 else 19
                block(d, back * s, 39.52, height, 2 if height < 17 else 3)
                for level in range(3):
                    a, _ = site(k, d - 7 * level, s * (116 + 14 * level))
                    b.box(
                        a(0, 0, -1),
                        (54, 21, 14 + 5 * level + k.rng.uniform(-7, 8)),
                        0,
                        lin((0x352F45, 0x59445A, 0x76586D)[level]),
                    )


def alameda(k, trees):
    # The tree line beyond the railings closes the view into the parks.
    for start, end in ((46, 269), (3890, 4146), (5510, 5654)):
        for d in range(start, end, 7):
            for side in (-1, 1):
                if side > 0 and 5552 < d < 5606:
                    continue
                for i in range(2 if d < 300 else 1):
                    place, _ = site(
                        k, d + 3 * i, side * (29 + 19 * i + k.rng.uniform(0, 6))
                    )
                    w = k.rng.uniform(4.9, 8.2)
                    z = k.rng.uniform(9.7, 16)
                    for angle in (0.68, 2.07):
                        x, y = w * cos(angle), w * sin(angle)
                        picture(
                            trees,
                            (
                                place(-x, -y, -0.15),
                                place(x, y, -0.15),
                                place(x, y, z),
                                place(-x, -y, z),
                            ),
                            UV,
                        )


def verge(k, b, people, trees):
    rail = lin(0x2A5151)
    for n, d in enumerate(range(-52, 8150, 24)):
        close = any(abs(d - x) < 66 for x in VIEWS)
        for s in (-1, 1):
            if s < 0 and 3990 < d < 4046:
                continue
            if (
                not (s < 0 and 85 < d < 134)
                and not (7444 < d < 7580 or (s > 0 and 5535 < d < 5590))
                and (n % 3 or close)
            ):
                t, _ = site(k, d + 5 * s, s * k.rng.uniform(14.35, 17.57))
                z = k.rng.uniform(7.63, 11.92)
                for theta in (0.42, 1.98):
                    x = 4.36 * cos(theta)
                    y = 4.36 * sin(theta)
                    picture(
                        trees,
                        (
                            t(-x, -y, -0.02),
                            t(x, y, -0.02),
                            t(x, y, z),
                            t(-x, -y, z),
                        ),
                        UV,
                    )
            if s < 0 and (89 < d < 114 or 7428 < d < 7504):
                continue
            u = Facade(k, b, d, -s * 13.16)
            u.box(0, 0, 0.02, 0.135, 0.135, 6.82, IRON)
            u.box(0, 0, 0.02, 0.35, 0.35, 1.18, IRON)
            u.bar((0, 0, 6.43), (s * 1.81, 0, 7.17), 0.121, 0x55596B)
            u.bar((s * 1.81, 0, 7.17), (s * 2.63, 0, 7.17), 0.104, 0x373248)
            u.box(2.49 * s, 0, 7.04, 0.66, 0.51, 0.1, LIGHT)
            u.box(2.44 * s, 0, 7.14, 0.91, 0.55, 0.09, IRON)
            if close:
                # Light pools along the far carriageway under the festival fittings.
                for j in range(8):
                    t = tau * j / 8
                    q = t + tau / 8
                    pts = (
                        u.p(2.45 * s, 0, 0.074),
                        u.p(2.45 * s + 2 * cos(t), 3 * sin(t), 0.071),
                        u.p(2.45 * s + 2 * cos(q), 3 * sin(q), 0.071),
                    )
                    b.face(pts, (lin(0x8A624B), lin(0x383449), lin(0x383449)))
            if n % 3 != 1 or close:
                a, h = site(k, d, s * k.rng.uniform(9.34, 10.12))
                # Give the people distinct depth and vary the size and direction of each row.
                for j in range(-8, 9, 8):
                    w = 3.74 if (n + j // 8 + s) % 3 else -3.73
                    z = k.rng.uniform(1.79, 2.08)
                    y = k.rng.uniform(-0.22, 0.18)
                    picture(
                        people,
                        (
                            a(j - w, y, 0.045),
                            a(j + w, y + 0.16, 0.045),
                            a(j + w, y + 0.16, z),
                            a(j - w, y, z),
                        ),
                        UV,
                    )
                for z in (0.38, 0.99):
                    b.box(a(0, -s * 0.49, z), (23.72, 0.071, 0.078), h, rail)
                for j in (-11, -6, -1, 4, 9):
                    b.box(a(j, -s * 0.49, 0.036), (0.091, 0.091, 1.14), h, rail)


def blossom(f, x, y, z, r, low, high):
    # Two stacked whorls give the cempasúchil a light, crimped centre and
    # a darker folded base. The blooms lean away from the bed in clumps.
    for j in range(8):

        def petal(u, size, rise, j=j):
            t = tau * (j + u) / 8
            return (
                x + size * r * cos(t),
                y + size * r * sin(t),
                z + r * (rise - 0.21 * cos(t) + 0.174 * sin(t)),
            )

        a = petal(0, 0.762, 0.4)
        b = petal(0.5, 1, 0.714)
        c = petal(1, 0.762, 0.4)
        f.patch(((x, y, z - 0.251 * r), a, b, c), 0x6F2412, low)
        f.patch((a, b, c, (x, y, z + 0.991 * r)), low, high)


def flowers(k, b):
    # Short blocks follow the local grade. Keep the leaves continuous under
    # the shadowed side of each bloom even at a shallow angle from the bike.
    for d in range(-30, 8090, 12):
        if 2610 < d < 2780 or 3890 < d < 4120 or 5470 < d < 5635 or 7420 < d < 7640:
            continue
        a, h = site(k, d, 5.85)
        b.box(a(0, 0, 0.034), (11.951, 1.607, 0.257), h, lin(0x71594F))
        b.box(a(0, 0, 0.26), (11.821, 1.46, 0.24), h, lin(0x27472C))
        b.box(a(0, -0.819, 0.207), (11.86, 0.04, 0.052), h, lin(0xFF9823))
        close = any(abs(d - x - 9) < 33 for x in (80, 1440))
        f = Facade(k, b, d, -5.85)
        for j in range(18):
            x = (j - 8.5) * 0.653
            rise = k.rng.uniform(0.529, 0.657)
            base, light = k.rng.choice(
                ((0xB53A04, 0xFFA01C), (0xC12806, 0xFF6D06), (0xD94208, 0xFFC920))
            )
            if close:
                for row in range(4):
                    for i in (-1, 1):
                        y = x + i * 0.161 + k.rng.uniform(-0.061, 0.061)
                        u = (row - 1.5) * 0.354 + k.rng.uniform(-0.056, 0.056)
                        bloom = k.rng.uniform(0.126, 0.226)
                        blossom(
                            f,
                            u,
                            y,
                            rise + 0.051 * k.rng.uniform(-1, 1),
                            bloom,
                            base,
                            light,
                        )
                        f.patch(
                            (
                                (u - 0.101, y, rise - 0.103),
                                (u + 0.126, y + 0.052, rise - 0.12),
                                (u + 0.221, y - 0.173, rise + 0.134),
                            ),
                            0x143C24,
                            0x6D8727,
                        )
            else:
                # One crown reads as a cluster on the long links.
                for edge in (-0.302, 0.362):
                    p = a(x, edge, rise + 0.129)
                    q = a(x - 0.379, edge - 0.397, 0.443)
                    r = a(x + 0.378, edge - 0.397, 0.443)
                    fcol, top = lin(base), lin(light)
                    b.face((q, r, p), (fcol, fcol, top))
                    b.face((q, p, a(x - 0.331, edge + 0.344, 0.5)), (fcol, top, fcol))
                    b.face((p, r, a(x + 0.316, edge + 0.36, 0.511)), (top, fcol, top))


def bunting(k, flags, b):
    # Long fixed runs between the hand-cut, moving strings. Keep the plaza
    # approaches clear, and span the entire street with a shallow cable.
    for n, d in enumerate(range(-50, 8150, 55)):
        if any(abs(d - x) < 95 for x in VIEWS) or any(
            abs(d - x) < 17
            for x in (
                472,
                1351,
                1786,
                2134,
                2976,
                3721,
                4652,
                5336,
                6086,
                7321,
                7688,
                7932,
            )
        ):
            continue
        a, h = site(k, d, 0)
        for s in (-1, 1):
            b.box(a(0, s * 10.8, -0.04), (0.082, 0.082, 7.06), h, lin(IRON))
            b.box(a(0, s * 10.8, 6.97), (0.161, 0.161, 0.151), h, lin(LIGHT))
        for j in range(-9, 9):
            x = j * 1.2
            y = x + 1.13
            z = 5.64 + 0.011 * x * x
            w = 5.64 + 0.011 * y * y
            tile(
                flags,
                (a(0, x, z - 0.84), a(0, y, w - 0.84), a(0, y, w), a(0, x, z)),
                (n + j) % 4,
            )
            b.face(
                (
                    a(0, x, z),
                    a(0, x + 1.2, w),
                    a(0, x + 1.2, w + 0.038),
                    a(0, x, z + 0.038),
                ),
                (lin(IRON),) * 4,
            )


def scenery(k):
    front = pictured(k, "ReformaFronts")
    people = pictured(k, "CalaveraCrowds")
    flags = pictured(k, "PapelPicado")
    trees = pictured(k, "ReformaTrees")
    # Reuse the Ángel material slot for directly painted stone, brass and evening lights.
    mesh = pictured(k, "AngelDorado")
    paint = Painted(k, "AngelDorado")
    skyline(k, paint, front)
    verge(k, paint, people, trees)
    alameda(k, trees)
    flowers(k, paint)
    bunting(k, flags, paint)
    leones(k, paint)
    estela(k, paint)
    reforma_towers(k, paint)
    angel(k, paint)
    palacio(k, paint)
    arcades(k, paint)
    ofrenda(k, paint)
    candles(k, paint)
    for d in (129, 1520, 2741, 5572, 7506, 7562):
        flower_gate(k, paint, d, 4.17)
    mesh.uvs.extend([(0, 0)] * len(mesh.verts))
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "terrain": {"sea": False, "rise": 0.5},
    "road_half_width": 12.4,
    "land": {"low": 0x695F65, "mid": 0x8B7F80, "high": 0x8E8583, "rock": 0x786E70},
    "sky": [0xFC995E, 0xEE767D, 0x9F5D94, 0x513D7C, 0x262458],
    "haze": 0x996886,
    "light": [0xFFD19D, 1.64],
    "fill": [0xD5C4E1, 0x917987],
    "sun_radius": 11,
    "sun_altitude": 0.22,
    "sun_azimuth": 0.63,
}
