"""Crater Rim Drive: rope lava, sulphur banks, Nāhuku and the Halemaʻumaʻu overlook."""

import math
import sys

from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.19 * math.sin(d / 270)
        + 0.11 * math.sin(d / 97)
        + 0.39 * (smooth(5360, 5600, d) - smooth(5740, 5930, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length
    sections = []
    z = 1060
    for s in stages:
        grade = (s["level"] - mean) * 0.009
        sections.append((s["from"], s["to"], z, grade))
        z += grade * (s["to"] - s["from"])
    x = y = 0
    out = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, h, g = next((row for row in sections if d < row[1]), sections[-1])
        out.append(
            {
                "x": x,
                "y": y,
                "z": h + g * (max(a, min(b, d)) - a),
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "d": d,
                "g": g * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + 0.5 * bc.STEP))
        y += bc.STEP * math.sin(bearing(d + 0.5 * bc.STEP))
    return out, stages, length, mean, 0.9


def road(r, stages, length, col, theme):
    bc = sys.modules[type(r).__module__]
    asphalt = bc.Builder("Road", "asphalt")
    asphalt.colours = []
    stripes = bc.Builder("RoadPaint", "paint")
    stripes.colours = []
    for i in range(len(r.s) - 1):
        for a, b, h, c, mesh in (
            (-3.4, 3.4, 0, 0x575457, asphalt),
            (-0.16, -0.055, 0.028, 0xD7AA37, stripes),
            (0.055, 0.16, 0.028, 0xD7AA37, stripes),
            (-3.16, -3.07, 0.023, 0xBFBCAD, stripes),
            (3.07, 3.16, 0.023, 0xBFBCAD, stripes),
        ):
            # Break the paint where the oldest surface has split.
            distance = r.s[i]["d"]
            if mesh is stripes and 35 < distance < 202 and int(distance) % 27 in (0, 4):
                continue
            mesh.quad(
                r.at(i, a, h), r.at(i + 1, a, h), r.at(i + 1, b, h), r.at(i, b, h)
            )
            mesh.colours.extend([lin(c)] * 4)
    asphalt.build(col)
    stripes.build(col)


# Heights on the near bank follow the road. Down in the pit they
# converge on a common datum, cut by the lava surface at 974 m.
# The regular shelves interrupt the light at irregular intervals.
BENCHES = (
    (5, 0),
    (10, 0.17),
    (19, 0.21),
    (25, 0.38),
    (43, 0.42),
    (48, 0.55),
    (72, 0.59),
    (87, 0.75),
    (115, 0.81),
    (143, 0.99),
    (177, 1.0),
    (334, 1.0),
    (402, 0.97),
    (450, 0.83),
    (489, 0.81),
    (510, 0.63),
    (560, 0.6),
    (608, 0.42),
    (678, 0.38),
    (709, 0.23),
    (782, 0.2),
    (820, -0.04),
    (950, -0.08),
    (1330, -0.17),
)
VENTS = (
    (1526, -7.2),
    (1556, -10.8),
    (1594, -6.7),
    (2638, -7.85),
    (2661, -11.5),
    (2683, -8.2),
)


def height(d, off):
    apron = smooth(3.5, 24, abs(off))
    undulation = (
        0.61 * math.sin(d / 18 + off / 13)
        + 0.38 * math.cos(off / 5 - d / 27)
        + 0.7 * math.sin(d / 65 + off / 17)
    )
    if off < 0 and (1430 < d < 1650 or 2500 < d < 2740):
        # Leveled openings in the heath for the path and steam vents.
        undulation *= smooth(16, 31, -off)
    cones = smooth(25, 86, abs(off)) * (
        2.1 + 1.05 * math.sin(d / 69 + off * 0.057) + 1.87 * math.sin(d / 31 + off / 37)
    )
    return -0.15 + undulation * apron + cones


def surface(r, d, off):
    return r.pos(d, off, height(d, off))


def lip(r, d):
    bank = smooth(5060, 5500, d) * (1 - smooth(7730, 7890, d))
    x, y, z = surface(r, d, 5)
    for off, depth in BENCHES:
        reach = smooth(7, 72, off)
        # Shore is in world space. Translating along local normals
        # would make the benches cross each other on the inside bend.
        bend = reach * (
            11 * math.sin(d / 72 + off / 59) + 6 * math.cos(d / 44 + off / 49)
        )
        weather = math.sin(d / 19 + off / 71) + 0.62 * math.sin(d / 8 + off / 11)
        h = z - bank * ((z - 950) * depth + reach * weather * 2.5)
        if bank < 1:
            h += (1 - bank) * (height(d, off) - height(d, 5))
        if off > 800:
            h += bank * (9 + 5.5 * math.sin(d / 80) + 1.7 * math.cos(d / 21))
        yield (x, y + off - 5 + bend, h)


def paint(d, off):
    if 3390 < d < 4330:
        return 0x38372C
    if 1440 < d < 1660:
        return 0x675142 if off < 0 else 0x514542
    if 2500 < d < 2750 and off < 0:
        return 0x896347
    return 0x353137 if math.sin(d / 124 + off / 16) > 0.05 else 0x49414A


def land(r, col, theme, bc):
    terrain = bc.Builder("KilaueaBasalt", "terrain")
    terrain.colours = []
    rim = bc.Builder("CalderaWalls", "terrain")
    rim.colours = []
    rim.uvs = []
    offsets = (-620, -225, -112, -49, -28, -17, -10, -7, -4, -3.38, 0, 3.38, 4, 5)
    previous = None
    for d in range(-80, 7901, 8):
        # Keep the road seam attached and the nearby verge dark.
        row = [
            surface(r, d, o) if abs(o) > 3.4 else r.pos(d, o, -0.022) for o in offsets
        ]
        walls = list(lip(r, d))
        if previous:
            prev, far = previous
            for j, o in enumerate(offsets[:-1]):
                c = lin(paint(d, o))
                terrain.quad(prev[j], row[j], row[j + 1], prev[j + 1])
                terrain.colours.extend([c] * 4)
            for j, (o, _) in enumerate(BENCHES[:-1]):
                inner = 5060 < d and o >= 5
                target = rim if inner else terrain
                target.quad(far[j], walls[j], walls[j + 1], far[j + 1])
                if not inner:
                    target.colours.extend([lin(paint(d, o))] * 4)
                    continue

                # Use different portions of the local wall texture on talus
                # and on the high headwalls behind the lake.
                def cliff(d0, i):
                    level = BENCHES[i][1]
                    band = 0.5 + 0.5 * math.cos(d0 / 37 + i * 0.45)
                    light = lin(0xF0BB91 if level > 0.68 else 0xCDBBC3)
                    dark = lin(0xB17269 if level > 0.68 else 0x9293A8)
                    # Tie the near wall to the ravelling talus. Shorter UV
                    # intervals show some texture below a foreshortened lip.
                    scale = 479
                    rim.uvs.append(
                        (
                            d0 / scale + 0.024 * math.cos(d0 / 147 + i * 0.27),
                            0.832
                            - 0.68 * level
                            + (0.21 if i == 11 else 0.11 if i == 12 else 0),
                        )
                    )
                    rim.colours.append(
                        tuple(a + (b - a) * band for a, b in zip(dark, light))
                    )

                cliff(d - 8, j)
                cliff(d, j)
                cliff(d, j + 1)
                cliff(d - 8, j + 1)
        previous = row, walls
    terrain.build(col)
    rim.build(col)
    return None, lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.15


def shield(k):
    # Cloud-softened shield. The horizon remains low, but has enough
    # vertical relief to distinguish a line of foothills and the summit.
    sky = type(k.B["terrain"])("MaunaLoaShield", "terrain")
    sky.colours = []
    k.B["MaunaLoaShield"] = sky
    art = Painted(k, "MaunaLoaShield")
    # Three low ridges extend below the near flow. These are silhouettes
    # seen all along the ride, including where the verge is drawn in tiles.
    for layer in range(3):
        previous = None
        bottom = lin((0x463947, 0x393142, 0x322B37)[layer])
        crest = lin((0x70617D, 0x544563, 0x423847)[layer])
        for j in range(385):
            a = math.tau * j / 384
            t = a + 0.84 * layer
            x = 3930 + (6090 - layer * 662) * math.cos(a)
            y = 31 + (2450 - layer * 346) * math.sin(a)
            z = (
                1135
                - layer * 32
                + 15 * math.cos(7 * t)
                + 11 * math.cos(19 * t)
                + 4 * math.sin(47 * t)
                + 2 * math.cos(131 * t)
            )
            upper = (x, y, z)
            foot = (x, y, 735)
            if previous:
                art.face(
                    (previous[0], previous[1], upper, foot),
                    (bottom, crest, crest, bottom),
                )
            previous = foot, upper
    cx, cy, cz = 9980, 2590, 1040
    previous = None
    for radius, rise in (
        (1, -140),
        (0.82, 4),
        (0.61, 59),
        (0.4, 123),
        (0.18, 190),
        (0, 211),
    ):
        ring = []
        for i in range(84):
            a = math.tau * i / 84
            r = radius * (1 + 0.046 * math.sin(a * 5) + 0.022 * math.cos(a * 11))
            ring.append(
                (
                    cx + 3570 * r * math.cos(a),
                    cy + 2010 * r * math.sin(a),
                    cz + rise + r * 14 * math.cos(a * 9),
                )
            )
        if previous:
            for i in range(84):
                end = (i + 1) % 84
                tint = lin(
                    (0x594D66, 0x655973, 0x685C77, 0x71647E)[
                        int((0.5 + 0.495 * math.sin(i * 0.37 + radius)) * 4)
                    ]
                )
                art.face(
                    (previous[i], previous[end], ring[end], ring[i]),
                    (lin(0x5A546C), tint, tint, tint),
                )
        previous = ring
    # Older, cool lava surrounded by active liquid. Keep the bases below
    # the lake and catch a red reflection low on the eroded rim.
    for d, off, length, width, high in (
        (5910, 271, 43, 18, 6),
        (6020, 198, 16, 11, 3),
        (6480, 253, 75, 24, 11),
        (6800, 280, 25, 8, 5),
        (7500, 259, 51, 17, 9),
        (7580, 211, 19, 10, 3),
    ):
        x, y, _ = k.road.pos(d)
        last = []
        prev = lin(0x6D2520)
        for radius, z, colour in (
            (1.3, -10, 0x6D2520),
            (1, 0.5, 0xBE4629),
            (0.85, high * 0.42, 0x422A33),
            (0.51, high, 0x322838),
            (0, high * 0.72, 0x4D3A45),
        ):
            ring = []
            for i in range(22):
                a = math.tau * i / 22
                avg = radius * (1 + 0.12 * math.sin(a * 7) + 0.08 * math.cos(5 * a))
                ring.append(
                    (
                        x + length * avg * math.cos(a),
                        y + off + width * avg * math.sin(a),
                        974 + z + radius * math.sin(3 * a),
                    )
                )
            if last:
                for j in range(22):
                    if not radius:
                        art.face(
                            (last[j - 1], last[j], ring[j]), (prev, prev, lin(colour))
                        )
                    else:
                        art.face(
                            (last[j - 1], last[j], ring[j], ring[j - 1]),
                            (prev, prev, lin(colour), lin(colour)),
                        )
            last = ring
            prev = lin(colour)


def rock(art, rng, centre, radius, width, rise, low, high, sides=7):
    """An asymmetric clinker or spatter block sunk below the local grade."""
    x, y, z = centre
    base = []
    top = []
    skew = radius * rng.uniform(-0.28, 0.28)
    for i in range(sides):
        a = math.tau * i / sides
        dx = radius * math.cos(a) * rng.uniform(0.81, 1.17)
        dy = width * math.sin(a) * rng.uniform(0.76, 1.21)
        base.append((x + dx, y + dy, z - 0.24 * rise - 0.06))
        top.append(
            (x + skew + dx * 0.66, y + dy * 0.55, z + rise * rng.uniform(0.34, 0.89))
        )
    crown = x + skew, y + 0.3 * width, z + rise
    dark = lin(low)
    light = lin(high)
    side = tuple(a * 0.56 + b * 0.44 for a, b in zip(dark, light))
    for i in range(sides):
        shade = light if i % 4 == 0 else side
        art.face((base[i - 1], base[i], top[i], top[i - 1]), (dark, dark, shade, side))
        art.face((top[i - 1], top[i], crown), (shade, side, light))


def lobe(art, road, d, off, size):
    # The crests curl across the head of a flow. A cooler highlight
    # along their outside lip separates them from the crumpled toes.
    sign = 1 if off > 0 else -1
    for fold in range(3 + int(2.47 * abs(math.sin(d)))):
        previous = None
        for j in range(9):
            t = (j - 4) * 0.36 + 0.26 * math.sin(d)
            x = d + size * (1.24 * math.sin(t) + (0.1 + 0.26 * math.cos(d)) * fold)
            y = off + sign * size * (
                0.39 * fold - 0.74 * math.cos(t) + 0.074 * math.sin(fold + d + 3 * t)
            )
            h = height(x, y)
            top = (
                size
                * (0.044 + 0.16 * math.cos(t))
                * (1 + 0.11 * math.sin(fold * 0.6 + t * 4))
            )
            cross = (
                road.pos(x, y - 0.12 * sign * size, h - 0.085),
                road.pos(x, y + 0.09 * sign * size, h + top),
                road.pos(x, y + 0.18 * sign * size, h + top * 0.88),
                road.pos(x, y + 0.47 * sign * size, h - 0.08),
            )
            if previous:
                colours = (lin(0x27242E), lin(0x696471), lin(0x49434D), lin(0x302F39))
                for k in range(3):
                    a, b = colours[k : k + 2]
                    art.face(
                        (previous[k], cross[k], cross[k + 1], previous[k + 1]),
                        (a, a, b, b),
                    )
            previous = cross


def flows(art, k):
    rng = k.rng
    for side in (-1, 1):
        for start, stop in (
            (-55, 1440),
            (1650, 2495),
            (2740, 3400),
            (4310, 5130),
            (5130, 7770),
        ):
            if side > 0 and start >= 5130:
                continue
            d = start
            while d < stop:
                # Large interlocking ropes on one verge and a bank of
                # sharper fragments opposite. Leave gaps for recolonisation.
                if side * math.cos((d - 80) / 105) > 0.19:
                    scale = rng.uniform(0.68, 2.46)
                    lobe(
                        art,
                        k.road,
                        d,
                        side * (4.15 + scale + rng.uniform(0, 2.18)),
                        scale,
                    )
                    d += rng.uniform(3.2, 6.4)
                else:
                    for _ in range(rng.randint(4, 9)):
                        scale = rng.uniform(0.33, 1.41)
                        point = surface(
                            k.road,
                            d + rng.uniform(-2, 3),
                            side * (3.88 + scale * 1.48 + rng.uniform(0, 4)),
                        )
                        rock(
                            art,
                            rng,
                            point,
                            scale,
                            0.8 * scale,
                            scale * rng.uniform(0.44, 1.24),
                            0x181721,
                            rng.choice((0x554F54, 0x655C5E, 0x765C4D)),
                            5,
                        )
                    d += rng.uniform(4, 8)
    # Rubble and interlocked ropes have different scales. Put the smaller
    # chips in the seams close to the stripe on the old blacktop.
    for start, stop in ((-35, 196), (3663, 3860), (5430, 5816), (7060, 7380)):
        for i in range(round((stop - start) * 1.26)):
            seam = rng.uniform(start, stop)
            side = -1 if seam > 5000 else rng.choice((-1, 1))
            for j in range(rng.randint(2, 5)):
                size = rng.uniform(0.064, 0.34)
                off = side * rng.uniform(3.64 + size * 1.4, 5.74)
                rock(
                    art,
                    rng,
                    surface(k.road, seam + rng.uniform(-0.77, 0.77), off),
                    size,
                    size * 0.79,
                    size * rng.uniform(0.48, 1.15),
                    0x201C25,
                    rng.choice((0x685E63, 0x473B44, 0x857979)),
                    4,
                )
    # Hard, basalt shoulders and reflectors punctuate the exposed stretches.
    for d in range(37, 7670, 61):
        if 1420 < d < 1650 or 2500 < d < 2730 or 3480 < d < 4270:
            continue
        for side in (-1, 1):
            off = side * 3.98
            art.box(
                k.road.pos(d, off, -0.29),
                (0.096, 0.105, 0.92),
                bearing(d),
                lin(0xAAABA1),
            )
            art.box(
                k.road.pos(d, off, 0.43), (0.101, 0.11, 0.22), bearing(d), lin(0x393338)
            )
            art.box(
                k.road.pos(d, off, 0.49),
                (0.118, 0.115, 0.092),
                bearing(d),
                lin(0xFAE4B6),
            )


def beam(art, start, end, width, h, colour):
    x, y, z = start
    a, b, c = end
    angle = math.atan2(b - y, a - x)
    dx = math.sin(angle) * width * 0.5
    dy = -math.cos(angle) * width * 0.5
    top = lin(colour)
    shade = tuple(i * 0.55 for i in top[:3]) + (1,)
    p0 = x - dx, y - dy, z + h
    p1 = x + dx, y + dy, z + h
    p2 = a + dx, b + dy, c + h
    p3 = a - dx, b - dy, c + h
    art.face((p0, p1, p2, p3), (top,) * 4)
    art.face(
        ((x - dx, y - dy, z), p0, p3, (a - dx, b - dy, c)), (shade, top, top, shade)
    )
    art.face(
        ((x + dx, y + dy, z), p1, p2, (a + dx, b + dy, c)), (shade, top, top, shade)
    )


def walk(art, road, path, width, timber):
    # Path points hold (distance along course, sideways offset, absolute
    # elevation relative to that point on the rider's grade).
    previous = None
    for index, (d, y, z) in enumerate(path):
        before = path[max(0, index - 1)]
        after = path[min(index + 1, len(path) - 1)]
        a = math.atan2(after[1] - before[1], after[0] - before[0])

        def step(offset, delta=0, d=d, a=a, y=y, z=z):
            return road.pos(
                d - math.sin(a) * offset, y + math.cos(a) * offset, z + delta
            )

        sides = [step(v * width * 0.5) for v in (-1, 1)]
        if previous:
            left, right = previous
            if timber:
                length = math.dist(left, sides[0])
                n = max(1, round(length / 0.24))
                for i in range(n):

                    def at(a, b, t):
                        return tuple(x + (y - x) * t for x, y in zip(a, b))

                    colour = lin(
                        (0xB78A61, 0xC0946C, 0xD4A479, 0xBD916B)[(i + index) % 4]
                    )
                    t, u = i / n, (i + 0.955) / n
                    art.face(
                        (
                            at(left, sides[0], t),
                            at(right, sides[1], t),
                            at(right, sides[1], u),
                            at(left, sides[0], u),
                        ),
                        (colour,) * 4,
                    )
            else:
                art.face((left, right, sides[1], sides[0]), (lin(0x8F7E6B),) * 4)
            for last, current in zip(previous, sides):
                x0, y0, z0 = last
                x, y, h = current
                if timber:
                    beam(
                        art, (x0, y0, z0 - 0.22), (x, y, h - 0.22), 0.14, 0.27, 0xAB795A
                    )
                for at in (0.41, 0.84):
                    beam(
                        art,
                        (x0, y0, z0 + at),
                        (x, y, h + at),
                        0.087,
                        0.095,
                        0xCFA479 if timber else 0x986F59,
                    )
        for side in (-1, 1):
            post = step(side * width * 0.5, -0.89)
            art.box(
                post,
                (0.14, 0.14, 1.9),
                a + bearing(d),
                lin(0x92694C if timber else 0x78534A),
            )
        previous = sides


def fissure(art, road, rng, d, off):
    sulphur = d > 2200
    patches = (
        (0xA74927, 0xEACFB2, 0xD9A649, 0xF1C638, 0xF9DB52, 0x5D3722)
        if sulphur
        else (0x533E3A, 0x81736B, 0x695754, 0xADA6A0, 0x746565, 0x453334)
    )
    # Each oval is a tipped, raised lip around a dark fissure. The
    # oxidised halo spreads towards the source in irregular contour bands.
    prev = None
    for n, (radius, z) in enumerate(
        (
            (2.12, -0.10),
            (1.59, 0.03),
            (1.38, 0.08),
            (1.03, 0.14),
            (0.76, 0.2),
            (0.49, 0.02),
        )
    ):
        ring = []
        for j in range(30):
            t = math.tau * j / 30
            scale = radius * (1 + 0.13 * math.sin(5 * t) + 0.08 * math.cos(8 * t))
            x = d + 2.18 * scale * math.cos(t)
            y = off + scale * math.sin(t) + 0.31 * math.sin(3 * t)
            ring.append(
                road.pos(
                    x,
                    y,
                    height(x, y)
                    + z * (2.9 if sulphur else 1.8)
                    + 0.052 * math.cos(t * 11 + n),
                )
            )
        if prev:
            for j in range(30):
                outer = lin(patches[n - 1])
                inner = lin(patches[n])
                art.face(
                    (prev[j - 1], prev[j], ring[j], ring[j - 1]),
                    (outer, outer, inner, inner),
                )
        prev = ring
    for j in range(30):
        art.face(
            (prev[j - 1], prev[j], road.pos(d, off, -0.122)),
            (lin(0x231B24), lin(0x231B24), lin(0x100D14)),
        )
    for i in range(65 if sulphur else 26):
        angle = rng.uniform(0, math.tau)
        scale = rng.uniform(0.12, 0.43)
        reach = rng.uniform(0.82, 1.72)
        pos = surface(
            road, d + 2.26 * reach * math.cos(angle), off + reach * math.sin(angle)
        )
        rock(
            art,
            rng,
            pos,
            scale,
            scale * 0.81,
            scale * 1.21,
            patches[-1],
            rng.choice(patches[1:5]),
            4,
        )


def heath(art, k):
    road = k.road
    rng = k.rng
    for d, off in VENTS:
        fissure(art, road, rng, d, off)
    for d0 in (1512, 2597):
        sulphur = d0 > 2000
        for i in range(2470):
            d = d0 + rng.uniform(-60, 116)
            off = rng.uniform(-32, 18)
            if -4 < off < 4:
                continue
            if -16.4 < off < 0 and d0 - 15 < d < d0 + 107:
                if sulphur:
                    x = d0 + rng.uniform(-10, 104)
                    size = rng.uniform(0.28, 0.96)
                    if off < -6.7 and all(abs(x - p) > 3.6 for p, _ in VENTS):
                        rock(
                            art,
                            rng,
                            surface(road, x, off),
                            size * 1.5,
                            size,
                            0.23,
                            0x734A39,
                            rng.choice((0xB25D36, 0xCAA178, 0xCFC4AA, 0xE3C25C)),
                            5,
                        )
                continue
            x, y, z = surface(road, d, off)
            size = rng.uniform(0.18, 0.54)
            # Narrow, wind-combed blades break the broad colour of the
            # old flow. Throw ochre seed heads above the greener clumps.
            tip = lin(rng.choice((0xBC9960, 0x977851, 0xB49E78, 0x8F7649, 0xA3A36D)))
            for j in range(7):
                t = j * 2.4 + d
                dx, dy = size * math.cos(t), size * math.sin(t)
                tip_height = size * (0.58 + 0.34 * math.cos(t * 2))
                art.face(
                    (
                        (x - 0.13 * dy, y + 0.13 * dx, z - 0.17),
                        (x + 0.13 * dy, y - 0.13 * dx, z - 0.17),
                        (x + 0.55 * dx + 0.14, y + 0.56 * dy, z + tip_height),
                    ),
                    (lin(0x4B3828), lin(0x5A472B), tip),
                )
    # The heath path runs behind the steam. The sulphur walk starts
    # between two vents before swinging behind the third.
    walk(
        art,
        road,
        [(d, -14.15 + 1.13 * math.sin(d / 12), -0.072) for d in range(1502, 1621, 3)],
        1.58,
        False,
    )
    path = []
    for i in range(43):
        d = 2629 + i * 2
        off = (
            -6.95
            - 6.25 * smooth(0, 6, i)
            - 3.74 * smooth(8, 17, i)
            + 3.2 * smooth(18, 31, i)
        )
        path.append((d, off, 0.32 + 0.035 * math.sin(i * 0.21)))
    walk(art, road, path, 1.68, True)
    # Rail with paired rough logs and a pale, weathered cap on each post.
    for start, end, side in (
        (1450, 1640, -1),
        (2520, 2620, -1),
        (5480, 5850, 1),
        (7030, 7390, 1),
    ):
        span = 3.5 if side == 1 else 3
        for i in range(round((end - start) / span) + 1):
            d = start + i * span
            off = 4.35 * side
            art.box(
                road.pos(d, off, -0.25), (0.17, 0.17, 1.08), bearing(d), lin(0x71594E)
            )
            art.box(
                road.pos(d, off, 0.82), (0.19, 0.19, 0.045), bearing(d), lin(0xC39C74)
            )
            if i:
                for z in (0.22, 0.61):
                    beam(
                        art,
                        road.pos(d - span, off, z),
                        road.pos(d, off, z),
                        0.107,
                        0.106,
                        0x927562,
                    )


def ferns(art, k):
    # Place stems and petals at riding scale. The crowns cast their
    # own silhouette while the forest cards carry the distant detail.
    rng = k.rng
    for i in range(334):
        d = rng.uniform(3460, 4320)
        off = rng.choice((-1, 1)) * rng.uniform(4.3, 12)
        if 3943 < d < 3987 and off < 0:
            continue
        x, y, z = surface(k.road, d, off)
        height = rng.uniform(0.28, 0.89)
        for j in range(6):
            a = math.tau * j / 6 + 0.47 * i
            dx = math.cos(a) * height
            dy = math.sin(a) * height
            tip = x + dx, y + dy, z + 0.68 * height
            l = x + 0.55 * dx - 0.13 * dy, y + 0.55 * dy + 0.13 * dx, z + height
            r = x + 0.55 * dx + 0.13 * dy, y + 0.55 * dy - 0.13 * dx, z + height
            art.face(
                ((x, y, z - 0.13), l, tip, r),
                (lin(0x172820), lin(0x618343), lin(0x839A4E), lin(0x364F2D)),
            )


def forest(art, k):
    rng = k.rng
    road = k.road
    vegetation = type(k.B["terrain"])("OhiaForest", "terrain")
    vegetation.colours = []
    vegetation.uvs = []
    k.B["OhiaForest"] = vegetation

    def plant(d, off, h, slot):
        x, y, z = road.pos(d, off, height(d, off) - 0.12)
        w = h * (1.18 if slot == 1 else 0.82 if slot == 0 else 1.73)
        for axis in (bearing(d) + 0.93, bearing(d) + 2.45):
            dx = w * 0.5 * math.cos(axis)
            dy = w * 0.5 * math.sin(axis)
            points = (
                (x - dx, y - dy, z),
                (x + dx, y + dy, z),
                (x + dx, y + dy, z + h),
                (x - dx, y - dy, z + h),
            )
            vegetation.faces.append(tuple(vegetation.v(p) for p in points))
            vegetation.colours.extend([(1, 1, 1, 1)] * 4)
            u = (slot + 0.006) / 3
            v = (slot + 0.994) / 3
            vegetation.uvs.extend(((u, 0), (v, 0), (v, 1), (u, 1)))

    for i in range(832):
        d = rng.uniform(-65, 7770)
        off = rng.choice((-1, 1)) * rng.uniform(7.8, 45)
        if (
            d > 5100
            and off > 0
            or 1423 < d < 1648
            or 2500 < d < 2730
            or 3420 < d < 4350
        ):
            continue
        plant(d, off, rng.uniform(0.5, 1.24), 2)
    for d in (56, 85, 97, 114, 164, 233, 5762, 7288):
        plant(d, -rng.uniform(7.2, 9.6), rng.uniform(1.7, 3.3), 0)
    for i in range(3000):
        d = rng.uniform(3420, 4350)
        off = rng.choice((-1, 1)) * rng.uniform(4.8, 46)
        if off < 0 and 3940 < d < 3988 and off > -29:
            continue
        small = abs(off) < 8 or rng.random() < 0.32
        h = rng.uniform(0.61, 1.61) if small else rng.uniform(3.65, 7.8)
        plant(d, off, h, 2 if small else rng.choice((0, 1, 1)))
    for d, off in (
        (3941, 6.9),
        (3951, 8.2),
        (3959, 9.5),
        (3946, -8.3),
        (3952, -12.1),
        (3956, -15),
        (3965, -6.5),
        (3969, -7.1),
    ):
        plant(d, off, rng.uniform(4.1, 5.7), 1)
    # Low flowering ʻōhiʻa colonise cracks in the baked flow. At the
    # steam fields they sit behind the path, leaving both approaches clear.
    for start, stop in ((45, 235), (1450, 1640), (2550, 2725), (3870, 4100)):
        for i in range(112):
            d = rng.uniform(start, stop)
            side = rng.choice((-1, 1))
            bare = (start == 1450 or start == 2550) and side < 0
            if start == 3870 and side < 0 and 3930 < d < 3995:
                continue
            gap = 20.5 if bare else 6.8
            off = side * rng.uniform(gap, gap + 21)
            h = rng.uniform(1.54, 3.18)
            if start == 45:
                h *= 0.58
            elif start == 3870:
                h *= 1.81
            plant(d, off, h, 0)
            for j in range(3):
                plant(
                    d + rng.uniform(-1.7, 1.7),
                    off + side * rng.uniform(-0.82, 1.8),
                    rng.uniform(0.42, 1.24),
                    2,
                )
    for d, off, h in (
        (1547, 6.9, 1.54),
        (1584, -21, 3.6),
        (3951, 8.9, 7),
        (3952, -17, 6.8),
        (3959, -20, 8.4),
        (3967, -24.6, 7.2),
        (3968, -8, 6.1),
        (3950, -11.2, 3.4),
    ):
        plant(d, off, h, 0)
    for j in range(440):
        d = rng.uniform(3856, 3995)
        side = rng.choice((-1, 1))
        if 3940 < d < 3990 and side < 0:
            continue
        plant(d, side * rng.uniform(5.86, 11.6), rng.uniform(0.64, 1.76), 2)
    ferns(art, k)


def nahuku(art, k):
    road = k.road

    # Turn a little upstream to reveal the entrance on the approach.
    # Positive depth goes into the forest on the rider's right.
    def local(x, depth, z):
        return road.pos(3958 + 0.6 * x + 0.8 * depth, -10 + 0.8 * x - 0.6 * depth, z)

    def arch(radius, rise, depth):
        ring = []
        for j in range(23):
            t = math.pi * j / 22
            irregular = math.cos(t * 9 + 0.24 * depth) + 0.45 * math.sin(t * 19 + depth)
            ring.append(
                local(
                    (radius + irregular * 0.17) * math.cos(t),
                    depth,
                    (rise + irregular * 0.19) * math.sin(t) - 0.33,
                )
            )
        return ring

    rings = (
        (13, 0, 25, 0x3D3C31),
        (11.4, 3.8, 18, 0x364832),
        (9.1, 5.4, 10, 0x4D5541),
        (8.3, 5.89, 4, 0x2C4029),
        (5.71, 5.49, 0.18, 0x4B4C35),
        (5.3, 4.84, -0.38, 0x525350),
        (4.42, 4.31, -0.54, 0x2F2E32),
        (3.6, 3.72, 0, 0x69584A),
        (3.42, 3.59, 0.9, 0x31252A),
        (3.16, 3.44, 2.2, 0xBB6734),
        (2.89, 3.32, 3.4, 0x785037),
        (2.86, 3.10, 5.9, 0x17161B),
        (2.74, 2.92, 7.7, 0x8B4A23),
        (2.38, 2.83, 8.4, 0x713015),
        (2.4, 2.64, 12.2, 0x130F12),
    )
    prev = None
    old = rings[0][3]
    for radius, h, depth, tone in rings:
        ring = arch(radius, h, depth)
        if prev:
            for j in range(22):
                shade = 0.61 + 0.32 * math.cos(j * 5 + depth)
                dark = tuple(c * shade for c in lin(tone)[:3]) + (1,)
                art.face(
                    (prev[j], ring[j], ring[j + 1], prev[j + 1]),
                    (lin(old), dark, lin(tone), lin(old)),
                )
        prev = ring
        old = tone
    for j in range(22):
        art.face((prev[j], prev[j + 1], local(0, 12, -0.28)), (lin(0x160F12),) * 3)
    # Break up the mouth with a rocky, vegetated mantle. Use a recessed
    # foot and a separate tuft of stems so no daylight shows underneath.
    for j in range(124):
        t = k.rng.uniform(0.055, math.pi - 0.055)
        rad = k.rng.uniform(4.12, 5.23)
        x = rad * math.cos(t)
        z = (rad - 0.45) * math.sin(t) - 0.41
        size = k.rng.uniform(0.19, 0.58)
        moss = j % 3 != 0
        rock(
            art,
            k.rng,
            local(x, -0.42, z),
            size * 0.92,
            size,
            size * 1.29,
            0x232529,
            k.rng.choice((0x526233, 0x667740, 0x324623)) if moss else 0x64554E,
            5,
        )
        if not moss:
            continue
        for i in range(5):
            a = i * 1.2566 + j * 0.47
            dx = size * math.cos(a)
            dy = size * math.sin(a)
            art.face(
                (
                    local(x, -0.39, z),
                    local(x + dx - 0.14, -0.84 + dy, z + 0.5),
                    local(x + 2.1 * dx, -1.18 + dy, z + 0.02),
                    local(x + dx + 0.13, -0.84 + dy, z + 0.63),
                ),
                (lin(0x2F3826), lin(0x5F7331), lin(0x3E5520), lin(0x7A873F)),
            )
    # Fine rootlets against the lit lip. Vary the length and the catch
    # of light on each, leaving a gap above the walkway.
    for j in range(44):
        t = math.pi * (j + 4) / 51
        x = 3.81 * math.cos(t)
        z = 4.35 * math.sin(t) - 0.4
        drop = k.rng.uniform(0.29, 1.25)
        beam(
            art,
            local(x, -0.45, z),
            local(x - 0.08, -0.38, z - drop),
            0.046,
            0.06,
            0x765239,
        )
    for depth in (2.1, 7.8):
        for side in (-1, 1):
            x = side * (2.43 if depth < 4 else 1.98)
            art.tube(
                local(x, depth, -0.37),
                0.043,
                0.043,
                1.66,
                lin(0x382422),
                lin(0xDB843C),
                5,
            )
            art.tube(
                local(x, depth, 1.28),
                0.105,
                0.09,
                0.28,
                lin(0xEBA034),
                lin(0xFFF2A8),
                6,
                lin(0xFFC569),
            )
            art.tube(
                local(x, depth, 1.55),
                0.19,
                0.08,
                0.087,
                lin(0x251F1D),
                lin(0x7F552D),
                6,
            )
    # The timber approach clears the road and runs into the lit passage.
    path = [(3953, -5.8, 0.04), (3954.8, -7.6, 0.13)]
    path.extend(
        (3958 + 0.8 * d, -10 - 0.6 * d, 0.19 - 0.019 * d)
        for d in (-1.8, 0, 1.8, 3.6, 5.4, 7.2, 9, 10.8)
    )
    walk(art, road, path, 2.13, True)
    # Short dry-stone parapets along the forest bend.
    for d0, d1, side in ((3856, 3950, -1), (3966, 4030, -1), (3905, 4068, 1)):
        for d in range(d0, d1, 2):
            for h in range(3):
                centre = d + 0.34 * (h % 2)
                art.box(
                    road.pos(centre, side * 4.32, h * 0.25 - 0.23),
                    (2.01, k.rng.uniform(0.54, 0.65), 0.267),
                    bearing(centre),
                    lin(k.rng.choice((0x504144, 0x594F4A, 0x3C393D, 0x39313D))),
                )
            art.box(
                road.pos(d, side * 4.32, 0.512),
                (2, 0.66, 0.12),
                bearing(d),
                lin(0x796960),
            )


def scenery(k):
    rock_group = type(k.B["terrain"])("TubeBasalt", "terrain")
    rock_group.colours = []
    k.B["TubeBasalt"] = rock_group
    art = Painted(k, "TubeBasalt")
    shield(k)
    flows(art, k)
    heath(art, k)
    forest(art, k)
    nahuku(art, k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": road,
    "land_builder": land,
    "road_half_width": 3.4,
    "sky": [0xBA8D8C, 0x99839A, 0x74658C, 0x615777, 0x4A4669],
    "land": {"mid": 0x474145},
    "terrain": {"sea": False},
    "haze": 0x8A7A9A,
    "light": [0xAAB8FF, 1.4],
    "fill": [0x5A5F8E, 0x2A2422],
    "sun_altitude": -0.035,
    "sun_azimuth": -0.47,
}
