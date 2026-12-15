"""The last hard ramp, Tip-Top House and the summit's instrument deck."""

from math import cos, pi, sin, tau

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from mountwashington_gulf import slab
from mountwashington_woods import terrace
from worldkit import lin

RED = lin(0xC42A1B)
CREAM = lin(0xE1DCCB)
CONCRETE = lin(0xA6A18F)
GRANITE = lin(0x716559)
SILVER = lin(0xABABA0)
INK = lin(0x2E2F35)
GLASS = lin(0x345778)
WOOD = lin(0x907052)
UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def tip_top(k, art):
    a, h = terrace(k, 12348, 15.47, -0.84)
    art.box(a(0, 0.36, -16), (20.3, 10.11, 16.12), h, GRANITE)
    art.box(a(0, 0, 0.11), (16.1, 5.75, 3.07), h, lin(0x675741))
    stone = (0xA89477, 0xBCAB8E, 0xA39886, 0xC3B99F, 0x93826D)
    for i in range(8):
        j = i
        x = -8.1
        while x < 8.09:
            w = min(8.1 - x, 0.54 + 1.17 * k.rng.random())
            art.box(a(x + w / 2, -2.826, 0.11 + i * 0.38), (w - 0.012, 0.37, 0.37), h, lin(stone[j % 5]))
            x += w
            j += 1
        for side in (-1, 1):
            for j in range(6):
                art.box(
                    a(8 * side, -2.4 + 0.96 * j, 0.11 + i * 0.38),
                    (0.317, 0.941, 0.37),
                    h,
                    lin(stone[(j + 3 * i) % 5]),
                )
    art.roof(a(0, 0, 3.14), 16.64, 6, 2.46, h, INK)
    for i in range(-15, 16):
        beam(art, a(i * 0.55, -3.37, 3.171), a(i * 0.55, 0, 5.644), 0.035, 0.047, SILVER)
    for i in (-3, 4):
        art.box(a(i, -0.12, 4.92), (0.81, 0.89, 1.35), h, CONCRETE)
        art.box(a(i, -0.12, 6.217), (0.98, 1.011, 0.12), h, GRANITE)
    for x in (-6.43, -4.2, 3.91, 6.33):
        art.box(a(x, -3.01, 1.15), (1.13, 0.08, 1.28), h, INK)
        art.box(a(x, -3.07, 1.29), (0.82, 0.058, 0.97), h, GLASS)
        art.box(a(x, -3.12, 1.25), (0.058, 0.05, 1.02), h, CREAM)
        art.box(a(x, -3.12, 1.8), (0.93, 0.05, 0.05), h, CREAM)
    art.box(a(0, -3.04, 0.12), (1.62, 0.18, 2.25), h, INK)
    art.box(a(0, -3.09, 2.39), (5.83, 0.14, 0.766), h, INK)
    words(art, "TIP-TOP HOUSE", a(0, -3.19, 2.61), (cos(h), sin(h), 0), (0, 0, 1), 0.531, 5.47, 0xF3C56A)
    for x in (-7.1, -2.87, 2.73, 7.43):
        slab(art, a(x, -4.29, 0.115), 0.59, 0.492, x, SILVER)


def drum(a, art):
    def p(angle, r, z):
        return a(1.48 + r * cos(angle), r * sin(angle), z)

    centre = p(0, 0, 7.01)
    art.tube(centre, 3.76, 3.44, 4.62, GRANITE, INK, 28, INK)
    for j in range(18):
        t, s = j * tau / 18, (j + 1) * tau / 18
        art.face(
            (p(t, 3.73, 7.8), p(s, 3.73, 7.8), p(s, 3.47, 11.51), p(t, 3.47, 11.51)), (GRANITE, INK, INK, GRANITE)
        )
        for z in (12.1, 12.54, 13):
            beam(art, p(t, 3.31, z), p(s, 3.31, z), 0.088, 0.084, RED)
        beam(art, p(t, 3.31, 11.83), p(t, 3.31, 13), 0.076, 0.071, RED)
    art.tube(p(0, 0, 11.51), 3.71, 3.62, 0.36, CONCRETE, CREAM, 28, CREAM)
    art.tube(p(0, 0, 11.87), 2.16, 2.16, 2.18, CREAM, SILVER, 18, CREAM)
    art.tube(p(0, 0, 13.97), 2.46, 2.46, 0.29, INK, INK, 18, INK)
    for j in range(9):
        t = j * tau / 9
        up = 14.31 + (j % 3) * 0.74 + 1.03
        beam(art, p(t, 1.77, 14), p(t, 1.77, up), 0.102, 0.091, INK)
        if j % 2:
            beam(art, p(t, 1.25, up - 0.09), p(t, 2.29, up - 0.09), 0.117, 0.102, SILVER)
            art.tube(p(t, 2.29, up - 0.09), 0.18, 0.184, 0.32, CREAM, CREAM, 6, CREAM)
    art.tube(p(0, 0, 14.26), 0.126, 0.094, 4.12, INK, INK, 8)
    art.tube(p(0, 0, 18.38), 0.192, 0.137, 0.21, RED, RED, 8, RED)


def visitor_centre(k, art):
    a, h = terrace(k, 12361, -19.9, -0.011)
    walls = pictured(k, "SummitWalls")
    art.box(a(0, 0, -8), (22, 21.62, 8.17), h, CONCRETE)
    art.box(a(0, 0, 0.16), (17, 18, 7.08), h, CONCRETE)
    for y in (-4.51, 4.51):
        picture(
            walls,
            (a(-8.53, y + 4.51, 0.2), a(-8.53, y - 4.51, 0.2), a(-8.53, y - 4.51, 6.63), a(-8.53, y + 4.51, 6.63)),
            UV,
        )
    picture(walls, (a(8.49, 9.02, 0.2), a(-8.49, 9.02, 0.2), a(-8.49, 9.02, 6.63), a(8.49, 9.02, 6.63)), UV)
    art.box(a(0, 0, 6.86), (18, 18.75, 0.54), h, INK)

    # Cantilevered semicircle with a ribbon of inset windows and a narrow deck.
    def p(t, r, z):
        return a(-7.13 - r * cos(t), r * sin(t), z)

    for i in range(18):
        t = -pi / 2 + i * pi / 18
        s = t + pi / 18
        for z, top, r, c in (
            (-8, 3.7, 6.73, GRANITE),
            (3.7, 4.19, 7.91, CREAM),
            (4.19, 6.47, 6.82, GLASS),
            (6.47, 7.4, 7.06, CONCRETE),
        ):
            art.face((p(t, r, top), p(s, r, top), p(s, r, z), p(t, r, z)), (c,) * 4)
            if top == 4.19 or top == 7.4:
                art.face((p(t, 0, top), p(s, r, top), p(t, r, top)), (CREAM,) * 3)
        for row in range(7):
            base = 0.06 + row * 0.52
            for col in range(2):
                left = t + (s - t) * ((col + 0.5 * (row % 2)) / 2)
                right = left + (s - t) * 0.49
                c = (GRANITE, CONCRETE, SILVER, lin(0x867969), CREAM)[(row * 3 + i + col) % 5]
                art.face(
                    (
                        p(left, 6.77, base + 0.503),
                        p(right, 6.77, base + 0.503),
                        p(right, 6.77, base),
                        p(left, 6.77, base),
                    ),
                    (c, c, GRANITE, c),
                )
        for z in (0.06, 3.66):
            beam(art, p(t, 6.8, z), p(s, 6.8, z), 0.21, 0.12, CONCRETE)
        art.face((p(t, 6.73, 3.7), p(s, 6.73, 3.7), p(s, 7.91, 3.7), p(t, 7.91, 3.7)), (GRANITE,) * 4)
        beam(art, p(t, 6.81, 4.18), p(t, 6.81, 6.51), 0.154, 0.167, INK)
        beam(art, p(t, 7.74, 4.12), p(t, 7.74, 5.18), 0.078, 0.074, INK)
        for z in (4.68, 5.16):
            beam(art, p(t, 7.74, z), p(s, 7.74, z), 0.068, 0.067, INK)
    # Timber stairs turn across the slope to the terrace and vestibule.
    art.box(a(-12.42, 3.58, 0.09), (3.34, 4.23, 2.63), h, GRANITE)
    for x in (-13.09, -11.75):
        art.box(a(x, 5.7, 0.14), (1.29, 0.18, 2.41), h, INK)
        art.box(a(x, 5.82, 0.81), (1.04, 0.069, 1.45), h, GLASS)
        art.box(a(x, 5.89, 1.13), (1.11, 0.081, 0.066), h, SILVER)
    art.box(a(-12.42, 5, 2.59), (4.12, 3.41, 0.248), h, CREAM)
    art.box(a(-12.42, 6.75, 2.59), (4.12, 0.114, 0.25), h, INK)
    art.box(a(-12.42, 6.57, -3), (3.83, 2.38, 3.106), h, CONCRETE)
    for j in range(10):
        y = 7.87 + j * 0.462
        z = -0.081 - j * 0.187
        art.box(a(-12.55, y, z - 3.01), (3.57, 0.47, 3.04), h, GRANITE)
        art.box(a(-12.55, y, z), (3.57, 0.47, 0.067), h, WOOD)
        if j % 3 == 0:
            for x in (-14.24, -10.86):
                art.box(a(x, y, z), (0.09, 0.091, 1.06), h, INK)
    for x in (-14.24, -10.86):
        beam(art, a(x, 7.87, 0.98), a(x, 12.04, -0.7), 0.092, 0.093, INK)
    drum(a, art)


def mast(k, art, at, off, height):
    a, _ = site(k, at, off)

    def p(z, j):
        t = j * tau / 3
        r = 1.57 - 0.833 * z / height
        return a(r * cos(t), r * sin(t), z)

    for i in range(16):
        z0, z1 = height * i / 16, height * (i + 1) / 16
        c = RED if i % 4 < 2 else CREAM
        for j in range(3):
            beam(art, p(z0, j), p(z1, j), 0.23, 0.21, c)
            beam(art, p(z1, j), p(z1, j + 1), 0.17, 0.164, c)
            beam(art, p(z0, j), p(z1, j + 1), 0.166, 0.16, c)
    art.tube(a(0, 0, height), 0.37, 0.22, 5.1, RED, CREAM, 8, RED)
    for sign in (-1, 1):
        beam(art, a(0, 0, height * 0.65), a(13 * sign, 0, -6), 0.047, 0.05, INK)
    art.tube(a(0, 0, -22), 2.41, 2.18, 22.42, CONCRETE, CREAM, 9, CONCRETE)


def steps(k, art):
    a, h = site(k, 12337, -6.72)
    for i in range(36):
        x = -11 + i * 0.64
        z = x * 0.204 + 0.71
        art.box(a(x, 0, z - 3), (0.638, 2.18, 3.2), h, WOOD)
        art.box(a(x, 0, z + 0.186), (0.656, 2.29, 0.086), h, lin(0xC89868))
        if i % 3 == 0:
            art.box(a(x, -1, z), (0.154, 0.146, 1.36), h, WOOD)
    beam(art, a(-11, -1, -0.204), a(11.41, -1, 4.37), 0.159, 0.171, WOOD)


def fan(k, art, d, off, i, with_bell=False):
    """Spectators face uphill or down towards the rider from both verges."""
    a, h = terrace(k, d, off, 0 if with_bell else (0.21 + 0.46 * cos(i * 9)) * (1 if off < 0 else -1))
    skin = lin((0xF8C296, 0xAD7852, 0x7A4431, 0xC48763, 0xF4BD96)[i % 5])
    jacket = lin((0xB3232A, 0x2161A5, 0xF6C142, 0x233E62, 0xC98035, 0xE5DDCC, 0x388A79)[i % 7])
    legs = lin((0x5D5345, 0x424956, 0x25304A)[i % 3])
    towards = -1 if off > 0 else 1
    height = 1 if with_bell else 0.84 + 0.18 * abs(sin(i * 0.71))

    def p(x, y, z):
        return a(x * height, y * height * towards, z * height + 0.019)

    for s in (-1, 1):
        x = s * 0.115
        knee = p(x, 0.039, 0.53)
        foot = p(x * 1.32, s * 0.088, 0.095)
        beam(art, p(x * 0.78, 0, 0.92), knee, 0.178, 0.173, legs)
        beam(art, knee, foot, 0.113, 0.123, legs)
        art.box(p(x * 1.32, s * 0.088 + 0.074, 0), (0.131, 0.224, 0.087), h, INK)
        shoulder = p(s * 0.207, 0, 1.388)
        elbow = p(s * 0.26, 0.18, 1.21 + (i % 3) * 0.11)
        wrist = p(s * 0.24, 0.43, 1.31 + 0.31 * sin(s * i * 4))
        if s > 0 and with_bell:
            elbow = p(0.121, 0.28, 1.57)
            wrist = p(0, 0.52, 1.78)
        beam(art, shoulder, elbow, 0.146, 0.154, jacket)
        beam(art, elbow, wrist, 0.108, 0.114, skin if i % 3 else jacket)
        art.tube(wrist, 0.059, 0.054, 0.101, skin, skin, 7, skin)
    art.tube(p(0, 0, 0.81), 0.199, 0.255, 0.621 * height, jacket, jacket, 9, jacket)
    art.tube(p(0, 0, 1.41), 0.081, 0.077, 0.126 * height, skin, skin, 6, skin)
    art.tube(p(0, 0.014, 1.493), 0.11, 0.146, 0.238 * height, skin, skin, 9, skin)
    art.tube(p(0, 0, 1.661), 0.155, 0.124, 0.127 * height, INK, INK, 8, INK)
    if i % 2 == 0:
        art.tube(p(0, 0, 1.696), 0.162, 0.119, 0.111 * height, jacket, jacket, 8, jacket)
        art.box(p(0, 0.14, 1.676), (0.24, 0.241, 0.037), h, jacket)
    if i % 3 == 1:
        art.box(p(0, 0.141, 1.612), (0.235, 0.046, 0.048), h, INK)


def summit(k, art):
    tip_top(k, art)
    visitor_centre(k, art)
    mast(k, art, 12398, 19, 26)
    mast(k, art, 12412, -39, 31)
    steps(k, art)
    fan(k, art, 12324, -5.35, 14, True)
    for i in range(37):
        d = 12315 + i * 1.137 + 0.17 * sin(3.5 * i)
        if i % 3 != 1:
            fan(k, art, d, 4.45 + 0.62 * abs(sin(i * 1.47)), i)
        if abs(d - 12324) > 1.5 and i % 6 != 3:
            fan(k, art, d, -4.47 - 0.57 * abs(cos(i * 1.2)), i + 4)
    for d, label in ((12315, "GO!"), (12324, "UP"), (12333, "22%")):
        a, h = site(k, d, 2.24)
        grade = 0.204
        words(art, label, a(0, 0, 0.041), (sin(h), -cos(h), 0), (cos(h), sin(h), grade), 1.08, 2.45, 0xF6EBCB)
