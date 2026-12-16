"""Original roadside buildings, erosion and picnic furniture for the Rincon district."""

from math import cos, sin, tau

from arenberg import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import lin

BROWN = 0x6C3821
CREAM = 0xFFF2C8
INK = 0x241E28
STONE = (0xB86442, 0xDE9669, 0xAF6251, 0x97543A, 0xC07F56, 0xB5553E, 0xD29170)


def plaque(art, at, yaw, text, x, v, z, size, span, colour):
    words(
        art, text, at(x, v, z), (sin(yaw), -cos(yaw), 0), (0, 0, 1), size, span, colour
    )


def wall(k, art, at, yaw, x, y, z, depth, width, courses, lift):
    """Uneven bonds and a projecting cap on the dark grout of a low ashlar wall."""
    art.box(
        at(x, y, z), (depth - 0.09, width - 0.07, lift * courses), yaw, lin(0x633F36)
    )
    for j in range(courses):
        v = -width / 2
        while v < width / 2 - 0.05:
            n = min(width / 2 - v, lift * k.rng.uniform(1.15, 2.8))
            if width / 2 - v - n < lift * 0.62:
                n = width / 2 - v
            art.box(
                at(x, y + v + n / 2, z + j * lift),
                (depth + k.rng.uniform(-0.03, 0.06), n - 0.019, lift - 0.022),
                yaw,
                lin(k.rng.choice(STONE)),
            )
            v += n
    art.box(
        at(x, y, z + lift * courses),
        (depth + 0.09, width + 0.09, 0.105),
        yaw,
        lin(0xE8AC7B),
    )


def board(k, art, boards, d, v, w, h, index):
    at, yaw = site(k, d, v)
    pale = lin(CREAM)
    if index == 1:
        pole = lin(0xD2C4A1)
        art.tube(at(0.082, 0, -2.6), 0.065, 0.061, 3.3 + h * 0.5, pole, pole, 6)
    else:
        for side in (-1, 1):
            art.box(
                at(0.09, side * w * 0.34, -0.46),
                (0.15, 0.14, 1.33 + h),
                yaw,
                lin(0x532D20),
            )
    if index != 1:
        art.box(at(0.054, 0, 0.76), (0.09, w - 0.025, h - 0.025), yaw, lin(BROWN))
    u = index % 2 * 0.5
    b = 0.5 if index < 2 else 0
    points = [
        at(0, y, z)
        for y, z in (
            (w / 2, 0.75),
            (-w / 2, 0.75),
            (-w / 2, 0.75 + h),
            (w / 2, 0.75 + h),
        )
    ]
    picture(
        boards,
        points,
        (
            (u + 0.002, b + 0.002),
            (u + 0.498, b + 0.002),
            (u + 0.498, b + 0.498),
            (u + 0.002, b + 0.498),
        ),
    )
    for side in (-1, 1):
        if index != 1:
            art.tube(
                at(0.09, side * w * 0.34, 0.85 + h),
                0.087,
                0.077,
                0.07,
                pale,
                pale,
                6,
                pale,
            )


def parking(k, art, d, v, length, width):
    """A low gravel pad with a paving strip and stones beyond the parked wheels."""
    at, yaw = site(k, d, v)
    art.box(at(0, 0, -0.86), (length, width, 0.94), yaw, lin(0xD19062))
    edge = -1 if v < 0 else 1
    for j in range(-2, 3):
        art.box(
            at(j * length / 5, edge * (width / 2 - 0.43), 0.075),
            (length * 0.115, 0.22, 0.22),
            yaw,
            lin(0xCD9B74),
        )


def kiosk(k, art):
    at, h = site(k, 109, 4.95)
    plaster = lin(0xF2D3A2)
    roof = lin(0x86553A)
    glass = lin(0x243445)
    trim = lin(CREAM)
    art.box(at(0, 0, -0.6), (7.2, 3.36, 0.83), h, lin(0xC9B490))
    art.box(at(0, 0, 0.19), (3.62, 2.17, 1.13), h, plaster)
    art.box(at(0, 0, 1.28), (3.7, 2.28, 0.12), h, trim)
    art.box(at(0, 0, 1.4), (3.55, 2.09, 1.34), h, glass)
    for x in (-1.79, 0, 1.79):
        for v in (-1.08, 0, 1.08):
            art.box(at(x, v, 1.38), (0.088, 0.082, 1.37), h, trim)
    art.box(at(0, 0, 2.67), (4.93, 3.75, 0.26), h, plaster)
    for s in (-1, 1):
        art.face(
            (
                at(2.56 * s, 1.98 * s, 2.93),
                at(-2.56 * s, 1.98 * s, 2.93),
                at(-0.98 * s, 0, 3.67),
                at(0.98 * s, 0, 3.67),
            ),
            (roof,) * 4,
        )
        art.face(
            (
                at(2.56 * s, -1.98 * s, 2.93),
                at(2.56 * s, 1.98 * s, 2.93),
                at(0.98 * s, 0, 3.67),
            ),
            (roof,) * 3,
        )
        for n in range(-9, 10):
            beam(
                art,
                at(n * 0.277, s * 1.98, 2.94),
                at(n * 0.107, 0, 3.68),
                0.032,
                lin(0xC9865B),
            )
    for j in range(3):
        x = -3.25 + j * 0.62
        art.tube(at(x, -1.48, 0.22), 0.15, 0.04, 0.60, lin(0xED3707), lin(0xFFA822), 7)
        art.tube(at(x, -1.48, 0.53), 0.10, 0.078, 0.11, trim, trim, 7)
    # The visitor centre's deep eaves shelter a dark clerestory and timber battens.
    at, h = site(k, 122, 13.7)
    art.box(at(0, 0, -1.08), (19, 12, 4.73), h, plaster)
    art.box(at(0, 0, 3.62), (19, 12, 1.13), h, glass)
    art.box(at(0, 0, 4.73), (21, 15, 0.34), h, roof)
    art.box(at(0, 0, 5.06), (21.2, 15.25, 0.17), h, trim)
    for i in range(-7, 8):
        art.box(at(i * 1.32, -6.1, 0.12), (0.12, 0.19, 4.64), h, roof)
        art.box(at(-9.57, i * 0.83, 0.12), (0.18, 0.16, 4.64), h, roof)
    art.box(at(-9.59, -3.54, 0), (0.17, 3.85, 2.82), h, glass)
    for v in (-5.31, -3.54, -1.77):
        art.box(at(-9.73, v, 0), (0.09, 0.1, 2.86), h, trim)
    plaque(art, at, h, "VISITOR CENTER", -9.76, 1.54, 2.2, 0.68, 6.6, INK)


def entrance(k, art):
    at, h = site(k, 94, -6.70)
    wall(k, art, at, h, 0, -3.12, -0.23, 1.27, 2.14, 10, 0.298)
    wall(k, art, at, h, 0, -4.88, -0.25, 0.95, 1.50, 5, 0.241)
    wall(k, art, at, h, 0, 0.20, -0.49, 0.98, 4.88, 3, 0.295)
    cream = lin(0xFFE2A8)
    # The sloping left edge and overhanging pier cap echo the Mission 66 entrance.
    edge = ((-2.13, 0.42), (2.59, 0.42), (2.16, 2.61), (-2.13, 2.61))
    for direction in (-1, 1):
        pts = [at(0.34 * direction, v, z) for v, z in edge]
        art.face(pts if direction == 1 else pts[::-1], (cream,) * 4)
    for i in range(4):
        art.face(
            [
                at(0.34 * s, *edge[j])
                for s, j in ((-1, i - 1), (1, i - 1), (1, i), (-1, i))
            ],
            (cream,) * 4,
        )
    plaque(art, at, h, "SAGUARO", -0.385, 0.08, 1.62, 0.915, 3.97, INK)
    plaque(art, at, h, "NATIONAL PARK", -0.385, 0.11, 0.91, 0.47, 3.79, INK)
    # Local cactus relief on the pier.
    art.box(at(-0.694, -3.09, 0.86), (0.09, 1.43, 1.56), h, lin(0x533C32))
    for v, start, high in ((0, 1.07, 1.16), (0.34, 1.53, 0.45), (-0.34, 1.36, 0.38)):
        art.box(at(-0.78, -3.09 + v, start), (0.09, 0.14, high), h, cream)
        if v:
            art.box(at(-0.78, -3.09 + v * 0.5, start), (0.09, 0.4, 0.126), h, cream)
    kiosk(k, art)


def gneiss(k, art, d, v, scale):
    """Tilted pink and dark gneiss with a shared foliation across several tors."""
    at, _ = site(k, d, v)
    # Thin dark seams between irregular slabs. Lateral fractures expose a second plane.
    bands = (
        (0.0, 0.84, 0x925649),
        (0.31, 1.13, 0x9B5546),
        (0.34, 1.12, 0x754454),
        (0.54, 0.95, 0xCD8961),
        (0.64, 0.98, 0xAF694B),
        (0.677, 0.96, 0xEAB381),
        (0.716, 0.95, 0x74404F),
        (0.81, 0.88, 0xB37356),
        (0.94, 0.85, 0xC97A54),
        (0.956, 0.83, 0x65404E),
        (1, 0.76, 0xD49766),
    )
    for m in range(10):
        x = k.rng.uniform(-13, 10)
        y = k.rng.uniform(-5, 5)
        radius = scale * k.rng.uniform(1.25, 3.27)
        height = scale * k.rng.uniform(3.18, 7.52)
        previous = None
        for f, width, colour in bands:
            r = width * radius
            ring = []
            for j in range(6):
                a = tau * j / 6 + m * 0.31
                u = x + r * cos(a) + 0.16 * height * f
                w = y + r * sin(a) + 0.07 * height * f
                ring.append(
                    at(
                        u,
                        w,
                        -2.6
                        + height * f
                        + 0.36 * (u - x)
                        - 0.28 * (w - y)
                        + 0.21 * sin(j * 2 + m),
                    )
                )
            if previous:
                for j in range(6):
                    art.face(
                        (previous[j - 1], previous[j], ring[j], ring[j - 1]),
                        (lin(colour),) * 4,
                    )
            previous = ring
        art.face(previous, (lin(0xF1BB8A),) * 6)


def arroyo(k, art, boards):
    for side in (-1, 1):
        at, h = site(k, 2692, side * 3.29)
        art.box(at(0, 0, -3.22), (12, 0.61, 3.89), h, lin(0x513840))
        for row in range(5):
            x = -6
            while x < 5.99:
                size = min(k.rng.uniform(0.46, 1.24), 6 - x)
                art.box(
                    at(x + size / 2, 0, 0.53 - 0.31 * row),
                    (size - 0.015, 0.74, 0.292),
                    h,
                    lin(k.rng.choice(STONE)),
                )
                x += size
        for j in range(10):
            if j not in (2, 7):
                art.box(
                    at(-5.4 + j * 1.2, 0, 0.83), (1.18, 0.82, 0.17), h, lin(0xEDB880)
                )
        for m in range(71):
            x = k.rng.uniform(-11, 11)
            y = side * k.rng.uniform(4.6, 29)
            p = k.road.pos(2692 + x, y)
            r = k.rng.uniform(0.07, 0.77)
            art.tube(
                (p[0], p[1], k.height_at(*p[:2]) - 0.18),
                r,
                r * 0.66,
                r * 0.67,
                lin(0x875349),
                lin(0xD79366),
                6,
                lin(0xE4B186),
            )
    at, h = site(k, 2692, 0)
    art.box(at(0, 0, -0.81), (13, 6.76, 0.71), h, lin(0x905438))
    board(k, art, boards, 2685, -4.2, 2.52, 1.62, 1)
    gneiss(k, art, 2714, -22.1, 1.57)
    gneiss(k, art, 2697, 23.8, 1.19)
    gneiss(k, art, 7536, 18.4, 2.05)
    gneiss(k, art, 7679, -25, 1.91)


def descent(k, art):
    at, h = site(k, 1241, -4.16)
    silver = lin(0xB7B5B1)
    art.tube(at(0, 0, -0.17), 0.056, 0.057, 2.52, silver, silver, 7)
    art.box(at(-0.09, 0, 1.13), (0.09, 1.46, 1.54), h, lin(INK))
    art.box(at(-0.149, 0, 1.17), (0.026, 1.38, 1.46), h, lin(0xFFCC15))
    plaque(art, at, h, "SLOW", -0.182, 0, 2.16, 0.405, 1.23, INK)
    plaque(art, at, h, "STEEP HILL", -0.182, 0, 1.83, 0.19, 1.22, INK)
    beam(art, at(-0.183, 0.46, 1.67), at(-0.183, -0.45, 1.29), 0.074, lin(INK))
    for y in (-0.13, 0.18):
        for j in range(9):
            a, b = tau * j / 9, tau * (j + 1) / 9
            beam(
                art,
                at(-0.184, y + 0.115 * cos(a), 1.602 + 0.39 * y + 0.115 * sin(a)),
                at(-0.184, y + 0.115 * cos(b), 1.602 + 0.39 * y + 0.115 * sin(b)),
                0.028,
                lin(INK),
            )


def trail(k, art):
    at, h = site(k, 4820, 5.7)
    wall(k, art, at, h, 0, 0, -0.28, 0.9, 3.53, 3, 0.22)
    art.box(at(0, 0, 0.38), (0.63, 3.12, 1.03), h, lin(0xF2D395))
    plaque(art, at, h, "DESERT ECOLOGY", -0.34, 0, 0.97, 0.34, 2.89, INK)
    plaque(art, at, h, "TRAIL", -0.34, 0, 0.55, 0.37, 1.53, INK)
    # Trailhead information board with a route sketch on a blue-green ground.
    at, h = site(k, 4825, 9.75)
    for v in (-1, 1):
        art.box(at(0, v, -0.27), (0.18, 0.16, 2.67), h, lin(BROWN))
    art.box(at(0, 0, 1.04), (0.13, 2.1, 1.31), h, lin(CREAM))
    art.box(at(-0.09, -0.38, 1.13), (0.067, 0.91, 1.05), h, lin(0x417D78))
    for i in range(4):
        art.box(at(-0.09, 0.43, 2 - i * 0.18), (0.049, 0.74, 0.046), h, lin(0x96503B))
    art.roof(at(0, 0, 2.37), 0.92, 2.6, 0.22, h, lin(0x6C4324))


def picnic(k, art):
    parking(k, art, 7336, -12.6, 34, 16)
    at, h = site(k, 7332, -11.24)
    roof = lin(0xFFE1A3)
    steel = lin(0x7D4928)
    table = lin(0xFFD399)
    art.box(at(0, 0, 0.072), (10.54, 7.48, 0.15), h, lin(0xD6A57E))

    def top(u, v):
        return at(u, v, 3.52 - 0.044 * v * v)

    # A shallow barrel roof. Show the pale underside from the approaching bicycle.
    for x in (-4.1, 0, 4.1):
        for v in (-2.49, 2.49):
            art.box(at(x, v, 0.21), (0.176, 0.18, 3.04), h, steel)
            beam(art, at(x, v, 2.41), at(x, v * 0.49, 3.31), 0.095, steel)
        beam(art, at(x, -3.12, 2.97), at(x, 3.12, 2.97), 0.138, steel)
        for i in range(-4, 4):
            beam(art, top(x, i * 0.85), top(x, (i + 1) * 0.85), 0.141, steel)
            beam(art, top(x, i * 0.76), at(x, (i + 0.48) * 0.76, 2.97), 0.065, steel)
    for j in range(-9, 9):
        v = j * 0.397
        edge = v + 0.397
        sheet = tuple(
            top(x, u) for x, u in ((-5.14, v), (5.14, v), (5.14, edge), (-5.14, edge))
        )
        art.face(sheet, (roof,) * 4)
        art.face(sheet[::-1], (lin(0xDBAE7C),) * 4)
        for x in (-5.14, 5.14):
            beam(art, top(x, v), top(x, edge), 0.134, lin(0xB8804F))
        beam(art, top(-5.14, v), top(5.14, v), 0.08, lin(0xC59265))
    for x in (-1.83, 1.83):
        for xx in (-1, 1):
            art.box(at(x + xx, 0, 0.21), (0.26, 0.74, 0.74), h, lin(0x905244))
            for v in (-1.02, 1.02):
                art.box(at(x + xx, v, 0.21), (0.22, 0.34, 0.39), h, lin(0xA07459))
        art.box(at(x, 0, 0.91), (3.39, 1.17, 0.155), h, table)
        for v in (-1.02, 1.02):
            art.box(at(x, v, 0.58), (3.39, 0.43, 0.147), h, table)
    # Fire grate at the picnic pad.
    at, h = site(k, 7329, -7.75)
    dark = lin(0x332632)
    art.tube(at(0, 0, 0.05), 0.09, 0.09, 0.79, dark, dark, 8)
    art.box(at(0, 0, 0.83), (0.88, 0.69, 0.34), h, dark)
    for j in range(8):
        art.box(at((j - 3.5) * 0.102, 0, 1.17), (0.031, 0.72, 0.032), h, lin(0x97644A))
    for d in range(7318, 7359, 4):
        at, h = site(k, d, -4.8)
        art.tube(
            at(0, 0, -0.3),
            0.113,
            0.10,
            1.20,
            lin(0x65381C),
            lin(0xB6753C),
            7,
            lin(0xCE905C),
        )
    at, h = site(k, 7337, -6.5)
    for side in (-1, 1):
        art.box(at(0, side * 0.91, 0.05), (0.15, 0.15, 2.08), h, lin(BROWN))
    art.box(at(0, 0, 1.1), (0.15, 2.45, 1.04), h, lin(BROWN))
    plaque(art, at, h, "JAVELINA", -0.09, 0, 1.67, 0.42, 2.21, CREAM)
    plaque(art, at, h, "PICNIC AREA", -0.09, 0, 1.29, 0.27, 2.23, CREAM)


def camp(k, art):
    """The remaining vanes of a derelict ranch windmill above two water tanks."""
    at, h = site(k, 9763, 13.6)
    iron = lin(0x472933)
    rusty = lin(0x994021)
    silver = lin(0xD8D6C1)
    for s in (-1, 1):
        for v in (-1, 1):
            beam(
                art,
                at(s * 1.39, v * 1.39, -1.5),
                at(s * 0.32, v * 0.32, 9.94),
                0.116,
                iron,
            )
            for i in range(5):
                r = 1.25 - 0.186 * i
                beam(
                    art,
                    at(s * r, v * r, i * 2),
                    at(-s * (r - 0.186), v * (r - 0.186), i * 2 + 2),
                    0.065,
                    rusty,
                )
                beam(
                    art,
                    at(v * r, s * r, i * 2),
                    at(v * (r - 0.186), -s * (r - 0.186), i * 2 + 2),
                    0.065,
                    rusty,
                )
                beam(art, at(s * r, v * r, i * 2), at(s * r, -v * r, i * 2), 0.08, iron)
    art.box(at(0, 0, 9.9), (1.25, 1.25, 0.21), h, iron)
    beam(art, at(0, 0, 9.9), at(0, 0, 10.79), 0.18, iron)
    beam(art, at(-0.57, 0, 10.52), at(0.61, -3.5, 10.54), 0.082, rusty)
    art.box(at(0.48, -3.56, 10.09), (0.11, 1.28, 0.94), h, rusty)

    def vane(r, t, x=-0.48):
        return at(x, r * cos(t), 10.52 + r * sin(t))

    for j in range(18):
        a = tau * j / 18
        b = tau * (j + 1) / 18
        beam(art, vane(0, a), vane(1.61, a), 0.051, iron)
        beam(art, vane(1.61, a), vane(1.61, b), 0.067, iron)
        if j in (2, 3, 4, 6):
            continue
        blade = (
            vane(0.61, a),
            vane(2.47, a),
            vane(2.54, b - 0.031, -0.67),
            vane(0.61, b - 0.045, -0.57),
        )
        art.face(blade, (rusty, silver, silver, iron))
        art.face(blade[::-1], (iron, silver, silver, rusty))
    art.box(at(-0.53, 0, 10.33), (0.27, 0.38, 0.38), h, rusty)
    for u, v, r, height, skin in (
        (1.4, 5.1, 2.69, 3.29, rusty),
        (4.65, -1.95, 2.40, 5.81, silver),
    ):
        art.tube(at(u, v, -2.1), r, r, height + 2.1, iron, skin, 22, skin)
        art.tube(at(u, v, height), r + 0.14, 0.15, 0.64, iron, skin, 22, silver)
        for i in range(5):
            art.tube(
                at(u, v, height - 0.12 - 0.64 * i),
                r + 0.048,
                r + 0.048,
                0.061,
                iron,
                iron,
                22,
            )


def stops(k, art):
    boards = pictured(k, "ParkBoards")
    entrance(k, art)
    descent(k, art)
    board(k, art, boards, 143, -5.8, 3.9, 2.11, 0)
    arroyo(k, art, boards)
    trail(k, art)
    picnic(k, art)
    board(k, art, boards, 9753, -5.8, 3.63, 1.73, 3)
    camp(k, art)
