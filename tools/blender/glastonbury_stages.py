"""One-off landmarks seen from the trackway. Each stage faces back down its approach."""

from math import cos, sin, tau

from worldkit import lin

NIGHT, BLACK, STEEL, SILVER, IVORY, BLUE, RED = map(
    lin, (0x213044, 0x111225, 0x688399, 0xB8C9D1, 0xFFF6D6, 0x147B97, 0xF05039)
)
LEDS = tuple(map(lin, (0xFF9949, 0xFB4772, 0xFFD58B, 0x00DDDD, 0xD384FF)))


def concert(field, station, offset, yaw, label):
    """A steel skeleton, PA arrays and screens frame the open stage."""
    art, light, bar = field.art, field.light, field.bar
    point, h = field.rig(station, offset, yaw, 1.51 if label == 0 else 2.48)
    pyramid = label == 0
    width = 18 if pyramid else 14

    def deck(u, v, z, l, w, a, c):
        art.box(point(u, v, z), (l, w, a), h, c)

    def screen(u, v, z, w, height, region):
        field.graphic(
            (
                point(u, v + w / 2, z),
                point(u, v - w / 2, z),
                point(u, v - w / 2, z + height),
                point(u, v + w / 2, z + height),
            ),
            region,
        )

    deck(0, 0, -4, 16, 2 * width, 7, NIGHT)
    deck(0, 0, 2.82, 16.4, 2 * width + 0.4, 0.25, SILVER)
    deck(7, 0, 3, 1, 2 * width, 11, BLACK)
    # The live feed stays inside the opening. The small fascia sits in front of the apron.
    screen(6.43, 0, 3.12, 22, 9.6, (0, 0, 1, 341 / 512))
    screen(-8.06, 0, 1.2, 13, 1.7, (label / 3, 342 / 512, (label + 1) / 3, 425 / 512))
    for side in (-1, 1):
        v = side * (width + 4.5)
        for leg in (-3, 3):
            bar(point(-3, v + leg, -3), point(-3, v + leg, 15.2), 0.34, SILVER)
        for i in range(3):
            for sign in (-1, 1):
                bar(point(-3, v + 3 * sign, -1 + i * 3), point(-3, v - 3 * sign, 2 + i * 3), 0.18, STEEL)
        deck(-3, v, 8, 1, 7.8, 6.8, BLACK)
        screen(-3.52, v, 8.35, 7.2, 6.1, (0.21, 0, 0.72, 341 / 512))
        deck(-3, v, 14.8, 1.4, 8, 0.32, SILVER)
        # Line arrays hang from two hoists and curve towards the front rows.
        y = side * (width - 2 if not pyramid else width - 9.5)
        bar(point(-6, y, 14), point(-6, y, 16.4), 0.17, STEEL)
        for i in range(10):
            deck(-6 + (max(0, i - 5) ** 2) * 0.045, y, 13.6 - i * 0.57, 1.1, 1.48, 0.52, BLACK)
        for i in range(4):
            deck(-7, side * (2 + i * 3), 3.04, 0.92, 1.45, 0.81, BLACK)
        for j in range(8):
            light.box(point(-6.6, side * (j + 0.5) * 1.18, 13.5), (0.51, 0.67, 0.44), h, LEDS[j % 5])

    if pyramid:
        tip = point(-1.5, 0, 26)
        rear = point(11, 0, 22.6)
        for sign in (-1, 1):
            # The canopy folds into long bands over the two sloping trusses.
            def rib(f, sign=sign):
                return point(-1.5 - 8 * f, sign * width * f, 26 - 23 * f)

            def inner(f, sign=sign):
                return point(-1.5 - 8 * f, sign * (width - 1.8) * f, 24.9 - 21.9 * f)

            def ridge(f, sign=sign):
                return point(11, sign * width * f, 22.6 - 19.6 * f)

            for j in range(16):
                a, b = j / 16, (j + 1) / 16
                fabric = IVORY if j % 4 == 0 else SILVER
                pts = [rib(a), rib(b), ridge(b), ridge(a)]
                art.face(pts if sign < 0 else pts[::-1], (fabric,) * 4)
                bar(rib(a), inner(b), 0.22, STEEL)
                bar(rib(b), inner(a), 0.18, SILVER)
                bar(rib(a), rib(b), 0.43, IVORY)
                bar(inner(a), inner(b), 0.31, SILVER)
                bar(rib(b), ridge(b), 0.11, STEEL)
                light.box(inner(b), (0.45, 0.4, 0.45), h, LEDS[j % 3])
            art.face((rear, ridge(1), point(11, 0, 3)), (STEEL, NIGHT, NIGHT))
        bar(tip, rear, 0.54, IVORY)
        bar(point(-6, -10, 14.1), point(-6, 10, 14.1), 0.45, STEEL)
        # A gold wheel within a triangular field.
        for j in range(18):
            t = tau * j / 18
            light.box(point(-4.95, 2 * cos(t), 18.3 + 2 * sin(t)), (0.56, 0.42, 0.44), h, LEDS[2])
            bar(point(-4.95, 0, 18.3), point(-4.95, 2 * cos(t), 18.3 + 2 * sin(t)), 0.1, SILVER)
    elif label == 1:
        # West Holts has a broad, shallow barrel roof. Coloured arch bands
        # continue down both jambs with the equaliser set into the apron.
        def arch(i, r):
            t = i * tau / 48
            return (r * cos(t), 12.5 + 0.53 * r * sin(t))

        for i in range(24):
            y, z = arch(i, 16)
            v, w = arch(i + 1, 16)
            art.face(
                (point(-8, y, z), point(10, y, z), point(10, v, w), point(-8, v, w)),
                (NIGHT, STEEL, NIGHT, STEEL),
            )
            for j in range(3):
                bar(
                    point(-8, *arch(i, 16 - j * 0.85)),
                    point(-8, *arch(i + 1, 16 - j * 0.85)),
                    0.69,
                    (IVORY, RED, BLUE)[j],
                )
            bar(point(-8, y, z), point(10, y, z), 0.18, SILVER)
            light.box(point(-8, *arch(i, 13.15)), (0.57, 0.44, 0.54), h, LEDS[i % 5])
        for sign in (-1, 1):
            for j in range(3):
                deck(-8, sign * (16 - 0.85 * j), -2, 0.69, 0.7, 14.6, (IVORY, RED, BLUE)[j])
        deck(-8.2, 0, 3, 0.35, 22, 2.9, BLACK)
        # The lamp rail hangs from the arched truss on drop rods.
        bar(point(-6.6, -13.1, 13.68), point(-6.6, 13.1, 13.68), 0.33, STEEL)
        for v in (-12.5, -6, 0, 6, 12.5):
            bar(point(-6.6, v, 13.68), point(-6.6, v, 12.5 + 0.53 * (16**2 - v**2) ** 0.5), 0.15, SILVER)
    else:
        deck(0, 0, 14, 17, 2 * width + 2, 2, STEEL)
        for sign in (-1, 1):
            for edge in (-7, 7):
                deck(edge, sign * width, 1, 0.75, 0.75, 13, SILVER)


def spider(field):
    """Three cantilevers over the dance floor, each paired around an open web."""
    art, light, bar = field.art, field.light, field.bar
    point, h = field.rig(5741, -45, -0.43, 1.8)
    brass, rust = lin(0xCF8543), lin(0x9F452F)
    for i in range(3):
        angle = tau * i / 3

        def joint(r, z, l=0, angle=angle):
            return point(r * cos(angle) - l * sin(angle), r * sin(angle) + l * cos(angle), z)

        # Hinge housings, hydraulic struts and braced outriggers.
        art.tube(joint(21, -4), 3.1, 2.35, 5.3, NIGHT, STEEL, 12, rust)
        for r, z in ((13, 21), (5, 9.25), (21, 1.28)):
            art.tube(joint(r, z - 1.45), 1.94, 1.35, 2.75, NIGHT, brass, 10, SILVER)
            light.tube(joint(r, z + 0.2), 1.67, 1.64, 0.31, LEDS[0], LEDS[2], 10)
        for l in (-1, 1):
            for a, b, c, d in ((5, 9.25, 13, 21), (13, 21, 21, 1.28)):
                bar(joint(a, b, l), joint(c, d, l), 0.9, STEEL)
                bar(joint(a + 2, b, l), joint(c + 1.3, d, l), 0.55, rust)
                for j in range(10):
                    x = a + (c - a) * j / 10
                    z = b + (d - b) * j / 10
                    bar(
                        joint(x + (j % 2) * 1.63, z, l),
                        joint(x + (c - a) / 10 + (1 - j % 2) * 1.63, z + (d - b) / 10, l),
                        0.31,
                        brass,
                    )
                    bar(joint(x, z, l), joint(x, z, -l), 0.2, SILVER)
            bar(joint(6.5, 9.5, l), joint(14, 15.1, l), 0.56, SILVER)
            bar(joint(14, 15.1, l), joint(19, 4.4, l), 0.82, BLACK)
        for dr in (-0.8, 0.8):
            art.tube(joint(13 + dr, 21), 0.48, 0.4, 2, NIGHT, rust, 9, BLACK)
    for z, r, R, d, c in (
        (6.4, 0.5, 3, 0.8, STEEL),
        (7.2, 3, 6, 1.65, rust),
        (8.85, 6, 5.2, 2.7, brass),
        (11.55, 5.2, 3.2, 2.3, STEEL),
        (13.85, 3.2, 0.2, 0.85, brass),
    ):
        art.tube(point(0, 0, z), r, R, d, NIGHT, c, 16, c)
    for j in range(16):
        t = j * tau / 16
        light.box(point(5.7 * cos(t), 5.7 * sin(t), 9.1), (0.42, 1.22, 1.3), h + t, LEDS[3 if j % 3 else 2])
        bar(point(6 * cos(t), 6 * sin(t), 8.6), point(3.25 * cos(t), 3.25 * sin(t), 13.85), 0.28, NIGHT)
        art.tube(point(4.7 * cos(t), 4.7 * sin(t), 6.35), 0.47, 0.72, 2, BLACK, STEEL, 8)
    for side in (-1, 1):
        art.tube(point(-5.65, side * 1.83, 9), 1.42, 1.2, 2.4, rust, brass, 10, BLACK)
        light.box(point(-6.9, side * 1.83, 9.45), (0.6, 1.65, 1.4), h, LEDS[0])


def tower(field):
    art, bar = field.art, field.bar
    point, h = field.rig(7936, 20, 0)
    straw, willow, wicker = map(lin, (0xE9A747, 0x805736, 0xBA8642))

    def ring(i, r, z):
        t = i * tau / 24
        return point(r * cos(t), r * sin(t), z)

    art.tube(point(0, 0, -3), 2.82, 2.12, 17, NIGHT, STEEL, 18)
    art.tube(point(0, 0, 13), 2.1, 4.3, 2.3, willow, straw, 24)
    art.tube(point(0, 0, 15.3), 4.3, 4.6, 1.5, willow, wicker, 24, willow)
    art.tube(point(0, 0, 19.3), 5, 0.3, 2.5, willow, straw, 24, wicker)
    for i in range(24):
        bar(ring(i, 2.8, -1), ring(i, 4.1, 15.3), 0.16, willow)
        bar(ring(i, 4.1, 15.3), ring(i, 4.1, 19.8), 0.15, wicker)
        bar(ring(i, 5, 19.3), ring(i, 0.25, 21.8), 0.14, straw)
        for j in range(7):
            z = 15.32 + j * 0.212
            r = 4.36 + j * 0.05
            wiggle = 0.089 if (i + j) % 2 else -0.089
            bar(ring(i, r + wiggle, z), ring(i + 1, r - wiggle, z), 0.17, (straw, willow, wicker)[j % 3])
        for z in (18, 19.27):
            bar(ring(i, 4.16, z), ring(i + 1, 4.16, z), 0.12, straw)
        field.light.box(ring(i, 4.6, 16.8), (0.23, 0.22, 0.21), h, LEDS[i % 5])
    bar(point(0, 0, 21), point(0, 0, 24), 0.2, willow)
    art.face([point(0, 0, 24), point(0, 2.7, 23.4), point(0, 0, 22.8)], (RED, IVORY, RED))


def stages(field):
    concert(field, 214, -42, 0.28, 0)
    concert(field, 3532, -48, -0.86, 1)
    concert(field, 3578, 31, -0.59, 2)
    spider(field)
    tower(field)
