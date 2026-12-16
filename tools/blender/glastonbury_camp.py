"""Worthy Farm campsite, food trailers and trackside rails. All dimensions in metres."""

from math import cos, pi, sin, tau

from worldkit import lin

MIDNIGHT, SHADOW, TEAL, LIME, BUTTER, BERRY, ROSE, SKY, DARK, SILK = map(
    lin, (0x151E34, 0x3E4633, 0x008693, 0x99CC49, 0xFFBB3A, 0xAD1555, 0xEF5238, 0x458FC0, 0x353436, 0xFFF2C7)
)
FABRIC = (TEAL, LIME, BUTTER, BERRY, ROSE, SKY, lin(0x674AA0), lin(0x183F64), lin(0xD45277))
WOOD, BRONZE, METAL = map(lin, (0xA87D48, 0x683B25, 0x9DAEB8))


def cider_bus(field):
    """A retired blue bus, open to the right below the upper deck."""
    art, bar = field.art, field.bar
    point, h = field.rig(10422, 12.6, 0)
    cobalt, cyan = lin(0x1160A2), lin(0x4DACE3)

    def box(u, v, z, a, b, w, c):
        art.box(point(u, v, z), (a, b, w), h, c)

    box(0, 0, -1, 12.4, 5.9, 1.03, SHADOW)
    box(0, 0, 0.43, 10.3, 3.28, 4.96, cobalt)
    box(0, 0, 5.36, 10.18, 3.14, 0.22, cyan)
    box(0, 0, 5.57, 9.87, 2.89, 0.1, SILK)
    for z in (1.03, 2.5, 3.38, 5.15):
        box(0, 0, z, 10.45, 3.36, 0.09, SILK)
    for z in (1, 3.5):
        for i in range(2):
            box(-5.17, -0.76 + 1.52 * i, z + 0.28, 0.09, 1.38, 1.22, MIDNIGHT)
        for side in (-1, 1):
            for i in range(8):
                box(i * 1.23 - 4.3, side * 1.65, z + 0.24, 1.11, 0.08, 1.29, MIDNIGHT)
                box(i * 1.23 - 4.3, side * 1.7, z + 0.28, 0.97, 0.03, 0.91, lin(0x345871))
    for i in range(2):
        side = i * 2 - 1
        for a in (-3.4, 3.4):
            bar(point(a, side * 1.4, 0.62), point(a, side * 1.86, 0.62), 1.12, MIDNIGHT)
            box(a, side * 1.78, 0.38, 0.51, 0.28, 0.51, BUTTER)
        field.light.box(point(-5.2, 0.95 * side, 0.76), (0.16, 0.44, 0.27), h, SILK)
    for i in range(5):
        box(-5.22, 0, 0.6 + i * 0.09, 0.1, 1.15, 0.05, DARK)
    box(-5.19, 0, 2.94, 0.12, 2.7, 0.61, MIDNIGHT)
    box(-5.22, 0, 3.02, 0.14, 2.5, 0.43, BUTTER)
    box(0, -1.7, 1.22, 8.7, 0.13, 1.68, MIDNIGHT)
    box(0, -2.03, 1.14, 9.6, 0.89, 0.14, WOOD)
    # Striped awning, scalloped valance and a narrow counter of pressed juices.
    awning(field, point, 1, 9.6, 1.69, 3.32, TEAL, 1.37)
    for i in range(13):
        art.tube(point(-4 + i * 0.64, -1.97, 1.28), 0.13, 0.11, 0.33, BRONZE, BUTTER, 7, SILK)
    bar(point(-4.6, -1, 5.47), point(-4.6, -1, 7), 0.13, BRONZE)


def awning(field, point, side, width, depth, height, colour, reach):
    for i in range(14):
        a = width * (i / 14 - 0.5)
        b = width * ((i + 1) / 14 - 0.5)
        inner = -side * depth
        outer = -side * (depth + reach)
        lo = height - 0.49
        flap = (point(a, inner, height), point(b, inner, height), point(b, outer, lo), point(a, outer, lo))
        face = (
            point(a, outer, lo),
            point(b, outer, lo),
            point(b, outer, lo - 0.25),
            point(a, outer, lo - 0.25),
        )
        tone = colour if i % 2 == 0 else SILK
        field.art.face(flap if side < 0 else flap[::-1], (tone,) * 4)
        field.art.face(face if side < 0 else face[::-1], (tone,) * 4)
        if i % 2 == 1:
            field.light.box(point((a + b) / 2, outer, lo - 0.28), (0.15, 0.12, 0.18), 0, BUTTER)


def market(field, d, side, index):
    art, bar = field.art, field.bar
    colour = FABRIC[index % len(FABRIC)]
    point, h = field.frame(d, side * 10.9)
    art.box(point(0, 0, -0.4), (5.45, 3.1, 3.41), h, colour)
    art.box(point(0, -1.56 * side, 0.89), (4.85, 0.08, 1.88), h, MIDNIGHT)
    art.box(point(0, -1.76 * side, 1.08), (5.13, 0.59, 0.15), h, SILK)
    art.box(point(0, 0, 2.97), (5.8, 3.55, 0.19), h, SILK)
    awning(field, point, side, 5.64, 1.44, 2.98, colour, 1.45)
    for a in (-2.7, 2.7):
        bar(point(a, -side * 2.85, -0.23), point(a, -side * 2.85, 2.5), 0.085, METAL)
    # Alternate striped marquees with timber booths.
    if index % 2:
        for i in range(4):
            x = 1 if i < 2 else -1
            y = 1 if i in (0, 3) else -1
            a = point(x * 2.9, y * 1.78, 3.15)
            b = point(-y * 2.9, x * 1.78, 3.15)
            art.face((a, b, point(0, 0, 4.81)), (colour if i % 2 else SILK,) * 3)
    else:
        art.roof(point(0, 0, 3.09), 5.27, 3.44, 1.07, h, BRONZE)
    x0 = index % 3 / 3
    field.graphic(
        (
            point(-2.45 * side, -side * 1.88, 2.98),
            point(2.45 * side, -side * 1.88, 2.98),
            point(2.45 * side, -side * 1.88, 3.96),
            point(-2.45 * side, -side * 1.88, 3.96),
        ),
        (x0, 427 / 512, x0 + 1 / 3, 1),
    )
    # Lit interiors, hanging menu slats and an attendant at the counter.
    for i in range(5):
        field.light.box(
            point(-1.88 + 0.96 * i, -1.616 * side, 2.27), (0.66, 0.02, 0.23), h, (SILK, BUTTER)[i % 2]
        )
    apron = TEAL if index % 2 else BERRY
    face = lin(0xD09067 if index % 2 else 0x946045)
    art.tube(point(-0.68, -1.70 * side, 1.19), 0.22, 0.27, 0.52, apron, apron, 7, apron)
    art.tube(point(-0.68, -1.71 * side, 1.68), 0.13, 0.16, 0.25, face, face, 7, face)
    art.tube(point(-0.68, -1.71 * side, 1.9), 0.22, 0.14, 0.16, SILK, SILK, 8, SILK)
    for arm in (-1, 1):
        bar(
            point(-0.68 + 0.19 * arm, -1.7 * side, 1.57),
            point(-0.68 + 0.31 * arm, -1.95 * side, 1.28),
            0.132,
            apron,
        )
    drum(field, d + 4.7, side * 8.6, index)
    for j in (0, 1, 4, 5, 6, 7):
        art.tube(
            point(-2 + j * 0.55, -1.79 * side, 1.21),
            0.095,
            0.075,
            0.32,
            WOOD,
            FABRIC[(index + j) % len(FABRIC)],
            5,
        )


def drum(field, d, off, index):
    pt, _h = field.frame(d, off)
    art = field.art
    tone = FABRIC[index % len(FABRIC)]
    art.tube(pt(0, 0, -0.11), 0.38, 0.38, 1.12, tone, tone, 10, MIDNIGHT)
    for z in (0.07, 0.39, 0.91):
        art.tube(pt(0, 0, z), 0.402, 0.402, 0.088, BRONZE, SILK, 10)
    for j in range(6):
        t = j * tau / 6
        art.box(pt(0.374 * cos(t), 0.374 * sin(t), 0.54), (0.094, 0.16, 0.24), t, BUTTER)


def canvas(field, d, off, index):
    art, bar, rng = field.art, field.bar, field.rng
    # Face each pitched fly towards the lane.
    pt, _h = field.frame(d, off, rng.uniform(-0.46, 0.46) + (-0.93 if off > 0 else 0.93) + pi)
    coat = rng.choice(FABRIC)
    seam = lin(0xCDD8B8)
    if index % 5 == 0:
        art.tube(pt(0, 0, -0.45), 2.65, 2.3, 1.4, WOOD, SILK, 10)
        art.tube(pt(0, 0, 0.95), 2.32, 0.01, 2.48, SILK, seam, 10)
        art.face((pt(-2.53, 0.8, -0.2), pt(-2.53, -0.8, -0.2), pt(-1.91, 0, 1.61)), (MIDNIGHT,) * 3)
        for j in range(5):
            t = j * tau / 5
            bar(pt(2.15 * cos(t), 2.15 * sin(t), 1.1), pt(2.98 * cos(t), 2.98 * sin(t), -0.22), 0.036, WOOD)
    elif index % 5 == 1:
        for side in (1, -1):
            art.face(
                (
                    pt(-2.2, side * 1.94, -0.29),
                    pt(2.2, side * 1.94, -0.29),
                    pt(2.2, 0, 2.47),
                    pt(-2.2, 0, 2.47),
                ),
                (coat, coat, seam, seam),
            )
            art.face(
                (pt(2.18 * side, -1.9, -0.3), pt(2.18 * side, 1.9, -0.3), pt(2.18 * side, 0, 2.46)), (coat,) * 3
            )
            bar(pt(-2.26, side * 1.94, -0.44), pt(-2.26, 0, 2.52), 0.072, seam)
        art.face((pt(-2.21, 1, -0.29), pt(-2.21, -1, -0.29), pt(-2.21, 0, 1.9)), (MIDNIGHT,) * 3)
    else:

        def edge(j, r, w):
            return pt(2.18 * r * cos(j * tau / 8), 1.82 * r * sin(j * tau / 8), w)

        for i in range(8):
            tone = coat if i % 4 != 1 else seam
            art.face(
                (edge(i, 1, -0.37), edge(i + 1, 1, -0.37), edge(i + 1, 0.81, 1.17), edge(i, 0.81, 1.17)),
                (tone,) * 4,
            )
            art.face((edge(i, 0.81, 1.17), edge(i + 1, 0.81, 1.17), pt(0, 0, 1.86)), (tone, tone, seam))
        art.face(
            (pt(-2.23, 0.81, 0), pt(-2.23, -0.81, 0), pt(-1.57, -0.45, 1.29), pt(-1.57, 0.45, 1.29)),
            (MIDNIGHT,) * 4,
        )
        bar(pt(-2.21, 0.85, -0.17), pt(-1.55, 0.45, 1.31), 0.075, SILK)
        bar(pt(-2.21, -0.85, -0.17), pt(-1.55, -0.45, 1.31), 0.075, SILK)


def rail(field, d, side, index):
    pt, h = field.frame(d, side * 7.25)
    for a in (-2.95, 2.95):
        field.bar(pt(a, 0, -0.32), pt(a, 0, 1.04), 0.07, METAL)
        field.art.box(pt(a, 0, -0.12), (0.27, 0.65, 0.19), h, MIDNIGHT)
    for z in (0.26, 1.04):
        field.bar(pt(-2.96, 0, z), pt(2.96, 0, z), 0.071, METAL)
    if index % 2:
        tone = FABRIC[index % len(FABRIC)]
        field.art.face(
            [pt(-2.91, 0.01, 1), pt(2.91, 0.01, 1), pt(2.91, 0.01, 0.29), pt(-2.91, 0.01, 0.29)],
            (tone, tone, TEAL, TEAL),
        )
        for j in range(12):
            a = -2.85 + j * 0.48
            field.art.face(
                [
                    pt(a, -0.025 * side, 0.97),
                    pt(a + 0.4, -0.025 * side, 0.97),
                    pt(a + 0.2, -0.025 * side, 0.55),
                ],
                (SILK if j % 2 else BUTTER,) * 3,
            )
    else:
        for j in range(11):
            u = 0.51 * (j - 5)
            field.bar(pt(u, 0, 0.26), pt(u, 0, 1), 0.055, METAL)


def point_way(field, d, side):
    pt, h = field.frame(d, 7.8 * side, 0.35 * side)
    field.bar(pt(0, 0, -0.36), pt(0, 0, 3.98), 0.16, WOOD)
    for i in range(3):
        z = 2.21 + i * 0.57
        direction = 1 if i == 1 else -1
        field.art.box(pt(-0.18, 0, z), (0.12, 2.22, 0.47), h, (TEAL, ROSE, BUTTER)[i])
        field.art.face(
            [
                pt(-0.18, direction * 1.09, z),
                pt(-0.18, direction * 1.09, z + 0.47),
                pt(-0.18, direction * 1.47, z + 0.23),
            ],
            ((TEAL, ROSE, BUTTER)[i],) * 3,
        )
        for arm in (-1, 1):
            field.bar(
                pt(-0.28, direction * 0.45, z + 0.24),
                pt(-0.28, -direction * 0.04, z + 0.24 + arm * 0.15),
                0.087,
                SILK,
            )


def festival_windsock(field, d, v, hue):
    """Tall tail banners run up both sides of West Holts and mark the Park."""
    pt, _h = field.frame(d, v, 0.18)
    height = 7.2 + 1.8 * sin(hue * 1.46)
    field.bar(pt(0, 0, -0.3), pt(0, 0, height), 0.12, METAL)
    field.bar(pt(0, 0, height), pt(0.25, 1.44, height + 0.15), 0.074, METAL)
    previous = None
    for j in range(9):
        x = 0.12 * sin(0.76 * j)
        low = height - 5.63 * j / 8
        pair = (pt(x, 0.04, low), pt(x + 0.25, 1.44 - 0.66 * j / 8, low + 0.15 + 0.15 * cos(j * 0.64)))
        if previous:
            tone = SILK if j in (2, 7) else FABRIC[hue % len(FABRIC)]
            field.art.face((previous[0], previous[1], pair[1], pair[0]), (tone,) * 4)
        previous = pair


def orchard(field):
    # Handfuls of mature trees flank the west, leaving the immediate approaches open.
    for d, off in (
        (128, -76),
        (149, -78),
        (253, -62),
        (257, -50),
        (232, 59),
        (300, 30),
        (1711, -38),
        (1716, -48),
        (1723, -52),
        (1751, 70),
        (3395, 45),
        (3411, 46),
        (3534, -86),
        (3525, -82),
        (3541, -86),
        (3484, -78),
        (3508, -81),
        (5759, -91),
        (5700, -63),
        (5692, -72),
        (5696, -68),
        (5745, 33),
        (7855, 57),
        (7864, 57),
        (7889, 66),
        (7948, 67),
        (7998, 34),
        (10419, 53),
        (10434, 58),
        (10408, 41),
        (10477, 42),
    ):
        x, y, z, _h = field.local(d, off)
        field.k.broadleaf(x, y, z - 0.3, 1.13 + 0.39 * abs(sin(d)))
    for i in range(7):
        festival_windsock(field, 3467 + i * 4, -15 - i * 5, 1 + i)
        festival_windsock(field, 3524 + i * 6, -14 - i * 4, 2 + i)
        festival_windsock(field, 7861 + i * 7, 31, 3 + i)
        festival_windsock(field, 143 + i * 6, -55, 6 + i)
    for i in range(5):
        festival_windsock(field, 5649 + i * 7, -35, 5 + i)
        festival_windsock(field, 5684 + i * 8, -66, 3 + i)


def campsite(field, length):
    cider_bus(field)
    orchard(field)
    rng = field.rng
    for station in range(32, length, 9):
        for side in (-1, 1):
            if min(abs(station - place) for place in (105, 3504, 5683, 7910, 10390)) < 158:
                continue
            layers = 5 if 1180 < station < 1960 else 3 if 7400 < station < 7760 else int(rng.random() < 0.29)
            for row in range(layers):
                d = station + rng.uniform(-1.25, 1.25)
                off = side * (12 + row * 7 + rng.uniform(0.2, 1.7))
                canvas(field, d, off, rng.randrange(13))
    for d in range(0, length, 94):
        side = 1 if d % 3 else -1
        if min(abs(d - place) for place in (100, 1570, 3450, 5620, 7830, 10380)) > 145:
            drum(field, d, side * 7.6, d)
            if d % 4 == 0:
                point_way(field, d + 12, -side)
    for s, side in ((80, 1), (1570, 1), (3450, 1), (5620, 1), (7830, -1), (10380, -1)):
        for i in range(7 if s == 3450 else 9):
            d = s + 11 * i + 6
            if s != 1570:
                market(field, d, side, i + s)
            if s == 10380 and i > 3:
                market(field, d, -side, i + s + 1)
        for i in range(13):
            rail(field, s + 5 + i * 6, -side, i + s)
        drum(field, s + 5.2, side * 7.15, s + 2)
        point_way(field, s + 22, -side if s == 1570 else side)
    for i in range(7):
        market(field, 10504 + 11 * i, 1, i)
