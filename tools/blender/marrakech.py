"""The square, reed-covered Semmarine and the ochre defences of Marrakech."""

import math

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth


def heading(d):
    return -0.24 * math.sin(d / 100) * math.cos(d / 270 + 1) + 0.16 * math.sin(d / 347)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    z = 465
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (s["level"] - mean) * 0.0015 if 0 <= d < length else 0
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
        h = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.15


def square(d):
    return max(1 - smooth(2750, 3300, d), smooth(8600, 9060, d) * (1 - smooth(10100, 10700, d)))


def road(r, st, length, col, bc):
    b = bc.Builder("MedinaPaving", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        for a, c, t in ((-3.25, -2.9, 0x815253), (-2.9, 2.9, 0xA06F5E), (2.9, 3.25, 0x815253)):
            b.quad(r.at(i, a), r.at(i + 1, a), r.at(i + 1, c), r.at(i, c))
            for idx, v in ((i, a), (i + 1, a), (i + 1, c), (i, c)):
                d = r.s[idx]["d"]
                angle = d * 0.604 + v * 0.129
                warm = math.exp(-1.62 * (1 + math.cos(angle)))
                low = lin(t)
                cool = (
                    0.28 * (1 - smooth(0.14, 0.88, abs((d + v * 0.22) % 3.42 - 1.71))) if 5540 < d < 7940 else 0
                )
                b.colours.append(
                    (
                        low[0] * (0.91 + warm * 0.65 - cool),
                        low[1] * (0.96 + warm * 0.48 - cool),
                        low[2] * (1.30 + 0.12 * warm - cool),
                        1,
                    )
                )
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("JemaaSquare", "terrain")
    b.colours = []
    for i in range(len(r.s) - 1):
        for a, c, t in ((-700, -72, 0xAD8978), (-72, -3, 0x996956), (3, 72, 0x915E52), (72, 700, 0xAE8D75)):
            b.quad(r.at(i, a, -0.16), r.at(i + 1, a, -0.16), r.at(i + 1, c, -0.16), r.at(i, c, -0.16))
            for idx, v in ((i, a), (i + 1, a), (i + 1, c), (i, c)):
                glow = math.exp(-1.99 * (1 + math.cos(r.s[idx]["d"] * 0.604 + v * 0.129)))
                red, green, blue, _ = lin(t)
                b.colours.append((red * (0.73 + glow * 0.76), green * (0.72 + 0.48 * glow), blue * 0.91, 1))
    b.build(col)

    def height(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.16

    return None, height


def tile(mesh, pts, n):
    u = (n % 2) * 0.5
    v = (1 - n // 2) * 0.5
    picture(
        mesh,
        pts,
        ((u + 0.008, v + 0.008), (u + 0.492, v + 0.008), (u + 0.492, v + 0.492), (u + 0.008, v + 0.492)),
    )


def frame(k, station, lane, angle=0):
    # Offset in the game is positive to the right. The Blender path faces +X.
    p = k.road.pos(station, -lane)
    h = k.s[k.road.index(station)]["h"] + angle
    cu, su = math.cos(h), math.sin(h)

    def at(x, y, z):
        return p[0] + su * x - cu * y, p[1] - cu * x - su * y, p[2] + z

    return at, h


def plaque(art, glow, at, x, y, z, number, radius):
    # A black enamel face, cream and ochre keylines and a pair of iron scrolls.
    def pt(a, r, depth):
        return at(x + r * math.cos(a), y + depth, z + r * math.sin(a))

    for r, c, depth in (
        (1.0, 0x342332, 0),
        (0.935, 0xF8A937, 0.011),
        (0.876, 0xF8D77B, 0.023),
        (0.808, 0x212234, 0.036),
    ):
        for i in range(24):
            a = i * math.tau / 24
            b = (i + 1) * math.tau / 24
            glow.face((pt(a, r * radius, depth), pt(b, r * radius, depth), at(x, y + depth, z)), (lin(c),) * 3)
    origin = at(x, y + 0.051, z - 0.33 * radius)
    right = tuple(q - p for q, p in zip(at(x + 1, y + 0.051, z - 0.33 * radius), origin))
    words(glow, str(number), origin, right, (0, 0, 1), radius * 1.02, radius * 1.35, 0xFFF4BE)
    iron = lin(0x26212E)
    for sign in (-1, 1):
        prev = at(x + sign * radius * 0.93, y, z)
        for j in range(19):
            a = math.pi - j * 0.4625
            r = radius * (0.54 - 0.020 * j)
            q = at(x + sign * radius * 1.47 + sign * r * math.cos(a), y, z + r * math.sin(a))
            beam(art, prev, q, 0.043, 0.043, iron)
            prev = q
        beam(
            art,
            at(x + sign * radius * 0.62, y, z - radius * 0.65),
            at(x + sign * radius * 0.62, y, z - radius * 1.25),
            0.048,
            0.048,
            iron,
        )


def bulb(glow, p, r=0.095):
    cream = lin(0xFFFFE5)
    glow.tube(p, r * 0.8, r, 1.6 * r, lin(0xFFA653), cream, 7, cream)


def horseshoe(batch, at, x, y, z, r, h, tint):
    # Arch inset drawn as a filled semicircle above two vertical reveals.
    batch.face((at(x - r, y, z), at(x + r, y, z), at(x + r, y, z + h), at(x - r, y, z + h)), (lin(tint),) * 4)
    for i in range(9):
        a, b = i * math.pi / 9, (i + 1) * math.pi / 9
        batch.face(
            (
                at(x, y, z + h),
                at(x + r * math.cos(a), y, z + h + r * math.sin(a)),
                at(x + r * math.cos(b), y, z + h + r * math.sin(b)),
            ),
            (lin(tint),) * 3,
        )


def minaret(k, art, glow):
    # Lit sandstone, recessed arches, green tile border, lantern and gilded finial.
    at, h = frame(k, 218, -78)
    stone = lin(0xECA763)
    glow.box(at(0, 0, -1), (13, 13, 55.8), h, stone, 0.44)
    for z in (18, 35, 48.2, 53.1, 54.8):
        glow.box(at(0, 0, z), (13.56, 13.56, 0.48), h, lin(0xFFD077))
    for j in range(9):
        for side in (-1, 1):
            for v in [(side * 6.23, -5.8 + j * 1.45), (-5.8 + j * 1.45, side * 6.23)]:
                for n in range(3):
                    w = 1.05 - 0.26 * n
                    glow.box(at(*v, 55.15 + n * 0.44), (w, w, 0.46), h, stone)
    for turn in range(4):
        face, _ = frame(k, 218, -78, turn * math.pi * 0.5)
        for z, count, height in [(19, 2, 5.3), (29, 3, 2.9), (37, 3, 6.7)]:
            for i in range(count):
                mid = (i - (count - 1) * 0.5) * 10.2 / count
                r = 4.6 / count
                horseshoe(glow, face, mid, 6.53, z, r, height, 0x975344)
                horseshoe(glow, face, mid, 6.58, z + 0.1, r * 0.66, height - 0.06, 0xFFBC69)
                horseshoe(glow, face, mid, 6.63, z + 0.2, r * 0.32, height - 0.38, 0x603544)
        for i in range(14):
            for j in range(3):
                c = (0x247D76, 0xF4D493)[(i + j) % 2]
                u = i * 0.88 - 5.72
                v = 49.35 + 1.24 * j
                glow.face(
                    (
                        face(u - 0.44, 6.58, v),
                        face(u, 6.58, v - 0.61),
                        face(u + 0.44, 6.58, v),
                        face(u, 6.58, v + 0.61),
                    ),
                    (lin(c),) * 4,
                )
        horseshoe(glow, face, 0, 3.34, 57.25, 1.24, 4.16, 0x783C38)
    for z, c in ((48.88, 0x146561), (52.62, 0x146561)):
        glow.box(at(0, 0, z), (13.2, 13.2, 0.43), h, lin(c))
    glow.box(at(0, 0, 55.3), (6.48, 6.48, 8.5), h, stone)
    glow.box(at(0, 0, 63.8), (6.88, 6.88, 0.52), h, lin(0x126960))
    glow.tube(at(0, 0, 64.3), 3.12, 2.13, 1.32, lin(0xC88246), stone, 18)
    glow.tube(at(0, 0, 65.6), 2.13, 0.26, 0.8, stone, lin(0xFCD681), 18)
    art.tube(at(0, 0, 66.2), 0.21, 0.13, 7.35, lin(0x92632F), lin(0xE6C184), 8)
    for z, r in ((67.7, 1.23), (69.9, 0.88), (71.58, 0.59)):
        glow.tube(at(0, 0, z - r * 0.73), r * 0.51, r, r * 0.74, lin(0x9C571D), lin(0xF7A72F), 12)
        glow.tube(at(0, 0, z), r, r * 0.41, r * 0.85, lin(0xF7A72F), lin(0xFFF389), 12)


def terrace(k, art, glow, d, side, distance, size, number):
    # Staggered terrace levels with shaded courtyard openings above the shop floor.
    at, h = frame(k, d, distance * side, -side * 1.34)
    width = size * 3.3
    wall = (0xCF724E, 0xB35842, 0xAF6C55, 0xCD7143)[number % 4]
    art.box(at(0, -2.5, -0.56), (5, width, 6.65), h, lin(wall))
    for z in (0, 3.28, 6.15):
        art.box(at(0, 0.1, z), (0.78, width + 0.4, 0.28), h, lin(0x386356))
        art.box(at(0, 0.23, z - 0.22), (0.56, width, 0.23), h, lin(0xFFC589))
    if number % 4 == 0:
        art.tube(at(-2, -1.96, 7.45), 1.51, 1.46, 2.142, lin(0xAF614F), lin(0xC46B4F), 12)
        art.tube(at(-2, -1.96, 9.596), 1.538, 0.933, 0.783, lin(0x883933), lin(0xDF833A), 12)
        art.tube(at(-2, -1.96, 10.355), 0.947, 0.042, 0.243, lin(0xDB753F), lin(0xF49F67), 12)
    for j in range(size):
        x = 3.25 * (j - (size - 1) / 2)
        for z in (0.28, 3.63):
            horseshoe(art, at, x, 0.03, z, 1.34, 1.30, 0xF0B476)
            horseshoe(glow, at, x, 0.061, z, 1.19, 1.22, 0x672D32)
            for s in (-1, 1):
                glow.box(
                    at(x + 0.63 * s, 0.082, z + 0.18),
                    (0.06, 0.705, 1.50),
                    h,
                    lin(0xFFBA59 if j % 3 else 0xF96B26),
                )
            art.box(at(x, 0.21, z + 0.12), (0.12, 2.32, 0.44), h, lin(0x462030))
        if number % 2:
            art.tube(at(x, -1, 7.65), 0.04, 0.04, 1.61, lin(0x74442A), lin(0x74442A), 6)
            art.tube(at(x, -1, 8.64), 1.74, 0.11, 0.7, lin(0x924534), lin(0xF59C47), 12)
        else:
            for off in (-1.49, 1.49):
                art.box(at(x + off, 0.22, 6.32), (0.155, 0.155, 2.59), h, lin(0x512739))
            art.box(at(x, -1.2, 8.9), (3.68, 3.4, 0.2), h, lin(0x4C2531))
            for sx in (x - 0.73, x + 0.73):
                art.tube(at(sx, 0.26, 8.12), 0.025, 0.025, 0.97, lin(0x422036), lin(0x422036), 5)
                glow.tube(at(sx, 0.27, 7.9), 0.29, 0.12, 0.35, lin(0xFFF4A4), lin(0xEC9039), 9)
        for u in range(4):
            xx = x + u * 0.77 - 1.16
            art.box(at(xx, 0.28, 6.46), (0.046, 0.052, 0.94), h, lin(0x582C2B))
            if j in [0, size - 1]:
                art.tube(at(xx, 0.14, 6.92), 0.19, 0.08, 0.7 + 0.28 * (u % 2), lin(0x183732), lin(0x60683D), 6)
        bulb(glow, at(x, 0.42, 5.45), 0.117)
    art.box(at(0, 0.23, 7.39), (0.18, width, 0.125), h, lin(0x5A2928))
    if number % 4 == 2:
        art.box(at(0, 0.44, 8.98), (0.25, 6.27, 1.69), h, lin(0x45323B))
        words(glow, "CAFÉ", at(0, 0.59, 9.24), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 1.53, 5.59, 0xFFBF50)


def palm_crown(k, art, d, lane, height):
    at, h = frame(k, d, lane)
    dark = lin(0x251F32)
    art.tube(at(0, 0, -0.3), 0.3, 0.156, height + 0.45, lin(0x50382D), dark, 9)
    for i in range(18):
        a = h + i * 2.4

        def frond(t, side, i=i, a=a):
            w = side * (0.03 + 0.36 * math.sin(t * math.pi))
            reach = (3.75 + (i % 5) * 0.165) * t
            z = height + 3.75 * t * (1 - t) + (i % 5 - 2) * 1.18 * t
            return at(
                reach * math.cos(a) - w * math.sin(a),
                reach * math.sin(a) + w * math.cos(a),
                z - 0.15 * (side == -1),
            )

        for j in range(5):
            art.face(
                (frond(j / 5, -1), frond((j + 1) / 5, -1), frond((j + 1) / 5, 1), frond(j / 5, 1)),
                (dark, dark, lin(0x25473C), dark),
            )


def gateway(k, art):
    stone = lin(0xBB8165)
    for d in (11380,):
        at, h = site(k, d, 0)
        for j in (-1, 1):
            art.box(at(0, j * 10, -0.5), (3.6, 11, 8.3), h, stone)
            art.box(at(0, j * 5.55, -0.25), (5.38, 3.35, 9.9), h, lin(0xC08A6E))
            for n in range(12):
                art.box(at(0, j * (4.2 + n * 0.91), 7.8), (3.72, 0.51, 0.85), h, stone)
        # Open arch with a curved soffit between its two facades.
        for n in range(28):
            a = math.pi * n / 28
            b = math.pi * (n + 1) / 28

            def rim(u, t, at=at):
                return at(u, 4.65 * math.cos(t), 3.88 + 3.65 * math.sin(t))

            for u in (-1.82, 1.82):
                p, q = rim(u, a), rim(u, b)
                art.face((p, q, at(u, 4.65 * math.cos(b), 8.9), at(u, 4.65 * math.cos(a), 8.9)), (stone,) * 4)
            art.face((rim(-1.82, a), rim(1.82, a), rim(1.82, b), rim(-1.82, b)), (lin(0xA76F58),) * 4)

            def outer(t, at=at):
                return at(-1.86, 5.03 * math.cos(t), 3.88 + 4.03 * math.sin(t))

            def inner(t):
                return rim(-1.86, t)

            pigment = lin((0xDCB18B, 0xD1A17D, 0xCAA17F)[n % 3])
            art.face((inner(a + 0.006), inner(b - 0.006), outer(b - 0.006), outer(a + 0.006)), (pigment,) * 4)
        for sign in (-1, 1):
            for j in range(9):
                art.box(at(-2.72, sign * 5.59, j * 0.94 + 0.12), (0.10, 3.27, 0.12), h, lin(0xC99A7D))
            art.box(at(-2.70, sign * 5.59, 8.84), (0.21, 3.54, 0.22), h, lin(0xDBAE88))
            for j in range(4):
                art.box(at(-0.1, sign * 5.58 - 1.14 + j * 0.74, 9.62), (5.55, 0.40, 0.64), h, lin(0xC49475))


def shade(art, at, x, y, width, depth):
    # A low, warm contact darkens at the feet of the night market crowd.
    c = lin(0x5E3B39)
    for i in range(9):
        a, b = i * math.tau / 9, (i + 1) * math.tau / 9
        art.face(
            (
                at(x, y, -0.13),
                at(x + width * math.cos(b), y + depth * math.sin(b), -0.13),
                at(x + width * math.cos(a), y + depth * math.sin(a), -0.13),
            ),
            (c, c, c),
        )


def shopper(art, at, x, y, turn, colour, height=1):
    # Stalls face different ways. Distinct postures in pairs leave gaps to see through.
    shade(art, at, x, y, 0.376, 0.28)
    cs, sn = math.cos(turn), math.sin(turn)

    def point(u, v, z):
        return at(x + cs * u - sn * v, y + sn * u + cs * v, z * height - 0.15)

    style = int(abs(turn * 13.4 + x * 5)) % 7
    skin = lin((0x80402A, 0xA56037, 0xBE7B51, 0xE6A36B)[style % 4])
    coat = lin(colour)
    pants = lin(0x33283A)
    trim = lin(0xF4CF88 if style % 2 else 0xDFC8AC)
    waist = 0.733 if style % 3 else 0.421
    for s in [-1, 1]:
        knee = point(0.108 * s, 0.05 - 0.09 * s, 0.49)
        foot = point(0.126 * s, -0.122 * s, 0.066)
        beam(art, point(0.1 * s, 0, 0.88), knee, 0.133, 0.155, pants)
        beam(art, knee, foot, 0.118, 0.125, pants)
        beam(art, foot, point(0.126 * s, 0.163 - 0.122 * s, 0.063), 0.138, 0.089, lin(0x402332))
        elbow = point(0.28 * s, 0.095, 1.108 + style * 0.013)
        if style in [1, 5]:
            hand = point(0.045 * s, 0.354, 1.19 + 0.071 * s)
        elif style in [3, 4] and s > 0:
            hand = point(0.198, 0.244, 1.534)
        else:
            hand = point(0.234 * s, 0.197, 0.863 + s * 0.015)
        beam(art, point(0.179 * s, 0.004, 1.362), elbow, 0.126, 0.147, coat)
        beam(art, elbow, hand, 0.109, 0.111, coat)
        art.tube(hand, 0.053, 0.054, 0.088, skin, skin, 7, skin)
    art.tube(point(0, 0, waist), 0.234, 0.172, (1.162 - waist) * height, coat, coat, 9)
    art.tube(point(0, 0, 1.134), 0.178, 0.236, 0.197 * height, coat, coat, 10)
    art.tube(point(0, 0, 1.323), 0.237, 0.099, 0.123 * height, coat, coat, 10, coat)
    art.tube(point(0, 0, 0.976), 0.218, 0.214, 0.036 * height, trim, trim, 10)
    art.tube(point(0, 0, 1.392), 0.068, 0.067, 0.142 * height, skin, skin, 7)
    art.tube(point(0, 0.024, 1.465), 0.076, 0.124, 0.157 * height, skin, skin, 9)
    art.tube(point(0, 0.024, 1.612), 0.125, 0.084, 0.099 * height, skin, skin, 9, skin)
    hair = lin(0x29212A if style not in [0, 3] else 0xC8A98D)
    art.tube(point(0, 0, 1.615), 0.136, 0.118, 0.085 * height, hair, hair, 10, hair)
    art.tube(point(0, 0, 1.691), 0.121, 0.053, 0.056 * height, hair, hair, 10, hair)
    for s in [-1, 1]:
        art.tube(point(0.047 * s, 0.137, 1.584), 0.014, 0.012, 0.019, pants, pants, 5, pants)
    art.tube(point(0, 0.132, 1.53), 0.031, 0.019, 0.066, skin, skin, 7, skin)
    if style in [0, 4, 6]:
        art.tube(point(0, 0, 1.654), 0.156, 0.128, 0.083 * height, trim, trim, 10, trim)
        art.tube(point(0, 0, 1.734), 0.132, 0.083, 0.041 * height, coat, coat, 10, coat)
    if style in [2, 5]:
        art.tube(point(0, 0.017, 1.374), 0.147, 0.139, 0.089 * height, trim, trim, 10, trim)
        for side in [-1, 1]:
            beam(art, point(side * 0.075, 0.121, 1.422), point(side * 0.116, 0.211, 1.009), 0.058, 0.044, trim)


def cook_stand(k, art, glow, d, lane, angle, number):
    at, h = frame(k, d, lane, angle)
    shade(art, at, 0, 0.59, 1.97, 0.85)
    radius = 0.585
    ink = lin(0x282235)
    if number in [14, 33]:
        plaque(art, glow, at, 0, 0.23, 3.05, number, radius)
        for x in [-1.1, -0.64, 0.64, 1.1]:
            beam(art, at(x, 0.813, 2.31), at(x, 0.813, 2.067), 0.031, 0.031, ink)
            bulb(glow, at(x, 0.813, 1.94), 0.104)
        for s in [-1, 1]:
            beam(art, at(1.23 * s, 0.134, 2.29), at(1.23 * s, 0.134, 2.99), 0.046, 0.046, ink)
            beam(art, at(1.23 * s, 0.134, 2.95), at(0.45 * s, 0.184, 2.95), 0.046, 0.046, ink)
        return
    colour = lin((0x228476, 0xB06932, 0xB14439, 0x106A69)[number % 4])
    # Suspended menus, an angled wall of fruit, cups and a white-coated seller.
    for x in (-2.03, 2.03):
        for z in (-0.92, 0.91):
            art.box(at(x, z, -0.22), (0.131, 0.139, 2.65), h, ink)
        art.box(at(x, 0.25, 1.03), (0.17, 0.4, 1.0), h, colour)
        for row in range(7):
            glow.box(at(x, 0.36, 1.182 + 0.122 * row), (0.029, 0.26, 0.046), h, lin(0xFFE992))
    art.roof(at(0, 0, 2.43), 2.95, 4.7, 0.38, h, lin(0xFCD09A if number % 3 else 0x7E5137))
    art.box(at(0, 1.22, 2.22), (0.24, 4.7, 0.22), h, colour)
    art.box(at(0, 0.756, -0.176), (0.776, 4.335, 0.894), h, colour)
    art.box(at(0, 0.756, 0.718), (0.936, 4.51, 0.112), h, lin(0xDAD4B5))
    plaque(art, glow, at, 0.07, 1.15, 2.995, number, 0.551)
    for i in range(8):
        x = i * 0.572 - 2.002
        bulb(glow, at(x, 1.242, 2.061), 0.104)
        glow.box(at(x, 1.37, 2.3), (0.077, 0.207, 0.103), h, lin(0xFCCB77))
        art.tube(at(x, 0.889, 0.83), 0.197, 0.239, 0.136, lin(0x5D4243), lin(0xDAC4A1), 8, lin(0xAC5631))
        for s in (-1, 1):
            c = lin((0xBB272E, 0xFF982F, 0x516932, 0xE7BA50)[i % 4])
            art.tube(at(x + 0.109 * s, 0.892, 0.965), 0.099, 0.077, 0.149, c, c, 6, c)
    for side in [-1, 1]:
        shopper(art, at, side * 0.903, 0.048, 0, 0xFFF3DF)


def gathering(k, art, glow):
    # These are small individual set-pieces in the open market, off the race surface.
    cook_stand(k, art, glow, 86.25, 5.86, -0.88, 33)
    cook_stand(k, art, glow, 2160.8, -5.27, 0.79, 14)
    coats = (0x295958, 0xDA9641, 0x9E3138, 0xF2D4AC, 0x373657, 0xC57148, 0xEEC693, 0x4C737B)
    for focus in (80, 2160, 9240):
        for side in (-1, 1):
            for j in range(-5, 12):
                d = focus + 8 * j + 4 * side
                if abs(d - focus) < 9 and ((focus == 80 and side > 0) or (focus != 80 and side < 0)):
                    continue
                lane = (8.4 + math.cos(0.75 * j + focus + side) * 1.74) * side
                if j % 2 == 0:
                    cook_stand(
                        k, art, glow, d, lane, -side * 0.865, 20 + (j + int(focus / 100) * 2 + side + 1) % 12
                    )
                at, _ = frame(k, d + 3, side * (5.73 + 0.49 * math.cos(j)))
                for i in range((j + side) % 3 + 1):
                    shopper(
                        art,
                        at,
                        -i * 0.49 * side,
                        i * 0.35,
                        i * 1.6 + side * 0.96,
                        coats[(j + i * 3) % len(coats)],
                        0.962 + i * 0.037,
                    )
            for j in range(8):
                terrace(k, art, glow, focus - 32 + j * 17, side, 23.7 + 2.31 * math.cos(j + focus), 5, j)
                if j % 2 == 1 and not (focus == 80 and side < 0 and j in [3, 5]):
                    palm_crown(k, art, focus + j * 17 - 28, side * (16 + j * 0.41), 11 + j * 0.71)
        for j in range(-6, 15):
            d = focus - 7 + j * 10.4
            at, _ = frame(k, d, 0, 0.025 * (j % 3 - 1))
            # Lamps are positioned along a sagging wire, including the tiny droppers.
            prev = None
            for i in range(17):
                x = i * 1.44 - 11.52
                z = 4.77 + 0.014 * x * x + 0.36 * math.sin(j)
                p = at(x, 0, z)
                if prev:
                    beam(art, prev, p, 0.026, 0.024, lin(0x31222C))
                beam(art, p, at(x, 0, z - 0.18), 0.039, 0.04, lin(0x31222C))
                bulb(glow, at(x, 0, z - 0.31), 0.103)
                prev = p
            for x in [-11.52, 11.52]:
                art.tube(at(x, 0, -0.2), 0.078, 0.064, 7.35, lin(0x4B2E37), lin(0x754240), 7)


def market_square(k, art, stalls, crowd, lanterns, glow):
    wood = lin(0x805840)
    gold = lin(0xFFD391)
    canvas = (0xAC8968, 0xC7A678, 0xAB7B50, 0x9B6A47)
    for start, end in ((-40, 2690), (9080, 10030)):
        for d in range(start, end, 12):
            busy = any(-49 < d - stop < 111 for stop in (80, 2160, 9240))
            for side in (-1, 1):
                for row in (0, 1):
                    if (d // 12 + row + side) % 7 == 0 or busy:
                        continue
                    off = side * (13 + row * 10 + 1.7 * math.sin(d / 78 + row))
                    p, h = site(k, d + 3 * row + side * 2, off)
                    w = k.rng.uniform(4.0, 5.9)
                    z = k.rng.uniform(2.65, 3.12)
                    art.roof(p(0, 0, z), w + 1.0, 3.8, 0.45, h, lin(canvas[(d // 12 + row) % 4]))
                    for u in (-w / 2, w / 2):
                        for v in (-1.4, 1.4):
                            art.tube(p(u, v, 0), 0.045, 0.045, z, wood, wood, 6)
                    # Counters face across and along the square, leaving the side entrance open.
                    typ = 3 if d < 2700 else (d // 12 + row) % 4
                    tile(
                        stalls,
                        (
                            p(-w / 2, -side * 1.36, 0.48),
                            p(w / 2, -side * 1.36, 0.48),
                            p(w / 2, -side * 1.36, z),
                            p(-w / 2, -side * 1.36, z),
                        ),
                        typ,
                    )
                    tile(
                        stalls,
                        (
                            p(-w / 2, -1.33, 0.45),
                            p(-w / 2, 1.33, 0.45),
                            p(-w / 2, 1.33, z),
                            p(-w / 2, -1.33, z),
                        ),
                        typ,
                    )
                    for j in range(5):
                        u = -w * 0.46 + j * w * 0.23
                        glow.tube(p(u, -side * 1.58, z - 0.08), 0.076, 0.077, 0.13, gold, gold, 8, gold)
                    tile(
                        crowd,
                        (
                            p(-2.0, -side * 2.0, 0.02),
                            p(1.4, -side * 2.0, 0.02),
                            p(1.4, -side * 2.0, 1.81),
                            p(-2.0, -side * 2.0, 1.81),
                        ),
                        3,
                    )
                    for u in (-1.42, 1.42):
                        art.box(p(u, -side * 2.85, 0.72), (1.85, 0.78, 0.09), h, lin(0xBB9872))
                        art.box(p(u, -side * 2.85, -0.2), (0.22, 0.55, 0.93), h, wood)
                        for v in (-3.59, -2.21):
                            art.box(p(u, side * v, 0.36), (1.75, 0.3, 0.11), h, wood)
                            art.box(p(u, side * v, -0.21), (0.23, 0.21, 0.58), h, wood)
            if not busy and d % 24 == start % 24:
                p, h = site(k, d, 0)
                last = None
                for j in range(21):
                    v = -15 + j * 1.5
                    z = 5.22 + 0.0065 * v * v
                    pt = p(0, v, z)
                    if last:
                        beam(art, last, pt, 0.025, 0.025, wood)
                    if j % 2 == 1:
                        glow.tube(p(0, v, z - 0.25), 0.075, 0.095, 0.16, gold, gold, 8, gold)
                    last = pt
                for v in (-15, 15):
                    art.tube(p(0, v, 0), 0.066, 0.052, 6.7, wood, wood, 8)
                if d % 48 == start % 48:
                    tile(
                        lanterns,
                        (p(-0.8, 4.9, 4.02), p(0.8, 4.9, 4.02), p(0.8, 4.9, 5.24), p(-0.8, 4.9, 5.24)),
                        3,
                    )


def fruit(art, at, x, y, z, c, r):
    # Two rings plus a small crown make the individual fruit readable at speed.
    tint = lin(c)
    art.tube(at(x, y, z - r * 0.9), r * 0.52, r, r * 0.88, tint, tint, 7)
    art.tube(at(x, y, z - r * 0.02), r, r * 0.51, r * 0.94, tint, tint, 7, lin(0xB99439))


def juice(k, art, glow, d, lane, turn, number):
    at, h = frame(k, d, lane, turn)
    shade(art, at, 0, 0.12, 1.92, 1.21)
    green = lin(0x0B6749)
    mint = lin(0x33C385)
    cream = lin(0xFFEAAC)
    brass = lin(0xEBB94E)
    # Enamel body, hand-painted trim, spokes and sun canopy.
    art.box(at(0, 0, 0.304), (1.455, 3.31, 0.448), h, green)
    for s in [-1, 1]:
        for y in [-0.666, 0.666]:
            art.box(at(1.56 * s, y, 0.635), (0.096, 0.087, 1.99), h, green)
        prev = None
        for i in range(21):
            a = math.tau * i / 20
            p = at(s * 1.146 + 0.468 * math.cos(a), 0.817, 0.328 + 0.468 * math.sin(a))
            if prev:
                beam(art, prev, p, 0.095, 0.072, green)
            if i and not i % 2:
                beam(art, at(s * 1.146, 0.833, 0.328), p, 0.034, 0.042, brass)
            prev = p
        art.box(at(s * 1.146, 0.867, 0.248), (0.064, 0.146, 0.139), h, brass)
        for q in range(4):
            # Fruit ropes frame a window onto the merchant, with a rind of leaves.
            fruit(art, at, s * 1.49, 0.76, 2.013 - q * 0.229, 0xFF8026, 0.124)
            art.tube(at(s * 1.49, 0.761, 2.088 - q * 0.229), 0.074, 0.036, 0.094, mint, mint, 6, mint)
    art.box(at(0, 0.061, 0.735), (1.779, 3.589, 0.131), h, cream)
    art.box(at(0, -0.248, 2.625), (1.82, 3.797, 0.129), h, green)
    for j in range(18):
        x = (j - 8.5) * 0.209
        tint = green if j % 2 == 0 else lin(0xE59F3C)
        beam(art, at(x, -0.09, 2.791), at(x, 1.039, 2.436), 0.208, 0.078, tint)
        art.box(at(x, 1.066, 2.292), (0.074, 0.207, 0.171), h, tint)
        if j % 3 == 1:
            bulb(glow, at(x, 0.965, 2.204), 0.079)
    plaque(art, glow, at, 0, 1.089, 2.82, number, 0.424)
    # Incline each row towards the road. The fruit sits on wooden slats, never in midair.
    for j in range(4):
        y = 0.851 - j * 0.145
        z = 0.965 + j * 0.148
        art.box(at(0, y, z - 0.124), (0.195, 2.921, 0.116), h, green)
        for i in range(16):
            c = (
                (0xFFC64A, 0xFFA320, 0xFF7321, 0xF18214)[(i + 2 * j) % 4]
                if i < 11
                else (0xBC2330 if j % 2 else 0xF33231)
            )
            fruit(art, at, (i - 7.5) * 0.181, y, z, c, 0.096)
    shopper(art, at, 0.28, -0.552, 0, 0xFFF1CC, 1.12)
    for x in [-1.08, -0.82, -0.56, 1.014]:
        for z, r, hue in [(1.39, 0.089, 0xB44522), (1.614, 0.051, 0xFFD873)]:
            art.tube(at(x, 0.354, z), r, r, 0.217 if r > 0.06 else 0.144, lin(hue), lin(hue), 7, brass)


def spice_tray(k, art, glow, d, lane, turn, seed):
    at, h = frame(k, d, lane, turn)
    shade(art, at, 0, 0.22, 2.297, 0.818)
    metal = lin(0xD8A155)
    green = lin(0x246762)
    art.box(at(0, 0, -0.16), (1.971, 4.55, 0.583), h, green)
    art.box(at(0, -0.562, 0.428), (0.915, 4.55, 0.323), h, lin(0x682F2A))
    colours = [0xBE3F1C, 0xFFBC18, 0xAD441E, 0xDD8528, 0xD4291C, 0xF3CF68, 0x74782F]
    for row in [1, 0]:
        for i in range(6):
            x, y, z = (i - 2.5) * 0.743, -0.441 if row else 0.523, 0.743 if row else 0.416
            tone = lin(colours[(seed + i + row * 4) % len(colours)])
            rise = 0.931 + 0.119 * math.cos(seed + i * 2.97) + row * 0.39
            art.tube(at(x, y, z), 0.287, 0.362, 0.287, lin(0x6C4130), metal, 12, metal)
            art.tube(at(x, y, z + 0.253), 0.329, 0.015, rise, tone, tone, 13)
            for j in [0, 1]:
                art.tube(
                    at(x, y, z + 0.044 + j * 0.163),
                    0.338 + j * 0.018,
                    0.338 + j * 0.018,
                    0.037,
                    metal,
                    metal,
                    12,
                )
            if (i + seed) % 2 and row == 0:
                art.box(at(x, y + 0.347, z + 0.218), (0.045, 0.224, 0.15), h, lin(0x2C2431))
                glow.box(at(x, y + 0.38, z + 0.292), (0.023, 0.142, 0.017), h, lin(0xFFF1CC))
    for x in [-2.279, 2.279]:
        art.box(at(x, -1.072, -0.231), (0.081, 0.131, 3.071), h, lin(0x402A30))
    for n in range(12):
        x = (n - 5.5) * 0.401
        tint = lin(0x9B2326 if n % 2 else 0xFFD395)
        beam(art, at(x, -1.17, 2.872), at(x, 0.996, 2.447), 0.398, 0.076, tint)
        art.box(at(x, 0.987, 2.244), (0.055, 0.398, 0.231), h, tint)
        if n % 2:
            bulb(glow, at(x, 0.98, 2.157), 0.074)


def fruit_market(k, art, glow):
    juice(k, art, glow, 4323.3, 5.676, -0.93, 9)
    juice(k, art, glow, 4346.6, 5.871, -1.19, 17)
    juice(k, art, glow, 4392.0, -7.544, 1.126, 7)
    for i, d in enumerate([4286, 4304, 4316, 4332, 4338, 4356, 4379, 4403]):
        spice_tray(k, art, glow, d, 5.735, -1.11, i)
    for i, d in enumerate([4292, 4315, 4325, 4336, 4343, 4367, 4378, 4409]):
        spice_tray(k, art, glow, d, -7.495, 0.994, i + 3)
    for side in [-1, 1]:
        for j in range(8):
            d = 4288 + j * 16
            terrace(k, art, glow, d, side, 10.92 if side < 0 else 9.88, 5, j)
            if j % 2:
                palm_crown(k, art, d + 4, side * 10.702, 14.53)
            at, _ = frame(k, d + 2.765, side * (5.747 if side < 0 else 4.15))
            if side < 0 or j not in [1, 2, 3]:
                shopper(art, at, 0, 0.50, side * 0.97, [0x1D6A73, 0x922333, 0xF0B343, 0xEFF4EB][j % 4])
    # Fabric shade sails tethered above the stalls.
    for j in range(8):
        at, _ = frame(k, 4295 + j * 14, 0)
        for side in [-1, 1]:
            a = at(side * 8, -4, 5.417)
            b = at(side * 8, 3.218, 5.713)
            c = at(-side * 1.1, side * 3.72, 4.93 + 0.42 * side)
            t = lin(0xC97937 if j % 2 else 0x984742)
            art.face((a, b, c) if side > 0 else (b, a, c), (t, lin(0xF4B672), t))
            beam(art, c, at(-side * 8, side * 4.99, 6.068 + 0.42 * side), 0.061, 0.038, lin(0x3A2737))


def rug(art, glow, at, h, x, bottom, y, red, motif, hgt=2.71):
    # Folded fringe and coloured bands border a woven field of lozenges.
    top = bottom + hgt
    art.box(at(x, y, bottom), (0.042, 1.577, hgt), h, lin(red))
    for side in [-1, 1]:
        art.box(at(x + side * 0.701, y + 0.027, bottom + 0.067), (0.018, 0.061, hgt - 0.134), h, lin(0xFBC255))
        art.box(at(x + side * 0.635, y + 0.029, bottom + 0.101), (0.018, 0.026, hgt - 0.202), h, lin(motif))
    for z in (bottom + 0.071, top - 0.131):
        art.box(at(x, y + 0.027, z), (0.018, 1.441, 0.054), h, lin(0xF6D484))
    for i in range(14):
        art.box(
            at(x + (i - 6.5) * 0.108, y, bottom - 0.105 - 0.022 * (i % 2)),
            (0.05, 0.039, 0.159),
            h,
            lin(0xEBC687),
        )

    def diamond(u, z, r, palette):
        for j, c in enumerate(palette):
            dx = r * (1 - j / len(palette))
            dz = dx * 0.451 * hgt
            v = y + 0.054 + j * 0.005
            glow.face((at(u - dx, v, z), at(u, v, z + dz), at(u + dx, v, z), at(u, v, z - dz)), (lin(c),) * 4)

    diamond(x, bottom + 0.5 * hgt, 0.539, (0xFFC778, 0x692333, motif, 0xF8D58B))
    for i in [-1, 1]:
        diamond(x, bottom + (0.5 + i * 0.345) * hgt, 0.184, (0xFFE1A7, 0x3F574C))
        for j in [-1, 1]:
            diamond(x + j * 0.413, bottom + (0.5 + i * 0.239) * hgt, 0.118, (motif, 0xF3CC87))


def leather(art, at, h, x, y, z, tint):
    # Paired soles taper towards the raised toes of a pair of babouches.
    for s in [-1, 1]:
        a = x + 0.084 * s

        def toe(v, a=a, s=s):
            return at(a + 0.041 * s, y + v, z + 0.337)

        dark = lin(0x5A2B35)
        beam(art, at(a, y, z), toe(0), 0.138, 0.041, dark)
        beam(art, at(a, y + 0.052, z + 0.083), at(a + s * 0.027, y + 0.045, z + 0.247), 0.146, 0.085, lin(tint))
        beam(art, at(a + s * 0.027, y + 0.045, z + 0.221), toe(0.019), 0.09, 0.072, lin(tint))
        art.box(at(a + s * 0.022, y + 0.087, z + 0.139), (0.063, 0.132, 0.034), h, lin(0xEFC867))


def market_lamp(art, glow, at, x, y, z):
    metal = lin(0x673426)
    light = lin(0xFFA936)
    honey = lin(0xFFDB78)
    beam(art, at(x, y, 4.107), at(x, y, z + 0.331), 0.023, 0.023, metal)
    glow.tube(at(x, y, z - 0.312), 0.02, 0.152, 0.199, metal, light, 8)
    glow.tube(at(x, y, z - 0.113), 0.152, 0.139, 0.262, light, honey, 8)
    glow.tube(at(x, y, z + 0.149), 0.139, 0.025, 0.189, honey, metal, 8)
    for i in range(6):
        a = i * math.tau / 6
        u = x + 0.151 * math.cos(a)
        v = y + 0.151 * math.sin(a)
        beam(art, at(u, v, z - 0.126), at(u, v, z + 0.176), 0.028, 0.022, metal)
    for dz in [-0.127, 0.127]:
        art.tube(at(x, y, z + dz), 0.166, 0.16, 0.042, metal, metal, 8)


def passage(k, art, glow):
    spices = (0xD72429, 0xFCAD28, 0x139983, 0xBC7422, 0xF9DF81)
    for row in range(-5, 12):
        d = 6680 + row * 7.18
        for side in [-1, 1]:
            at, h = frame(k, d, side * 5.537, -side * 1.323)
            shade(art, at, 0, 0.413, 3.311, 1.14)
            wood = lin(0x4C2631)
            brass = lin(0xD6A44A)
            art.box(at(0, -0.87, -0.274), (1.886, 6.839, 3.456), h, wood)
            art.box(at(0, 0, -0.188), (1.541, 6.741, 0.653), h, brass)
            for j in [-1, 1]:
                art.box(at(j * 3.316, 1.078, -0.179), (0.23, 0.17, 4.306), h, wood)
            for z in [2.894, 3.829]:
                art.box(at(0, 0.576, z), (1.461, 6.857, 0.167), h, wood)
            for j in [-1, 0, 1]:
                tone = spices[(row + j + side) % 5]
                if (j + row + side) % 3 or abs(row) > 2:
                    rug(
                        art,
                        glow,
                        at,
                        h,
                        j * 1.987,
                        0.31,
                        0.417,
                        tone,
                        0x047073 if j else 0xA32328,
                        2.317 + (j % 2) * 0.38,
                    )
                else:
                    # A vertical display of leather slippers, grouped by colour.
                    x = j * 1.975
                    art.box(at(x, 0.26, 0.462), (0.206, 1.804, 2.347), h, lin(0x6B3428))
                    for m in range(5):
                        z = 0.562 + m * 0.43
                        art.box(at(x, 0.51, z - 0.026), (0.431, 1.774, 0.059), h, brass)
                        for n in range(5):
                            leather(
                                art, at, h, x + (n - 2) * 0.338, 0.508, z, spices[(m + n // 2) % len(spices)]
                            )
                bulb(glow, at(j * 2.365, 1.245, 2.807), 0.126)
            if abs(row) < 5 and (row + side) % 3 != 2:
                # Two projecting rugs stand proud of the wall nearest the rider.
                front, angle = frame(k, d + 2.379, side * 4.191, -0.382 * side)
                rug(
                    art, glow, front, angle, 0, 0.543, 0.23, 0x95132E if side < 0 else 0x0C7864, 0xDB8632, 2.449
                )
                beam(art, front(-0.93, 0.23, 3.001), front(0.93, 0.23, 3.001), 0.057, 0.074, wood)
                for s in [-1, 1]:
                    beam(art, front(s * 0.72, 0.23, 3.001), front(s * 0.72, 0.23, 4.107), 0.033, 0.034, wood)
            if row != 0 or side < 0:
                for i in range(4 if abs(row) <= 3 else 1):
                    origin, _ = frame(k, d - 0.91, side * 3.35)
                    market_lamp(
                        art,
                        glow,
                        origin,
                        0.327 * i * side,
                        0.32 * math.sin(i * 2.3),
                        3.21 + 0.291 * math.sin(d + i),
                    )
    # A pair of beams tie the prominent swinging cluster to the roof.
    at, _ = frame(k, 6682.33, 0)
    beam(art, at(-5, 0, 4.115), at(5, 0, 4.115), 0.11, 0.173, lin(0x543634))


def circle(k, art, glow):
    # Red wool carpet and fringe. Open the audience towards the approaching riders.
    at, h = frame(k, 9240.47, -6.22, 0.729)
    art.box(at(0, 0.074, -0.181), (3.78, 4.435, 0.083), h, lin(0x811428))
    trim = lin(0xD69440)
    for side in [-1, 1]:
        for j in [0, 1]:
            art.box(at(0, 0.074 + side * (1.82 - j * 0.127), -0.098), (0.046, 4.22, 0.008), h, trim)
            art.box(at(side * (2.125 - j * 0.118), 0.074, -0.097), (3.53, 0.074, 0.008), h, trim)
    for i in range(24):
        x = (i - 11.5) * 0.171
        art.box(at(x, 2.033, -0.126), (0.182, 0.065, 0.025), h, lin(0xECB64A))
        c = lin(0xEBA660 if i % 2 else 0xFBDEB1)
        glow.face(
            (
                at(x, 1.693, -0.088),
                at(x + 0.085, 1.431, -0.088),
                at(x, 1.247, -0.088),
                at(x - 0.085, 1.431, -0.088),
            ),
            (c,) * 4,
        )
    colours = [0xC82E36, 0xECC06A, 0x0E655C, 0x1E3756, 0xFAA742, 0xF8D9A3]
    for j in range(16):
        a = (j - 7.5) * 0.211
        x, y = 3.587 * math.sin(a), -2.277 * math.cos(a) - 0.208
        shopper(art, at, x, y, a, colours[(j * 5) % len(colours)], 0.914 + 0.049 * (j % 5))
    for s in [-1, 1]:
        beam(art, at(2.158 * s, -0.792, -0.159), at(2.158 * s, -0.792, 2.729), 0.064, 0.064, lin(0x632737))
        # A pair of standing lanterns at the edge of the carpet.
        art.tube(at(2.158 * s, -0.792, 2.418), 0.231, 0.169, 0.408, lin(0x5D3223), trim, 12, trim)
        glow.tube(at(2.158 * s, -0.792, 2.456), 0.239, 0.191, 0.313, lin(0xF6802B), lin(0xFFF1A8), 10)
        art.tube(at(2.158 * s, -0.792, 2.826), 0.22, 0.031, 0.244, trim, trim, 10)
    # Twisted silk cords and a pair of smaller brass lamps flank the group.
    for side in [-1, 1]:
        for j in range(3):
            x = side * (1.34 + j * 0.257)
            z = 1.99 + abs(1 - j) * 0.21
            beam(art, at(x, -0.785, 2.606), at(x, -0.785, z), 0.022, 0.018, lin(0x372439))
            glow.tube(at(x, -0.785, z - 0.132), 0.084, 0.115, 0.207, lin(0xFF9C38), lin(0xFFEB91), 8)
            art.tube(at(x, -0.785, z + 0.071), 0.116, 0.027, 0.122, trim, trim, 8, trim)
            art.tube(at(x, -0.785, z - 0.231), 0.04, 0.093, 0.107, trim, trim, 8, trim)
    prev = None
    for j in range(15):
        x = (j - 7) * 0.31
        z = 2.412 + x * x * 0.071
        p = at(x, -0.792, z)
        if prev:
            beam(art, prev, p, 0.021, 0.031, lin(0x452334))
        if j % 2 and 0 < j < 14:
            bulb(glow, at(x, -0.792, z - 0.103), 0.083)
        prev = p


def agnaou(k, art, glow):
    # A clear, rideable adaptation of the measured Agnaou elevation. The
    # splayed returns extend the concentric archivolts down to the paving.
    at, h = frame(k, 12262.2, 0)
    pink = lin(0xC88159)
    dark = lin(0x6D4A43)
    ochre = lin(0xCA855D)
    stone = lin(0x817876)
    white = lin(0xEAB780)
    w = 4.18
    zc = 4.59
    arc = math.pi + 0.688
    spring = -0.344
    base = w * math.cos(spring)
    half_depth = 1.703

    def pt(r, t, y):
        return at(r * math.cos(t), y, zc + r * math.sin(t))

    # Soffit and spandrels. Below the springing, leave the full width of the lane open.
    for side in [-1, 1]:
        art.box(at(side * (base + 8.21) * 0.5, 0, -0.37), (half_depth * 2, 8.21 - base, 3.573), h, pink)
        art.box(at(side * 6.195, 0, 3.08), (half_depth * 1.996, 4.03, 9.39), h, pink)
    for i in range(50):
        a = spring + arc * i / 50
        b = spring + arc * (i + 1) / 50
        t = lin(0x865B45 if i % 2 else 0x986140)
        art.face(
            (pt(w, a, -half_depth), pt(w, a, half_depth), pt(w, b, half_depth), pt(w, b, -half_depth)), (t,) * 4
        )
        for y in [-half_depth, half_depth]:
            # In the lower turns fill outward, above the widest point fill up to the cornice.
            if a < 0 or b > math.pi:
                side = 1 if a < 0 else -1

                def edge(t, side=side, y=y):
                    return at(side * (w + 0.008), y, zc + w * math.sin(t))
            else:

                def edge(t, y=y):
                    return at(w * math.cos(t), y, 12.47)

            quad = (pt(w, a, y), edge(a), edge(b), pt(w, b, y))
            art.face(quad if y > 0 else quad[::-1], (pink,) * 4)
    for n, (r, th, basecol, accent) in enumerate(
        [
            (4.164, 0.171, 0xF0BC88, 0xF7C48C),
            (4.346, 0.402, 0x6A6872, 0xD79060),
            (4.748, 0.118, 0xFCBA80, 0xF6C18B),
            (4.869, 0.367, 0x8D5441, 0xC06E48),
            (5.231, 0.18, 0xECD1A4, 0xFCBE86),
            (5.413, 0.425, 0x726469, 0x546471),
            (5.83, 0.127, 0xF3B777, 0xD49E68),
            (5.956, 0.219, 0x7D6765, 0x97644E),
        ]
    ):
        y = 1.744 + n * 0.017
        for i in range(48):
            a = spring + arc * i / 48
            b = spring + arc * (i + 1) / 48
            colour = lin(basecol if i % 2 == 0 else accent)
            q = (pt(r, a, y), pt(r + th, a, y), pt(r + th, b, y), pt(r, b, y))
            art.face(q, (colour,) * 4)
            if n in (3, 5):
                mid = (a + b) / 2
                points = (
                    pt(r + th * 0.16, mid, y + 0.014),
                    pt(r + 0.5 * th, a + 0.004, y + 0.014),
                    pt(r + th * 0.89, mid, y + 0.014),
                    pt(r + 0.5 * th, b - 0.004, y + 0.014),
                )
                art.face(points, (white,) * 4)
        for side in [-1, 1]:
            x = (r + 0.5 * th) * math.cos(spring)
            art.box(
                at(x * side, y - 0.019, -0.17),
                (0.045, th * 0.942, zc + r * math.sin(spring) + 0.19),
                h,
                lin(basecol),
            )
    # Raised shell fans and eight-point rosettes occupy the two shoulders.
    for side in [-1, 1]:
        x = side * 5.244
        for row in range(3):
            r0 = 1.059 - row * 0.267
            col = (stone, white, dark)[row]
            for i in range(16):
                a = i * math.tau / 16
                b = (i + 1) * math.tau / 16
                y = 1.846 + row * 0.024
                u = r0 if i % 2 else r0 * 0.592
                v = r0 if i % 2 == 0 else r0 * 0.592
                art.face(
                    (
                        at(x, y, 9.192),
                        at(x + u * math.cos(a), y, 9.192 + u * math.sin(a)),
                        at(x + v * math.cos(b), y, 9.192 + v * math.sin(b)),
                    ),
                    (col,) * 3,
                )
        for i in range(9):
            a = math.pi * (0.193 + i * 0.077)
            beam(
                art,
                at(side * 6.105, 1.81, 6.028),
                at(side * (6.105 + 0.54 * math.cos(a)), 1.82, 6.048 + 0.94 * math.sin(a)),
                0.072,
                0.068,
                white,
            )
        for x, wid, tint in [
            (6.418, 0.147, white),
            (6.77, 0.458, stone),
            (7.161, 0.177, white),
            (7.477, 0.313, dark),
        ]:
            art.box(at(side * x, 1.808, -0.224), (0.612, wid, 11.749), h, tint)
            art.box(at(side * x, 2.04, 11.164), (0.593, wid + 0.102, 0.26), h, ochre)
        for i in range(19):
            art.box(at(side * 6.76, 2.12, 0.128 + i * 0.584), (0.047, 0.453, 0.085), h, white)
    for z, ext, depth, c in [
        (10.893, 13.115, 0.197, white),
        (11.13, 14.115, 0.489, stone),
        (11.757, 16.62, 0.29, dark),
        (12.011, 16.66, 0.187, white),
        (12.31, 17.11, 0.31, stone),
    ]:
        art.box(at(0, 0.14, z), (4.177, ext, depth), h, c)
    for i in range(25):
        x = (i - 12) * 0.545
        art.box(at(x, 2.122, 11.273), (0.244, 0.31, 0.202), h, white)
    for i in range(17):
        x = (i - 8) * 0.978
        for j in range(3):
            art.box(at(x, 1.442, 12.633 + j * 0.242), (0.94, 0.739 - 0.169 * j, 0.256), h, pink)
    for s in [-1, 1]:
        art.box(at(s * 21.22, 0, -0.474), (1.721, 26.042, 7.618), h, ochre)
        for j in range(23):
            u = s * (8.39 + j * 1.13)
            art.box(at(u, 0, 7.137), (1.826, 0.645, 0.736), h, ochre)
            art.box(at(u, 0, 7.847), (1.821, 0.373, 0.286), h, pink)
            for m in range(4):
                art.box(at(u, 0.87, 1.214 + m * 1.439), (0.037, 0.144, 0.142), h, dark)
        for u in [9.783, 21.296]:
            art.box(at(s * u, 0.411, -0.561), (4.222, 3.651, 9.016), h, pink)
            art.box(at(s * u, 0.479, 8.294), (4.322, 3.861, 0.339), h, white)
            for m in range(4):
                art.box(at(s * (u - 1.371 + m * 0.911), 2.101, 8.619), (0.947, 0.567, 0.87), h, pink)
        for z in [0.4, 4.33]:
            art.box(at(6.822 * s, 2.328, z), (0.381, 1.024, 0.162), h, dark)
        # Amber wall lights hang at a human scale under each capital.
        art.box(at(s * 6.813, 2.394, 2.837), (0.58, 0.527, 0.979), h, dark)
        glow.box(at(s * 6.813, 2.431, 3), (0.641, 0.555, 0.613), h, lin(0xFFB958))
        for j in range(3):
            art.box(at(s * 6.813 + (j - 1) * 0.254, 2.757, 2.932), (0.033, 0.042, 0.794), h, dark)


def parapet(k, art, glow):
    # Continuous wall with square putlog holes and projecting stone crowns.
    earth = lin(0xC47852)
    dark = lin(0x743B31)
    sand = lin(0xDB9465)
    for side in [-1, 1]:
        for j in range(17):
            d = 12092 + 9.66 * j
            lane = 9.13 * side
            at, h = frame(k, d, lane)
            rise = 4.22 + 0.244 * math.cos(j - 0.52)
            art.box(at(0, 0, -0.525), (9.796, 1.292, rise + 0.525), h, earth)
            art.box(at(0, 0, rise - 0.204), (9.851, 1.49, 0.233), h, sand)
            for i in range(8):
                y = (i - 3.5) * 1.205
                art.box(at(0, y, rise), (0.761, 1.393, 0.541), h, earth)
                art.box(at(0, y, rise + 0.533), (0.46, 1.24, 0.271), h, sand)
                for z in [0.752, 1.715, 2.677, 3.61]:
                    art.box(at(-side * 0.658, y, z), (0.161, 0.054, 0.12), h, dark)
            if j % 3 == 1 and (j != 16 or side > 0):
                art.box(at(-side * 0.79, 0, -0.461), (3.578, 3.439, 6.097), h, earth)
                art.box(at(-side * 0.79, 0, 5.436), (3.693, 3.621, 0.263), h, sand)
                for m in [-1, 0, 1]:
                    art.box(at(-side * 2.122, m * 1.141, 5.672), (0.663, 0.732, 0.641), h, earth)
            if j in [3, 7, 11, 14, 16]:
                palm_crown(k, art, d - 8.127, side * 5.853, 10.42 + (j % 3))
        for j in range(4):
            d = 12157 + j * 23
            terrace(k, art, glow, d, side, 18.62, 6, j + 2)
        for j in range(7):
            d = 12297 + j * 27
            if j % 2:
                terrace(k, art, glow, d, side, 13.76, 5, j)
            palm_crown(k, art, d, side * 6.11, 12 + 0.69 * j)
    # The nest is anchored to the parapet. Darker twigs build up before the straw.
    at, h = frame(k, 12248.6, -7.3)
    art.box(at(0, 0, -0.623), (3.96, 4.486, 6.437), h, earth)
    for z, size, colour in [(5.481, 4.576, sand), (5.731, 4.661, dark), (5.86, 4.736, sand)]:
        art.box(at(0, 0, z), (4.079, size, 0.199), h, colour)
    for z in [1.6, 2.7, 3.8, 4.9]:
        for x in [-1.7, -0.87, 0, 0.87, 1.7]:
            art.box(at(x, 1.99, z), (0.037, 0.204, 0.142), h, dark)
    art.tube(at(0, 0, 6.039), 0.458, 0.889, 0.478, dark, lin(0x9B5A33), 13, dark)
    for i in range(52):
        a = i * 2.38
        r = 0.603 + 0.05 * (i % 5)
        z = 6.157 + 0.102 * (i % 4)
        beam(
            art,
            at(r * math.cos(a - 0.73), r * math.sin(a - 0.73), z - 0.114),
            at(r * math.cos(a + 0.94), r * math.sin(a + 0.94), z + 0.128),
            0.042,
            0.034,
            lin(0xCE8A3B if i % 3 else 0x54362A),
        )


def atlas(k, glow):
    # Split the cool silhouette into sunward facets and fit patches of snow to its top edge.
    at, _ = frame(k, 12776, 0)
    for layer in range(2):
        y = -526 + layer * 269
        prev = None
        for i in range(85):
            x = (i - 42) * 32
            height = (
                147
                + 46 * math.sin(0.402 * i)
                + 28 * math.sin(0.761 * i)
                + 21 * math.cos(2.817 * i)
                - layer * 59
            )
            offset = height * 0.26
            foot = at(x, y, -43)
            shoulder = at(x + offset, y - 32, height * 0.456)
            point = at(x, y, height)
            if prev:
                p, q, r = prev
                light = lin(0xA88794 if layer == 0 else 0x8B7282)
                shade = lin(0x796886 if layer == 0 else 0x665475)
                tint = lin(0x9C6573 if layer == 0 else 0x724C61)
                glow.face((p, foot, shoulder, q), (tint, tint, shade, light))
                glow.face((r, point, shoulder), (light, shade, shade))
                glow.face((r, shoulder, q), (light, light, shade))
                if layer == 0 and max(height, r[2] - foot[2] - 43) > 163:
                    snow = lin(0xE6D7D1)

                    def raised(u, v, blend):
                        return tuple(a + (b - a) * blend for a, b in zip(u, v))

                    a = raised(r, point, 0.59)
                    b = raised(a, shoulder, 0.446 if i % 2 else 0.212)
                    lift = (0.012, -1, 0.014)
                    cap = tuple(tuple(a + l for a, l in zip(v, lift)) for v in (r, point, b))
                    glow.face(cap, (snow, snow, light))
            prev = foot, shoulder, point


def scenery(k):
    art = Painted(k)
    ridge = Painted(k, "peaks")
    stalls = pictured(k, "SoukGoods")
    faces = pictured(k, "MedinaFacades")
    light = pictured(k, "SoukLanterns")
    crowd = pictured(k, "SquareFamilies")
    glow = Painted(k)
    glow.b = type(k.B["terrain"])("MedinaBulbs", "terrain")
    glow.b.colours = []
    k.B["MedinaBulbs"] = glow.b
    minaret(k, art, glow)
    gathering(k, art, glow)
    fruit_market(k, art, glow)
    passage(k, art, glow)
    gateway(k, art)
    agnaou(k, art, glow)
    parapet(k, art, glow)
    atlas(k, glow)
    circle(k, art, glow)
    market_square(k, art, stalls, crowd, light, glow)
    bulbs = lin(0xFFE1A2)
    for side in (-1, 1):
        previous = None
        for j in range(58):
            d = j * 245 - 175
            at, h = site(k, d, side * 1450)
            top = 152 + 85 * math.sin(j * 0.54 + 0.3) + 61 * math.cos(j * 0.86) + 28 * math.sin(j * 2.9)
            pt = at(0, 0, top)
            root = at(0, 0, -16)
            if previous:
                ridge.face(
                    (previous[1], root, pt, previous[0]),
                    (lin(0xA48D91), lin(0xAC9391), lin(0x978A95), lin(0x9C8995)),
                )
            previous = (pt, root)
    for d in range(-66, 13070, 17):
        plaza = square(d)
        for side in (-1, 1):
            margin = 7 + plaza * (30 + 11 * math.cos(d / 204)) + 1.5 * math.sin(d / 98 + side)
            souk = 6633 < d < 6769
            market = 4264 < d < 4431
            if 12079 < d < 12529:
                margin = 42.715
            if souk:
                margin = 7.46
            if market:
                margin = 14.773
            elif 4135 < d < 4514 and side > 0:
                margin = 9.683
            at, h = site(k, d, side * margin)
            w = k.rng.uniform(13.2, 18.4)
            hi = k.rng.uniform(5.1, 9.7)
            ochre = lin(k.rng.choice((0xBC8772, 0xCA957E, 0xAB7968, 0xB98B75)))
            art.box(at(0, side * 3.9, -0.24), (w, 7.8, hi + 0.25), h, ochre)
            tile(
                faces,
                (
                    at(-w / 2, -side * 0.08, 0.04),
                    at(w / 2, -side * 0.08, 0.04),
                    at(w / 2, -side * 0.08, hi),
                    at(-w / 2, -side * 0.08, hi),
                ),
                1,
            )
            art.box(at(0, side * 3.9, hi), (w + 0.2, 8, 0.28), h, lin(0xBE967E))
            if (d + side) % 3 == 0 and not 12079 < d < 12529:
                tile(
                    faces,
                    (
                        at(-w / 2, -side * 0.08, hi),
                        at(w / 2, -side * 0.08, hi),
                        at(w / 2, -side * 0.08, hi + 2.6),
                        at(-w / 2, -side * 0.08, hi + 2.6),
                    ),
                    2,
                )
                art.box(at(0, side * 2.4, hi + 2.77), (w, 5, 0.18), h, lin(0x836A59))
            if market or souk or d > 11100 or any(-49 < d - stop < 111 for stop in (80, 2160, 9240)):
                continue
            off = 4.55 + plaza * (3.8 if side > 0 else 5.5)
            if 4134 < d < 4511 and side > 0:
                off = 7.24
            if plaza > 0.5 and (d // 17 + side) % 4 == 0:
                continue
            p, h = site(k, d + 2, side * off)
            width = k.rng.uniform(3.9, 6.1)
            kind = 3 if plaza > 0.53 else (0 if (d // 17 + side) % 3 == 0 else 1) if d < 5440 else 2
            tint = (0xD29D60, 0xAE8A62, 0x9B7157, 0xD8C8A1)[kind]
            art.box(p(0, side * 0.65, 0.03), (width, 1.30, 0.85), h, lin(0x926F54))
            tile(
                stalls,
                (
                    p(-width / 2, -side * 0.08, 0.12),
                    p(width / 2, -side * 0.08, 0.12),
                    p(width / 2, -side * 0.08, 2.65),
                    p(-width / 2, -side * 0.08, 2.65),
                ),
                kind,
            )
            art.roof(p(0, side * 0.50, 2.60), width + 0.38, 2.04, 0.44, h, lin(tint))
            for end in (-1, 1):
                art.tube(
                    p(end * width * 0.48, -side * 0.36, 0), 0.037, 0.037, 2.67, lin(0x775A49), lin(0x997A60), 6
                )
            if kind == 3:
                for n in range(4):
                    art.tube(
                        p(-width * 0.4 + n * width * 0.27, -side * 0.48, 2.4),
                        0.07,
                        0.055,
                        0.13,
                        bulbs,
                        bulbs,
                        8,
                    )
            if kind in (0, 1):
                for n in range(6):
                    c = p(-width * 0.39 + n * width * 0.155, -side * 0.20, 0.82)
                    shade = lin((0xEBA644, 0xD08A35, 0xC08039, 0x9F6E41)[n % 4])
                    art.tube(c, 0.35, 0.03, 0.46, shade, shade, 9)
            if 5540 < d < 7940 and (d + side) % 2 == 0:
                tile(
                    light,
                    (
                        p(-0.68, -side * 1.14, 2.45),
                        p(0.68, -side * 1.69, 2.45),
                        p(0.68, -side * 1.69, 3.95),
                        p(-0.68, -side * 1.14, 3.95),
                    ),
                    3,
                )
            if (d // 17 + side) % 4 == 2:
                tile(
                    crowd,
                    (
                        p(-1.52, -side * 0.97, 0.02),
                        p(1.52, -side * 0.97, 0.02),
                        p(1.52, -side * 0.97, 1.82),
                        p(-1.52, -side * 0.97, 1.82),
                    ),
                    3,
                )
        if 5540 < d < 7940:
            p, h = site(k, d, 0)
            if not 6633 < d < 6769:
                for side in [-1, 1]:
                    # Keep the low hanging panels above the display counters.
                    v = side * 3.69
                    tile(
                        light,
                        (
                            p(0, v - 0.82, 2.74),
                            p(0, v + 0.82, 2.74),
                            p(0, v + 0.82, 4.07),
                            p(0, v - 0.82, 4.07),
                        ),
                        3,
                    )
                    for t in (-0.39, 0.12, 0.49):
                        glow.tube(p(0, v + t, 3.05 + 0.2 * abs(t)), 0.083, 0.105, 0.17, bulbs, bulbs, 7, bulbs)
            # The heavier joists support offset cedar battens and bands of woven reed.
            for n in range(17):
                u = -8 + n
                beam(art, p(u, -6.7, 4.18), p(u, 6.7, 4.22), 0.36, 0.113, lin(0x6D4231 if n % 4 else 0x896048))
                if 6628 < d < 6780:
                    for j in range(4):
                        v = u + 0.29 + j * 0.147
                        beam(
                            art,
                            p(v, -7.47, 4.241),
                            p(v + 0.028, 7.47, 4.293),
                            0.093,
                            0.047,
                            lin(0x9D743F if j % 3 else 0xB88655),
                        )
            for v in (-4.7, 4.7):
                beam(art, p(-8.6, v, 4.03), p(8.6, v, 4.03), 0.17, 0.18, lin(0x57312A))
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.2,
    "land": {"mid": 0xB9987D},
    "sky": [0xF58233, 0xA73C5B, 0x312873, 0x151E49, 0x080A14],
    "haze": 0x493558,
    "light": [0xFFD395, 1.55],
    "fill": [0xB7ACD3, 0xA97967],
    "sun_radius": 12,
    "sun_altitude": 0.067,
    "sun_azimuth": 0.41,
}
