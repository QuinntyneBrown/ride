"""Plantation storefronts and the food court along Kamehameha Highway."""

import math

from bondi import beam
from iten_landmarks import picture, site
from worldkit import lin

# Raised block lettering on the old wooden false fronts, left to right from the road.
LETTERS = {
    "A": "0E11111F111111",
    "B": "1E11111E11111E",
    "C": "0F10101010100F",
    "D": "1E11111111111E",
    "E": "1F10101E10101F",
    "F": "1F10101E101010",
    "G": "0F10101711110F",
    "H": "1111111F111111",
    "I": "0E04040404040E",
    "J": "0702020202120C",
    "K": "11121418141211",
    "L": "1010101010101F",
    "M": "111B1515111111",
    "N": "11191915131311",
    "O": "0E11111111110E",
    "P": "1E11111E101010",
    "Q": "0E11111115120D",
    "R": "1E11111E141211",
    "S": "0F10100E01011E",
    "T": "1F040404040404",
    "U": "1111111111110E",
    "V": "111111110A0A04",
    "W": "11111115151B11",
    "X": "11110A040A1111",
    "Y": "11110A04040404",
    "Z": "1F01020408101F",
    "2": "0E11010204081F",
    "5": "1F10101E01011E",
    "6": "0E10101E11110E",
    "9": "0E11110F01010E",
    " ": "00000000000000",
}


def painted(art, point, words, height, tint):
    step = height / 7
    color = lin(tint)
    for i, c in enumerate(words):
        letters = bytes.fromhex(LETTERS[c])
        for row, line in enumerate(letters):
            bits = format(line, "05b") + "0"
            left = 0
            for col, bit in enumerate(bits):
                if bit == "1":
                    continue
                if col > left:
                    origin = i * 6 - (len(words) * 6 - 1) * 0.5
                    x = (origin + left) * step
                    y = (origin + col) * step
                    z = (6 - row) * step
                    art.face(
                        (
                            point(x, z),
                            point(y, z),
                            point(y, z + step),
                            point(x, z + step),
                        ),
                        (color,) * 4,
                    )
                left = col + 1


def crop(x0, y0, x1, y1):
    return ((x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0))


def veranda(k, art, d, off, shops, tint, legend):
    # The timber steps, street canopy and glazed doors sit on three separate planes.
    a, h = site(k, d, off)
    wall = lin(tint)
    cream = lin(0xFBE4AE)
    dark = lin(0x3C3026)
    teal = lin(0x2D6F60)
    side = 1 if off < 0 else -1

    def face(x, y, z):
        return a(-side * x, side * y, z)

    art.box(a(0, 0, -1), (9.65, 6.2, 5.0), h, wall)
    art.roof(a(0, 0, 4), 10, 6.5, 1.1, h, lin(0x655949))
    for x in (-4.86, 4.86):
        for y in (-1.6, 0.78):
            art.box(a(x, y, 1.17), (0.09, 1.45, 1.53), h, dark)
            for level in (1.17, 1.89, 2.63):
                art.box(a(x, y, level), (0.14, 1.49, 0.08), h, cream)
            for u in (-0.7, 0, 0.7):
                art.box(a(x, y + u, 1.17), (0.14, 0.06, 1.53), h, cream)
    art.box(face(0, 3.09, 0.04), (9.93, 0.33, 4.67), h, wall)
    art.box(face(0, 3.1, 4.69), (5.86, 0.34, 0.75), h, wall)
    for z, w in ((5.4, 5.92), (4.68, 10)):
        art.box(face(0, 3.12, z), (w, 0.5, 0.14), h, teal)
    for j in range(7):
        art.box(face(0, 3.26, 3.3 + 0.19 * j), (9.9, 0.04, 0.023), h, dark)
    art.box(face(0, 3.31, 3.65), (7.9, 0.21, 1.01), h, dark)
    painted(art, lambda x, z: face(x, 3.427, 3.845 + z), legend, 0.57, 0xF7D783)
    for x in (-3, 0, 3):
        if x == 0:
            picture(
                shops,
                (
                    face(-1.16, 3.27, 0.25),
                    face(1.16, 3.27, 0.25),
                    face(1.16, 3.27, 3.19),
                    face(-1.16, 3.27, 3.19),
                ),
                crop(0.38, 0.438, 0.627, 0.79),
            )
        else:
            picture(
                shops,
                (
                    face(x - 1.1, 3.27, 0.85),
                    face(x + 1.1, 3.27, 0.85),
                    face(x + 1.1, 3.27, 2.91),
                    face(x - 1.1, 3.27, 2.91),
                ),
                crop(0.17, 0.46, 0.36, 0.69),
            )
            art.box(face(x, 3.36, 0.81), (2.37, 0.36, 0.12), h, teal)
    art.box(face(0, 4.19, -0.47), (10.06, 2.1, 0.68), h, dark)
    art.box(face(0, 4.19, 0.2), (10.14, 2.16, 0.06), h, cream)
    roof = lin(0xAC5D39 if d < 150 else 0x5B9077)
    for edge in (-4.93, -1.62, 1.62, 4.93):
        art.box(face(edge, 5.09, 0.23), (0.14, 0.14, 2.69), h, teal)
        beam(art, face(edge, 5.04, 2.28), face(edge, 4.28, 2.99), 0.09, 0.08, cream)
    for i in range(25):
        x = -5.15 + i * 0.427
        beam(art, face(x, 3.25, 3.38), face(x, 5.64, 2.84), 0.45, 0.115, roof)
    art.box(face(0, 5.65, 2.7), (10.77, 0.09, 0.21), h, cream)


def guest(art, place, shirt, hat, seated=False, hatch=False):
    """Front of the counter is +v. The forearms rest over the counter edge."""
    hip = 0.62 if seated else 0.91
    sand, jeans, sleeve = lin(0xB9663F), lin(0x234061), lin(shirt)
    hair = lin(0x422A20)
    art.tube(place(0, 0, hip - 0.05), 0.199, 0.214, 0.51, sleeve, sleeve, 7, sleeve)
    for side in (-1, 1):
        shoulder = place(0.181 * side, 0, hip + 0.4)
        elbow = place(0.253 * side, 0.178, hip + 0.147)
        hand = place(0.24 * side, 0.409, hip + 0.217)
        beam(art, shoulder, elbow, 0.148, 0.155, sleeve)
        beam(art, elbow, hand, 0.093, 0.104, sand)
        # Only the upper body of the cook is visible inside the serving window.
        if hatch:
            continue
        knee = place(0.139 * side, 0.32 if seated else side * 0.054, 0.46)
        foot = place(0.137 * side, 0.259 if seated else side * 0.169, 0.053)
        beam(art, place(0.1 * side, 0, hip), knee, 0.19, 0.21, jeans)
        beam(art, knee, foot, 0.132, 0.127, sand)
        beam(
            art,
            foot,
            place(0.137 * side, 0.446 if seated else side * 0.169 + 0.174, 0.053),
            0.112,
            0.096,
            hair,
        )
    art.tube(place(0, 0, hip + 0.41), 0.087, 0.088, 0.15, sand, sand, 7, sand)
    art.tube(place(0, 0.031, hip + 0.538), 0.107, 0.137, 0.222, sand, sand, 7, sand)
    art.tube(place(0, 0.031, hip + 0.726), 0.139, 0.112, 0.086, hair, hair, 7, hair)
    if hat:
        dye = lin(hat)
        art.tube(place(0, 0.039, hip + 0.759), 0.21, 0.21, 0.023, dye, dye, 9, dye)
        art.tube(place(0, 0.039, hip + 0.776), 0.132, 0.112, 0.083, dye, dye, 9, dye)


def plates(art, a, index):
    side = 1 if index % 2 else -1
    guest(
        art,
        lambda u, v, w: a(-0.479 + u, side * (0.71 - v), w),
        0xD85045,
        0xFBE6A1,
        True,
    )
    if index % 3 == 1:
        guest(
            art, lambda u, v, w: a(0.434 + u, side * (v - 0.71), w), 0x448599, 0, True
        )
    white = lin(0xFFECCD)
    for u in (-0.43, 0.451):
        art.tube(a(u, 0, 0.835), 0.164, 0.197, 0.045, white, white, 10, white)
        for v in (-0.066, 0.065):
            dye = lin(0xDB7318 if v < 0 else 0xFFF7CB)
            art.tube(a(u, v, 0.883), 0.074, 0.062, 0.047, dye, dye, 7, dye)
        art.tube(
            a(u * 1.61, 0.12, 0.839),
            0.067,
            0.082,
            0.171,
            lin(0xAB4233),
            lin(0xD44B32),
            7,
            white,
        )


def board_rack(k, art, d, off):
    """Longboards leaning on a rail in the gap between two shops."""
    a, h = site(k, d, off)
    frame = lin(0x684323)
    for x in (-1.7, 1.7):
        art.box(a(x, -0.313, -0.17), (0.11, 0.11, 1.44), h, frame)
    art.box(a(0, -0.313, 1.167), (3.64, 0.089, 0.113), h, frame)
    white = lin(0xFFF2C4)
    for j, tint in enumerate((0xFAA31D, 0x42A7AA, 0xE35136, 0x41999A, 0xF7BD34)):
        scale = (1.46, 1.291, 1.71, 1.46, 1.22)[j]
        u = (j - 2) * 0.664

        def edge(t, w, u=u, scale=scale):
            return a(
                u + w * math.sqrt(max(0, 1 - t * t)),
                -0.064 - (1 + t) * scale * 0.154,
                scale * (1 + t),
            )

        for side in (-1, 1):
            for row in range(-7, 7):
                x, y = row / 7, (row + 1) / 7
                for w, r, c in (
                    (0.001, 0.04, white),
                    (0.04, 0.281, lin(tint)),
                    (0.281, 0.311, white),
                ):
                    art.face(
                        (
                            edge(x, w * side),
                            edge(y, w * side),
                            edge(y, r * side),
                            edge(x, r * side),
                        ),
                        (c,) * 4,
                    )


def turnout(k, art, d, off):
    """Widen the paved verge below the tyres and taper both ends to the grass."""
    side = 1 if off > 0 else -1

    def pt(x, v, z):
        return k.road.pos(d + x, side * v, z)

    base, edge, shadow = lin(0xBAA482), lin(0x90704B), lin(0x78664D)
    for i in range(-4, 4):

        def rim(t):
            return 7.78 - max(0, abs(t) - 2.38) * 0.982

        art.face(
            (
                pt(i, 5.51, 0.005),
                pt(i, rim(i), 0.006),
                pt(i + 1, rim(i + 1), 0.006),
                pt(i + 1, 5.51, 0.005),
            ),
            (base, base, base, base),
        )
        art.face(
            (
                pt(i, rim(i), 0.006),
                pt(i, rim(i) + 0.649, -0.62),
                pt(i + 1, rim(i + 1) + 0.649, -0.62),
                pt(i + 1, rim(i + 1), 0.006),
            ),
            (base, edge, edge, base),
        )
    art.face(
        (
            pt(-2.12, 5.42, 0.026),
            pt(-2.37, 7.15, 0.024),
            pt(2.08, 7.18, 0.026),
            pt(2.25, 5.18, 0.024),
        ),
        (shadow,) * 4,
    )


def pickup(k, art, d, off, hue):
    turnout(k, art, d, off)
    a, h = site(k, d, off)
    paint = lin(hue)
    rubber = lin(0x252428)
    metal = lin(0xBBBBAB)
    glass = lin(0x274350)
    art.box(a(0, 0, 0.37), (4.63, 1.97, 0.68), h, paint)
    art.box(a(1, 0, 1.02), (1.84, 1.77, 0.79), h, glass)
    art.box(a(1, 0, 1.76), (1.91, 1.92, 0.12), h, paint)
    art.box(a(-1.13, 0, 1.062), (2.03, 1.74, 0.02), h, rubber)
    art.box(a(-2.328, 0, 0.566), (0.044, 0.452, 0.219), h, lin(0xF5D79B))
    art.box(a(-2.341, 0, 0.887), (0.049, 0.315, 0.073), h, rubber)
    for side in (-1, 1):
        art.box(a(0.852, 0.968 * side, 0.833), (0.273, 0.089, 0.078), h, metal)
        art.box(a(1.442, 1.017 * side, 1.23), (0.131, 0.183, 0.131), h, rubber)
        art.box(a(-1.083, 0.857 * side, 1.043), (2.326, 0.168, 0.225), h, paint)
        art.box(a(side * 2.27, 0, 0.36), (0.22, 2, 0.17), h, metal)
        for v in (-0.78, 0.78):
            art.box(
                a(side * 2.32, v, 0.57),
                (0.06, 0.27, 0.37),
                h,
                lin(0xC83923 if side < 0 else 0xFFE39F),
            )
        for u in (0.09, 1.89):
            art.box(a(u, side * 0.87, 1.03), (0.12, 0.09, 0.83), h, paint)
        for u in (-1.45, 1.54):
            # Axle parallel to the shoulder normal.
            for i in range(10):
                circle = []
                for r in (i, i + 1):
                    t = math.tau * r / 10
                    circle.append(
                        (u + 0.405 * math.cos(t), 0.415 + 0.405 * math.sin(t))
                    )

                def rim(j, v, circle=circle, side=side):
                    return a(circle[j][0], side * v, circle[j][1])

                art.face(
                    (rim(0, 0.73), rim(1, 0.73), rim(1, 1.058), rim(0, 1.058)),
                    (rubber,) * 4,
                )
                art.face(
                    (a(u, side * 1.058, 0.415), rim(0, 1.058), rim(1, 1.058)),
                    (metal, rubber, rubber),
                )
    for u in (-1.4, 1.42):
        for v in (-0.88, 0.88):
            art.box(a(u, v, 1.01), (0.09, 0.09, 1), h, rubber)
        art.box(a(u, 0, 1.985), (0.11, 2, 0.1), h, rubber)
    for v, c in ((-0.45, 0xFFA126), (0.45, 0x00B9CA)):
        for j in range(-6, 6):
            x, y = j / 6, (j + 1) / 6
            for sign in (-1, 1):

                def board(t, width, sign=sign, v=v):
                    return a(
                        t * 2.13,
                        v + sign * width * 0.835 * math.sqrt(max(0, 1 - t * t)),
                        2.226 + 0.126 * t * t + sign * width * 0.42 - 0.141 * t,
                    )

                for w, r, p in (
                    (0, 0.036, 0xFFF3BE),
                    (0.036, 0.328, c),
                    (0.328, 0.365, 0xFFF3B2),
                ):
                    art.face(
                        (board(x, w), board(y, w), board(y, r), board(x, r)),
                        (lin(p),) * 4,
                    )
                beam(art, board(x, 0.361), board(y, 0.361), 0.054, 0.073, lin(c))
    for u in (-1.38, 1.4):
        height = 2.28 - u * 0.066
        art.box(a(u, 0, height + 0.147), (0.055, 1.86, 0.045), h, lin(0x513325))
        for v in (-0.91, 0.91):
            art.box(a(u, v, 2.03), (0.054, 0.054, height - 1.87), h, rubber)


def fruit_stand(k, art):
    # Scale suspension is at (93.0 m, 5.98 m right, 2.68 m up).
    a, h = site(k, 94, -7.55)
    guest(art, lambda u, v, w: a(0.59 + u, v - 1.081, w - 0.023), 0x269A80, 0xF6B134)
    timber = lin(0x8D452A)
    cream = lin(0xFBEAC3)
    reed = lin(0xDDAC61)
    art.box(a(0, 0, -0.23), (5.42, 1.39, 1.06), h, timber)
    for u in (-2.67, 2.67):
        for v in (-1.25, 1.25):
            art.box(a(u, v, -0.17), (0.125, 0.125, 2.93), h, timber)
            beam(art, a(u, v, 2.04), a(u * 0.73, v, 2.7), 0.09, 0.08, reed)
    for i in range(17):
        dye = lin(0xCC3935) if i % 2 == 0 else cream
        u = -2.88 + 0.36 * i
        beam(art, a(u, -1.64, 3.22), a(u, 1.82, 2.69), 0.365, 0.12, dye)
        art.box(a(u, 1.82, 2.44), (0.36, 0.09, 0.27), h, dye)
    art.box(a(0, 1.45, 2.86), (5.6, 0.18, 1.04), h, lin(0x246154))
    painted(art, lambda x, z: a(-x, 1.56, 3.08 + z), "FRUIT", 0.63, 0xFFEB62)
    for n, color in enumerate((0xFCD335, 0x84B943, 0xDC4825, 0xFF8A2C)):
        u = -1.98 + n * 1.31
        art.box(a(u, 0, 0.85), (1.24, 1.26, 0.12), h, reed)
        for y in (-0.61, 0.61):
            art.box(a(u, y, 0.9), (1.28, 0.08, 0.19), h, reed)
        for j in range(11):
            x = u + (j % 3 - 1) * 0.36
            y = (j // 3 % 3 - 1) * 0.34
            z = 0.965 if j < 9 else 1.208
            paint = lin(color)
            art.tube(a(x, y, z), 0.135, 0.17, 0.17, paint, paint, 6)
            art.tube(
                a(x, y, z + 0.17), 0.17, 0.081, 0.13, paint, paint, 6, lin(0x64882C)
            )


def picnic(k, art, d, off, shade):
    a, h = site(k, d, off)
    color = lin(0x237A92 if shade == 0 else 0x8C4B35)
    art.box(a(0, 0, 0.73), (2.07, 0.74, 0.1), h, color)
    for v in (-0.71, 0.71):
        art.box(a(0, v, 0.38), (2.07, 0.31, 0.11), h, color)
        for u in (-0.72, 0.72):
            beam(art, a(u, v, -0.17), a(u, v * 0.26, 0.76), 0.1, 0.13, color)
    if d in (6574, 6577) or (shade and d < 8529):
        plates(art, a, int(d))
    if not shade:
        return
    pole = lin(0xD8CAB3)
    art.tube(a(0, 0, 0.8), 0.045, 0.045, 2.46, pole, pole, 7)
    for j in range(12):
        dye = lin(shade if j % 2 else 0xFFF2CE)
        u, v = [math.tau * t / 12 for t in (j, j + 1)]

        def point(t, z):
            return a(math.cos(t) * 1.54, math.sin(t) * 1.54, z)

        art.face((a(0, 0, 3.18), point(u, 2.63), point(v, 2.63)), (dye,) * 3)
        art.face(
            (point(u, 2.48), point(v, 2.48), point(v, 2.63), point(u, 2.63)), (dye,) * 4
        )


def surfer_sign(k, art, signs):
    # Original surfing silhouette over the green town panel, with a projecting yellow arrow.
    a, h = site(k, 93, 7.84)
    timber = lin(0x684634)
    for v in (-1.44, 1.44):
        art.box(a(0, v, -1.06), (0.16, 0.18, 4.061), h, timber)
    picture(
        signs,
        (
            a(-0.14, 1.78, 1),
            a(-0.14, -1.78, 1),
            a(-0.14, -1.78, 3.23),
            a(-0.14, 1.78, 3.23),
        ),
        crop(0, 0, 0.5, 0.5),
    )

    def panel(vertices, tint):
        dye = lin(tint)
        art.face(tuple(a(-0.16, y, z) for y, z in vertices), (dye,) * len(vertices))

    yellow = 0xF7C51E
    blue = 0x188B90
    panel(((1.99, 3.24), (-1.53, 3.24), (-1.53, 3.81), (1.99, 3.81)), yellow)
    panel(((-1.53, 3.06), (-2.39, 3.51), (-1.53, 4.02)), yellow)
    painted(art, lambda x, z: a(-0.18, 0.08 - x, z + 3.345), "BEACHES", 0.38, 0x134A43)
    panel(((2, 3.82), (1.71, 4.27), (-0.79, 4.13), (-1.6, 3.82)), blue)
    panel(((1.89, 4.23), (1.46, 4.45), (-0.173, 4.24), (-1.326, 4.17)), 0xEAF9EB)
    skin = lin(0xB56631)
    for u, v, w, l, tint in (
        (1.38, 4.23, 0.85, 4.547, 0xAC5E29),
        (0.85, 4.547, 0.585, 4.704, 0x213F55),
        (0.585, 4.704, 0.039, 4.735, 0x213F55),
        (0.039, 4.735, -0.185, 4.152, 0xB56631),
        (0.585, 4.704, 0.754, 5.238, 0xE63621),
        (0.743, 5.189, 0.248, 5.341, 0xE53621),
        (0.248, 5.341, -0.45, 5.291, 0xB56631),
        (0.74, 5.23, 1.116, 5.18, 0xE63621),
        (1.116, 5.18, 1.529, 4.923, 0xB56631),
    ):
        beam(art, a(-0.24, u, v), a(-0.24, w, l), 0.148, 0.136, lin(tint))
    art.tube(
        a(-0.24, 0.648, 4.62), 0.205, 0.26, 0.574, lin(0xC33021), lin(0xF75122), 9, skin
    )
    art.tube(a(-0.24, 0.741, 5.261), 0.162, 0.184, 0.346, skin, skin, 8, skin)
    art.tube(
        a(-0.24, 0.741, 5.524),
        0.211,
        0.141,
        0.158,
        lin(0x4B3321),
        lin(0x32271E),
        8,
        lin(0x32271E),
    )
    beam(art, a(-0.31, 1.69, 4.22), a(-0.31, -0.78, 4.03), 0.15, 0.132, lin(0xFFF2CF))


def surf_shop(k, art):
    # Beyond the north end of Rainbow Bridge. Round louvres above five sash windows.
    a, h = site(k, 1401, 11)
    coffee = lin(0x532F21)
    yellow = lin(0xF3C241)
    wine = lin(0x753722)
    art.box(a(0, 0, -2.1), (13.63, 7.8, 9.19), h, coffee)
    art.box(a(0, 0, 6.99), (10.96, 7.84, 1.14), h, coffee)
    art.box(a(0, 0, 8.06), (5.96, 7.87, 0.61), h, coffee)
    for width, z in ((13.65, 7), (11.1, 8.098), (6.1, 8.61)):
        art.box(a(0, -3.96, z), (width, 0.16, 0.15), h, yellow)
    for x in (-2.06, 0, 2.06):
        for i in range(12):

            def rim(j, x=x):
                return a(
                    x + 0.32 * math.cos(j * math.tau / 12),
                    -4.06,
                    7.55 + 0.32 * math.sin(j * math.tau / 12),
                )

            beam(art, rim(i), rim(i + 1), 0.085, 0.087, yellow)
    for u in (-5.36, -1.64, 0, 1.64, 5.36):
        art.box(a(u, -3.97, 4.38), (1.32, 0.13, 1.95), h, yellow)
        for x in (-0.29, 0.29):
            for y in (4.49, 5.41):
                art.box(a(u + x, -4.043, y), (0.51, 0.029, 0.82), h, lin(0x41646E))
        art.box(a(u, -4.75, -0.65), (0.19, 0.21, 3.92), h, yellow)
    art.box(a(0, -4.43, 3.17), (14, 2.26, 0.17), h, wine)
    art.box(a(0, -5.42, 3.34), (14, 0.18, 0.89), h, yellow)
    painted(art, lambda x, z: a(x, -5.519, 3.47 + z), "SURF SHOP", 0.58, 0x773319)
    for x in range(-6, 7, 2):
        art.box(a(x, -3.91, 0.33), (1.59, 0.14, 2.43), h, lin(0x33413E))


def kitchen(k, art, trucks, d, off, n):
    a, h = site(k, d, off)
    shell = lin((0xF2EDE6, 0xBB2E21, 0x318B6C)[n])
    glass = lin(0x25444D)
    metal = lin(0xC9C5A8)
    rubber = lin(0x2B2723)
    cream = lin(0xFFF5C9)
    art.box(a(0, 0, 0.45), (6.15, 2.54, 2.64), h, shell)
    art.box(a(-3.97, 0, 0.47), (1.97, 2.37, 1.07), h, shell)
    art.box(a(-3.77, 0, 1.54), (1.57, 2.32, 0.96), h, glass)
    art.box(a(-3.77, 0, 2.48), (1.71, 2.36, 0.12), h, shell)
    art.box(a(-4.96, 0, 0.59), (0.1, 1.59, 0.56), h, rubber)
    for x in (-4.48, -3.66, -2.989):
        art.box(a(x, 1.159, 1.51), (0.076, 0.098, 1.047), h, shell)
    for v in (-1.10, 0, 1.10):
        art.box(a(-4.573, v, 1.495), (0.07, 0.13, 1.037), h, shell)
    art.box(a(-3.743, 1.169, 1.438), (1.618, 0.074, 0.081), h, metal)
    art.box(a(-3.27, 1.208, 1.242), (0.21, 0.11, 0.077), h, rubber)
    art.box(a(-4.414, 1.409, 1.583), (0.121, 0.092, 0.312), h, rubber)
    art.box(a(-4.414, 1.295, 1.586), (0.053, 0.348, 0.069), h, metal)
    for z in (0.71, 0.821, 0.932, 1.043):
        art.box(a(-5.022, 0, z), (0.034, 1.532, 0.033), h, metal)
    art.tube(a(1.971, -0.747, 3.02), 0.239, 0.229, 0.739, metal, metal, 10)
    art.tube(a(1.971, -0.747, 3.777), 0.344, 0.03, 0.124, rubber, metal, 10, metal)
    art.box(a(-4.97, 0, 0.38), (0.16, 2.49, 0.24), h, metal)
    for v in (-0.98, 0.98):
        art.box(a(-4.98, v, 0.92), (0.11, 0.32, 0.23), h, cream)
        for u in (-3.57, 1.96):
            # Black rubber and bright inset hubs on both sides.
            for i in range(10):

                def rim(j, r, y, u=u, v=v):
                    return a(
                        u + r * math.cos(j * math.tau / 10),
                        v * y,
                        0.49 + r * math.sin(j * math.tau / 10),
                    )

                art.face(
                    (
                        rim(i, 0.47, 0.93),
                        rim(i + 1, 0.47, 0.93),
                        rim(i + 1, 0.47, 1.36),
                        rim(i, 0.47, 1.36),
                    ),
                    (rubber,) * 4,
                )
                art.face(
                    (
                        rim(i, 0.24, 1.36),
                        rim(i + 1, 0.24, 1.36),
                        rim(i + 1, 0.47, 1.36),
                        rim(i, 0.47, 1.36),
                    ),
                    (rubber,) * 4,
                )
                art.face(
                    (rim(i, 0, 1.36), rim(i + 1, 0.24, 1.36), rim(i, 0.24, 1.36)),
                    (metal,) * 3,
                )
    for u in (-2.98, 2.98):
        art.box(a(u, 1.28, 0.54), (0.09, 0.08, 2.56), h, metal)
    if n == 0:
        # Use just the signed body panel and hatch. The visible wheels and cab are solid.
        picture(
            trucks,
            (
                a(2.95, 1.291, 0.98),
                a(0.31, 1.291, 0.98),
                a(0.31, 1.291, 3),
                a(2.95, 1.291, 3),
            ),
            crop(0.035, 0.097, 0.50, 0.652),
        )
        picture(
            trucks,
            (
                a(0.34, 1.291, 0.56),
                a(-2.98, 1.291, 0.56),
                a(-2.98, 1.291, 3),
                a(0.34, 1.291, 3),
            ),
            crop(0.572, 0.128, 0.967, 0.624),
        )
    else:
        art.box(a(-1.25, 1.28, 1.14), (3.14, 0.07, 1.34), h, rubber)
        painted(art, lambda x, z: a(1.55 - x, 1.33, 1.85 + z), "KAHUKU", 0.39, 0xFFF9E6)
    # A dark opening and narrow sill sit in front of the signed bodywork.
    art.box(a(-1.34, 1.339, 1.254), (2.932, 0.042, 1.143), h, lin(0x433625))
    art.box(a(-1.34, 1.365, 2.342), (2.965, 0.078, 0.098), h, cream)
    for x in (-2.829, 0.15):
        art.box(a(x, 1.364, 1.225), (0.084, 0.077, 1.219), h, metal)
    for x in (-1.478, -0.935):
        art.box(a(x, 1.39, 1.718), (0.437, 0.062, 0.424), h, cream)
        for i in range(5):
            art.box(
                a(x, 1.424, 1.764 + i * 0.066), (0.321, 0.01, 0.028), h, lin(0xB04126)
            )
    guest(
        art,
        lambda u, v, w: a(u - 2.12, v + 1.564, w + 0.348),
        0xF3EFD5,
        0xC8311E,
        hatch=True,
    )
    art.box(a(-1.34, 1.89, 2.54), (3.42, 1.37, 0.135), h, shell)
    art.box(a(-1.34, 1.88, 1.194), (3.42, 1.25, 0.09), h, metal)
    art.face(
        (
            a(-2.93, 1.43, 2.515),
            a(0.17, 1.43, 2.515),
            a(0.17, 2.51, 2.515),
            a(-2.93, 2.51, 2.515),
        ),
        (lin(0x746337),) * 4,
    )
    art.box(a(-1.34, 2.53, 2.47), (3.42, 0.06, 0.11), h, cream)
    for u in (-2.98, 0.26):
        beam(art, a(u, 1.3, 1.75), a(u, 2.49, 2.52), 0.06, 0.06, metal)
    for u, c in ((-0.41, 0xC43227), (-0.58, 0xF1D13B), (-0.73, 0xEEE8BB)):
        art.tube(a(u, 2.08, 1.28), 0.055, 0.04, 0.23, lin(c), lin(c), 7, cream)
    art.box(
        a(0, 1.08, 3.12), (6.21, 0.169, 1.34), h, lin(0x17604F) if n == 0 else shell
    )
    art.box(a(0, 1.084, 4.43), (6.21, 0.21, 0.09), h, cream)
    painted(
        art,
        lambda x, z: a(-x, 1.179, 3.36 + z),
        ("SHRIMP", "PLATES", "GRILL")[n],
        0.88,
        0xFFF4BC,
    )


def towns(k, art, plant, shops, trucks, signs):
    for d, off, c, legend in (
        (-14, -12, 0xAF6753, "GALLERY"),
        (36, -12, 0xD2A36B, "BOARD SHOP"),
        (110, -12, 0xDEB05E, "MARKET"),
        (127, -12, 0x54907B, "SURF"),
        (162, -12, 0xB86845, "COFFEE"),
        (208, -12, 0xE3AC71, "PINEAPPLE"),
        (1840, -12, 0x4B8987, "BOARDS"),
    ):
        veranda(k, art, d, off, shops, c, legend)
    for d, side in (
        (52, 1),
        (111, 1),
        (115, 1),
        (117, -1),
        (152, 1),
        (145, -1),
        (134, -1),
        (142, 1),
        (180, -1),
        (1313, -1),
        (1393, 1),
        (1406, -1),
        (2974, 1),
        (4537, -1),
        (6566, -1),
        (6617, -1),
        (6629, -1),
        (8485, -1),
        (8512, -1),
        (8522, -1),
        (8559, -1),
    ):
        plant(d, side * 7.3, d % 2, 8, 10 + d % 4)
        plant(d + 1.14, side * 6.7, 2, 2.94, 1.5)
    for d, off, hue in (
        (61, 6.22, 0xC2D4DA),
        (99.39, 6.427, 0x3E979C),
        (118, 6.15, 0xCCDADB),
        (134, 6.34, 0xF2A040),
        (170, 6, 0xA63228),
        (207, 6.34, 0x195F90),
        (1437, -6.33, 0xC24726),
        (2896, -6.42, 0xCAE8E5),
        (4483, -6.21, 0xBF5532),
        (4539, -6.28, 0x67999A),
        (6637, -6.48, 0xD8F0E3),
        (8533, -6.38, 0xC9DEDC),
    ):
        pickup(k, art, d, off, hue)
    board_rack(k, art, 102, -7.738)
    board_rack(k, art, 142, -7.241)
    fruit_stand(k, art)
    surfer_sign(k, art, signs)
    surf_shop(k, art)
    for idx, (d, side) in enumerate(((2928, 1), (4563, 1), (8469, -1)), 1):
        a, h = site(k, d, side * 6.27)
        for v in (-1.43, 1.43):
            art.box(a(0, v, -0.27), (0.16, 0.18, 3.32), h, lin(0x895638))
        u = idx % 2 * 0.5
        v = (1 - idx // 2) * 0.5
        picture(
            signs,
            (
                a(-0.11, 1.53, 1.03),
                a(-0.11, -1.53, 1.03),
                a(-0.11, -1.53, 3.05),
                a(-0.11, 1.53, 3.05),
            ),
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )

    veranda(k, art, 6574, -14.2, shops, 0x158F8A, "BAKERY")
    a, h = site(k, 6574, -14.2)
    art.box(a(0, 3.445, 3.61), (7.81, 0.15, 1.02), h, lin(0x136C6D))
    painted(art, lambda x, z: a(-x, 3.531, 3.8 + z), "BAKERY", 0.66, 0xFF9BA5)
    for d in (6570, 6574, 6577):
        picnic(k, art, d, -7, 0)

    # Tables on the red dirt apron stay well back from the shoulder.
    for i, (d, off) in enumerate(((8504, -12), (8520, -14), (8544, -13))):
        kitchen(k, art, trucks, d, off, i)
        for j in (-1, 1):
            picnic(
                k,
                art,
                d + j * (6.38 if i == 0 else 5.23),
                (-9.418 if j < 0 and i == 0 else -7.71 - (i % 2)),
                0xFA6246 if i % 2 == 0 else 0x299A86,
            )
    # Dirt follows the grade. Fade the edges to the verge, including the
    # short approaches where the ground climbs several decimetres.
    for d in range(8487, 8554):
        gravel = lin(0xBD8958)
        red = lin(0xA36742)
        grass = lin(0xA49556)
        for v, w, left, right in (
            (5.58, 8.2, gravel, red),
            (8.2, 19.5, red, red),
            (19.5, 22.5, red, grass),
        ):

            def point(u, lane):
                z = -0.152 if u in (8487, 8554) else -0.018
                return k.road.pos(u, -lane, z)

            art.face(
                (point(d, v), point(d, w), point(d + 1, w), point(d + 1, v)),
                (left, right, right, left),
            )
    for d, off in ((8504, -12), (8520, -14), (8544, -13)):
        shadow = lin(0x78412F)
        art.face(
            (
                k.road.pos(d - 4.91, off - 1.24, 0.008),
                k.road.pos(d + 3.21, off - 1.33, 0.008),
                k.road.pos(d + 3.43, off + 2.17, 0.008),
                k.road.pos(d - 4.53, off + 1.47, 0.008),
            ),
            (shadow,) * 4,
        )
    picnic(k, art, 8495.13, -11.673, 0x236D70)
    for d in (8491, 8494, 8515, 8519, 8538, 8549):
        plant(d, -18.91, d % 2, 8, 9 + (d % 4))
    for d in (8492, 8495, 8518, 8529, 8553):
        plant(d, -6.35, 2, 2.21, 1.29)
    for j in range(50):
        d = 8494 + k.rng.random() * 55
        a, h = site(k, d, -k.rng.uniform(5.77, 8.5))
        art.box(a(0, 0, 0.032), (0.135, 0.086, 0.023), h, lin(0x7A5537))
    # Embanked shrimp ponds recede from the old mill area toward the hills.
    for d in (8460, 8503, 8546, 8589):
        a, h = site(k, d, -31)
        art.box(a(0, 0, -0.35), (39.53, 15.47, 1.65), h, lin(0x788243))
        art.box(a(0, 0, 1.32), (38.26, 14.2, 0.07), h, lin(0x68ADA9))
