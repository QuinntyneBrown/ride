"""The westbound Aurelia, Poggio di Sanremo and the Via Roma finish."""

import math
from itertools import pairwise

import poggio_places as places
from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 9),
    (820, 16),
    (1440, 8),
    (1890, 29),
    (2520, 12),
    (3100, 13),
    (4000, 47),
    (4820, 88),
    (5600, 117),
    (6500, 149),
    (7150, 163),
    (7500, 155),
    (8380, 91),
    (9100, 43),
    (9700, 12),
    (10600, 9),
    (11550, 8),
)


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in st) / length

    def height(d):
        d = max(0, min(d, length))
        for (a, z), (b, y) in pairwise(PROFILE):
            if d <= b:
                return z + (y - z) * smooth(a, b, d)
        return 8

    def heading(d):
        gentle = 0.19 * math.sin(d / 165) + 0.095 * math.sin(d / 82)
        bends = 0
        for a, b, sign in (
            (4230, 4510, 1),
            (4858, 4998, -1),
            (5730, 6030, 1),
            (6380, 6690, -1),
            (8170, 8300, -1),
            (8410, 8600, 1),
            (8890, 9080, -1),
        ):
            bends += sign * 2.18 * (smooth(a, a + 36, d) - smooth(b, b + 42, d))
        return gentle + bends

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(heading(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(heading(d + bc.STEP * 0.5))
    return rows, st, length, mean, 0.07


def width(d):
    return 4.35 - 1.42 * smooth(2980, 3370, d) * (1 - smooth(9390, 9740, d))


def road(r, st, length, col, bc):
    b = bc.Builder("AureliaRoad", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        j = i + 1
        l = width(p["d"])
        w = width(r.s[j]["d"])
        strips = [
            (-1.3, 1.3, 0.016, 0xA9A79A),
            (-1, 1, 0.055, 0x6A6C69),
            (-0.97, -0.945, 0.067, 0xDFDFCB),
            (0.945, 0.97, 0.067, 0xDFDFCB),
        ]
        d = p["d"]
        if 1728 <= d < 1788 or 1876 <= d < 1936:
            # Bake soft light bands from each open bay into the asphalt.
            strips[1] = (-1, 1, 0.055, 0x515351)
            strips.append((-0.012, 0.012, 0.069, 0xE1DFD2))
        elif (d < 3000 or 9700 < d < 11310) and i % 4 == 0:
            strips.append((-0.012, 0.012, 0.069, 0xE1DFD2))
        for a, e, z, c in strips:
            b.quad(
                r.at(i, l * a, z),
                r.at(j, w * a, z),
                r.at(j, w * e, z),
                r.at(i, l * e, z),
            )
            b.colours.extend([lin(c)] * 4)
    b.build(col)


def flyover(d):
    """The descent passes beneath its own road at two different levels."""
    return 8090 <= d <= 8134 or 8210 <= d <= 8246


def land(r, col, theme, bc):
    ground = bc.Builder("Riviera terraces", "terrain")
    ground.colours = []
    sea = bc.Builder("LigurianSea", "terrain")
    sea.colours = []

    def height(x, y):
        _, i, dist = r.tree.find((x, y, 0))
        p = r.s[i]
        rise = p["z"]
        left = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        edge = smooth(12, 105 + 2.1 * rise, dist)
        sea_side = smooth(-46, 46, y - p["y"])
        inland = 32 + 12 * math.sin(x / 169)
        z = rise + (inland * (1 - sea_side) - (rise + 3.1) * sea_side) * edge
        # The opening road runs on a narrow sea wall. Let the water meet it.
        if p["d"] < 3080:
            tide = smooth(1, 14, left) * (1 - smooth(2780, 3080, p["d"]))
            z -= tide * (z + 4)
        # Use the lower envelope at the two grade separations. Interpolating the
        # nearest road alone creates tall spikes through the descending lane.
        if 6300 < x < 6900:
            for _, j, gap in r.tree.find_range((x, y, 0), 65):
                z = min(z, r.s[j]["z"] + 0.25 * max(0, gap - 18))
        return z - 2.18

    xmin = int(min(p["x"] for p in r.s)) - 190
    xmax = int(max(p["x"] for p in r.s)) + 220
    ymin = int(min(p["y"] for p in r.s)) - 190
    ymax = int(max(p["y"] for p in r.s)) + 220
    step = 14
    for x in range(xmin, xmax, step):
        for y in range(ymin, ymax, step):
            points = [
                (a, v, height(a, v))
                for a, v in ((x, y), (x + step, y), (x + step, y + step), (x, y + step))
            ]
            ground.quad(*points)
            for a, v, z in points:
                ground.colours.append(
                    lin(
                        (0xA49B7D if z < 2.9 else 0x6A7D48)
                        + int(6 * math.sin(a / 101 + v / 58)) * 0x010101
                    )
                )
        # The deeper offshore band loses the shimmering green of the shallows.
        for a, b, c, d in (
            (ymin, 60, 0x438D94, 0x278E9E),
            (60, 290, 0x278E9E, 0x1E5A85),
            (290, ymax + 2400, 0x1E5A85, 0x244F77),
        ):
            sea.quad(
                (x, a, 0.06), (x + step, a, 0.06), (x + step, b, 0.06), (x, b, 0.06)
            )
            sea.colours.extend([lin(c), lin(c), lin(d), lin(d)])

    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        j = i + 1
        left = width(d) * 1.3
        end = width(r.s[j]["d"]) * 1.3
        bridge = flyover(d + 2)
        if bridge:
            ground.quad(
                r.at(i, left, -0.9),
                r.at(i, -left, -0.9),
                r.at(j, -end, -0.9),
                r.at(j, end, -0.9),
            )
            ground.colours.extend([lin(0x655F55)] * 4)
        for side in (-1, 1):
            sea_wall = side == 1 and d < 2980
            drop = -0.9 if bridge else -p["z"] - 2 if sea_wall else -6
            run = 0 if bridge else 2 if sea_wall else 3
            tint = lin(0xB4A88F if bridge else 0x928A73 if sea_wall else 0x829053)
            ground.quad(
                r.at(i, side * left),
                r.at(j, side * end),
                r.at(j, side * (end + run), drop),
                r.at(i, side * (left + run), drop),
            )
            ground.colours.extend([tint, tint, lin(0x615948), lin(0x5F624C)])
    ground.build(col)
    sea.build(col)
    return None, height


def scenery(k):
    art = Painted(k)
    names = (
        "RivieraVillas",
        "ViaRomaShops",
        "PoggioStone",
        "FlowerRows",
        "RivieraPalms",
        "PoggioTifosi",
        "RivieraSigns",
    )
    villas, shops, stone, flowers, palms, fans, signs = [pictured(k, n) for n in names]
    ochre, pink, cream, red, green, metal = [
        lin(c) for c in (0xE6C394, 0xD6AE97, 0xE8DEBA, 0xA76955, 0x52775F, 0x858E8D)
    ]
    front, bells, olives, rockface = [
        pictured(k, n)
        for n in ("SanremoChiesa", "PoggioBelfry", "LigurianOlives", "LigurianRock")
    ]

    def tile(mesh, points, u=1, v=1):
        picture(mesh, points, ((0, 0), (u, 0), (u, v), (0, v)))

    def panel(at, mesh, x, y, z, w, h, angle, j, n):
        dx = 0.5 * w * math.cos(angle)
        dy = 0.5 * w * math.sin(angle)
        u = j / n
        picture(
            mesh,
            (
                at(x - dx, y - dy, z),
                at(x + dx, y + dy, z),
                at(x + dx, y + dy, z + h),
                at(x - dx, y - dy, z + h),
            ),
            (
                (u + 0.001, 0),
                (u + 1 / n - 0.001, 0),
                (u + 1 / n - 0.001, 1),
                (u + 0.001, 1),
            ),
        )

    def wall(d, e, side, high):
        v = 7.45 if d < 780 else side * (width(d) + 0.58)
        a, _ = site(k, d, v)
        b, _ = site(k, e, v)
        w = 0.25
        for n in (-1, 1):
            tile(
                stone,
                (
                    a(0, n * w, -1.1),
                    b(0, n * w, -1.1),
                    b(0, n * w, high),
                    a(0, n * w, high),
                ),
                (e - d) / 3.0,
                (high + 1.1) / 1.6,
            )
        art.face(
            (a(0, -w, high), b(0, -w, high), b(0, w, high), a(0, w, high)), (cream,) * 4
        )

    for d in range(-60, 11600, 8):
        if d < 2810 and not (1720 <= d < 1792 or 1864 <= d < 1944):
            wall(d, d + 8, 1, 0.41 if d < 780 else 0.68)
        if 3120 < d < 9630:
            if 7100 < d < 7230 or 8070 < d < 8140 or 8200 < d < 8252:
                continue
            side = 1 if 8100 < d < 8840 else -1
            wall(d, d + 8, side, 1.45 if side == 1 else 0.91)

    def house(d, v, facades, j):
        at, h = site(k, d, v)
        side = 1 if v > 0 else -1
        length = 10.94
        height = 7.25 + j * 1.15
        art.box(
            at(0, side * 3.72, -7),
            (length, 7.44, height + 7),
            h,
            (ochre, pink, cream)[j % 3],
        )
        art.roof(at(0, side * 3.72, height), length + 0.25, 7.73, 1.55, h, red)
        u = j / 4
        tilepts = (
            at(-length / 2, -side * 0.018, 0),
            at(length / 2, -side * 0.018, 0),
            at(length / 2, -side * 0.018, height),
            at(-length / 2, -side * 0.018, height),
        )
        picture(
            facades,
            tilepts,
            ((u + 0.001, 0), (u + 0.249, 0), (u + 0.249, 1), (u + 0.001, 1)),
        )

        art.box(
            at(0, side * 3.72, height - 0.19), (length + 0.15, 7.72, 0.26), h, cream
        )
        for y in (1.74, 5.47):
            for z in (1.15, 4.31):
                art.box(
                    at(-length / 2 - 0.06, side * y, z), (0.13, 1.38, 2.17), h, cream
                )
                art.box(
                    at(-length / 2 - 0.136, side * y, z + 0.12),
                    (0.09, 1.18, 1.91),
                    h,
                    places.SHUTTER,
                )

    for d in range(-46, 11758, 11):
        for side in (-1, 1):
            town = d < 690 or 6890 < d < 7390 or d > 10770
            if side > 0 and (d < 690 or 7110 < d < 7240):
                continue
            if not town:
                if side > 0 or d % 187 or not (3120 < d < 6880 or 9200 < d < 10770):
                    continue
                if abs(k.s[k.road.index(d)]["k"]) > 0.005 or 4770 < d < 4900:
                    continue
            v = side * (width(d) + 3.4)
            if 11372 < d < 11519:
                if 11447 < d < 11470:
                    continue
                at, yaw = site(k, d, v)
                places.palazzo(
                    art, at, yaw, side, (side < 0) == (d < 11485), 3 + (d % 3 == 0)
                )
            else:
                house(d, v, shops if d > 10770 else villas, k.rng.randrange(4))

    for d in range(-20, 11590, 29):
        if 780 < d < 10460 or 11391 < d < 11478:
            continue
        side = 1 if d < 780 else (-1 if d % 2 else 1)
        at, _ = site(k, d, side * (width(d) + 2.28))
        high = k.rng.uniform(7.7, 11.8)
        j = k.rng.randrange(4)
        for ang in (1.5, 0.34):
            panel(at, palms, 0, 0, 0, high * 0.8, high, ang, j, 4)
    for d in (91, 116, 11382):
        at, h = site(k, d)
        for j in range(7):
            art.box(at(0, (j - 3) * 1.14, 0.075), (2.05, 0.59, 0.022), h, cream)
    for d in range(-68, 11760, 4):
        for side in (-1, 1):
            if not (d < 740 or 6890 < d < 7390 or d > 10770):
                continue
            if side == 1 and (d < 740 or 7152 < d < 7208):
                continue

            def pavement(s, v, z, side=side):
                return k.road.pos(s, side * (width(s) + v), z)

            art.face(
                (
                    pavement(d, 0.16, 0.14),
                    pavement(d + 4, 0.16, 0.14),
                    pavement(d + 4, 4.07, 0.14),
                    pavement(d, 4.07, 0.14),
                ),
                (cream, cream, places.WALL, places.WALL),
            )
            for v in (0.16, 4.07):
                art.face(
                    (
                        pavement(d, v, 0.14),
                        pavement(d + 4, v, 0.14),
                        pavement(d + 4, v, -4),
                        pavement(d, v, -4),
                    ),
                    (cream, cream, places.WALL, places.WALL),
                )
    # Two overlapping promontories beyond the gallery at Capo Mele.
    for d, v, length, reach, up in (
        (2260, 376, 247, 124, 46),
        (2730, 590, 389, 134, 68),
    ):
        at, h = site(k, d, v)
        base = -k.road.pos(d)[2]
        for j in range(33):
            a = j * math.tau / 33
            b = (j + 1) * math.tau / 33

            def ridge(t, scale, z, at=at, length=length, reach=reach, base=base):
                return at(
                    length * 0.5 * scale * math.cos(t),
                    reach * scale * math.sin(t),
                    base + z,
                )

            pts = (
                ridge(a, 1, -2),
                ridge(b, 1, -2),
                ridge(b, 0.62, up * 0.66),
                ridge(a, 0.62, up * 0.66),
            )
            art.face(pts, (lin(0x8D8E76), lin(0xA7A18D), lin(0x919672), lin(0x728364)))
            art.face(
                (
                    ridge(a, 0.62, up * 0.66),
                    ridge(b, 0.62, up * 0.66),
                    at(0, 0, base + up),
                ),
                (green, green, lin(0x8F9B73)),
            )
    for d in range(1600, 2688, 8):
        # The cliff follows the shore line, preserving the scale of the bedding.
        p0 = k.road.pos(d, 5.72, -0.29)
        p1 = k.road.pos(d + 8, 5.72, -0.29)

        def shore(s):
            x, y, _ = k.road.pos(s, 11.25 + math.sin(s * 0.26))
            return x, y, -1.1

        tile(rockface, (shore(d), shore(d + 8), p1, p0), 1.25, 1.55)
    places.shore(k, art)
    places.capes(k, art)
    places.nursery(k, art, flowers, tile)
    # The Duca d'Aosta turn and its roadside sanctuary.
    at, h = site(k, 4854, -4.39)
    art.box(at(0, 0, -0.22), (0.11, 0.11, 2.88), h, metal)
    panel(at, signs, 0, 0, 1.72, 2.59, 0.86, -math.pi / 2, 0, 3)
    at, h = site(k, 5420, -16)
    art.box(at(6, 0, -9), (12, 7.51, 16.28), h, cream)
    art.roof(at(6, 0, 7.28), 12.4, 7.7, 1.85, h, red)
    panel(at, front, -0.11, 0, 0.03, 7.62, 8.85, -math.pi / 2, 0, 1)
    places.piazza(k, art)
    places.margherita(k, art)
    at, h = site(k, 7180, 14)
    art.box(at(9.6, 7.35, -0.34), (3.8, 3.8, 17.35), h, ochre)
    for side in (-1, 1):
        art.box(at(9.6 + side * 1.91, 7.35, 13.02), (0.08, 1.2, 2.83), h, lin(0x555A50))
        art.box(
            at(9.6, 7.35 + side * 1.91, 13.02), (1.20, 0.08, 2.83), h, lin(0x555A50)
        )
    for n in range(32):
        a = math.tau * n / 32
        b = math.tau * (n + 1) / 32

        def face(t, r):
            return at(7.64, 7.35 + r * math.cos(t), 11.56 + r * math.sin(t))

        art.face((at(7.64, 7.35, 11.56), face(a, 1.06), face(b, 1.06)), (cream,) * 3)
    beam(art, at(7.60, 7.35, 11.56), at(7.60, 7.21, 12.38), 0.07, 0.08, metal)
    beam(art, at(7.59, 7.35, 11.56), at(7.59, 7.91, 11.73), 0.08, 0.08, metal)
    art.box(at(9.6, 7.35, 16.53), (4.34, 4.34, 0.56), h, cream)
    for j in range(4):
        a = j * math.pi / 2 + math.pi / 4
        b = a + math.pi / 2
        art.face(
            (
                at(9.6 + 3.12 * math.cos(a), 7.35 + 3.12 * math.sin(a), 17.04),
                at(9.6 + 3.12 * math.cos(b), 7.35 + 3.12 * math.sin(b), 17.04),
                at(9.6, 7.35, 21.03),
            ),
            (red, red, ochre),
        )
    for side in (-1, 1):
        panel(at, bells, 9.6 + side * 1.99, 7.35, 8.82, 3.84, 7.76, math.pi / 2, 0, 1)
        panel(at, bells, 9.6, 7.35 + side * 1.99, 8.82, 3.84, 7.76, 0, 0, 1)
    places.bend(k, art)
    for d in range(1500, 9580, 14):
        if 1690 < d < 1970 or 7082 < d < 7245 or 8010 < d < 8650 or 4780 < d < 4900:
            continue
        for side in (-1, 1):
            if side == 1 and d < 2950:
                continue
            v = side * k.rng.uniform(15, 42)
            at, h = site(k, d, v)
            x, y, z = at(0, 0)
            if not k.road.clear_of_road(x, y, 10, k.road.index(d)):
                continue
            floor = k.height_at(x, y) - z - 0.37
            high = k.rng.uniform(4.2, 9.1)
            tree = k.rng.randrange(2)
            for angle in (0.51, 1.77):
                panel(
                    at,
                    olives,
                    0,
                    0,
                    floor,
                    high * (0.98 if tree == 0 else 0.8),
                    high,
                    angle,
                    tree,
                    2,
                )
    for d in list(range(6980, 7280, 4)) + list(range(11140, 11590, 4)):
        for side in (-1, 1):
            at, h = site(k, d, side * (width(d) + 0.74))
            for height in (0.28, 1.08):
                beam(art, at(-2, 0, height), at(2, 0, height), 0.065, 0.065, metal)
            for x in (-1.8, -0.5, 0.8):
                beam(art, at(x, 0, 0.09), at(x, 0, 1.08), 0.044, 0.044, metal)
    for d in list(range(6980, 7280, 2)) + list(range(11140, 11590, 2)):
        for side in (-1, 1):
            if 7148 < d < 7190 and side == 1:
                continue
            at, h = site(k, d, side * (width(d) + 1.56))
            for row in range(2 if 11290 < d < 11505 or 7120 < d < 7220 else 1):
                panel(
                    at,
                    fans,
                    0.77 * row,
                    side * 0.68 * row,
                    0.12,
                    2.19,
                    1.84 + k.rng.uniform(-0.06, 0.15),
                    k.rng.uniform(0.64, 1.35),
                    k.rng.randrange(4),
                    4,
                )
    places.finish(k, art)
    capes = pictured(k, "LigurianCapes")
    # The headlands on the descent clear the lower road at the crossing.
    # The old panel at 8570 projected across the approach to the summit.
    ax, ay, az = k.road.pos(8380)
    tx, ty, _ = k.road.pos(8423, 19)
    dx, dy = tx - ax, ty - ay
    leg = math.hypot(dx, dy)
    dx /= leg
    dy /= leg
    for j in range(44):
        u = j / 44
        v = (j + 1) / 44

        def skyline(t, q):
            side = (t - 0.43) * 1250
            return (
                ax + dx * 575 - dy * side,
                ay + dy * 575 + dx * side,
                az - 68 + q * 215,
            )

        picture(
            capes,
            (skyline(u, 0), skyline(v, 0), skyline(v, 1), skyline(u, 1)),
            ((u, 0), (v, 0), (v, 1), (u, 1)),
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.35,
    "land": {"mid": 0x839266},
    "sky": [0xDBEBEA, 0xB5D8EB, 0x8FC2DE, 0x65A3CE, 0x4888BC],
    "haze": 0xC6D9DA,
    "light": [0xFFEBCA, 2.15],
    "fill": [0xC6DFE8, 0xA7A18F],
    "sun_radius": 7,
    "sun_altitude": 0.78,
    "sun_azimuth": -0.89,
}
