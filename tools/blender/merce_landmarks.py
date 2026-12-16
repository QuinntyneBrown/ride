"""Street furniture, stone monuments and the two squares on La Mercè night."""

from math import cos, pi, sin, tau

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin

LIMESTONE = lin(0xE6BF99)
HONEY = lin(0xC8946B)
OCHRE = lin(0xA4755E)
OLD = lin(0x90747A)
GOLD = lin(0xFFBF23)
BANNER = lin(0xCE172F)
LEAD = lin(0x4A4256)
IRON = lin(0x242239)
GLASS = lin(0x26334D)
LAMP = lin(0xFFF1B7)
IVORY = lin(0xFFE5BF)
CREAM = lin(0xF6E2B8)
TILE = lin(0x285398)
WHITE = lin(0xFBEBE0)
TEAL = lin(0x205453)


def frame(k, d, left, turn=0):
    """Coordinates in a storefront. Across goes right, depth goes inside."""
    base, h = site(k, d, left)

    def p(x, y, z=0):
        return base(y * cos(turn) + x * sin(turn), y * sin(turn) - x * cos(turn), z)

    return p, h + turn


def rectangle(mesh, p, x, y, z, w, h, uv):
    u, v, right, top = uv
    picture(
        mesh,
        (
            p(x - w / 2, y, z),
            p(x + w / 2, y, z),
            p(x + w / 2, y, z + h),
            p(x - w / 2, y, z + h),
        ),
        ((u, v), (right, v), (right, top), (u, top)),
    )


def text(art, p, x, y, z, label, size, width, tint):
    a, b = p(0, 0), p(1, 0)
    words(
        art,
        label,
        p(x, y, z),
        (b[0] - a[0], b[1] - a[1], 0),
        (0, 0, 1),
        size,
        width,
        tint,
    )


def stone(art, p, h, x, y, z, w, d, high, c):
    art.box(p(x, y, z), (d, w, high), h, c)
    if z > 0.2:
        # Cornices and balconies have a visible soffit from saddle height.
        base = (
            p(x - w / 2, y - d / 2, z),
            p(x - w / 2, y + d / 2, z),
            p(x + w / 2, y + d / 2, z),
            p(x + w / 2, y - d / 2, z),
        )
        art.face(base, (c,) * 4)


def pennant(art, p, x, y, z, w, drop):
    for j in range(9):
        a = x + w * (j / 9 - 0.5)
        b = a + w / 9
        crest = sin(2 * j) * 0.085
        end = sin(2 * j + 2) * 0.085
        c = GOLD if j % 2 == 0 else BANNER
        art.face(
            (
                p(a + 0.06, y + crest, z - drop),
                p(b + 0.06, y + end, z - drop),
                p(b, y + end, z),
                p(a, y + crest, z),
            ),
            (c,) * 4,
        )


def arch(art, p, x, y, z, r, up, stroke, c, pointed=False, steps=13):
    """Above the spring line, a round arch or two meeting arcs."""

    def point(a, inset):
        apex = 1 - 0.5 * abs(cos(a)) if pointed else 1
        return p(x + (r - inset) * cos(a), y, z + (up - inset) * sin(a) * apex)

    for i in range(steps):
        a, b = pi * i / steps, pi * (i + 1) / steps
        art.face(
            (point(a, 0), point(b, 0), point(b, stroke), point(a, stroke)), (c,) * 4
        )


def column(art, p, x, y, z, r, height):
    for bottom, top, start, span, shade, tint in (
        (1.3, 1.3, 0, 0.06, HONEY, IVORY),
        (1.43, 1.38, 0.06, 0.024, LIMESTONE, HONEY),
        (1, 0.83, 0.084, 0.818, HONEY, LIMESTONE),
        (1.02, 1.45, 0.902, 0.041, HONEY, IVORY),
        (1.48, 1.48, 0.943, 0.057, LIMESTONE, HONEY),
    ):
        art.tube(
            p(x, y, z + height * start),
            bottom * r,
            top * r,
            span * height,
            shade,
            tint,
            10,
        )


def turret(art, p, x, y, z, r, rise, tint):
    art.tube(p(x, y, z), r, r * 0.96, rise, OLD, LIMESTONE, 8)
    for f in (0.08, 0.63, 0.92, 1.0):
        art.tube(p(x, y, z + rise * f), r * 1.05, r * 1.11, 0.13, OLD, IVORY, 8)
    art.tube(p(x, y, z + rise + 0.11), r * 1.06, 0.072, r * 1.89, tint, LEAD, 8)
    art.tube(p(x, y, z + rise + r * 1.88), 0.08, 0.021, 0.76, HONEY, IVORY, 7)
    for j in range(8):
        a = tau * (j + 0.5) / 8
        b = tau * (j + 1) / 8
        art.tube(
            p(x + r * cos(b), y + r * sin(b), z + rise * 0.92),
            r * 0.131,
            0.01,
            r * 0.9,
            HONEY,
            LIMESTONE,
            5,
        )
        midx = x + 0.937 * r * cos(a)
        midy = y + 0.937 * r * sin(a)

        def q(w, h, a=a, midx=midx, midy=midy):
            return p(midx - sin(a) * w * r, midy + cos(a) * w * r, z + rise * h)

        art.face(
            (q(-0.149, 0.16), q(0.149, 0.16), q(0.149, 0.45), q(0, 0.54)), (GLASS,) * 4
        )
        art.face((q(-0.149, 0.16), q(0, 0.54), q(-0.149, 0.45)), (GLASS,) * 3)


def corner_house(k, art, walls):
    # The pointed corner on the approach to Plaça Antoni Maura.
    p, h = frame(k, 120, -16.2, -pi / 2)
    stone(art, p, h, 0, 5, -0.25, 43.8, 10, 21.4, OLD)
    for x in (-10.95, 10.95):
        rectangle(walls, p, x, -0.076, 0.12, 21.88, 21, (0.004, 0.506, 0.496, 0.996))
    for x in (-17.8, -10.6, -3.5, 3.5, 10.6, 17.8):
        arch(art, p, x, -0.26, 3.52, 2.97, 2.13, 0.29, LIMESTONE)
    for x in range(-21, 22, 7):
        stone(art, p, h, x, -0.18, 0.05, 0.56, 0.64, 21.7, LIMESTONE)
        stone(art, p, h, x, -0.23, 18.48, 0.78, 0.94, 0.36, IVORY)
    for z in (6.1, 16.4, 20.78):
        stone(art, p, h, 0, -0.26, z, 44.2, 0.94, 0.42, LIMESTONE)
    p, h = frame(k, 130, -15.43, -0.78)
    art.tube(p(0, 0, 0.09), 3.23, 3.06, 16, HONEY, OLD, 10)
    for a in range(10):
        th = tau * (a + 0.5) / 10

        def q(x, z, th=th):
            return p(x * cos(th) + 3.12 * sin(th), x * sin(th) - 3.12 * cos(th), z)

        picture(
            walls,
            (q(-1, 0.12), q(1, 0.12), q(1, 16), q(-1, 16)),
            ((0.723, 0.505), (0.776, 0.505), (0.776, 0.995), (0.723, 0.995)),
        )
    for z in (6.42, 12.68, 15.7):
        art.tube(p(0, 0, z), 3.34, 3.43, 0.39, OLD, LIMESTONE, 10)
    turret(art, p, 0, 0, 15.93, 3.24, 4.1, TEAL)
    for sign in (-1, 1):
        turret(art, p, sign * 2.39, -2.35, 15.14, 0.59, 2.35, LIMESTONE)
    stone(art, p, h, 0, -3.27, 3.32, 3.2, 0.21, 0.74, IVORY)
    stone(art, p, h, 0, -3.402, 3.39, 3.07, 0.08, 0.613, TILE)
    text(art, p, 0, -3.46, 3.56, "VIA LAIETANA", 0.32, 2.71, 0xFFFFDD)
    pennant(art, p, -0.65, -3.35, 14.34, 2.21, 4.25)


def tree(art, k, d, side):
    p, _ = frame(k, d, side * 10.82)
    trunk = lin(0x473443)
    art.tube(p(0, 0, 0.12), 0.16, 0.105, 3.54, trunk, OLD, 7)
    for i in range(5):
        a = i * tau / 5
        x = 1.15 * cos(a)
        y = 1.23 * sin(a)
        z = 3.35 + k.rng.random() * 1.1
        beam(art, p(0, 0, 2.1), p(x, y, z + 0.15), 0.13, 0.14, trunk)
        c = lin(k.rng.choice((0x386545, 0x5C7E40, 0x446334, 0x697B3A)))
        art.tube(p(x, y, z - 0.35), 0.39, 1.42, 0.85, TEAL, c, 7)
        art.tube(p(x, y, z + 0.47), 1.42, 0.17, 1.32, c, lin(0x758150), 7, c)


def lamp(art, p, h, curled):
    art.tube(p(0, 0, 0.14), 0.23, 0.135, 1.41, IRON, LEAD, 8)
    art.tube(p(0, 0, 1.55), 0.111, 0.067, 5.15, IRON, TEAL, 8)
    if curled:
        # Curved pale trencadís benches with dark iron stems.
        for j in range(14):
            a, b = (j - 7) * 0.185, (j - 6) * 0.185

            def slat(angle, y, up):
                return p(2.97 * sin(angle), 2.97 * cos(angle) - 2.78 + y, up)

            for u, v, z, w in (
                (-0.55, -0.55, 0.12, 0.57),
                (-0.55, 0.03, 0.57, 0.57),
                (0.03, 0.37, 0.57, 1.14),
                (0.37, 0.56, 1.14, 1.14),
                (0.56, 0.56, 1.14, 0.12),
            ):
                points = (slat(a, u, z), slat(b, u, z), slat(b, v, w), slat(a, v, w))
                art.face(points, ((IVORY if j % 3 else WHITE),) * 4)
        for i in range(3):
            previous = None
            for j in range(20):
                a = j * 0.365
                r = 0.64 * (1 - j / 24)
                point = p(0, -0.61 - r * sin(a), 4.6 + i * 0.65 + r * cos(a))
                if previous:
                    beam(art, previous, point, 0.049, 0.06, TEAL)
                previous = point
    for side in (-1, 1):
        if side == 1 and not curled:
            continue
        span = 2.36 if side == -1 else 1.39
        height = 5.4 if side == -1 else 5.92
        q = side * span
        beam(art, p(0, 0, 6.56), p(0, q, height + 0.74), 0.11, 0.09, IRON)
        beam(art, p(0, 0, 5.08), p(0, 0.77 * q, height + 0.77), 0.08, 0.065, TEAL)
        art.tube(p(0, q, height), 0.126, 0.267, 0.55, LAMP, IVORY, 9, LAMP)
        art.tube(p(0, q, height + 0.53), 0.379, 0.071, 0.28, IRON, TEAL, 9)


def avenue(k, art, stone_mesh, people):
    corner_house(k, art, stone_mesh)
    for d in range(46, 2110, 13):
        p, h = frame(k, d, 5.84)
        for z, r, c in ((0.02, 0.121, LEAD), (0.24, 0.082, IVORY), (0.34, 0.083, LEAD)):
            art.tube(p(0, 0, z), r, r, 0.24 if z < 0.1 else 0.12, c, c, 5, c)
    for d, side in (
        (56, -1),
        (74, 1),
        (113, 1),
        (136, -1),
        (151, 1),
        (167, -1),
        (169, 1),
    ):
        tree(art, k, d, side)
    for d in (52, 86, 128, 173, 2222, 2269, 4533, 4563, 4587, 4612, 4643, 6731, 6810):
        for side in (-1, 1):
            if d == 86 and side > 0:
                continue
            curl = 4520 < d < 4660
            if curl and d == 4587 and side < 0:
                continue
            p, h = frame(
                k,
                d,
                side * (15.52 if curl else 18.2 if d > 6700 else 10.35),
                side * pi / 2,
            )
            lamp(art, p, h, curl)
    # Openings beyond the rail for the drummers. Keep the dragon's space clear.
    for d, side in ((4578, 1), (4599, -1), (4610, 1), (4617, -1), (4630, 1)):
        p, _ = frame(k, d, side * 10.32, side * 0.87)
        rectangle(people, p, 0, 0, 0.14, 3.17, 2.31, (0.509, 0.509, 0.991, 0.991))


def tiled_roof(art, p, x, y, z, r):
    """Blue, yellow and ochre glazed lanes over the drum of the Generalitat."""
    art.tube(p(x, y, z - 1.42), r, r, 1.45, HONEY, LIMESTONE, 24)
    art.tube(p(x, y, z - 0.38), r * 1.08, r * 1.08, 0.41, LIMESTONE, IVORY, 24, CREAM)
    for i in range(20):

        def shell(j, k):
            a = tau * j / 20
            b = 0.29 * k
            return p(x + r * cos(a) * cos(b), y + r * sin(a) * cos(b), z + r * sin(b))

        for k in range(5):
            tint = (TILE, LAMP, TILE, lin(0xD36F22))[(i + k) % 4]
            art.face(
                (shell(i, k), shell(i + 1, k), shell(i + 1, k + 1), shell(i, k + 1)),
                (tint,) * 4,
            )
    art.tube(p(x, y, z + r * 0.93), 0.41, 0.31, 0.94, HONEY, LIMESTONE, 8)
    art.tube(p(x, y, z + r * 0.93 + 0.91), 0.49, 0.03, 0.58, GOLD, IRON, 8)


def palace(k, art, walls, side):
    palau = side > 0
    p, h = frame(k, 6799 if palau else 6793, side * 23.4, side * 1.06)
    span = 40.2
    top = 15.1 if palau else 16.24
    stone(art, p, h, 0, 5.94, -0.35, span, 12.2, top + 0.35, OLD)
    for x in (-20.15, 20.15):
        picture(
            walls,
            (p(x, -0.18, 0.12), p(x, 12.07, 0.12), p(x, 12.07, top), p(x, -0.18, top)),
            ((0.507, 0.509), (0.996, 0.509), (0.996, 0.996), (0.507, 0.996)),
        )
    for x in (-14.27, 0, 14.27):
        if x:
            rectangle(
                walls,
                p,
                x,
                -0.21,
                0.12,
                11.73,
                top - 0.12,
                (0.505, 0.505, 0.995, 0.995),
            )
        else:
            rectangle(
                walls,
                p,
                x,
                -0.23,
                0.12,
                16.93,
                top - 0.12,
                (0.504, 0.004, 0.996, 0.496),
            )
    for x in (-20, -8.41, 8.41, 20):
        stone(art, p, h, x, -0.34, 0.11, 0.84, 0.88, top, HONEY)
        for j in range(8):
            stone(art, p, h, x, -0.57, 0.19 + j * 0.91, 0.94, 0.56, 0.84, LIMESTONE)
    for z, b, tint in (
        (0.12, 0.33, HONEY),
        (7.21, 0.32, IVORY),
        (top - 0.44, 0.5, LIMESTONE),
        (top + 0.06, 0.28, IVORY),
    ):
        stone(art, p, h, 0, -0.27, z, span + 0.71, 1.43, b, tint)
    for x in (-17.88, -14.39, -10.82, 10.82, 14.39, 17.88):
        stone(art, p, h, x, -0.37, 8.9, 2.56, 0.56, 0.32, IVORY)
        stone(art, p, h, x, -0.31, 12.78, 2.74, 0.61, 0.27, IVORY)
        art.roof(p(x, -0.44, 13), 0.45, 2.21, 0.58, h, LIMESTONE)
    # The Palau's equestrian niche is over the balcony. City Hall has four Ionic columns.
    if palau:
        tiled_roof(art, p, 0, 2.28, 18.88, 4.86)
        for x in (-7, -4.1, 4.1, 7):
            column(art, p, x, -0.67, 7.56, 0.328, 7.13)
        stone(art, p, h, 0, -0.98, 7.28, 9.32, 1.13, 0.43, IVORY)
        art.roof(p(0, -0.8, 15.34), 1.47, 15.7, 2.95, h, LIMESTONE)
        arch(art, p, 0, -0.65, 4.12, 2.22, 1.84, 0.28, HONEY)
        for sign in (-1, 1):
            pennant(art, p, 5.57 * sign, -1.19, 14.37, 1.89, 6.4)
    else:
        stone(art, p, h, 0, -0.83, 15.62, 16, 2.12, 0.72, LIMESTONE)
        stone(art, p, h, 0, -1, 7.3, 17.86, 2.02, 0.44, IVORY)
        for x in (-6.32, -2.15, 2.15, 6.32):
            column(art, p, x, -1.18, 7.7, 0.388, 7.92)
            for t in (-0.38, 0.38):
                art.tube(p(x + t, -1.57, 15.04), 0.137, 0.153, 0.36, GOLD, IVORY, 6)
        for x in (-5, 5):
            arch(art, p, x, -0.53, 4.12, 1.27, 1.38, 0.21, IVORY)
            stone(art, p, h, x, -0.384, 2.0, 2.15, 0.13, 2.41, LEAD)
            stone(art, p, h, x, -0.5, 1.91, 2.47, 0.65, 0.24, HONEY)
            art.tube(p(x, -0.61, 2.08), 0.46, 0.31, 1.69, HONEY, LIMESTONE, 9)
            art.tube(p(x, -0.61, 3.76), 0.235, 0.21, 0.48, HONEY, LIMESTONE, 8, IVORY)
        for x in range(-7, 8):
            stone(art, p, h, x, -1.83, 7.77, 0.115, 0.133, 0.98, LIMESTONE)
        stone(art, p, h, 0, -1.83, 8.71, 15, 0.216, 0.19, IVORY)
        pennant(art, p, 0, -2.03, 8.87, 6.81, 2.27)
    for x in (-6, 0, 6):
        beam(art, p(x, -0.61, top + 0.31), p(x, -0.61, top + 4.39), 0.06, 0.06, IRON)
        pennant(art, p, x, -0.61, top + 4.29, 1.3, 1.16)


def lancets(art, p, h, x, y, z, span, height, groups):
    stride = span / groups
    for j in range(groups):
        dx = x - span / 2 + (j + 0.5) * stride
        spring = z + height * 0.69
        stone(art, p, h, dx, y, z, stride * 0.83, 0.086, height * 0.69, GLASS)
        art.face(
            (
                p(dx - stride * 0.41, y - 0.06, spring),
                p(dx + stride * 0.41, y - 0.06, spring),
                p(dx, y - 0.06, z + height),
            ),
            (GLASS,) * 3,
        )
        arch(
            art,
            p,
            dx,
            y - 0.077,
            spring,
            stride * 0.466,
            height * 0.32,
            0.105,
            LIMESTONE,
            True,
            12,
        )
        stone(art, p, h, dx, y - 0.097, z, 0.071, 0.09, height * 0.69, HONEY)


def cathedral(k, art, walls, front):
    # Retain the carved stonework of the local texture on separate depths.
    # Behind it the octagonal crossing tower and nave carry round to the sides.
    p, h = frame(k, 9364, 31, 0.64)
    width = 25.8
    top = 32.25
    z = 1.83
    stone(art, p, h, 0, 15, -0.16, width - 1.5, 27, 14.7, OLD)
    art.roof(p(0, 15, 14.5), 27.2, width - 1.33, 2.84, h, LEAD)
    for sign in (-1, 1):
        for j in range(6):
            v = 3.11 + 4.42 * j
            stone(art, p, h, sign * 12.24, v, 1.12, 1.21, 0.78, 14.6, HONEY)
            turret(art, p, sign * 12.24, v, 15.7, 0.61, 1.78, LIMESTONE)
        turret(art, p, sign * 10.7, 21.7, 14, 2, 6.95, LIMESTONE)
    for x, w, hole in ((0, 3.17, 23.6), (-8.5, 1.47, 18), (8.5, 1.47, 18)):
        art.tube(p(x, w + 0.8, 13.5), w, w * 0.83, hole - 13.5, OLD, HONEY, 8)
        art.tube(p(x, w + 0.8, hole), w * 0.783, 0.052, 3.38, HONEY, LIMESTONE, 8)
    for a, b, fwd in (
        (0, 0.176, 0),
        (0.176, 0.326, 0.42),
        (0.326, 0.674, 1.14),
        (0.674, 0.824, 0.42),
        (0.824, 1, 0),
    ):
        rectangle(
            front,
            p,
            width * ((a + b) * 0.5 - 0.5),
            -fwd,
            z,
            width * (b - a),
            top,
            (a, 0, b, 1),
        )
    for x in (-11.77, -7.32, -4.38, 4.38, 7.32, 11.77):
        projection = 1.47 if abs(x) < 5 else 0.64
        high = 13.75 if abs(x) > 9 else 15.08
        stone(
            art,
            p,
            h,
            x,
            0.12 - projection * 0.5,
            z,
            0.64,
            projection + 2.91,
            high,
            LIMESTONE,
        )
        for up in (1.03, 4.91, 10.31, high):
            stone(art, p, h, x, -projection, z + up, 0.84, 0.99, 0.22, IVORY)
        turret(art, p, x, -projection * 0.55, z + high, 0.487, 0.95, LIMESTONE)
    for x in (-4.2, 4.2):
        turret(art, p, x, -1.48, z + 14.81, 0.388, 2.26, IVORY)
    for i in range(5):
        y = -1.24 - i * 0.185
        rise = 4.17 + 0.234 * i
        w = 2.18 + 0.28 * i
        arch(
            art,
            p,
            0,
            y,
            z + 3.86,
            w,
            rise,
            0.143,
            (IVORY, LIMESTONE, HONEY)[i % 3],
            True,
            22,
        )
        for s in (-1, 1):
            column(art, p, w * s, y, z, 0.087, 3.86)
    # Ten stone treads across the front and stepped handrails on both sides.
    for j in range(10):
        stone(
            art,
            p,
            h,
            0,
            -7.76 + j * 0.57,
            0,
            27 + j * 0.08,
            0.582,
            0.291 + j * 0.171,
            LIMESTONE,
        )
    stone(art, p, h, 0, -0.1, -0.23, 27.18, 4.5, z + 0.229, LIMESTONE)
    for x in (-10.3, -5.44, 5.44, 10.3):
        for j in (0, 3, 6, 9):
            stone(
                art,
                p,
                h,
                x,
                -7.76 + j * 0.57,
                0.291 + j * 0.171,
                0.062,
                0.064,
                0.91,
                IRON,
            )
        beam(art, p(x, -7.76, 1.2), p(x, -2.63, 2.74), 0.09, 0.082, TEAL)
    for x in (-19.14, 19.14):
        stone(art, p, h, x, 6, -0.12, 11.4, 11, 12.47, OLD)
        rectangle(walls, p, x, 0.36, 0.11, 11.4, 12.17, (0.501, 0.504, 0.996, 0.993))
        stone(art, p, h, x, 0.26, 12.18, 11.87, 0.75, 0.46, HONEY)


def bisbe(k, art, walls):
    # Side alley with three tracery lights and a low Gothic bridge.
    p, h = frame(k, 9331, -13.92, -pi / 2)
    for sign in (-1, 1):
        x = sign * 11.25
        stone(art, p, h, x, 8.2, -0.21, 15.5, 24.1, 15.31, HONEY)
        rectangle(walls, p, x, -3.93, 0.12, 15.4, 15.03, (0.009, 0.51, 0.498, 0.992))
        stone(art, p, h, x, -4.18, 14.95, 15.8, 1.18, 0.41, LIMESTONE)
        for depth in (-0.05, 7.85, 15.75):
            for u in (x - 7.81, x + 7.81):
                picture(
                    walls,
                    (
                        p(u, depth - 3.95, 0.13),
                        p(u, depth + 3.95, 0.13),
                        p(u, depth + 3.95, 15.05),
                        p(u, depth - 3.95, 15.05),
                    ),
                    ((0.511, 0.509), (0.758, 0.509), (0.758, 0.989), (0.511, 0.989)),
                )
        pennant(art, p, x - 4.64, -4.18, 9.27, 2.18, 4.18)
    stone(art, p, h, 0, 1, 5.73, 7.34, 1.71, 3.07, OLD)
    for z in (5.76, 8.97):
        stone(art, p, h, 0, 0.94, z, 7.64, 2.39, 0.33, LIMESTONE)
    lancets(art, p, h, 0, 0.022, 6.26, 6.68, 2.61, 3)
    arch(art, p, 0, -0.118, 4.02, 3.82, 2, 0.347, LIMESTONE, True, 16)
    for x in (-3.39, -1.1, 1.1, 3.39):
        turret(art, p, x, 0, 9.14, 0.29, 0.73, HONEY)
    art.roof(p(0, 0.92, 9.3), 7.2, 1.63, 0.79, h - pi / 2, LEAD)
    for x in (-24, 24):
        art.tube(p(x, 1, -0.23), 4.46, 4.47, 12.81, OLD, HONEY, 14, LIMESTONE)
        art.tube(p(x, 1, 12.12), 4.64, 4.72, 0.43, OLD, LIMESTONE, 14, LIMESTONE)


def squares(k, art, walls, front, people):
    for side in (-1, 1):
        palace(k, art, walls, side)
        for d in (6738, 6815):
            p, h = frame(k, d, side * 33, side * pi / 2)
            stone(art, p, h, 0, 5, -0.27, 25.8, 10, 17.5, OLD)
            rectangle(walls, p, 0, -0.14, 0.14, 25.8, 17.06, (0.006, 0.51, 0.49, 0.991))
            for x in (-12.97, 12.97):
                picture(
                    walls,
                    (
                        p(x, -0.12, 0.14),
                        p(x, 10.14, 0.14),
                        p(x, 10.14, 17.12),
                        p(x, -0.12, 17.12),
                    ),
                    ((0.009, 0.503), (0.265, 0.503), (0.265, 0.993), (0.009, 0.993)),
                )
            pennant(art, p, 0, -0.29, 12.47, 2.68, 5.41)
    for d in (9310, 9359, 9384):
        p, h = frame(k, d, 7.42, pi / 2)
        lamp(art, p, h, False)
        for x in (-5.1, 4.7):
            rectangle(
                people, p, x, 0.62, 0.13, 4.95, 2.14, (0.012, 0.009, 0.492, 0.491)
            )
    cathedral(k, art, walls, front)
    bisbe(k, art, walls)

    for d in (6822, 9385):
        w = 17.6 if d == 6822 else 13.9
        for side in (-1, 1):
            p, h = frame(k, d, w * side, side * 0.22)
            stone(art, p, h, 0, 6, -0.2, 14, 12, 14.6, OLD)
            rectangle(
                walls, p, 0, -0.056, 0.13, 14, 14.24, (0.506, 0.506, 0.996, 0.996)
            )
            pennant(art, p, 2.73 * side, -0.4, 11.1, 1.785, 3.67)
            stone(art, p, h, 0, -0.1, 14.2, 14.48, 0.81, 0.44, LIMESTONE)
            rectangle(people, p, 0, -2.71, 0.12, 5.28, 2.12, (0.006, 0.006, 0.49, 0.49))
    p, h = frame(k, 9313, 18.3, 1.18)
    for j in range(3):
        stone(art, p, h, 8 * j - 6, 12.14, -0.11, 8.03, 6.04, 15.31, OLD)
        stone(art, p, h, 8 * j - 6, 9.1, 15.16, 8.03, 0.73, 0.44, HONEY)
        rectangle(
            walls, p, 8 * j - 6, 9, 0.08, 8.12, 15.28, (0.506, 0.506, 0.996, 0.996)
        )
        rectangle(
            people, p, 5 * j - 4, 2.74, 0.13, 5.12, 2.19, (0.506, 0.006, 0.998, 0.49)
        )
    for x in (-10.07, 14.08):
        picture(
            walls,
            (p(x, 9, 0.13), p(x, 15.17, 0.13), p(x, 15.17, 15.21), p(x, 9, 15.21)),
            ((0.731, 0.509), (0.91, 0.509), (0.91, 0.993), (0.731, 0.993)),
        )
    for d in (9314, 9335, 9341, 9347):
        p, h = frame(k, d, 14.58, 1.04)
        rectangle(people, p, 0, 0, 0.12, 4.39, 2.06, (0.006, 0.006, 0.49, 0.49))
    for side in (-1, 1):
        for d in (6747, 6753, 6759, 6765, 6782, 6788, 6794, 6800, 6806, 6812):
            if side < 0 and d in (6765, 6782):
                continue
            p, h = frame(k, d, side * 9.78, side * pi / 2)
            rectangle(
                people,
                p,
                0,
                0.2,
                0.12,
                5.91,
                2.13 if d % 4 else 2.27,
                (0.506, 0.006, 0.996, 0.49) if d % 4 else (0.006, 0.006, 0.493, 0.49),
            )
            for x in (-2.91, 0, 2.91):
                stone(art, p, h, x, -0.33, 0.12, 0.092, 0.071, 0.89, IRON)
            for z in (0.42, 0.96):
                stone(art, p, h, 0, -0.33, z, 5.98, 0.076, 0.083, TEAL)
            if d % 4 == 1:
                pennant(art, p, 0.63, -0.45, 0.98, 1.27, 0.66)
