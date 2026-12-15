"""Stone drums, ribbed domes and the stair terrace seen from the last bend."""

from math import cos, pi, sin, tau

from bondi import beam
from montmartre_landmarks import (
    GOLD,
    IRON,
    LEAF,
    LIME,
    WHITE,
    WOOD,
    ZINC,
    frame,
    rectangle,
)
from worldkit import lin

SHADOW = lin(0xBDA786)
DARK = lin(0x4E4B50)


def dome(a, p, x, y, base, radius, drum):
    def band(h, r0, r1, height, col, n=28):
        a.tube(p(x, y, h), r0, r1, height, col, col, n, col)

    r = radius
    top = base + drum
    band(base, r, r, drum, WHITE)
    band(base, r * 1.03, r * 1.04, 0.32, LIME)
    band(top - 2.4, r * 1.04, r * 1.06, 0.28, SHADOW)
    band(top - 2.11, r * 1.08, r * 1.08, 0.23, WHITE)
    band(top - 0.37, r * 1.04, r * 1.047, 0.34, LIME)
    band(top - 0.14, r * 1.078, r * 1.078, 0.13, WHITE)
    count = 22 if r > 4 else 15
    for j in range(count):
        theta = tau * j / count

        def window(t, z, theta=theta):
            return p(
                x + r * 1.007 * cos(theta + t / count),
                y + r * 1.007 * sin(theta + t / count),
                z,
            )

        for u in (-1.19, 1.19):
            beam(
                a,
                window(u, top - 1.935),
                window(u, top - 0.976),
                r * 0.128,
                0.082,
                DARK,
            )
        q = window(3.1, top - 1.91)
        a.tube(q, 0.115, 0.104, 1.51, SHADOW, WHITE, 7, WHITE)

    def rib(i):
        t = i / 10
        return r * (1 - 0.845 * t**1.87) ** 0.79, top + 1.31 * r * t

    for i in range(10):
        d, z = rib(i)
        d2, z2 = rib(i + 1)
        band(z, d, d2, z2 - z, WHITE if i < 9 else LIME)
        for j in range(10):
            u, v = cos(j * pi / 5), sin(j * pi / 5)
            beam(
                a,
                p(x + d * u, y + d * v, z),
                p(x + d2 * u, y + d2 * v, z2),
                0.087,
                0.097,
                LIME,
            )
    d, z = rib(10)
    band(z, d * 1.09, d * 0.82, r * 0.103, LIME, 13)
    band(z + 0.1 * r, d * 0.78, d * 0.78, r * 0.28, DARK, 12)
    for i in range(9):
        t = tau * i / 9
        q = p(x + d * 0.834 * cos(t), y + d * 0.834 * sin(t), z + 0.081 * r)
        a.tube(q, 0.083, 0.083, 0.31 * r, LIME, WHITE, 6, WHITE)
    band(z + 0.37 * r, d, d * 0.23, r * 0.195, WHITE, 12)
    band(z + 0.565 * r, r * 0.035, 0.023, r * 0.237, GOLD, 7)
    beam(
        a,
        p(x - 0.12 * r, y, z + 0.705 * r),
        p(x + 0.12 * r, y, z + 0.705 * r),
        0.103,
        0.12,
        GOLD,
    )


def entrance(v, p, h):
    """Map small areas of the original front onto recessed doors,
    projecting piers and transepts. The stairs and towers have full depth."""
    a = v.a

    def relief(left, right, bottom, top, depth):
        x, w = (left + right - 1) * 17, (right - left) * 34
        z, high = 4 + (bottom - 0.092) * 34, (top - bottom) * 34
        a.box(p(x, depth + 4, z), (8, w, high), h, LIME)
        rectangle(v.church, p, x, depth - 0.046, z, w, high, (left, bottom, right, top))

    for a0, b0, y in [
        (0.018, 0.244, 1.41),
        (0.244, 0.303, -0.71),
        (0.303, 0.413, 0.04),
        (0.413, 0.455, -0.57),
        (0.455, 0.55, 0.0),
        (0.55, 0.587, -0.57),
        (0.587, 0.692, 0.04),
        (0.692, 0.75, -0.71),
        (0.75, 0.967, 1.41),
    ]:
        relief(a0, b0, 0.092, 0.31, y)
    relief(0.305, 0.694, 0.31, 0.506, 0.034)
    for left, right in ((0.105, 0.303), (0.696, 0.888)):
        relief(left, right, 0.31, 0.434, 0.82)
    for x in (-7.84, 7.84):
        a.box(p(x, 0, 4.05), (1.32, 1.19, 7.29), h, WHITE)
        a.box(p(x, 0, 11.33), (1.63, 1.55, 0.26), h, WHITE)
    # The horses and niche come from the existing frieze. Leave the
    # transparent part of its gable clear of the two side domes.
    rectangle(v.church, p, 0, -0.84, 11.396, 17.47, 10.42, (0.235, 0.309, 0.749, 0.616))
    a.box(p(0, 6.27, 3.91), (8.61, 29.98, 10.71), h, WHITE)
    a.box(p(0, 14.56, 3.94), (8.01, 22.67, 13.37), h, LIME)
    for side in (-1, 1):
        dome(a, p, side * 8.94, 5.06, 11.39, 3.91, 5.81)
        dome(a, p, side * 8.31, 13.72, 13.3, 3.24, 5.09)
    dome(a, p, 0, 9.12, 13.2, 6.46, 9.57)


def sacre_coeur(v):
    k, a = v.k, v.a
    # Keep the edge of the forecourt on the inside of the kerb even as
    # the lane bends away. The clock tower rises behind the nave at left.
    p, h = frame(k, 7964, 27.8, 0.359)
    a.box(p(0, 7.1, -2.37), (22.03, 34.73, 6.39), h, LIME)
    entrance(v, p, h)
    x, y = -13.33, 15.46
    a.box(p(x, y, 3.93), (5.12, 5.12, 24.6), h, WHITE)
    for z in (17.07, 23.22, 27.14, 28.35):
        a.box(p(x, y, z), (5.48, 5.48, 0.4), h, SHADOW)
    for side in (-1, 1):
        a.box(p(x + side * 1.01, y - 2.605, 23.84), (0.19, 1.36, 2.92), h, DARK)
        a.box(p(x + 2.58, y + side * 1.08, 23.84), (1.33, 0.27, 2.92), h, DARK)
    a.tube(p(x, y, 28.47), 3.79, 1.089, 3.26, LIME, WHITE, 4, WHITE)
    a.tube(p(x, y, 31.66), 1.4, 0.076, 2.749, WHITE, WHITE, 8, WHITE)
    # Separate upper and lower flights with a broad landing. On the
    # downhill side the garden stair meets the existing sloping path.
    a.box(p(-1, -20.1, -5.14), (12.21, 31, 5.307), h, lin(0xC9BB9E))
    for j in range(17):
        z = -2.487 + j * 0.166
        a.box(
            p(2.53, -34.08 + 0.477 * j, -4.83),
            (0.513, 12.86, z + 4.84),
            h,
            LIME if j % 2 == 0 else WHITE,
        )
    for x in (-3.98, 8.97):
        for j in range(17):
            y, z = -34.08 + 0.477 * j, -2.33 + j * 0.166
            a.box(p(x, y, -4.83), (0.49, 0.57, z + 4.86), h, SHADOW)
            a.box(p(x, y, z), (0.51, 0.638, 0.23), h, LIME)
            if j % 2 == 0:
                a.tube(p(x, y, z + 0.201), 0.131, 0.078, 0.902, SHADOW, WHITE, 8, WHITE)
        beam(a, p(x, -34.08, -1.26), p(x, -26.448, 1.396), 0.36, 0.19, WHITE)
        v.lamp(p(x, -34.23, -1.988))
    for j in range(21):
        z = -0.077 + j * 0.194
        a.box(
            p(0, -13.79 + 0.484 * j, -2.4),
            (0.53, 31.21, z + 2.63),
            h,
            WHITE if j % 2 else LIME,
        )
    for x in (-15.6, -8.12, 8.12, 15.6):
        for i in range(11):
            y, z = -13.91 + i * 0.969, 0.103 + i * 0.388
            a.box(p(x, y, z), (0.334, 0.313, 1.11), h, WHITE)
        beam(a, p(x, -13.98, 0.33), p(x, -4.06, 4.28), 0.67, 0.56, LIME)
        beam(a, p(x, -13.98, 1.24), p(x, -4.06, 5.19), 0.46, 0.187, WHITE)
    for d in (7894, 7910, 7942, 7954, 7964, 7984, 8007):
        v.tree(d, -7.62, 10.66, 11.84)
    for d in (7898, 7910, 7985, 7998):
        v.tree(d, 8.04, 8.7, 9.2)
    for d in range(7897, 8020, 15):
        v.wall(d, -11.7, 15, 9.56)
    for d in (7894, 7901, 7908, 7915, 7922):
        v.tree(d, 17.89, 9.42, 11.6)
    # The avenue has a lit parapet. A few stone benches face the view.
    v.tubs([(7914, 6.211), (7928, 6.736), (7934, -6.019), (7941, 6.043), (7963, 7.048)])
    for d in (7908, 7916, 7924, 7932):
        a.box(
            k.road.pos(d, 9.58, -1.613),
            (8.16, 0.831, 2.39),
            k.s[k.road.index(d)]["h"],
            SHADOW,
        )
        a.box(
            k.road.pos(d, 9.58, 0.773),
            (8.27, 1.08, 0.19),
            k.s[k.road.index(d)]["h"],
            WHITE,
        )
        v.lamp(k.road.pos(d - 3.45, 9.59, 0.948), 3.5)
        for j in range(-8, 9):
            a.tube(
                k.road.pos(d + 0.411 * j, 9.63, 0.79),
                0.239,
                0.402,
                0.59,
                IRON,
                LEAF,
                7,
                LEAF,
            )
        q, r = frame(k, d, 7.792, pi / 2)
        for i in (-1, 1):
            a.box(q(i * 0.849, 0, 0.133), (0.536, 0.183, 0.473), r, IRON)
        for j in range(5):
            a.box(q(0, -0.253 + j * 0.118, 0.594), (0.108, 2.26, 0.072), r, WOOD)
    for d in range(7902, 8034, 17):
        v.wall(d, 45.26, 17.7, 15.94)
    for j in (-4, -3, -2, 3, 4):
        x = j * 3.34
        a.box(p(x, -25.86, -5.92), (0.892, 3.41, 6.71), h, SHADOW)
        for n in range(7):
            a.box(p(x, -26.319, -2.008 + 0.42 * n), (0.071, 3.348, 0.38), h, LIME)
        a.box(p(x + 1.64, -26.302, -2.112), (0.519, 0.299, 2.91), h, WHITE)
        a.box(p(x, -25.86, 0.732), (1.02, 3.41, 0.144), h, LIME)
        for i in range(7):
            a.tube(
                p(x + i * 0.457 - 1.37, -25.86, 0.865),
                0.133,
                0.128,
                0.837,
                LIME,
                WHITE,
                7,
                WHITE,
            )
        a.box(p(x, -25.86, 1.686), (0.622, 3.51, 0.119), h, WHITE)
    # The opening alley frames a distant glimpse beyond the roofline.
    p, h = frame(k, 214, -36.7)
    a.box(p(0, 1, -1), (19, 21, 29), h, LIME)
    a.roof(p(0, 1, 28), 19, 21, 3, h, ZINC)
    dome(a, p, 0, 1, 28.9, 6.81, 7.62)
