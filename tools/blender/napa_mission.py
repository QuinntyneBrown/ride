"""An Oakville mission winery, with a working campanile and open portico."""

from math import cos, pi, sin, tau

from bondi import beam
from iten_landmarks import site
from napa_cellar import GLASS, arch, frame
from napa_vines import IRON, MILK, WOOD, crown, cypress
from worldkit import lin

STUCCO = lin(0xEFAD86)
TILE = lin(0xA0432A)
FASCIA = lin(0xE77349)
WHITE = lin(0xFFF9E6)


def campanile(k, art):
    a, h = site(k, 7872, -16)
    art.box(a(0, 0, -0.7), (4.25, 4.25, 8.71), h, WHITE)
    for z, w, r, c in (
        (0.12, 4.85, 0.42, STUCCO),
        (5.3, 4.37, 0.18, STUCCO),
        (7.89, 4.69, 0.45, STUCCO),
        (8.34, 5.18, 0.21, TILE),
        (8.55, 5.23, 0.12, WHITE),
        (12.78, 4.55, 0.41, WHITE),
        (13.19, 4.95, 0.24, STUCCO),
    ):
        art.box(a(0, 0, z), (w, w, r), h, c)
    for side in (-1, 1):
        for corner in (-1, 1):
            for z, w, r, c in ((8.67, 0.86, 0.94, STUCCO), (9.61, 0.63, 2.76, WHITE), (12.37, 0.91, 0.41, STUCCO)):
                art.box(a(1.69 * side, 1.69 * corner, z), (w, w, r), h, c)
        for j in range(-5, 6):
            art.tube(a(0.423 * j, 2.39 * side, 8.67), 0.054, 0.056, 0.78, IRON, IRON, 6)
            art.tube(a(2.39 * side, 0.423 * j, 8.67), 0.054, 0.056, 0.78, IRON, IRON, 6)
        art.box(a(0, 2.39 * side, 9.45), (4.93, 0.1, 0.07), h, IRON)
        art.box(a(2.39 * side, 0, 9.45), (0.1, 4.93, 0.07), h, IRON)
    # Suspended from the 11.7 metre pivot in SilveradoTrail.
    art.box(a(0, 0, 11.62), (3.4, 0.19, 0.16), h, WOOD)
    for i in range(4):
        side, yaw = frame(k, 7872, -16, i * pi / 2)
        arch(art, side, yaw, 0, 2.16, 2.34, 3.77, 0.51, STUCCO)
        arch(art, side, yaw, 0, 2.16, 6.04, 6.9, 0.38, STUCCO)
    z = 13.43
    for r1, r2, r, c in (
        (2.3, 2.3, 0.32, WHITE),
        (2.37, 2, 0.52, TILE),
        (2, 1.72, 0.78, FASCIA),
        (1.72, 1.05, 0.6, FASCIA),
        (1.05, 0.1, 0.39, TILE),
        (0.14, 0.09, 1.07, IRON),
    ):
        art.tube(a(0, 0, z), r1, r2, r, TILE, c, 12)
        z += r
    crown(art, a(0, 0, z), 0.21, 0.34, 0xD68C2E)


def portico(art, a, h, x):
    """Open arch with a soffit and spandrels casting shade over the gallery."""
    art.box(a(x, 6, 0.25), (0.55, 0.57, 2.9), h, MILK)
    art.box(a(x, 6, 2.82), (0.75, 0.74, 0.24), h, WHITE)
    art.box(a(x, 6, 0.25), (0.82, 0.82, 0.45), h, WHITE)
    for j in range(14):

        def edge(index, b):
            t = index * pi / 14
            return a(x + 1.76 + 1.52 * cos(t), 6 + b, 3 + 1.52 * sin(t))

        def up(index, b):
            return a(x + 1.76 + 1.52 * cos(index * pi / 14), 6 + b, 4.9)

        front = edge(j, 0.26), edge(j + 1, 0.26), up(j + 1, 0.26), up(j, 0.26)
        art.face(front, (MILK,) * 4)
        art.face((front[0], edge(j, -0.26), edge(j + 1, -0.26), front[1]), (STUCCO,) * 4)
    art.box(a(x, 6, 3.1), (0.49, 0.52, 1.8), h, MILK)


def winery(k, art):
    campanile(k, art)
    a, h = frame(k, 7885, -38, 0.76)
    art.box(a(1, 2, -0.91), (42, 18, 1.02), h, lin(0xBD9D6E))
    art.box(a(0, 0, -0.5), (36, 7.62, 5.39), h, STUCCO)
    art.box(a(0, 4, 0.09), (37, 5.29, 0.27), h, lin(0xE2C3A2))
    art.roof(a(0, 1.26, 4.9), 36, 10.85, 2.79, h, TILE)
    for i in range(10):
        x = (i - 5) * 3.52
        if i not in (4, 5):
            portico(art, a, h, x)
            arch(art, a, h, x + 1.76, 3.84, 1.21, 2.87, 0.695, MILK)
    art.box(a(17.6, 6, 0.21), (0.55, 0.57, 4.69), h, MILK)
    for j in range(-58, 59):
        u = 0.31 * j
        beam(art, a(u, 6.72, 4.91), a(u, 1.26, 7.74), 0.123, 0.099, FASCIA if j % 3 else TILE)
    art.box(a(0, 4, 0.31), (7.39, 6.01, 5.69), h, STUCCO)
    arch(art, a, h, 0, 7.06, 0.56, 3.25, 1.59, MILK, True)
    for i in range(3):
        art.box(a(0, 8.1 - i * 0.45, 0.11), (4.33, 0.47, 0.15 * (i + 1)), h, MILK)
    for sign in (-1, 1):
        # Two ogee curves and a raised crest above the oculus.
        def height(t):
            return 9.21 - 2.36 * (3 * t * t - 2 * t * t * t) + 0.36 * cos(t * tau)

        for j in range(15):
            t = j / 15
            u = (j + 1) / 15
            x = sign * t * 3.71
            q = sign * u * 3.71
            left = a(x, 7, height(t))
            right = a(q, 7, height(u))
            art.face((a(x, 7, 5.98), left, right, a(q, 7, 5.98)), (STUCCO,) * 4)
            beam(art, left, right, 0.61, 0.245, TILE)
        x = sign * 2.79
        art.box(a(x, 7.23, 2.65), (0.12, 0.45, 0.31), h, IRON)
        crown(art, a(x, 7.45, 3.22), 0.28, 0.34, 0xFFFFDD)
        cypress(art, a(sign * 4.37, 7.73, 0.08), 9.42)
        for j in range(12):
            u = sign * (5.29 + j * 0.96)
            crown(art, a(u, 8, 0.42), 0.86, 0.72, 0x687B3F, j)
            crown(art, a(u, 8.47, 0.63), 0.43, 0.59, 0x8A50AF if j % 4 else 0xBA2439, j)
    for j in range(20):

        def window(i, r, y):
            t = i * tau / 20
            return a(r * cos(t), y, 7.23 + r * sin(t))

        art.face((a(0, 7.07, 7.23), window(j, 0.92, 7.07), window(j + 1, 0.92, 7.07)), (GLASS,) * 3)
        beam(art, window(j, 0.95, 7.13), window(j + 1, 0.95, 7.13), 0.21, 0.26, WHITE)
    courtyard(k, art)
    for d in range(7898, 7922, 5):
        tree, _ = site(k, d, -10)
        cypress(art, tree(0, 0, -0.3), 9 + 2 * cos(d))


def courtyard(k, art):
    a, h = site(k, 7878, -21)
    # The walkway leads to the campus from the strip between the bell and cypresses.
    art.box(a(0, -4, -0.68), (6.86, 28, 0.764), h, lin(0xC8A071))
    art.box(a(-8, -4, -0.71), (17, 3.4, 0.793), h, lin(0xC8A071))
    for d in range(7857, 7902, 2):
        if 7875 <= d <= 7881:
            continue
        garden, h = site(k, d, -11.64)
        art.box(garden(0, 0, -0.55), (1.99, 0.54, 1.04), h, STUCCO)
        art.box(garden(0, 0, 0.49), (2, 0.65, 0.13), h, MILK)
        for j in range(4):
            x = j * 0.5 - 0.75
            crown(art, garden(x, 0.66, 0.28), 0.5, 0.48, 0x537643, j, 5)
            crown(art, garden(x, 0.52, 0.41), 0.29, 0.38, 0x79267A if d % 4 == 1 else 0x994994, j, 5)
        if d % 8 == 1:
            art.box(garden(0, 0, -0.23), (0.81, 0.81, 1.14), h, STUCCO)
            art.box(garden(0, 0, 0.91), (0.95, 0.95, 0.13), h, MILK)
            crown(art, garden(0, 0, 1.21), 0.253, 0.27, 0xFFF7D5, 5)
    a, h = site(k, 7866, -23)
    azure = lin(0x72ACBC)
    # Turned pedestal, raised pool and catch basin at the centre of the drive.
    for r, w, z, b, c in (
        (3.8, 3.8, -0.59, 0.83, STUCCO),
        (3.93, 3.93, 0.23, 0.28, MILK),
        (3.59, 3.59, 0.5, 0.04, azure),
        (0.84, 0.32, 0.5, 1.4, WHITE),
        (0.32, 1.43, 1.89, 0.34, STUCCO),
        (1.43, 1.49, 2.23, 0.18, MILK),
        (0.32, 0.18, 2.41, 0.59, WHITE),
        (0.18, 0.83, 3, 0.23, STUCCO),
    ):
        art.tube(a(0, 0, z), r, w, b, c, c, 20, c)
    crown(art, a(0, 0, 3.41), 0.21, 0.27, 0xFFF2D1)
    for j in range(7):
        t = tau * j / 7
        beam(
            art, a(0.83 * cos(t), 0.83 * sin(t), 3.21), a(1.12 * cos(t), 1.12 * sin(t), 2.32), 0.048, 0.045, azure
        )
        beam(art, a(1.44 * cos(t), 1.44 * sin(t), 2.31), a(1.82 * cos(t), 1.82 * sin(t), 0.54), 0.058, 0.05, azure)
    for d in (7857, 7860, 7894, 7897):
        tree, _ = site(k, d, -26)
        cypress(art, tree(0, 0, -0.23), 8 + sin(d))
