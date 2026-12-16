"""Port Hercule from the riding line, the sea lane and the eastern cliff of the Rock."""

from math import cos, pi, sin

from bondi import beam, words
from iten_landmarks import picture, site
from worldkit import lin, smooth

CHALK = lin(0xFAF6E9)
SILVER = lin(0xBCC9CE)
RED = lin(0xE42534)
BRASS = lin(0xDCA741)
GLASS = lin(0x25516A)
BLUE = lin(0x558EAC)
NAVY = lin(0x16324B)
WHITE = lin(0xE6E4D7)
STONE = lin(0xD2B896)
SHADE = lin(0x766050)
TILE = lin(0xC46743)
IRON = lin(0x212936)
TEAK = lin(0xBD8050)


def terrace(k, d, off, yaw):
    """Frame a ledge's level cut in the same local coordinates as the road."""
    p, h = site(k, d, off)

    def at(x, y, z=0):
        return p(x * cos(yaw) - y * sin(yaw), x * sin(yaw) + y * cos(yaw), z)

    return at, h + yaw


def level(d):
    """Bring each basin up to the quay and blend through the offshore reaches."""
    port = 1 - smooth(275, 890, d)
    tunnel = 1 - smooth(188, 354, abs(d - 4840))
    palace = smooth(8820, 9140, d)
    return 1.8 + 2.56 * (port + tunnel) + 1.48 * palace


def waterline(k, d, off, yaw=0):
    p, h = terrace(k, d, off, yaw)
    height = level(d) - p(0, 0)[2]

    def at(x, y, z=0):
        return p(x, y, height + z)

    return at, h


def pennant(art, a, x, y, z, w, top=RED, lower=CHALK):
    for i in range(5):

        def pt(j, v):
            return a(x + w * j / 5, y + 0.1 * w * sin(1.7 * j), z - v * 0.287 * w - 0.028 * j * w)

        for j, color in enumerate((top, lower)):
            fold = (pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1))
            art.face(fold, (color,) * 4)
            art.face(fold[::-1], (color,) * 4)


def parasol_pine(art, a, x, y, z, h, r):
    art.tube(a(x, y, z), 0.25, 0.15, h * 0.81, SHADE, TEAK, 7)
    for i in range(5):
        dx, dy = 0.46 * r * cos(2.51 * i), 0.46 * r * sin(2.51 * i)
        u = z + h * (0.86 - 0.017 * i)
        beam(art, a(x, y, z + 0.57 * h), a(x + dx, y + dy, u), 0.135, 0.12, SHADE)
        art.tube(a(x + dx, y + dy, u - 0.33 * r), 0.17 * r, 0.63 * r, 0.31 * r, lin(0x18432C), lin(0x396437), 7)
        art.tube(
            a(x + dx, y + dy, u - 0.02 * r),
            0.63 * r,
            0.087 * r,
            0.36 * r,
            lin(0x396437),
            lin(0x779344),
            7,
            lin(0x6D8737),
        )


def quay(k, art, d1, d2):
    for d in range(d1, d2, 8):
        a, h = site(k, d, 9.6)
        e, _ = site(k, d + 8, 9.6)
        for y, z, col, width in ((0, -2.1, STONE, 1.08), (-0.05, 0.03, WHITE, 0.86)):
            beam(art, a(0, y, z), e(0, y, z), width, 4.56 if z < 0 else 0.24, col)
        art.tube(a(0, -0.11, 0.18), 0.175, 0.149, 0.28, IRON, IRON)
        art.tube(a(0, -0.11, 0.46), 0.23, 0.23, 0.066, IRON, IRON, 9, IRON)
        if d % 24 == 0:
            art.tube(a(0, -0.89, -0.13), 0.098, 0.079, 5.51, SILVER, SILVER, 9, SILVER)
            beam(art, a(0, -0.89, 5.3), a(0, -2.49, 5.74), 0.078, 0.082, SILVER)
            art.box(a(0, -2.52, 5.69), (0.59, 0.89, 0.13), h, IRON)
            art.box(a(0, -2.52, 5.63), (0.51, 0.78, 0.068), h, WHITE)


def clubhouse(k, art):
    # Round the end of each level separately, keeping the terraces deeply recessed.
    a, h = waterline(k, 125, 62, -0.49)

    def veranda(x0, x1, r, z, high, c, windows=False):
        def pt(i, dz, dr=0):
            t = -pi * 0.5 + pi * i / 16
            return a(x0 - (r + dr) * cos(t), (r + dr) * sin(t), z + dz)

        for i in range(16):
            art.face((pt(i + 1, 0), pt(i, 0), pt(i, high), pt(i + 1, high)), (c,) * 4)
            art.face((pt(i + 1, high), pt(i, high), a(x0, 0, z + high)), (c,) * 3)
            art.face((pt(i, 0), pt(i + 1, 0), a(x0, 0, z)), (c,) * 3)
            if windows:
                beam(art, pt(i, 0, 0.044), pt(i, high, 0.044), 0.1, 0.115, SILVER)
            else:
                beam(art, pt(i, high + 0.83), pt(i + 1, high + 0.83), 0.05, 0.07, SILVER)
                beam(art, pt(i, high), pt(i, high + 0.83), 0.055, 0.056, SILVER)
        art.box(a((x0 + x1) / 2, 0, z), (x1 - x0, 2 * r, high), h, c)

    for x in range(-25, 40, 6):
        for y in (-7, 6):
            art.tube(a(x, y, -0.75), 0.58, 0.46, 4.76, SHADE, WHITE, 10)
    veranda(-18, 44, 12, 1.73, 1.39, WHITE)
    for i in range(4):
        z = 3.12 + i * 3.86
        x = -18 + 3.5 * i
        veranda(x + 2.73, 39, 8.02, z, 3.12, BLUE, True)
        veranda(x, 42, 11.3, z + 3.12, 0.74, CHALK)
        for j in range(19):
            u = x + 2.78 + j * (36 - x) / 18
            beam(art, a(u, -8.12, z), a(u, -8.12, z + 3.13), 0.102, 0.19, SILVER)
            beam(art, a(u, -11.25, z + 3.76), a(u, -11.25, z + 4.69), 0.076, 0.076, SILVER)
        for y, rise, width, c in (
            (-11.26, 4.71, 0.081, SILVER),
            (-11.26, 4.39, 0.054, SILVER),
            (-11.2, 3.06, 0.147, TEAK),
        ):
            beam(art, a(x, y, z + rise), a(41, y, z + rise), width, width, c)
    veranda(9, 37, 5.7, 18.54, 2.7, GLASS, True)
    veranda(6, 38, 7.9, 21.24, 0.68, CHALK)
    for i in range(4):
        x = -9.4 + 11.5 * i
        art.tube(a(x, -1, 17), 0.38, 0.144, 17 - i, WHITE, CHALK, 12, WHITE)
        for z in (25, 29):
            beam(art, a(x - 3.5, -1, z), a(x + 3.5, -1, z), 0.149, 0.149, CHALK)
            for side in (-1, 1):
                beam(art, a(x + side * 3.5, -1, z), a(x, -1, z + 3.5), 0.043, 0.052, SILVER)
                beam(art, a(x, -1, z), a(x, -8 * side, 21.6), 0.047, 0.058, SILVER)
        pennant(art, a, x, -1, 34 - i, 5.55, *((RED, CHALK) if not i % 2 else (NAVY, RED)))
    right = (cos(h), sin(h), 0)
    art.box(a(22, -11.42, 6.03), (21, 0.28, 1.78), h, NAVY)
    words(art, "MONACO", a(22, -11.59, 6.24), right, (0, 0, 1), 1.49, 17, 0xFFF4D6)


def moorings(k, art, yacht):
    for d in (16, 56, 168, 193, 218, 1592, 1632, 1672, 1712, 4752, 4956, 9236, 9292, 9376, 9416):
        a, h = waterline(k, d, 13.6, 0.09)
        bank, _ = site(k, d, 9.49)
        yacht(art, a, 1)
        for x in (-3.15, 3.15):
            beam(art, a(x, 0.64, 2.33), bank(1.71 * x, 0, 0.42), 0.06, 0.06, WHITE)
            for z in (2.51, 3.05):
                beam(art, a(x, 0.63, z), a(x, 5.44, z), 0.067, 0.067, SILVER)
            for j in range(4):
                beam(art, a(x, 0.63 + j, 2.12), a(x, 0.63 + j, 3.08), 0.057, 0.057, SILVER)
        art.box(a(0, 0.43, 1.36), (6.47, 0.24, 0.55), h, NAVY)
        art.box(a(0, -0.1, 0.65), (6.31, 1.04, 0.24), h, TEAK)
        art.tube(a(-2.89, 1.04, 2), 0.088, 0.072, 4.34, SILVER, CHALK)
        pennant(art, a, -2.89, 1.04, 6.28, 1.69)
    # The ensign's mast is the pivot for the cloth that runs on ride time.
    a, h = waterline(k, 9336, 14)
    bank, _ = site(k, 9336, 9.49)
    yacht(art, a, 1.24)
    art.tube(a(0, 0.4, 2.08), 0.107, 0.079, 5.61, SILVER, WHITE, 12, BRASS)
    for i in range(5):
        art.box(a(0, -0.32 * i, 1.98 - 0.38 * i), (6.5 + 0.27 * i, 0.42, 0.37), h, WHITE)
        art.box(a(0, -0.32 * i, 2.34 - 0.38 * i), (6.35 + 0.27 * i, 0.42, 0.06), h, TEAK)
    for x in (-3.52, 3.52):
        for y in (0, 1.12, 2.24):
            beam(art, a(x, y, 2.48), a(x, y, 3.65), 0.068, 0.078, CHALK)
        beam(art, a(x, 0, 3.65), a(x, 7, 3.65), 0.074, 0.074, CHALK)
        beam(art, a(x, 0, 2.67), bank(x * 1.75, 0, 0.42), 0.092, 0.083, WHITE)
    art.box(a(0, 3.08, 2.48), (8.69, 0.19, 1.52), h, NAVY)
    words(art, "PORT HERCULE", a(0, 2.88, 2.84), (cos(h), sin(h), 0), (0, 0, 1), 0.78, 7.41, 0xFDE7AE)


def rock(k, art, palace):
    a, h = waterline(k, 9392, 89, -0.48)
    # Broken sea cliffs stack below the fortifications. The local photograph
    # covers the receding face, cropped down to the bare limestone.
    # Follow each outcrop up the slope. The limestone wraps back around both
    # ends, with a dark band of shrubs between its edge and the parapets.
    levels = ((-0.54, -17.75, 0.026), (6.77, -15.96, 0.208), (13.58, -13.64, 0.347), (19.65, -10, 0.548))
    ribs = []
    for i in range(49):
        x = -94 + i * 3.67
        rib = []
        for j, (z, y, v) in enumerate(levels):
            fold = 2.18 * cos(1.73 * i) + 1.23 * sin(3 * i + j)
            wrap = max(0, abs(x) - 66)
            dy = y + fold + 0.019 * wrap**2
            rib.append((a(x + 0.9 * sin(j + i), dy, z + 0.982 * cos(2 * i + j)), v))
        ribs.append(rib)
        if i == 0:
            continue
        reverse = (i - 1) // 16 % 2
        scale = -0.941 if reverse else 0.941
        left = (0.969 if reverse else 0.028) + (i - 1) % 16 * scale / 16
        right = left + scale / 16
        for j in range(3):
            (b, v), (c, t) = ribs[-2][j : j + 2]
            (f, _), (e, _) = rib[j : j + 2]
            picture(palace, (b, f, e, c), ((left, v), (right, v), (right, t), (left, t)))
        if i % 2:
            art.tube(a(x, dy + 0.49, 17.92), 3.72, 2.16, 2.45, lin(0x38603B), lin(0x6F8543), 7, lin(0x80943F))
        if i % 5 == 1:
            parasol_pine(art, a, x, dy + 0.34, 18.28, 5.71 + 1.98 * cos(i), 3.31)
    for i in range(-10, 10):
        x = 9 * i
        top = 27.1 + 1.05 * cos(i)
        art.box(a(x, 9, -1), (9.34, 28, top + 1), h, STONE)
        art.box(a(x, 8.69, top), (9.37, 29, 0.67), h, WHITE)
        if i % 4 != 0 and not -2 <= i <= 3:
            parasol_pine(art, a, x - 1.83, -4, top, 5.41 + 1.31 * cos(i), 2.73 + 0.84 * sin(i))
        if abs(i) > 6:
            for j in range(3):
                r = 7.8 - j
                y = 0.4 + 2.16 * j
                art.tube(a(x, y, 6.4 * j - 0.9), r + 0.95, r, 7.8, SHADE, lin(0xB59D79), 7, lin(0x77934A))
    for x in (-52, -12, 30, 65):
        art.tube(a(x, -2.87, 10), 8.76, 6.52, 16.64, lin(0x958064), STONE, 15, STONE)
        art.tube(a(x, -2.87, 26.64), 6.73, 6.73, 0.85, WHITE, CHALK, 15, WHITE)
        for i in range(7):
            t = pi * (i + 0.6) / 8
            art.box(a(x - 6.61 * cos(t), -2.87 - 6.61 * sin(t), 24.5), (0.57, 0.58, 0.89), h + t, IRON)
    for i in range(-6, 7):
        x = 12 * i
        y = 8 + 3 * cos(i)
        high = 6.87 + 1.32 * (i % 5)
        art.box(a(x, y, 27.55), (11.69, 11.8, high), h, (STONE, WHITE, lin(0xF0AC75))[i % 3])
        art.roof(a(x, y, 27.55 + high), 12.19, 12.54, 3.19, h, TILE)
        for j in range(-2, 3):
            for t in range(2):
                floor = 28.38 + 3.17 * t
                art.box(a(x + 2 * j, y - 5.91, floor), (1.04, 0.23, 1.72), h, GLASS)
                art.box(a(x + 2 * j, y - 5.97, floor - 0.22), (1.42, 0.42, 0.22), h, CHALK)
                for side in (-1, 1):
                    art.box(a(x + 2 * j + side * 0.697, y - 5.93, floor), (0.31, 0.29, 1.79), h, lin(0x347469))
        if abs(i) > 2:
            art.box(a(x + 3.66, y + 1.2, 27.55 + high), (1.01, 1.07, 2.99), h, WHITE)
            art.box(a(x + 3.66, y + 1.2, 30.54 + high), (1.39, 1.49, 0.41), h, TILE)
    # Palace belfry, upper loggia and crenellated guard tower.
    art.box(a(10, 0.8, 28), (39, 10, 12.61), h, WHITE)
    art.roof(a(10, 0.8, 40.61), 39.31, 10.4, 2.49, h, TILE)
    for i in range(9):
        x = -6 + i * 4
        for z in (28.17, 34.0):
            art.box(a(x, -4.36, z), (2.48, 0.35, 3.58), h, SHADE)
            art.tube(a(x - 1.6, -4.68, z), 0.29, 0.27, 4.12, STONE, CHALK, 7)
            for j in range(8):
                u = pi * j / 8
                v = pi * (j + 1) / 8
                beam(
                    art,
                    a(x + 1.34 * cos(u), -4.66, z + 3.44 + 1.37 * sin(u)),
                    a(x + 1.34 * cos(v), -4.66, z + 3.44 + 1.37 * sin(v)),
                    0.35,
                    0.41,
                    STONE,
                )
    for j in range(3):
        art.box(a(10, -4.47, 28 + 5.97 * j), (39.96, 0.86, 0.42), h, STONE)
    for j in (-2, 1, 4, 6):
        x = j * 5 + 1.92
        parasol_pine(art, a, x, -4.52, 27.21, 4.81 + 0.47 * cos(j), 2.81)
    for x, z, span in ((-14, 48.6, 10.4), (31, 43.7, 6.52)):
        art.box(a(x, -1, 27.56), (span, 11, z - 27.56), h, lin(0xE1CBAC))
        art.box(a(x, -1, z), (span + 0.49, 11.39, 1.03), h, WHITE)
        for i in range(7):
            art.box(a(x + span * (i - 3) / 7, -6.21, z + 0.99), (0.097 * span, 1.04, 1.13), h, WHITE)
            art.box(a(x - span * 0.456, -1 + (i - 3) * 1.55, z + 0.99), (0.10 * span, 1.02, 1.13), h, WHITE)
        for i in range(3):
            for up in (31, 35, 39):
                art.box(a(x + 0.27 * span * (i - 1), -6.56, up), (0.78, 0.23, 1.63), h, IRON)
    art.tube(a(-14, -1, 49.5), 0.12, 0.09, 8, CHALK, SILVER)
    pennant(art, a, -14, -1, 57.4, 8.14)
    # Slim bell tower on the ochre eastern wing.
    art.box(a(57.75, 2, 27.53), (6.03, 6.03, 16.16), h, lin(0xE9AF7A))
    art.box(a(57.75, 2, 42.98), (6.84, 6.84, 0.77), h, WHITE)
    for x in (55.9, 57.75, 59.6):
        art.box(a(x, -1.03, 39.97), (1.19, 0.23, 2.67), h, SHADE)
    art.tube(a(57.75, 2, 43.73), 3.67, 1.02, 4.67, TILE, lin(0xA95D42), 8, TILE)
    art.tube(a(57.75, 2, 48.4), 0.53, 0.071, 2, BRASS, BRASS, 8, BRASS)
